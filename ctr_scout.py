#!/usr/bin/env python3
"""ctr_scout.py - why do our impressions not turn into clicks?

THE QUESTION THIS EXISTS TO ANSWER
----------------------------------
Traffic report 20260712..20260811: the 16 kits took 674 impressions and produced 33
views, about 3%. The untracked neck fan did 184 impressions -> 30 views, about 16%.
Impressions are being DELIVERED and buyers are not clicking. Two listings carry that
whole problem: scuba-mesh-gear-bag-kit (86 impressions, 0 views) and dive-nav-kit
(83 impressions, 1 view).

An impression means our title and thumbnail sat in a results page next to competitors.
So the levers visible at that moment are TITLE, PRICE and IMAGE. This script reads the
first two off the live market and says where we sit.

WHAT IT CANNOT TELL YOU, AND THE REPO HAS BEEN BURNED BY EXACTLY THIS
--------------------------------------------------------------------
Browse returns ACTIVE listings. It measures COMPETITION and ASKING price. It says
NOTHING about demand or about what sold. Terapeak SOLD is the other half of the paired
search and still needs a browser. So this can say "our title lacks the words that every
ranked competitor carries". It cannot say "this lane sells".

THE TITLE FILTER IS NOT OPTIONAL
--------------------------------
CLAUDE.md: keyword search drags in adjacent junk and a contaminated median looks
perfectly plausible. On the 2026-08-03 scout, 113 of 178 results were junk. So every
lane declares MUST-have and MUST-NOT-have terms, and the script PRINTS how many rows the
filter dropped, so the filter itself can be judged rather than trusted.
"""
import argparse
import collections
import json
import re
import statistics as st
from pathlib import Path

import requests

import jev_filter
import list as L

HERE = Path(__file__).parent

# Words that carry no ranking signal. Kept small on purpose: an over-eager stoplist hides
# the very terms we are hunting for.
STOP = set("""a an the and or for with to of in on at by from is are this that it your you
new set kit pcs pc piece x 1 2 3 4 5 6 7 8 9 10 free ship shipping us usa""".split())

