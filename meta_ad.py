#!/usr/bin/env python3
"""meta_ad.py - the store's Meta ads through the Marketing API (v23.0, META_ADS_TOKEN, act_ from META_AD_ACCOUNT_ID).
Charter dial META_AD: Claude builds ads PAUSED, reads them and pauses at the stop rule; only the owner switches on,
pays or raises a budget. Nothing here sets a status to ACTIVE. The account bills in Israeli shekels.

    python meta_ad.py read <campaign_id>          spend, impressions, link clicks, cost per click per ad, with the
                                                  video's hook (watched 3 s, share of impressions), hold (watched
                                                  to the end, share of 3 s viewers), average watch and clicks per
                                                  100 three-second viewers; then by age and gender and by
                                                  placement (read-only)
    python meta_ad.py status <id> [<id> ...]      status and effective status of campaigns, ad sets or ads
    python meta_ad.py pause <id>                  pause one campaign, ad set or ad (the stop rule; owner's word)
    python meta_ad.py build <spec.json>           one campaign, then per ad: its own ad set, video, thumbnail,
                                                  creative and ad, all PAUSED, read back (spec: see build())
    python meta_ad.py revideo <spec.json>         after a re-render: new video and creative into the same ads
    python meta_ad.py move-budget <spec.json> [--commit]   the owner's approved budget move (card a1fbdbdb,
                                                  2026-11-10): dry run by default, --commit applies it
    python meta_ad.py stop-check <spec.json>      each ad set's spend in dollars against the stop rule ($35 with
                                                  no sale); read-only, it names what is due and pauses nothing
    python meta_ad.py margin <key or item id>     the margin rule for paid ads, from listings.json: at least $25
                                                  between price and landed cost, and a price at least 3 times
                                                  landed cost (docs/mark-videos-findings-2026-11-07.md). It is
                                                  shown on every ad card before the owner's yes; build prints it
    python meta_ad.py --selftest
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"))   # the Windows box keeps the keys here; real env vars (cloud) win

V ="https://graph.facebook.com/v23.0/"


def _tok():
    return os.environ["META_ADS_TOKEN"]


def act():
    a = os.environ["META_AD_ACCOUNT_ID"]
    return a if a.startswith("act_") else "act_" + a


def get(path, **p):
    r = requests.get(V + path, params={**p, "access_token": _tok()}, timeout=120)
    if not r.ok:
        sys.exit(f"Meta refused GET {path}: {r.status_code} {r.text[:400]}")
    return r.json()


def post(path, files=None, **p):
    data = {k: (json.dumps(v) if isinstance(v, (dict, list)) else v) for k, v in p.items()}
    r = requests.post(V + path, data={**data, "access_token": _tok()}, files=files, timeout=600)
    if not r.ok:
        sys.exit(f"Meta refused POST {path}: {r.status_code} {r.text[:600]}")
    return r.json()


def status(*ids):
    for i in ids:
        print(i, json.dumps(get(i, fields="name,status,effective_status")))


def pause(i):
    print(post(i, status="PAUSED"), get(i, fields="name,status,effective_status"))


def _views(r, field):
    """Meta's video counts come as a list of {action_type, value}; the video one is 'video_view'."""
    return next((float(x["value"]) for x in r.get(field) or [] if x.get("action_type") == "video_view"), 0.0)


