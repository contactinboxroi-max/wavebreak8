#!/usr/bin/env python3
"""winner_match.py - step 2 after demand_scan.py: for each hand-picked WINNER, is the lane real,
and can an AliExpress supplier match it at a profit? Read-only. Buys nothing, lists nothing.

PER CANDIDATE (from a JSON file of {key, q, must, must_not, ae_kw, ae_must}):
  1. eBay lane read of the product as it actually is (lane_deep.read_lane, n=20, keyword
     filter, no Jev): share of listings that sell, median SOLD price (the "usual price"), the
     top seller's price, ship-from country and delivery days.
  2. AliExpress text search (aliexpress.ds.text.search, sorted by orders), titles filtered by
     ae_must, then the top AE_TOP by orders read through aliexpress.ds.product.get and
     aliexpress.ds.freight.query for the CHEAPEST variant, to a US address. Every shipping
     cost is read for THAT product and variant, never borrowed from another.
  3. Profit: net = price x (1 - fvfPct - 12% promoted) - fvfFixed - landed, fees from
     list.fees_model(). Also printed with no promotion.

WHAT IT CANNOT SEE: whether the cheapest variant is the one the lane sells (pack count, size),
photos and quality. So every row it prints is a CANDIDATE that a person still checks, variant
by variant. A one-per-buyer promo price IS seen since 2026-09-24 (aliexpress_api.one_per_buyer):
the row is marked and cannot pass the floor. A new-shopper price shown only on the signed-out
page is a different thing and is still not seen.

    python winner_match.py "product data/winner_candidates_2026-09-24.json"
"""
import json
import re
import sys
from pathlib import Path

import aliexpress_api as A
import competitor_scout as CS
import lane_deep as LD
import charter
import list as L
from lane_screen import CANDIDATES

HERE = Path(__file__).parent
PROMO = 0.12
# US buyer-state sales tax AliExpress adds at checkout as "Additional charges". The live kits all
# carry ~7.5%; the 2026-09-24 organizer carts read 7.06% and 7.13% (Florida ship-to). Left out
# before 2026-09-24, so every landed cost this script printed that day was ~7% low.
SALES_TAX = 0.075
AE_TOP = 3


def orders(s):
    n = re.sub(r"[^\d]", "", str(s or ""))
    return int(n) if n else 0


def net(price, landed, fvf, fixed, promo=PROMO):
    return round(price * (1 - fvf - promo) - fixed - landed, 2)


def ae_search(tok, kw, must):
    r = A.call("aliexpress.ds.text.search", {"keyWord": kw, "local": "en_US", "countryCode": "US",
                                             "currency": "USD", "pageSize": "40", "pageIndex": "1",
                                             "sortBy": "orders,desc"}, session=tok)
    rows = A.as_list(A.find(r, "selection_search_product"))
    keep = [p for p in rows if all(m in (p.get("title") or "").lower() for m in must)]
    return sorted(keep, key=lambda p: -orders(p.get("orders")))


def ae_cost(tok, p):
    """Cheapest variant, then freight for it. Returns a row dict."""
    pid = p["itemId"]
    prod, err = A.product(pid, tok)
    row = dict(pid=pid, title=(p.get("title") or "")[:90], orders=p.get("orders"),
               rating=p.get("evaluateRate"), searchPrice=p.get("targetSalePrice"))
    if err or not prod["skus"]:
        row["error"] = err or "no variants"
        return row
    skus = [s for s in prod["skus"] if s["price"] and (s["stock"] or 0) > 0]
    if not skus:
        row["error"] = "no variant in stock"
        return row
    us = [s for s in skus if s["ships_from"] and "united states" in str(s["ships_from"]).lower()]
    s = min(skus, key=lambda s: float(s["price"]))
    opts, ferr = A.freight(pid, s["sku_id"], tok)
    row.update(variants=len(prod["skus"]), usVariants=len(us), sku=s["sku_id"], props=s["props"],
               price=float(s["price"]), listPrice=s["list_price"], stock=s["stock"],
               promoLimit=s["promo_limit"], onePerBuyer=A.one_per_buyer(s))
    if ferr or not opts:
        row["error"] = f"freight: {ferr or 'no option'}"
        return row
    best = min(opts, key=lambda o: 0 if o.get("free_shipping") else float(o.get("shipping_fee_cent") or 1e9))
    ship = 0.0 if best.get("free_shipping") else float(best.get("shipping_fee_cent") or 0)
    row.update(ship=ship, shipFrom=best.get("ship_from_country"),
               days=f"{best.get('min_delivery_days')}-{best.get('max_delivery_days')}",
               landed=round((row["price"] + ship) * (1 + SALES_TAX), 2))
    return row


