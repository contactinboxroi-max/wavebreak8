#!/usr/bin/env python3
"""scout.py - the daily product search behind goal 3, with every rule in docs/feedback-batch.md
step 3 as a code check. Owner asked for it 2026-09-28 (plan: handoff/scout-build.md on
claude/system-steering-guidance-onnw3n).

READ-ONLY toward eBay and AliExpress: it buys nothing and lists nothing. It writes batch_log.md lines
(only with --log, or through confirm/reject), its run file in product data/scout/ and the
watch list. A pass still needs Claude's eye on the photos and the owner's yes on a card.

ONE PRODUCT, START TO END
  1. eBay listings of it, each with its sold count and age. SPEED FILTER (owner, 2026-09-28): a
     listing with fewer than 2 sales in the last 30 days is dropped before any supplier work. eBay
     gives a lifetime sold count, not a 30-day one, so: a listing up to 30 days old, its count IS
     its last 30 days; an older one, its lifetime average per 30 days (an estimate: a listing that
     sold well once and stopped still passes). A product with no listing left is SKIPPED: logged
     for a candidate from a file, never counted toward the day's 40.
  2. The fast listings' photos go to AliExpress image search (the eBay seller's photo) and to eBay
     search_by_image, so every copy of the same photo counts toward the price, the cheap ones too.
  3. SAME PRODUCT MEANS SAME PHOTO, by a 256-point fingerprint of each picture, never by title. A
     supplier option whose OWN photo matches an eBay photo is "photo-matched"; the rest only look
     alike and need eyes (the cheap option was a different item 3 times on 2026-09-28).
  4. THE PRICE THAT SELLS is the LOWEST price, item plus shipping, among same-photo listings that
     pass the speed filter. Conservative on purpose: a buyer can get it there. An option that only
     looks alike is judged at the lowest price ANY listing followed for the product sells at, or
     lower if its own photo sells for less.
  5. EVERY option of every supplier product read is checked: net at that price at the floor or more for a
     buyer at the charter's highest US tax at the proposed ad (charter.new_product_net), no
     one-per-buyer promo, 20+ in stock, no brand in the spec that could get a listing pulled
     (`brand_risk`), not a supplier product a live listing
     already uses, freight read (every survivor's),
     delivery that fits a shipping policy (shipping_policy_apply.policy_for), and, when both the
     listing and the option state them, a pack count and a length no smaller than the listing's.
     A check that cannot be read fails.
  6. An option that clears every check makes the product a SURVIVOR, never a pass. Claude looks at
     its two sheets (eBay photo beside the option's photo; then every supplier picture, gallery and
     description, owner 2026-10-03), then `confirm` (card under the product's own key + PASS line;
     refused while any supplier picture did not load) or `reject` (FAIL line). Every other
     product is one FAIL line naming what failed on its closest option, or NOT EVALUATED when it could not be read (the laptop stand's filter kept nothing).

SOURCES. `daily` reads a candidate file given with --candidates first (since 2026-10-03, owner yes:
last year's Christmas sellers from sold_scout.py, which have a deadline), then eBay's best-seller
list (owner yes, 2026-09-29): the unbranded listings that sell 2 or more a month in demand_scan.py's
reads, car, home, and nail and beauty first. When the list is used up it refills itself
from the next best-scoring categories and goes on (owner, 2026-10-04). Why: to 2026-09-29, 14 of 275 products passed; the list
gave 3 of 13, AliExpress's best-sellers and the reseller shops 6 of 139 then 0 of 51, and the
US-warehouse feed 0 of 11 (eBay also bars this account from listing US stock without its
approval). Two stay readable by hand (the third, the saved reseller shops, was a list of other
sellers' usernames and was retired on 2026-10-02):
  A  AliExpress's US-warehouse feed ("AEB_US Local Items", read 2026-09-28: about 200,000 items)
  C  AliExpress's top-seller feed under $20

NO MODEL IS CALLED. Same-product is decided by photo fingerprint, which is arithmetic, so route.py
has nothing to do here; copy and money never go to it anyway.

    python scout.py lanes "product data/winner_candidates_2026-09-28.json" [key ...] [--log]
    python scout.py item 800601014252 [--log]      # one eBay listing (12 digits) or AE item
    python scout.py feed us [--limit 20] [--log]   # group A (us) or C (top), one page
    python scout.py daily [--candidates FILE] [--log]   # FILE, then the list, to 5 photo matches
                                                   # any read: --workers N products side by side (default 3)
    python scout.py watch                          # near misses, one read each
    python scout.py confirm <key> --name <product-key> --title "..." [--pick N] [--price P] [--ad 0.02]
                                                   # --title-ok keeps a title that lacks rival titles' words
    python scout.py reject <key> "what the eye saw"
    python scout.py --selftest                     # offline
"""
import argparse
import base64
import concurrent.futures as cf
import datetime as dt
import functools
import io
import json
import re
import sys
import threading
import time
from pathlib import Path

import requests
from PIL import Image, ImageOps

import aliexpress_api as A
import charter
import competitor_scout as CS
import list as L
from supplier_audit import canon

HERE = Path(__file__).parent
DATA = HERE / "product data"
LOG = DATA / "batch_log.md"
RUNS = DATA / "scout"
WATCH = DATA / "scout_watch.json"
EYE = DATA / "scout_eye.jsonl"     # one line per eye check: what was compared and the verdict (owner "Yes 9a")
REPLAY = DATA / "eye_replay.jsonl"  # one line per replay run: how well an eye agreed with those verdicts
# The eye check's reason codes (owner "go", 2026-10-19). A code per FAIL, written when the
# decision is made, so the batch log can be read by reason and not only by pass or fail: 174 of
# the 225 failures in the 7 days to 2026-10-18 were the supplier item not being the eBay item,
# which no category score can see. The automated checks already carry their own codes in
# r["fails"][0] (net, pack, length, promo, stock, brand, live, price, freight, delivery) and
# `decide` now writes that one into the line; these are the ones Claude types, so they are the
# ones that need checking against a closed set.
EYE_CODES = {
    "item": "a different item: another product, design or purpose",
    "pack": "a different count: the listing sells a set or pair, the option one, or the reverse",
    "size": "a different size or length",
    "material": "a different material or stone",
    "message": "a printed card, name or message that reads differently",
    "brand": "a brand or trademark on one side the other cannot carry, copies included",
    "unshown": "what ships cannot be shown or described: a mystery lot, a random colour, no size, mockups only",
    "custom": "needs a buyer's own text per order, which the supplier route cannot carry",
    "policy": "eBay restricts it, or it cannot ship as ordinary mail",
    "net": "the matching option is under the floor",
    "stock": "not enough stock on the matching option",
    "duplicate": "the same item, print or design as a listing the store already has live",
}
# Last year's Christmas gift sellers, the owner's desktop read: 8 gift-for-a-person words (owner
# "yes", 2026-11-09). It replaced christmas_2025_jewellery.json (owner "Yes", 2026-10-21), whose 540
# rows were all in the batch log by then.
# Read by `daily` whenever it exists, to XMAS_END, so it never waits on the routine passing a flag.
XMAS = DATA / "candidates" / "christmas_2025_gifts2.json"
XMAS_END = "2026-12-05"
SEEN = DATA / "scout_seen.jsonl"   # one line per product read: a cloud session starts fresh, so
                                   # this, not the run files, is what stops a re-read within 14 days

MIN_SALES_30D = 2    # the speed filter (owner, 2026-09-28)
MIN_STOCK = 20
# Of 256 fingerprint points. Calibrated 2026-09-28 on eBay photo-search results for the pot lid cup
# and the chainsaw jig, checked by eye: the same photo, banners added or not, scored 1 to 16; the
# same product in another photo 34 to 58; a different item (a black cylinder) 39. So only the same
# photo counts as matched, and everything else is a look-alike for Claude's eye.
SAME = 24
LANE_N = 20          # listings read per keyword lane, as the hand checks did
ANCHORS = 2          # distinct fast products followed per lane
COPIES = 16          # same-photo copies read for sold count, cheapest first. 8 missed the burr
                     # set's $9.75 seller on a first read (15 copies at $9.65 to $14.90), 2026-09-28
AE_READ = 6          # supplier products read per fast product
FREIGHT_READS = 3    # options per supplier product whose freight is read as it is judged
FREIGHT_MORE = 8     # further freight reads per product, best option first, to fill the eye sheet
OWN_CHECKS = 8       # own-photo checks per product, to fill the eye sheet
PROMO_AD = 0.12
QUOTA_FLOOR = 80     # eBay reads kept back: one product costs about 40 to 60
LOOKALIKE_EYE = 40   # look-alike survivors a run sent to Claude's eye (Run._record); 10 until 2026-10-28, 25 until 2026-11-01
FEEDS = {"us": "AEB_US Local Items", "top": "AEB_Topseller_PriceRange0~20$"}
NO_BRAND = {"", "none", "no", "no brand", "nobrand", "noenname_null", "unbranded", "generic",
            "oem", "n/a", "na", "other"}

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, ValueError):
    pass


class Quota(Exception):
    """eBay's daily read limit is (nearly) spent: stop and say so (feedback-batch.md)."""


# ---------- connections: retried, tokens cached (both failures seen on 2026-09-28) ----------

def _retrying():
    orig = requests.Session.request
    if getattr(orig, "_scout", False):
        return

    def request(self, *a, **k):
        for i in range(4):
            try:
                return orig(self, *a, **k)
            except (requests.exceptions.ConnectionError, requests.exceptions.Timeout):
                time.sleep(2 * 2 ** i)
        return orig(self, *a, **k)
    request._scout = True
    requests.Session.request = request


AE_GAP = 0.6         # seconds between AliExpress calls, whatever the number of products in flight
_AE_GATE = [threading.Lock(), 0.0]


def ae_gate():
    """Wait for this call's turn: one AliExpress call starts every AE_GAP seconds across all
    threads. The app is rate-limited ("ApiCallLimit ... ban will last 1 seconds", 2026-09-23), so
    running products side by side (--workers) must not ask faster than one product did."""
    with _AE_GATE[0]:
        wait = _AE_GATE[1] + AE_GAP - time.time()
        if wait > 0:
            time.sleep(wait)
        _AE_GATE[1] = time.time()


def _pace_ae():
    """Route every aliexpress_api call through ae_gate(). Its own per-call pause becomes the gate's."""
    call = A.call
    if getattr(call, "_scout", False):
        return

    def paced(*a, **k):
        ae_gate()
        return call(*a, **k)
    paced._scout = True
    A.call, A.PACE = paced, 0.0


_TOK = {}


def ebay_tok():
    """App token, re-minted after 90 minutes (it lives 2 hours; a stale one reads as empty)."""
    t = _TOK.get("ebay")
    if not t or time.time() - t[1] > 5400:
        for i in range(5):
            try:
                _TOK["ebay"] = (L.app_token(), time.time())
                break
            except SystemExit:
                time.sleep(3 * (i + 1))
        else:
            raise SystemExit("eBay app token failed 5 times (401 invalid_client seen 2026-09-28)")
    return _TOK["ebay"][0]


def ae_tok():
    if "ae" not in _TOK:
        _TOK["ae"] = A.token()
    return _TOK["ae"]


def quota():
    """eBay Browse reads left today, from eBay's own rate-limit read (it costs no Browse call)."""
    r = requests.get(f"{L.base_url()}/developer/analytics/v1_beta/rate_limit/",
                     headers={"Authorization": f"Bearer {ebay_tok()}"},
                     params={"api_name": "browse"}, timeout=40)
    for res in A.find(r.json(), "resources") or []:
        if res.get("name") == "buy.browse":
            return int(res["rates"][0]["remaining"])
    return None


# ---------- photos ----------

_FP = {}


def fingerprint(raw):
    """256-point difference hash of a photo, plain margins trimmed first so a padded copy of the
    same picture still matches. None when the bytes are not a picture."""
    try:
        im = Image.open(io.BytesIO(raw)).convert("L")
    except Exception:
        return None
    box = ImageOps.invert(im).point(lambda v: 255 if v > 12 else 0).getbbox()
    px = (im.crop(box) if box else im).resize((17, 16), Image.LANCZOS).tobytes()
    return sum(1 << i for i, (r, c) in enumerate((r, c) for r in range(16) for c in range(16))
               if px[r * 17 + c] > px[r * 17 + c + 1])


def fetch(url):
    for i in range(3):
        try:
            r = requests.get(url, timeout=40, headers={"User-Agent": "Mozilla/5.0"})
            if r.status_code == 200:
                return r.content
        except requests.RequestException:
            pass
        time.sleep(1 + i)
    return None


def fps(urls):
    """Fingerprints of these photos, read 24 at a time (100 eBay thumbnails 8 at a time took most
    of a 54-second read, 2026-09-29) and cached for the run."""
    todo = [u for u in dict.fromkeys(u for u in urls if u) if u not in _FP]
    with cf.ThreadPoolExecutor(24) as ex:
        for u, raw in zip(todo, ex.map(fetch, todo)):
            _FP[u] = fingerprint(raw) if raw else None
    return [_FP[u] for u in urls if u and _FP.get(u) is not None]


def small(raw):
    """The photo as a JPEG under 90 KB: AliExpress refuses larger uploads ("image size too large",
    10001, on eBay photos of 210 KB, and of 560 KB even at 640 px; a 102 KB one passed, 2026-09-28)."""
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    for side in (800, 640, 500, 400, 300):
        im.thumbnail((side, side))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=80)
        if buf.tell() < 90_000:
            break
    return buf.getvalue()


def distance(a, b):
    """Fewest differing points between any photo of a and any of b (256 = nothing alike)."""
    return min(((x ^ y).bit_count() for x in a for y in b), default=256)


# ---------- eBay ----------

def speed(row, d):
    """Fold a detail read into a search row, with the speed filter's 30-day figure."""
    age, sold = d["ageDays"] or 1, d["sold"] or 0
    row.update(sold=sold, age=age, per30=round(sold if age <= 30 else sold * 30 / age, 1),
               shipDays=d["shipDays"], brand=d["brand"], country=d["country"] or row["country"],
               categoryId=d.get("categoryId") or row.get("categoryId"))
    row["fast"] = row["per30"] >= MIN_SALES_30D
    return row


def details(rows):
    """Sold count and age for each row, 6 reads at a time. Unreadable rows are dropped and counted."""
    tok = ebay_tok()

    def one(r):
        if "_detail" in r:           # item_row already holds this listing's whole answer
            return r.pop("_detail")
        try:
            return CS.detail(tok, r["itemId"])
        except requests.RequestException:
            return None
    with cf.ThreadPoolExecutor(6) as ex:
        got = list(ex.map(one, rows))
    return [speed(r, d) for r, d in zip(rows, got) if d]


def uniq(rows):
    """One row per eBay listing (a listing with options comes back once per option), first kept."""
    first = {}
    for r in rows:
        first.setdefault(r["legacyId"], r)
    return list(first.values())


def ebay_photo_search(raw):
    r = requests.post(f"{L.base_url()}/buy/browse/v1/item_summary/search_by_image",
                      params={"limit": 100, "filter": "buyingOptions:{FIXED_PRICE},conditions:{NEW}"},
                      headers={**CS._hdr(ebay_tok()), "Content-Type": "application/json"},
                      json={"image": base64.b64encode(small(raw)).decode()}, timeout=60)
    if r.status_code == 429:
        raise Quota("eBay answered 429")
    if r.status_code != 200:
        return []
    return [x for x in map(CS.summary_row, r.json().get("itemSummaries") or []) if x]


def item_row(legacy):
    """One eBay listing as a search row, by its number, or None. A listing with options answers
    only by its group, so that is the second try (handoff/ph.py). None only when eBay answered that
    it is not there (a 4xx): an outage or the daily limit (5xx, 429) raises, so the line says the read
    failed and the listing is read again, never counted as ended (logged)."""
    base, h = f"{L.base_url()}/buy/browse/v1/item", CS._hdr(ebay_tok())
    r = requests.get(f"{base}/get_item_by_legacy_id", params={"legacy_item_id": legacy}, headers=h, timeout=40)
    if r.status_code == 200:
        return _with_detail(r.json())
    if r.status_code == 429 or r.status_code >= 500:
        r.raise_for_status()
    if _gone(r):
        return None
    g = requests.get(f"{base}/get_items_by_item_group", params={"item_group_id": legacy}, headers=h, timeout=40)
    if g.status_code == 429 or g.status_code >= 500:
        g.raise_for_status()
    items = g.json().get("items") if g.status_code == 200 else None
    return dict(_with_detail(items[0]), options=True) if items else None


GONE_CODES = {11003, 11004}   # eBay's own table for getItemByLegacyId, read 2026-11-10: 11003 "The
#   specified legacy item ID was not found", 11004 "The item is not available for purchase"; a listing
#   with options answers 11006 "Use {itemGroupHref} to get the item group details".


def _gone(r):
    """True when eBay's answer says only that the listing is not there or not for sale, so the item
    group read would be a wasted read. On 2026-11-10, 116 ended listings of last year's Christmas file
    cost 2 reads each. Any other answer (11006, or one this cannot parse) still tries the group."""
    try:
        codes = {int(e.get("errorId")) for e in r.json().get("errors") or []}
    except (ValueError, TypeError, AttributeError):
        return False
    return bool(codes) and codes <= GONE_CODES


def _with_detail(item):
    """The search row of one Item answer, carrying its sold count, age and delivery under "_detail"
    so details() does not read the same listing again (1 eBay read saved per listing read by number)."""
    row = CS.summary_row(item)
    if row:
        row["_detail"] = CS.detail_from(item)
    return row


# ---------- AliExpress ----------