# lane -> query, category, MUST contain (any of each group), MUST NOT contain.
#
# Every lane below was PROBED live before being written here (2026-08-27): the query was
# run against Browse and the first rows read back, so no lane ships with a guessed filter.
# The original four-lane version shipped `snorkel-care-kit` with a six-term query that
# returned total=0, which prints as "nothing survived the filter" and reads like a filter
# bug rather than a query that was simply too narrow to match anything. Shortening the
# query to four terms returns 99. KEEP QUERIES SHORT. Browse ANDs the terms.
LANES = {
    "pro-dive-kit": {
        "q": "adult snorkel set dry snorkel mask",
        "cat": "71161",
        "must": [("snorkel",), ("mask", "set", "gear")],
        "must_not": ("kids", "child", "junior", "youth", "boys", "girls", "full face"),
    },
    "snorkel-care-kit": {
        "q": "snorkel mask anti fog spray",
        "cat": None,
        "must": [("anti-fog", "anti fog", "antifog", "defog")],
        "must_not": ("full face", "camera"),
    },
    "kids-snorkel-set": {
        "q": "kids snorkel set mask youth",
        "cat": "71161",
        "must": [("snorkel",), ("kid", "kids", "youth", "junior", "boy", "girl", "child")],
        "must_not": ("full face",),
    },
    "family-bundle": {
        "q": "family snorkel set 2 pack",
        "cat": "71161",
        "must": [("snorkel",), ("family", "2 pack", "2-pack", "combo", "adult", "couple")],
        "must_not": ("full face",),
    },
    "beach-dry-set-v4": {
        "q": "waterproof dry bag phone pouch beach",
        "cat": "87089",
        "must": [("dry bag", "drybag", "dry sack", "waist pack", "fanny pack", "pouch")],
        "must_not": ("motorcycle", "backpack cover"),
    },
    "dive-nav-kit": {
        "q": "scuba diving compass wrist navigation slate",
        "cat": "1300",
        "must": [("compass", "slate", "navigation", "nav")],
        "must_not": ("watch", "computer", "gopro", "camera"),
    },
    "cruise-kit": {
        "q": "cruise travel essentials accessories",
        "cat": "93839",
        "must": [("cruise",)],
        # The flask/rum-runner smuggling kits dominate this query and are a different
        # product entirely. They are the junk this lane's filter exists to drop.
        "must_not": ("flask", "rum", "liquor", "alcohol", "booze"),
    },
    "pool-swim-kit": {
        "q": "swim goggles cap ear plugs set",
        "cat": "74051",
        "must": [("goggle", "goggles"), ("cap", "ear plug", "earplug", "nose clip")],
        "must_not": ("prescription", "full face"),
    },
    "adventure-drybag-kit": {
        "q": "dry bag 20l kayak waterproof set",
        "cat": "87089",
        "must": [("dry bag", "drybag", "dry sack")],
        "must_not": ("motorcycle",),
    },
    "swim-buoy-kit": {
        "q": "open water swim buoy tow float",
        "cat": "79801",
        "must": [("buoy", "tow float", "swim float")],
        "must_not": ("noodle", "ring toy"),
    },
    "dive-light-kit": {
        "q": "scuba diving flashlight underwater dive torch",
        "cat": "29575",
        "must": [("light", "torch", "flashlight", "lamp")],
        "must_not": ("bike", "headlamp only", "keychain"),
    },
    "kayak-deck-bag-kit": {
        "q": "kayak deck bag mesh storage",
        "cat": "87089",
        "must": [("deck", "kayak", "sup", "paddleboard", "paddle board"),
                 ("bag", "storage", "organizer", "net")],
        "must_not": ("seat", "paddle leash"),
    },
    "scuba-mesh-gear-bag-kit": {
        "q": "scuba dive gear mesh duffel bag",
        "cat": "29576",
        "must": [("bag", "duffel", "duffle", "backpack", "sack", "tote")],
        "must_not": ("wetsuit", "regulator", "bcd", "fin only", "tank"),
    },
    "surf-changing-mat-kit": {
        "q": "wetsuit changing mat waterproof bag",
        "cat": None,
        # Without the baby exclusions this query fills with nappy changing mats, which
        # is the same contamination CLAUDE.md's title-filter warning describes.
        "must": [("changing mat", "change mat", "changing bag", "wetsuit")],
        "must_not": ("baby", "diaper", "nappy", "infant"),
    },
    "ski-snowboard-travel-kit": {
        "q": "ski bag snowboard travel case",
        "cat": "21229",
        "must": [("ski", "snowboard"), ("bag", "case", "sleeve", "cover")],
        "must_not": ("boot", "glove", "helmet", "goggle", "wax"),
    },
    "fishing-tool-kit": {
        "q": "fishing pliers lip gripper scissors",
        "cat": "179997",
        "must": [("plier", "pliers", "gripper", "scissors")],
        "must_not": ("rod", "reel", "lure"),
    },
    # The SINGLE pliers, not the 4-piece kit above. Same leaf 179997, deliberately
    # a DIFFERENT lane: "fishing pliers lip gripper scissors" pulls multi-tool kits,
    # which is the set this listing competes AGAINST rather than the set it sits in.
    # Query, must and must_not are taken byte-for-byte from lane_screen.py, so the
    # scout reads the same lane the listing was screened and built against (1155
    # active, 3% dropped, 100% soldShare, sold median $17.99 on 2026-09-18).
    "fishing-pliers": {
        "q": "fishing pliers stainless split ring",
        "cat": "179997",
        "must": [("plier",)],
        "must_not": ("electrical", "jewelry"),
    },
}


def token():
    """Application token for Browse. Delegates, so there is ONE mint rather than six."""
    return L.app_token()


def search(tok, q, cat=None, limit=100):
    params = {"q": q, "limit": limit,
              "filter": "buyingOptions:{FIXED_PRICE},conditions:{NEW}"}
    if cat:
        params["category_ids"] = cat
    r = requests.get(f"{L.base_url()}/buy/browse/v1/item_summary/search",
                     headers={"Authorization": f"Bearer {tok}",
                              "X-EBAY-C-MARKETPLACE-ID": "EBAY_US"},
                     params=params, timeout=40)
    r.raise_for_status()
    d = r.json()
    out = []
    for it in d.get("itemSummaries", []) or []:
        p = (it.get("price") or {}).get("value")
        if p is None:
            continue
        ship = 0.0
        for so in it.get("shippingOptions") or []:
            c = (so.get("shippingCost") or {}).get("value")
            if c is not None:
                ship = float(c)
                break
        out.append({"title": it.get("title", ""), "total": float(p) + ship,
                    "seller": (it.get("seller") or {}).get("username", ""),
                    "itemId": it.get("itemId", "")})
    return d.get("total"), out


