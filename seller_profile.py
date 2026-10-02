#!/usr/bin/env python3
"""seller_profile.py - what do the STORES that sell have in common, and where do we sit.

WHY A THIRD SCRIPT
------------------
competitor_scout.py profiles sellers on the listings they put in OUR lanes.
competitor_inputs.py splits LISTINGS on whether they sold. Neither answers the question
a store owner actually asks, which is about the store: what do the operations that work
have in common, and which of those things do we have.

So this samples each seller's OWN CATALOGUE rather than only the listings that landed in
our lanes, scores each seller on the share of their sampled listings that ever sold, and
compares the top third against the bottom third. wavebreak8 is measured through the exact
same path, so the comparison is like for like.

WHAT THIS CAN AND CANNOT SUPPORT
--------------------------------
The census comes from 16 narrow lanes in water sports and adjacent, and catalogue samples
are drawn from Sporting Goods (cat 888). So this is evidence about SPORTING GOODS SELLERS
ON EBAY US. It is not evidence about "successful eBay stores" in general, and should never
be quoted as though it were. A seller whose real business is in another category will look
small here and is simply out of frame.

The catalogue sample is Best Match within the seller's own store, so it leans toward each
seller's stronger listings. That bias is identical for every seller including us, so the
COMPARISON holds even though the absolute levels are flattered.

Sold counts are eBay's ESTIMATED figure, cumulative over listing life, normalised to 30
days by itemCreationDate. Everything here is a cross section, not an experiment.
"""
import argparse
import datetime as dt
import json
import statistics as st
import time
from pathlib import Path

import competitor_scout as CS

HERE = Path(__file__).parent
US = "wavebreak8"


def med(xs):
    xs = [x for x in xs if x is not None]
    return round(st.median(xs), 2) if xs else None


def share(xs):
    return round(sum(1 for x in xs if x) / max(len(xs), 1), 3)


def profile_seller(tok, name, sample):
    """Sample the seller's own catalogue, not just what landed in our lanes."""
    total, rows = CS.search(tok, seller=name, cat="888", limit=sample)
    if not rows:
        return None
    dets = []
    for r in rows[:sample]:
        d = CS.detail(tok, r["itemId"])
        time.sleep(0.05)
        if d and d["ageDays"] and d["sold"] is not None:
            d["titleLen"] = len(r["title"])
            dets.append(d)
    if len(dets) < 3:
        return None
    sold = [d["sold"] > 0 for d in dets]
    return {
        "seller": name,
        "catalog": total,
        "fbScore": rows[0]["fbScore"],
        "fbPct": float(rows[0]["fbPct"] or 0),
        "sampled": len(dets),
        "soldShare": share(sold),
        "medSoldPerMonth": med([d["sold"] / d["ageDays"] * 30 for d in dets]),
        "medAgeDays": med([d["ageDays"] for d in dets]),
        "topRatedShare": share([d["topRated"] for d in dets]),
        "promotedShare": share([d["promoted"] for d in dets]),
        "medShipDays": med([d["shipDays"] for d in dets]),
        "medPrice": med([d["price"] for d in dets]),
        "medAspects": med([d["aspects"] for d in dets]),
        "medImages": med([d["images"] for d in dets]),
        "medTitleLen": med([d["titleLen"] for d in dets]),
        "medDescLen": med([d["descLen"] for d in dets]),
        "medRevPerMonth": med([d["revision"] / d["ageDays"] * 30 for d in dets]),
        "usShare": share([d["country"] == "US" for d in dets]),
        "returnsShare": share([d["returns"] for d in dets]),
        "brandedShare": share([d["brand"] and d["brand"].lower()
                               not in ("unbranded", "does not apply", "generic", "no brand")
                               for d in dets]),
    }