def ae_photo_search(raw):
    """aliexpress.ds.image.search, V1 as a multipart upload: the one form that answered on
    2026-09-28 (V2 answers IMG_SEARCH_PARAM_MISS, a base64 field fails). The file is not signed.
    Returns (item ids, error); an error is never read as "nothing found"."""
    raw = small(raw)
    key, secret = A.keys()
    api = "aliexpress.ds.image.search"
    app = {"product_cnt": "20", "target_currency": "USD", "target_language": "EN", "shpt_to": "US"}
    for attempt in (1, 2):
        ae_gate()
        sysp = {"app_key": key, "timestamp": str(int(time.time() * 1000)), "sign_method": "sha256",
                "session": ae_tok(), "method": api}
        sysp["sign"] = A.sign(secret, api, {**sysp, **app})
        r = requests.post(f"{A.BASE}/sync", params=sysp, data=app, timeout=60,
                          files={"image_file_bytes": ("q.jpg", raw, "image/jpeg")}).json()
        if attempt == 1 and "ApiCallLimit" in json.dumps(r)[:400]:
            time.sleep(1.5)
            continue
        break
    return [str(p["product_id"]) for p in A.as_list(A.find(r, "traffic_image_product_d_t_o"))], A.error_of(r)


def ae_keyword_search(kw, must):
    import winner_match as W
    return [str(p["itemId"]) for p in W.ae_search(ae_tok(), kw, must)[:3]]


_AE, _FREIGHT = {}, {}


def freight(pid, sku):
    """aliexpress_api.freight, read once per option per run. A 506 (DELIVERY_SERVICE_EXCEPTION) is
    AliExpress failing, not the option, so it is read once more (2026-09-29: the splash guard's 506
    read clean an hour later)."""
    if (pid, sku) not in _FREIGHT:
        got = A.freight(pid, sku, ae_tok())
        if got[1] and str(got[1]).startswith("506"):
            time.sleep(2)
            got = A.freight(pid, sku, ae_tok())
        _FREIGHT[pid, sku] = got
    return _FREIGHT[pid, sku]


def ae_read(pid):
    """One supplier product, read once per run."""
    if pid not in _AE:
        _AE[pid] = _ae_read(pid)
    return _AE[pid]


def _ae_read(pid):
    """One supplier product: every option with its own photo, the gallery, the spec's brand, the
    store. The raw reply is saved by aliexpress_api.product(), as always."""
    p, err = A.product(pid, ae_tok())
    if err:
        return None
    raw = json.loads((A.RAW_DIR / f"{pid}.product.json").read_text())
    props = A.as_list(A.find(raw, "ae_item_properties"))
    brand = next((str(x.get("attr_value") or "").strip() for x in props
                  if str(x.get("attr_name") or "").lower() == "brand name"), "")
    base = A.find(raw, "ae_item_base_info_dto") or {}
    store = A.find(raw, "ae_store_info") or {}
    return dict(pid=pid, main=str(A.find(raw, "main_product_id") or pid), title=(p["title"] or "")[:90],
                brand="" if brand.lower() in NO_BRAND else brand, skus=p["skus"],
                gallery=[u for u in str(A.find(raw, "image_urls") or "").split(";") if u][:6],
                store=store.get("store_name"), rating=store.get("item_as_described_rating"),
                sales=base.get("sales_count"), stars=base.get("avg_evaluation_rating"),
                video=[v["media_url"] for v in A.as_list(A.find(raw, "ae_video_d_t_o")) if v.get("media_url")])


def delivery(opts):
    """[(option, policy id)] the freight options worth trying, the faster promise first (owner,
    2026-10-03, "12 days or fewer"): the cheapest option that fits Expedited, then the cheapest
    that fits any policy. [] when none fits."""
    import shipping_policy_apply as SP
    fee = lambda o: 0.0 if o.get("free_shipping") else float(o.get("shipping_fee_cent") or 1e9)
    fits = []
    for o in sorted(opts, key=fee):
        try:
            fits.append((o, SP.policy_for(int(o.get("max_delivery_days") or 999))))
        except (SystemExit, ValueError):
            continue
    tries = [x for x in fits if x[1] == SP.EXPEDITED][:1] + fits[:1]
    return [x for i, x in enumerate(tries) if x not in tries[:i]]


# ---------- the checks ----------

LOW_AD = 0.02   # only shown on a card beside its 12% figure


def card_ad(price, cost, cat=None):
    """The ad a card goes out at: the charter's default where the worst case still nets the floor
    at `price`, else the charter's fallback. From 2026-11-10 the two are equal, so a product that
    misses the floor at 12% fails rather than going out at 2% (owner "Yes, $7, Nov 10"). cat: the
    eBay category its price rests on, for that category's fee (list.fees_basis)."""
    ad = charter.limit("new_product_default_ad")
    if charter.new_product_net(price, cost, ad, cat=cat) >= charter.limit("new_product_min_net_usd"):
        return ad
    return min(ad, charter.limit("new_product_fallback_ad"))


def nets(price, cost, ad=None, cat=None):
    """Profit at the card's ad (card_ad unless given), plus at 12% and at 2% so a line can show both."""
    ad = card_ad(price, cost, cat) if ad is None else ad
    f = lambda a, tax: round(charter.new_product_net(price, cost, a, tax=tax, cat=cat), 2)
    return {"worst": f(ad, None), "best": f(ad, 0), "worst12": f(PROMO_AD, None), "best12": f(PROMO_AD, 0),
            "worst2": f(LOW_AD, None), "best2": f(LOW_AD, 0), "ad": ad}


def compact(rows):
    """The eBay listings a price rests on, cheapest first, as the log line and the card show them."""
    return [dict(legacyId=r["legacyId"], title=r["title"][:90], total=round(r["total"], 2), sold=r["sold"],
                 age=r["age"], options=r.get("options"), image=(r["imageUrls"] or [None])[0],
                 country=r.get("country"),
                 brand="" if (r.get("brand") or "").strip().lower() in NO_BRAND else r["brand"].strip())
            for r in sorted(rows, key=lambda r: r["total"])]


PACK = re.compile(r"\b(?:set|pack|lot|box) of (\d{1,3})\b|\b(\d{1,3}) ?-?(?:pack|packs|pk|pcs|pc|pieces|piece|count|ct)\b",
                  re.I)


LENGTH = re.compile(r"(\d+(?:\.\d+)?) ?(ft|feet|foot|m|meters?|metres?)\b", re.I)
SIZE = re.compile(r"(\d+(?:\.\d+)?) ?(mm|cm)\b", re.I)


def meters(text):
    """The length a title or option states, in meters ("19.7FT", "3meters", "130ft/40m"), or None.
    Feet and meters only: inches and centimeters are usually the item's own size."""
    m = LENGTH.search(text or "")
    return None if not m else round(float(m.group(1)) * (0.3048 if m.group(2).lower().startswith("f") else 1), 1)


def count(text):
    """The unit count a title or option states ("12 Pack", "1PC", "set of 4"), or None."""
    m = PACK.search(text or "")
    return int(m.group(1) or m.group(2)) if m else None


def reprice(r, price, evidence, floor):
    """Judge one option's profit and pack size against the listing a price rests on, replacing
    any earlier judgment of both. A pack check only ever fails an option: on 2026-09-28 the
    listing sold 12 clips, or a boxed pair of dispensers, and the option was one."""
    r["fails"] = [f for f in r["fails"] if f[0] not in ("net", "pack", "length", "size")]
    r.update(sells=price, evidence=evidence, nets=nets(price, r.get("cost", r["price"]), cat=r.get("cat")))
    if r["nets"]["worst"] < floor:
        r["fails"].append(["net", f"nets {money(r['nets']['worst'])} at ${price:.2f}"
                           + (" with freight" if "cost" in r else " before freight")])
    need = count((evidence[0] if evidence else {}).get("title"))
    have = count(" ".join(map(str, (r.get("props") or {}).values()))) or count(r.get("aeTitle"))
    if need and have and have < need:
        r["fails"].append(["pack", f"the listing sells {need}, this option is {have}"])
    # The same for length (2026-09-28: 3 m and 5 m options against 19.7 ft and 130 ft listings).
    long, mine = meters((evidence[0] if evidence else {}).get("title")), meters(" ".join(map(str, (r.get("props") or {}).values())))
    if long and mine and mine < 0.9 * long:
        r["fails"].append(["length", f"the listing sells {long} m, this option is {mine} m"])
    # And a size in mm or cm (2026-11-08: a 22mm watch band carded for a listing that sells 20mm). The
    # option fails when the listing names a size in the same unit and never says the option's number,
    # so "18 19 20 22 MM" lets a 20mm option through.
    # ponytail: any bare number in the title counts ("Mako 40" passes a 40mm option); unit-aware if it bites.
    title = (evidence[0] if evidence else {}).get("title") or ""
    said, units = set(re.findall(r"\d+(?:\.\d+)?", title)), {u.lower() for _, u in SIZE.findall(title)}
    for n, u in SIZE.findall(" ".join(map(str, (r.get("props") or {}).values()))):
        if u.lower() in units and n not in said:
            r["fails"].append(["size", f"the listing names {', '.join(a + b for a, b in SIZE.findall(title))}, "
                                       f"this option is {n}{u}"])
            break


@functools.cache
def live_parts():
    """Every supplier product a live listing already uses, as canonical ids (suppliers.parts()).
    Owner "yes 5", 2026-10-18: the eye had turned down 6 of these by hand (the circuit tester in
    red, 2026-10-17); never list a product already live."""
    import suppliers
    return frozenset(suppliers.parts()[0])


# Words too common to say two titles sell the same thing.
LOOK_STOP = set("for with and the of in to on set pack pcs piece pieces men women mens womens adult adults kids "
                "gift gifts new style one size black white red blue green pink gold silver grey gray small large "
                "mini cute funny portable".split())


def _words(title):
    return {w for w in re.findall(r"[a-z]{3,}", title.lower()) if w not in LOOK_STOP}


def live_lookalikes(*titles):
    """Live listings (listings.json) whose title shares 4 or more words, and most of the shorter
    title's words, with any of these titles: [(key, title, shared words)]. Owner "Yes, fix it",
    2026-11-09: card 3958b965 was the toothless grin balaclava we already sell at $18.00, from
    another supplier, so the supplier-id check (live_parts) missed it, and photo fingerprints do not
    catch it either (the two supplier renders scored 88 of 256 against our photo). A title match
    finds it; the eye then decides on the photos."""
    reg = json.loads((HERE / "listings.json").read_text(encoding="utf-8"))["listings"]
    found = []
    for r in reg:
        for own in _own_titles(r):
            lw = _words(own)
            best = max(((w & lw) for w in map(_words, titles)), key=len, default=set())
            if len(best) >= 4 and len(best) >= 0.6 * min(len(lw), *(len(_words(t)) for t in titles)):
                found.append((r["key"], r["title"], sorted(best)))
                break
    return found


def _own_titles(r):
    """The live eBay title, and the product file's own name for the item. A title written for search words drifts
    from what the product is (2026-11-22: the grin's eBay title took in "Gag Gift White Elephant" and lost "Realistic
    Face"), so a look-alike is matched against both."""
    out = [r.get("title") or ""]
    f = HERE / "product data" / "products" / f"{r.get('key')}.json"
    if f.exists():
        out.append(((json.loads(f.read_text(encoding="utf-8")).get("registry") or {}).get("fulfillment") or {})
                   .get("title") or "")
    return [t for t in out if t]


def live_sheet(key, best, looks):
    """The candidate's eBay and option photos beside each look-alike live listing's first photo."""
    from PIL import ImageDraw
    out = Image.new("RGB", (400 * (2 + len(looks)), 440), "white")
    d = ImageDraw.Draw(out)
    pics = [("candidate eBay", fetch(best["evidence"][0]["image"])),
            ("candidate option", fetch(best.get("image") or best["gallery0"]))]
    for k, _, _ in looks:
        f = HERE / "product data" / "products" / f"{k}.json"
        g = (json.loads(f.read_text(encoding="utf-8")).get("listing", {}).get("gallery") or [{}])[0] if f.exists() else {}
        loc = HERE / g.get("file", "") if g.get("file") else None
        pics.append((f"LIVE {k}", loc.read_bytes() if loc and loc.is_file() else fetch(g.get("url"))))
    for i, (label, raw) in enumerate(pics):
        if raw:
            out.paste(Image.open(io.BytesIO(raw)).convert("RGB").resize((396, 396)), (400 * i, 0))
        d.text((400 * i + 4, 404), label, fill="black")
    path = RUNS / "eye" / f"{key}_live.jpg"
    path.parent.mkdir(parents=True, exist_ok=True)
    out.save(path, quality=85)
    return path


def brand_risk(name, evidence=()):
    """Why a brand name in the supplier's spec is a reason to stop, or "" when it is not.
    Owner "Yes 3", 2026-10-19: 230 of the 1,823 failures logged by then read "the spec names a
    brand", but 180 of those names were AliExpress seller marks (AWSTORG, JuanMaoJuan, Huitan) that
    never reach our listing, and 216 were thrown out with stock and promo already clear, BEFORE the
    freight read that would have priced them. So the field alone is no longer a reason. Two things
    are: a name TITLE_SKIP already knows, and the brand the eBay listing itself sells, which is the
    counterfeit case. A mark that can be SEEN is still the eye check's to fail, and it has been
    doing it (the Pandora case, a Seiko, a Dyson charger), which is what makes this safe to loosen.
    """
    low = name.strip().lower()
    if not low:
        return ""
    if TITLE_SKIP.search(name):
        return f"the supplier's spec names a brand ({name.strip()})"
    # A name under 3 letters is matched against the eBay brand only, never inside a title: one of
    # the 175 names on file is literally "D".
    sells = re.compile(rf"\b{re.escape(low)}\b") if len(low) > 2 else None
    for r in evidence:
        if low == (r.get("brand") or "").strip().lower() or (sells and sells.search((r.get("title") or "").lower())):
            return f"the supplier's spec names the brand the eBay listing sells ({name.strip()})"
    return ""


def judge(prod, price, evidence, anchor_fps, prod_dist, cat=None):
    """Every option of one supplier product against the price that sells. Returns option rows,
    each with every check it fails ([] = clears them all). Freight is read only for options
    whose other failures are at most stock, cheapest and photo-matched first, FREIGHT_READS each."""
    floor = charter.limit("new_product_min_net_usd")
    rows = []
    fps([s["image"] for s in prod["skus"] if s.get("image")][:40])
    for s in prod["skus"]:
        own = fps([s["image"]]) if s.get("image") else []
        dist = distance(own, anchor_fps) if own else prod_dist
        stock = int(s["stock"] or 0)
        cost = round(float(s["price"] or 0), 2)
        row = dict(pid=prod["pid"], sku=str(s["sku_id"]), props=s["props"], price=cost,
                   listPrice=s["list_price"], stock=stock, promoLimit=s["promo_limit"],
                   image=s.get("image"), gallery0=(prod["gallery"] or [None])[0], dist=dist,
                   brand=prod["brand"],
                   aeTitle=prod.get("title", ""), video=prod.get("video") or [],
                   photo="photo-matched" if dist <= SAME else "look-alike",
                   us="united states" in str(s["ships_from"] or "").lower(), fails=[], cat=cat)
        if A.one_per_buyer(s):
            row["fails"].append(["promo", f"a one-per-buyer promo price (limit {s['promo_limit']})"])
        if stock < MIN_STOCK:
            row["fails"].append(["stock", f"stock {stock}, 20 needed"])
        if why := brand_risk(prod["brand"], evidence):
            row["fails"].append(["brand", why])
        if canon(prod["pid"]) in live_parts():
            row["fails"].append(["live", "the store already sells this supplier product"])
        if not cost:
            row["fails"].append(["price", "no price on the option"])
        reprice(row, price, evidence, floor)
        rows.append(row)
    todo = sorted((r for r in rows if {f[0] for f in r["fails"]} <= {"stock"}),
                  key=lambda r: (r["photo"] != "photo-matched", r["price"]))
    for r in todo[:FREIGHT_READS]:      # the rest are read in decide(), best first, if they rise
        add_freight(r)
    return rows


def add_freight(r):
    """Read the option's freight and judge delivery and profit with it. Every survivor has been
    through here: an option can clear its other checks only later, against another listing's
    price, and a survivor with no freight read would be a pass nobody costed (2026-09-28)."""
    opts, err = freight(r["pid"], r["sku"])
    if err or not opts:
        r["fails"].append(["freight", f"freight not readable ({err or 'no option'})"])
        return
    tries = delivery(opts)
    if not tries:
        fast = min(opts, key=lambda o: int(o.get("max_delivery_days") or 999))
        tries = [(fast, None)]
        r["fails"].append(["delivery", f"the supplier's {fast.get('max_delivery_days')}-day delivery "
                                       f"fits no shipping policy"])
    # The faster promise is kept only while it still clears the floor; else the cheapest option.
    for o, policy in tries:
        ship = 0.0 if o.get("free_shipping") else float(o.get("shipping_fee_cent") or 0)
        r.update(ship=ship, shipFrom=o.get("ship_from_country"), maxDays=o.get("max_delivery_days"),
                 days=f"{o.get('min_delivery_days')}-{o.get('max_delivery_days')}", policy=policy,
                 cost=round(r["price"] + ship, 2))
        reprice(r, r["sells"], r["evidence"], charter.limit("new_product_min_net_usd"))
        if not any(f[0] == "net" for f in r["fails"]):
            break
    fast_only(r)


def fast_only(r):
    """A Christmas-file option from CHRISTMAS_FAST_FROM fails unless its freight fits Expedited."""
    import shipping_policy_apply as SP
    why = (f"a Christmas product from {CHRISTMAS_FAST_FROM} must fit Expedited; the supplier's "
           f"{r.get('maxDays')}-day delivery does not")
    if r.get("needFast") and "cost" in r and r.get("policy") != SP.EXPEDITED and ["delivery", why] not in r["fails"]:
        r["fails"].append(["delivery", why])


