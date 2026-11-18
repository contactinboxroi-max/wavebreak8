#!/usr/bin/env python3
"""meta_post.py - post the owner's approved weekly batch to the Wavebreak8 Facebook Page and the
wavebreak8 Instagram (charter goal 7, dial SOCIAL_POST: batch). Playbook: docs/marketing/meta.md.

One "post" is one product photo with one caption, sent to BOTH accounts: a Facebook photo post
whose caption carries the eBay link (clickable there), and an Instagram image post whose caption
points to the bio link (Instagram captions do not make links clickable). A post with "video" (and
"reel_job") is a Reel instead (owner, 2026-09-30): a Facebook Page Reel and an Instagram Reel, both
uploaded from the file in reels/, made by compose_video.py for that same product. A post with
"carousel" (and "images") is a carousel (owner, 2026-10-04): a Facebook post with every slide attached
and an Instagram carousel, from the slides compose_carousel.py drew and Cloudflare Pages serves.
A post whose key is a PAGES entry (owner, 2026-11-01) is a Reel for a page of several live listings:
it links to that page, and its caption is checked against every listing on it.
A Reel whose job carries an AI voice ("voice" in its REEL_JOBS entry) goes out with Meta's "AI info"
label on both posts (is_ai_generated, Instagram and Facebook Page Reels since June 2026, all API
versions), and Instagram's own read-back must say the label is on (owner, 2026-10-25).

    python meta_post.py check            # read-only: is the key valid, what can it reach
    python meta_post.py plan             # the batch in product data/meta_batch.json, every gate run
    python meta_post.py plan --propose   # the same, then one SOCIAL_POST card per post
    python meta_post.py due              # DRY RUN: the post that would go out now, if any
    python meta_post.py due --commit     # posts at most ONE approved post whose time has come
    python meta_post.py delete <n>       # deletes post n on Facebook; Instagram has no API delete
    python meta_post.py stats [YYYY-MM-DD] [--by-format]  # read-only: clicks and views since that day
                                            # (default: first post); --by-format splits Reels from feed posts
    python meta_post.py comments [days]  # read-only: every comment on the posts of the last 30 days and on the
                                         # ads in reels/ads/*/meta_spec.json; replies: comment_reply.py
    python meta_post.py claims <key> ...    # read-only: the delivery record and holiday deadline lines today
    python meta_post.py --selftest

EVERY GATE RUNS BEFORE ANY SEND, and a failed gate stops the run with nothing posted:
  - an approved, unexpired card for exactly this post (key, time, caption, photo), tickets.py,
    unless the charter's SOCIAL_POST dial reads auto (owner 'Yes', 2026-09-29);
  - the kits freeze (charter.frozen on SOCIAL_POST);
  - the caption: no word the product's own record bans, no global ban, no en or em dash, the
    price in the caption equal to the price on file, the eBay link to the product's own item; on a
    page with "names", each price right after the name of its own item and equal to that item's price;
  - a video that shows prices (PAGES videos, AI_VOICED, OWNER_VIDEOS): every price in its
    <name>.prices.json still the price on file, so a price change after a render stops the post;
  - not already live: the caption's opening is matched against the Page's and Instagram's own
    recent posts, so a lost record can never cause a second copy (added 2026-09-30);
  - at least social_post_min_gap_minutes since the last post, at most social_posts_max_per_day
    in one UTC day (both charter limits), and Instagram's own publishing quota read from Meta.
Posted records go to product data/meta_posted.json and the journal. Commit both to master.
"""
import datetime as dt
import json
import os
import re
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

import charter

load_dotenv(Path(__file__).with_name(".env"))   # the Windows box keeps the keys here; real env vars (cloud) win

HERE = Path(__file__).parent
BATCH = HERE / "product data" / "meta_batch.json"
POSTED = HERE / "product data" / "meta_posted.json"
PRODUCTS = HERE / "product data" / "products"
ETSY = HERE / "product data" / "etsy" / "listings.json"
# An Etsy design is posted like a product (owner "Yes 1 to 7 plus drafts", 2026-10-24, idea 6): key
# "etsy-<slug>", its price and photos read from Etsy, its link to the Etsy listing. It is a download:
# nothing is mailed, the files are not editable and carry no buyer's name, so no caption says otherwise.
ETSY_BANS = ["editable", "personalized", "personalised", "custom", "free shipping", "we ship", "mailed to",
             "rabbi", "kosher", "certified"]
# Pages a post may send people to instead of one listing (owner "Yes, queue it", 2026-11-01,
# docs/shop.md). The page's only Reel is the one the owner allowed as a photo video
# (docs/owner-decisions.md 2026-11-01); its items must all be live listings.
PAGES = {"gifts-page": {
    "url": "https://wavebreak8.pages.dev/gifts", "name": "our Christmas gift page",
    "items": ["daughter-love-knot-necklace-black-card", "led-rose-couple-dome", "vintage-oval-watch-gold",
              "gold-oval-dainty-watch-roman", "heart-bracelet-braided-red"],
    "videos": ["reels/brag-output/brag.mp4"],
    # Each gift's place on the page (its article id), so a post about one gift opens the page at it
    # (owner "Yes 2-5", 2026-11-01). A post about one gift with "via": "gifts-page" is an ordinary
    # photo or carousel post of that gift, every gate unchanged, whose link is the page at the gift.
    "anchors": {"daughter-love-knot-necklace-black-card": "necklace", "led-rose-couple-dome": "rose",
                "vintage-oval-watch-gold": "oval-watch", "gold-oval-dainty-watch-roman": "roman-watch",
                "heart-bracelet-braided-red": "heart-bracelet"},
    # Ended 2026-11-06, not 2026-11-21 (owner "1"): the page passed 0 of 92 visits to eBay, so gift posts
    # link to the gift's own listing again (docs/owner-decisions.md).
    "via_until": "2026-11-06"},
    # The brand video (owner "yes post the brand video", 2026-11-02): buyers' photos of six live listings,
    # pointing at the whole eBay shop. Its caption is checked against all six.
    "ebay-store": {
    "url": "https://www.ebay.com/usr/wavebreak8", "name": "all our items on eBay",
    "items": ["car_seat_gap_filler_2pc_black", "bike_mirror_2pack_black", "cat-bowl-tilted-steel-stand",
              "closet-hanger-5tier-black", "cap-carrier-case-black", "angel-wing-figurine-white"],
    "videos": ["reels/drafts-2026-11/brand.mp4"]}}
# Three more brand videos (owner "yes post all three", 2026-11-02), each its own entry so each is checked
# against its own listings and posts once.
for _k, _items in {"theirs": ["manicure_set_18pc_green", "windshield_wand_4pad_blue", "knife_sharpener_4stage_red",
                              "remote-organizer-4"],
                   "inbox": ["windshield_wand_4pad_blue", "tool_roll_14pocket_black", "pants-hanger-multilayer-white",
                             "door_draft_stopper_36in_black", "curtain-lights-100"],
                   "homes": ["curtain-lights-100", "pants-hanger-multilayer-white", "remote-organizer-4",
                             "knife_sharpener_4stage_red", "door_draft_stopper_36in_black"]}.items():
    PAGES[f"ebay-store-{_k}"] = dict(PAGES["ebay-store"], items=_items, videos=[f"reels/drafts-2026-11/{_k}.mp4"])
# What a caption calls each item, so each price is checked against its own item and not just against
# any price on the page: on 2026-11-02 "ivory remote holder $7.99" passed after the holder went to $8.55,
# because the knife sharpener in the same video is $7.99. A page with "names" needs each price in its
# caption right after one of these (case does not matter). A page without them keeps the set check.
CAPTION_NAMES = {"car_seat_gap_filler_2pc_black": ["gap filler"], "bike_mirror_2pack_black": ["bike mirror"],
                 "cat-bowl-tilted-steel-stand": ["cat bowl"], "closet-hanger-5tier-black": ["closet hanger"],
                 "cap-carrier-case-black": ["cap case", "cap carrier"], "angel-wing-figurine-white": ["angel"],
                 "manicure_set_18pc_green": ["manicure set"],
                 "windshield_wand_4pad_blue": ["windshield wand", "windshield cleaning wand"],
                 "knife_sharpener_4stage_red": ["knife sharpener"], "remote-organizer-4": ["remote holder"],
                 "tool_roll_14pocket_black": ["wrench roll", "tool roll"], "pants-hanger-multilayer-white": ["pants hanger"],
                 "door_draft_stopper_36in_black": ["draft stopper"], "curtain-lights-100": ["curtain lights"]}
