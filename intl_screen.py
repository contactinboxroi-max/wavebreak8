#!/usr/bin/env python3
"""intl_screen.py - could the live singles sell to buyers OUTSIDE the US? Read-only.

Asked by the owner 2026-09-27 ("Let's investigate selling to buyers outside the US"). For each
live single it reads the SAME supplier option the US listing ships, freight to each country
through aliexpress.ds.freight.query, and works out the net at the listing's own price.

THE TAX MODEL IS THE US ONE WITH A DIFFERENT RATE, and that is the point. On a US order
AliExpress taxes the parcel by where it goes and eBay also collects the buyer's sales tax, so
the store pays the tax once to AliExpress while the buyer pays it to eBay
(charter.new_product_net). Abroad the same shape holds where BOTH marketplaces collect the
import tax on low-value parcels:
  GB  eBay collects UK VAT (20%) on parcels up to GBP 135 (ebay.co.uk help id 4650);
      AliExpress collects it too, as a marketplace, so the store pays it on its cost.
  AU  eBay collects GST (10%) on goods up to AUD 1,000 (ATO low value imported goods).
  DE  eBay collects EU VAT (19% in Germany) up to EUR 150 BUT only if the seller gives
      eBay's IOSS number to the carrier; otherwise "your buyers may have to pay VAT again on
      delivery" (ebay.co.uk help id 4650). An AliExpress parcel carries AliExpress's own
      declaration, so the store cannot do that. Printed for completeness, flagged BLOCKED.
  CA  eBay does NOT collect Canadian tax on goods from a seller outside Canada (ebay.ca tax
      pages); the buyer may be charged at the door. Modelled at 0% for the store, flagged.
Whether eBay's fee is charged on the VAT-inclusive amount abroad was NOT found on a fetched
page, so it is assumed (the worst case, as in the US). eBay's international fee for a buyer
outside the US is 1.65% of the sale (ebay.com help id 4822); whether it REPLACES or ADDS TO
the 1.30% this store already pays on US buyers is unknown, so it is ADDED (the worst case).

    python intl_screen.py            # every live single, GB CA AU DE
    python intl_screen.py --json     # also writes product data/intl_screen_<date>.json
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

import aliexpress_api as A
import charter

HERE = Path(__file__).parent
COUNTRIES = {"GB": 0.20, "CA": 0.0, "AU": 0.10, "DE": 0.19}
FLAGS = {"DE": "BLOCKED: eBay's IOSS number cannot go on an AliExpress parcel",
         "CA": "buyer may pay tax at the door; eBay does not collect it"}
EXTRA_INTL_FEE = 0.0165      # added on the tax-inclusive basis, worst case (see docstring)
AD = 0.02                    # only when a listing row has no promotedPct; each listing's own ad is used


def singles():
    """(key, price, supplier id, sku id or None, variant text) for every live single."""
    rows = {r["key"]: r for r in json.loads((HERE / "listings.json").read_text())["listings"]}
    out = []
    for p in sorted((HERE / "product data" / "kits").glob("*.json")):
        t = p.read_text(encoding="utf-8")
        d = json.loads(t)
        key = d.get("key")
        if key not in rows or not (d.get("components") or []):
            continue
        c = d["components"][0]
        pid = str(c.get("supplierItem") or "")
        if not pid.startswith("1005") or charter.frozen(key, "COPY"):
            continue   # the 16 kits are frozen and multi-part; this screen is for singles
        skus = sorted(set(re.findall(r"12000\d{12}", t)))
        out.append((key, float(rows[key]["tiers"][0]["price"]), pid,
                    skus[0] if len(skus) == 1 else None, str(c.get("variantPick") or ""),
                    float(rows[key].get("promotedPct", AD))))
    return out


def pick_sku(pid, pick, tok):
    """The option the US listing ships, by the record's own words. None when unsure."""
    p, err = A.product(pid, tok)
    if err:
        return None, f"product read failed: {err}"
    skus = p["skus"]
    if len(skus) == 1:
        return skus[0]["sku_id"], None
    want = pick.split("(")[0].split(":")[-1].strip().lower()
    want = re.sub(r"^option\s+", "", want)
    hits = [s for s in skus if any(want == str(v).strip().lower() for v in s["props"].values())]
    if len(hits) == 1:
        return hits[0]["sku_id"], None
    return None, f"cannot tell which option matches {pick!r}; not guessed"