def own_photo(r):
    """The plan's eBay search with the SUPPLIER's photo, for an option that only looks like the
    listing it was found from: what does its own picture sell for? Its price becomes the lower of
    the two, and it is marked "own photo sells" when its own picture has fast listings."""
    r["ownPhoto"] = {"sameListings": 0, "fast": 0}      # marked as tried, even if the photo fails
    url = r["image"] or r["gallery0"]
    raw = fetch(url) if url else None
    if not raw:
        return
    mine = fps([url])
    found = uniq([x for x in ebay_photo_search(raw) if x["imageUrls"]])
    fps([x["imageUrls"][0] for x in found])
    found = sorted((x for x in found if distance(fps(x["imageUrls"][:1]), mine) <= SAME),
                   key=lambda x: x["total"])[:COPIES]
    fast = [x for x in details(found) if x["fast"]]
    r["ownPhoto"] = dict(sameListings=len(found), fast=len(fast))
    if fast:
        r["photo"] = "own photo sells"
        price = round(min(x["total"] for x in fast), 2)
        if price < r["sells"]:
            reprice(r, price, compact(fast), charter.limit("new_product_min_net_usd"))


def rank(r):
    """Closest option first: fewest failed checks, photo evidence, the faster delivery promise
    (since 2026-10-03, owner "12 days or fewer": an option whose freight fits Expedited, which
    buyers see as about 2 to 3 weeks against 4 to 5), most profit, then US warehouse (last since
    2026-10-02, owner yes: 0 of 82 US-warehouse options passed in the week before). Since
    2026-10-04 (owner "Yes"), a supplier with a video clip ranks after the delivery promise and
    before profit: a clip that shows what ships is what a Reel needs (charter goal 7)."""
    import shipping_policy_apply as SP
    return (len(r["fails"]), r["photo"] == "look-alike", r["photo"] != "photo-matched",
            r.get("policy") != SP.EXPEDITED, not r.get("video"), -r["nets"]["worst12"], not r["us"])


def follow(anchor, lane_rows, text_ids, seed_ids=()):
    """One fast eBay listing, followed to its copies and its suppliers."""
    hero = fetch(anchor["imageUrls"][0])
    if not hero:
        return dict(anchor=anchor, error="the listing's photo could not be read")
    anchor_fps = fps(anchor["imageUrls"][:5])
    # Every same-photo listing: from the lane read, and from eBay's photo search.
    # Keyed by listing number: a listing with options comes back once per option.
    same = {r["legacyId"]: r for r in lane_rows
            if r["legacyId"] != anchor["legacyId"] and distance(fps(r["imageUrls"][:3]), anchor_fps) <= SAME}
    found = [r for r in ebay_photo_search(hero) if r["legacyId"] not in same and r["legacyId"] != anchor["legacyId"]]
    found = uniq(found)
    fps([r["imageUrls"][0] for r in found if r["imageUrls"]])
    found = sorted((r for r in found if r["imageUrls"] and distance(fps(r["imageUrls"][:1]), anchor_fps) <= SAME),
                   key=lambda r: r["total"])[:COPIES]
    same.update({r["legacyId"]: r for r in details(found)})
    sellers = [anchor] + sorted(same.values(), key=lambda r: r["total"])
    fast = [r for r in sellers if r.get("fast")]
    if us := us_priced(fast):
        return dict(anchor=anchor, price=None, sellers=sellers, options=[],
                    usLane=f"the listing its price rests on ({us['legacyId']}, ${us['total']:.2f}) ships from "
                           "the US, where buyers see 4 to 6 day delivery against our 11 to 16, so eBay shows "
                           "ours about half as often (docs/traffic.md, 2026-11-08)")
    price, evidence = round(min(r["total"] for r in fast), 2), compact(fast)
    cat = min(fast, key=lambda r: r["total"]).get("categoryId")   # its fee rate (list.fees_basis)
    # Suppliers: any given first, then by the seller's photo, then the keyword search.
    by_photo, ae_err = ae_photo_search(hero)
    ids = list(dict.fromkeys(list(seed_ids) + by_photo + list(text_ids)))
    products, rows, mains = [], [], set()
    for pid in ids:
        if len(products) >= AE_READ:
            break
        prod = ae_read(pid)
        if not prod or prod["main"] in mains:
            continue
        mains.add(prod["main"])
        prod_dist = distance(fps(prod["gallery"]), anchor_fps)
        prod.update(dist=prod_dist, via="given" if pid in seed_ids else
                    ("keyword search" if pid in text_ids else "photo search"))
        products.append({k: v for k, v in prod.items() if k != "skus"})
        rows += judge(prod, price, evidence, anchor_fps, prod_dist, cat)
    rows.sort(key=rank)
    return dict(anchor=anchor, price=price, sellers=sellers, products=products, options=rows,
                aeError=ae_err)


def us_priced(fast):
    """The listing a product's price rests on (the cheapest selling 2 or more a month) when it ships
    from the US, else None. Owner "yes 1, 2 and 3", 2026-11-08: such a product is skipped before any
    supplier read. Same calendar weeks, our listings priced against a US seller were shown a median
    6.67 times a week against 14.0 against a China or Hong Kong one (29 and 22 listings, p 0.011,
    docs/traffic.md). The twin is one listing standing for its lane."""
    low = min(fast, key=lambda r: r["total"])
    return low if low.get("country") == "US" else None


def lane_rows(c):
    """The keyword lane read as the hand checks read it: 100 search rows, the title filter,
    then sold count and age for the first LANE_N kept."""
    must = [[g] if isinstance(g, str) else g for g in c["must"]]
    _, rows = CS.search(ebay_tok(), q=c["q"], cat=c.get("cat"), limit=100)
    kept = [r for r in rows if CS.keep(r["title"], must, c.get("must_not", []))]
    return kept, details(kept[:LANE_N])


def evaluate(c):
    """One candidate, any source, to a verdict. c: key, name, and one of q (a keyword lane),
    ebay (a listing number) or ae (a supplier item)."""
    t0 = time.time()
    out = dict(key=c["key"], name=c.get("name") or c.get("q") or c["key"], source=c.get("source"),
               group=c.get("group"), spec={k: v for k, v in c.items() if k not in ("name",)})
    try:
        if c.get("q"):
            kept, rows = lane_rows(c)
            out["lane"] = dict(kept=len(kept), read=len(rows), fast=sum(r["fast"] for r in rows),
                               sellingOutsideUS=sum(1 for r in rows if r["sold"] and r["country"] != "US"))
            if not kept:
                return done(out, t0, "NOT EVALUATED", "the lane filter kept no listing, so nothing was read")
            text_ids = ae_keyword_search(c["ae_kw"], c.get("ae_must", [])) if c.get("ae_kw") else []
            seeds = ()
        elif c.get("ebay"):
            r = c.get("row") or item_row(c["ebay"])
            if not r:
                return done(out, t0, "NOT EVALUATED", f"eBay listing {c['ebay']} could not be read")
            rows, text_ids, seeds = details([r]), [], ()
        else:
            prod = ae_read(c["ae"])
            if not prod or not prod["gallery"]:
                return done(out, t0, "NOT EVALUATED", f"AliExpress item {c['ae']} could not be read")
            # The supplier-side rules first, before any eBay read: a feed is mostly brands and thin
            # stock (the US feed's first 20 on 2026-09-29: gaming mice, projectors, perfumes).
            # From a feed that is a skip, never counted; for an item someone chose it is a FAIL.
            ok = [x for x in prod["skus"] if int(x["stock"] or 0) >= MIN_STOCK and not A.one_per_buyer(x)]
            risk = brand_risk(prod["brand"])
            if risk or not ok:
                why = risk or "no option has 20 or more in stock at a standing price"
                return done(out, t0, "SKIPPED" if c.get("source") == "silent" else "FAIL",
                            why + ", read before any eBay search")
            hero = fetch(prod["gallery"][0])
            gal = fps(prod["gallery"])
            found = [r for r in (ebay_photo_search(hero) if hero else []) if r["imageUrls"]]
            fps([r["imageUrls"][0] for r in found])       # all at once, not one by one
            found = uniq([r for r in found if distance(fps(r["imageUrls"][:1]), gal) <= SAME])
            if not found:
                return done(out, t0, "SKIPPED", "no eBay listing carries its photo, so no sale to price "
                            "from (speed filter)")
            rows = details(sorted(found, key=lambda r: r["total"])[:COPIES])
            text_ids, seeds = [], (c["ae"],)
        if not rows:
            return done(out, t0, "NOT EVALUATED", "no eBay listing of it could be read")
        fast = sorted((r for r in rows if r["fast"]), key=lambda r: -r["per30"])
        if not fast:
            n = len(rows)
            return done(out, t0, "SKIPPED", f"none of the {n} eBay listing{'s' * (n != 1)} read has "
                        f"{MIN_SALES_30D} or more sales in 30 days (speed filter)")
        fps([u for r in rows for u in r["imageUrls"][:3]])
        anchors = []
        for r in fast:
            if len(anchors) >= ANCHORS:
                break
            if all(distance(fps(r["imageUrls"][:1]), fps(a["imageUrls"][:1])) > SAME for a in anchors):
                anchors.append(r)
        out["followed"] = [follow(a, rows, text_ids, seeds) for a in anchors]
        return decide(out, t0)
    except Quota as e:
        return done(out, t0, "NOT EVALUATED", f"{e}: the eBay daily limit; re-check tomorrow")
    except (requests.RequestException, ValueError) as e:
        return done(out, t0, "NOT EVALUATED", f"a read failed after retries ({type(e).__name__})")


def decide(out, t0):
    # One judgment per option. Photo-matched to a listing beats looking alike, whatever the price,
    # because it is evidence about THIS item; otherwise the lower price that sells, which is the
    # stricter test.
    merged = {}
    for f in out["followed"]:
        for r in f.get("options", []):
            k, cur = (r["pid"], r["sku"]), merged.get((r["pid"], r["sku"]))
            if cur is None or (r["photo"] != "photo-matched", r["sells"]) < (cur["photo"] != "photo-matched", cur["sells"]):
                merged[k] = r
    # From CHRISTMAS_FAST_FROM a product from last year's Christmas sellers passes only on
    # Expedited, so a sale still lands before Christmas (owner, 2026-10-11: "Yes, only
    # fast-shipping gifts after November 20"). Standard shows buyers up to 29 days.
    if today() >= CHRISTMAS_FAST_FROM and str((out.get("spec") or {}).get("why", "")).startswith("Terapeak"):
        for r in merged.values():
            r["needFast"] = True
            fast_only(r)      # an option whose freight judge() already read
    if not merged:
        errs = "; ".join(f.get("error") or f"AliExpress photo search failed ({f['aeError']})"
                         for f in out["followed"] if f.get("error") or f.get("aeError"))
        if errs:
            return done(out, t0, "NOT EVALUATED", errs)
        if lanes := [f["usLane"] for f in out["followed"] if f.get("usLane")]:
            return done(out, t0, "SKIPPED", "[uslane] " + lanes[0])
        return done(out, t0, "FAIL", "[nosupplier] no supplier found by photo or keyword search")
    # A look-alike is not tied to any one listing, so it gets the lowest price that sells among
    # every listing followed (2026-09-28: a single peeler priced against a $13.45 2-pack that
    # also sells at $6.99). Only its own photo's listings can lower it further.
    low = min((f for f in out["followed"] if f.get("price") is not None), key=lambda f: f["price"])
    for r in merged.values():
        if r["photo"] == "look-alike" and r["sells"] > low["price"]:
            reprice(r, low["price"], compact([x for x in low["sellers"] if x.get("fast")]),
                    charter.limit("new_product_min_net_usd"))
    opts = sorted(merged.values(), key=rank)
    # Until the 3 best survivors (the eye sheet) have all had a freight read and, if they only look
    # alike, their own-photo check. Freight first: one AliExpress call against several eBay ones.
    # A cap of the first 3 let a 4th pass unchecked on 2026-09-29 (hooks, $0.78 at its own $7.49),
    # and a freight cap of 3 failed the ice tray unread when those 3 failed their freight.
    reads = checks = 0
    while True:
        top = [r for r in sorted(opts, key=rank) if not r["fails"]][:3]
        unread = [r for r in top if "cost" not in r]
        own = [r for r in top if r["photo"] == "look-alike" and "ownPhoto" not in r]
        if unread and reads < FREIGHT_MORE:
            add_freight(unread[0])
            reads += 1
        elif own and checks < OWN_CHECKS:
            own_photo(own[0])
            checks += 1
        else:
            break
    for r in opts:
        if not r["fails"] and "cost" not in r:
            r["fails"].append(["freight", f"freight not read ({reads} options read first, the most "
                                          f"read for one product)" if reads >= FREIGHT_MORE else
                               "freight not read (3 options above it cleared)"])
    opts.sort(key=rank)
    best = opts[0]
    out.update(best=best, survivors=[r for r in opts if not r["fails"]][:3])
    for f in out["followed"]:        # the run file keeps the closest 12 per listing, not hundreds
        f["options"] = f.get("options", [])[:12]
    if not best["fails"]:
        return done(out, t0, "SURVIVOR", f"{best['photo']}: every check cleared; Claude's eye next")
    if all(f[0] == "freight" and "(506" in f[1] for f in best["fails"]):
        return done(out, t0, "NOT EVALUATED", "AliExpress could not quote the closest option's freight "
                                              "(506, read twice); it cleared every other check")
    why = "; ".join(f[1] for f in best["fails"])
    if best["photo"] == "look-alike":
        why += "; it only looks like the listings (not photo-matched)"
    return done(out, t0, "FAIL", f"[{best['fails'][0][0]}] closest option: {why}")


def done(out, t0, verdict, reason):
    out.update(verdict=verdict, reason=reason, seconds=round(time.time() - t0, 1))
    if not out.get("group"):
        b = out.get("best") or {}
        outside = (out.get("lane") or {}).get("sellingOutsideUS") or any(
            r.get("sold") and r.get("country") not in ("US", "") for f in out.get("followed", [])
            for r in f.get("sellers", []))
        out["group"] = "A" if b.get("us") else ("B" if outside else "C")
    out["line"] = line(out)
    return out


# ---------- the batch_log line ----------

def money(x):
    return f"-${-x:.2f}" if x < 0 else f"${x:.2f}"


def line(o, verdict=None, day=None):
    b = o.get("best") or {}
    sup = "-"
    if b:
        props = ", ".join(f"{v}" for v in (b["props"] or {}).values()) or "one option"
        sup = (f"AE {b['pid']} {props}, sku {b['sku']} (${b['price']:.2f}, stock {b['stock']}"
               + (f", spec brand {b['brand']}" if b.get("brand") else "")
               + (f", ONE-PER-BUYER PROMO" if any(f[0] == "promo" for f in b["fails"]) else "")
               + (f"; ${b['ship']:.2f} {b['shipFrom']} {b['days']} days" if "ship" in b else "; freight not read")
               + f"), {b['photo']}")
    sells = "-"
    if b.get("evidence"):
        ev = b["evidence"]
        sells = (f"${b['sells']:.2f}, lowest of {len(ev)} listing{'s' * (len(ev) != 1)} of "
                 + ("the option's own photo" if b["photo"] == "own photo sells" else "the same photo")
                 + f" with {MIN_SALES_30D}+ sales in 30 days; " + ", ".join(
                     f"{r['legacyId']} ${r['total']:.2f} ({r['sold']} in {r['age']} days"
                     + (", has options" if r.get("options") else "")
                     + (f", brand {r['brand']}" if r.get("brand") else "") + ")" for r in ev[:3]))
    elif o.get("lane"):
        ln = o["lane"]
        sells = f"lane: {ln['read']} read of {ln['kept']} kept, {ln['fast']} with {MIN_SALES_30D}+ sales in 30 days"
    cost = f"${b.get('cost', b.get('price', 0)):.2f} before tax" + ("" if "cost" in b else " (item only)") if b else "-"
    n = b.get("nets")
    if n:   # the card's ad first, then the other rate (a 12% card shows 2%, a 2% card shows 12%)
        alt = ((LOW_AD, n.get("worst2"), n.get("best2")) if n["ad"] == PROMO_AD and "worst2" in n
               else (PROMO_AD, n["worst12"], n["best12"]))
        profit = (f"{money(n['worst'])} to {money(n['best'])} at {n['ad']:.0%}, {money(alt[1])} to "
                  f"{money(alt[2])} at {alt[0]:.0%}, at ${b['sells']:.2f}")
    else:
        profit = "-"
    v = verdict or f"{o['verdict']}, {o['reason']}"
    text = (f"{day or today()} | {o['name']} ({o['key']}) | {sup} | {sells} | {cost} | {profit} | "
            f"{v} (scout) | {o['group']} | {b.get('maxDays', 'not read') if b else 'n/a'}")
    # Titles are other people's text and can carry dash characters; nothing written here may.
    return re.sub("[\u2013\u2014]", "-", text)


@functools.cache  # one clock read a run: per log line it cost 4,636 reads, about 50 minutes (2026-10-14)
def today():
    import clock
    return clock.today_str()[0]


def logged(key):
    """True when a batch_log line names this key and none of its lines says to re-check it after a
    date that has passed (feedback-batch.md step 1). A NOT EVALUATED line from a failed read (eBay
    or AliExpress timing out, or the daily limit) never blocks a later check: on 2026-10-04, 346
    products were logged that way during an eBay outage and would otherwise never be read again.
    Except an eBay listing that failed to read on GONE_DAYS different days: it has ended. From
    2026-10-09 to 2026-10-12, 511 of last year's Christmas listings failed every day, at 2 reads
    each, about 1,000 of the 5,000 a day (owner, 2026-10-12: "fix the search").
    Since 2026-10-26 one day is enough (owner "yes all 6"): of 1,078 listings that ever failed, 5 read
    later, and the 2nd and 3rd tries of the rest cost about 2,800 reads from 2026-10-12 to 10-26.
    An outage no longer lands here: item_row raises on it, so its line is a failed read."""
    lines = _log_index().get(key, [])
    if len({l[:10] for l in lines if EBAY_GONE.search(l)}) >= GONE_DAYS:
        return True
    lines = [l for l in lines if not READ_FAILED.search(l)]
    if not lines:
        return False
    after = [m.group(1) for l in lines for m in [re.search(r"[Rr]e-check after (\d{4}-\d\d-\d\d)", l)] if m]
    # A line dated on or after the re-check date is that re-check: without this, one "re-check after
    # 2026-10-05" brought the live cross bracelet back every day to 2026-10-14.
    return not (after and max(after) <= today() and all(l[:10] < max(after) for l in lines))