def main():
    ap = argparse.ArgumentParser(description="What successful sporting-goods stores share")
    ap.add_argument("--sellers", type=int, default=60, help="how many sellers to profile")
    ap.add_argument("--sample", type=int, default=10, help="listings sampled per seller")
    ap.add_argument("--lanes", nargs="*", default=list(CS.LANES))
    ap.add_argument("--json")
    args = ap.parse_args()

    tok = CS.token()
    print(f"ENV {CS.L.cfg('EBAY_ENV','production')}   seller profile   "
          f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%d}")
    print("\nPHASE 1  census")
    lanes, census = CS.scan_lanes(tok, args.lanes, verbose=False)
    print(f"  {len(census)} sellers across {len(args.lanes)} lanes")

    # Rank by presence in our lanes, then profile. Always include ourselves.
    ranked = sorted(census.items(),
                    key=lambda kv: (len(kv[1]["lanes"]), len(kv[1]["rows"])), reverse=True)
    names = [n for n, _ in ranked if n != US][:args.sellers]
    names.append(US)

    print(f"\nPHASE 2  profiling {len(names)} stores, {args.sample} listings each "
          f"from their OWN catalogue")
    profs = []
    for i, n in enumerate(names, 1):
        p = profile_seller(tok, n, args.sample)
        if p:
            profs.append(p)
        if i % 10 == 0:
            print(f"  {i}/{len(names)} ...")
    print(f"  profiled {len(profs)} stores")

    us = next((p for p in profs if p["seller"] == US), None)
    others = [p for p in profs if p["seller"] != US]
    others.sort(key=lambda p: (-p["soldShare"], -(p["medSoldPerMonth"] or 0)))
    third = max(len(others) // 3, 1)
    top, bottom = others[:third], others[-third:]

    print(f"\n{'='*96}")
    print(f"TOP THIRD (n={len(top)}) vs BOTTOM THIRD (n={len(bottom)}) of {len(others)} stores,")
    print("ranked by the share of their sampled listings that have ever sold a unit.\n")
    F = [
        ("listings that ever sold", "soldShare", "{:.0%}"),
        ("catalogue size (cat 888)", "catalog", "{:,.0f}"),
        ("lifetime feedback count", "fbScore", "{:,.0f}"),
        ("feedback percent", "fbPct", "{:.1f}%"),
        ("median listing age (days)", "medAgeDays", "{:,.0f}"),
        ("top rated listings", "topRatedShare", "{:.0%}"),
        ("branded (not generic)", "brandedShare", "{:.0%}"),
        ("returns accepted", "returnsShare", "{:.0%}"),
        ("located in US", "usShare", "{:.0%}"),
        ("delivery estimate (days)", "medShipDays", "{:,.0f}"),
        ("promoted listings", "promotedShare", "{:.0%}"),
        ("median price", "medPrice", "${:,.2f}"),
        ("item specifics", "medAspects", "{:,.0f}"),
        ("gallery images", "medImages", "{:,.0f}"),
        ("description length", "medDescLen", "{:,.0f}"),
        ("revisions per month", "medRevPerMonth", "{:,.2f}"),
    ]
    print(f"{'STORE-LEVEL INPUT':30} {'TOP 3rd':>12} {'BOTTOM 3rd':>12} {'wavebreak8':>12}  STANDING")
    for label, k, fmt in F:
        a, b = med([p[k] for p in top]), med([p[k] for p in bottom])
        u = us[k] if us else None
        if a is None or b is None:
            continue
        # Direction is only meaningful when the two thirds actually differ. When they do
        # not, the sign of (a - b) is noise, and inferring a standing from it prints a
        # confident falsehood: description length came out "at or above the top third"
        # for a store writing 1,464 characters against a market writing 7,900.
        spread = abs(a - b) / max(abs(a), abs(b), 1e-9)
        stand = ""
        if spread < 0.15:
            stand = "NOT A SEPARATOR (thirds agree)"
        elif u is not None:
            if (a > b and u >= a) or (a < b and u <= a):
                stand = "at or above the top third"
            elif (a > b and u <= b) or (a < b and u >= b):
                stand = "at or below the bottom third"
            else:
                stand = "between"
        print(f"{label:30} {fmt.format(a):>12} {fmt.format(b):>12} "
              f"{(fmt.format(u) if u is not None else 'n/a'):>12}  {stand}")

    print(f"\nTHE TOP THIRD, STORE BY STORE")
    print(f"{'STORE':24} {'SOLD%':>6} {'CATALOG':>8} {'FEEDBACK':>9} {'AGEd':>6} "
          f"{'SHIPd':>6} {'PRICE':>8} {'BRAND':>6}")
    for p in top:
        print(f"{p['seller'][:24]:24} {p['soldShare']*100:>5.0f}% {str(p['catalog']):>8} "
              f"{p['fbScore']:>9,} {str(p['medAgeDays']):>6} {str(p['medShipDays']):>6} "
              f"{p['medPrice']:>8.2f} {p['brandedShare']*100:>5.0f}%")
    if us:
        print(f"{'-'*80}")
        print(f"{us['seller'][:24]:24} {us['soldShare']*100:>5.0f}% {str(us['catalog']):>8} "
              f"{us['fbScore']:>9,} {str(us['medAgeDays']):>6} {str(us['medShipDays']):>6} "
              f"{us['medPrice']:>8.2f} {us['brandedShare']*100:>5.0f}%")

    if args.json:
        Path(args.json).write_text(json.dumps([dict(p, seller=p["seller"] if p["seller"] == US else f"store {i}")
                                                for i, p in enumerate(profs, 1)], indent=1, default=str), encoding="utf-8")
        print(f"\nwrote {args.json}")

    print(f"\n{'='*96}")
    print("SPORTING GOODS SELLERS ON EBAY US ONLY. The catalogue sample is Best Match inside")
    print("each store, so absolute levels are flattered; the bias is identical for every")
    print("store here, so the comparison holds. Cross section, not an experiment.")


if __name__ == "__main__":
    main()
