#!/usr/bin/env python3
"""lane_deep.py - a DEEPER read of a few candidate lanes from lane_screen.py. Read-only.

lane_screen.py answers "do people buy in this lane" off 15 listings. That is enough to rank
40 lanes against each other and not enough to build in one: its own docstring says any single
row is noisy. This re-reads a SHORTLIST at a bigger sample and adds the question the screen
never asked, which is the one that decides whether THIS store can sell there:

  CAN A SLOW SHIPPER SELL HERE? Our goods leave China and the live estimate is 13-33 days
  (docs/delivery.md). docs/competitor-research.md measured delivery as a BAND: inside 20
  days performs the same, past 20 it falls off. So a lane whose selling listings are ALL
  US-stock at 3-5 days is a different bet from one where China-shipped listings also sell.

It reuses lane_screen.CANDIDATES and competitor_scout's search, detail and title filter
UNCHANGED, so its soldShare is read exactly the way the 2026-09-16 screen was and the two
can be compared. Same limits apply: estimatedSoldQuantity is eBay's estimate, the Best Match
head flatters absolute levels, and nothing here says whether WE can source at a margin.

    python lane_deep.py life-vest headlamp            # these lanes, 40 listings each
    python lane_deep.py --per-lane 60 kayak-seat
"""
import argparse
import datetime as dt
import json
import statistics as st
from pathlib import Path

import requests

import competitor_scout as CS
import jev_filter
from lane_screen import CANDIDATES

HERE = Path(__file__).parent
SLOW_DAYS = 20        # the band edge docs/competitor-research.md measured
NO_BRAND = {"", "unbranded", "generic", "does not apply", "n/a", "na", "none"}


def med(xs):
    return round(st.median(xs), 2) if xs else None


def detail(tok, item_id, tries=3):
    """CS.detail with a retry. The proxy drops a TLS connection now and then, and one dropped
    call killed the first full run. A listing still unreadable after the retries is COUNTED
    as skipped and printed, never silently left out of the sample."""
    for _ in range(tries):
        try:
            return CS.detail(tok, item_id)
        except requests.exceptions.RequestException:
            continue
    return "SKIPPED"


def read_lane(tok, key, n, use_jev=True):
    spec = CANDIDATES[key]
    total, rows = CS.search(tok, q=spec["q"], cat=spec["cat"], limit=100)
    kept = [r for r in rows if CS.keep(r.get("title") or "", spec["must"], spec["must_not"])]
    # SECOND OPINION ONLY (2026-09-23). The filter above decides; Jev logs where it
    # disagrees and changes nothing. Read jev_filter.py before changing that.
    titled = [r for r in rows if r.get("title")] if use_jev else []
    if titled:
        jl = jev_filter.line(jev_filter.safe_second_opinion(
            key, spec["q"], titled,
            {r["title"]: CS.keep(r["title"], spec["must"], spec["must_not"]) for r in titled},
            "lane_deep"))
        if jl:
            print(f"  {key}: {jl}")
    items, skipped = [], 0
    for r in kept[:n]:
        d = detail(tok, r["itemId"])
        if d == "SKIPPED":
            skipped += 1
            continue
        if not d or not d["price"]:
            continue
        per_mo = round(d["sold"] * 30.0 / d["ageDays"], 1) if d["sold"] and d["ageDays"] else 0.0
        items.append(dict(itemId=r["legacyId"], title=r["title"][:70], seller=r["seller"],
                          fbScore=r["fbScore"], price=d["price"], freeShip=r["freeShip"],
                          country=d["country"], shipDays=d["shipDays"],
                          brand=d["brand"], branded=d["brand"].lower() not in NO_BRAND,
                          sold=d["sold"] or 0, perMo=per_mo, ageDays=d["ageDays"],
                          promoted=d["promoted"], images=d["images"]))
    sell = [i for i in items if i["sold"]]
    dead = [i for i in items if not i["sold"]]
    slow = [i for i in items if i["shipDays"] is not None and i["shipDays"] > SLOW_DAYS]
    slow_sell = [i for i in slow if i["sold"]]
    non_us = [i for i in items if i["country"] and i["country"] != "US"]
    non_us_sell = [i for i in non_us if i["sold"]]
    return dict(
        lane=key, active=total, kept=len(kept), sampled=len(items), skipped=skipped,
        soldShare=round(100 * len(sell) / len(items), 1) if items else None,
        bestPerMo=max((i["perMo"] for i in items), default=0.0),
        medPerMoSellers=med([i["perMo"] for i in sell]),
        unitsPerMoTotal=round(sum(i["perMo"] for i in items), 1),
        medPriceSelling=med([i["price"] for i in sell]),
        medPriceNeverSold=med([i["price"] for i in dead]),
        sellingUS=sum(1 for i in sell if i["country"] == "US"),
        nonUS=len(non_us), nonUSSelling=len(non_us_sell),
        nonUSUnitsPerMo=round(sum(i["perMo"] for i in non_us_sell), 1),
        noShipEstimate=sum(1 for i in items if i["shipDays"] is None),
        slow=len(slow), slowSelling=len(slow_sell),
        medShipDaysSelling=med([i["shipDays"] for i in sell if i["shipDays"] is not None]),
        brandedShareSelling=round(100 * sum(i["branded"] for i in sell) / len(sell), 1) if sell else None,
        medSellerFbSelling=med([i["fbScore"] for i in sell]),
        top=sorted(items, key=lambda i: -i["perMo"])[:5],
        nonUSSellers=sorted(non_us_sell, key=lambda i: -i["perMo"])[:5],
    )