READ_FAILED = re.compile(r"NOT EVALUATED, (?:eBay listing \d+ could not be read|AliExpress item \d+ could not be read|"
                         r"no eBay listing of it could be read|a read failed after retries|.*the eBay daily limit)")
EBAY_GONE = re.compile(r"NOT EVALUATED, eBay listing \d+ could not be read")
GONE_DAYS = 1   # eBay answered "not there"; an outage raises in item_row and is retried
_INDEX = {}     # LOG path: {key: its lines}, read once a run (logged)


def _log_index():
    """Each batch_log line under every (key) it names, read once a run and kept current by
    append_log. Read per product it was the slow part of a rerun: 7,679 lines by 2026-10-26."""
    if LOG not in _INDEX:
        idx = {}
        for l in (LOG.read_text(encoding="utf-8").splitlines() if LOG.exists() else []):
            for k in set(re.findall(r"\(([^()\s]+)\)", l)):
                idx.setdefault(k, []).append(l)
        _INDEX[LOG] = idx
    return _INDEX[LOG]


def append_log(text):
    with LOG.open("a", encoding="utf-8") as f:
        f.write(text.rstrip("\n") + "\n")
    if LOG in _INDEX:
        for k in set(re.findall(r"\(([^()\s]+)\)", text)):
            _INDEX[LOG].setdefault(k, []).append(text.rstrip("\n"))


# ---------- sheets for Claude's eye ----------

def sheet(o):
    """One row per survivor (up to 3): the eBay photo its price rests on | the option's own photo
    | the supplier's gallery photo, labelled, so the eye compares like with like."""
    from PIL import ImageDraw
    rows = o["survivors"]
    out = Image.new("RGB", (1200, 430 * len(rows)), "white")
    d = ImageDraw.Draw(out)
    for j, r in enumerate(rows):
        ev = r["evidence"][0]
        for i, u in enumerate([ev["image"], r.get("image") or r["gallery0"], r["gallery0"]]):
            raw = fetch(u) if u else None
            if raw:
                out.paste(Image.open(io.BytesIO(raw)).convert("RGB").resize((396, 396)), (400 * i, 430 * j))
        d.text((4, 430 * j + 402), f"{j + 1}. eBay {ev['legacyId']} ${ev['total']:.2f} | AE {r['pid']} "
               f"{', '.join(map(str, r['props'].values()))} ${r['cost']:.2f} | {r['photo']} | "
               f"nets ${r['nets']['worst']:.2f} at {r['nets']['ad']:.0%} | supplier video: {'yes' if r.get('video') else 'none'}"
               # The eye is the backstop for a spec brand since 2026-10-19, so the sheet names it.
               + (f" | SPEC BRAND {r['brand']}" if r.get("brand") else ""),
               fill="black")
        d.text((4, 430 * j + 416), f"eBay title: {ev.get('title', '')}", fill="black")
    path = RUNS / "eye" / f"{o['key']}.jpg"
    path.parent.mkdir(parents=True, exist_ok=True)
    out.save(path, quality=85)
    return path


def supplier_pictures(pid):
    """[(label, url)]: every picture in the supplier's gallery and in its description, from the
    saved reply. The eye sheet shows only the first gallery photo; a card judged on part of the
    pictures was proposed, then wrongly reversed, on 2026-10-03 (owner: every picture first)."""
    raw = json.loads((A.RAW_DIR / f"{pid}.product.json").read_text())
    gallery = [u for u in str(A.find(raw, "image_urls") or "").split(";") if u]
    desc = re.findall(r'<img[^>]+src="([^"]+)"', str(A.find(raw, "detail") or ""))
    try:
        mobile = json.loads(A.find(raw, "mobile_detail") or "{}").get("moduleList", [])
        desc += [m["data"]["url"] for m in mobile if m.get("type") == "image" and m.get("data", {}).get("url")]
    except (ValueError, AttributeError):
        pass
    seen, out = set(), []
    for label, urls in (("gallery", gallery), ("description", desc)):
        for u in urls:
            name = u.rsplit("/", 1)[-1]
            if name not in seen:
                seen.add(name)
                out.append((f"{label} {sum(1 for x in out if x[0].startswith(label)) + 1}", u))
    return out


