#!/usr/bin/env python3
"""order_prep.py - resolve a buyer's UNSHIPPED eBay order into an AliExpress
"prep plan": per line item, which supplier item(s) to order and which exact
variant to pick, plus the buyer ship-to address to fill at AliExpress checkout.

READ-ONLY. Talks to eBay Trading GetOrders only. Writes nothing, orders nothing.
The browser step (add-to-cart + fill address, STOP before pay) is done live by
Claude via Chrome MCP using this plan.

    python order_prep.py <x>          # x = eBay username OR buyer name (substring, ci)
    python order_prep.py <x> --all    # include already-shipped orders too
    python order_prep.py <x> --json   # also emit machine-readable plan JSON
    python order_prep.py <x> --cart=19.80   # once the cart is built: that order's exact profit,
                                            # recorded in product data/order_actuals.jsonl
    python order_prep.py --selftest

Flow: you say "get x's order ready to ship" -> run this -> Claude drives AliExpress.
"""
import json
import re
import sys
import textwrap
from pathlib import Path

import list as L
import active_listings as A

FULFILLMENT = Path(__file__).with_name("fulfillment.json")
LISTINGS = Path(__file__).with_name("listings.json")

KIDS_COLOR_CODE = {"green": "G", "yellow": "YY", "red": "R", "blue": "L"}


def g1(pat, s, flags=re.S):
    m = re.search(pat, s, flags)
    return m.group(1) if m else ""


def tagval(name, s):
    return g1(f"<{name}>(.*?)</{name}>", s)


def get_orders(days=30, status="All"):
    xml = A.trading("GetOrders", L.mint_access_token(),
                    f"<NumberOfDays>{days}</NumberOfDays><OrderStatus>{status}</OrderStatus>")
    return re.findall(r"<Order>(.*?)</Order>", xml, re.S)


def parse_order(o):
    ab = g1(r"<ShippingAddress>(.*?)</ShippingAddress>", o)
    ship = {f: tagval(f, ab) for f in
            ("Name", "Street1", "Street2", "CityName", "StateOrProvince",
             "PostalCode", "CountryName", "Phone")}
    lines = []
    for tr in re.findall(r"<Transaction>(.*?)</Transaction>", o, re.S):
        var = {}
        vs = g1(r"<VariationSpecifics>(.*?)</VariationSpecifics>", tr)
        for nv in re.findall(r"<NameValueList>(.*?)</NameValueList>", vs, re.S):
            var[tagval("Name", nv)] = tagval("Value", nv)
        lines.append({
            "itemId": tagval("ItemID", tr),
            "sku": tagval("SKU", tr),
            "title": tagval("Title", tr),
            "qty": int(tagval("QuantityPurchased", tr) or "1"),
            "color": var.get("Color", ""),
            "packageOption": var.get("Package Option", ""),
            # Keep EVERY variation axis, lowercased. Pulling out only Color and
            # Package Option threw away Capacity, which is the whole axis on
            # beach-dry-set-v4, so the order looked variation-less downstream.
            "variation": {k.lower(): v for k, v in var.items()},
            "shipped": bool(tagval("ShippedTime", tr)),
            # What THIS buyer paid, for the cart-time profit check (--cart). The tax is the
            # sales tax eBay collected, read off the order, never assumed.
            # Both tags carry currencyID="USD", so tagval() (exact tag) reads them as empty.
            "price": float(g1(r"<TransactionPrice[^>]*>(.*?)</TransactionPrice>", tr) or 0),
            "tax": float(g1(r"<TotalTaxAmount[^>]*>(.*?)</TotalTaxAmount>",
                            g1(r"<eBayCollectAndRemitTaxes>(.*?)</eBayCollectAndRemitTaxes>", tr)) or 0),
        })
    return {
        "orderId": tagval("OrderID", o),
        "buyer": tagval("BuyerUserID", o),
        "ship": ship,
        "lines": lines,
    }