def read(campaign):
    base = dict(level="ad", date_preset="maximum", limit=500,
                fields="ad_name,spend,impressions,inline_link_clicks,cost_per_inline_link_click,account_currency")
    video = "actions,video_thruplay_watched_actions,video_avg_time_watched_actions"  # 'actions' holds the 3 s views
    print("PER AD (shekels)")
    for r in get(f"{campaign}/insights", **{**base, "fields": base["fields"] + "," + video}).get("data", []):
        print(f"  {r['ad_name']}: spend {r['spend']}, impressions {r['impressions']}, link clicks "
              f"{r.get('inline_link_clicks', '0')}, per click {r.get('cost_per_inline_link_click', '-')}")
        imp, v3 = float(r["impressions"] or 0), _views(r, "actions")
        end, clicks = _views(r, "video_thruplay_watched_actions"), float(r.get("inline_link_clicks") or 0)
        if v3:  # a video ad: the first 3 seconds and the text sell, so these steer a new version (2026-11-08)
            print(f"    watched 3 s {v3:.0f} (hook {v3 / imp * 100:.1f}% of impressions), to the end {end:.0f} "
                  f"(hold {end / v3 * 100:.1f}% of 3 s viewers), average {_views(r, 'video_avg_time_watched_actions'):.1f} s, "
                  f"clicks per 100 three-second viewers {clicks / v3 * 100:.1f}")
    for bd in ("age,gender", "publisher_platform,platform_position"):
        print(f"BY {bd.upper()}")
        for r in get(f"{campaign}/insights", breakdowns=bd, **base).get("data", []):
            k = "/".join(r[x] for x in bd.split(","))
            print(f"  {r['ad_name'][:24]:24} {k:32} spend {float(r['spend']):6.2f} impr {r['impressions']:>5} "
                  f"clicks {r.get('inline_link_clicks', '0')}")


def frame(video, second, out):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(second), "-i", str(video), "-frames:v", "1",
                    "-q:v", "2", str(out)], check=True)


def upload_video(path, name):
    with open(path, "rb") as f:
        vid = post(f"{act()}/advideos", files={"source": (Path(path).name, f, "video/mp4")}, name=name)["id"]
    for _ in range(90):
        st = get(vid, fields="status").get("status", {})
        if st.get("video_status") == "ready":
            return vid
        if st.get("video_status") == "error":
            sys.exit(f"Meta could not process video {vid}: {st}")
        time.sleep(10)
    sys.exit(f"video {vid} not ready after 15 minutes: {st}")


def upload_image(path):
    with open(path, "rb") as f:
        res = post(f"{act()}/adimages", files={"filename": (Path(path).name, f, "image/jpeg")})
    return next(iter(res["images"].values()))["hash"]


MARGIN_USD, MARGIN_TIMES = 25.0, 3.0


def margin_rule(price, landed):
    """(gross, times, passes): price minus landed cost, price over landed cost, and whether both clear
    the rule. Advice for the owner's yes, never a refusal: the 3 pack ad was approved at $24.43 and
    2.57 times (2026-11-11) before anyone had put the rule beside it."""
    gross, times = round(price - landed, 2), round(price / landed, 2)
    return gross, times, gross >= MARGIN_USD and times >= MARGIN_TIMES


def margin(ref):
    """Print the rule for each tier of one listing, by its key or its eBay item id (or a link holding it)."""
    rows = json.loads(Path(__file__).with_name("listings.json").read_text(encoding="utf-8"))["listings"]
    hit = [x for x in rows if x["key"] == ref or (x.get("itemId") and x["itemId"] in ref)]
    if not hit:
        print(f"MARGIN RULE: no listing in listings.json matches {ref}, so the rule could not be checked")
        return None
    out = []
    for t in hit[0]["tiers"]:
        g, x, ok = margin_rule(float(t["price"]), float(t["landed"]))
        out.append(ok)
        print(f"MARGIN RULE {hit[0]['key']} / {t['tier']}: ${g:.2f} between price and landed cost (rule ${MARGIN_USD:.0f}), "
              f"price is {x:.2f} times landed cost (rule {MARGIN_TIMES:.0f}): {'PASSES' if ok else 'DOES NOT PASS'}")
    return all(out)