def all_sheet(o):
    """Every supplier picture of every product on the eye sheet, 4 to a row, each labelled, a
    picture that would not load marked NOT LOADED. (path, loaded, total)."""
    from PIL import ImageDraw
    pics = [(f"AE {p} {label}", u) for p in dict.fromkeys(r["pid"] for r in o["survivors"])
            for label, u in supplier_pictures(p)]
    with cf.ThreadPoolExecutor(8) as ex:
        raws = list(ex.map(fetch, [u for _, u in pics]))
    rows = max(1, -(-len(pics) // 4))
    out = Image.new("RGB", (1200, 330 * rows), "white")
    d = ImageDraw.Draw(out)
    loaded = 0
    for i, ((label, _), raw) in enumerate(zip(pics, raws)):
        x, y = 300 * (i % 4), 330 * (i // 4)
        try:
            out.paste(Image.open(io.BytesIO(raw)).convert("RGB").resize((296, 296)), (x, y))
            loaded += 1
        except Exception:
            d.text((x + 90, y + 140), "NOT LOADED", fill="red")
        d.text((x + 4, y + 304), label, fill="black")
    path = RUNS / "eye" / f"{o['key']}_all.jpg"
    path.parent.mkdir(parents=True, exist_ok=True)
    out.save(path, quality=85)
    return path, loaded, len(pics)


# ---------- Jev's look, for the eye's order ----------

def jev_look(o):
    """Jev's view of a look-alike survivor: each survivor's eBay photo against its option photo, scored
    0 to 1 (same high, similar middle, different low). It ORDERS the eye's work and drops nothing
    (owner "Build all", 2026-11-02). Replayed over the 441 decided cases in scout_eye.jsonl that day
    (product data/jev_eye_test.json): as a filter it would have dropped 0 of the 29 the eye passed but
    only 14% of the fails, under the 30% bar set before the run, so it is not a filter; as an order,
    its top 40 held 12 of the 29 passes against about 3 by chance. None when Jev could not answer."""
    try:
        import jev_photos
        import typesafe_sdk as t
        c, best = t.TypeSafeClient(), None
        for r in o["survivors"][:3]:
            a = jev_photos.compare(c, r["evidence"][0]["image"], r.get("image") or r["gallery0"],
                                   jev_photos.EYE_STATE).answers["match"]
            v = {"same": 0.5 + 0.5 * a.confidence, "similar": 0.5, "unclear": 0.3,
                 "different": 0.3 * (1 - a.confidence)}[a.choice]
            if best is None or v > best["score"]:
                best = {"choice": a.choice, "confidence": round(a.confidence, 2), "score": round(v, 2)}
        return best
    except Exception as e:   # noqa: BLE001, no Jev answer leaves the order as it was, never drops
        return {"error": f"{type(e).__name__}: {str(e)[:60]}"}


def eyeorder():
    """Today's survivors not yet decided, in the order the eye should take them: photo-matched first,
    then look-alikes by Jev's score, highest first; one with no score last."""
    decided = {json.loads(l)["key"] for l in (EYE.read_text(encoding="utf-8").splitlines() if EYE.exists() else []) if l.strip()}
    rows = {}
    for f in sorted(RUNS.glob(f"{today()}_*.json")):
        for o in json.loads(f.read_text(encoding="utf-8")).get("rows", []):
            if o["verdict"] == "SURVIVOR" and o["key"] not in decided:
                rows[o["key"]] = o
    key = lambda o: (not o["reason"].startswith("look-alike"), (o.get("jev") or {}).get("score", -1))
    todo = sorted(rows.values(), key=key, reverse=True)
    print(f"EYE ORDER  {len(todo)} survivor(s) not yet decided today, the likeliest first")
    for o in todo:
        j = o.get("jev") or {}
        tag = "photo-matched" if not o["reason"].startswith("look-alike") else (
            f"Jev {j['choice']} {j['confidence']}" if "choice" in j else "Jev no answer")
        print(f"  {o['key']:28} {tag:22} eye sheet: product data/scout/eye/{o['key']}.jpg")
    return 0


# ---------- runs ----------

class Run:
    def __init__(self, log):
        RUNS.mkdir(parents=True, exist_ok=True)
        self.path = RUNS / f"{today()}_{time.strftime('%H%M%S')}.json"
        self.log, self.t0, self.rows, self.lock = log, time.time(), [], threading.Lock()

    def add(self, c):
        if self.log and logged(c["key"]):
            print(f"  {c['key']}: already logged, not re-checked")
            return None
        o = evaluate(c)
        if o["verdict"] == "SURVIVOR" and o["reason"].startswith("look-alike"):
            o["jev"] = jev_look(o)   # outside the lock: it is a few seconds of network
        with self.lock:              # products run side by side (--workers); the record is one at a time
            return self._record(o)

    def _record(self, o):
        tail = ""
        # At most LOOKALIKE_EYE look-alike survivors a run go to Claude's eye (owner "yes all 6",
        # 2026-10-26): to then 13 of 276 look-alikes passed it against 4 of 10 same-photo ones, and
        # eye checks spend the Claude usage whose limit lost the whole of 2026-10-25. One past the
        # cap is SKIPPED, never a FAIL, and comes back in 14 days: a best-seller row is not read again
        # for 14 days anyway (recent_keys), and a file's row by its re-check date (logged).
        if (o["verdict"] == "SURVIVOR" and o["reason"].startswith("look-alike") and LOOKALIKE_EYE <= sum(
                1 for x in self.rows if x["verdict"] == "SURVIVOR" and x["reason"].startswith("look-alike"))):
            back = (dt.date.fromisoformat(today()) + dt.timedelta(days=14)).isoformat()
            o.update(verdict="SKIPPED", reason=f"look-alike past this run's {LOOKALIKE_EYE} eye checks, "
                                               f"re-check after {back}")
            o["line"] = line(o)
        if o["verdict"] == "SURVIVOR":
            try:
                path, n, total = all_sheet(o)
                o["pictures"] = {"sheet": str(path.relative_to(HERE)), "loaded": n, "total": total}
            except Exception as e:  # noqa: BLE001, a sheet that cannot be made blocks confirm, not the run
                o["pictures"] = {"sheet": f"not made: {e}", "loaded": 0, "total": 0}
            j = o.get("jev") or {}
            tail = (f"  {'Jev ' + j['choice'] + ' ' + str(j['confidence']) + ',' if 'choice' in j else ''}"
                    f"  eye sheets: {sheet(o).relative_to(HERE)} and {o['pictures']['sheet']} "
                    f"(every supplier picture: {o['pictures']['loaded']} of {o['pictures']['total']} loaded)")
        self.rows.append(o)
        if self.log:
            with SEEN.open("a") as f:
                f.write(json.dumps({"date": today(), "key": o["key"], "verdict": o["verdict"]}) + "\n")
        self.path.write_text(json.dumps(dict(started=self.t0, seconds=round(time.time() - self.t0),
                                             rows=no_names(self.rows)), indent=1) + "\n", encoding="utf-8")
        print(f"  {o['verdict']:13} {o['key']}: {o['reason']} ({o['seconds']}s){tail}", flush=True)
        # A FAIL is always a line. A skip is a line only for a candidate someone chose (a file or
        # an item); a shop's or a feed's slow listing is just not a candidate, and is kept only in
        # scout_seen.jsonl so it is not read again for 14 days.
        if self.log and (o["verdict"] == "FAIL" or o.get("source") != "silent" and o["verdict"] != "SURVIVOR"):
            append_log(o["line"])
        if self.log and o["verdict"] == "FAIL":
            watch_add(o)
        return o

    def summary(self):
        n = lambda v: sum(1 for o in self.rows if o["verdict"] == v)
        secs = round(time.time() - self.t0)
        counted = n("FAIL") + n("SURVIVOR")
        print(f"\n{len(self.rows)} read in {secs // 60} min {secs % 60} s: {n('SURVIVOR')} survivor(s), "
              f"{n('FAIL')} fail, {n('SKIPPED')} skipped (speed filter, or a feed item's brand or stock), {n('NOT EVALUATED')} not "
              f"evaluated. Counted toward the day: {counted}"
              + (f" ({round(counted * 3600 / secs)} an hour)" if secs else "") + f". Run file: {self.path.relative_to(HERE)}")
        return counted


READS = DATA / "ebay_reads.jsonl"   # one line per run: where each day's 5,000 eBay reads went


def reads_ledger(tool, start, end, path=None, **more):
    """Append what one run spent of eBay's daily Browse reads: the count left before and after, from
    eBay's own rate-limit answer (quota(), which costs no read). WHY: until 2026-11-10 nothing kept
    this, so "the search checked 18 of 40" could not be traced to a spender; the refill's 4,000 reads
    a day were found only by counting scan files (demand_scan.pointless). A run that crosses eBay's
    07:00 UTC reset shows more left after than before: the line keeps both numbers as read.
    Read it with `python scout.py reads`. Says nothing when eBay gave no count."""
    if start is None or end is None:
        return None
    row = {"date": today(), "utc": time.strftime("%H:%M", time.gmtime()), "tool": tool,
           "before": start, "after": end, "used": start - end, **more}
    with (path or READS).open("a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")
    return row


def reads_report(days=7, path=None):
    """Per day and tool: runs, reads used, products counted. Lines that crossed the reset are named."""
    p = path or READS
    rows = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []
    cut = (dt.date.fromisoformat(today()) - dt.timedelta(days=days)).isoformat()
    by = {}
    for r in rows:
        if r["date"] > cut:
            b = by.setdefault((r["date"], r["tool"]), [0, 0, 0, 0])
            b[0] += 1
            b[1] += max(r["used"], 0)
            b[2] += r.get("counted") or 0
            b[3] += r["used"] < 0
    if not by:
        print(f"No eBay read lines in the last {days} days ({p.name}).")
    for (day, tool), (n, used, counted, crossed) in sorted(by.items()):
        print(f"{day}  {tool:<18} {n} run(s), {used} eBay reads"
              + (f", {counted} products counted, {used / counted:.0f} reads a product" if counted else "")
              + (f" ({crossed} run(s) crossed eBay's daily reset and are not in the count)" if crossed else ""))
    return 0


def floor():
    """QUOTA_FLOOR plus the reads the calendar's due checks still need (due.reads_owed)."""
    import due
    return QUOTA_FLOOR + due.reads_owed()


def check_quota():
    left = quota()
    if left is not None and left < floor():
        raise Quota(f"eBay reads left today: {left}, under {floor()} ({QUOTA_FLOOR} reserve plus "
                    f"{floor() - QUOTA_FLOOR} kept for the calendar's due checks, python due.py)")
    return left


# ---------- sources ----------

def load_candidates(path, keys=()):
    out = []
    for c in json.loads(Path(path).read_text()):
        if keys and c["key"] not in keys:
            continue
        out.append({**c, "source": "file"})
    return out


def feed_items(name, limit, pages=5):
    """Group A or C: an AliExpress feed, best-selling first, skipping items read in 14 days."""
    seen = recent_keys()
    for page in range(1, pages + 1):
        r = A.call("aliexpress.ds.recommend.feed.get",
                   {"feed_name": FEEDS.get(name, name), "target_currency": "USD", "target_language": "EN",
                    "country": "US", "page_size": str(limit), "page_no": str(page), "sort": "volumeDesc"},
                   session=ae_tok())
        items = A.as_list(A.find(r, "traffic_product_d_t_o"))
        if A.error_of(r) or not items:
            print(f"  feed {name} page {page}: {A.error_of(r) or 'no items'}; stopping this source")
            return
        for p in items:
            key = f"ae-{p['product_id']}"
            if key not in seen:
                yield {"key": key, "name": (p.get("product_title") or "")[:70], "ae": str(p["product_id"]),
                       "source": "silent", "group": "A" if name == "us" else None}


def recent_keys(days=14):
    cut = (dt.date.fromisoformat(today()) - dt.timedelta(days=days)).isoformat()
    rows = [json.loads(l) for l in SEEN.read_text().splitlines() if l.strip()] if SEEN.exists() else []
    return {r["key"] for r in rows if r["date"] >= cut}


# Where the 14 passes to 2026-09-29 clustered: car, home, and nail and beauty. demand_scan.NEW_CATS
# is all of those departments. 45220 (hair accessories) is gated for this account: the claw clips'
# publish answered 25019, 2026-09-26. The first 165 of the 2026-09-24 scan were read by hand then.
FIRST_CATS = {"3270", "43502", "10033", "259338", "259345", "20620",
              "26677", "20697", "63514", "20652", "20635", "47945", "11854"}
# Owner "Yes proposal", 2026-10-21: eBay Motors (taxonomy tree 100) is gated too. Its publish answers
# 25005 under EBAY_US and the Inventory API refuses EBAY_MOTORS_US (products.aspect_gaps, 2026-10-03),
# so a pass there can never be listed. To 2026-10-21 these took 189 checks and 13 passes, all
# unpublishable, and 34998 led cat_scores, so every refill steered toward them. Each answered 62005
# to the Taxonomy API that day; the list is every category demand_scan.py named that did.
MOTORS_CATS = {"34998", "6028", "262266", "262202", "262199", "180120", "262204", "262195", "9887",
               "14769", "262198", "179448", "179442", "179443", "43998", "180136"}
GATED_CATS = {"45220"} | MOTORS_CATS
READ_BY_HAND = {"demand_scan_2026-09-24.json": 165}
# Where to look first, and how it pivots. A category's score is (passes + head start) / (checked +
# 10), from its own lines in the batch log, so the head start fades as a category is checked: one
# that keeps failing sinks below untried ones, one that passes rises (owner, 2026-09-30: "adaptable").
# The head start went to home cleaning and closet storage from 2026-09-30 and to the week's pass
# categories from 2026-10-02 (docs/owner-decisions.md); since 2026-10-24 it goes to LOOKS_CATS.
#
# LOOKS FIRST, HOUSEHOLD UTILITY LAST (owner "Yes 1 to 7 plus drafts", 2026-10-24, idea 2). Passing
# the checks is not selling, and cat_scores reads only the first. lifecycle_status.json, 28 days to
# 2026-10-24: the 34 live listings bought for their look or as a gift (jewellery, watch, nail and
# hair, figurines, novelty, decor, wheel and seat covers) were shown 2,854 times for 309 views
# (10.8%) and all 3 sales; the 33 utility ones (cleaning, storage, kitchen, bath, hardware, tools)
# 2,149 times for 84 views (3.9%) and none; the 12 from the old head-start categories 814 times for
# 26 views and none. Claude sorted the listings into the two groups, and 3 sales is a lead, not
# proof. So the list is read LOOKS_CATS first, then the rest, then UTILITY_CATS (tier), each part in
# its old order; a looks category no scan has read is read before the list is built (main). A
# preference, never a check. Readout and stop rule: calendar `looks-first-readout`.
LOOKS_CATS = {
    # already scanned: winter sports (the balaclavas), nail, hair, figurines, decor
    "36259", "47945", "260764", "260772", "107965", "11854", "11855", "20498", "36025", "10033",
    "10034", "262984", "52373", "2996", "52357", "163570",
    # demand_scan.LOOKS_NEW, read from 2026-10-25: jewellery, watches, hats, gloves, socks, beauty, gifts
    "261987", "155101", "50647", "67681", "50692", "43205", "50677", "261999", "137839", "137856",
    "137843", "31387", "98624", "262017", "62175", "62172", "163588", "82591", "82597", "261628",
    "16102", "20702", "166725", "45237",
}
UTILITY_CATS = {
    # home cleaning, laundry, closet and storage (the old head start)
    "259338", "259345", "20620", "43502", "46534", "259341", "259344", "112579", "108412", "29509",
    "129609", "161648", "260133", "43503", "36024", "43506", "43504", "159897", "159898", "20621",
    "116743", "43516", "20622", "20624", "122772", "122847", "170626", "259340",
    # kitchen, bath, tools, office
    "20635", "20652", "177009", "259321", "20646", "46283", "20643", "11703", "116005", "20641",
    "178053", "134727", "122939", "20651", "46285", "11874", "26677", "260590", "260560", "3244",
    "29523", "130140", "260176", "159907", "25298",
}
FOCUS_CATS = LOOKS_CATS


def tier(cat):
    """0 for a looks or gift category, 2 for household utility, 1 for the rest: the list's order."""
    return 0 if cat in LOOKS_CATS else 2 if cat in UTILITY_CATS else 1


# Owner yes, 2026-10-02 (goal 3, 22 of 832 passed in 7 days): sink holiday decor and party supply (1
# pass in 82 checks, 40 failed as brands or licences), and skip disc sets and named brands before any
# check (TITLE_SKIP).
LOW_CATS = {"31587", "170090", "16086"}
# Owner "yes 3", 2026-10-15: car, tool and collectible brands that Claude's eye check failed every time
# (108 checked to 2026-10-14, 0 passed; 146 of October's 349 eye-check fails were brands or licences).
# Owner "Yes 3", 2026-10-19: `brand_risk` reads this list against the SUPPLIER'S spec name too, and
# it was missing 9 brands that had been rejected only by the blanket rule now lifted. Twitch and
# Upwork were measured and left out on purpose: they are platforms rather than makers of goods, and
# \btwitch\b would skip legitimate fishing rows ("twitch bait"). The eBay brand test still catches
# either if a listing actually sells it.
TITLE_SKIP = re.compile(r"\b(dvd|blu-?ray|\d+-?bd|\d+-?discs?|season|series|region ?1|pokemon|disney|"
                        r"marvel|star wars|great value|needoh|keurig|force factor|nfl|nba|mickey|chiefs|department of sanitation|"
                        r"honda|toyota|ford|f-?150|chevrolet|chevy|silverado|bmw|porsche|hyundai|mazda|nissan|yamaha|suzuki|"
                        r"land rover|range rover|jeep|dewalt|milwaukee|snap-?on|craftsman|porter cable|black ?(?:&|and) ?decker|"
                        r"kobalt|swarovski|hallmark|lego|lemax|grinch|lionel|"
                        r"bandai|brickpanda|harley ?davidson|hot toys|kayou|keeppley|maisto|"
                        r"murata|the ordinary|"
                        # Owner "yes all 6", 2026-10-26: the brands Claude's eye failed from 2026-10-18
                        # to 10-26 (54 of 286 eye checks were brand fails), each read about 60 eBay
                        # reads first. Names that are also plain words (apple, coach, ping, merit,
                        # azure, plano, nest) are left out on purpose, as twitch is above.
                        r"owala|freesip|hydro ?flask|pandora|kendra scott|skinoren|wayne goss|davines|"
                        r"kerastase|dyson|seiko|raketa|casio|g-?shock|nintendo|joy-?con|louis vuitton|"
                        r"lectric|sylvania|vegamour|epson|bombas|dr\.? ?pepper|sram|shimano|bts|"
                        r"royale high|mcintosh|veuve clicquot|ferrari|green lantern|ghibli|totoro|sanrio|"
                        r"cinnamoroll|kuromi|hello kitty|bath (?:&|and) body works|mercedes|jbl|tascam|"
                        r"bostitch|nebo|recaro|hair biolabs|pinky pop|nhl|mlb|stanley cup|nike|"
                        r"cohiba|mossy oak)\b", re.I)
# Parts that fit a named brand pass when the title says so first (owner "yes both", 2026-10-26;
# eBay's search manipulation policy asks for "fits", "for" or "compatible with" before the name).
# Only these part brands: tools and cars failed the eye every time (2026-10-15), and jewelry,
# clothing and fashion accessories may not carry the words at all. Except "for Apple Watch" on a
# watch band (owner "allow Apple Watch band", 2026-10-28): the title says "for Apple Watch", the band
# carries no Apple mark, and "apple" on its own stays refused.
PART_BRANDS = r"(?:epson|tascam|lectric|nintendo|jbl|shimano|sram|dyson|apple watch)\b"
COMPAT = re.compile(r"\b(?:for|fits|compatible with)\s+(?:the\s+)?" + PART_BRANDS, re.I)


def skipped(title):
    """TITLE_SKIP's match in a title once each "for <part brand>" is taken out, or None."""
    return TITLE_SKIP.search(COMPAT.sub(" ", title or ""))


# A material named in a card's title must be in the supplier's own spec or written description, and
# a magnet there or in the supplier's own title (owner "Yes 1 to 3", 2026-10-28). 8 of the 47 voided
# cards to 2026-10-27 named one the record did not show (satin, EVA, leather, stainless, copper, a
# magnetic clasp), most after the yes. Glass is left out: "Glass Cleaning Tool" names a use.
MATERIALS = re.compile(r"\b(leather|suede|satin|silk|cotton|linen|wool|cashmere|velvet|bamboo|wood(?:en)?|"
                       r"ceramic|porcelain|silicone|eva|stainless|brass|copper|titanium|"
                       r"alumin(?:um|ium)|sterling|925|tungsten|carbon fiber|magnet(?:ic|s)?|marble|jade|"
                       r"alcantara)\b", re.I)
# Honest wording that names a material without claiming it: "Copper Tone", "PU Leather".
NOT_CLAIM = re.compile(r"\b(?:faux|pu|imitation|vegan|synthetic|artificial)\s+[\w-]+|"
                       r"\b[\w-]+[\s-](?:tone|colou?r|finish|look|effect|style|print|pattern)\b", re.I)
STEM = lambda w: re.sub(r"^(magnet|alumin|wood).*", r"\1", w.lower())


def spec_text(raw):
    """The supplier's spec values (colour fields left out: "Copper" there is a colour, not a metal)
    and its written description, lower case, from one saved product reply."""
    props = A.as_list(A.find(raw, "ae_item_properties"))
    vals = [str(p.get("attr_value") or "") for p in props
            if not re.search(r"colou?r", str(p.get("attr_name") or ""), re.I)]
    desc = re.sub(r"<[^>]+>", " ", str(A.find(raw, "detail") or ""))
    return " ".join(vals + [desc]).lower()


def unshown_materials(title, text, ae_title=""):
    """Every material the title claims that `text` (spec_text) does not name. A magnet may also
    rest on the supplier's own title: its spec has no field for one."""
    claims = dict.fromkeys(STEM(m) for m in MATERIALS.findall(NOT_CLAIM.sub(" ", title or "")))
    seen = lambda w: re.search(r"\b" + re.escape(w), text + (" " + ae_title.lower() if w == "magnet" else ""))
    return [w for w in claims if not seen(w)]


PER_CAT = 15      # at most this many rows from one category before the next gets a turn
# A category with no pass in this many checks is no longer read (owner "yes all 6", 2026-10-26: 29
# categories had 0 passes in 10 or more checks, while the best, 34998, passed 9 of 37).
DEAD_CHECKS = 15
dead = lambda s: bool(s) and s[1] >= DEAD_CHECKS and s[2] == 0   # s: a cat_scores value
SLOW_DAYS = 10    # demand_items reads listings delivered in this many days or more first
PRICE_FIRST = (25.0, 50.0)   # ...and before even those, rows a buyer pays this much for (owner, 2026-10-20)
# Owner "Yes proposal", 2026-10-26, under goal 3's 1 in 20 rule (16 of 449 in the 7 days to 10-25).
# Read from every decided product since 2026-09-24, eBay Motors left out: listings under $10 or over
# $50 passed 2 of 363; at $10 to $50, those selling 2 to 4 a month passed 16 of 290 (1 in 18) and the
# faster ones 17 of 771 (1 in 45). Stop rule: calendar `search-direction-readout`.
PRICE_BAND = (10.0, 50.0)    # a best-seller row outside this (price plus shipping) is not read at all
SLOW_SELL = 4                # rows selling under this many a month are read first


def in_band(r):
    return PRICE_BAND[0] <= r["price"] + (r.get("shipCost") or 0) <= PRICE_BAND[1]
CHRISTMAS_FAST_FROM = "2026-11-20"   # Christmas-file products need Expedited from this day (decide)


def cat_scores():
    """{category: (score, checked, passed)} from each product's latest verdict in the batch log,
    for every category a demand_scan file names."""
    import demand_scan as D
    cat = {}
    for path in sorted(DATA.glob("demand_scan_*.json")):
        for c in json.loads(path.read_text()):
            for r in c["rows"]:
                cat[f"ebay-{r['itemId']}"] = c["cat"]
    last = {}
    for line in (LOG.read_text(encoding="utf-8").splitlines() if LOG.exists() else []):
        k, v = re.search(r"\((ebay-\d+)\)", line), re.search(r"\| (PASS|FAIL)\b", line)
        if k and v and k.group(1) in cat:
            last[k.group(1)] = v.group(1)
    out = {}
    for c in set(cat.values()) | set(D.ALL_CATS):
        done = [v for k, v in last.items() if cat[k] == c]
        head = 1.0 if c in FOCUS_CATS else 0.1 if c in LOW_CATS else \
            0.5 if c in FIRST_CATS or c in D.NEW_CATS else 0.25
        out[c] = ((done.count("PASS") + head) / (len(done) + 10), len(done), done.count("PASS"))
    return out


def demand_items():
    """eBay's best-seller list: unbranded rows selling 2 or more a month in every demand_scan_*.json,
    best-scoring category first (cat_scores), PER_CAT rows from each in turn, then the rest; each
    category's rows by sales a month; slow-delivery rows first, PRICE_FIRST rows before those, and
    rows selling under SLOW_SELL a month before all of that. Only PRICE_BAND rows; skips a row named
    in the batch log or read in 14 days."""
    seen, score = recent_keys(), cat_scores()
    text = LOG.read_text(encoding="utf-8") if LOG.exists() else ""
    rows = {}
    for path in sorted(DATA.glob("demand_scan_*.json")):
        scan = sorted((r for c in json.loads(path.read_text()) for r in c["rows"]
                       if not r.get("branded") and (r.get("perMo") or 0) >= MIN_SALES_30D),
                      key=lambda r: -r["perMo"])
        for r in scan[READ_BY_HAND.get(path.name, 0):]:
            rows.setdefault(str(r["itemId"]), r)
    rows = [r for i, r in rows.items()
            if r["cat"] not in GATED_CATS and not skipped(r["title"]) and in_band(r)
            and r.get("country") != "US"     # us_priced(): US rows from scans before 2026-10-03
            and not dead(score.get(r["cat"])) and i not in text and f"ebay-{i}" not in seen]
    print(f"  categories with 0 passes in {DEAD_CHECKS}+ checks, not read: "
          f"{sum(1 for s in score.values() if dead(s))}")
    by_cat = {}
    for r in sorted(rows, key=lambda r: -r["perMo"]):
        by_cat.setdefault(r["cat"], []).append(r)
    order = sorted(by_cat, key=lambda c: -score.get(c, (0,))[0])
    print("  categories, best first (score, checked, passed, rows left): " + ", ".join(
        f"{c} {score.get(c, (0, 0, 0))[0]:.3f}/{score.get(c, (0, 0, 0))[1]}/{score.get(c, (0, 0, 0))[2]}"
        f"/{len(by_cat[c])}" for c in order[:8]))
    first = [r for c in order for r in by_cat[c][:PER_CAT]]
    rest = [r for c in order for r in by_cat[c][PER_CAT:]]
    # Slow-delivery rows first (owner yes, 2026-10-01): a listing delivered in SLOW_DAYS or more
    # ships from China, so AliExpress has it. 2026-09-29 to 10-02: 6 of 90 such rows passed, 3 of
    # 469 faster ones. A preference, never a check: the owner's test is profit and on-time delivery
    # ("Just find profitable listings that we can deliver on time", 2026-10-02, ending the slow-only
    # rule of that morning), so the faster rows still follow in the same order.
    slow = [r for r in first + rest if (r.get("shipDays") or 0) >= SLOW_DAYS]
    print(f"  slow-delivery rows ({SLOW_DAYS}+ days) first: {len(slow)} of {len(first + rest)} rows")
    ordered = slow + [r for r in first + rest if r not in slow]
    # $25 to $50 rows ahead of all of that (owner "Yes", 2026-10-20), each group keeping the order
    # above. Read to 2026-10-20: these made about $30 of profit a sale per 100 checked, against
    # about $20 at $10 to $15 (4.2% passing at $7.27 against 7.3% at $2.75), and eBay's China and
    # Hong Kong listings sell nearly as often at $30 to $50 as at $10 to $15 (1.12 against 1.40 a
    # month). A preference, never a check. Stop rule: calendar `price-first-readout`.
    lo, hi = PRICE_FIRST
    pricey = {id(r) for r in ordered if lo <= r["price"] + (r.get("shipCost") or 0) <= hi}
    print(f"  ${lo:.0f} to ${hi:.0f} rows first: {len(pricey)} of {len(ordered)} rows")
    ordered = [r for r in ordered if id(r) in pricey] + [r for r in ordered if id(r) not in pricey]
    # Slow sellers ahead of that (PRICE_BAND's note), each group keeping the order above.
    ordered.sort(key=lambda r: r["perMo"] >= SLOW_SELL)
    print(f"  selling under {SLOW_SELL} a month first: {sum(1 for r in ordered if r['perMo'] < SLOW_SELL)} of "
          f"{len(ordered)} rows (only ${PRICE_BAND[0]:.0f} to ${PRICE_BAND[1]:.0f} rows are read)")
    # Looks and gift rows first, household utility last (owner "Yes 1 to 7 plus drafts", 2026-10-24):
    # a stable sort, so each tier keeps the speed, price and delivery order above.
    ordered.sort(key=lambda r: tier(r["cat"]))
    print("  looks rows first, utility last: " + ", ".join(
        f"{n} {sum(1 for r in ordered if tier(r['cat']) == t)}" for t, n in ((0, "looks"), (1, "other"), (2, "utility"))))
    for r in ordered:
        yield {"key": f"ebay-{r['itemId']}", "name": r["title"][:70], "ebay": str(r["itemId"]),
               "source": "silent", "group": "C"}


# ---------- watch list ----------

def _load(path, empty):
    return json.loads(path.read_text()) if path.exists() else empty



def no_names(x):
    """A copy with every eBay seller's username left out: the store keeps no other user's name
    (owner, 2026-10-02, eBay Marketplace Account Deletion)."""
    if isinstance(x, dict):
        return {k: no_names(v) for k, v in x.items() if k != "seller"}
    if isinstance(x, list):
        return [no_names(v) for v in x]
    return x


def watch_add(o):
    """A photo-matched option that failed ONLY on stock is re-read daily (plan item 6)."""
    b = o.get("best") or {}
    if [f[0] for f in b.get("fails", [])] != ["stock"] or b.get("photo") != "photo-matched":
        return
    d = _load(WATCH, {"items": []})
    if any(w["pid"] == b["pid"] and w["sku"] == b["sku"] for w in d["items"]):
        return
    d["items"].append({"key": o["key"], "pid": b["pid"], "sku": b["sku"], "props": b["props"],
                       "stock": b["stock"], "price": b["price"], "added": today(), "spec": o.get("spec")})
    WATCH.write_text(json.dumps(d, indent=1) + "\n")
    print(f"    watch list: added {o['key']} (stock {b['stock']})")


def watch():
    d = _load(WATCH, {"items": []})
    for w in d["items"]:
        p, err = A.product(w["pid"], ae_tok())
        s = next((s for s in (p or {}).get("skus", []) if str(s["sku_id"]) == w["sku"]), None)
        if not s:
            print(f"  {w['key']}: {err or 'option gone'}")
            continue
        now, price = int(s["stock"] or 0), float(s["price"] or 0)
        mark = "NOW 20+: re-run it" if now >= MIN_STOCK else "still short"
        print(f"  {w['key']}: stock {w['stock']} -> {now}, ${w['price']:.2f} -> ${price:.2f}. {mark}")
        if now >= MIN_STOCK and w.get("spec"):
            print(f"      python scout.py item {w['spec'].get('ebay') or w['spec'].get('ae') or ''}"
                  if not w["spec"].get("q") else f"      spec: {json.dumps(w['spec'])}")


# ---------- after the eye check ----------

def last_survivor(key):
    for f in sorted(RUNS.glob("*.json"), reverse=True):
        for o in reversed(json.loads(f.read_text()).get("rows", [])):
            if o["key"] == key:
                if o["verdict"] != "SURVIVOR":
                    raise SystemExit(f"{key}: its last read ({f.name}) is {o['verdict']}, not a survivor")
                return o
    raise SystemExit(f"{key}: no scout read on file")


UNDERCUT = 0.50   # owner "Yes 1 and 2", 2026-10-04: price just under the cheapest identical listing


def undercut(sells, cost, ad, cat=None):
    """The card's price: UNDERCUT under the cheapest identical listing's price, raised back toward
    it only as far as the worst-case floor needs, never above it (owner, 2026-10-04). A
    product that does not clear the floor at the competitor's own price already failed."""
    floor = charter.limit("new_product_min_net_usd")
    cents = round(sells * 100)
    for c in range(max(cents - round(UNDERCUT * 100), 1), cents + 1):
        if charter.new_product_net(c / 100, cost, ad, cat=cat) >= floor:
            return c / 100
    return sells


def confirm(key, title, name, price=None, ad=None, pick=1, differs=None, title_ok=False):
    """After the eye check: survivor number `pick` on the sheet becomes a card and a PASS line.
    The price defaults to undercut(): $0.50 under the price that sells, or as close under it as the
    floor allows; tickets.propose refuses one under the floor.

    The card is filed under `name`, the product's own key (owner, 2026-10-03), because that is the
    key products.py publishes under: a card filed under the competitor's eBay id had to be voided
    and re-proposed with the owner's yes copied over, four times. It is refused while any supplier
    picture on the all-pictures sheet did not load: every picture is seen before a card.

    It is also refused while the card's or the eBay listing's title looks like a live listing's
    (live_lookalikes) until the eye has seen both photos and says why they differ (`differs`),
    which goes into the card the owner reads.

    And once while the title lacks a word that at least half of the rival titles carry
    (lifecycle.rival_gap, owner "Yes, build it", 2026-11-10: one eBay search for the first 3 main
    words of the listing the price rests on). Add the words that are true of this item, or run
    again with `title_ok`. A preference, never a check: a failed search is said and passed over."""
    import tickets
    o = last_survivor(key)
    pic = o.get("pictures") or {}
    if not pic or not pic["total"] or pic["loaded"] < pic["total"]:
        raise SystemExit(f"{key}: {pic.get('loaded', 0)} of {pic.get('total', '?')} supplier pictures loaded "
                         f"({pic.get('sheet', 'no all-pictures sheet')}). Every picture is seen before a card: "
                         f"read it again (python scout.py item <eBay id>) and open both eye sheets.")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)+", name or ""):
        raise SystemExit(f"--name {name!r}: the product's own key, lower case words joined by hyphens, "
                         "for example shoe-boxes-12pk-black")
    if (HERE / "product data" / "products" / f"{name}.json").exists():
        raise SystemExit(f"--name {name}: a product file with that key already exists")
    if m := re.search(r"\b" + PART_BRANDS, COMPAT.sub(" ", title), re.I):
        raise SystemExit(f"--title names {m.group(0)!r} on its own: a part brand only follows \"for\", "
                         f"\"fits\" or \"compatible with\" (eBay's search manipulation policy)")
    if m := skipped(title):
        raise SystemExit(f"--title names the brand {m.group(0)!r}: a card's title carries no brand")
    b = o["best"] = o["survivors"][pick - 1]
    looks = live_lookalikes(title, b["evidence"][0].get("title") or "")
    if looks and not differs:
        path = live_sheet(key, b, looks)
        names = "; ".join(f"{k} ({', '.join(w)})" for k, _, w in looks)
        raise SystemExit(f"{key}: the title looks like live {names}. Open {path}. The same item, print or "
                         f"design: python scout.py reject {key} duplicate \"<why>\". Different: run confirm "
                         f"again with --differs \"<what differs, as seen>\"")
    raw = A.RAW_DIR / f"{b['pid']}.product.json"
    if not raw.exists():
        ae_read(b["pid"])
    if not raw.exists():
        raise SystemExit(f"{key}: the supplier record {raw.name} could not be read, so the title's "
                         "materials cannot be checked")
    raw = json.loads(raw.read_text())
    if gaps := unshown_materials(title, spec_text(raw), str(A.find(raw, "subject") or "")):
        raise SystemExit(f"--title claims {', '.join(gaps)}, which the supplier's spec and description "
                         f"(AE {b['pid']}) do not show. Use the record's words, or 'tone', 'colour', "
                         "'look' or 'PU' where the title only names a look")
    if not title_ok:
        import lifecycle
        try:
            g = lifecycle.rival_gap(ebay_tok(), title, like=b["evidence"][0].get("title"))
        except requests.RequestException as e:
            g = print(f"title words not checked: the eBay search failed ({type(e).__name__})") or {}
        if g.get("lacks"):
            raise SystemExit(f"{key}: of the first {g['of']} different titles eBay shows for {g['q']!r}, at least "
                             f"half carry words this title lacks: "
                             + ", ".join(f"{w} ({c})" for w, c in g["lacks"][:8])
                             + ". Add the ones that are true of this item and that the supplier record backs, "
                             "then run confirm again; to keep the title as it is, add --title-ok")
    if ad is None:
        top = charter.limit("new_product_default_ad")
        ad = card_ad(price or undercut(b["sells"], b["cost"], top, b.get("cat")), b["cost"], b.get("cat"))
    ad = float(ad)
    price = float(price or undercut(b["sells"], b["cost"], ad, b.get("cat")))
    ev = b["evidence"][0]
    summary = (f"AE {b['pid']} {', '.join(map(str, b['props'].values())) or 'one option'} sku {b['sku']} "
               f"${b['price']:.2f} + ${b['ship']:.2f} from {b['shipFrom']}, {b['days']} days (policy "
               f"{b['policy']}), stock {b['stock']}, {b['photo']}; sells at ${b['sells']:.2f} "
               f"({ev['legacyId']}, {ev['sold']} in {ev['age']} days); supplier video: "
               + (", ".join(b.get("video") or []) or "none"))
    fields = {"price": price, "cost": b["cost"], "ad": ad, "title": title}
    if b.get("cat"):
        fields["cat"] = b["cat"]     # the fee's category (list.fees_basis); tickets.py nets the card with it
    if looks:
        summary += f"; looks like live {', '.join(k for k, _, _ in looks)}, differs: {differs}"
    card = tickets.propose("NEW_LISTING", name, fields,
                           summary=f"from {key}. {summary}")
    b["sells"], b["nets"] = price, nets(price, b["cost"], ad, b.get("cat"))
    append_log(line(o, verdict=f"PASS, card {card['id']} ({name}), photos checked by Claude"))
    eye_record(o, "PASS", f"survivor {pick}, card {card['id']} ({name})")
    print(f"card {card['id']} proposed under {name}; PASS line written")


def eye_record(o, verdict, why, code=None):
    """One line in scout_eye.jsonl: the links to every picture the eye compared, and its verdict.
    The sheets themselves are not kept (product data/scout/ is gitignored, and they would add
    megabytes a day); the links rebuild them while the pages exist. Owner "Yes 9a", 2026-10-18,
    so a later model's eye can be checked against these verdicts."""
    rows = []
    for r in o["survivors"]:
        ev = r["evidence"][0]
        rows.append(dict(ebay=ev["legacyId"], ebayImage=ev.get("image"), ebayTitle=ev.get("title"),
                         ae=r["pid"], sku=r["sku"], props=r["props"], optionImage=r.get("image"),
                         gallery0=r.get("gallery0"), photo=r["photo"]))
    pics = {}
    for pid in dict.fromkeys(r["ae"] for r in rows):
        try:
            pics[pid] = [u for _, u in supplier_pictures(pid)]
        except (OSError, ValueError):
            pics[pid] = None
    with EYE.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(dict(date=today(), key=o["key"], name=o.get("name"), verdict=verdict, code=code,
                                 why=re.sub("[\u2013\u2014]", "-", why), survivors=rows,
                                 supplierPictures=pics)) + "\n")


def reasons(days=7):
    """Why the batch said no over the last `days` logged days, by reason code, with the eye's own
    record beside it (owner "go", 2026-10-19).

    Nothing here is kept up to date by hand: the codes are read off the lines the run already
    writes, and a FAIL line from before 2026-10-19 carries none, so it is counted as such.
    The split at the end is the one that decides whether a look-alike is worth the eye's time.
    """
    import goals as G
    lines = LOG.read_text(encoding="utf-8").splitlines() if LOG.exists() else []
    seen = sorted({l[:10] for l in lines if re.match(r"\d{4}-\d\d-\d\d \|", l)})[-days:]
    if not seen:
        return print("REASONS  the batch log has no dated line")
    checked = passed = 0
    for d in seen:
        c, p = G.batch_day(lines, d)
        checked, passed = checked + c, passed + p
    codes = {}
    for l in lines:
        m = re.search(r"\| FAIL, (?:\[([a-z]+)\])?", l)
        if l[:10] in seen and m:
            k = m.group(1) or "(no code: before 2026-10-19)"
            codes[k] = codes.get(k, 0) + 1
    rate = f"1 in {checked / passed:.0f}" if passed else "none passed"
    print(f"REASONS  {seen[0]} to {seen[-1]}, {len(seen)} logged day(s) of {LOG.name}")
    print(f"  checked {checked}, passed {passed} ({rate}; goal 3's bar is 1 in 20)")
    print("  every FAIL by reason")
    for k, n in sorted(codes.items(), key=lambda x: -x[1]):
        print(f"    {n:4d}  {k:12} {EYE_CODES.get(k, '')}")
    rows = [json.loads(l) for l in (EYE.read_text(encoding="utf-8").splitlines() if EYE.exists() else [])]
    print(f"  the eye's own record, {len(rows)} decided case(s) in {EYE.name}")
    for label, want in (("a same-photo candidate on the sheet", True), ("look-alikes only", False)):
        g = [r for r in rows if any(x["photo"] == "photo-matched" for x in r["survivors"]) == want]
        print(f"    {label:36} {len(g):4d} product(s), {sum(r['verdict'] == 'PASS' for r in g)} passed")


def replay_sheet(r):
    """One decided case from the eye log, drawn again from the links it kept: per survivor the
    eBay photo, the option's photo and the supplier's gallery photo. No price and no verdict, so
    what is judged is the one question the eye answers: is this the same item."""
    from PIL import ImageDraw
    rows = r["survivors"][:3]
    out = Image.new("RGB", (1200, 430 * max(1, len(rows))), "white")
    d = ImageDraw.Draw(out)
    for j, x in enumerate(rows):
        for i, u in enumerate([x.get("ebayImage"), x.get("optionImage") or x.get("gallery0"), x.get("gallery0")]):
            raw = fetch(u) if u else None
            if raw:
                out.paste(Image.open(io.BytesIO(raw)).convert("RGB").resize((396, 396)), (400 * i, 430 * j))
        d.text((4, 430 * j + 402), f"{j + 1}. eBay {x['ebay']} | AE {x['ae']} "
               f"{', '.join(map(str, (x['props'] or {}).values()))} | {x['photo']}", fill="black")
        d.text((4, 430 * j + 416), f"eBay title: {x.get('ebayTitle') or ''}", fill="black")
    path = RUNS / "replay" / f"{r['key']}.jpg"
    path.parent.mkdir(parents=True, exist_ok=True)
    out.save(path, quality=85)
    return path


def replay(n=10):
    """Rebuild the sheets of the first `n` decided cases WITHOUT their verdicts, so a later or
    cheaper eye can be scored against the record (the owner wrote this log for that, "Yes 9a",
    2026-10-18; the reader is "go", 2026-10-19).

    Score with: python scout.py replay-score <key>=PASS <key>=FAIL ... --name <who judged>
    A case whose pictures have gone from the web rebuilds blank and is skipped by the scorer's
    count only if nobody judges it. The sheets land in a gitignored folder.
    """
    rows = [json.loads(l) for l in (EYE.read_text(encoding="utf-8").splitlines() if EYE.exists() else [])][:n]
    for r in rows:
        print(f"{r['key']}  {replay_sheet(r)}")
    print(f"\n{len(rows)} case(s). Judge each sheet PASS (the survivor is the item that sells) or "
          f"FAIL, then score them. Do not read {EYE.name} first, or the answer is in front of you.")


def replay_score(pairs, name):
    """Compare verdicts typed as <key>=PASS to the ones on file, print the disagreements and keep
    one line per run in eye_replay.jsonl, so agreement over time is a number and not a feeling."""
    rows = {}
    for l in (EYE.read_text(encoding="utf-8").splitlines() if EYE.exists() else []):
        r = json.loads(l)
        rows[r["key"]] = r      # a re-checked key keeps its latest verdict, the one on the sheet
    agreed, wrong = 0, []
    for pair in pairs:
        k, _, v = pair.partition("=")
        if k not in rows:
            raise SystemExit(f"{k} is not a case in {EYE.name}")
        if v.strip().upper() not in ("PASS", "FAIL"):
            raise SystemExit(f"{k}: judge it PASS or FAIL, not {v!r}")
        if v.strip().upper() == rows[k]["verdict"]:
            agreed += 1
        else:
            wrong.append(f"  {k}: judged {v.strip().upper()}, the record says {rows[k]['verdict']}"
                         f" ({rows[k]['why'][:100]})")
    with REPLAY.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(dict(date=today(), name=name, cases=len(pairs), agreed=agreed,
                                 disagreed=[w.strip().split(":")[0] for w in wrong])) + "\n")
    print(f"{agreed} of {len(pairs)} agree with the record ({name})")
    print("\n".join(wrong) if wrong else "  no disagreement")