def pick_tier(product, line):
    tiers = product["tiers"]
    if len(tiers) == 1:
        return tiers[0]

    # PACKAGE OPTION, matched against the tier label instead of a hardcoded vocabulary.
    # The previous version tested for the literal string "mask only" in BOTH the option and the
    # label, but the live value of that variation is "Mask + Mount Only", so the Mask tier of the
    # store's ONLY listing with real organic traffic (pro-dive, Best Match #2 of 266) resolved to
    # None: an order for it could not be turned into components at all, and it failed as a printed
    # warning rather than as an error. Measured 2026-09-17 by order_path_audit.py, which now walks
    # every listing x every live variation and is the standing check for this.
    # Containment is the whole test because the label declares the option it serves (see
    # pro-dive's two tiers in fulfillment.json). A future rename then surfaces as an audit
    # failure rather than as a silent None.
    opt = (line["packageOption"] or "").strip().lower()
    if opt:
        for t in tiers:
            if opt in t["tier"].lower():
                return t

    # SKU fallback. This was promised by a comment here and never implemented,
    # so it silently returned None for any multi-tier listing whose axis is not
    # "Package Option". beach-dry-set-v4 (Capacity 6L/12L/24L, live 2026-08-02)
    # is exactly that shape: it postdates the Package-Option matching above, and
    # an order for it could not be resolved to a bag size at all.
    # fulfillment.json writes the SKU into each tier label ("... SKU KIT-beach4-24l"),
    # and the eBay transaction carries the SKU, so match on that.
    # Longest-first, otherwise "KIT-beach4-6l" could match inside another label.
    sku = (line.get("sku") or "").strip().lower()
    if sku:
        for t in sorted(tiers, key=lambda t: -len(t["tier"])):
            if sku in t["tier"].lower():
                return t

    # Last resort: a single variation axis whose value appears in the tier label
    # (Capacity "24L" -> the tier that says 24L). Only trusted when it matches
    # exactly one tier, since a loose substring across tiers is a guess, and
    # guessing the wrong size ships the wrong product.
    for axis in ("capacity", "size", "color"):
        val = (line.get("variation") or {}).get(axis, "").strip().lower()
        if not val:
            continue
        hits = [t for t in tiers if val in t["tier"].lower()]
        if len(hits) == 1:
            return hits[0]
    return None


def resolve_variant(note, color):
    n = note.lower()
    if "set mount" in n and color:
        return f"{color} Set Mount"
    if "mask mount" in n and color:
        return f"{color} Mask Mount"
    if "color code" in n and color:
        code = KIDS_COLOR_CODE.get(color.lower(), "?")
        return f"{color} (code {code})"
    # fixed-variant components (anti-fog 20ml, mesh Black, mouthpiece BLUE, keeper)
    return note or "(default variant)"


# Listings KNOWINGLY left live without a supplier map. The generic "no fulfillment
# map" warning below is too quiet for these: the owner deliberately accepted the
# risk (docs/strategy.md, decision B 2026-07-29), so if an order actually lands the
# prep run must hand over the contingency plan instead of just a shrug.
KNOWN_UNSOURCEABLE = {
    "156815585795": (
        "USB Neck Fan. CORRECTED 2026-09-22: the supplier 3256811604169448 is NOT dead, and it "
        "is NOT expensive. Both the canonical id and its legacy 1005 form serve the same live "
        "page (real title, 130 reviews, 2,000+ sold), so the 2026-07-29 'DEAD' verdict no "
        "longer holds, and the $19.03 that replaced it was a LOGGED-OUT read of the "
        "STRUCK-THROUGH 'was' price. Signed in it reads $7.13, and with ~$1.99 flat ship (free "
        "ship needs $10) that is ~$9.12 landed before tax, against a $15.99 price whose net "
        "BEFORE goods is $13.11. That is roughly $4 net, NOT a $6-8 loss. WHAT IS STILL "
        "MISSING IS A FULFILLMENT MAP, and the blocker to writing one is the VARIANT: the "
        "supplier's options are OPAQUE NUMERIC CODES (1,2,3,4,5, plus '3000mAh') while our "
        "listing photos show a WHITE fan, so which code is the white unit is UNRESOLVED. "
        "Settle it by swatch before buying anything. "
        "CONTINGENCY IF AN ORDER LANDS FIRST: buy the closest VISUALLY matching "
        "neckband fan and SHIP IT. Listing photos are scraped images of that exact unit, "
        "so a substitute risks an INAD case, and an INAD is worse than the loss. Take the "
        "loss over a seller-cancel: a cancel is a defect, and both lifetime negatives on "
        "this account were FULFILMENT failures. Message the buyer first if the unit "
        "differs visibly. Do NOT let it sit past the 2-day handling time."
    ),
}


ACTUALS = Path(__file__).parent / "product data" / "order_actuals.jsonl"