def build(spec_path):
    """spec: {"campaign": name, "link": url, "page_id", "instagram_user_id", "message", "title",
    "daily_budget": agorot, "start_time", "end_time", "targeting": {...},
    "opt_out_from_creative": an existing creative id whose degrees_of_freedom_spec is copied (every feature OPT_OUT),
    "ads": [{"name", "video", "thumb_second"} or {"name", "image"}, each may carry its own "message", "cta",
    "link" and "title"]}. An ad's own "link" lets a page tell its ads apart (?src=...); "margin_key" names the
    listing the margin rule is printed for when the link is a page of ours and holds no eBay item id.
    An "image" ad is a still picture ad (owner "Yes, build them", 2026-11-09). Writes the ids back as it goes.
    Optional, for an own page that reports to Meta's tracker (docs/instagram-income-plan-2026-11-14.md, Part 2):
    "objective" (default OUTCOME_TRAFFIC), "optimization_goal" (default LINK_CLICKS) and "promoted_object"
    (the tracker and the event to tune for); "lifetime_budget" in place of "daily_budget", so the whole run
    cannot spend past one figure."""
    s = json.loads(Path(spec_path).read_text())
    margin(s.get("margin_key") or s["link"])
    money = {k: s[k] for k in ("daily_budget", "lifetime_budget") if k in s}
    goal = {"optimization_goal": s.get("optimization_goal", "LINK_CLICKS"),
            **({"promoted_object": s["promoted_object"]} if "promoted_object" in s else {})}
    dof = get(s["opt_out_from_creative"], fields="degrees_of_freedom_spec")["degrees_of_freedom_spec"]
    if not s.get("campaign_id"):
        s["campaign_id"] = post(f"{act()}/campaigns", name=s["campaign"], objective=s.get("objective", "OUTCOME_TRAFFIC"), status="PAUSED",
                                special_ad_categories=[], buying_type="AUCTION",
                                is_adset_budget_sharing_enabled="false")["id"]
        Path(spec_path).write_text(json.dumps(s, indent=1) + "\n")
    for a in s["ads"]:
        if a.get("ad_id") and a.get("creative_id"):
            continue
        if not a.get("adset_id"):
            a["adset_id"] = post(f"{act()}/adsets", name=a["name"], campaign_id=s["campaign_id"],
                                 **money, billing_event="IMPRESSIONS",
                                 **goal, bid_strategy="LOWEST_COST_WITHOUT_CAP",
                                 destination_type="WEBSITE", targeting=s["targeting"], start_time=s["start_time"],
                                 end_time=s["end_time"], status="PAUSED")["id"]
            # saved at once: a build that stopped at the thumbnail (2026-11-13, no ffmpeg) left this id unsaved,
            # and the resumed build made a second, empty ad set
            Path(spec_path).write_text(json.dumps(s, indent=1) + "\n")
        if a.get("image") and not a.get("image_hash"):
            a["image_hash"] = upload_image(a["image"])
        if a.get("video") and not a.get("video_id"):
            a["video_id"] = upload_video(a["video"], a["name"])
        if not a.get("image_hash"):
            thumb = Path(a["video"]).with_suffix(".thumb.jpg")
            frame(a["video"], a.get("thumb_second", 0.6), thumb)
            a["image_hash"] = upload_image(thumb)
        Path(spec_path).write_text(json.dumps(s, indent=1) + "\n")
        if not a.get("creative_id"):
            link, title = a.get("link", s["link"]), a.get("title", s["title"])
            cta = {"type": a.get("cta", "SHOP_NOW"), "value": {"link": link}}   # "cta": "LEARN_MORE" for an ad that leads to an article
            msg = a.get("message", s["message"])
            story = {"page_id": s["page_id"], "instagram_user_id": s["instagram_user_id"]}
            if a.get("image"):
                story["link_data"] = {"image_hash": a["image_hash"], "link": link, "name": title,
                                      "message": msg, "call_to_action": cta}
            else:
                story["video_data"] = {"video_id": a["video_id"], "image_hash": a["image_hash"], "title": title,
                                       "message": msg, "call_to_action": cta}
            a["creative_id"] = post(f"{act()}/adcreatives", name=a["name"], object_story_spec=story,
                                    degrees_of_freedom_spec=dof)["id"]
        if a.get("ad_id"):   # a new video for an existing ad: swap its creative, status untouched
            post(a["ad_id"], creative={"creative_id": a["creative_id"]})
        else:
            a["ad_id"] = post(f"{act()}/ads", name=a["name"], adset_id=a["adset_id"],
                              creative={"creative_id": a["creative_id"]}, status="PAUSED")["id"]
        Path(spec_path).write_text(json.dumps(s, indent=1) + "\n")
    status(s["campaign_id"], *[a["adset_id"] for a in s["ads"]], *[a["ad_id"] for a in s["ads"]])