def reject(key, code, why):
    """After the eye check: no survivor on the sheet is the item that sells. One FAIL line.

    `code` is one of EYE_CODES and is written into the line, so `reasons` can count what the
    eye rejects for without parsing prose."""
    if code not in EYE_CODES:
        raise SystemExit(f"reject needs a code from: {', '.join(sorted(EYE_CODES))}")
    o = last_survivor(key)
    append_log(line(o, verdict=f"FAIL, [{code}] {why} (Claude's eye check)"))
    eye_record(o, "FAIL", why, code)
    print("FAIL line written")


def recount(key, pick=1):
    """The same item in a smaller count (owner "yes both", 2026-10-26): when the eBay listing sells a
    pack and the supplier's option is fewer of the same item, price the option against eBay
    listings of ITS OWN photo instead. It may go on only when one of them sells 2 or more in 30 days
    and the option clears the floor at that price: the pack's sales prove nothing about a single.
    9 days to 2026-10-26: 31 eye fails on count, about 14 the same item in a smaller count.
    Costs one photo search and up to COPIES detail reads. A pass is a new survivor in its own run
    file, so the eye checks it against the new listings and `confirm` takes it as usual."""
    check_quota()
    o = last_survivor(key)
    b = dict(o["survivors"][pick - 1])
    photo = b.get("image") or b.get("gallery0")
    raw = fetch(photo) if photo else None
    if not raw:
        raise SystemExit(f"{key}: the option's photo could not be read")
    own = fps([photo])
    found = [r for r in uniq(ebay_photo_search(raw)) if r["imageUrls"]]
    fps([r["imageUrls"][0] for r in found])
    same = sorted((r for r in found if distance(fps(r["imageUrls"][:1]), own) <= SAME),
                  key=lambda r: r["total"])[:COPIES]
    fast = [r for r in details(same) if r.get("fast")]
    print(f"{key}: {len(found)} eBay listings by the option's photo, {len(same)} the same photo, "
          f"{len(fast)} with {MIN_SALES_30D}+ sales in 30 days")
    if not fast:
        print("  no listing of this count sells: the count fail stands")
        return None
    reprice(b, round(min(r["total"] for r in fast), 2), compact(fast), charter.limit("new_product_min_net_usd"))
    b.update(photo="photo-matched", dist=0)
    for ev in b["evidence"][:3]:
        print(f"  {ev['legacyId']} ${ev['total']:.2f} ({ev['sold']} in {ev['age']} days) {ev['title'][:70]}")
    print(f"  nets {money(b['nets']['worst'])} to {money(b['nets']['best'])} at ${b['sells']:.2f}")
    if b["fails"]:
        print("  still fails: " + "; ".join(f[1] for f in b["fails"]))
        return None
    run = Run(False)
    o2 = dict(o, survivors=[b], best=b, verdict="SURVIVOR", seconds=0,
              reason=f"recount: the option's own count sells at ${b['sells']:.2f}; Claude's eye next")
    o2["line"] = line(o2)
    return run._record(o2)


# ---------- offline check ----------

