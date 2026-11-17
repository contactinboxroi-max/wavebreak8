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
    python order_prep.py <x> --place        # DRY RUN of an UNPAID AliExpress order, live reads,
                                            # and a SUPPLIER_ORDER card for the owner's yes
    python order_prep.py <x> --place --commit   # creates it, only as the approved card showed,
                                            # and links it to the eBay order. The owner pays.
    python order_prep.py --selftest

Flow: you say "get x's order ready to ship" -> run this -> Claude drives AliExpress.
"""
import hashlib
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
             "PostalCode", "Country", "CountryName", "Phone")}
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
    fvf, intl, small, fixed, small_max = L.fees_basis(L.category_of(order["lines"][0]["itemId"]))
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

    # --place. The address shape of 10-15236-15568 (made-up values): Street2 must survive.
    ship = dict(Name="Pat Doe", Street1="1 Oak Ln", Street2="434", CityName="Town",
                StateOrProvince="VA", PostalCode="24590-9335", Country="US",
                CountryName="United States", Phone="1 (434) 555-0100")
    a, why = ae_address(ship)
    want("the second address line rides in the address line", a and a["address"] == "1 Oak Ln, 434")
    want("a US address maps to a full state name, a 5-digit ZIP and a 10-digit phone",
         a and (a["province"], a["zip"], a["mobile_no"]) == ("Virginia", "24590", "4345550100"))
    want("an order outside the US is not placed", ae_address(dict(ship, Country="CA"))[0] is None)
    want("a name not in Latin letters is not placed", ae_address(dict(ship, Name="Ωmega"))[0] is None)
    want("a missing phone is not placed", ae_address(dict(ship, Phone=""))[0] is None)
    # The manicure set's live options, 2026-10-01: two share the name "SET086-10pcs set".
    skus = [{"sku_id": 1, "attr": "14:10#SET086-18pcs set", "props": {"Color": "SET086-18pcs set"}},
            {"sku_id": 2, "attr": "14:193#SET086-10pcs set", "props": {"Color": "SET086-10pcs set"}},
            {"sku_id": 3, "attr": "14:200006153#SET086-10pcs set", "props": {"Color": "SET086-10pcs set"}}]
    s, _ = pick_sku(skus, "SET086-18pcs set (NOT SET086-7pcs, NOT SET086-10pcs)")
    want("the option is matched by its exact name, the prose after it ignored", s and s["sku_id"] == 1)
    want("two options with one name stop rather than guess", pick_sku(skus, "SET086-10pcs set")[0] is None)
    want("a recorded skuId picks exactly that option", pick_sku(skus, "anything", 3)[0]["sku_id"] == 3)
    two = [{"sku_id": 7, "attr": "a", "props": {"Emitting Color": "Warm White", "Style": "3x1M 100LEDS"}},
           {"sku_id": 8, "attr": "b", "props": {"Emitting Color": "Warm White", "Style": "3x3M 300LEDS"}},
           {"sku_id": 9, "attr": "c", "props": {"Color": "6pcs-Grey"}}]
    want("two named properties both have to match",
         pick_sku(two, "Emitting Color: Warm White AND Style: 3x1M 100LEDS (NOT 3x3M)")[0]["sku_id"] == 7)
    want("'Color: 6pcs-Grey (NOT ...)' reads as the Color property",
         pick_sku(two, "Color: 6pcs-Grey (NOT 6pcs-White, NOT 4pcs)")[0]["sku_id"] == 9)
    want("a quoted option inside 'Pick ...' is the name", option_pairs("Pick 'Black Set Mount'.") ==
         [(None, "black set mount")])
    opts = [{"code": "FAST", "free_shipping": False, "shipping_fee_cent": "5.00", "max_delivery_days": 8},
            {"code": "STD", "free_shipping": False, "shipping_fee_cent": "1.99", "max_delivery_days": 10},
            {"code": "SLOW", "free_shipping": True, "max_delivery_days": 30}]
    want("shipping is the cheapest option inside the listing's promise",
         pick_shipping(opts, 10) == (opts[1], True))
    want("with none inside the promise, the fastest, flagged", pick_shipping(opts, 5) == (opts[0], False))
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
                        "variant": c.get("variantPick") or resolve_variant(c.get("note", ""), ln["color"]),
                        "skuId": c.get("skuId"),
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


# ------------------------------------------------------------ --place: the unpaid AliExpress order
#
# Owner's yes 2026-10-01. aliexpress.ds.order.create is permitted for this app (docs/aliexpress-api.md,
# "ORDER CREATE IS PERMITTED"). It makes the order UNPAID; the owner pays it in AliExpress under
# Awaiting payment, so nothing here can pay. `--place` is the dry run and proposes a SUPPLIER_ORDER
# card; `--place --commit` sends only what an approved card covers, byte for byte (the payload hash).
# Unproven until the first real order: that the order lands unpaid, that `code` from freight.query
# is the logistics_service_name it wants, and the reply's shape.

US_STATES = dict(AL="Alabama", AK="Alaska", AZ="Arizona", AR="Arkansas", CA="California",
                 CO="Colorado", CT="Connecticut", DE="Delaware", DC="District of Columbia",
                 FL="Florida", GA="Georgia", HI="Hawaii", ID="Idaho", IL="Illinois", IN="Indiana",
                 IA="Iowa", KS="Kansas", KY="Kentucky", LA="Louisiana", ME="Maine", MD="Maryland",
                 MA="Massachusetts", MI="Michigan", MN="Minnesota", MS="Mississippi", MO="Missouri",
                 MT="Montana", NE="Nebraska", NV="Nevada", NH="New Hampshire", NJ="New Jersey",
                 NM="New Mexico", NY="New York", NC="North Carolina", ND="North Dakota", OH="Ohio",
                 OK="Oklahoma", OR="Oregon", PA="Pennsylvania", RI="Rhode Island",
                 SC="South Carolina", SD="South Dakota", TN="Tennessee", TX="Texas", UT="Utah",
                 VT="Vermont", VA="Virginia", WA="Washington", WV="West Virginia", WI="Wisconsin",
                 WY="Wyoming")
LINE = re.compile(r"/item/(\d+)\.html")


def ae_address(ship):
    """(logistics_address, None) or (None, why). US only. Street2 goes INTO the address line:
    on 10-15236-15568 the second line ("434") went missing at AliExpress and had to be added
    back by the order's one address edit, and one line cannot lose half of itself."""
    if (ship.get("Country") or "").upper() != "US":
        return None, f"ships to {ship.get('CountryName') or 'outside the US'}; international orders are bought by hand"
    street = ", ".join(x for x in (ship["Street1"], ship["Street2"]) if x)
    phone = re.sub(r"\D", "", ship.get("Phone") or "")
    phone = phone[1:] if len(phone) == 11 and phone.startswith("1") else phone
    state = US_STATES.get((ship["StateOrProvince"] or "").strip().upper())
    zip5 = re.match(r"\d{5}", ship["PostalCode"] or "")
    fields = (ship["Name"], street, ship["CityName"])
    if not all(fields) or not all(f.isascii() for f in fields):
        return None, "name, street or city is missing or not in Latin letters"
    if len(phone) != 10:
        return None, "the buyer's phone is not a 10-digit US number, and AliExpress requires one"
    if not state or not zip5:
        return None, f"state {ship['StateOrProvince']!r} or ZIP {ship['PostalCode']!r} is not a US one"
    return dict(country="US", province=state, city=ship["CityName"], address=street,
                zip=zip5.group(0), full_name=ship["Name"], contact_person=ship["Name"],
                mobile_no=phone, phone_country="+1"), None