def move_budget(spec_path, commit=False, min_spend=10.0, ratio=2.0):
    """The one budget move the owner approved in advance (\"Approve 2\", 2026-11-07, card a1fbdbdb): if both ad sets
    have spent at least min_spend shekels and one's cost per link click is at least ratio times the other's, pause the
    weaker and give the stronger both daily budgets, so the total never grows. Run only after checking that the
    listing has no order since the ads started (an eBay sale cannot be told apart by ad, so a sale means no move)."""
    import journal
    import tickets
    s = json.loads(Path(spec_path).read_text())
    rows = []
    for a in s["ads"]:
        d = (get(f"{a['adset_id']}/insights", date_preset="maximum", fields="spend,inline_link_clicks").get("data") or [{}])[0]
        spend, clicks = float(d.get("spend", 0)), int(d.get("inline_link_clicks", 0))
        rows.append((a, spend, clicks, spend / clicks if clicks else float("inf")))
        print(f"{a['name']}: spend {spend:.2f} shekels, {clicks} link clicks, per click "
              f"{'none' if not clicks else f'{spend / clicks:.3f}'}")
    if any(r[1] < min_spend for r in rows):
        return print(f"NO MOVE: an ad set has spent under {min_spend} shekels, too little to compare.")
    (weak, *_), (strong, *_) = sorted(rows, key=lambda r: -r[3])[0], sorted(rows, key=lambda r: r[3])[0]
    hi, lo = max(r[3] for r in rows), min(r[3] for r in rows)
    if lo == float("inf"):
        return print("NO MOVE: neither ad set has a link click yet.")
    if hi < ratio * lo:
        return print(f"NO MOVE: the dearer clicks cost {hi / lo:.2f} times the cheaper, under {ratio}.")
    budget = sum(int(get(r[0]["adset_id"], fields="daily_budget")["daily_budget"]) for r in rows)
    print(f"MOVE: pause '{weak['name']}' ({weak['adset_id']}), '{strong['name']}' ({strong['adset_id']}) to {budget} agorot a day.")
    if not commit:
        return print("DRY RUN. --commit applies it under the owner's card.")
    ok, why, card = tickets.allowed("META_AD", "daughter-love-knot-necklace-black-card", action="move-budget", total_agorot=22134)
    if not ok:
        sys.exit(f"Stopped: {why}")
    post(weak["adset_id"], status="PAUSED")
    post(strong["adset_id"], daily_budget=budget)
    tickets.redeem(card["id"])
    journal.record("META_AD", "daughter-love-knot-necklace-black-card",
                   f"budget moved: ad set {weak['adset_id']} paused, {strong['adset_id']} to {budget} agorot a day",
                   f"owner 'Approve 2', 2026-11-07, card {card['id']}: the paused one's clicks cost {hi / lo:.2f} times the other's",
                   f"POST {strong['adset_id']} daily_budget=1581 and POST {weak['adset_id']} status=ACTIVE (owner only)",
                   after={"paused": weak["adset_id"], "daily_budget": {strong["adset_id"]: budget}})
    status(weak["adset_id"], strong["adset_id"])