def our_rank(rows, item_id):
    """Position of OUR listing in Best Match order, or None if it is not in the page.

    THIS IS THE NUMBER THAT SPLITS THE TWO DIAGNOSES, and until 2026-08-27 nothing in
    this repo measured it. CLAUDE.md's invisibility rule says impressions-near-zero is a
    DISTRIBUTION problem and impressions-healthy-views-near-zero is a TITLE or THUMBNAIL
    problem. Rank tells you which side you are on for a given lane:

      ranked high + impressions low   -> the LANE is small. Nothing about the tile is
                                         wrong; there is simply nobody searching.
      ranked high + impressions fine  -> we are being SHOWN and not clicked. Tile problem,
        + views near zero                and the levers are title, price and thumbnail.
      not ranked in the first 100     -> we are not being shown for this query at all.
                                         Distribution. Title terms or category.

    Browse Best Match is NOT identical to what a signed-in buyer sees (no personalisation,
    no promoted placements), so treat this as the organic skeleton of the page, not a
    screenshot of it.
    """
    want = str(item_id)
    for i, r in enumerate(rows, 1):
        parts = str(r.get("itemId", "")).split("|")
        if len(parts) > 1 and parts[1] == want:
            return i
    return None


def keep(title, must, must_not):
    low = title.lower()
    if any(bad in low for bad in must_not):
        return False
    return all(any(term in low for term in group) for group in must)


def words(title):
    return [w for w in re.findall(r"[a-z0-9\-]+", title.lower())
            if w not in STOP and len(w) > 2]


def registry():
    """The tracked listings, in registry order. ONE read path, so our_row and the
    --all roster can never disagree about what the store sells."""
    return json.loads((HERE / "listings.json").read_text(encoding="utf-8"))["listings"]


def our_row(key):
    r = [x for x in registry() if x["key"] == key]
    if not r:
        raise SystemExit(f"not in listings.json: {key}")
    return r[0]


def all_keys():
    """The --all roster, taken from listings.json rather than from LANES.

    LANES used to BE the roster, so a tracked listing with no lane entry was
    skipped with no error and no warning: --all printed a full-looking report
    over 16 of 17 kits and said nothing. fishing-pliers went 4 days that way.
    That is this repo's standing failure shape, a failed read wearing a clean
    result, the same costume as the "0 aspects" alarm and the captcha page that
    returns 200.

    So the registry decides what must be scouted and LANES is only the lookup.
    A tracked listing with no lane is a HARD EXIT, not a warning, because a
    warning scrolls past above a page of real output and gets read as noise.
    The scout is read-only, so refusing costs one re-run and nothing else.
    """
    keys = [x["key"] for x in registry()]
    missing = [k for k in keys if k not in LANES]
    if missing:
        raise SystemExit(
            "REFUSING --all: {} tracked listing(s) have no lane in LANES:\n"
            "  {}\n"
            "Add a lane per key (q / cat / must / must_not), then re-run. If the\n"
            "lane was already screened, copy its spec from lane_screen.py rather\n"
            "than drawing a second version of the same lane.".format(
                len(missing), "\n  ".join(missing)))
    stale = [k for k in LANES if k not in keys]
    if stale:
        print("NOTE: {} lane(s) in LANES are no longer tracked and were NOT "
              "scouted: {}. An ended listing leaves its lane behind.".format(
                  len(stale), ", ".join(stale)))
    return keys