NAME_GAP = 15   # at most this many characters between a name and its price ("bike mirror 2 pack $13.99")
for _k in [k for k in PAGES if k.startswith("ebay-store")]:
    PAGES[_k]["names"] = {i: CAPTION_NAMES[i] for i in PAGES[_k]["items"]}
# Videos made outside compose_video.py whose voice is AI (Kokoro, 2026-11-02): they carry the AI info label too.
AI_VOICED = {f"reels/drafts-2026-11/{v}.mp4" for v in ("brand", "theirs", "inbox", "homes")}
AI_VOICED.add("reels/ads/dropoff/dropoff-girl-dads.mp4")   # AI people and AI voices: the AI info label goes on
AI_VOICED.add("reels/ads/balaclava-3pack/balaclava-3pack-film.mp4")   # AI people, an AI voice (owner "It's perfect", 2026-11-12)
GRAPH = "https://graph.facebook.com/v21.0/"
PAGE_ID = "995117643693711"          # Wavebreak8, read 2026-09-28 (docs/marketing/meta.md)
IG_ID = "17841445624740969"          # wavebreak8
DASHES = ("\u2013", "\u2014")


class Stop(Exception):
    """A gate failed. Nothing was sent."""


# ------------------------------------------------------------------------- records

def product(key):
    if key in PAGES:
        items = [product(k) for k in PAGES[key]["items"]]
        banned = sorted({w for i in items for w in i["honesty"]["banned"]})
        return {"key": key, "page": PAGES[key], "items": items, "honesty": {"banned": banned}}
    if key.startswith("etsy-"):
        rec = next((x for x in json.loads(ETSY.read_text(encoding="utf-8")) if f"etsy-{x['slug']}" == key), None)
        if not rec or rec.get("retired"):
            raise Stop(f"{key} is not a live design in {ETSY.name}")
        import etsy
        if etsy.api(f"/v3/application/listings/{rec['listing_id']}").get("state") != "active":
            raise Stop(f"{key}: Etsy listing {rec['listing_id']} is not active")
        return {"key": key, "etsy": rec, "honesty": {"banned": ETSY_BANS}, "money": {"price": rec["price"]}}
    p = json.loads((PRODUCTS / f"{key}.json").read_text(encoding="utf-8"))
    if p.get("status") != "live":
        raise Stop(f"{key} is not live")
    return p


def photos(p):
    """The listing's own photos as eBay's full-size JPEG (Instagram takes JPEG only). A post may
    use any of them (owner, 2026-10-02), so our explainer card can go out, not the catalog photo.
    An Etsy design's are its listing images as Etsy serves them."""
    if p.get("etsy"):
        import etsy
        got = etsy.api(f"/v3/application/listings/{p['etsy']['listing_id']}/images").get("results") or []
        return [x["url_fullxfull"] for x in got]
    return [g["url"].split("$_")[0] + "$_57.JPG" for g in p["listing"]["gallery"]]


def photo(p):
    return photos(p)[0]


def link(p):
    if p.get("via"):
        return p["via"]["url"]
    if p.get("page"):
        return p["page"]["url"]
    if p.get("etsy"):
        return f"https://www.etsy.com/listing/{p['etsy']['listing_id']}"
    return f"https://www.ebay.com/itm/{p['ebay']['itemId']}"


def where(p):
    """The shop a post sends people to, as its Facebook line names it."""
    page = p.get("via") or p.get("page")
    return page["name"] if page else "Etsy" if p.get("etsy") else "eBay"


def load(path, empty):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else empty


def posted():
    return load(POSTED, {"posts": []})["posts"]


