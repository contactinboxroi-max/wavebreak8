#!/usr/bin/env python3
"""competitor_scout.py - who we compete with, and what work they actually do each day.

THE QUESTION THIS EXISTS TO ANSWER
----------------------------------
ctr_scout.py asks "why do our impressions not become clicks" and answers it with title
and price. This asks the level above: WHO is on the other side of those impressions,
how big is their operation, and what MANUAL WORK does each of them perform per day to
hold that position. The last part is the one that decides what is worth automating.

WHAT IS NEW HERE, AND IT CONTRADICTS A STANDING CLAUDE.md CLAIM
--------------------------------------------------------------
CLAUDE.md says Browse "says NOTHING about demand" and that sold data is Terapeak-only,
i.e. browser-only. That is TRUE of item_summary/search and FALSE of the item detail
endpoint. `GET /buy/browse/v1/item/{itemId}` returns, with a client_credentials token
and no extra scope:
  estimatedSoldQuantity  - cumulative units sold on that listing
  itemCreationDate       - when the listing went up
  sellerItemRevision     - how many times the seller has REVISED it
  priorityListing        - whether they are paying for promotion
soldQuantity / listing age is a velocity. sellerItemRevision / listing age is an EDIT
RATE, which is the closest thing to a direct measurement of a competitor's daily input
that exists without being inside their business.

READ THE LIMITS BEFORE QUOTING ANY NUMBER OFF THIS
--------------------------------------------------
1. estimatedSoldQuantity is CUMULATIVE OVER THE LISTING'S LIFE, not a 30-day rate. A
   4-year-old listing with 40 sold is 0.8/month, not a bestseller. Always divide by age.
2. eBay calls it ESTIMATED. It is a display figure, not a settlement figure, and it is
   not the Terapeak sold-comp panel. It replaces Terapeak for RANKING lanes, never for
   pricing off a sold median.
3. sellerItemRevision counts EVERY revise, including eBay-side and bulk ones. It is an
   upper bound on deliberate human edits, and a listing revised 200 times is more likely
   on a repricer than under a human hand. That distinction is the whole point: a high
   revision count with a low price spread means a SCRIPT, and scripts are what we have
   to beat, not people.
4. Browse returns ACTIVE listings. A seller who quit last month still looks alive here,
   and a lane's DEAD listings are invisible, so survivorship bias runs one way: the
   sellers we see are the ones that lasted.
5. Seller catalog totals come from filter=sellers:{name} and count only what matches the
   category asked for. It is a lower bound on their true catalog.

THE TITLE FILTER IS NOT OPTIONAL, same rule as ctr_scout.py: keyword search drags in
adjacent junk, and this script prints how many rows the filter dropped so the filter can
be judged rather than trusted.
"""
import argparse
import collections
import datetime as dt
import json
import re
import statistics as st
import time
from pathlib import Path

import requests

import jev_filter
import list as L

HERE = Path(__file__).parent

