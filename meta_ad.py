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


def build(spec_path):
    """spec: {"campaign": name, "link": url, "page_id", "instagram_user_id", "message", "title",
    "daily_budget": agorot, "start_time", "end_time", "targeting": {...},
    "opt_out_from_creative": an existing creative id whose degrees_of_freedom_spec is copied (every feature OPT_OUT),
    "ads": [{"name", "video", "thumb_second"} or {"name", "image"}, each may carry its own "message"]}.
    An "image" ad is a still picture ad (owner "Yes, build them", 2026-11-09). Writes the ids back as it goes."""
    s = json.loads(Path(spec_path).read_text())
    dof = get(s["opt_out_from_creative"], fields="degrees_of_freedom_spec")["degrees_of_freedom_spec"]
    if not s.get("campaign_id"):
        s["campaign_id"] = post(f"{act()}/campaigns", name=s["campaign"], objective="OUTCOME_TRAFFIC", status="PAUSED",
                                special_ad_categories=[], buying_type="AUCTION",
                                is_adset_budget_sharing_enabled="false")["id"]
        Path(spec_path).write_text(json.dumps(s, indent=1) + "\n")
    for a in s["ads"]:
        if a.get("ad_id") and a.get("creative_id"):
            continue
        if not a.get("adset_id"):
            a["adset_id"] = post(f"{act()}/adsets", name=a["name"], campaign_id=s["campaign_id"],
                                 daily_budget=s["daily_budget"], billing_event="IMPRESSIONS",
                                 optimization_goal="LINK_CLICKS", bid_strategy="LOWEST_COST_WITHOUT_CAP",
                                 destination_type="WEBSITE", targeting=s["targeting"], start_time=s["start_time"],
                                 end_time=s["end_time"], status="PAUSED")["id"]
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
            cta = {"type": "SHOP_NOW", "value": {"link": s["link"]}}
            msg = a.get("message", s["message"])
            story = {"page_id": s["page_id"], "instagram_user_id": s["instagram_user_id"]}
            if a.get("image"):
                story["link_data"] = {"image_hash": a["image_hash"], "link": s["link"], "name": s["title"],
                                      "message": msg, "call_to_action": cta}
            else:
                story["video_data"] = {"video_id": a["video_id"], "image_hash": a["image_hash"], "title": s["title"],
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


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    {"read": lambda: read(a[1]), "status": lambda: status(*a[1:]), "pause": lambda: pause(a[1]),
     "build": lambda: build(a[1]), "revideo": lambda: revideo(a[1]),
     "move-budget": lambda: move_budget(a[1], "--commit" in a)}[a[0]]()