def pick_sku(skus, want, sku_id=None):
    """(sku, None) or (None, why): the ONE live option this part buys. By skuId when the record
    has one, else by the option's exact name. Two options can share a name (the manicure set
    has two called "SET086-10pcs set"), so more than one match stops rather than guesses."""
    if sku_id:
        hits = [s for s in skus if str(s["sku_id"]) == str(sku_id)]
    else:
        wanted = option_pairs(want)
        low = lambda d: {str(k).strip().lower(): str(v).strip().lower() for k, v in d.items()}
        hits = [s for s in skus if wanted and all(
            (low(s["props"]).get(a) == v) if a in low(s["props"]) else v in low(s["props"]).values()
            for a, v in wanted)]
    if len(hits) == 1:
        return hits[0], None
    return None, (f"{len(hits)} live options match {sku_id or want!r}"
                  + (f": {', '.join(str(s['attr']) for s in hits)}" if hits else "")
                  + ". Record the part's skuId in fulfillment.json")


def option_pairs(text):
    """The (property or None, value) pairs a part's option prose names, lower case. It reads the
    shapes fulfillment.json uses: "SET086-18pcs set (NOT ...)", "Color: 6pcs-Grey (NOT ...)",
    "Pick 'Black Set Mount'." and "Emitting Color: Warm White AND Style: 3x1M 100LEDS". Anything
    else yields pairs that match no live option, and pick_sku then stops."""
    head = re.split(r"\s+\(", text or "")[0].strip()
    quoted = re.findall(r"'([^']+)'", head)
    parts = quoted or re.split(r"\s+AND\s+", head)
    out = []
    for part in parts:
        part = re.sub(r"^pick\s+", "", part.strip(), flags=re.I).rstrip(". ")
        m = re.match(r"^([A-Za-z][A-Za-z ]*?):\s*(.+)$", part)
        out.append((m.group(1).lower(), m.group(2).lower()) if m else (None, part.lower()))
    return [(a, v) for a, v in out if v]