def when(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


# --------------------------------------------------------------------------- gates

def caption_problems(post, p):
    """Everything wrong with this caption for this product. Empty means it may go out."""
    import autonomy
    text = post["caption"]
    low = f" {text.lower()} "
    out = [f"banned for {post['key']}: {w!r}" for w in p["honesty"]["banned"] if w.lower() in low]
    keys = [post["key"]] + [i["key"] for i in p.get("items", [])]
    out += sorted({f"banned: {pat!r} ({why})" for k in keys for pat, why in autonomy.copy_violations(text, k)})
    out += ["an en or em dash" for d in DASHES if d in text]
    # send() adds the closing line itself; one in the caption went out twice on 20 posts (2026-10).
    out += [f"carries the closing line {t!r}, which send() adds" for t in ("Link in bio", "On Etsy:") if t in text]
    prices = re.findall(r"\$(\d+\.\d\d)", text)
    if p.get("page", {}).get("names"):
        out += named_price_problems(text, post["key"], p)
    elif p.get("page"):   # every price named must be one of the page's live prices
        live = {f"{float(price(i)):.2f}" for i in p["items"]}
        out += [f"price ${x} in caption is not the price of any item on {post['key']}" for x in prices if x not in live]
    elif prices != [f"{float(price(p)):.2f}"]:
        out.append(f"price in caption {prices} is not the price on file ${price(p)}")
    return out


def named_price_problems(text, key, p):
    """Each $x.xx in a page caption must come right after a name of one item on the page (its
    page's "names") and equal that item's live price."""
    names = p["page"]["names"]
    item_of = {n.lower(): k for k, ns in names.items() for n in ns}
    live = {i["key"]: f"{float(price(i)):.2f}" for i in p["items"]}
    alts = "|".join(re.escape(n) for n in sorted(item_of, key=len, reverse=True))
    out, last = [], None   # (name, item, where the name ends) of the latest name not yet given a price
    for m in re.finditer(rf"\$(\d+\.\d\d)|\b(?:{alts})", text, re.I):
        if not m.group(1):
            last = (m.group(0), item_of[m.group(0).lower()], m.end())
        elif not last or m.start() - last[2] > NAME_GAP:
            out.append(f"price ${m.group(1)} in caption does not follow the name of an item on {key}"
                       f" (names: {', '.join(sorted(item_of))})")
        elif m.group(1) != live[last[1]]:
            out.append(f"price ${m.group(1)} follows {last[0]!r}, but {last[1]} is ${live[last[1]]}")
        if m.group(1):
            last = None
    return out


def video_price_problems(video):
    """A video that draws prices (the brand videos, the gift page video) keeps the prices it was
    drawn with next to it, <name>.prices.json, written by its render script. Any of them that is no
    longer the item's price on file means the video shows a wrong price: render it again."""
    rec = (HERE / video).with_suffix(".prices.json")
    if not rec.exists():
        return [f"{video} has no {rec.name}: no record of the prices it shows"]
    out = []
    for k, was in json.loads(rec.read_text(encoding="utf-8")).items():
        now = f"{float(price(product(k))):.2f}"
        if now != was:
            out.append(f"{video} shows {k} at ${was}, but its price is now ${now}: render the video again")
    return out


def priced_videos():
    """Videos whose frames carry prices: every page video, the AI voiced ones, and OWNER_VIDEOS."""
    return {v for pg in PAGES.values() for v in pg["videos"]} | AI_VOICED | set(OWNER_VIDEOS)


HASHTAGS_FROM ="2026-10-26"   # owner "Yes 1 to 4", 2026-10-25: 3 to 5 plain hashtags on each Instagram caption


def hashtag_problems(post, p):
    """Every post from HASHTAGS_FROM carries 3 to 5 hashtags: lower-case words, no '#', none banned
    for the product. Instagram only; Facebook captions go without them."""
    import autonomy
    tags = post.get("hashtags")
    if tags is None:
        return [f"no hashtags (3 to 5 on every post from {HASHTAGS_FROM})"] if post["when"] >= HASHTAGS_FROM else []
    out = [] if 3 <= len(tags) <= 5 else [f"{len(tags)} hashtags, not 3 to 5"]
    out += [f"hashtag {t!r} is not one lower-case word without '#'" for t in tags if not re.fullmatch(r"[a-z0-9]+", t)]
    low = f" {' '.join(tags)} "
    out += [f"hashtag banned for {post['key']}: {w!r}" for w in p["honesty"]["banned"] if w.lower().replace(" ", "") in low]
    out += [f"hashtag banned: {pat!r} ({why})" for pat, why in autonomy.copy_violations(" ".join(tags), post["key"])]
    return out


# Two claims a caption may make (owner "Yes all", then "Yes wording", 2026-10-27), each worked out
# at post time and never typed: the store's delivery record, and the last day to order for a
# holiday. A caption asks for them with a token, [delivery record], [deadline Christmas] or
# [deadline Hanukkah], and fill() puts in the line as it reads at send time, or leaves it out when
# it cannot be said today. A typed line is still checked against the same numbers.
CLAIMS_APPROVED = True
TOKEN = re.compile(r"\s*\[(delivery record|deadline (Hanukkah|Christmas))\]")
NEEDED_BY = {"Hanukkah": dt.date(2026, 12, 4), "Christmas": dt.date(2026, 12, 24)}   # first night; Christmas Eve
DEADLINE_SPARE = 2   # eBay's span moves a day or two with the weekday (docs/delivery.md)


def order_by(p, holiday, today=None):
    """The last day to order so eBay's latest date, read live off this listing, still lands by
    NEEDED_BY with DEADLINE_SPARE days to spare. None when it cannot be read or has passed."""
    import clock
    import shipping_policy_apply as SP
    today = today or clock.today()[0]
    r = SP.rendered(p["ebay"]["itemId"]) if p.get("ebay") else None
    if not isinstance(r, tuple) or not r[2]:
        return None   # a colour group shows Browse no dates, so it carries no deadline
    last = NEEDED_BY[holiday] - dt.timedelta(days=(dt.date.fromisoformat(r[2]) - today).days + DEADLINE_SPARE)
    return last if last >= today else None


def deadline_line(p, holiday, today=None):
    d = order_by(p, holiday, today)
    return f"Want it by {holiday}? Order by {d:%B} {d.day}." if d else None


def record_line(days=None):
    """The delivery record in words, or None when order_guard says it cannot be quoted honestly."""
    if days is None:
        import order_guard
        days = order_guard.record_days()
    if not days:
        return None
    ds = [str(x) for x in days]
    return f"Our last {len(ds)} delivered orders arrived {', '.join(ds[:-1])} and {ds[-1]} days after purchase."


def fill(caption, key):
    """The caption with each claim token replaced by its line as of now, or dropped."""
    if not TOKEN.search(caption):
        return caption
    p = product(key) if "[deadline" in caption else None

    def one(m):
        line = record_line() if m.group(1) == "delivery record" else deadline_line(p, m.group(2))
        return f" {line}" if line else ""
    return TOKEN.sub(one, caption).strip()


def claim_problems(post, p):
    text = post["caption"]
    said_record = "orders arrived" in text
    said_deadline = [h for h in NEEDED_BY if h in text and re.search(r"[Oo]rder by", text)]
    if (said_record or said_deadline) and not CLAIMS_APPROVED:
        return ["a delivery record or holiday deadline claim, before the owner approved its wording"]
    out = []
    if said_record and (record_line() or "\0") not in text:
        out.append(f"the delivery record says {record_line()!r} now, not what the caption says")
    for h in said_deadline:
        line = deadline_line(p, h)
        if (line or "\0") not in text:
            out.append(f"the {h} deadline off eBay's live date is {line!r}")
    return out


def price(p):
    """The price on file: the record's, or the one price every colour option shares."""
    opts = (p.get("variants") or {}).get("options") or []
    got = {x["price"] for x in opts} if opts else {p["money"]["price"]}
    if len(got) != 1:
        raise Stop(f"{p['key']} has more than one price {sorted(got)}; a caption states one")
    return got.pop()


# Videos the owner watched and allowed one by one for one product, outside the footage-only Reel rule
# (goal 7). Each is a photo video, so each needs its own yes; the rule itself stays as it is.
OWNER_VIDEOS = {"reels/drafts-2026-11/gap.mp4": "car_seat_gap_filler_2pc_black"}   # "yes second video", 2026-11-02
# "The drop-off", AI people and the real card photo (owner watched it and said "Yes, post as Reel", 2026-11-09)
OWNER_VIDEOS["reels/ads/dropoff/dropoff-girl-dads.mp4"] = "daughter-love-knot-necklace-black-card"
# The 3 pack film, AI people and the real photo of the three masks at the end (owner watched it and said "It's
# perfect", then "I want the balaclava video posted as reel today", 2026-11-12)
OWNER_VIDEOS["reels/ads/balaclava-3pack/balaclava-3pack-film.mp4"] = "funny-face-balaclava-3pack"


def reel_problems(post):
    """A Reel post must be a file this repo made for this exact product (a compose_video.py
    REEL_JOBS job whose record is the post's key, or a video in OWNER_VIDEOS), in the tracked
    reels/ folder."""
    import compose_video
    if not post.get("reel_job") and post["video"] in OWNER_VIDEOS:
        if OWNER_VIDEOS[post["video"]] != post["key"]:
            return [f"{post['video']} was allowed for {OWNER_VIDEOS[post['video']]}, not {post['key']}"]
        return [] if (HERE / post["video"]).exists() else [f"{post['video']} is not in this checkout"]
    job = compose_video.REEL_JOBS.get(post.get("reel_job"))
    out = []
    if not job:
        return [f"reel_job {post.get('reel_job')!r} is not a compose_video.py REEL_JOBS job"]
    if job["record"] != post["key"]:
        out.append(f"reel {post['reel_job']} was made for {job['record']}, not {post['key']}")
    if not (HERE / post["video"]).exists():
        out.append(f"{post['video']} is not in this checkout")
    return out


def page_problems(post, p):
    """A page post is a Reel, and only one the owner allowed for that page, in this checkout."""
    if not post.get("video"):
        return [f"a {post['key']} post is a Reel; photo and carousel posts are for one listing"]
    if post["video"] not in p["page"]["videos"]:
        return [f"{post['video']} is not a video allowed for {post['key']}"]
    return [] if (HERE / post["video"]).exists() else [f"{post['video']} is not in this checkout"]


def via_problems(post, p):
    """A post about one gift that sends people to a page instead of the listing: the page must
    exist, still allow it on the post's date, and carry this gift. On success p gains "via" (the
    page at the gift), which link(), where() and send() use."""
    if not post.get("via"):
        return []
    page = PAGES.get(post["via"])
    if not page or p.get("page") or p.get("etsy"):
        return [f"{post['key']} cannot go via {post['via']!r}"]
    if post["key"] not in page.get("anchors", {}):
        return [f"{post['key']} is not on {post['via']}"]
    if post["when"][:10] > page["via_until"]:
        return [f"posts via {post['via']} end {page['via_until']}"]
    p["via"] = {"url": f"{page['url']}/#{page['anchors'][post['key']]}", "name": page["name"]}
    return []


def carousel_problems(post, p):
    """A carousel must be a compose_carousel.py job made for this exact product, drawn only from the
    listing's own photos, posted with exactly that job's slide addresses, every slide on disk, and
    every word on its slides passing the same checks as a caption (the price on file included)."""
    import compose_carousel
    try:
        j = compose_carousel.job(post["carousel"])
    except FileNotFoundError:
        return [f"carousel {post['carousel']!r} has no job in product data/carousels"]
    out = []
    if j["key"] != post["key"]:
        out.append(f"carousel {post['carousel']} was made for {j['key']}, not {post['key']}")
    own = {g["file"] for g in p["listing"]["gallery"]}
    out += [f"slide {i} uses {s['photo']}, not one of the listing's own photos"
            for i, s in enumerate(j["slides"], 1) if s.get("photo") and s["photo"] not in own]
    if post.get("images") != compose_carousel.urls(post["carousel"]):
        out.append("the post's images are not the job's slide addresses")
    if not 2 <= len(j["slides"]) <= 10:
        out.append(f"{len(j['slides'])} slides; a carousel here has 2 to 10")
    out += [f"slide {i} is not drawn ({post['carousel']}/{i}.jpg missing)" for i in range(1, len(j["slides"]) + 1)
            if not (compose_carousel.OUT / post["carousel"] / f"{i}.jpg").exists()]
    out += [f"on the slides: {x}" for x in caption_problems({"key": post["key"], "caption": compose_carousel.words(j)}, p)]
    return out


def schedule_problems(at, history, gap_min, per_day):
    """Gap since the last post and the day's count, both from the posted record."""
    out = []
    times = sorted(when(h["at"]) for h in history)
    if times and at - times[-1] < dt.timedelta(minutes=gap_min):
        out.append(f"last post {times[-1]:%H:%M} UTC is under {gap_min} minutes ago")
    if sum(t.date() == at.date() for t in times) >= per_day:
        out.append(f"already {per_day} posts on {at.date()} (UTC)")
    return out


REPEAT_DAYS = 7      # one product at most once a week, in fresh words (audit 2026-10-25, owner "Yes all")
REPEAT_RATIO = 0.6   # past captions of one product measured 0.09 to 0.92 alike, median 0.32
# One-off exceptions to the 7-day rule, by post number, each with the owner's words. The fresh-words check still runs.
REPEAT_EXCEPTIONS = {198: 'the drop-off Reel a day after post 192 (owner "Exception, post tomorrow", 2026-11-09)'}


def repeat_problems(post, at, history):
    """The same product too soon, or in words close to one of its earlier posts."""
    import difflib
    mine = [h for h in history if h.get("key") == post["key"] and when(h["at"]) <= at]
    out = []
    if mine and post.get("n") not in REPEAT_EXCEPTIONS and at - max(when(h["at"]) for h in mine) < dt.timedelta(days=REPEAT_DAYS):
        out.append(f"{post['key']} was posted under {REPEAT_DAYS} days before")
    done = {h.get("n") for h in mine}
    olds = [x["caption"] for x in load(BATCH, {"posts": []})["posts"] if x["n"] in done and x["n"] != post["n"]]
    if any(difflib.SequenceMatcher(None, post["caption"].lower(), c.lower()).ratio() > REPEAT_RATIO for c in olds):
        out.append("the caption repeats an earlier post of this product: write it fresh")
    return out


def gates(post, now, history, need_card=True):
    """(product, card) or raise Stop naming every failed gate."""
    p = product(post["key"])
    problems = []
    if charter.frozen(post["key"], "SOCIAL_POST"):
        problems.append(f"{post['key']} is frozen for SOCIAL_POST")
    if charter.dial("SOCIAL_POST")[0] == "never":
        problems.append("the SOCIAL_POST dial reads never")
    if charter.goal("meta-clicks").get("stopped"):
        problems.append("Wavebreak8 posts stopped on " + charter.goal("meta-clicks")["stopped"] + " (charter goal 7)")
    if p.get("etsy") and charter.goal("etsy-first-sale").get("stopped"):
        problems.append("Etsy posts stopped on " + charter.goal("etsy-first-sale")["stopped"] + " (charter goal 9)")
    if p.get("page"):
        problems += page_problems(post, p)
    elif post.get("video"):
        problems += reel_problems(post)
    elif post.get("carousel"):
        problems += carousel_problems(post, p)
    elif post.get("image") not in photos(p):
        problems.append("the photo is not one of the listing's own photos")
    if post.get("video") in priced_videos():
        problems += video_price_problems(post["video"])
    problems += via_problems(post, p)
    problems += caption_problems(post, p)
    problems += claim_problems(post, p)
    problems += hashtag_problems(post, p)
    problems += repeat_problems(post, now, history)
    problems += schedule_problems(now, history, charter.limit("social_post_min_gap_minutes"),
                                  charter.limit("social_posts_max_per_day"))
    card = None
    if need_card:
        import tickets
        try:
            card = tickets.check("SOCIAL_POST", post["key"], **card_fields(post))
        except tickets.TicketError as e:
            problems.append(str(e))
    if problems:
        raise Stop(f"post {post['n']} {post['key']}: " + "; ".join(problems))
    return p, card


def ai_label(post):
    """True when the post's Reel carries an AI voice: Meta asks for its "AI info" label on
    realistic AI audio, so the label is set from the job itself, never from a flag that can be
    forgotten in the batch."""
    if post.get("video") in AI_VOICED:
        return True
    if not post.get("reel_job"):
        return False
    import compose_video
    return bool((compose_video.REEL_JOBS.get(post["reel_job"]) or {}).get("voice"))


def card_fields(post):
    media = ({"video": post["video"]} if post.get("video") else
             {"carousel": post["carousel"]} if post.get("carousel") else {"image": post["image"]})
    return {"when": post["when"], "caption": post.get("_raw", post["caption"]), **media,
            **({"ai_label": True} if ai_label(post) else {})}


# ------------------------------------------------------------------------------ Meta

def token():
    t = os.environ.get("META_PAGE_TOKEN")
    if not t:
        raise Stop("META_PAGE_TOKEN is not in this environment")
    return t


def call(method, path, **params):
    import requests
    params["access_token"] = token()
    r = requests.request(method, GRAPH + path, params=params if method == "GET" else None,
                         data=None if method == "GET" else params, timeout=60)
    body = r.json() if r.content else {}
    if r.status_code >= 400 or "error" in body:
        raise RuntimeError(f"Meta {method} {path}: {(body.get('error') or {}).get('message') or r.status_code}")
    return body


def _head(text):
    """A caption's first 60 characters, spaces squeezed: what a live post is matched on."""
    return " ".join((text or "").split())[:60]


def live_heads():
    """The opening of every recent post actually live on the Page and on Instagram, read from
    Meta. The posting record alone is not enough: on 2026-09-30 a run posted post 1 a second
    time and saved no record (its checkout most likely held an old record), so the record
    said nothing was wrong while two copies were live."""
    fb = call("GET", f"{PAGE_ID}/posts", fields="message", limit=50).get("data") or []
    ig = call("GET", f"{IG_ID}/media", fields="caption", limit=50).get("data") or []
    return {_head(x.get("message")) for x in fb} | {_head(x.get("caption")) for x in ig}


def ig_quota():
    """(used, allowed) Instagram posts in the last 24 hours, from Meta itself."""
    d = (call("GET", f"{IG_ID}/content_publishing_limit", fields="quota_usage,config")
         .get("data") or [{}])[0]
    return int(d.get("quota_usage") or 0), int((d.get("config") or {}).get("quota_total") or 0)


def upload(url, path):
    """Send a local video to Meta's upload host in one piece (offset 0, whole file)."""
    import requests
    data = Path(path).read_bytes()
    r = requests.post(url, data=data, timeout=300,
                      headers={"Authorization": f"OAuth {token()}", "offset": "0",
                               "file_size": str(len(data))})
    body = r.json() if r.content else {}
    if r.status_code >= 400 or "error" in body:
        raise RuntimeError(f"Meta upload {url.split('/')[2]}: {(body.get('error') or {}).get('message') or r.status_code}")


def fb_reel(post, p, ai=False):
    """A Facebook Page Reel from the local file: start, upload, finish, then wait for it."""
    vid = call("POST", f"{PAGE_ID}/video_reels", upload_phase="start")["video_id"]
    upload(f"https://rupload.facebook.com/video-upload/v21.0/{vid}", HERE / post["video"])
    call("POST", f"{PAGE_ID}/video_reels", upload_phase="finish", video_id=vid, video_state="PUBLISHED",
         description=f"{post['caption']}\n\nOn {where(p)}: {link(p)}", **({"is_ai_generated": "true"} if ai else {}))
    for _ in range(60):
        st = call("GET", vid, fields="status").get("status") or {}
        if st.get("video_status") in ("ready", "published") or \
                (st.get("publishing_phase") or {}).get("status") == "complete":
            return vid
        if st.get("video_status") == "error":
            raise RuntimeError(f"Facebook Reel {vid} failed processing: {st}")
        time.sleep(5)
    raise RuntimeError(f"Facebook Reel {vid} was still processing after 5 minutes")


def wait_ig(cid, note=""):
    """An Instagram container must finish before it can publish (a Reel takes longer)."""
    for _ in range(60):
        if call("GET", cid, fields="status_code").get("status_code") == "FINISHED":
            return
        time.sleep(5)
    raise RuntimeError(f"Instagram container {cid} never finished{note}")


def fb_carousel(post, p):
    """A Facebook Page post with every slide attached: each slide uploaded unpublished, then one
    feed post carrying them all and the eBay link."""
    ids = [call("POST", f"{PAGE_ID}/photos", url=u, published="false")["id"] for u in post["images"]]
    fb = call("POST", f"{PAGE_ID}/feed", message=f"{post['caption']}\n\nOn {where(p)}: {link(p)}",
              attached_media=json.dumps([{"media_fbid": i} for i in ids]))
    return fb["id"]


def send(post, p):
    """Facebook first, then Instagram. Returns the record, read back from Meta."""
    # Instagram captions carry no link. The bio carries the eBay shop and, since 2026-10-27 (owner
    # "Done items 1 to 3"), the Etsy shop as well.
    page = p.get("via") or p.get("page")
    tail = (f"Link in bio: {page['name']}." if page else
            "Link in bio: our Etsy shop." if p.get("etsy") else "Link in bio: all our items on eBay, newest first.")
    ig_caption = f"{post['caption']}\n\n{tail}"
    if post.get("hashtags"):
        ig_caption += "\n\n" + " ".join("#" + t for t in post["hashtags"])
    ai = ai_label(post)
    if post.get("video"):
        fb_id = fb_reel(post, p, ai)
        ig = call("POST", f"{IG_ID}/media", media_type="REELS", upload_type="resumable",
                  caption=ig_caption, share_to_feed="true", **({"is_ai_generated": "true"} if ai else {}))
        upload(f"https://rupload.facebook.com/ig-api-upload/v21.0/{ig['id']}", HERE / post["video"])
    elif post.get("carousel"):
        fb_id = fb_carousel(post, p)
        kids = [call("POST", f"{IG_ID}/media", image_url=u, is_carousel_item="true")["id"] for u in post["images"]]
        for k in kids:
            wait_ig(k)
        ig = call("POST", f"{IG_ID}/media", media_type="CAROUSEL", children=",".join(kids), caption=ig_caption)
    else:
        fb = call("POST", f"{PAGE_ID}/photos", url=post["image"],
                  caption=f"{post['caption']}\n\nOn {where(p)}: {link(p)}")
        fb_id = fb.get("post_id") or fb["id"]
        ig = call("POST", f"{IG_ID}/media", image_url=post["image"], caption=ig_caption)
    wait_ig(ig["id"], f"; Facebook post {fb_id} IS live")
    ig_id = call("POST", f"{IG_ID}/media_publish", creation_id=ig["id"])["id"]
    fb_url = call("GET", fb_id, fields="permalink_url").get("permalink_url")
    ig_url = call("GET", ig_id, fields="permalink").get("permalink")
    if not (fb_url and ig_url):
        raise RuntimeError(f"read-back failed: facebook {fb_url}, instagram {ig_url}")
    if ai and call("GET", ig_id, fields="is_ai_generated").get("is_ai_generated") is not True:
        raise RuntimeError(f"Instagram {ig_url} IS live WITHOUT the AI info label: add it in the app now")
    return {"n": post["n"], "key": post["key"], "at": dt.datetime.now(dt.timezone.utc).isoformat(),
            "tests": post.get("tests"), "facebook": {"id": fb_id, "url": fb_url},
            "instagram": {"id": ig_id, "url": ig_url}, **({"ai_label": True} if ai else {})}


def _utc(d):
    return int(dt.datetime(d.year, d.month, d.day, tzinfo=dt.timezone.utc).timestamp())


def is_reel(h):
    return "/reel/" in h["facebook"].get("url", "")


def comment_targets(history, specs, since):
    """(label, Facebook object id, Instagram media id) for every post made since `since` that is still
    up, then every ad in the ad specs. An ad's comments sit on its own hidden post, which only its
    creative names, so ads are read through meta_ad."""
    out = []
    for h in history:
        if when(h["at"]) >= since:
            out.append((f"post {h['n']} {h['key']}",
                        None if h.get("deleted") else (h.get("facebook") or {}).get("id"),
                        None if h.get("instagram_gone") else (h.get("instagram") or {}).get("id")))
    for name, creative in specs:
        import meta_ad
        c = meta_ad.get(creative, fields="effective_object_story_id,effective_instagram_media_id")
        out.append((f"ad {name}", c.get("effective_object_story_id"), c.get("effective_instagram_media_id")))
    return out


def comments(days=30):
    """Print every comment found, newest target last; return how many. Read-only. A post Meta will not
    read is named, never skipped silently."""
    since = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)
    specs = [(a["name"], a["creative_id"]) for f in sorted((HERE / "reels" / "ads").glob("*/meta_spec.json"))
             for a in json.loads(f.read_text(encoding="utf-8"))["ads"] if a.get("creative_id")]
    targets = comment_targets(load(POSTED, {"posts": []})["posts"], specs, since)
    n = unread = 0
    for label, fb, ig in targets:
        for where, oid, fields, text, who in (("Facebook", fb, "message,created_time,from", "message", "from"),
                                              ("Instagram", ig, "text,timestamp,username", "text", "username")):
            if not oid:
                continue
            try:
                rows = call("GET", f"{oid}/comments", fields=fields, limit=100)["data"]
            except RuntimeError as e:
                unread += 1
                print(f"COULD NOT READ {label} on {where}: {e}")
                continue
            for r in rows:
                n += 1
                name = r.get(who)
                name = name.get("name") if isinstance(name, dict) else name
                print(f"{label} | {where} | {r.get('created_time') or r.get('timestamp')} | {name or 'name hidden'} | "
                      f"{r.get(text)!r} | comment id {r['id']}")
    print(f"{n} comment(s) on {len(targets)} post(s) and ad(s) of the last {days} days"
          + (f"; {unread} could not be read" if unread else "") + ". To answer: python comment_reply.py (plain replies need no yes since 2026-11-16).")
    return n