def scout(tok, key, show=8, use_jev=True):
    lane = LANES.get(key)
    if not lane:
        raise SystemExit(f"no lane defined for {key}. Add one to LANES.")
    row = our_row(key)
    mine = float(row["tiers"][0]["price"])
    my_title = row.get("title", "")

    total, raw = search(tok, lane["q"], lane["cat"])
    kept = [r for r in raw if keep(r["title"], lane["must"], lane["must_not"])]
    dropped = len(raw) - len(kept)
    # SECOND OPINION ONLY. `kept` is already decided above and jev_filter never touches it.
    # Jev failed one of its three preregistered win conditions out of sample, so it logs
    # disagreements instead of filtering. Read jev_filter.py before changing that.
    kw_keep = {r["title"]: keep(r["title"], lane["must"], lane["must_not"]) for r in raw}
    jev = jev_filter.second_opinion(key, lane["q"], raw, kw_keep) if use_jev else None

    print(f"\n{'='*78}\n{key}   our price ${mine:.2f}   itemId {row['itemId']}")
    print(f"OUR TITLE: {my_title}")
    print(f"query: {lane['q']!r}  cat={lane['cat']}")
    print(f"active matching lane (eBay total): {total}")
    print(f"fetched {len(raw)}, kept {len(kept)}, DROPPED {dropped} as junk "
          f"({100*dropped//max(len(raw),1)}%)")
    jev_line = jev_filter.line(jev)
    if jev_line:
        print(f"  {jev_line}")
    if not kept:
        print("nothing survived the filter. Widen the lane or check must/must_not.")
        return

    # Lane size. Few active competitors cuts BOTH ways and the optimistic reading is the
    # wrong one: little competition also means a small shelf, so a good rank buys few
    # impressions. dive-nav-kit is the worked example. It ranks #2 of a SEVEN listing
    # lane, is the cheapest row in it, and still took 86 impressions and 1 view in 30
    # days. No title or price edit fixes that; the lane is the problem.
    if total is not None and total < 25:
        print(f"  ** SMALL LANE: only {total} active competitors nationwide. Good rank "
              f"here is cheap and buys little. Suspect the LANE before the tile. **")

    rank = our_rank(raw, row["itemId"])
    if rank:
        print(f"  OUR BEST MATCH RANK: #{rank} of {len(raw)} fetched")
    else:
        print(f"  OUR BEST MATCH RANK: NOT in the first {len(raw)}. We are not being "
              f"shown for this query, which is DISTRIBUTION, not a tile problem.")

    prices = sorted(r["total"] for r in kept)
    med = st.median(prices)
    cheaper = sum(1 for p in prices if p < mine)
    print(f"\nPRICE  min ${prices[0]:.2f}  p25 ${prices[len(prices)//4]:.2f}  "
          f"median ${med:.2f}  max ${prices[-1]:.2f}")
    print(f"       we are ${mine:.2f}, which is {mine/med:.2f}x the median; "
          f"{cheaper}/{len(prices)} ({100*cheaper//len(prices)}%) are cheaper than us")

    # Token gap. Browse returns Best Match order, so the head of the list is roughly what
    # a buyer sees beside us. Words common there and absent from our title are the
    # concrete, checkable version of "our title does not look like this lane".
    head = kept[:25]
    freq = collections.Counter()
    for r in head:
        freq.update(set(words(r["title"])))
    mine_words = set(words(my_title))
    print(f"\nTOP-25 TITLE TOKENS WE DO NOT CARRY (freq out of {len(head)}):")
    missing = [(w, c) for w, c in freq.most_common(40)
               if w not in mine_words and c >= max(3, len(head)//5)]
    if missing:
        for w, c in missing[:12]:
            print(f"   {c:>3}/{len(head)}  {w}")
    else:
        print("   none above threshold. Title vocabulary is not the gap here.")

    print(f"\nWHAT RANKS ABOVE US (first {show} by Best Match):")
    for r in kept[:show]:
        print(f"   ${r['total']:7.2f}  {r['title'][:66]}")


def main():
    ap = argparse.ArgumentParser(description="Why impressions do not become clicks")
    ap.add_argument("keys", nargs="*", default=["scuba-mesh-gear-bag-kit", "dive-nav-kit"])
    ap.add_argument("--all", action="store_true",
                    help="every tracked listing in listings.json, and REFUSES if "
                         "any of them has no lane defined")
    ap.add_argument("--no-jev", action="store_true",
                    help="skip the Jev second opinion (it never changes the filter anyway)")
    args = ap.parse_args()
    keys = all_keys() if args.all else args.keys
    tok = token()
    for k in keys:
        scout(tok, k, use_jev=not args.no_jev)
    print(f"\n{'='*78}")
    print("ACTIVE-SIDE ONLY. This is competition and asking price, never demand.")
    print("A title change is cheap and reversible; a price change is neither. Read the")
    print("margin table in verify.py before touching price, and never clear a floor")
    print("against a margin quoted from prose.")


if __name__ == "__main__":
    main()