def pick_shipping(opts, max_days):
    """(option, fits): the cheapest option whose longest delivery fits the listing's promise,
    fastest on a tie. When none fits, the FASTEST, with fits False: the order is bought anyway
    (a seller cancel is a defect), so the owner sees the gap instead of a refusal. Measured
    2026-10-01: the manicure set's only option read 6 to 13 days against the 10 it listed on."""
    fee = lambda o: 0.0 if o.get("free_shipping") else float(o.get("shipping_fee_cent") or 1e9)
    days = lambda o: int(o.get("max_delivery_days") or 999)
    opts = [o for o in opts if o.get("code")]
    fit = [o for o in opts if max_days is None or days(o) <= max_days]
    if fit:
        return min(fit, key=lambda o: (fee(o), days(o))), True
    return (min(opts, key=lambda o: (days(o), fee(o))), False) if opts else (None, False)


def max_days_for(item_id):
    for f in (Path(__file__).parent / "product data" / "products").glob("*.json"):
        r = json.loads(f.read_text(encoding="utf-8"))
        if str((r.get("ebay") or {}).get("itemId")) == str(item_id):
            d = r["ebay"].get("supplierMaxDays")
            return int(d) if str(d).isdigit() else None
    return None


def place_plan(o, plan):
    """(body, card fields, lines to show) read live now, or SystemExit naming what stops it."""
    import aliexpress_api as AE
    import order_guard
    if o["orderId"] in order_guard.load_links():
        sys.exit(f"eBay {o['orderId']} is already linked to an AliExpress order. Nothing to place.")
    addr, why = ae_address(o["ship"])
    if why:
        sys.exit(f"Not placing: {why}.")
    tok = AE.token()
    items, show, price = [], [], 0.0
    for pl in plan:
        if pl["line"]["shipped"]:
            continue
        for c in pl["components"]:
            if "warn" in c:
                sys.exit(f"Not placing: {c['warn']}")
            pid = LINE.search(c["supplierUrl"] or "")
            if not pid:
                sys.exit(f"Not placing: no product id in {c['supplierUrl']!r}")
            p, err = AE.product(pid.group(1), tok, max_age_hours=0)   # live: money at order time
            if err:
                sys.exit(f"Not placing: AliExpress product {pid.group(1)} could not be read: {err}")
            s, why = pick_sku(p["skus"], c["variant"], c.get("skuId"))
            if why:
                sys.exit(f"Not placing: {why}.")
            if int(s["stock"] or 0) < c["qty"]:
                sys.exit(f"Not placing: {s['attr']} has stock {s['stock']}, the order needs {c['qty']}.")
            opts, err = AE.freight(pid.group(1), s["sku_id"], tok)
            limit = max_days_for(pl["line"]["itemId"])
            ship, fits = pick_shipping(opts or [], limit)
            if err or not ship:
                sys.exit(f"Not placing: AliExpress gave no shipping option ({err or opts}).")
            live = float(s["price"] or 0)
            price += live * c["qty"]
            items.append(dict(product_id=pid.group(1), sku_attr=s["attr"], product_count=c["qty"],
                              logistics_service_name=ship["code"]))
            drift = "   !! DRIFT from the recorded cost" if c.get("cost") and live > float(c["cost"]) * 1.1 else ""
            show.append(f"  {c['name']}\n    AliExpress {pid.group(1)}, option {s['attr']}, x{c['qty']}, "
                        f"${live:.2f} each (recorded ${c.get('cost')}), stock {s['stock']}{drift}\n"
                        f"    shipping {ship['code']}, "
                        f"{'free' if ship.get('free_shipping') else '$' + str(ship.get('shipping_fee_cent'))}, "
                        f"{ship.get('min_delivery_days')} to {ship.get('max_delivery_days')} days"
                        + ("" if fits else f"\n    !! LONGER than the {limit} days this listing was set up on. "
                           f"Check its delivery promise: shipping_policy_apply.py"))
    if not items:
        sys.exit("Not placing: nothing unshipped on this order.")
    # --redo: AliExpress answers a second create for the same out_order_id with the FIRST order's
    # number and makes nothing new (seen 2026-11-17, a supplier switch after an unpaid order).
    body = {"out_order_id": o["orderId"] + ("-2" if "--redo" in sys.argv else ""),
            "logistics_address": addr, "product_items": items}
    fields = {"payload": hashlib.sha1(json.dumps(body, sort_keys=True).encode()).hexdigest()[:12],
              "items": "; ".join(f"{i['product_id']} {i['sku_attr']} x{i['product_count']} "
                                 f"{i['logistics_service_name']}" for i in items),
              "price": round(price, 2)}
    a = addr
    show.append(f"  ship to: {a['full_name']}, {a['address']}, {a['city']}, {a['province']} "
                f"{a['zip']}, US, phone +1 {a['mobile_no']}")
    return body, fields, show