def order_money(order, cart, ad_pct):
    """The exact result of ONE order once its AliExpress cart total is on screen.

    Every input is read, none assumed: price and the buyer's tax from the eBay order, fee rates
    from listings.json (list.fees_basis, checked against payouts by verify.py), the cart total
    from AliExpress. eBay charges its fee and any ad fee on price plus the buyer's tax. Whether
    the ad fee applies is only known later (it needs an ad click), so both results are shown.
    """
    fvf, intl, small, fixed, small_max = L.fees_basis()
    price = round(sum(l["price"] * l["qty"] for l in order["lines"]), 2)
    tax = round(sum(l["tax"] for l in order["lines"]), 2)
    basis = price + tax
    fees = round((fvf + intl) * basis + (small if basis <= small_max else fixed), 2)
    ad_fee = round(ad_pct * basis, 2)
    return dict(orderId=order["orderId"], itemIds=sorted({l["itemId"] for l in order["lines"]}),
                price=price, tax=tax, taxRate=round(tax / price, 4) if price else None,
                cart=round(float(cart), 2), ebayFees=fees, adFeeIfAd=ad_fee,
                netNoAd=round(price - fees - float(cart), 2),
                netWithAd=round(price - fees - ad_fee - float(cart), 2))


def show_money(m):
    print(f"MONEY  sale ${m['price']:.2f}, buyer's tax ${m['tax']:.2f} ({(m['taxRate'] or 0):.2%}), "
          f"eBay fees ${m['ebayFees']:.2f}, cart ${m['cart']:.2f}")
    print(f"       nets ${m['netWithAd']:.2f} if the sale came from an ad "
          f"(ad fee ${m['adFeeIfAd']:.2f}), ${m['netNoAd']:.2f} if not")
    if m["netWithAd"] < 0:
        print("  !! THIS SALE LOSES MONEY. Ship it anyway: a seller cancel is a defect, and on-time\n"
              "     delivery and standing come first in the charter. Tell the owner, and reprice the\n"
              "     listing before the next sale.")


def selftest():
    ok = True

    def want(label, cond):
        nonlocal ok
        print(f"  {label} {'OK' if cond else 'FAIL'}")
        ok = ok and bool(cond)

    # The store's 2026-07-04 order: $29.99, $2.10 tax. eBay charged $5.18 in fees (Sell Finances).
    # Parsed from the tag shapes GetOrders really returns (currencyID attributes).
    order = parse_order(
        '<OrderID>t</OrderID><Transaction><ItemID>1</ItemID><QuantityPurchased>1</QuantityPurchased>'
        '<TransactionPrice currencyID="USD">29.99</TransactionPrice><eBayCollectAndRemitTaxes>'
        '<TotalTaxAmount currencyID="USD">2.1</TotalTaxAmount><TaxDetails><Imposition>SalesTax'
        '</Imposition><TaxAmount currencyID="USD">2.1</TaxAmount></TaxDetails>'
        '</eBayCollectAndRemitTaxes></Transaction>')
    want("price and tax are read off the order's own tags",
         [(l["price"], l["tax"]) for l in order["lines"]] == [(29.99, 2.1)])
    m = order_money(order, 19.80, 0.12)
    want("the fee math reproduces what eBay charged on a real order ($5.18)", m["ebayFees"] == 5.18)
    want("the ad fee is charged on price plus tax", m["adFeeIfAd"] == round(0.12 * 32.09, 2))
    want("a $30 cart on that order reads as a loss", order_money(order, 30.00, 0.12)["netWithAd"] < 0)
    small = {"orderId": "s", "lines": [{"itemId": "2", "price": 7.99, "qty": 1, "tax": 0.56}]}
    want("an order at or under $10 with tax pays the $0.30 fee",
         order_money(small, 4.83, 0.02)["ebayFees"] == round(0.149 * 8.55 + 0.30, 2))
    return ok