def show(r):
    print(f"\n=== {r['lane']}  (sampled {r['sampled']} of {r['kept']} kept, {r['active']} active, "
          f"{r['skipped']} unreadable after retries)")
    print(f"  sold at least once {r['soldShare']}%   best {r['bestPerMo']}/mo   "
          f"median seller {r['medPerMoSellers']}/mo   whole sample {r['unitsPerMoTotal']}/mo")
    print(f"  median price: selling ${r['medPriceSelling']}  never sold ${r['medPriceNeverSold']}")
    print(f"  ships from outside US: {r['nonUS']} listings, {r['nonUSSelling']} of them sell, "
          f"{r['nonUSUnitsPerMo']}/mo between them")
    print(f"  delivery over {SLOW_DAYS} days: {r['slow']} listings, {r['slowSelling']} sell   "
          f"(no estimate on {r['noShipEstimate']})   median days on sellers {r['medShipDaysSelling']}")
    print(f"  branded among sellers {r['brandedShareSelling']}%   "
          f"median seller feedback count {r['medSellerFbSelling']}")
    for i in r["top"]:
        print(f"    {i['perMo']:6}/mo ${i['price']:6.2f} {i['country']:2} {str(i['shipDays']):>4}d "
              f"{(i['brand'] or '-')[:14]:14} {i['title']}")
    if r["nonUSSellers"]:
        print("  best non-US sellers:")
        for i in r["nonUSSellers"]:
            print(f"    {i['perMo']:6}/mo ${i['price']:6.2f} {i['country']:2} {str(i['shipDays']):>4}d "
                  f"{(i['brand'] or '-')[:14]:14} {i['title']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lanes", nargs="+", choices=sorted(CANDIDATES))
    ap.add_argument("--per-lane", type=int, default=40)
    ap.add_argument("--json", default="product data/lane_deep.json")
    ap.add_argument("--no-jev", action="store_true",
                    help="skip the logged Jev second opinion on the title filter")
    a = ap.parse_args()
    tok = CS.token()
    out = []
    for key in a.lanes:
        r = read_lane(tok, key, a.per_lane, use_jev=not a.no_jev)
        if not r["sampled"]:
            print(f"  {key}: NO READ (search or detail returned nothing)")
            continue
        show(r)
        out.append(r)
    if not out:
        raise SystemExit("NOT WRITING: every lane returned NO READ, so this run measured nothing.")
    path = HERE / a.json
    path.write_text(json.dumps(dict(measured=dt.date.today().isoformat(), perLane=a.per_lane,
                                    slowDays=SLOW_DAYS, lanes=out), indent=1) + "\n",
                    encoding="utf-8")
    print(f"\nwrote {a.json}")


if __name__ == "__main__":
    main()