def stats(since, until, keep=None, memo=None):
    """Clicks and views for the UTC days since <= day < until, read live from Meta. keep(h), if
    given, limits the posts read (bio taps stay account-wide: Instagram never ties them to a post).
    clicks: link clicks on the Facebook posts made in those days, plus the Instagram bio link
    taps in those days (Instagram captions carry no link, so the bio is its only click).
    views: each of those posts' own views, Facebook and Instagram. A Facebook post's clicks are
    lifetime, so a click lands in the window its post was made in, not the day it happened.
    gone: posts marked removed (`deleted` on Facebook, `instagram_gone` on Instagram). Meta keeps
    no numbers for a removed post, and one read of it made goal 7 unreadable (Instagram post 7,
    2026-10-02), so it is skipped and counted here, never guessed."""
    def one(h):
        """(Facebook link clicks, Facebook views, Instagram views) for one post. With a memo, a
        post already read in this reading is not read again: goal 7 asks for the total and then for
        two 28-day stretches of the same posts, which read every early post twice (2026-11-10: 95 s
        of the daily message)."""
        if memo is None:
            return read_one(h)
        key = ((h.get("facebook") or {}).get("id"), (h.get("instagram") or {}).get("id"),
               bool(h.get("deleted")), bool(h.get("instagram_gone")))
        if key not in memo:
            memo[key] = read_one(h)
        return memo[key]

    def read_one(h):
        fb_clicks = fb_views = ig_views = lost = 0
        if h.get("deleted"):
            pass
        elif is_reel(h):
            # A Facebook Reel is a video object: its numbers are video_insights, and a Reel
            # carries no link to click (2026-10-01: /insights on it read "(#100) nonexisting field").
            fb = {x["name"]: x["values"][0]["value"] for x in call(
                "GET", f"{h['facebook']['id']}/video_insights")["data"]}
            fb_views += int(fb.get("fb_reels_total_plays") or 0)
        else:
            try:
                fb = {x["name"]: x["values"][0]["value"] for x in call(
                    "GET", f"{h['facebook']['id']}/insights",
                    metric="post_clicks_by_type,post_media_view")["data"]}
            except RuntimeError:
                # Removed outside meta_post.py (post 122, 2026-11-04: by hand or by Facebook),
                # so no `deleted` mark. Gone only if the Page's own list for that hour lacks
                # it; a post still listed re-raises, so a lost permission is never read as gone.
                at = int(dt.datetime.fromisoformat(h["at"]).timestamp())
                listed = call("GET", f"{PAGE_ID}/posts", fields="id", limit=100,
                              since=at - 3600, until=at + 3600).get("data") or []
                if h["facebook"]["id"] in {x["id"] for x in listed}:
                    raise
                fb, lost = {}, 1
            fb_clicks += int((fb.get("post_clicks_by_type") or {}).get("link clicks") or 0)
            fb_views += int(fb.get("post_media_view") or 0)
        if not h.get("instagram_gone"):
            try:
                ig = call("GET", f"{h['instagram']['id']}/insights", metric="views")["data"]
                ig_views += int(ig[0]["values"][0]["value"] or 0)
            except RuntimeError:
                # Removed by hand (post 151, 2026-11-08: its listing was live again, so social_sync
                # never marked it). Same test as Facebook: gone only if the account's own list for
                # that hour lacks it.
                at = int(dt.datetime.fromisoformat(h["at"]).timestamp())
                listed = call("GET", f"{IG_ID}/media", fields="id", limit=100,
                              since=at - 3600, until=at + 3600).get("data") or []
                if h["instagram"]["id"] in {x["id"] for x in listed}:
                    raise
                lost += 1
        return fb_clicks, fb_views, ig_views, lost

    hs = [h for h in posted() if since <= dt.datetime.fromisoformat(h["at"]).date() < until
          and (keep is None or keep(h))]
    n, gone = len(hs), sum(bool(h.get("deleted")) + bool(h.get("instagram_gone")) for h in hs)
    # 8 posts side by side: one at a time this was about a minute of the daily message (2026-10-17).
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(8) as pool:
        fb_clicks, fb_views, ig_views, found = (sum(c) for c in zip((0, 0, 0, 0), *pool.map(one, hs)))
    gone += found
    bio, day = 0, since
    while day < until:          # Meta reads at most 30 days per call
        end = min(day + dt.timedelta(days=30), until)
        d = call("GET", f"{IG_ID}/insights", metric="website_clicks", period="day",
                 metric_type="total_value", since=_utc(day), until=_utc(end))["data"]
        bio += int(d[0]["total_value"]["value"] or 0)
        day = end
    return {"posts": n, "clicks": fb_clicks + bio, "views": fb_views + ig_views,
            "fb_clicks": fb_clicks, "bio_taps": bio, "fb_views": fb_views, "ig_views": ig_views,
            "gone": gone}