def build_plan(order, fjson):
    prods = {p["itemId"]: p for p in fjson["products"] if p.get("itemId")}
    plan_lines = []
    for ln in order["lines"]:
        prod = prods.get(ln["itemId"])
        comps = []
        tier_label = ""
        if not prod:
            known = KNOWN_UNSOURCEABLE.get(ln["itemId"])
            if known:
                comps.append({"warn": f"UNSOURCEABLE BY DESIGN, itemId {ln['itemId']}. {known}"})
            else:
                comps.append({"warn": f"no fulfillment map for itemId {ln['itemId']} "
                                      f"(title {ln['title'][:40]!r})"})
        else:
            tier = pick_tier(prod, ln)
            if not tier:
                comps.append({"warn": f"could not pick tier for Package Option "
                                      f"{ln['packageOption']!r} in {prod['title'][:30]!r}"})
            else:
                tier_label = tier["tier"]
                for c in tier["components"]:
                    comps.append({
                        "name": c["name"],
                        "supplierUrl": c["supplierUrl"],
                        "variant": resolve_variant(c.get("note", ""), ln["color"]),
                        "cost": c.get("cost"),
                        "qty": ln["qty"],
                        # CARRIED THROUGH SO IT CAN BE PRINTED. Without this the note was a
                        # field no code read, so a component flagged DEAD in fulfillment.json
                        # (measured 2026-09-21 on the Cruise RFID wallet and the Adventure
                        # IPX8 pouch) reached the operator as a normal-looking order line and
                        # only failed at the cart. A flag nobody sees is prose.
                        "note": c.get("note", ""),
                    })
        plan_lines.append({"line": ln, "tier": tier_label, "components": comps})
    return plan_lines


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = [a for a in sys.argv[1:] if a.startswith("--")]
    if "--selftest" in flags:
        sys.exit(0 if selftest() else 1)
    cart = next((f.split("=", 1)[1] for f in flags if f.startswith("--cart=")), None)
    if not args:
        sys.exit("usage: python order_prep.py <buyer-username-or-name> [--all] [--json]")
    x = args[0].lower()
    include_shipped = "--all" in flags
    want_json = "--json" in flags

    fjson = json.loads(FULFILLMENT.read_text(encoding="utf-8"))
    orders = [parse_order(o) for o in get_orders()]

    hits = []
    for o in orders:
        if x in o["buyer"].lower() or x in (o["ship"]["Name"] or "").lower():
            unshipped = [l for l in o["lines"] if not l["shipped"]]
            if include_shipped or unshipped:
                hits.append(o)

    if not hits:
        print(f"No {'matching' if include_shipped else 'UNSHIPPED'} order for {args[0]!r}. "
              f"(Try --all to include shipped.)")
        return
    if cart is not None and len(hits) != 1:
        sys.exit(f"--cart needs exactly one order; {len(hits)} match {args[0]!r}. Narrow the name.")

    for o in hits:
        s = o["ship"]
        print("=" * 64)
        print(f"ORDER {o['orderId']}   buyer {o['buyer']}")
        print("SHIP-TO (dropship -> fill at AliExpress checkout):")
        print(f"  {s['Name']}")
        print(f"  {s['Street1']}" + (f"  {s['Street2']}" if s['Street2'] else ""))
        print(f"  {s['CityName']}, {s['StateOrProvince']} {s['PostalCode']}")
        print(f"  {s['CountryName']}   ph {s['Phone']}")
        print("PREP PLAN:")
        plan = build_plan(o, fjson)
        for pl in plan:
            ln = pl["line"]
            flag = "SHIPPED" if ln["shipped"] else "unshipped"
            print(f"\n  Line: {ln['title'][:50]}  [{flag}]")
            print(f"    variation: Color={ln['color'] or '-'}  "
                  f"Package={ln['packageOption'] or '-'}  qty={ln['qty']}  sku={ln['sku'] or '-'}")
            print(f"    tier: {pl['tier'] or '(unresolved)'}")
            for c in pl["components"]:
                if "warn" in c:
                    print(f"    !! {c['warn']}")
                else:
                    print(f"    order: {c['name']}")
                    print(f"           {c['supplierUrl']}")
                    print(f"           PICK: {c['variant']}   x{c['qty']}   (~${c['cost']} landed)")
                    if c.get("note"):
                        print(textwrap.fill(c["note"], width=88,
                                            initial_indent="           note: ",
                                            subsequent_indent="                 "))
        if want_json:
            print("\n  JSON:")
            print(json.dumps({"order": o["orderId"], "ship": s, "plan": plan},
                             indent=2, ensure_ascii=False))
        if cart is not None:
            reg = json.loads(LISTINGS.read_text(encoding="utf-8"))["listings"]
            ad = max((float(r.get("promotedPct") or 0) for r in reg
                      if str(r["itemId"]) in {l["itemId"] for l in o["lines"]}), default=0.0)
            m = order_money(o, cart, ad)
            show_money(m)
            # The record has no name or address: money only.
            import clock
            day, _ = clock.today_str()
            with ACTUALS.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(dict(m, date=day, adPct=ad)) + "\n")
            print(f"       recorded in {ACTUALS.relative_to(Path(__file__).parent)}")
    print("=" * 64)
    print("Next: Claude opens each supplierUrl, picks the variant, Add to Cart, "
          "fills the ship-to above, STOPS at cart. Owner pays.")


if __name__ == "__main__":
    main()
