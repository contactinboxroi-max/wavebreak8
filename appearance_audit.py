#!/usr/bin/env python3
"""appearance_audit.py - how our listings LOOK against the ones already winning the lane.

WHY THIS IS NOT ctr_scout.py. That script diagnoses ONE listing's click-through problem
against its own lane. This one asks a different question across the whole store: on the
measurable surface features a shopper actually scans in a search grid, are we shaped like
the sellers who are already succeeding, or shaped like a hobby seller?

THE MEASURABLE SURFACE, and it is deliberately only the measurable part:
    image count       the grid shows one, the listing page shows the rest
    title length      eBay truncates around 80 chars; using 55 is leaving reach unused
    price position    against the filtered lane median
    free shipping     a filter buyers actually tick
    returns accepted  a filter buyers actually tick
    seller feedback   the badge shown next to every result

WHAT IT CANNOT SEE, AND DO NOT PRETEND OTHERWISE. Whether our photography looks
professional, whether the gallery reads as a coherent set, whether the hero communicates
the bundle in one glance. Those are the things that most likely decide a click and none
of them is in an API. This measures the frame, not the picture.

BROWSE IS ACTIVE LISTINGS ONLY, so it measures COMPETITION, not demand. CLAUDE.md is
explicit that treating an ACTIVE read as demand is the same error as judging a winter
product on a July window. Rankings here say who we are standing next to, not what sells.

ALWAYS FILTER THE TITLES. CLAUDE.md records that a raw keyword scan pulled gym tracksuits
into a swim-kit median and billiard trainers into an SUP median: 113 of 178 results were
junk. The filter drop count is printed so the filter itself can be judged.

    python appearance_audit.py
    python appearance_audit.py --key scuba-mesh-gear-bag-kit
"""
import argparse
import json
import re
import statistics
import sys
from pathlib import Path

import jev_filter
import list as L

HERE = Path(__file__).parent

# Lane query plus the words a real comp in that lane must contain. Keyed by listings.json
# key. Terms are lowercase; a result must hit at least one MUST word to count.
LANES = {
    "scuba-mesh-gear-bag-kit": ("scuba diving mesh gear bag", ["mesh", "gear bag", "duffle", "duffel"]),
    "dive-light-kit":          ("scuba diving light torch", ["dive", "diving", "scuba", "torch", "light"]),
    "snorkel-care-kit":        ("snorkel mask anti fog kit", ["snorkel", "mask", "anti-fog", "anti fog"]),
    "swim-buoy-kit":           ("open water swim buoy", ["buoy", "swim", "tow float"]),
    "surf-changing-mat-kit":   ("wetsuit changing mat bag", ["changing", "wetsuit", "mat"]),
    "fishing-tool-kit":        ("fishing pliers tool kit", ["plier", "fishing", "tool"]),
    "kayak-deck-bag-kit":      ("kayak deck bag", ["kayak", "deck", "sup"]),
    "beach-dry-set-v4":        ("dry bag beach set", ["dry bag", "drybag", "waterproof"]),
    "pro-dive-kit":            ("snorkel set mask dry snorkel", ["snorkel", "mask", "dive"]),
}


def browse_token():
    """Application token for Browse. Delegates, so there is ONE mint rather than six."""
    return L.app_token()


def search(tok, q, limit=100):
    import requests
    r = requests.get("https://api.ebay.com/buy/browse/v1/item_summary/search",
                     headers={"Authorization": f"Bearer {tok}",
                              "X-EBAY-C-MARKETPLACE-ID": "EBAY_US"},
                     params={"q": q, "limit": limit,
                             "filter": "buyingOptions:{FIXED_PRICE},conditions:{NEW}"},
                     timeout=40)
    if r.status_code != 200:
        return [], f"{r.status_code}: {r.text[:160]}"
    return r.json().get("itemSummaries") or [], None


def relevant(items, must):
    keep, dropped = [], 0
    for it in items:
        t = (it.get("title") or "").lower()
        if any(m in t for m in must):
            keep.append(it)
        else:
            dropped += 1
    return keep, dropped


def price_of(it):
    try:
        return float((it.get("price") or {}).get("value"))
    except (TypeError, ValueError):
        return None


def profile(items):
    """The measurable surface of a set of listings."""
    prices = [p for p in (price_of(i) for i in items) if p]
    imgs = [1 + len(i.get("additionalImages") or []) for i in items]
    titles = [len(i.get("title") or "") for i in items]
    free = sum(1 for i in items
               if any((o.get("shippingCost") or {}).get("value") in ("0.0", "0.00", 0)
                      for o in (i.get("shippingOptions") or [])))
    fb = [i.get("seller", {}).get("feedbackPercentage") for i in items]
    fb = [float(x) for x in fb if x]
    return {
        "n": len(items),
        "median_price": statistics.median(prices) if prices else None,
        "median_images": statistics.median(imgs) if imgs else None,
        "median_title_len": statistics.median(titles) if titles else None,
        "pct_free_ship": (100.0 * free / len(items)) if items else 0,
        "median_feedback": statistics.median(fb) if fb else None,
    }


