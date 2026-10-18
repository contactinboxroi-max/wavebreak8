#!/usr/bin/env python3
"""demand_scan.py - DEMAND FIRST: which single listings are selling well on eBay right now. Read-only.

Every earlier screen (lane_screen, wide_screen, cj_screen, shortlist) started from a list of
product TYPES we chose, then asked whether eBay buys them. This one starts from eBay: it reads
the Best-Match head of ~75 broad categories (Best Match already weights sales history) and
reads each listing's estimatedSoldQuantity and age, so the winners surface without us naming
them first. What comes out is a list of listings that sell, with the winning seller's price,
ship-from country, delivery days, image count and brand. The supplier match is a later step.

LIMITS, stated up front:
  - estimatedSoldQuantity is eBay's estimate; units/month = sold x 30 / listing age in days,
    so an old listing that sold in a burst reads as steady.
  - Multi-variation listings (item groups) return no detail from getItem, so they are SKIPPED
    and counted. Many real winners are multi-variation; this scan cannot see them.
  - Best Match flatters the head. This is a sample of what sells, not a census.

    python demand_scan.py                  # every category, 25 listings each
    python demand_scan.py --per-cat 10 20635 20742
    python demand_scan.py --new            # NEW_CATS: run once scout.py says its list is used up
    python demand_scan.py --anywhere ...   # sellers in every country (before 2026-10-03, the default)
    python demand_scan.py --gifts --out x.json  # GIFT_QS: search words instead of categories
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import datetime as dt
import json
from pathlib import Path

import competitor_scout as CS
import lane_deep as LD

HERE = Path(__file__).parent
# Since 2026-10-03 (owner "yes"): only sellers shipping from China or Hong Kong. Their products
# passed 2 of 48 (4.2%) against 6 of 509 (1.2%) for US sellers delivering in under 10 days: the
# fast sellers mostly buy cheaper than one AliExpress order costs. --anywhere reads every country.
LOCATIONS = ("CN", "HK")
LO, HI = 12.0, 80.0   # price band worth reading: under $12 cannot absorb shipping, over $80 is rarely generic

CATS = {
    "20635": "kitchen tools", "20652": "kitchen storage", "20687": "bar tools", "20696": "drinkware",
    "177009": "baking accs", "259321": "bakeware", "43502": "home organization",
    "259338": "cleaning tools", "259345": "household supplies", "20620": "laundry",
    "10033": "home decor", "26677": "bath", "20697": "lamps", "170090": "holiday decor",
    "63514": "window treatments", "16086": "party supply", "159907": "home improvement",
    "20498": "garden decor", "29521": "watering", "42154": "outdoor lighting", "75578": "bird & wildlife",
    "149242": "outdoor cooking", "181033": "garden hand tools", "179308": "plant care",
    "177017": "garden structures", "20742": "dog", "20737": "cat", "20754": "fish & aquarium",
    "3244": "hand tools", "29523": "measuring tools", "130140": "tool storage",
    "260176": "power tool accs", "34998": "auto tools & supplies", "6028": "car parts & accs",
    "262266": "vehicle safety & security", "3270": "vehicle electronics", "15052": "portable audio",
    "48446": "batteries & power", "185067": "smart home & surveillance", "3676": "keyboards & mice",
    "31530": "laptop & desktop accs", "176970": "tablet accs", "182094": "computer cables",
    "35190": "phone mounts", "123417": "phone chargers", "166030": "phone armbands",
    "182064": "smartwatch accs", "1492": "fishing", "7294": "cycling", "15273": "fitness",
    "16034": "camping", "36259": "winter sports", "159043": "outdoor sports", "7301": "hunting",
    "1513": "golf", "177890": "tactical", "179767": "boxing & mma", "36447": "massage",
    "47945": "nail care", "11854": "hair care", "25298": "office", "46534": "janitorial",
    "11874": "restaurant", "28102": "craft supplies", "160737": "sewing", "11783": "art supplies",
    "52357": "men's bags", "52373": "key chains", "45220": "hair accessories",
    "163570": "handbag accs", "2996": "wallets", "15200": "camera accs", "30090": "tripods",
    "180008": "music accs", "54968": "video game accs",
}
# Not in CATS, and all under the departments where the first 14 passes clustered: car, home, and
# nail and beauty (owner yes, 2026-09-29). Read with --new once scout.py's list is used up. IDs and
# names from eBay's Taxonomy API that day (the car ones from the Motors tree, 100).
NEW_CATS = {
    "262202": "car storage & organizers", "262199": "car seats & accs", "180120": "steering wheel covers",
    "262204": "car sun shades", "262195": "car interior safety", "9887": "car interior other",
    "14769": "car exterior other", "262198": "car power outlets", "179448": "car care & detailing",
    "179442": "auto safety kits", "179443": "auto tool storage", "43998": "auto tools other",
    "180136": "vehicle safety", "60207": "car electronics accs",
    "43503": "closet organizers", "36024": "hooks & hangers", "43506": "shoe organizers",
    "43504": "storage bags", "122772": "drawer liners", "159897": "storage boxes",
    "159898": "storage bins & baskets", "20621": "home organization other", "116743": "clothes hangers",
    "36025": "sculptures & figurines", "31587": "plaques & signs", "262984": "decorative accs",
    "10034": "home decor other", "259341": "mop & broom accs", "259344": "cleaning brushes",
    "112579": "squeegees & window", "108412": "hand brushes & dust pans", "29509": "cleaning cloths",
    "129609": "sponges & scourers", "161648": "dusters", "260133": "mops, brooms & scrubbers",
    "43516": "laundry bags", "122847": "clothespins", "170626": "lint removers", "259340": "laundry balls",
    "20622": "clothes drying racks", "20624": "laundry other", "260590": "bathroom accs",
    "260560": "shower & tub accs", "20646": "spice jars & racks", "46283": "kitchen racks & holders",
    "20643": "paper towel holders", "11703": "kitchen storage other", "116005": "knife sharpeners",
    "20641": "peelers & slicers", "178053": "choppers", "134727": "graters & zesters",
    "122939": "garlic presses", "20651": "kitchen gadgets other", "46285": "stove burner covers",
    "260764": "nail art", "260772": "nail care tools", "107965": "nail storage", "11855": "brushes & combs",
}
ALL_CATS = {**CATS, **NEW_CATS}
# Search words read like a category (owner "yes smarter supply", 2026-10-18). A "q:<words>" argument
# carries that label as its "cat", so scout.cat_scores can score it by its own passes. Last year's
# Christmas sellers: 6 of their 10 passes came from gift words, and all 10 were listings still live,
# which this search reads from the cloud without Terapeak (511 of that file's 906 had ended).
GIFT_QS = ("mens bracelet gift", "womens bracelet gift", "secret santa gifts", "white elephant gifts",
           "gag gifts", "gifts for dad", "gifts for mom", "gifts for teens", "stocking stuffers for men",
           "stocking stuffers for women", "christmas jewelry", "novelty socks")


def label(cat):
    return cat[2:] if cat.startswith("q:") else ALL_CATS[cat]


def scan(tok, cat, per_cat, where=LOCATIONS):
    total, rows, seen = 0, [], set()
    for loc in where:
        q = cat.startswith("q:")
        n, got = CS.search(tok, q=cat[2:] if q else None, cat=None if q else cat, limit=100, location=loc)
        total += n or 0
        rows += [r for r in got if r["legacyId"] not in seen and not seen.add(r["legacyId"])]
    band = [r for r in rows if LO <= r["price"] <= HI]
    out, groups = [], 0
    for r in band[:per_cat]:
        d = LD.detail(tok, r["itemId"])
        if d in (None, "SKIPPED") or not d.get("price"):
            groups += 1          # item groups (multi-variation) and unreadable rows land here
            continue
        per_mo = round(d["sold"] * 30.0 / d["ageDays"], 1) if d["sold"] and d["ageDays"] else 0.0
        out.append(dict(cat=cat, catName=label(cat), itemId=r["legacyId"], title=r["title"],
                        price=d["price"], shipCost=round(r["total"] - r["price"], 2),
                        fbScore=r["fbScore"], fbPct=r["fbPct"],
                        country=d["country"], shipDays=d["shipDays"], brand=d["brand"],
                        branded=d["brand"].lower() not in LD.NO_BRAND, sold=d["sold"] or 0,
                        ageDays=d["ageDays"], perMo=per_mo, images=d["images"],
                        returns=d["returns"], promoted=d["promoted"]))
    return dict(cat=cat, name=label(cat), active=total, head=len(rows), inBand=len(band),
                read=len(out), skipped=groups, rows=out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cats", nargs="*")
    ap.add_argument("--per-cat", type=int, default=25)
    ap.add_argument("--new", action="store_true", help="read NEW_CATS instead of CATS")
    ap.add_argument("--anywhere", action="store_true", help="sellers in every country, not LOCATIONS")
    ap.add_argument("--gifts", action="store_true", help="read GIFT_QS as q: sources")
    ap.add_argument("--out", help="save here instead of the dated demand_scan file scout.py reads")
    a = ap.parse_args()
    tok = CS.token()
    def one(c):
        r = scan(tok, c, a.per_cat, (None,) if a.anywhere else LOCATIONS)
        best = max((x["perMo"] for x in r["rows"]), default=0)
        print(f"{c:>7} {r['name']:26} read {r['read']:2} skipped {r['skipped']:2}  best {best}/mo", flush=True)
        return r
    with ThreadPoolExecutor(6) as pool:      # 6 categories at once
        res = list(pool.map(one, a.cats + [f"q:{q}" for q in GIFT_QS] * a.gifts
                            or list(NEW_CATS if a.new else CATS)))
    stamp = dt.date.today().isoformat()
    # A second scan the same day gets its own file (2026-10-03a, b, ...): one name per day
    # overwrote the morning's scan on 2026-10-03, about 1,000 eBay reads lost.
    out = Path(a.out) if a.out else next(p for s in [""] + list("abcdefghijklmnopqrstuvwxyz")
               for p in [HERE / "product data" / f"demand_scan_{stamp}{s}.json"] if not p.exists())
    out.write_text(json.dumps(res, indent=1), encoding="utf-8")
    wins = sorted((x for r in res for x in r["rows"]), key=lambda x: -x["perMo"])
    print(f"\nTOP 60 by units/month (of {sum(r['read'] for r in res)} read), saved {out.name}")
    for x in wins[:60]:
        print(f"{x['perMo']:7}/mo ${x['price']:6.2f} {x['country']:2} {str(x['shipDays']):>3}d "
              f"{(x['brand'] or '-')[:12]:12} {x['catName'][:14]:14} {x['title'][:70]}")


if __name__ == "__main__":
    main()