def selftest():
    ok = True
    # These fixtures were built on the $3.00 floor and the 2% fallback, and test the logic, not the
    # owner's numbers, so those two stay pinned here. The charter's own test covers their values.
    real_limit = charter.limit
    charter.limit = lambda name, today=None: {"new_product_min_net_usd": 3.0, "new_product_fallback_ad": 0.02}.get(
        name, real_limit(name, today))

    def want(label, cond):
        nonlocal ok
        print(f"  {label} {'OK' if cond else 'FAIL'}")
        ok = ok and bool(cond)

    # The speed filter: a young listing's count is its 30 days, an old one's is its average.
    r = lambda sold, age: speed({"country": "US"}, {"sold": sold, "ageDays": age, "shipDays": 8,
                                                    "brand": "", "country": "US"})
    # Look-alikes of live listings (owner "Yes, fix it", 2026-11-09): card 3958b965 must be caught.
    keys = lambda *t: [k for k, _, _ in live_lookalikes(*t)]
    want("the 3958b965 balaclava looks like the live grin balaclava",
         "funny-face-balaclava-grin" in keys("Funny Face Balaclava Ski Mask Realistic Print Full Face Cover"))
    want("an unrelated title looks like nothing live",
         not keys("Stainless Steel Garlic Press Crusher Kitchen Tool"))
    want("2 sales in 20 days passes", r(2, 20)["fast"])
    # eBay reads: a listing read by its number costs 1 read, an ended one 1, one with options 2.
    import unittest.mock as um

    class Ans:
        def __init__(self, code, body):
            self.status_code, self._b = code, body

        def json(self):
            return self._b

        def raise_for_status(self):
            raise requests.HTTPError(str(self.status_code))
    item = {"itemId": "v1|1|0", "legacyItemId": "1", "title": "T", "price": {"value": "9.99"},
            "image": {"imageUrl": "u"}, "itemCreationDate": "2026-10-01T00:00:00.000Z",
            "estimatedAvailabilities": [{"estimatedSoldQuantity": 7}], "itemLocation": {"country": "CN"}}
    err = lambda code, eid: Ans(code, {"errors": [{"errorId": eid}]})

    def reads(first, second=None):
        calls = []

        def get(url, **k):
            calls.append(url.rsplit("/", 1)[-1])
            return first if len(calls) == 1 else second
        with um.patch.object(requests, "get", get), um.patch.object(sys.modules[__name__], "ebay_tok", lambda: "t"), \
                um.patch.object(CS.requests, "get", get):
            try:
                row = item_row("1")
                got = details([row]) if row else []
            except requests.HTTPError:
                return calls, "raised"
        return calls, got
    calls, got = reads(Ans(200, item))
    want("a listing read by its number costs one eBay read, not two",
         calls == ["get_item_by_legacy_id"] and got and got[0]["sold"] == 7 and "_detail" not in got[0])
    calls, got = reads(err(404, 11003))
    want("an ended listing (11003, not found) costs one read", calls == ["get_item_by_legacy_id"] and got == [])
    calls, got = reads(err(409, 11004))
    want("a listing not for sale (11004) costs one read", calls == ["get_item_by_legacy_id"] and got == [])
    calls, got = reads(err(400, 11006), Ans(200, {"items": [item]}))
    want("a listing with options (11006) is still read by its group",
         calls == ["get_item_by_legacy_id", "get_items_by_item_group"] and got and got[0]["options"] is True)
    calls, got = reads(Ans(400, {"unexpected": 1}), Ans(200, {"items": [item]}))
    want("an answer with no error code still tries the group", len(calls) == 2 and bool(got))
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        lp = Path(td) / "r.jsonl"
        reads_ledger("scout daily", 4000, 2500, lp, counted=30)
        reads_ledger("scout daily", 60, 4990, lp, counted=2)
        want("a run's eBay reads are kept as before, after and used",
             json.loads(lp.read_text().splitlines()[0])["used"] == 1500)
        want("no count from eBay writes no line", reads_ledger("x", None, 5, lp) is None
             and len(lp.read_text().splitlines()) == 2)
        import contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            reads_report(7, lp)
        want("the report totals a day and names a run that crossed the reset",
             "1500 eBay reads" in buf.getvalue() and "crossed" in buf.getvalue())
    calls, got = reads(Ans(429, {}))
    want("the daily limit raises, it is never read as an ended listing", got == "raised" and len(calls) == 1)
    want("1 sale in 10 days is skipped", not r(1, 10)["fast"])
    want("24 sales in 400 days (1.8 a month) is skipped", not r(24, 400)["fast"])
    want("30 sales in 300 days (3 a month) passes", r(30, 300)["fast"])
    # Fingerprints: the same picture padded and shrunk still matches; a different one does not.
    from PIL import ImageDraw

    def pic(flip=False):
        im = Image.new("L", (300, 300), 255)
        d = ImageDraw.Draw(im)
        d.rectangle((20, 20, 170, 120), fill=30)
        d.ellipse((140, 130, 280, 280), fill=120)
        d.polygon([(30, 280), (90, 150), (130, 270)], fill=70)
        return im.transpose(Image.Transpose.ROTATE_180) if flip else im

    def jpg(im):
        buf = io.BytesIO()
        im.convert("RGB").save(buf, "JPEG")
        return fingerprint(buf.getvalue())
    pad = Image.new("L", (500, 420), 255)
    pad.paste(pic().resize((200, 200)), (150, 110))
    a, b, c = jpg(pic()), jpg(pad), jpg(pic(flip=True))
    want(f"a padded, shrunk copy is the same photo ({distance([a], [b])} of 256)", distance([a], [b]) <= SAME)
    want(f"the same shapes turned around are not ({distance([a], [c])} of 256)", distance([a], [c]) > SAME)
    # Every check fails for its own reason, and the closest option leads.
    import unittest.mock as um
    sku = lambda sid, price, stock, limit=None, img=None: {
        "sku_id": sid, "price": price, "list_price": "20", "stock": stock, "ships_from": "China",
        "props": {"Color": sid}, "promo_limit": limit, "image": img}
    prod = dict(pid="1", brand="", gallery=[], skus=[sku("ok", "3.00", 50), sku("low", "3.00", 17),
                                         sku("promo", "1.00", 99, limit=1), sku("dear", "14.00", 99)])
    opts = [{"free_shipping": False, "shipping_fee_cent": "1.99", "ship_from_country": "CN",
             "min_delivery_days": 6, "max_delivery_days": 11}]
    _FREIGHT.clear()
    with um.patch.object(A, "freight", return_value=(opts, None)), um.patch.object(A, "token", return_value="t"):
        _TOK["ae"] = "t"
        rows = {r["sku"]: r for r in judge(prod, 12.99, [], [], 0)}
    want("an option clearing every check has no failures", rows["ok"]["fails"] == [])
    want("stock 17 fails on stock alone", [f[0] for f in rows["low"]["fails"]] == ["stock"])
    want("a one-per-buyer price fails", "promo" in [f[0] for f in rows["promo"]["fails"]])
    want("a $14.00 option at $12.99 fails on net", "net" in [f[0] for f in rows["dear"]["fails"]])
    want("the closest option ranks first", sorted(rows.values(), key=rank)[0]["sku"] == "ok")
    want("its net is the worst case, at the highest tax", rows["ok"]["nets"]["worst"] ==
         round(charter.new_product_net(12.99, 4.99, card_ad(12.99, 4.99)), 2))
    # The circuit tester, 2026-10-13: -$2.10 at 12% but $2.58 at 2%, so its card goes at 2%.
    want("a card that misses the floor at the charter's ad goes at the charter's fallback",
         card_ad(41.30, 26.78) == charter.limit("new_product_fallback_ad")
         and nets(41.30, 26.78, 0.02)["worst"] == 2.58)
    # Review of 2026-10-13: a $7.00 option that clears only at 2% outranked a $6.00 one that clears at 12%.
    two = lambda c: dict(fails=[], photo="photo-matched", policy=None, video=[], us=False, cost=c, nets=nets(12.99, c))
    want("options rank by profit at one rate, not each at its own ad",
         sorted([two(7.00), two(6.00)], key=rank)[0]["cost"] == 6.00)
    _FREIGHT.clear()
    with um.patch.object(A, "freight", return_value=([{**opts[0], "max_delivery_days": 40}], None)):
        rows = judge(dict(prod, brand="DEWALT", skus=[sku("ok", "3.00", 50)]), 12.99, [], [], 0)
    want("a real brand in the spec fails", "brand" in [f[0] for f in rows[0]["fails"]])
    want("and the line shows the name on the option", "spec brand DEWALT" in
         line(dict(key="k", name="n", group="C", best=dict(rows[0], evidence=[], sells=12.99)),
              verdict="FAIL, [brand] test"))
    # Owner "Yes 3", 2026-10-19: the spec's brand field is a reason only when the name is one
    # TITLE_SKIP knows or one the eBay listing itself sells under.
    want("a brand TITLE_SKIP already knew is a reason", brand_risk("DEWALT"))
    want("one of the 9 added on 2026-10-19 is a reason", brand_risk("Bandai"))
    want("an AliExpress seller mark is not", not brand_risk("JuanMaoJuan"))
    want("an empty spec field is not", not brand_risk(""))
    want("the brand the eBay listing sells is a reason",
         brand_risk("Huitan", [{"brand": "Huitan", "title": "stacking ring"}]))
    want("the same name in the eBay title is a reason",
         brand_risk("Pandora", [{"brand": "", "title": "Pandora pink zippered jewelry case"}]))
    want("a seller mark is not matched inside an unrelated title",
         not brand_risk("Huitan", [{"brand": "", "title": "silver cubic zircon wedding ring"}]))
    want("a one-letter mark is never matched inside a title",
         not brand_risk("D", [{"brand": "", "title": "a 3 d printed box"}]))
    # The pot lid cup, 2026-09-28: the same option looks like a $19.99 cup but is photo-identical to
    # a $12.55 one. The photo-identical judgment wins, so it fails at $12.55 instead of passing.
    opt = lambda photo, sells, fails, worst: dict(pid="p", sku="s", props={"Color": "A"}, price=6.88,
                                                  stock=25, us=False, photo=photo, sells=sells, fails=fails,
                                                  nets=dict(nets(sells, 8.87), worst=worst), evidence=[])
    o = decide(dict(key="k", name="cup", group="C", followed=[
        {"price": 19.99, "sellers": [], "options": [opt("look-alike", 19.99, [], 5.69)]},
        {"price": 12.55, "sellers": [], "options": [opt("photo-matched", 12.55, [["net", "nets -$0.32 at $12.55 with freight"]], -0.32)]}]),
        time.time())
    want("photo-identical evidence beats a look-alike's higher price", o["verdict"] == "FAIL"
         and "-$0.32" in o["reason"])
    # Christmas-file products from 2026-11-20 pass only on Expedited (owner, 2026-10-11).
    import shipping_policy_apply as SP
    xmas = lambda sku, pol: dict(opt("photo-matched", 12.99, [], 2.0), sku=sku, cost=6.0, policy=pol,
                                 maxDays=11 if pol == SP.EXPEDITED else 14)
    spec = {"why": "Terapeak christmas lights (2025-10-04 to 2025-11-15): 10 sold at $12.99"}
    with um.patch(f"{__name__}.today", return_value="2026-11-21"):
        slow = decide(dict(key="x", name="lights", group="B", spec=spec, followed=[
            {"price": 12.99, "sellers": [], "options": [xmas("s", SP.FAST)]}]), time.time())
        both = decide(dict(key="x", name="lights", group="B", spec=spec, followed=[
            {"price": 12.99, "sellers": [], "options": [xmas("s", SP.FAST), xmas("e", SP.EXPEDITED)]}]), time.time())
    with um.patch(f"{__name__}.today", return_value="2026-11-19"):
        early = decide(dict(key="x", name="lights", group="B", spec=spec, followed=[
            {"price": 12.99, "sellers": [], "options": [xmas("s", SP.FAST)]}]), time.time())
    want("from 2026-11-20 a Christmas product on Standard fails", slow["verdict"] == "FAIL"
         and "must fit Expedited" in slow["reason"])
    want("its Expedited option still passes", both["verdict"] == "SURVIVOR" and both["best"]["sku"] == "e")
    want("before 2026-11-20 Standard is still allowed", early["verdict"] == "SURVIVOR")
    # The peeler, 2026-09-28: a look-alike found beside a $13.45 listing is judged at the $6.99
    # the same product also sells for.
    seller = dict(seller="s", legacyId="2", title="2 PCS peeler", total=6.99, sold=20, age=92, fast=True,
                  imageUrls=[None])
    peel = dict(opt("look-alike", 13.45, [], 4.19), price=3.54, cost=5.53, props={"Color": "wood"})
    o = decide(dict(key="p", name="peeler", group="C", followed=[
        {"price": 13.45, "sellers": [], "options": [peel]},
        {"price": 6.99, "sellers": [seller], "options": []}]), time.time())
    want("a look-alike is judged at the lowest price any followed listing sells at",
         o["verdict"] == "FAIL" and o["best"]["sells"] == 6.99 and "net" in [f[0] for f in o["best"]["fails"]])
    # 2026-11-08 (owner "yes"): a Jewelry & Watches category nets at eBay's 15% fee, not 13.6%.
    tax = charter.limit("buyer_tax_ceiling")
    gap = nets(34.99, 6.58, 0.12)["worst"] - nets(34.99, 6.58, 0.12, cat="155101")["worst"]
    want("a jewelry card nets at the 15% fee", abs(gap - 0.014 * 34.99 * (1 + tax)) < 0.011
         and nets(34.99, 6.58, 0.12, cat="74723")["worst"] == nets(34.99, 6.58, 0.12)["worst"])
    # 2026-11-08 (owner "yes 1, 2 and 3"): a product priced against a US seller is skipped, not failed.
    us, cn = dict(seller, country="US"), dict(seller, legacyId="3", total=7.49, country="CN")
    want("the cheapest selling listing decides the lane", us_priced([cn, us]) is us and
         us_priced([dict(us, total=8.0), cn]) is None)
    o = decide(dict(key="u", name="us lane", group="C", followed=[
        {"price": None, "sellers": [us], "options": [], "usLane": "ships from the US"}]), time.time())
    want("a US-priced product is skipped before any supplier read",
         o["verdict"] == "SKIPPED" and o["reason"].startswith("[uslane]"))
    # No survivor without a freight read: an option re-priced clean in decide() is costed there.
    bare = dict(opt("look-alike", 19.99, [], 5.0), price=3.0, stock=50)
    bare.pop("cost", None)
    _FREIGHT.clear()
    with um.patch.object(A, "freight", return_value=(opts, None)):
        o = decide(dict(key="f", name="bare", group="C", followed=[
            {"price": 19.99, "sellers": [], "options": [dict(bare, photo="photo-matched")]}]), time.time())
    want("a survivor always has its freight read", o["verdict"] == "SURVIVOR" and o["best"]["cost"] == 4.99)
    # Every option on the eye sheet has had its own-photo check, however many ranked above it.
    seen_own = []
    looks = [dict(opt("look-alike", 19.99, [], 9 - i), sku=str(i), cost=4.99) for i in range(5)]
    with um.patch.object(sys.modules[__name__], "own_photo",
                         side_effect=lambda r: (seen_own.append(r["sku"]), r.update(ownPhoto={}),
                                                r["fails"].append(["net", "x"]) if r["sku"] in "01" else None)):
        o = decide(dict(key="h", name="hooks", group="C", followed=[
            {"price": 19.99, "sellers": [], "options": looks}]), time.time())
    want("the 3 options on the eye sheet all had their own-photo check",
         [r["sku"] for r in o["survivors"]] == ["2", "3", "4"] and seen_own == ["0", "1", "2", "3", "4"])
    # The ice tray, 2026-09-29: the 3 cheapest options failed their freight and a 4th that
    # cleared everything else was failed unread. It is read now, best first.
    _FREIGHT.clear()
    four = [dict(opt("look-alike", 19.99, [], 9 - i), sku=str(i), price=3.0, stock=50, ownPhoto={}) for i in range(4)]
    for r in four:
        r.pop("cost", None)
    with um.patch.object(A, "freight", side_effect=lambda pid, sku, tok: (
            [{**opts[0], "max_delivery_days": 40 if sku in "012" else 11}], None)):
        o = decide(dict(key="i", name="ice tray", group="C", followed=[
            {"price": 19.99, "sellers": [], "options": four}]), time.time())
    want("an option is not failed unread when the options above it fail their freight",
         o["verdict"] == "SURVIVOR" and o["best"]["sku"] == "3" and o["best"]["cost"] == 4.99)
    # The splash guard, 2026-09-29: a 506 is AliExpress failing. It is read again, and if it
    # fails twice on the closest option the product is not evaluated, never failed.
    _FREIGHT.clear()
    calls = []
    def flaky(pid, sku, tok):
        calls.append(sku)
        return ([], "506: DELIVERY_SERVICE_EXCEPTION") if len(calls) == 1 else (opts, None)
    with um.patch.object(A, "freight", side_effect=flaky), um.patch.object(time, "sleep"):
        o = decide(dict(key="g", name="guard", group="C", followed=[
            {"price": 19.99, "sellers": [], "options": [dict(bare, photo="photo-matched", fails=[], nets=dict(bare["nets"]))]}]), time.time())
    want("a 506 freight error is read once more", o["verdict"] == "SURVIVOR" and len(calls) == 2)
    _FREIGHT.clear()
    with um.patch.object(A, "freight", return_value=([], "506: DELIVERY_SERVICE_EXCEPTION")), \
            um.patch.object(time, "sleep"):
        o = decide(dict(key="g2", name="guard", group="C", followed=[
            {"price": 19.99, "sellers": [], "options": [dict(bare, photo="photo-matched", fails=[], nets=dict(bare["nets"]))]}]), time.time())
    want("a product whose closest option only fails a 506 twice is not evaluated, not failed",
         o["verdict"] == "NOT EVALUATED")
    # Pack size: stated on both sides, the smaller option fails; unstated, the eye decides.
    want("counts read from titles and options", [count(t) for t in (
        "12 Pack Stainless Steel Chip Clips", "1PC", "Silver", "pack of 2 dispensers", "300Pcs Car Fuse",
        "100 LED curtain lights", "2 in 1 holder", "Mouse Traps 6 Pack")] == [12, 1, None, 2, 300, None, None, 6])
    r = dict(props={"Color": "1PC"}, price=4.2, fails=[], aeTitle="Stainless clip")
    reprice(r, 14.92, [{"title": "12 Packs Metal Black Chip Clips"}], 1.0)
    want("one clip against a 12-pack fails on pack", ["pack", "the listing sells 12, this option is 1"] in r["fails"])
    r = dict(props={"Color": "Silver"}, price=4.2, fails=[], aeTitle="Stainless clip")
    reprice(r, 14.92, [{"title": "12 Packs Metal Black Chip Clips"}], 1.0)
    want("an option with no stated count is left to the eye", not r["fails"])
    want("lengths read in meters", [meters(t) for t in ("19.7FT D-Shape Door Seal", "3meters", "130ft/40m Drip",
         "300ml mug", "5mm bit", "6m")] == [6.0, 3.0, 39.6, None, None, 6.0])
    r = dict(props={"Color": "WHITE", "Length": "3meters"}, price=4.84, fails=[])
    reprice(r, 14.98, [{"title": "19.7FT D-Shape Door Seal Strip"}], 1.0)
    want("a 3 m option against a 19.7 ft listing fails on length", "length" in [f[0] for f in r["fails"]])
    r = dict(props={"Color": "WHITE", "Length": "6m"}, price=7.09, fails=[])
    reprice(r, 14.98, [{"title": "19.7FT D-Shape Door Seal Strip"}], 1.0)
    want("the 6 m option does not", "length" not in [f[0] for f in r["fails"]])
    band = [{"title": "For ORIENT Mako 40 Solid End 20mm Silver Steel Juiblee Watchband Bracelet Strap"}]
    sized = {}
    for w in ("22mm", "20mm", "12mm"):
        r = dict(props={"Band Color": "Silver", "Band Width": w}, price=2.27, fails=[])
        reprice(r, 34.12, band, 1.0)
        sized[w] = "size" in [f[0] for f in r["fails"]]
    want("a 22mm or 12mm band against a 20mm listing fails on size, the 20mm one does not (2026-11-08)",
         sized == {"22mm": True, "20mm": False, "12mm": True})
    r = dict(props={"Size": "20mm"}, price=2.27, fails=[])
    reprice(r, 21.99, [{"title": "18 19 20 21 22 23 24 26 MM Replacement Watch Band"}], 1.0)
    want("a listing naming several sizes lets each of them through", "size" not in [f[0] for f in r["fails"]])
    r = dict(props={"Color": "Red", "Length": "21cm"}, price=2.0, fails=[])
    reprice(r, 15.0, [{"title": "Braided Leather Bracelet"}], 1.0)
    want("a listing naming no size leaves the option to the eye", "size" not in [f[0] for f in r["fails"]])
    # Side by side, AliExpress calls still start one gap apart.
    global AE_GAP
    gap, AE_GAP = AE_GAP, 0.05
    starts = []
    with cf.ThreadPoolExecutor(3) as ex:
        list(ex.map(lambda _: (ae_gate(), starts.append(time.time())), range(6)))
    AE_GAP = gap
    starts.sort()
    want("6 calls from 3 threads start at least one gap apart",
         min(b - a for a, b in zip(starts, starts[1:])) >= 0.045)
    # A logged line is counted by goals.batch_day, and a skip is not.
    import goals as G
    fail = dict(key="k", name="thing \u2014 with a dash", group="C", verdict="FAIL", reason="closest option: stock 17")
    skip = dict(fail, key="s", verdict="SKIPPED", reason="none of the 20 eBay listings read has 2 or more")
    lines = [line(fail, day="2026-01-01"), line(skip, day="2026-01-01")]
    want("a FAIL line counts as checked, a SKIPPED one does not", G.batch_day(lines, "2026-01-01") == (1, 0))
    want("no dash characters in a line", not re.search("[\\u2013\\u2014]", "".join(lines)))
    # Reason codes (owner "go", 2026-10-19): one format for both writers, and `reasons` reads it.
    coded = line(dict(fail, key="c", reason="[net] closest option: nets -$0.32 at $12.99"), day="2026-01-01")
    want("a coded FAIL line still counts as checked", G.batch_day([coded], "2026-01-01") == (1, 0))
    want("the code is readable off the line", re.search(r"\| FAIL, (?:\[([a-z]+)\])?", coded).group(1) == "net")
    try:
        reject("k", "not-a-code", "why")
        refused = False
    except SystemExit:
        refused = True
    want("reject refuses a code outside EYE_CODES", refused)
    import tempfile as _tf
    global EYE, REPLAY
    _tmp = Path(_tf.mkdtemp())
    _e, _r, EYE, REPLAY = EYE, REPLAY, _tmp / "eye.jsonl", _tmp / "replay.jsonl"
    EYE.write_text(json.dumps(dict(key="k1", verdict="FAIL", why="a different item", survivors=[])) + "\n")
    replay_score(["k1=PASS"], "selftest")
    want("a replay disagreement is counted and kept", json.loads(REPLAY.read_text())["agreed"] == 0)
    EYE, REPLAY = _e, _r
    want("a listing with options counts once", [r["itemId"] for r in uniq([
        {"legacyId": "1", "itemId": "a"}, {"legacyId": "2", "itemId": "b"}, {"legacyId": "1", "itemId": "c"}])] == ["a", "b"])
    # eBay saying a listing is not there ends it; a failed read (an outage) is tried again.
    global LOG
    import tempfile
    real, LOG = LOG, Path(tempfile.mkdtemp()) / "log.md"
    gone = lambda d: f"{d} | x (ebay-1) | - | NOT EVALUATED, eBay listing 1 could not be read (scout) | B | n/a"
    LOG.write_text(gone("2026-01-01").replace("eBay listing 1 could not be read", "a read failed after retries (HTTPError)") + "\n")
    want("a listing whose read failed is read again", not logged("ebay-1"))
    append_log(gone(today()))
    want("one eBay said is not there is not, even later the same day", logged("ebay-1"))
    want("a key inside another key's line is not mistaken for it", not logged("ebay-11"))
    LOG = real
    want("a brand the eye failed is skipped by title", TITLE_SKIP.search("Owala 32oz FreeSip Water Bottle"))
    want("a plain word that is also a brand is not", not TITLE_SKIP.search("Apple slicer coach whistle"))
    spec = spec_text({"ae_item_properties": [{"attr_name": "Metals Type", "attr_value": "Zinc Alloy"},
                                             {"attr_name": "Color", "attr_value": "Copper"}],
                      "detail": "<p>Material: <b>PU</b> and stainless steel chain</p>"})
    want("a metal only the colour field names is not shown", unshown_materials("Copper Cuff Bracelet", spec) == ["copper"])
    want("'Copper Tone' and 'PU Leather' claim nothing", not unshown_materials("Copper Tone PU Leather Cuff", spec))
    want("the written description counts", not unshown_materials("Stainless Steel Chain", spec))
    want("a magnet may rest on the supplier's title, a metal may not",
         unshown_materials("Magnetic Titanium Clasp", spec, "Magnetic Titanium Bracelet") == ["titanium"])
    want("a category at 0 of 15 is dead", dead((0.0, 15, 0)) and not dead((0.0, 14, 0)) and not dead((0.1, 30, 1)))
    run = Run(False)
    run.path = Path(tempfile.mkdtemp()) / "run.json"
    look = lambda k: dict(key=k, name=k, group="C", verdict="SURVIVOR", seconds=1,
                          reason="look-alike: every check cleared; Claude's eye next")
    run.rows = [look(f"ebay-{i}") for i in range(LOOKALIKE_EYE)]
    o = run._record(look("ebay-99"))
    want("a look-alike past the run's eye checks is skipped, back in 14 days",
         o["verdict"] == "SKIPPED" and "re-check after" in o["line"])
    want("a row under $10 or over $50 with shipping is not read, one inside is",
         not in_band({"price": 8.0, "shipCost": 1.5}) and not in_band({"price": 49.0, "shipCost": 2.0})
         and in_band({"price": 8.0, "shipCost": 2.0}) and in_band({"price": 50.0}))
    want("a part for a named brand passes the title screen",
         not skipped("Film Holder 35mm Compatible with Epson V600") and not skipped("Pinch Roller for TASCAM 32"))
    want("the brand on its own, or a brand outside the part list, does not",
         skipped("Epson V600 Film Holder") and skipped("Strap for Owala bottle"))
    # recount: the option's own photo sells on its own, at a price that clears the floor.
    keep = {k: globals()[k] for k in ("check_quota", "last_survivor", "fetch", "fps", "ebay_photo_search", "details")}
    single = dict(legacyId="5", itemId="v1|5|0", title="Dust Pan Heavy Duty Metal", total=19.99, sold=9, age=20,
                  imageUrls=["u5"], fast=True, per30=9)
    surv = dict(key="ebay-9", name="3 pack dust pans", group="C", verdict="SURVIVOR", reason="look-alike: x",
                survivors=[dict(pid="1", sku="2", props={}, price=3.0, cost=5.0, image="opt", fails=[], stock=50,
                                ship=2.0, shipFrom="CN", days="7-12", maxDays=12, policy="p",
                                photo="look-alike", sells=39.99, evidence=[], nets={})])
    globals().update(check_quota=lambda: 5000, last_survivor=lambda k: surv, fetch=lambda u: b"x",
                     fps=lambda urls: [0], ebay_photo_search=lambda raw: [single], details=lambda rows: rows)
    Run.__init__, init = (lambda self, log: (setattr(self, "path", Path(tempfile.mkdtemp()) / "r.json"),
                          setattr(self, "log", False), setattr(self, "t0", time.time()),
                          setattr(self, "rows", []), setattr(self, "lock", threading.Lock()))[0]), Run.__init__
    global sheet, all_sheet
    sheet, all_sheet, keep_sheets = (lambda o: HERE / "s.jpg"), (lambda o: (HERE / "a.jpg", 1, 1)), (sheet, all_sheet)
    try:
        got = recount("ebay-9")
        want("a single that sells on its own becomes a new survivor at its own price",
             got and got["verdict"] == "SURVIVOR" and got["survivors"][0]["sells"] == 19.99)
        single["fast"] = False
        want("one that does not sell leaves the count fail standing", recount("ebay-9") is None)
    finally:
        globals().update(keep)
        Run.__init__ = init
        sheet, all_sheet = keep_sheets
    return ok