def gone_note(s):
    """The words that go beside any total that leaves out a removed post."""
    n = s.get("gone") or 0
    return (f" ({n} removed post{'s' if n > 1 else ''} not counted: Meta keeps no numbers for a "
            f"removed post)") if n else ""


def first_post():
    days = [dt.datetime.fromisoformat(h["at"]).date() for h in posted()]
    return min(days) if days else None


# -------------------------------------------------------------------------- commands

def cmd_stats(since=None, by_format=False):
    since = dt.date.fromisoformat(since) if since else first_post()
    if not since:
        print("No post yet.")
        return 0
    until = dt.datetime.now(dt.timezone.utc).date() + dt.timedelta(days=1)
    s = stats(since, until)
    print(f"Since {since}, {s['posts']} post(s): {s['clicks']} clicks ({s['fb_clicks']} Facebook "
          f"link, {s['bio_taps']} Instagram bio link), {s['views']} views ({s['fb_views']} "
          f"Facebook, {s['ig_views']} Instagram){gone_note(s)}")
    if by_format:   # owner "Yes, start it", 2026-11-07: should posts lean toward Facebook's one-tap link?
        for name, keep in (("Reels", is_reel), ("Feed posts (carousels and photos)", lambda h: not is_reel(h))):
            f = stats(since, until, keep)
            print(f"  {name}: {f['posts']} post(s), {f['fb_clicks']} Facebook link clicks, {f['fb_views']} "
                  f"Facebook views, {f['ig_views']} Instagram views{gone_note(f)}")
        print("  Instagram bio taps are counted for the whole account, never per post or format.")
    return 0