def main():
    tok = A.token()
    today = date.today().isoformat()
    rows = []
    for key, price, pid, sku, pick, ad in singles():
        if not sku:
            sku, why = pick_sku(pid, pick, tok)
            if not sku:
                print(f"\n{key}: SKIPPED, {why}")
                continue
        prod, perr = A.product(pid, tok)
        us_cost = next((float(x["price"]) for x in (prod or {}).get("skus", [])
                        if str(x["sku_id"]) == str(sku)), None)
        print(f"\n{key}  ${price:.2f}  AE {pid} sku {sku}  item ${us_cost}")
        for cc in ["US"] + list(COUNTRIES):
            req = {"quantity": 1, "shipToCountry": cc, "productId": pid, "selectedSkuId": sku,
                   "language": "en_US", "currency": "USD", "locale": "en_US"}
            for _ in range(3):    # 506 DELIVERY_SERVICE_EXCEPTION is transient; 602 is a real no
                reply = A.call("aliexpress.ds.freight.query", {"queryDeliveryReq": json.dumps(req)},
                               session=tok)
                err = A.error_of(reply)
                if not (err and "506" in str(err)):
                    break
            opts = [] if err else [{k: o.get(k) for k in ("code", "free_shipping",
                                    "shipping_fee_cent", "min_delivery_days",
                                    "max_delivery_days")}
                                   for o in A.as_list(A.find(reply, "delivery_options"))]
            if err or not opts:
                print(f"  {cc}: no shipping ({err or 'no option'})")
                rows.append({"key": key, "country": cc, "ships": False, "why": str(err or "")})
                continue
            o = min(opts, key=lambda o: float(o["shipping_fee_cent"] or 0) if not o["free_shipping"] else 0.0)
            fee = 0.0 if o["free_shipping"] else float(o["shipping_fee_cent"] or 0)
            item = us_cost
            if item is None:
                print(f"  {cc}: item price unreadable")
                continue
            cost = item + fee
            if cc == "US":
                net = charter.new_product_net(price, cost, ad)
                print(f"  US: ship ${fee:.2f}, {o['min_delivery_days']}-{o['max_delivery_days']} days, "
                      f"cost ${cost:.2f}, net ${net:.2f} (highest US tax)")
                rows.append({"key": key, "country": cc, "ships": True, "fee": fee, "cost": cost, "ad": ad,
                             "days": [o["min_delivery_days"], o["max_delivery_days"]], "net": net})
                continue
            tax = COUNTRIES[cc]
            net = charter.new_product_net(price, cost, ad, tax=tax) - price * (1 + tax) * EXTRA_INTL_FEE
            flag = FLAGS.get(cc, "")
            print(f"  {cc}: ship ${fee:.2f}, {o['min_delivery_days']}-{o['max_delivery_days']} days, "
                  f"cost ${cost:.2f}, net ${net:.2f} at {tax:.0%} tax{'  ' + flag if flag else ''}")
            rows.append({"key": key, "country": cc, "ships": True, "fee": fee, "cost": cost, "ad": ad,
                         "days": [o["min_delivery_days"], o["max_delivery_days"]],
                         "tax": tax, "net": round(net, 2), "flag": flag})
    if "--json" in sys.argv:
        out = HERE / "product data" / f"intl_screen_{today}.json"
        out.write_text(json.dumps({"date": today, "ad": "each listing's promotedPct (listings.json)", "extraIntlFee": EXTRA_INTL_FEE,
                                   "rows": rows}, indent=1) + "\n")
        print(f"\nwrote {out.relative_to(HERE)}")


if __name__ == "__main__":
    main()