def revideo(spec_path):
    """Re-upload every ad's video (after a re-render) and swap it into the same ad, keeping ad sets and ads. The
    replaced ids are kept in the spec under "replaced". A new creative loses Meta's AI info label, which has no API
    field (2026-11-07: off for about 7.5 hours on two running ads), so the owner must tick it again straight away."""
    s = json.loads(Path(spec_path).read_text())
    for a in s["ads"]:
        if a.get("video"):   # still picture ads keep their creative
            a.setdefault("replaced", []).append({k: a.pop(k) for k in ("video_id", "image_hash", "creative_id") if k in a})
    Path(spec_path).write_text(json.dumps(s, indent=1) + "\n")
    build(spec_path)
    print("OWNER NOW: these new creatives have lost Meta's AI info label. Tick it on every ad above in Ads Manager and "
          "publish again; that sends each ad back to Meta's review. Tell the owner before running this on a live ad.")


STOP_USD = 35.0   # the stop rule's spend for ONE ad set with no sale (charter dial META_AD; the test
#                   black-card-meta-ad-2026-11 in product data/brand_ab.json)


def stop_due(spend_shekels, ils_per_usd, limit_usd=STOP_USD):
    """True when an ad set has spent the stop rule's limit. The account bills in shekels and the rule
    is in dollars, so the rate is the one goal 5 uses (product data/outside_spend.json)."""
    return spend_shekels / ils_per_usd >= limit_usd


def stop_check(spec_path):
    """Each ad set's spend against the stop rule, by arithmetic and not by a session's eye. It
    pauses nothing: whether the listing has sold since the ads started is read from eBay, which
    cannot say which ad a sale came from, so the pause stays a deliberate step
    (python meta_ad.py pause <ad set>)."""
    rate = float(json.loads((Path(__file__).parent / "product data" / "outside_spend.json")
                            .read_text(encoding="utf-8"))["ils_per_usd"])
    due = []
    for a in json.loads(Path(spec_path).read_text())["ads"]:
        d = (get(f"{a['adset_id']}/insights", date_preset="maximum", fields="spend").get("data") or [{}])[0]
        spend = float(d.get("spend", 0))
        hit = stop_due(spend, rate)
        due += [a["adset_id"]] if hit else []
        print(f"{a['name']}: spent {spend:.2f} shekels = ${spend / rate:.2f} of ${STOP_USD:.2f} at {rate} shekels "
              f"a dollar" + (f": STOP DUE unless the listing has sold since the ads started "
                             f"(python meta_ad.py pause {a['adset_id']})" if hit else ""))
    print(f"{len(due)} ad set(s) at the stop rule." if due else "No ad set is at the stop rule.")
    return due