def main():
    cands = json.loads(Path(sys.argv[1]).read_text())
    fvf, fixed = L.fees_model()
    new_ad, new_floor = charter.limit("new_product_default_ad"), charter.limit("new_product_min_net_usd")
    etok, atok = CS.token(), A.token()
    out = []
    for c in cands:
        CANDIDATES[c["key"]] = {"q": c["q"], "cat": c.get("cat"), "must": [[g] if isinstance(g, str) else g for g in c["must"]],
                                "must_not": c.get("must_not", [])}
        lane = LD.read_lane(etok, c["key"], c.get("n", 20), use_jev=False)
        typ = lane["medPriceSelling"]
        top = lane["top"][0] if lane["top"] else None
        print(f"\n=== {c['key']}: {lane['active']} active, {lane['soldShare']}% of {lane['sampled']} sell, "
              f"{lane['unitsPerMoTotal']}/mo in sample, usual (median sold) ${typ}, "
              f"sellers ship in {lane['medShipDaysSelling']}d, {lane['nonUSSelling']} non-US sellers")
        for t in lane["top"][:3]:
            print(f"   top {t['perMo']:5}/mo ${t['price']:6.2f} {t['country']} {t['shipDays']}d "
                  f"{t['images']}img {t['brand'] or '-'} | {t['title']}")
        rows = []
        for p in ae_search(atok, c["ae_kw"], c["ae_must"])[:AE_TOP]:
            r = ae_cost(atok, p)
            if "landed" in r and typ:
                r["netAtTypical"] = net(typ, r["landed"], fvf, fixed)
                r["marginAtTypical"] = round(100 * r["netAtTypical"] / typ, 1)
                r["netNoAd"] = net(typ, r["landed"], fvf, fixed, 0.0)
                # The owner's rule for new single products, from the charter: $1.00 net at the
                # proposed ad (2%). A pass here is a candidate, not a go.
                r["netAtNewAd"] = net(typ, r["landed"], fvf, fixed, new_ad)
                # A one-per-buyer price is not the cost of the second order, so it cannot pass.
                r["clearsNewFloor"] = r["netAtNewAd"] >= new_floor and not r["onePerBuyer"]
                if top:
                    r["netAtTop"] = net(top["price"], r["landed"], fvf, fixed)
            rows.append(r)
            if "landed" in r:
                promo = (f" ONE-PER-BUYER PROMO (limit {r['promoLimit']}), not the standing price"
                         if r["onePerBuyer"] else "")
                print(f"   AE {r['pid']} {r['orders']} orders | ${r['price']}{promo}+{r['ship']} = ${r['landed']} "
                      f"from {r['shipFrom']} {r['days']}d stock {r['stock']} | net@usual "
                      f"{r.get('netAtTypical')} ({r.get('marginAtTypical')}%) no-ad {r.get('netNoAd')} "
                      f"@{new_ad:.0%}ad {r.get('netAtNewAd')} "
                      f"(${new_floor:.2f} floor {'PASS' if r.get('clearsNewFloor') else 'FAIL'}) "
                      f"@top {r.get('netAtTop')} | {r['props']} | {r['title'][:60]}")
            else:
                print(f"   AE {r['pid']} {r['orders']} orders ERROR {r.get('error')} | {r['title'][:60]}")
        out.append(dict(cand=c, lane=lane, ae=rows))
    dst = Path(sys.argv[1]).with_name(Path(sys.argv[1]).stem.replace("candidates", "matches") + ".json")
    dst.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"\nwrote {dst}. API prices are candidate costs; the signed-in cart is authority.")


if __name__ == "__main__":
    main()
