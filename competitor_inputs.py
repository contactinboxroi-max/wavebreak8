#!/usr/bin/env python3
"""competitor_inputs.py - which competitor INPUTS actually correlate with sales.

WHY THIS EXISTS SEPARATELY FROM competitor_scout.py
---------------------------------------------------
The scout answers "who is there and what do they do". That is not enough to decide what
to automate, because a thing every competitor does is not necessarily a thing that WORKS.
Nearly all of them run promoted listings; if promoted share is the same among sellers who
sell and sellers who do not, then out-promoting them is spending money on a non-lever.

So this samples wide, splits the sample on the only outcome that matters (did this
listing sell anything, per eBay's own estimated sold count), and prints each measurable
input side by side for the two groups. An input that does not separate the groups is not
a lever, however much effort the market pours into it.

HONEST ABOUT WHAT THIS IS
-------------------------
This is a CROSS SECTION, not an experiment. Everything here is correlational and the
obvious confound runs backwards: a listing that sells gets revised because it sells
(restock, price tuning), rather than selling because it was revised. Read a separation as
"worth testing", never as "this causes sales". The one input immune to that confound is
delivery estimate, which is set by a seller's shipping configuration before any sale.

Sold counts are eBay's ESTIMATED figure, cumulative over listing life, so everything is
normalised per 30 days by itemCreationDate.
"""
import argparse
import collections
import datetime as dt
import json
import statistics as st
import time
from pathlib import Path

import competitor_scout as CS

HERE = Path(__file__).parent


def pct(xs):
    return round(100 * sum(1 for x in xs if x) / max(len(xs), 1), 1)


def med(xs):
    xs = [x for x in xs if x is not None]
    return round(st.median(xs), 2) if xs else None


def main():
    ap = argparse.ArgumentParser(description="What separates sellers who sell from those who do not")
    ap.add_argument("--per-lane", type=int, default=25, help="listings sampled per lane")
    ap.add_argument("--lanes", nargs="*", default=list(CS.LANES))
    ap.add_argument("--json", help="write the raw sample here")
    args = ap.parse_args()

    tok = CS.token()
    print(f"ENV {CS.L.cfg('EBAY_ENV','production')}   competitor input analysis   "
          f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%d}")
    lanes, _ = CS.scan_lanes(tok, args.lanes)

    rows = []
    for key in args.lanes:
        head = [r for r in lanes[key]["kept"] if r["seller"] != "wavebreak8"][:args.per_lane]
        for r in head:
            d = CS.detail(tok, r["itemId"])
            time.sleep(0.06)
            if not d or not d["ageDays"] or d["sold"] is None:
                continue
            d["lane"] = key
            d["seller"] = r["seller"]
            d["title"] = r["title"]
            d["price"] = r["total"]
            d["titleLen"] = len(r["title"])
            d["soldPerMonth"] = d["sold"] / d["ageDays"] * 30
            d["revPerMonth"] = d["revision"] / d["ageDays"] * 30
            rows.append(d)
        print(f"  {key:26} sampled {len([x for x in rows if x['lane']==key]):>3}")

    sellers = [r for r in rows if r["sold"] > 0]
    quiet = [r for r in rows if r["sold"] == 0]
    print(f"\n{'='*92}")
    print(f"SAMPLE {len(rows)} competitor listings.  {len(sellers)} have sold at least one unit "
          f"({100*len(sellers)//max(len(rows),1)}%), {len(quiet)} have sold nothing.")
    print("\nTHE OUTCOME IS BINARY ON PURPOSE: in these lanes most ranked listings never sell,")
    print("so 'sold anything at all' is the signal and unit counts are noise on top of it.\n")

    F = [
        ("delivery estimate (days)", lambda r: r["shipDays"], med),
        ("item located in US (%)", lambda r: r["country"] == "US", pct),
        ("promoted listing (%)", lambda r: r["promoted"], pct),
        ("top rated seller (%)", lambda r: r["topRated"], pct),
        ("returns accepted (%)", lambda r: r["returns"], pct),
        ("item specifics (count)", lambda r: r["aspects"], med),
        ("gallery images (count)", lambda r: r["images"], med),
        ("title length (chars)", lambda r: r["titleLen"], med),
        ("description length (chars)", lambda r: r["descLen"], med),
        ("listing age (days)", lambda r: r["ageDays"], med),
        ("revisions per month", lambda r: r["revPerMonth"], med),
        ("price (USD)", lambda r: r["price"], med),
    ]
    print(f"{'INPUT':30} {'SELLS':>10} {'NO SALES':>10} {'SEPARATION':>12}")
    for label, get, agg in F:
        a, b = agg([get(r) for r in sellers]), agg([get(r) for r in quiet])
        if a is None or b is None:
            continue
        if b:
            ratio = a / b
            sep = f"{ratio:.2f}x"
            if 0.85 <= ratio <= 1.18:
                sep += "  flat"
        else:
            sep = "n/a"
        print(f"{label:30} {a:>10} {b:>10} {sep:>12}")

    print(f"\nOUR OWN POSITION for the same inputs: delivery 52d, US no (IL), promoted yes,")
    print("top rated no, returns yes, specifics ~10, images 6, feedback 81.8%.")

    print("\nLANE CONCENTRATION  (share of sampled listings that ever sold, per lane)")
    print(f"{'LANE':26} {'SAMPLED':>8} {'SOLD>0':>7} {'SHARE':>7} {'BEST/mo':>8}")
    bylane = collections.defaultdict(list)
    for r in rows:
        bylane[r["lane"]].append(r)
    for key in args.lanes:
        rs = bylane.get(key) or []
        if not rs:
            continue
        s = [r for r in rs if r["sold"] > 0]
        best = max((r["soldPerMonth"] for r in rs), default=0)
        print(f"{key:26} {len(rs):>8} {len(s):>7} {100*len(s)//len(rs):>6}% {best:>8.2f}")

    if args.json:
        Path(args.json).write_text(json.dumps(rows, indent=1, default=str), encoding="utf-8")
        print(f"\nwrote {args.json}")

    print(f"\n{'='*92}")
    print("CROSS SECTION, NOT AN EXPERIMENT. Revisions and sales confound each other in both")
    print("directions. Delivery estimate is the one input fixed before any sale happens.")


if __name__ == "__main__":
    main()