def selftest():
    """What this tool may never do, pinned with fixtures. Nothing reaches Meta."""
    import contextlib
    import io
    import tempfile
    import unittest.mock as um
    import journal
    import tickets
    me = sys.modules[__name__]
    ok = True

    def want(label, cond):
        nonlocal ok
        print(f"  {label} {'OK' if cond else 'FAIL'}")
        ok = ok and bool(cond)

    def quiet(fn, *a, **k):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            try:
                r = fn(*a, **k)
            except SystemExit as e:
                r = ("exit", str(e.code))
        return r, buf.getvalue()

    src = Path(__file__).read_text(encoding="utf-8")
    code = src[:src.index("def selftest():")]
    want("nothing in the tool sets a status to ACTIVE", 'status="ACTIVE"' not in code and "status='ACTIVE'" not in code)

    # build(): a campaign, an ad set and an ad for a video ad and a still ad, every one PAUSED.
    posts, n = [], [0]

    def fake_post(path, files=None, **p):
        posts.append((path, p))
        n[0] += 1
        return {"id": f"id{n[0]}", "images": {"x": {"hash": f"h{n[0]}"}}}
    spec = {"campaign": "c", "link": "https://www.ebay.com/itm/1", "page_id": "p", "instagram_user_id": "i",
            "message": "m", "title": "t", "daily_budget": 1581, "start_time": "s", "end_time": "e", "targeting": {},
            "opt_out_from_creative": "cr0",
            "ads": [{"name": "video ad", "video": "v.mp4"},
                    {"name": "still ad", "image": "s.jpg", "link": "https://x.pages.dev/p/?src=meta-still1", "title": "own title"}]}
    def run_build(spec):
        with tempfile.TemporaryDirectory() as td:
            sp = Path(td) / "spec.json"
            sp.write_text(json.dumps(spec))
            with um.patch.object(me, "post", fake_post), um.patch.object(me, "act", lambda: "act_1"), \
                    um.patch.object(me, "get", lambda path, **p: {"degrees_of_freedom_spec": {}}), \
                    um.patch.object(me, "upload_video", lambda path, name: "vid1"), \
                    um.patch.object(me, "upload_image", lambda path: "hash1"), \
                    um.patch.object(me, "frame", lambda *a: None), um.patch.object(me, "status", lambda *a: None):
                quiet(build, sp)
            return json.loads(sp.read_text())
    built = run_build(spec)
    made =[(path.split("/")[-1], p.get("status")) for path, p in posts if path.split("/")[-1] in ("campaigns", "adsets", "ads")]
    want("a build makes 1 campaign, 2 ad sets and 2 ads, each PAUSED",
         sorted(made) == sorted([("campaigns", "PAUSED")] + [("adsets", "PAUSED")] * 2 + [("ads", "PAUSED")] * 2))
    want("no call in a build carries any status but PAUSED", {p["status"] for _, p in posts if "status" in p} == {"PAUSED"})
    want("each ad gets its own ad set at the spec's budget, and the ids are written back",
         [p["daily_budget"] for path, p in posts if path.endswith("adsets")] == [1581, 1581]
         and all(a.get("adset_id") and a.get("ad_id") and a.get("creative_id") for a in built["ads"])
         and len({a["adset_id"] for a in built["ads"]}) == 2)
    stories = [p["object_story_spec"] for path, p in posts if path.endswith("adcreatives")]
    vd, ld = stories[0]["video_data"], stories[1]["link_data"]
    want("an ad with no link or title of its own takes the spec's",
         vd["call_to_action"]["value"]["link"] == "https://www.ebay.com/itm/1" and vd["title"] == "t")
    want("an ad's own link and title go into its picture, its button and nowhere else",
         ld["link"] == ld["call_to_action"]["value"]["link"] == "https://x.pages.dev/p/?src=meta-still1" and ld["name"] == "own title")
    want("a spec that names no goal builds on Traffic, tuned to link clicks, on a daily budget, as every ad before it",
         next(p for path, p in posts if path.endswith("campaigns"))["objective"] == "OUTCOME_TRAFFIC"
         and all(p["optimization_goal"] == "LINK_CLICKS" and "promoted_object" not in p and "lifetime_budget" not in p
                 for path, p in posts if path.endswith("adsets")))
    posts.clear()
    tuned = {"pixel_id": "px", "custom_event_type": "INITIATED_CHECKOUT"}
    run_build({**{k: v for k, v in spec.items() if k != "daily_budget"}, "objective": "OUTCOME_SALES",
               "optimization_goal": "OFFSITE_CONVERSIONS", "promoted_object": tuned, "lifetime_budget": 11070,
               "ads": [{"name": "video ad", "video": "v.mp4"}]})
    sets = [p for path, p in posts if path.endswith("adsets")]
    want("a spec's own goal, tracker event and whole-run budget reach Meta as written, still PAUSED",
         next(p for path, p in posts if path.endswith("campaigns"))["objective"] == "OUTCOME_SALES"
         and len(sets) == 1 and sets[0]["optimization_goal"] == "OFFSITE_CONVERSIONS" and sets[0]["promoted_object"] == tuned
         and sets[0]["lifetime_budget"] == 11070 and "daily_budget" not in sets[0]
         and {p["status"] for _, p in posts if "status" in p} == {"PAUSED"})

    # move_budget(): the one move approved in advance, and only inside its conditions.
    def move(a_spend, a_clicks, b_spend, b_clicks, commit=False, allowed=(True, "card", {"id": "c1"})):
        calls, redeemed = [], []
        nums = {"A": (a_spend, a_clicks), "B": (b_spend, b_clicks)}

        def fake_get(path, **p):
            if path.endswith("/insights"):
                s, c = nums[path.split("/")[0]]
                return {"data": [{"spend": str(s), "inline_link_clicks": str(c)}]}
            return {"daily_budget": "1581"}
        with tempfile.TemporaryDirectory() as td:
            sp = Path(td) / "s.json"
            sp.write_text(json.dumps({"ads": [{"name": "a", "adset_id": "A"}, {"name": "b", "adset_id": "B"}]}))
            with um.patch.object(me, "get", fake_get), um.patch.object(me, "status", lambda *a: None), \
                    um.patch.object(me, "post", lambda path, files=None, **p: calls.append((path, p)) or {}), \
                    um.patch.object(tickets, "allowed", lambda *a, **k: allowed), \
                    um.patch.object(tickets, "redeem", lambda cid: redeemed.append(cid)), \
                    um.patch.object(journal, "record", lambda *a, **k: None):
                r, out = quiet(move_budget, sp, commit)
        return calls, redeemed, out, r
    want("an ad set under 10 shekels of spend is too little to compare: no move",
         move(9.99, 5, 30, 5, commit=True)[0] == [] and "NO MOVE" in move(9.99, 5, 30, 5)[2])
    want("no link click on either ad set: no move", move(20, 0, 20, 0, commit=True)[0] == [])
    want("clicks costing under twice the other's: no move", move(20, 10, 20, 19, commit=True)[0] == [])
    want("a dry run changes nothing even when the move is due", move(20, 5, 20, 20)[0] == [] and "MOVE:" in move(20, 5, 20, 20)[2])
    calls, redeemed, _, _ = move(20, 5, 20, 20, commit=True)
    want("the move pauses the dearer ad set and gives the other both budgets, so the total never grows",
         calls == [("A", {"status": "PAUSED"}), ("B", {"daily_budget": 3162})] and redeemed == ["c1"])
    calls, _, _, r = move(20, 5, 20, 20, commit=True, allowed=(False, "no card", None))
    want("without the owner's card the move stops before any change", calls == [] and r[0] == "exit")

    want("the margin rule: the necklace passes, the 3 pack misses both halves, $25.00 at exactly 3 times passes",
         margin_rule(34.99, 7.47) == (27.52, 4.68, True) and margin_rule(39.99, 15.56) == (24.43, 2.57, False)
         and margin_rule(37.50, 12.50)[2] and not margin_rule(37.49, 12.50)[2] and not margin_rule(30.00, 5.01)[2])
    want("an ad link that matches no listing says the rule could not be checked",
         quiet(margin, "https://www.ebay.com/itm/1")[0] is None)
    want("the stop rule is $35 an ad set at the rate on file: 110.70 shekels is under, 110.71 is at it",
         not stop_due(110.70, 3.1629) and stop_due(110.71, 3.1629) and stop_due(221.34, 3.1629))
    with tempfile.TemporaryDirectory() as td:
        sp = Path(td) / "s.json"
        sp.write_text(json.dumps({"ads": [{"name": "a", "adset_id": "A"}, {"name": "b", "adset_id": "B"}]}))
        changed = []
        with um.patch.object(me, "get", lambda path, **p: {"data": [{"spend": "120.00" if path.startswith("A") else "52.35"}]}), \
                um.patch.object(me, "post", lambda *a, **k: changed.append(a) or {}):
            due, out = quiet(stop_check, sp)
    want("the stop check names the ad set at the rule and pauses nothing itself",
         due == ["A"] and "STOP DUE" in out and "pause A" in out and changed == [])
    return ok


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "--selftest":
        sys.exit(0 if selftest() else 1)
    {"read": lambda: read(a[1]), "status": lambda: status(*a[1:]), "pause": lambda: pause(a[1]),
     "build": lambda: build(a[1]), "revideo": lambda: revideo(a[1]), "stop-check": lambda: stop_check(a[1]), "margin": lambda: margin(a[1]),
     "move-budget": lambda: move_budget(a[1], "--commit" in a)}[a[0]]()