# lane -> query, category, MUST contain (any of each group), MUST NOT contain.
# THESE ARE NOT ctr_scout.py's SPECS AND MUST NOT BE ASSUMED TO MATCH. They started as a
# copy and DRIFTED: measured 2026-09-22, 13 of the 16 shared lanes differ, some on `cat`
# (cruise-kit is 93839 there and None here; surf-changing-mat-kit is the reverse) and
# some on must_not. So the two files can read DIFFERENT shelves under the same lane name.
# Deliberately not merged: `product data/lane_screen.json` was measured against THIS set,
# so swapping in the other would invalidate that record rather than improve it. Deciding
# which set is right needs a re-measure, and that is an open question, not a tidy-up.
LANES = {
    "pro-dive-kit": {
        "q": "snorkel set diving mask dry snorkel gopro mount", "cat": "71161",
        "must": [("snorkel", "mask")],
        "must_not": ("full face", "fins only", "wetsuit", "spearfishing", "regulator")},
    "snorkel-care-kit": {
        "q": "snorkel anti fog kit", "cat": None,
        "must": [("anti-fog", "anti fog", "defog", "antifog", "cleaner", "care")],
        "must_not": ("full face", "camera")},
    "kids-snorkel-set": {
        "q": "kids snorkel set mask dry snorkel youth", "cat": "71161",
        "must": [("kid", "kids", "youth", "child", "junior", "boys", "girls")],
        "must_not": ("full face", "adult only", "wetsuit")},
    "family-bundle": {
        "q": "family snorkel set 2 pack adult kids mask", "cat": "71161",
        "must": [("family", "2 pack", "2pack", "combo", "bundle", "set of 2", "two")],
        "must_not": ("full face", "wetsuit")},
    "beach-dry-set-v4": {
        "q": "waterproof dry bag floating phone pouch beach set", "cat": "87089",
        "must": [("dry bag", "drybag", "waterproof bag", "dry sack")],
        "must_not": ("backpack only", "tent", "cooler")},
    "dive-nav-kit": {
        "q": "scuba diving compass wrist navigation slate", "cat": "1300",
        "must": [("compass", "slate", "navigation", "nav")],
        "must_not": ("watch", "computer", "gopro", "camera")},
    "cruise-kit": {
        "q": "cruise essentials accessories kit", "cat": None,
        "must": [("cruise",)],
        "must_not": ("luggage", "suitcase", "backpack only")},
    "pool-swim-kit": {
        "q": "swim training kit goggles cap ear plugs nose clip", "cat": "74051",
        "must": [("goggle", "swim cap", "swimming")],
        "must_not": ("ski", "motorcycle", "safety glasses", "prescription")},
    "adventure-drybag-kit": {
        "q": "dry bag set 20l roll top kayak waterproof", "cat": "87089",
        "must": [("dry bag", "drybag", "dry sack", "roll top", "roll-top")],
        "must_not": ("tent", "cooler", "backpack only")},
    "swim-buoy-kit": {
        "q": "open water swim buoy tow float dry bag", "cat": "79801",
        "must": [("buoy", "tow float", "swim float", "swimming float")],
        "must_not": ("pool toy", "ring", "lounger", "mattress")},
    "dive-light-kit": {
        "q": "scuba diving flashlight underwater dive torch", "cat": "29575",
        "must": [("light", "torch", "flashlight", "lamp")],
        "must_not": ("bike", "headlamp only", "keychain")},
    "kayak-deck-bag-kit": {
        "q": "kayak sup deck bag mesh storage paddle board", "cat": "87089",
        "must": [("kayak", "sup", "paddle board", "paddleboard", "deck")],
        "must_not": ("paddle only", "seat", "life jacket", "trolley")},
    "scuba-mesh-gear-bag-kit": {
        "q": "scuba dive gear mesh duffel bag", "cat": "29576",
        "must": [("bag", "duffel", "duffle", "backpack", "sack", "tote")],
        "must_not": ("wetsuit", "regulator", "bcd", "fin only", "tank")},
    "surf-changing-mat-kit": {
        "q": "surf wetsuit changing mat waterproof bag", "cat": "87089",
        "must": [("changing", "change mat", "wetsuit bag", "mat")],
        "must_not": ("yoga", "baby", "diaper", "car seat")},
    "ski-snowboard-travel-kit": {
        "q": "ski bag snowboard travel carry case", "cat": "21229",
        "must": [("ski", "snowboard")],
        "must_not": ("boot bag only", "goggle", "helmet", "glove")},
    "fishing-tool-kit": {
        "q": "fishing pliers lip gripper line scissors kit", "cat": "179997",
        "must": [("plier", "gripper", "scissor", "cutter")],
        "must_not": ("rod", "reel", "lure", "bait", "tackle box only")},
    # The SINGLE pliers, live 2026-09-18, NOT the 4-piece kit above. Same leaf 179997,
    # different shelf: the kit query pulls multi-tool sets, which is what this listing
    # competes against rather than what it sits among. Spec copied from the lane's own
    # CANDIDATES entry in lane_screen.py, which is what it was screened and built on.
    "fishing-pliers": {
        "q": "fishing pliers stainless split ring", "cat": "179997",
        "must": [("plier",)],
        "must_not": ("electrical", "jewelry")},
}