def cmd_check():
    d = call("GET", "debug_token", input_token=token()).get("data") or {}
    me = call("GET", "me", fields="id,name,instagram_business_account{id,username,media_count}")
    ig = me.get("instagram_business_account") or {}
    left = dt.datetime.fromtimestamp(d.get("data_access_expires_at") or 0, dt.timezone.utc)
    ok = d.get("is_valid") and me.get("id") == PAGE_ID and ig.get("id") == IG_ID
    print(f"META KEY {'valid' if ok else 'NOT USABLE'}: page {me.get('name')} {me.get('id')}, "
          f"instagram {ig.get('username')} ({ig.get('media_count')} posts), "
          f"data access until {left:%Y-%m-%d}")
    return 0 if ok else 1


SLOTS_UTC = (15,)   # the hours a post may be set for: one a day at 15:00 UTC since 2026-11-10 (owner "Yes,
#   stop all four"). Since 2026-11-18 no post goes out at all: the owner stopped the Wavebreak8 daily post
#   (charter goal 7 "stopped", social_posts_max_per_day 0) and every post is refused; the slot stays for the day it returns. The posting routine runs only after these
#   hours, so a post set for another hour would wait a day and then be dropped as missed.


def open_slots(now, posts, days=1):
    """The slots from `now` to the end of the UTC day `days` after it that hold no post (a dropped
    post does not hold a slot), oldest first."""
    held = {when(x["when"]) for x in posts if not x.get("dropped")}
    last = (now + dt.timedelta(days=days)).date()
    out, day = [], now.date()
    while day <= last:
        for h in SLOTS_UTC:
            t = dt.datetime(day.year, day.month, day.day, h, tzinfo=dt.timezone.utc)
            if t > now and t not in held:
                out.append(t)
        day += dt.timedelta(days=1)
    return out


def cmd_slots():
    """What the carousel routine asks first: is there a slot to fill at all? Code decides, so on a
    day when Reels already fill the queue the routine stops after one command (2026-11-10)."""
    now = dt.datetime.now(dt.timezone.utc)
    empty = open_slots(now, load(BATCH, {"posts": []})["posts"])
    for t in empty:
        print(f"EMPTY SLOT {t:%Y-%m-%dT%H:%M:%SZ}")
    print("Every slot is filled." if not empty else f"{len(empty)} empty slot(s) to the end of tomorrow (UTC).")
    return 0


def cmd_plan(propose):
    b = load(BATCH, None)
    if not b:
        raise Stop(f"no batch at {BATCH.relative_to(HERE)}")
    done = {h["n"] for h in posted()}       # as cmd_due: dropped and already-made posts are not re-run
    posts = sorted((x for x in b["posts"] if x["n"] not in done and not x.get("dropped")), key=lambda x: x["when"])
    sim, bad = list(posted()), []
    for post in posts:
        at = when(post["when"])
        post = dict(post, caption=fill(post["caption"], post["key"]), _raw=post["caption"])
        if (at.hour, at.minute) not in {(h, 0) for h in SLOTS_UTC}:
            bad.append(f"post {post['n']} is set for {at:%H:%M} UTC, which is not a slot "
                       f"({', '.join(f'{h:02d}:00' for h in SLOTS_UTC)} UTC): the posting routine runs only after a slot")
            continue
        try:
            p, _ = gates(post, at, sim, need_card=False)
        except Stop as e:
            bad.append(str(e))
            continue
        sim.append({"at": post["when"], "key": post["key"], "n": post["n"]})
        print(f"[{post['n']}] {at:%a %d %b %H:%M} UTC  {post['key']}  tests: {post.get('tests')}\n"
              f"    {post['caption']}\n    {'video ' + post['video'] if post.get('video') else 'carousel ' + post['carousel'] if post.get('carousel') else 'photo ' + post['image']}\n    link  {link(p)}")
    if bad:
        print("\nREFUSED:\n  " + "\n  ".join(bad))
        return 1
    print(f"\n{len(posts)} posts, every gate passed.")
    if propose:
        import tickets
        for post in posts:
            c = tickets.propose("SOCIAL_POST", post["key"], card_fields(post),
                                f"post {post['n']}, {post['when']}, tests {post.get('tests')}")
            print(f"card {c['id']} for post {post['n']}")
    return 0