# ---------- main ----------

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", nargs="?", default="--help")
    ap.add_argument("args", nargs="*")
    ap.add_argument("--log", action="store_true", help="write each FAIL, SKIPPED or NOT EVALUATED line")
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--candidates")
    ap.add_argument("--title")
    ap.add_argument("--name", help="confirm: the product's own key, which the card is filed under")
    ap.add_argument("--price", type=float)
    ap.add_argument("--ad", type=float)
    ap.add_argument("--pick", type=int, default=1, help="confirm: survivor number on the eye sheet")
    ap.add_argument("--differs", help="confirm: why this differs from the live look-alike, as seen on its sheet")
    ap.add_argument("--title-ok", action="store_true", help="confirm: keep the title though rival titles carry words it lacks")
    ap.add_argument("--workers", type=int, default=3, help="products read side by side")
    ap.add_argument("--judge", default="session", help="replay-score: whose eye judged, for the log")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest or a.cmd == "--selftest":
        sys.exit(0 if selftest() else 1)
    _retrying()
    _pace_ae()
    if a.cmd == "watch":
        return watch()
    if a.cmd == "eyeorder":
        return eyeorder()
    if a.cmd == "confirm":
        if not a.title:
            raise SystemExit("confirm needs --title (the listing title the card shows the owner)")
        return confirm(a.args[0], a.title, a.name, a.price, a.ad, a.pick, a.differs, a.title_ok)
    if a.cmd == "reasons":
        return reasons(int(a.args[0]) if a.args else 7)
    if a.cmd == "replay":
        return replay(int(a.args[0]) if a.args else 10)
    if a.cmd == "replay-score":
        return replay_score(a.args, a.judge)
    if a.cmd == "reject":
        return reject(a.args[0], a.args[1], " ".join(a.args[2:]))
    if a.cmd == "recount":
        return recount(a.args[0], a.pick)
    if a.cmd == "reads":
        return reads_report(int(a.args[0]) if a.args else 7)
    if a.cmd not in ("lanes", "item", "feed", "daily"):
        return ap.print_help()
    run = Run(a.log)
    left0 = check_quota()
    print(f"eBay reads left today: {left0}")
    if a.cmd == "lanes":
        sources = [("file", load_candidates(a.args[0], set(a.args[1:])))]
    elif a.cmd == "item":
        sources = [("item", [{"key": f"{'ebay' if len(x) <= 13 else 'ae'}-{x}", "source": "file",
                              ("ebay" if len(x) <= 13 else "ae"): x} for x in a.args])]
    elif a.cmd == "feed":
        sources = [(a.args[0], feed_items(a.args[0], a.limit))]
    else:
        # A looks or gift category no scan has read yet is read before the list is built, so its rows
        # can lead the list the same day (owner "Yes 1 to 7 plus drafts", 2026-10-24).
        scanned = {c["cat"] for p in DATA.glob("demand_scan_*.json") for c in json.loads(p.read_text())}
        unread = sorted(LOOKS_CATS - scanned - GATED_CATS)
        if unread:
            import subprocess
            print(f"Reading {len(unread)} looks and gift categories no scan has read yet.")
            subprocess.run([sys.executable, str(HERE / "demand_scan.py"), "--per-cat", "25", *unread], check=False)
        # A given file first (owner yes, 2026-10-03): last year's Christmas sellers have a deadline,
        # 2026-12-05. Its products carry their own group; logged ones are skipped either way.
        sources = ([("file", load_candidates(a.candidates))] if a.candidates else []) + [("C", demand_items())]
        if XMAS.exists() and today() <= XMAS_END and Path(a.candidates or "").name != XMAS.name:
            sources.insert(0, ("file", load_candidates(XMAS)))
    cap = charter.limit("new_listings_per_day")
    # Stop at `cap` survivors that are exact photo matches (with the day's confirmed cards) or at
    # eBay's read reserve (Quota); a used-up list is refilled, below. The day's 40 is a minimum, never a stop (owner, 2026-09-29): at 3 passes
    # in 105, 40 checks found about 1 card of the 5 allowed. A look-alike survivor never stops a
    # run: on 2026-09-29, 10 of 11 failed Claude's eye, and stopping at 5 ended runs after 9 and 18.
    matched = lambda: sum(1 for o in list(run.rows)
                          if o["verdict"] == "SURVIVOR" and o["reason"].startswith("photo-matched"))
    # Cards already confirmed today count too, so a rerun after Claude's eye check rejected some
    # survivors looks only for the cards still missing (owner, 2026-10-04: never stop at 0 or 1).
    passed = sum(1 for l in (LOG.read_text(encoding="utf-8") if LOG.exists() else "").splitlines()
                 if l.startswith(today()) and "| PASS" in l)
    enough = lambda: a.cmd == "daily" and matched() + passed >= cap
    futs, stopped = [], False
    # Products side by side: while one waits on eBay or photos, another uses the AliExpress turn.
    with cf.ThreadPoolExecutor(a.workers) as ex:
        while True:
            pending = set()
            try:
                for name, items in sources:
                    print(f"\nsource {name}")
                    for c in items:
                        if enough():
                            break
                        if run.log and logged(c["key"]):
                            # Before the quota read (1.3 s each): 906 Christmas rows, mostly
                            # logged, cost about 20 minutes on 2026-10-14.
                            print(f"  {c['key']}: already logged, not re-checked")
                            continue
                        check_quota()
                        futs.append(ex.submit(run.add, c))
                        pending.add(futs[-1])
                        if len(pending) >= a.workers:
                            _, pending = cf.wait(pending, return_when=cf.FIRST_COMPLETED)
                    if enough():
                        break
            except Quota as e:
                stopped = True
                print(f"\nSTOPPED: {e}. The products already started finish; what was read is in the run file.")
            cf.wait(pending)
            if a.cmd != "daily" or stopped or enough():
                break
            # The list is used up and cards are still missing: refill it and go on, until the cards
            # are found or eBay's reads run out (owner, 2026-10-04). The refill pivots too: the
            # best-scoring categories not already read today, deeper.
            done = {c["cat"] for p in DATA.glob(f"demand_scan_{today()}*.json") for c in json.loads(p.read_text())}
            # demand_scan keeps no reserve of its own: on 2026-10-26 a 20-category refill took the day
            # from 180 reads to 0. So at most half the reads above the reserve go to it, about 51 a
            # category at --per-cat 50, and the rest stay for checking what it finds.
            left = quota()
            fits = 20 if left is None else max(0, (left - floor()) // 2 // 51)
            nxt = [c for c, s in sorted(cat_scores().items(), key=lambda x: (tier(x[0]), -x[1][0]))
                   if c not in done and c not in GATED_CATS and not dead(s)][:min(20, fits)]
            if not fits:
                print(f"\nTOO FEW eBay READS LEFT TO REFILL THE LIST ({left}). Stopped.")
                break
            if not nxt:
                print("\nEVERY SCORED CATEGORY WAS READ TODAY: no list left to refill from. Stopped.")
                break
            print(f"\nTHE eBay BEST-SELLER LIST IS USED UP. Refilling from {len(nxt)} categories and going on.")
            import subprocess
            subprocess.run([sys.executable, str(HERE / "demand_scan.py"), "--per-cat", "50", *nxt], check=False)
            items = demand_items()
            if not items:
                print("\nTHE REFILL ADDED NO PRODUCT NOT ALREADY CHECKED. Stopped.")
                break
            sources = [("C", items)]
    for f in futs:
        f.result()                   # a crash in any product is shown, never swallowed
    counted = run.summary()
    if a.log:                        # the day's reads, kept with the batch log (feedback-batch.md step 6)
        try:
            row = reads_ledger(f"scout {a.cmd}", left0, quota(), counted=counted, read=len(run.rows))
            if row:
                print(f"eBay reads used by this run: {row['used']} ({row['after']} left). python scout.py reads")
        except Exception as e:       # noqa: BLE001, the ledger never fails a run
            print(f"eBay reads used by this run: not recorded ({type(e).__name__})")

if __name__ == "__main__":
    main()