def token():
    """Application token for Browse. Delegates, so there is ONE mint rather than six."""
    return L.app_token()


def _hdr(tok):
    return {"Authorization": f"Bearer {tok}", "X-EBAY-C-MARKETPLACE-ID": "EBAY_US"}


def search(tok, q=None, cat=None, seller=None, limit=100, offset=0, sort=None, location=None):
    filters = ["buyingOptions:{FIXED_PRICE}", "conditions:{NEW}"]
    if seller:
        filters.append("sellers:{%s}" % seller)
    if location:                 # where the item ships from, one country code (CN, HK, US)
        filters.append("itemLocationCountry:%s" % location)
    params = {"limit": limit, "offset": offset, "filter": ",".join(filters)}
    if sort:
        params["sort"] = sort
    if q:
        params["q"] = q
    if cat:
        params["category_ids"] = cat
    r = requests.get(f"{L.base_url()}/buy/browse/v1/item_summary/search",
                     headers=_hdr(tok), params=params, timeout=40)
    if r.status_code != 200:
        return None, []
    d = r.json()
    return d.get("total"), [x for x in map(summary_row, d.get("itemSummaries") or []) if x]


def summary_row(it):
    """One item summary as a row, or None without a price. Shared with scout.py, which reads the
    summaries of search_by_image the same way."""
    p = (it.get("price") or {}).get("value")
    if p is None:
        return None
    ship = 0.0
    for so in it.get("shippingOptions") or []:
        c = (so.get("shippingCost") or {}).get("value")
        if c is not None:
            ship = float(c)
            break
    s = it.get("seller") or {}
    return {
        "itemId": it.get("itemId", ""),
        "legacyId": it.get("legacyItemId", ""),
        "title": it.get("title", ""),
        "price": float(p),
        "total": float(p) + ship,
        "freeShip": ship == 0.0,
        "seller": s.get("username", ""),
        "fbPct": s.get("feedbackPercentage", ""),
        "fbScore": s.get("feedbackScore", 0),
        "country": (it.get("itemLocation") or {}).get("country", ""),
        "images": 1 + len(it.get("additionalImages") or []),
        # scout.py matches products by photo (2026-09-28), so it needs the files, not a count.
        "imageUrls": [u for u in [(it.get("image") or {}).get("imageUrl")]
                      + [x.get("imageUrl") for x in it.get("additionalImages") or []] if u],
        "options": bool(it.get("itemGroupHref")),
        "created": it.get("itemCreationDate"),
    }


def detail(tok, item_id):
    """The endpoint that carries sold quantity, listing age and revision count."""
    r = requests.get(f"{L.base_url()}/buy/browse/v1/item/{requests.utils.quote(item_id, safe='')}",
                     headers=_hdr(tok), timeout=40)
    if r.status_code != 200:
        return None
    return detail_from(r.json())


def detail_from(d):
    """detail()'s fields from an Item answer already in hand (get_item, get_item_by_legacy_id and
    get_items_by_item_group all answer the same Item), so scout.py does not read a listing twice."""
    av = (d.get("estimatedAvailabilities") or [{}])[0]
    ship_days = None
    for so in d.get("shippingOptions") or []:
        mx = so.get("maxEstimatedDeliveryDate")
        if mx:
            try:
                end = dt.datetime.fromisoformat(mx.replace("Z", "+00:00"))
                ship_days = (end - dt.datetime.now(dt.timezone.utc)).days
            except ValueError:
                pass
            break
    created = d.get("itemCreationDate")
    age_days = None
    if created:
        try:
            c = dt.datetime.fromisoformat(created.replace("Z", "+00:00"))
            age_days = max((dt.datetime.now(dt.timezone.utc) - c).days, 1)
        except ValueError:
            pass
    return {
        "sold": av.get("estimatedSoldQuantity"),
        "qty": av.get("estimatedAvailableQuantity"),
        "created": created,
        "ageDays": age_days,
        "revision": int(d.get("sellerItemRevision") or 0),
        "promoted": bool(d.get("priorityListing")),
        "topRated": bool(d.get("topRatedBuyingExperience")),
        "aspects": len(d.get("localizedAspects") or []),
        "images": 1 + len(d.get("additionalImages") or []),
        "shipDays": ship_days,
        "returns": (d.get("returnTerms") or {}).get("returnsAccepted"),
        "country": (d.get("itemLocation") or {}).get("country", ""),
        "categoryId": d.get("categoryId"),
        "descLen": len(d.get("description") or ""),
        "brand": (d.get("brand") or "").strip(),
        "price": float(((d.get("price") or {}).get("value")) or 0),
    }


