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
  3. Profit from charter.new_product_net: the supplier's item + shipping (cost, before tax)
     and eBay's fees, for a buyer at the charter's buyer_tax_ceiling (the worst case), at the
     12% promoted rate, with no ad, and at the new-product ad; the no-tax best case beside it.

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
from lane_screen import CANDIDATES

HERE = Path(__file__).parent
PROMO = 0.12
AE_TOP = 3

# A real eBay title carried a gift-box emoji on 2026-09-26 and the whole run died on the way out
# (UnicodeEncodeError, cp1252 console) AFTER the lane reads were paid for. Titles are data, so
# they must never be able to kill a run.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, ValueError):
    pass


def orders(s):
    n = re.sub(r"[^\d]", "", str(s or ""))
    return int(n) if n else 0


def ae_search(tok, kw, must):
    # NO sortBy, ON PURPOSE. docs/lanes.md, 2026-09-24: "sortBy: orders,desc" outweighed the
    # keyword and returned the SAME handful of high-order items for four different leather-caddy
    # searches, so every "nothing on AliExpress" read through it was weaker than it looked. Sort
    # by orders HERE, after the keyword has done its job.
    r = A.call("aliexpress.ds.text.search", {"keyWord": kw, "local": "en_US", "countryCode": "US",
                                             "currency": "USD", "pageSize": "40", "pageIndex": "1"},
               session=tok)
    rows = A.as_list(A.find(r, "selection_search_product"))
    # A must entry is a word or a list of alternatives; a list crashed this on 2026-09-28 (truck
    # frame flusher, AC O-ring kit), the same shape the eBay filter already takes.
    groups = [[m] if isinstance(m, str) else m for m in must]
    keep = [p for p in rows if all(any(m in (p.get("title") or "").lower() for m in g) for g in groups)]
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
               cost=round(row["price"] + ship, 2))
    return row


def main():
    cands = json.loads(Path(sys.argv[1]).read_text())
    # The lowest ad a new card goes at (owner "go 12%", 2026-10-13: 12% where it nets the floor, else 2%).
    new_ad, new_floor = min(charter.limit("new_product_default_ad"), charter.limit("new_product_fallback_ad")), charter.limit("new_product_min_net_usd")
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
            if "cost" in r and typ:
                # Every net is the WORST case: a buyer at the charter's highest US tax.
                r["netAtTypical"] = round(charter.new_product_net(typ, r["cost"], PROMO), 2)
                r["marginAtTypical"] = round(100 * r["netAtTypical"] / typ, 1)
                r["netNoAd"] = round(charter.new_product_net(typ, r["cost"], 0.0), 2)
                # The owner's rule for new single products, from the charter: the floor (net) at the
                # proposed ad (2%), worst case. A pass here is a candidate, not a go.
                r["netAtNewAd"] = round(charter.new_product_net(typ, r["cost"], new_ad), 2)
                r["netAtNewAdNoTax"] = round(charter.new_product_net(typ, r["cost"], new_ad, tax=0), 2)
                # A one-per-buyer price is not the cost of the second order, so it cannot pass.
                r["clearsNewFloor"] = r["netAtNewAd"] >= new_floor and not r["onePerBuyer"]
                if top:
                    r["netAtTop"] = round(charter.new_product_net(top["price"], r["cost"], PROMO), 2)
            rows.append(r)
            if "cost" in r:
                promo = (f" ONE-PER-BUYER PROMO (limit {r['promoLimit']}), not the standing price"
                         if r["onePerBuyer"] else "")
                print(f"   AE {r['pid']} {r['orders']} orders | ${r['price']}{promo}+{r['ship']} = ${r['cost']} before tax "
                      f"from {r['shipFrom']} {r['days']}d stock {r['stock']} | net@usual "
                      f"{r.get('netAtTypical')} ({r.get('marginAtTypical')}%) no-ad {r.get('netNoAd')} "
                      f"@{new_ad:.0%}ad {r.get('netAtNewAd')} (no-tax buyer {r.get('netAtNewAdNoTax')}) "
                      f"(${new_floor:.2f} floor {'PASS' if r.get('clearsNewFloor') else 'FAIL'}) "
                      f"@top {r.get('netAtTop')} | {r['props']} | {r['title'][:60]}")
            else:
                print(f"   AE {r['pid']} {r['orders']} orders ERROR {r.get('error')} | {r['title'][:60]}")
        out.append(dict(cand=c, lane=lane, ae=rows))
    dst = Path(sys.argv[1]).with_name(Path(sys.argv[1]).stem.replace("candidates", "matches") + ".json")
    dst.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"\nwrote {dst}. Nets are the worst case, a buyer at the charter's buyer_tax_ceiling.")


if __name__ == "__main__":
    main()