def place(o, plan, commit):
    """Dry run (proposes the card) or, with --commit, the one call the approved card covers."""
    import tickets
    body, fields, show = place_plan(o, plan)
    print("UNPAID ALIEXPRESS ORDER " + ("TO CREATE NOW" if commit else "(DRY RUN, nothing sent)"))
    print("\n".join(show))
    print(f"  item total ${fields['price']:.2f} before shipping and tax. The owner pays in AliExpress.")
    if not commit:
        try:
            card = tickets.propose("SUPPLIER_ORDER", o["orderId"], fields, summary=(
                f"Create an UNPAID AliExpress order for eBay {o['orderId']}: {fields['items']}, "
                f"items ${fields['price']:.2f}, to the buyer's eBay address as the dry run showed "
                f"(the address is not stored here). The owner pays it in AliExpress."))
            cid = card["id"]
        except tickets.TicketError as e:
            print(f"  card: {e}")
            return 0
        print(f"  card {cid} proposed. On the owner's yes:\n"
              f"    python tickets.py approve {cid} --quote \"<their words>\"\n"
              f"    python order_prep.py {o['buyer']} --place --commit"
              + (" --redo" if "--redo" in sys.argv else ""))
        return 0
    ok, why, card = tickets.allowed("SUPPLIER_ORDER", o["orderId"], **fields)
    if not ok:
        sys.exit(f"Not placing: {why}")
    print(f"  allowed: {why}")
    import aliexpress_api as AE
    raw = AE.RAW_DIR / f"{o['orderId']}.order_create.json"
    # The card is used up BEFORE the call. If the reply is lost (a timeout, a crash), a second
    # run must not buy the same thing twice; the owner checks Awaiting payment instead.
    tickets.redeem(card["id"])
    try:
        reply = AE.call("aliexpress.ds.order.create",
                        {"param_place_order_request4_open_api_d_t_o": json.dumps(body)},
                        session=AE.token())
    except Exception as e:
        sys.exit(f"NO REPLY ({e}). Whether an order was made is UNKNOWN: check AliExpress, "
                 f"Orders, Awaiting payment, before anything else. Card {card['id']} is used up.")
    raw.write_text(json.dumps(reply, indent=1) + "\n")
    res = AE.find(reply, "result") or {}
    ids = re.findall(r"\d{12,20}", json.dumps(AE.find(res, "order_list") or ""))
    if not res.get("is_success") and not ids:
        sys.exit(f"AliExpress refused it: {res.get('error_code') or res.get('error_msg') or reply}. "
                 f"No order was made. Read {raw.name}.")
    if not ids:
        sys.exit(f"AliExpress says it worked but returned no order number. Check Awaiting payment "
                 f"and link it by hand: python order_guard.py link {o['orderId']} <number>")
    import order_guard
    order_guard.link(o["orderId"], ids)
    print(f"CREATED, UNPAID: AliExpress {', '.join(ids)}. The owner pays it now: AliExpress app, "
          f"Orders, Awaiting payment. Then: python order_prep.py {o['buyer']} --cart=<total paid>")
    print("Commit product data/order_links.json and product data/autonomy/tickets.jsonl to master.")
    return 0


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
    placing = "--place" in flags
    if (cart is not None or placing) and len(hits) != 1:
        sys.exit(f"--cart and --place need exactly one order; {len(hits)} match {args[0]!r}. "
                 f"Narrow the name.")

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
        if placing:
            print("-" * 64)
            place(o, plan, "--commit" in flags)
    print("=" * 64)
    if not placing and cart is None:
        print("Next: python order_prep.py <buyer> --place (a dry run of the unpaid AliExpress order). "
              "By hand instead: open each supplierUrl, pick the option, fill the ship-to above, "
              "STOP before paying. The owner pays.")


if __name__ == "__main__":
    main()