def keep(title, must, must_not):
    low = title.lower()
    if any(bad in low for bad in must_not):
        return False
    return all(any(term in low for term in group) for group in must)


def our_rows():
    d = json.loads((HERE / "listings.json").read_text(encoding="utf-8"))
    return {x["key"]: x for x in d["listings"]}


def scan_lanes(tok, keys, verbose=True, use_jev=True):
    """Phase 1. Returns lane -> kept rows, and a seller census across all lanes."""
    ours = our_rows()
    lanes, census = {}, collections.defaultdict(lambda: {
        "lanes": set(), "rows": [], "fbPct": "", "fbScore": 0, "country": ""})
    for key in keys:
        lane = LANES[key]
        total, raw = search(tok, lane["q"], lane["cat"])
        kept = [r for r in raw if keep(r["title"], lane["must"], lane["must_not"])]
        dropped = len(raw) - len(kept)
        # SECOND OPINION ONLY (2026-09-23). The filter above decides; Jev logs where it
        # disagrees and changes nothing. Read jev_filter.py before changing that.
        jev = (jev_filter.safe_second_opinion(
            key, lane["q"], raw,
            {r["title"]: keep(r["title"], lane["must"], lane["must_not"]) for r in raw},
            "competitor_scout") if use_jev else None)
        mine = float(ours[key]["tiers"][0]["price"]) if key in ours else None
        lanes[key] = {"total": total, "fetched": len(raw), "kept": kept,
                      "dropped": dropped, "mine": mine}
        for r in kept:
            c = census[r["seller"]]
            c["lanes"].add(key)
            c["rows"].append(r)
            c["fbPct"], c["fbScore"], c["country"] = r["fbPct"], r["fbScore"], r["country"]
        if verbose:
            pct = 100 * dropped // max(len(raw), 1)
            print(f"  {key:26} active~{str(total):>6}  kept {len(kept):>3}  "
                  f"dropped {dropped:>3} ({pct}%)  sellers {len({r['seller'] for r in kept})}")
            jl = jev_filter.line(jev)
            if jl:
                print(f"    {jl}")
    return lanes, census



def lane_demand(tok, lanes, keys, n, ours):
    """Phase 3. Sample the BEST MATCH HEAD of each lane, the listings that actually sit
    beside us on a results page and take the impressions we are not converting.

    This is where sold velocity belongs. Sampling a seller's priciest rows (the first
    version of this script did) systematically picks slow movers and reports a dead lane
    for a live one.
    """
    print(f"\nPHASE 3  demand + delivery at the Best Match head ({n} listings per lane)")
    print(f"{'LANE':26} {'SOLD/mo':>8} {'BEST':>6} {'SHIPd':>6} {'OURd':>5} "
          f"{'PROM':>5} {'ASP':>4} {'IMG':>4} {'US':>4}")
    out = {}
    for key in keys:
        kept = lanes[key]["kept"]
        head = [r for r in kept if r["seller"] != "wavebreak8"][:n]
        dets = []
        for r in head:
            d = detail(tok, r["itemId"])
            if d:
                d["title"] = r["title"]
                d["price"] = r["total"]
                dets.append(d)
            time.sleep(0.08)
        if not dets:
            print(f"{key:26} {'(no competitor rows)':>40}")
            continue
        vel = [d["sold"] / d["ageDays"] * 30 for d in dets
               if d["ageDays"] and d["sold"] is not None]
        ships = [d["shipDays"] for d in dets if d["shipDays"] is not None]
        ourship = ours.get(key)
        rec = {
            "medSoldPerMonth": round(st.median(vel), 2) if vel else 0.0,
            "bestSoldPerMonth": round(max(vel), 2) if vel else 0.0,
            "medShipDays": int(st.median(ships)) if ships else None,
            "promotedShare": round(sum(d["promoted"] for d in dets) / len(dets), 2),
            "medAspects": int(st.median([d["aspects"] for d in dets])),
            "medImages": int(st.median([d["images"] for d in dets])),
            "usShare": round(sum(d["country"] == "US" for d in dets) / len(dets), 2),
            "sample": len(dets),
            "top": sorted(
                ({"price": d["price"], "title": d["title"][:60],
                  "soldPerMonth": round(d["sold"] / d["ageDays"] * 30, 2)}
                 for d in dets if d["ageDays"] and d["sold"] is not None),
                key=lambda x: -x["soldPerMonth"])[:3],
        }
        out[key] = rec
        print(f"{key:26} {rec['medSoldPerMonth']:>8} {rec['bestSoldPerMonth']:>6} "
              f"{str(rec['medShipDays']):>6} {str(ourship):>5} {rec['promotedShare']:>5} "
              f"{rec['medAspects']:>4} {rec['medImages']:>4} {rec['usShare']:>4}")
    return out