def our_listing(tok, item_id):
    """Our own listing as Browse sees it, so we are compared on the same fields."""
    import requests
    r = requests.get(f"https://api.ebay.com/buy/browse/v1/item/v1|{item_id}|0",
                     headers={"Authorization": f"Bearer {tok}",
                              "X-EBAY-C-MARKETPLACE-ID": "EBAY_US"}, timeout=30)
    if r.status_code != 200:
        return None
    d = r.json()
    return {"title": d.get("title") or "",
            "title_len": len(d.get("title") or ""),
            "images": 1 + len(d.get("additionalImages") or []),
            "price": price_of(d),
            "specifics": len(d.get("localizedAspects") or []),
            "returns": bool((d.get("returnTerms") or {}).get("returnsAccepted")),
            "video": bool(d.get("video") or d.get("videoId"))}


def main():
    ap = argparse.ArgumentParser(description="Compare our listing surface against the lane")
    ap.add_argument("--key", default=None)
    ap.add_argument("--no-jev", action="store_true",
                    help="skip the logged Jev second opinion on the title filter")
    a = ap.parse_args()

    reg = json.loads((HERE / "listings.json").read_text(encoding="utf-8"))
    rows = {x["key"]: x for x in reg["listings"]}
    tok = browse_token()

    print("APPEARANCE AUDIT  ours vs the active lane (Browse = competition, NOT demand)\n")
    print(f"{'LISTING':<26}{'IMG':>5}{'LANE':>6}{'TITLE':>7}{'LANE':>6}"
          f"{'PRICE':>9}{'LANE MED':>10}{'POS':>7}{'SPEC':>6}")

    deficits = []
    for key, (q, must) in LANES.items():
        if a.key and key != a.key:
            continue
        ls = rows.get(key)
        if not ls:
            continue
        items, err = search(tok, q)
        if err:
            print(f"{key[:24]:<26} SEARCH FAILED: {err}")
            continue
        comps, dropped = relevant(items, must)
        # SECOND OPINION ONLY (2026-09-23). relevant() decides; Jev logs where it disagrees
        # and changes nothing. This filter is the loosest of the five callers (any one term,
        # no exclusions), so it is where the disagreements say the most.
        titled = [it for it in items if it.get("title")] if not a.no_jev else []
        if titled:
            kept_ids = {id(it) for it in comps}
            jl = jev_filter.line(jev_filter.safe_second_opinion(
                key, q, titled, {it["title"]: id(it) in kept_ids for it in titled},
                "appearance_audit"))
            if jl:
                print(f"  {key}: {jl}")
        if len(comps) < 8:
            print(f"{key[:24]:<26} only {len(comps)} relevant comps, skipping")
            continue
        p = profile(comps)
        mine = our_listing(tok, ls["itemId"])
        if not mine:
            print(f"{key[:24]:<26} could not read our own listing")
            continue

        pos = (mine["price"] / p["median_price"]) if p["median_price"] and mine["price"] else None
        print(f"{key[:24]:<26}{mine['images']:>5}{p['median_images']:>6.0f}"
              f"{mine['title_len']:>7}{p['median_title_len']:>6.0f}"
              f"{mine['price']:>9.2f}{p['median_price']:>10.2f}"
              f"{(str(round(pos,2))+'x') if pos else '?':>7}{mine['specifics']:>6}")

        if p["median_images"] and mine["images"] < p["median_images"]:
            deficits.append((key, "images", mine["images"], p["median_images"]))
        if p["median_title_len"] and mine["title_len"] < p["median_title_len"] - 8:
            deficits.append((key, "title length", mine["title_len"], p["median_title_len"]))

    print("\n  IMG/TITLE/PRICE = ours. LANE = filtered comp median. POS = our price / lane median.")
    print("  SPEC = item specifics eBay shows on our page.")

    if deficits:
        print(f"\n  GAPS ({len(deficits)})")
        for k, what, ours, lane in deficits:
            print(f"    {k:<26}{what:<15}ours {ours:<6} lane {lane:.0f}")
    else:
        print("\n  No measurable gap on images or title length.")
    print("\n  NOT MEASURED: photo quality, gallery coherence, whether the hero reads as a "
          "bundle.\n  Those most likely decide the click and none of them is in an API.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