def cmd_due(commit):
    b = load(BATCH, {"posts": []})
    now = dt.datetime.now(dt.timezone.utc)
    done = {h["n"] for h in posted() if h.get("batch") == b.get("id")}
    ready = [x for x in sorted(b["posts"], key=lambda x: x["when"])
             if x["n"] not in done and when(x["when"]) <= now and not x.get("dropped")]
    if ready:
        live = live_heads()
        for x in [x for x in ready if _head(x["caption"]) in live]:
            print(f"ALREADY LIVE on Meta, not posted again: post {x['n']} {x['key']} "
                  f"(its record is missing from {POSTED.name})")
        ready = [x for x in ready if _head(x["caption"]) not in live]
    if not ready:
        print("Nothing due.")
        return 0
    # One post a run and one run a slot, so a missed run used to push every later post one slot back
    # (2026-10-25: the mop Reel set for 20:00 would have gone out at 01:00). The newest due post goes;
    # the older ones missed their slot and are dropped, which --commit writes to the batch.
    post, missed = ready[-1], ready[:-1]
    for x in missed:
        print(f"MISSED its slot, dropped: post {x['n']} {x['key']} ({x['when']}), so post {post['n']} keeps its own")
    auto = charter.dial("SOCIAL_POST")[0] == "auto"
    post = dict(post, caption=fill(post["caption"], post["key"]), _raw=post["caption"])
    p, card = gates(post, now, posted(), need_card=not auto)
    if auto:   # an approved card still gets used up, so it does not linger as "approved, not done"
        import tickets
        try:
            card = tickets.check("SOCIAL_POST", post["key"], **card_fields(post))
        except tickets.TicketError:
            card = None
    cid = card["id"] if card else None
    used, allowed = ig_quota()
    if allowed and used >= allowed:
        raise Stop(f"Instagram quota used: {used} of {allowed} in 24 hours")
    print(f"DUE post {post['n']} {post['key']} (card {cid or 'none, dial auto'}, {len(ready) - 1} more due after it)")
    if not commit:
        print("DRY RUN. Nothing sent.")
        return 0
    import journal
    import tickets
    if missed:
        for x in b["posts"]:
            if x in missed:
                x["dropped"] = f"{now:%Y-%m-%d}: missed its slot {x['when']}; post {post['n']} went in its place"
        BATCH.write_text(json.dumps(b, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    rec = dict(send(post, p), batch=b.get("id"), card=cid)
    data = load(POSTED, {"posts": []})
    data["posts"].append(rec)
    POSTED.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    if card:
        tickets.redeem(cid)
    journal.record("SOCIAL_POST", post["key"], f"posted batch {b.get('id')} post {post['n']}",
                   f"owner-approved weekly batch, card {cid}" if card else "SOCIAL_POST dial auto, every other gate passed",
                   f"python meta_post.py delete {post['n']}  (Facebook only; Instagram by hand)",
                   after=rec, metric="meta_clicks", window_days=14, play=post.get("tests"))
    print(f"POSTED {rec['facebook']['url']}\n       {rec['instagram']['url']}")
    # Instagram's API cannot add a link sticker, so a person shares the post to the Story and adds
    # this link by hand: the bio link opens the whole store, not this product (owner "Yes all", 2026-10-14).
    print(f"STORY  {link(p)}")
    print("Commit product data/meta_posted.json, tickets.jsonl and the journal to master.")
    return 0


def cmd_delete(n):
    data = load(POSTED, {"posts": []})
    rec = next((h for h in data["posts"] if str(h["n"]) == str(n) and not h.get("deleted")), None)
    if not rec:
        raise Stop(f"no live post {n} on record")
    call("DELETE", rec["facebook"]["id"])
    rec["deleted"] = dt.datetime.now(dt.timezone.utc).isoformat()
    POSTED.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    print(f"Deleted the Facebook post. Instagram has no API delete: remove {rec['instagram']['url']} by hand.")
    return 0


def selftest():
    ok = True

    def want(label, cond):
        nonlocal ok
        print(f"  {label} {'OK' if cond else 'FAIL'}")
        ok = ok and bool(cond)

    p = product("remote-organizer-4")
    rp = f"${float(price(p)):.2f}"
    good = {"n": 1, "key": "remote-organizer-4", "image": photo(p), "when": "2026-09-29T15:00:00Z",
            "caption": f"Four remotes, one spot. Remotes not included. {rp} on eBay."}
    want("a clean caption at the price on file passes", caption_problems(good, p) == [])
    old = dt.datetime(2026, 11, 1, tzinfo=dt.timezone.utc)
    hist = [{"n": 1, "key": "k", "at": "2026-10-31T15:00:00+00:00", "facebook": {"id": "f1"}, "instagram": {"id": "i1"}},
            {"n": 2, "key": "k", "at": "2026-11-02T15:00:00+00:00", "facebook": {"id": "f2"}, "instagram": {"id": "i2"},
             "deleted": True},
            {"n": 3, "key": "k", "at": "2026-11-03T15:00:00+00:00", "facebook": {"id": "f3"}, "instagram": {"id": "i3"},
             "instagram_gone": True}]
    want("comments are read only on posts inside the window, and never on a removed post",
         comment_targets(hist, [], old) == [("post 2 k", None, "i2"), ("post 3 k", "f3", None)])
    want("a word the product bans is caught",
         any("white" in x for x in caption_problems(dict(good, caption="White. $7.99"), p)))
    want("a wrong price is caught", caption_problems(dict(good, caption="Remotes. $6.99"), p) != [])
    want("an em dash is caught",
         "an en or em dash" in caption_problems(dict(good, caption="One spot \u2014 $7.99"), p))
    want("the delivery record reads as approved", record_line([7, 8, 13])
         == "Our last 3 delivered orders arrived 7, 8 and 13 days after purchase.")
    want("no record line when the record cannot be quoted", record_line([]) is None)
    want("a caption with neither claim is untouched", claim_problems(good, p) == [])
    real = globals()["record_line"], globals()["deadline_line"]
    try:
        globals()["record_line"] = lambda days=None: "Our last 3 delivered orders arrived 7, 8 and 13 days after purchase."
        globals()["deadline_line"] = lambda p, h, today=None: None if h == "Hanukkah" else "Want it by Christmas? Order by December 6."
        want("tokens fill with today's lines", fill("Four remotes. [delivery record] [deadline Christmas] $7.99", "remote-organizer-4")
             == "Four remotes. Our last 3 delivered orders arrived 7, 8 and 13 days after purchase. Want it by Christmas? Order by December 6. $7.99")
        want("a claim that cannot be made today is left out cleanly",
             fill("Four remotes. [deadline Hanukkah] $7.99", "remote-organizer-4") == "Four remotes. $7.99")
        globals()["record_line"] = lambda days=None: None
        want("a filled caption with a wrong record is refused", claim_problems(
            dict(good, caption="Our last 3 delivered orders arrived 1, 2 and 3 days after purchase. $7.99"), p) != [])
    finally:
        globals()["record_line"], globals()["deadline_line"] = real
    noon = dt.datetime(2026, 11, 11, 12, tzinfo=dt.timezone.utc)
    q = [{"when": "2026-11-11T15:00:00Z"}, {"when": "2026-11-12T15:00:00Z", "dropped": "x"}]
    want("a filled slot is not open, a dropped post leaves its slot open, and a passed slot is never offered",
         [f"{t:%m-%d %H}" for t in open_slots(noon, q)] == ["11-12 15"]
         and open_slots(noon + dt.timedelta(hours=4), q[:1]) == [dt.datetime(2026, 11, 12, 15, tzinfo=dt.timezone.utc)]
         and open_slots(noon, q[:1] + [{"when": "2026-11-12T15:00:00Z"}]) == [])
    want("the slots are the charter's posts a day", charter.limit("social_posts_max_per_day") in (0, len(SLOTS_UTC)))
    at = dt.datetime(2026, 9, 29, 15, tzinfo=dt.timezone.utc)
    hist = [{"at": "2026-09-29T14:30:00+00:00"}]
    want("30 minutes after the last post is refused", schedule_problems(at, hist, 60, 3) != [])
    want("61 minutes after is fine",
         schedule_problems(at, [{"at": "2026-09-29T13:59:00+00:00"}], 60, 3) == [])
    three = [{"at": f"2026-09-29T0{h}:00:00+00:00"} for h in (1, 3, 5)]
    want("a fourth post in one day is refused", schedule_problems(at, three, 60, 3) != [])
    week = [{"at": "2026-09-25T15:00:00+00:00", "key": "remote-organizer-4", "n": 0}]
    want("the same product 4 days later is refused", repeat_problems(good, at, week) != [])
    want("8 days later is fine", repeat_problems(good, at, [dict(week[0], at="2026-09-21T15:00:00+00:00")]) == [])
    want("the photo is the listing's first photo as a JPEG", photo(p).endswith("$_57.JPG"))
    try:
        gates(dict(good, image="https://x/y.jpg"), at, [], need_card=False)
        want("a photo that is not the listing's own is refused", False)
    except Stop as e:
        want("a photo that is not the listing's own is refused", "own photos" in str(e))
    try:
        gates(good, at, [], need_card=True)
        want("no approved card means no post", False)
    except Stop as e:
        want("no approved card means no post", "card" in str(e))
    hanger = product("closet-hanger-5tier-black")
    car = {"n": 50, "key": "closet-hanger-5tier-black", "carousel": "closet-hanger-1", "when": "2026-10-04T17:00:00Z",
           "caption": "x", "images": __import__("compose_carousel").urls("closet-hanger-1")}
    want("a carousel drawn for this product from its own photos passes", carousel_problems(car, hanger) == [])
    want("a carousel made for another product is refused",
         any("was made for" in x for x in carousel_problems(dict(car, key="remote-organizer-4"), p)))
    import unittest.mock as um
    recs = [{"at": "2026-10-02T15:08:08+00:00", "facebook": {"id": "fb7", "url": "p"},
             "instagram": {"id": "ig7"}, "instagram_gone": "2026-10-02"},
            {"at": "2026-10-02T16:00:00+00:00", "facebook": {"id": "fb8", "url": "p"},
             "instagram": {"id": "ig8"}, "deleted": "2026-10-02"}]
    asked = []

    def meta(method, path, **k):
        asked.append(path)
        if path.startswith(IG_ID):
            return {"data": [{"total_value": {"value": 0}}]}
        if path.startswith("fb"):
            return {"data": [{"name": "post_media_view", "values": [{"value": 4}]}]}
        return {"data": [{"values": [{"value": 5}]}]}
    me = sys.modules[__name__]
    with um.patch.object(me, "posted", return_value=recs), um.patch.object(me, "call", side_effect=meta):
        s = stats(dt.date(2026, 10, 2), dt.date(2026, 10, 3))
        reels = stats(dt.date(2026, 10, 2), dt.date(2026, 10, 3), keep=is_reel)
    want("a format filter leaves out posts of the other format", (reels["posts"], reels["gone"]) == (0, 0))
    want("a removed post's numbers are never asked for, and the total says it is left out",
         "ig7/insights" not in asked and "fb8/insights" not in asked and s["gone"] == 2
         and (s["fb_views"], s["ig_views"]) == (4, 5) and "2 removed posts not counted" in gone_note(s))
    lost = [{"at": "2026-10-27T12:20:39+00:00", "facebook": {"id": "fb9", "url": "p"}, "instagram": {"id": "ig9"}}]

    def meta3(listed):
        def f(method, path, **k):
            if path == "fb9/insights":
                raise RuntimeError("Meta GET fb9/insights: Unsupported get request.")
            if path == f"{PAGE_ID}/posts":
                return {"data": [{"id": "fb9"}] if listed else []}
            return meta(method, path, **k)
        return f
    with um.patch.object(me, "posted", return_value=lost), um.patch.object(me, "call", side_effect=meta3(False)):
        s = stats(dt.date(2026, 10, 27), dt.date(2026, 10, 28))
    want("a Facebook post removed outside this tool is counted as removed, its Instagram views kept",
         s["gone"] == 1 and s["ig_views"] == 5)
    try:
        with um.patch.object(me, "posted", return_value=lost), um.patch.object(me, "call", side_effect=meta3(True)):
            stats(dt.date(2026, 10, 27), dt.date(2026, 10, 28))
        want("a post the Page still lists is never read as removed", False)
    except RuntimeError:
        want("a post the Page still lists is never read as removed", True)

    def meta4(listed):
        def f(method, path, **k):
            if path == "ig9/insights":
                raise RuntimeError("Meta GET ig9/insights: Unsupported get request.")
            if path == f"{IG_ID}/media":
                return {"data": [{"id": "ig9"}] if listed else []}
            return meta(method, path, **k)
        return f
    with um.patch.object(me, "posted", return_value=lost), um.patch.object(me, "call", side_effect=meta4(False)):
        s = stats(dt.date(2026, 10, 27), dt.date(2026, 10, 28))
    want("an Instagram post removed by hand is counted as removed, its Facebook views kept",
         s["gone"] == 1 and s["fb_views"] == 4)
    try:
        with um.patch.object(me, "posted", return_value=lost), um.patch.object(me, "call", side_effect=meta4(True)):
            stats(dt.date(2026, 10, 27), dt.date(2026, 10, 28))
        want("an Instagram post the account still lists is never read as removed", False)
    except RuntimeError:
        want("an Instagram post the account still lists is never read as removed", True)
    import compose_video
    sent = []

    def meta2(method, path, **k):
        sent.append((method, path, k))
        if k.get("upload_phase") == "start":
            return {"video_id": "v1"}
        if k.get("fields") == "status":
            return {"status": {"video_status": "ready"}}
        if k.get("fields") == "status_code":
            return {"status_code": "FINISHED"}
        if k.get("fields") == "is_ai_generated":
            return {"is_ai_generated": labelled}
        return {"id": "x1", "permalink_url": "u", "permalink": "u"}
    reel = {"n": 9, "key": "travel-underwear-bag-yellow", "video": "reels/x.mp4", "reel_job": "bag_yellow_full3",
            "caption": "c", "when": "2026-10-27T20:00:00Z"}
    jobs = dict(compose_video.REEL_JOBS, _voiced=dict(compose_video.REEL_JOBS["bag_yellow_full3"], voice={"lines": []}))
    with um.patch.object(me, "call", side_effect=meta2), um.patch.object(me, "upload"), \
            um.patch.object(me, "link", return_value="l"), um.patch.object(compose_video, "REEL_JOBS", jobs):
        labelled = True
        send(reel, {})
        plain = [k for _, _, k in sent if "is_ai_generated" in k]
        sent.clear()
        rec = send(dict(reel, reel_job="_voiced"), {})
        flagged = [k for m, _, k in sent if m == "POST" and k.get("is_ai_generated") == "true"]
        want("a Reel without a voice carries no AI label; a voiced one sets it on Facebook and Instagram",
             plain == [] and len(flagged) == 2 and rec.get("ai_label") is True
             and card_fields(dict(reel, reel_job="_voiced")).get("ai_label") is True)
        labelled = False
        try:
            send(dict(reel, reel_job="_voiced"), {})
            want("a voiced Reel Instagram reads back unlabelled stops the run", False)
        except RuntimeError as e:
            want("a voiced Reel Instagram reads back unlabelled stops the run", "WITHOUT the AI info label" in str(e))
    gp = product("gifts-page")
    gpost = {"n": 0, "key": "gifts-page", "video": "reels/brag-output/brag.mp4", "when": "2026-11-02T15:00:00Z",
             "caption": f"Five gifts, ${float(price(gp['items'][4])):.2f} to ${float(price(gp['items'][2])):.2f}."}
    want("a page post links to the page and is checked against every item's bans",
         link(gp) == PAGES["gifts-page"]["url"] and set(gp["items"][0]["honesty"]["banned"]) <= set(gp["honesty"]["banned"]))
    want("a page caption naming its items' live prices passes", caption_problems(gpost, gp) == [])
    want("a price no item on the page has is refused", caption_problems(dict(gpost, caption="Gifts at $12.34."), gp) != [])
    want("a word any item bans is refused on the page", caption_problems(dict(gpost, caption="Batteries included, forever."), gp) != [])
    th = product("ebay-store-theirs")
    tp = {i["key"]: f"${float(price(i)):.2f}" for i in th["items"]}
    knife, remote = tp["knife_sharpener_4stage_red"], tp["remote-organizer-4"]
    tpost = {"n": 0, "key": "ebay-store-theirs", "caption": f"4 stage knife sharpener {knife} and ivory remote holder {remote}."}
    want("a named page caption with each price after its own item passes", caption_problems(tpost, th) == [])
    swapped = dict(tpost, caption=f"4 stage knife sharpener {knife} and ivory remote holder {knife}.")
    want("another item's price after a name is caught (the $7.99 remote holder, 2026-11-02)",
         knife == remote or any("remote holder" in x for x in caption_problems(swapped, th)))
    want("a price after no name, or far after one, is caught",
         caption_problems(dict(tpost, caption=f"Gifts from {knife}."), th) != []
         and caption_problems(dict(tpost, caption=f"The knife sharpener, our best seller for years, {knife}."), th) != [])
    want("every brand video has a record of its prices, and each still matches",
         all(video_price_problems(v) == [] for v in AI_VOICED))
    with um.patch.object(me, "price", return_value="99.99"):
        want("a price change after a render stops the video", any("render the video again" in x
                                                                  for x in video_price_problems("reels/drafts-2026-11/theirs.mp4")))
    want("a video with no price record is refused", video_price_problems("reels/x.mp4") != [])
    want("only the allowed video goes out for the page",
         page_problems(gpost, gp) == [] and page_problems(dict(gpost, video="reels/x.mp4"), gp) != []
         and page_problems({"key": "gifts-page", "image": "x"}, gp) != [])
    gift = {"ebay": {"itemId": "1"}, "honesty": {"banned": []}}
    want("a gift post via the page links to the page at that gift",
         via_problems({"key": "daughter-love-knot-necklace-black-card", "via": "gifts-page", "when": "2026-11-05T12:00:00Z"}, gift) == []
         and link(gift) == "https://wavebreak8.pages.dev/gifts/#necklace" and where(gift) == "our Christmas gift page")
    want("a post via the page is refused after its end date and for a product not on it",
         via_problems({"key": "daughter-love-knot-necklace-black-card", "via": "gifts-page", "when": "2026-11-22T12:00:00Z"},
                      {"ebay": {"itemId": "1"}}) != []
         and via_problems({"key": "mop-holder-6-colors", "via": "gifts-page", "when": "2026-11-05T12:00:00Z"},
                          {"ebay": {"itemId": "1"}}) != [])
    return ok


def main():
    a = sys.argv[1:]
    try:
        if "--selftest" in a:
            return 0 if selftest() else 1
        if a[:1] == ["check"]:
            return cmd_check()
        if a[:1] == ["plan"]:
            return cmd_plan("--propose" in a)
        if a[:1] == ["slots"]:
            return cmd_slots()
        if a[:1] == ["due"]:
            return cmd_due("--commit" in a)
        if a[:1] == ["stats"]:
            return cmd_stats(next((x for x in a[1:] if not x.startswith("--")), None), "--by-format" in a)
        if a[:1] == ["comments"]:
            comments(int(a[1]) if len(a) > 1 else 30)
            return 0
        if a[:1] == ["delete"] and len(a) > 1:
            return cmd_delete(a[1])
        if a[:1] == ["claims"]:   # read-only: the two claim lines as they read today, per product
            print(record_line() or "delivery record: cannot be quoted today")
            for key in a[1:]:
                p = product(key)
                print(key, "|", " | ".join(deadline_line(p, h) or f"{h}: no date (passed or unreadable)" for h in NEEDED_BY))
            return 0
    except (Stop, RuntimeError) as e:
        print(f"STOPPED: {e}")
        return 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