def main():
    ap = argparse.ArgumentParser(description="Competitor census and daily-input profile")
    ap.add_argument("--lanes", nargs="*", default=list(LANES),
                    help="which of our kits to scout (default: all 16)")
    ap.add_argument("--top", type=int, default=12, help="how many sellers to profile")
    ap.add_argument("--sample", type=int, default=6,
                    help="item-detail calls per profiled seller (each is one API call)")
    ap.add_argument("--demand", type=int, default=0,
                    help="sample N Best Match listings per lane for sold velocity")
    ap.add_argument("--json", help="write the full result to this path")
    ap.add_argument("--no-jev", action="store_true",
                    help="skip the logged Jev second opinion on the title filter")
    args = ap.parse_args()

    tok = token()
    print(f"ENV {L.cfg('EBAY_ENV', 'production')}   competitor scout   "
          f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%d}")
    print("\nPHASE 1  lane scan (ACTIVE listings only: competition, never demand)")
    lanes, census = scan_lanes(tok, args.lanes, use_jev=not args.no_jev)

    ranked = sorted(census.items(),
                    key=lambda kv: (len(kv[1]["lanes"]), len(kv[1]["rows"])), reverse=True)
    print(f"\n  {len(census)} distinct sellers across {len(args.lanes)} lanes")

    print(f"\nPHASE 2  profile the top {args.top} by lane overlap "
          f"({args.sample} item-detail calls each)")
    profiles = []
    for name, c in ranked[:args.top]:
        rows = c["rows"][:args.sample]   # Best Match order as returned, NOT price-sorted
        dets = []
        for r in rows:
            d = detail(tok, r["itemId"])
            if d:
                d["title"] = r["title"]
                d["price"] = r["total"]
                dets.append(d)
            time.sleep(0.1)
        if not dets:
            continue
        cat_total, _ = search(tok, seller=name, cat="888", limit=1)
        ages = [d["ageDays"] for d in dets if d["ageDays"]]
        solds = [d["sold"] for d in dets if d["sold"] is not None]
        revs = [d["revision"] for d in dets]
        rates = [d["revision"] / d["ageDays"] * 30 for d in dets
                 if d["ageDays"] and d["revision"]]
        vel = [d["sold"] / d["ageDays"] * 30 for d in dets
               if d["ageDays"] and d["sold"] is not None]
        profiles.append({
            "seller": name, "lanes": sorted(c["lanes"]), "nLanes": len(c["lanes"]),
            "seenListings": len(c["rows"]), "catalogSportingGoods": cat_total,
            "fbPct": c["fbPct"], "fbScore": c["fbScore"], "country": c["country"],
            "medAgeDays": int(st.median(ages)) if ages else None,
            "medSold": st.median(solds) if solds else None,
            "medRevision": st.median(revs) if revs else None,
            "revPerMonth": round(st.median(rates), 2) if rates else 0.0,
            "soldPerMonth": round(st.median(vel), 2) if vel else 0.0,
            "promotedShare": round(sum(d["promoted"] for d in dets) / len(dets), 2),
            "medImages": int(st.median([d["images"] for d in dets])),
            "medAspects": int(st.median([d["aspects"] for d in dets])),
            "medShipDays": int(st.median([d["shipDays"] for d in dets if d["shipDays"] is not None]))
                           if any(d["shipDays"] is not None for d in dets) else None,
            "medPrice": round(st.median([d["price"] for d in dets]), 2),
            "sample": len(dets),
        })

    print(f"\n{'='*104}\nCOMPETITOR PROFILE  (med = median of the sampled listings)")
    print(f"{'SELLER':22} {'LANE':>4} {'CAT':>5} {'FB%':>6} {'FBs':>7} {'AGEd':>5} "
          f"{'SOLD':>5} {'/mo':>6} {'REV':>5} {'REV/mo':>7} {'PROM':>5} {'IMG':>4} {'ASP':>4} {'SHIPd':>6}")
    for p in profiles:
        print(f"{p['seller'][:22]:22} {p['nLanes']:>4} {str(p['catalogSportingGoods']):>5} "
              f"{p['fbPct']:>6} {p['fbScore']:>7} {str(p['medAgeDays']):>5} "
              f"{str(p['medSold']):>5} {p['soldPerMonth']:>6} {str(p['medRevision']):>5} "
              f"{p['revPerMonth']:>7} {p['promotedShare']:>5} {p['medImages']:>4} "
              f"{p['medAspects']:>4} {str(p['medShipDays']):>6}")

    print("\nLANE PRICE POSITION  (ours vs the filtered active market)")
    print(f"{'LANE':26} {'OURS':>8} {'MIN':>8} {'MED':>8} {'MAX':>8} {'xMED':>6} {'CHEAPER':>9}")
    for key in args.lanes:
        lz = lanes[key]
        if not lz["kept"]:
            print(f"{key:26} {'(nothing survived the filter)':>40}")
            continue
        ps = sorted(r["total"] for r in lz["kept"])
        med = st.median(ps)
        mine = lz["mine"]
        cheaper = sum(1 for p in ps if p < mine) if mine else 0
        print(f"{key:26} {mine:>8.2f} {ps[0]:>8.2f} {med:>8.2f} {ps[-1]:>8.2f} "
              f"{mine/med:>6.2f} {cheaper:>4}/{len(ps):<4}")

    demand = {}
    if args.demand:
        ourship = {}
        for key in args.lanes:
            row = [r for r in lanes[key]["kept"] if r["seller"] == "wavebreak8"]
            if row:
                d = detail(tok, row[0]["itemId"])
                if d:
                    ourship[key] = d["shipDays"]
        demand = lane_demand(tok, lanes, args.lanes, args.demand, ourship)

    if args.json:
        Path(args.json).write_text(json.dumps(
            {"generatedUtc": dt.datetime.now(dt.timezone.utc).isoformat(),
             "profiles": [dict(p, seller=p["seller"] if p["seller"] == "wavebreak8" else f"store {i}")
                          for i, p in enumerate(profiles, 1)],
             "demand": demand,
             "lanes": {k: {"total": v["total"], "fetched": v["fetched"],
                           "kept": len(v["kept"]), "dropped": v["dropped"],
                           "mine": v["mine"],
                           "prices": sorted(r["total"] for r in v["kept"]),
                           "sellers": len({r["seller"] for r in v["kept"]})}
                       for k, v in lanes.items()}}, indent=1), encoding="utf-8")
        print(f"\nwrote {args.json}")

    print(f"\n{'='*104}")
    print("ACTIVE-SIDE census. soldQuantity is CUMULATIVE OVER LISTING LIFE and eBay calls")
    print("it ESTIMATED, so divide by age and never price off it. revision count includes")
    print("non-human revises, so read it as an upper bound on manual edits.")


if __name__ == "__main__":
    main()
