#!/usr/bin/env python3
"""products.py - one file per product, one shared builder. Owner's yes 2026-09-28.

The layout and who writes what: product data/products/CONTEXT.md. In short: a product's
hand-kept facts (identity, copy, aspects, photos, price, honesty bans, parts, evidence) live in
`product data/products/<key>.json`, and this one command replaces the per-listing `*_apply.py`.
A NEW product starts here; no new builder script is written (docs/owner-decisions.md, ELEVENTH).

    python products.py new <key>              # start a product file from _templates/product.json
    python products.py show <key>             # the record, readable
    python products.py import <key>           # write the record of a LIVE single-SKU listing, or
                                              # bring an existing record up to date; everything
                                              # eBay holds is read from eBay (read-only)
    python products.py check <key>|all        # record vs registry vs LIVE eBay, field by field;
                                              # writes nothing. Exit 0 match, 10 differences,
                                              # 1 could not read (never "fine")
    python products.py build <key>            # dry run: what it would send, touches nothing
    python products.py build <key> --stage    # the offer as a DRAFT, not live (drafts only)
    python products.py build <key> --commit   # publish; stops unless an approved card matches,
                                              # then writes the listings.json and fulfillment.json
                                              # entries FROM the record (no hand steps)

THE BUILD MACHINERY IS THE OLD BUILDER TEMPLATE'S (_templates/kit_apply.py), carried over, not
rewritten: the fill check, the copy guard with tags stripped, the
card check before any write, the all-EPS gallery, the no-op PUT skip (eBay answers a no-op offer
PUT with a misleading 25002), the GET-verify of what eBay stored, and the shipping-promise check
after publish.

A LIVE product is never rebuilt: --stage and --commit refuse it, because a PUT to a published
offer revises the live listing at once. A change to a live listing is a fix with its own card.

A record with `variants` is ONE listing with an option per colour (owner 2026-09-30, the mop
holder pilot): build and check handle it as an inventory item group (see group_shape). Import
is single-SKU only: a live multi-variation listing still refuses to import.
"""
import argparse
import datetime as dt
import importlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
DIR = HERE / "product data" / "products"
LISTINGS = HERE / "listings.json"
FULFILLMENT = HERE / "fulfillment.json"
TEMPLATE = HERE / "_templates" / "product.json"
PLACEHOLDER = "REPLACE-ME"
# Owner 2026-09-30: new listings get 5 to 6 photos (two was a script habit, never a decision).
# Live listings are exempt: a photo change inside a 28-day test blurs its read (lifecycle.py).
MIN_NEW_PHOTOS = 5
# Owner 2026-10-02: a new listing carries every item specific eBay recommends for its category that
# its record can prove, because a buyer's search filter only shows listings that set it. Live
# listings are exempt, as with photos. This call needs only an application token.
TAXONOMY = "https://api.ebay.com/commerce/taxonomy/v1/category_tree/0/get_item_aspects_for_category"

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass


def same_price(live, want):
    """eBay drops a trailing zero: "13.90" is stored and read back as "13.9". The same amount."""
    try:
        return float(live["price"]["value"]) == float(want["price"]["value"])
    except (TypeError, KeyError, ValueError):
        return False


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def save(path, data):
    Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def record(key):
    p = DIR / f"{key}.json"
    if not p.exists():
        sys.exit(f"No record product data/products/{key}.json. A new product: python products.py "
                 f"new {key}; a live listing: python products.py import {key}")
    return load(p)


def landed(cost):
    """Worked out, never written: the cost at the charter's highest US buyer tax."""
    import charter
    return round(cost * (1 + charter.limit("buyer_tax_ceiling")), 2)


# ------------------------------------------------------------------ the copy guard

def guard(r):
    """[problems] if the copy softened the honesty positioning. Tags stripped before scanning, so
    a banned word split by markup is still caught (the template's reason, unchanged)."""
    h = r["honesty"]
    text = r["listing"]["title"] + " " + r["listing"]["descriptionHtml"]
    # Read twice: tags as spaces ("<b>metal</b>"), and tags removed, because a tag inside a word
    # ("met<b>al</b>") reads as two words the first way. The old template read only the first.
    blobs = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", sep, text)).lower() for sep in (" ", "")]
    for n in h.get("negated", []):
        blobs = [b.replace(n.lower(), "") for b in blobs]
    out = [f"banned phrase {w!r} in the title or description" for w in h.get("banned", [])
           if any(w.lower() in b for b in blobs)]
    out += [f"required honesty line {p!r} is missing" for p in h.get("required", [])
            if not any(p.lower() in b for b in blobs)]
    if len(r["listing"]["title"]) > 80:
        out.append(f"title is {len(r['listing']['title'])} characters, over eBay's 80")
    return out


RETURNS_LINE = "Not happy within 30 days? Full refund, and we cover return shipping."


def returns_gap(r):
    """[problem] when a new record's description does not say the store's returns policy in words
    (owner "Yes all", 2026-10-27: the live policy is 30 days, seller pays return shipping, money
    back, and 1 of 74 descriptions said so). Live listings are not touched by it."""
    blobs = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", sep, r["listing"]["descriptionHtml"])).lower()
             for sep in (" ", "")]   # tags as spaces, then removed, as guard() reads them
    return ([] if any(RETURNS_LINE.lower() in b for b in blobs)
            else [f"the description must carry the returns line: {RETURNS_LINE!r}"])


def unfilled(x, path=""):
    """Every field still carrying the template's placeholder. Notes (keys starting with _) are
    skipped. A record that can build half-filled is worse than none: it lists a literal
    REPLACE-ME on a rehab account (the old template's reason, unchanged)."""
    if isinstance(x, dict):
        return [u for k, v in x.items() if not k.startswith("_")
                for u in unfilled(v, f"{path}.{k}" if path else k)]
    if isinstance(x, list):
        return [u for i, v in enumerate(x) for u in unfilled(v, f"{path}[{i}]")]
    return [path] if isinstance(x, str) and PLACEHOLDER in x else []


def options(r):
    """The colour options of a group record, else []. See group_shape for the record's shape."""
    return (r.get("variants") or {}).get("options") or []


def as_single(r, x):
    """Option x of a group record seen as a single-item record, so every single-item check and
    body builder applies to it unchanged."""
    s = json.loads(json.dumps({k: v for k, v in r.items() if k != "variants"}))
    s["ebay"].update(sku=x["sku"], offerId=x.get("offerId", ""), quantity=x["quantity"])
    s["money"].update(price=x["price"], costBeforeTax=x["costBeforeTax"])
    s["listing"]["aspects"] = {**r["listing"]["aspects"], r["variants"]["aspect"]: [x["value"]]}
    s["listing"]["gallery"] = (x.get("gallery") or []) + r["listing"]["gallery"]
    s["parts"] = x["parts"]
    return s


def own_photos(s, x):
    """The option's item as eBay must hold it: ONLY its own colour's photos. With
    aspectsImageVariesBy each photo on an item belongs to that colour, so the shared photos
    (already on the group) on every item made publish answer 25604 "Product not found"
    (2026-09-30). The kids snorkel set, the store's working colour listing, is built this way."""
    return dict(s, listing=dict(s["listing"], gallery=x.get("gallery") or []))


def group_shape(r):
    """A group record (owner 2026-09-30, the colour-option pilot): ONE listing, one option per
    colour. `variants` = {groupKey, aspect ("Color"), options: [{value, sku, offerId, quantity,
    price, costBeforeTax, parts, gallery}]}. An option's gallery is its own colour's photos,
    shown first when a buyer picks it; listing.gallery is shared by every option."""
    v, o, out = r["variants"], options(r), []
    if not re.fullmatch(r"[A-Za-z0-9_-]+", str(v.get("groupKey") or "")):
        out.append("variants.groupKey must be letters, digits, - and _ only")
    if not v.get("aspect"):
        out.append('variants.aspect names what varies, like "Color"')
    elif v["aspect"] in r["listing"]["aspects"]:
        out.append(f"listing.aspects must not carry {v['aspect']}: each option carries its own")
    if len(o) < 2:
        out.append("variants.options needs at least 2 options; one option is a single listing")
    if len({x.get("sku") for x in o}) != len(o) or len({x.get("value") for x in o}) != len(o):
        out.append("every option needs its own sku and its own value")
    if len({x.get("price") for x in o}) > 1:
        out.append("every option has the same price for now: one NEW_LISTING card holds one price")
    for x in o:
        out += [f"option {x.get('value')}: {p}" for p in shape(as_single(r, x))]
    return out


def shape(r):
    """[problems] with the kinds of value the build does arithmetic on or sends to eBay."""
    if options(r):
        return group_shape(r)
    e, m, out = r["ebay"], r["money"], []
    try:
        if float(m["price"]) <= 0 or not isinstance(m["price"], str):
            raise ValueError
    except (TypeError, ValueError):
        out.append(f"money.price {m['price']!r} must be a number written as text, like \"7.49\"")
    if not isinstance(m["promotedPct"], (int, float)) or not 0 <= m["promotedPct"] < 1:
        out.append(f"money.promotedPct {m['promotedPct']!r} must be a fraction, like 0.02")
    if not isinstance(m["costBeforeTax"], (int, float)) or m["costBeforeTax"] <= 0:
        out.append(f"money.costBeforeTax {m['costBeforeTax']!r} must be a number above 0")
    for f in ("quantity", "supplierMaxDays"):
        if not isinstance(e[f], int) or isinstance(e[f], bool) or e[f] <= 0:
            out.append(f"ebay.{f} {e[f]!r} must be a whole number above 0")
    if not r["listing"]["gallery"]:
        out.append("listing.gallery is empty")
    elif r.get("status") != "live" and len(r["listing"]["gallery"]) < MIN_NEW_PHOTOS:
        out.append(f"listing.gallery has {len(r['listing']['gallery'])} photo(s); a new listing "
                   f"carries at least {MIN_NEW_PHOTOS} (owner, 2026-09-30)")
    if not r["parts"]:
        out.append("parts is empty: nothing to order")
    out += [f"parts[{i}].cost {p.get('cost')!r} must be a number" for i, p in enumerate(r["parts"])
            if not isinstance(p.get("cost"), (int, float))]
    return out


def aspect_gaps(r):
    """eBay's RECOMMENDED item specifics for the record's category that it neither sets nor names
    in listing.aspectsSkipped with the reason. A read that fails is a problem, never a pass."""
    import requests
    import list as L
    try:
        res = requests.get(TAXONOMY, params={"category_id": r["ebay"]["categoryId"]},
                           headers={"Authorization": f"Bearer {L.app_token()}"}, timeout=60)
        if res.status_code == 400 and "62005" in res.text:
            # eBay Motors Parts & Accessories (taxonomy tree 100, e.g. 180120 Steering Wheel Covers):
            # its publish was refused under EBAY_US (25005 invalid category ID) and the Inventory API
            # rejects EBAY_MOTORS_US as a marketplaceId (2026-10-03), so it cannot be listed from here.
            return [f"category {r['ebay']['categoryId']} is an eBay Motors category, not in the US tree; "
                    f"eBay refuses to publish one from this tool (25005, 2026-10-03): pick a US-tree category"]
        res.raise_for_status()
        rec = [a["localizedAspectName"] for a in res.json().get("aspects", [])
               if (a.get("aspectConstraint") or {}).get("aspectUsage") == "RECOMMENDED"]
    except (Exception, SystemExit) as e:
        return [f"could not read eBay's recommended item specifics, not a pass: {e}"]
    have = set(r["listing"]["aspects"]) | set(r["listing"].get("aspectsSkipped") or {})
    if r.get("variants"):
        have.add(r["variants"]["aspect"])
    return [f"eBay recommends item specific {n!r}: set it from the record, or put it in "
            f"listing.aspectsSkipped with why the record cannot prove it" for n in rec if n not in have]


# ------------------------------------------------------------------ new

def do_new(key):
    """Start a product file from the stamp. Never from another product's file: copying an
    instance carries its honesty bans onto a product they were never written for."""
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", key):
        sys.exit("A key is lower case letters, digits, - and _ only, like nail_liner_brush_5pc_pink")
    path = DIR / f"{key}.json"
    if path.exists():
        sys.exit(f"product data/products/{key}.json already exists")
    if any(x["key"] == key for x in load(LISTINGS)["listings"]):
        sys.exit(f"{key} is already a listing: python products.py import {key}")
    r = load(TEMPLATE)
    r["_note"] = (f"Started {dt.date.today()} from _templates/product.json. Layout and who writes "
                  "what: product data/products/CONTEXT.md.")
    r["key"] = key
    DIR.mkdir(parents=True, exist_ok=True)
    save(path, r)
    print(f"Wrote product data/products/{key}.json with {len(unfilled(r))} REPLACE-ME to fill. The notes "
          f"beside each field (keys starting with _) say what goes there.\nThen: python "
          f"products.py build {key}   (a dry run; it names anything still blank)")
    return 0


# ------------------------------------------------------------------ what eBay is sent

def inventory_item(r, urls):
    return {"product": {"title": r["listing"]["title"],
                        "description": r["listing"]["descriptionHtml"],
                        "aspects": r["listing"]["aspects"], "imageUrls": urls},
            "condition": r["ebay"].get("condition", "NEW"),   # NEW_OTHER = "New without box/tags" (owner, 2026-11-03)
            "availability": {"shipToLocationAvailability": {"quantity": r["ebay"]["quantity"]}}}


def offer(r):
    import list as L
    import shipping_policy_apply as SP
    return {"sku": r["ebay"]["sku"], "marketplaceId": "EBAY_US", "format": "FIXED_PRICE",
            "availableQuantity": r["ebay"]["quantity"], "categoryId": r["ebay"]["categoryId"],
            "listingDescription": r["listing"]["descriptionHtml"],
            "pricingSummary": {"price": {"value": r["money"]["price"], "currency": "USD"}},
            "merchantLocationKey": L.cfg("EBAY_MERCHANT_LOCATION_KEY", required=True),
            "listingPolicies": {
                "fulfillmentPolicyId": SP.policy_for(r["ebay"]["supplierMaxDays"]),
                "paymentPolicyId": L.cfg("EBAY_PAYMENT_POLICY_ID", required=True),
                "returnPolicyId": L.cfg("EBAY_RETURN_POLICY_ID", required=True)}}


def group_body(r, urls):
    """The inventory item GROUP: shared copy, shared photos, and which aspect the options vary
    by. aspectsImageVariesBy makes a buyer's colour pick show that colour's own photos."""
    v = r["variants"]
    return {"title": r["listing"]["title"], "description": r["listing"]["descriptionHtml"],
            "aspects": r["listing"]["aspects"], "imageUrls": urls,
            "variantSKUs": [x["sku"] for x in v["options"]],
            "variesBy": {"aspectsImageVariesBy": [v["aspect"]],
                         "specifications": [{"name": v["aspect"],
                                             "values": [x["value"] for x in v["options"]]}]}}


def registry_entries(r, today):
    """The listings.json listing and fulfillment.json block this record stands for."""
    if options(r):
        v = r["variants"]
        each = [(x, registry_entries(as_single(r, x), today)) for x in v["options"]]
        note = (f"LIVE {today} (offers " + ", ".join(f"{x['value']} {x.get('offerId')}" for x, _ in each)
                + f"). One listing, an option per {v['aspect'].lower()}. Built by products.py from "
                  f"product data/products/{r['key']}.json, which holds the copy, the honesty bans "
                  f"and the evidence ({r['evidence'].get('summary', '')}).")
        lst = {"key": r["key"], "itemId": r["ebay"]["itemId"], "title": r["listing"]["title"],
               "groupKey": v["groupKey"], "promotedPct": r["money"]["promotedPct"], "_note": note,
               "tiers": [dict(s[0]["tiers"][0], tier=x["value"]) for x, s in each]}
        ful = {"itemId": r["ebay"]["itemId"], "title": r["listing"]["title"], "groupKey": v["groupKey"],
               "_note": note,
               "tiers": [dict(s[1]["tiers"][0], tier=f"{x['value']}, ${x['price']}, SKU {x['sku']} "
                                                     f"(offer {x.get('offerId')})") for x, s in each]}
        return lst, ful
    e, m = r["ebay"], r["money"]
    note = (f"LIVE {today} (offer {e['offerId']}). Built by products.py from "
            f"product data/products/{r['key']}.json, which holds the copy, the honesty bans "
            f"and the evidence ({r['evidence'].get('summary', '')}).")
    lst = {"key": r["key"], "itemId": e["itemId"], "title": r["listing"]["title"], "groupKey": "",
           "tiers": [{"tier": "Single", "price": m["price"], "landed": landed(m["costBeforeTax"]),
                      "costBeforeTax": m["costBeforeTax"], "skus": [e["sku"]],
                      "offers": [e["offerId"]]}],
           "promotedPct": m["promotedPct"], "_note": note}
    ful = {"itemId": e["itemId"], "title": r["listing"]["title"], "groupKey": "",
           "tiers": [{"tier": f"Single, ${m['price']}, SKU {e['sku']} (offer {e['offerId']})",
                      "sku": e["sku"],
                      "components": [{"name": p["name"], "supplierUrl": p["supplierUrl"],
                                      "isChoice": p.get("isChoice"), "variantPick": p["option"],
                                      "cost": p["cost"], "note": p.get("note", "")}
                                     for p in r["parts"]],
                      "cartRule": r.get("cartRule", "")}],
           "_note": note}
    return lst, ful


# ------------------------------------------------------------------ import

REQUIRED = ("KIT_KEY", "SKU", "QTY", "PRICE", "SUPPLIER_MAX_DAYS", "CATEGORY", "PROMOTED_PCT",
            "TITLE", "GALLERY_FILES", "DESC_HTML", "ASPECTS", "BANNED_PHRASES", "REQUIRED_PHRASES")


def builder_for(key):
    """The *_apply.py whose KIT_KEY is this key, or None."""
    for f in sorted(HERE.glob("*_apply.py")):
        if re.search(rf'^KIT_KEY\s*=\s*["\']{re.escape(key)}["\']', f.read_text(encoding="utf-8"), re.M):
            return f
    return None


def changed(a, b, path=""):
    """The paths (notes skipped) whose value differs between two records."""
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if not k.startswith("_"):
                yield from changed(a.get(k), b.get(k), f"{path}.{k}" if path else k)
    elif a != b:
        yield path


def do_import(key):
    """Write the record of a LIVE single-SKU listing, or bring its record up to date.

    WHAT IS ON EBAY COMES FROM EBAY. A builder is a copy of the listing at its first publish; on
    2026-09-28, 7 of 12 builders had fallen behind their own live listing (aspects and photos
    added later by other tools), and re-running one would have deleted them. So the live item
    and offer are the source for everything eBay holds, listings.json for the cost and the ad,
    and fulfillment.json for the parts. What none of them holds (the honesty guard, the
    supplier's days, the photo file names, the evidence) comes from the record itself when there
    is one, and only on the first import from the old builder. So the old builder is needed once,
    and every field a later refresh changes is printed, never absorbed silently."""
    import copy
    import list as L
    lst = next((x for x in load(LISTINGS)["listings"] if x["key"] == key), None)
    if lst is None:
        sys.exit(f"{key} is not in listings.json")
    if len(lst["tiers"]) != 1 or len(lst["tiers"][0]["skus"]) != 1:
        sys.exit(f"{key} is multi-variation; products.py imports single-SKU listings only")
    ful = next((x for x in load(FULFILLMENT)["products"] if str(x["itemId"]) == str(lst["itemId"])), None)
    t = lst["tiers"][0]
    path = DIR / f"{key}.json"
    old = load(path) if path.exists() else None
    # A kit record (registry.py) holds only its registry rows: import treats it as a first
    # import and keeps the rows.
    reg = (old or {}).get("registry")
    if old is not None and old.get("kind") == "kit":
        old = None
    mod = b = None
    if old is not None:
        if old.get("status") != "live":
            sys.exit(f"{key} is a {old.get('status')} record, not a live one; nothing written")
        if old["ebay"]["sku"] != t["skus"][0]:
            sys.exit(f"the record's SKU {old['ebay']['sku']} is not listings.json's {t['skus'][0]}; "
                     "nothing written")
        sku = old["ebay"]["sku"]
    else:
        b = builder_for(key)
        if b is None:
            sys.exit(f"no record and no *_apply.py declares KIT_KEY = {key!r}; import it by hand")
        mod = importlib.import_module(b.stem)   # safe: the builders act only under __main__
        missing = [n for n in REQUIRED if not hasattr(mod, n)]
        if missing:
            sys.exit(f"{b.name} lacks {missing}: an older builder shape, import it by hand")
        sku = mod.SKU
    token = L.mint_access_token()
    ok_i, item = L.api("GET", f"/sell/inventory/v1/inventory_item/{sku}", token)
    ok_o, off = L.api("GET", f"/sell/inventory/v1/offer/{t['offers'][0]}", token)
    if not (ok_i and ok_o):
        sys.exit("could not read the live item or offer; nothing written")
    lp = item.get("product") or {}
    urls = lp.get("imageUrls") or []
    price = ((off.get("pricingSummary") or {}).get("price") or {}).get("value")
    comps = ful["tiers"][0]["components"] if ful else []
    stale = []
    if old is not None:
        # Photos are matched by url, so a photo added or moved later keeps its file name.
        known = {g["url"]: g for g in old["listing"]["gallery"] if g.get("url")}
        gal = [known.get(u) or {"file": None, "slug": f"added-after-publish-{i + 1}", "url": u}
               for i, u in enumerate(urls)]
        rec = copy.deepcopy(old)
    else:
        # The builder's files are in upload order, so at the first import they match by position.
        gal = [{"file": str(mod.GALLERY_FILES[i][0].relative_to(HERE)), "slug": mod.GALLERY_FILES[i][1],
                "url": u} if i < len(mod.GALLERY_FILES) else
               {"file": None, "slug": f"added-after-publish-{i + 1}", "url": u}
               for i, u in enumerate(urls)]
        stale = [f"aspects {sorted(set(lp.get('aspects') or {}) - set(mod.ASPECTS))} were added on eBay"
                 ] if set(lp.get("aspects") or {}) - set(mod.ASPECTS) else []
        if len(urls) != len(mod.GALLERY_FILES):
            stale.append(f"eBay has {len(urls)} photos, the builder {len(mod.GALLERY_FILES)}")
        for name, ours, theirs in (("title", lst["title"], lp.get("title")),
                                   ("description", mod.DESC_HTML, lp.get("description")),
                                   ("price", t["price"], price)):
            if ours != theirs:
                src = "the builder" if name == "description" else "listings.json"
                stale.append(f"{name} differs between {src} and eBay; the record takes eBay's")
        kit = load(mod.KIT_PATH) if Path(mod.KIT_PATH).exists() else {}
        rec = {
            "_note": "ONE product, ONE file. Layout and who writes what: product data/products/CONTEXT.md.",
            "key": key, "status": "live",
            "ebay": {"sku": None, "itemId": None, "offerId": None, "categoryId": None,
                     "quantity": None, "supplierMaxDays": mod.SUPPLIER_MAX_DAYS},
            "listing": {}, "money": {"promotedPct": mod.PROMOTED_PCT},
            "honesty": {"banned": mod.BANNED_PHRASES, "required": mod.REQUIRED_PHRASES,
                        "negated": getattr(mod, "NEGATED_FORMS", []),
                        "why": " ".join((kit.get("score") or {}).get("flags", []))},
            "parts": [], "cartRule": "",
            "evidence": {"research": str(Path(mod.KIT_PATH).relative_to(HERE)),
                         "card": (re.search(r"card ([0-9a-f]{8})", lst.get("_note", "")) or [None, None])[1],
                         "summary": (lst.get("_note") or "")[:300]},
            "migratedFrom": {"builder": b.name, "date": str(dt.date.today())},
        }
    rec["ebay"].update({"sku": sku, "itemId": str(lst["itemId"]), "offerId": t["offers"][0],
                        "categoryId": off.get("categoryId"), "quantity": off.get("availableQuantity")})
    rec["listing"].update({"title": lp.get("title"), "descriptionHtml": lp.get("description"),
                           "aspects": lp.get("aspects"), "gallery": gal})
    rec["money"].update({"price": price, "promotedPct": lst.get("promotedPct", rec["money"].get("promotedPct")),
                         "costBeforeTax": t["costBeforeTax"]})
    rec["parts"] = [{"name": c["name"], "supplierUrl": c["supplierUrl"], "option": c.get("variantPick"),
                     "cost": c.get("cost"), "isChoice": c.get("isChoice"), "note": c.get("note", "")}
                    for c in comps]
    rec["cartRule"] = ful["tiers"][0].get("cartRule", "") if ful else ""
    DIR.mkdir(parents=True, exist_ok=True)
    if reg and "registry" not in rec:
        rec["registry"] = reg
    save(path, rec)
    if old is None:
        print(f"Wrote product data/products/{key}.json: live eBay for the listing, {b.name} for the "
              f"honesty guard, fulfillment.json for the parts.")
        for x in stale:
            print(f"  THE OLD BUILDER WAS BEHIND: {x}")
    else:
        diff = list(changed(old, rec))
        print(f"Refreshed product data/products/{key}.json from live eBay and the registry: "
              f"{len(diff)} field(s) changed" + (": " + ", ".join(diff) if diff else ""))
    for g in guard(rec):
        print(f"  COPY GUARD: {g}")
    return 0


# ------------------------------------------------------------------ check

def do_check(key):
    """Every field the record shares with the registry or live eBay, compared. Writes nothing."""
    import list as L
    r = record(key)
    if r.get("kind") == "kit":
        print(f"CHECK {key}: a kit record (registry rows only, registry.py); its listing is checked "
              f"by verify.py, not here.")
        return 0
    if r.get("status") != "live":
        left = unfilled(r)
        # An ended record is history: the draft rules (blanks, guard, 5 photos) are not its.
        probs = ([] if left or r.get("status") == "ended"
                 else [f"COPY GUARD: {g}" for g in guard(r)] + shape(r) + aspect_gaps(r) + returns_gap(r))
        left = [] if r.get("status") == "ended" else left
        print(f"CHECK {key}: a {r.get('status')} record, not on eBay, so nothing to compare. "
              f"{len(left)} blank(s) left" + (": " + ", ".join(left) if left else "") +
              f"; {len(probs)} problem(s)")
        for d in probs:
            print(f"  {d}")
        return 10 if left or probs else 0
    if options(r):
        return do_check_group(key, r)
    today = dt.date.today()
    diffs = [f"COPY GUARD: {g}" for g in guard(r)] + shape(r)
    want_l, want_f = registry_entries(r, today)
    have_l = next((x for x in load(LISTINGS)["listings"] if x["key"] == key), None)
    have_f = next((x for x in load(FULFILLMENT)["products"]
                   if str(x["itemId"]) == str(r["ebay"]["itemId"])), None)

    def cmp(where, a, b, fields):
        for f in fields:
            if a.get(f) != b.get(f):
                diffs.append(f"{where} {f}: record {a.get(f)!r} vs {b.get(f)!r}")
    if have_l is None:
        diffs.append("listings.json has no entry for this key")
    else:
        cmp("listings.json", want_l, have_l, ("itemId", "title", "promotedPct"))
        cmp("listings.json tier", want_l["tiers"][0], have_l["tiers"][0],
            ("price", "costBeforeTax", "skus", "offers"))
    if have_f is None:
        diffs.append("fulfillment.json has no entry for this itemId")
    else:
        wc, hc = want_f["tiers"][0]["components"], have_f["tiers"][0]["components"]
        if len(wc) != len(hc):
            diffs.append(f"fulfillment.json: record has {len(wc)} part(s), registry {len(hc)}")
        for w, h in zip(wc, hc):
            cmp(f"fulfillment.json part {w['name'][:30]!r}", w, h, ("supplierUrl", "variantPick", "cost"))

    token = L.mint_access_token()
    ok_i, item = L.api("GET", f"/sell/inventory/v1/inventory_item/{r['ebay']['sku']}", token)
    ok_o, off = L.api("GET", f"/sell/inventory/v1/offer/{r['ebay']['offerId']}", token)
    if not (ok_i and ok_o):
        print(f"CHECK {key}: COULD NOT READ the live item or offer, not a pass.")
        return 1
    urls = [g["url"] for g in r["listing"]["gallery"]]
    want_i, want_o = inventory_item(r, urls), offer(r)
    p = item.get("product") or {}
    for f, v in want_i["product"].items():
        if p.get(f) != v:
            diffs.append(f"LIVE item {f}: differs" + ("" if f in ("description",) else
                                                      f" (record {v!r} vs live {p.get(f)!r})"))
    for f in ("categoryId", "listingDescription", "pricingSummary", "availableQuantity"):
        if off.get(f) != want_o[f] and not (f == "pricingSummary" and same_price(off.get(f), want_o[f])):
            diffs.append(f"LIVE offer {f}: record {str(want_o[f])[:80]!r} vs live {str(off.get(f))[:80]!r}")
    # The offer GET of a published listing carries no policy ids (read 2026-09-28: only
    # eBayPlusIfEligible), so the shipping promise is checked where buyers see it.
    import shipping_policy_apply as SP
    # An owner's exception (ebay.minLatestDays, see its _deliveryNote) is checked against its own
    # floor, not the store rule, so the daily check stops re-raising a settled decision (owner
    # 2026-10-08: "I already confirmed ... like 1000 times").
    shown = SP.check_shown(r["ebay"]["itemId"], r["ebay"]["supplierMaxDays"],
                           r["ebay"].get("minLatestDays"))
    if shown is False:
        diffs.append("LIVE delivery promise is sooner than the supplier's own maximum")
    elif shown is None:
        diffs.append("LIVE delivery promise could not be read: not a pass")
    n = 3 + 4 + 3 * len(r["parts"]) + len(want_i["product"]) + 5
    print(f"CHECK {key}: about {n} fields compared (registry and live eBay), {len(diffs)} difference(s)")
    for d in diffs:
        print(f"  {d}")
    return 10 if diffs else 0


def do_check_group(key, r):
    """do_check for a live group record: the registry tier by tier, then the live group, and
    each option's item and offer. Writes nothing."""
    import list as L
    import shipping_policy_apply as SP
    v, o = r["variants"], options(r)
    diffs = [f"COPY GUARD: {g}" for g in guard(r)] + shape(r)
    want_l, want_f = registry_entries(r, dt.date.today())
    have_l = next((x for x in load(LISTINGS)["listings"] if x["key"] == key), None)
    have_f = next((x for x in load(FULFILLMENT)["products"]
                   if str(x["itemId"]) == str(r["ebay"]["itemId"])), None)

    def cmp(where, a, b, fields):
        for f in fields:
            if a.get(f) != b.get(f):
                diffs.append(f"{where} {f}: record {a.get(f)!r} vs {b.get(f)!r}")
    if have_l is None:
        diffs.append("listings.json has no entry for this key")
    else:
        cmp("listings.json", want_l, have_l, ("itemId", "title", "promotedPct", "groupKey"))
        if len(have_l["tiers"]) != len(o):
            diffs.append(f"listings.json: record has {len(o)} option(s), registry {len(have_l['tiers'])} tier(s)")
        for w, h in zip(want_l["tiers"], have_l["tiers"]):
            cmp(f"listings.json tier {w['tier']}", w, h, ("price", "costBeforeTax", "skus", "offers"))
    if have_f is None:
        diffs.append("fulfillment.json has no entry for this itemId")
    else:
        if len(have_f["tiers"]) != len(o):
            diffs.append(f"fulfillment.json: record has {len(o)} option(s), registry {len(have_f['tiers'])} tier(s)")
        for wt, ht in zip(want_f["tiers"], have_f["tiers"]):
            for w, h in zip(wt["components"], ht["components"]):
                cmp(f"fulfillment.json {wt['sku']} part", w, h, ("supplierUrl", "variantPick", "cost"))

    token = L.mint_access_token()
    ok, grp = L.api("GET", f"/sell/inventory/v1/inventory_item_group/{v['groupKey']}", token)
    if not ok:
        print(f"CHECK {key}: COULD NOT READ the live group, not a pass.")
        return 1
    want_g = group_body(r, [g["url"] for g in r["listing"]["gallery"]])
    for f in ("title", "imageUrls", "aspects"):
        if grp.get(f) != want_g[f]:
            diffs.append(f"LIVE group {f}: differs")
    if sorted(grp.get("variantSKUs") or []) != sorted(want_g["variantSKUs"]):
        diffs.append(f"LIVE group variantSKUs: record {want_g['variantSKUs']} vs live {grp.get('variantSKUs')}")
    for x in o:
        s = as_single(r, x)
        ok_i, item = L.api("GET", f"/sell/inventory/v1/inventory_item/{x['sku']}", token)
        ok_o, off = L.api("GET", f"/sell/inventory/v1/offer/{x['offerId']}", token)
        if not (ok_i and ok_o):
            print(f"CHECK {key}: COULD NOT READ option {x['value']}'s item or offer, not a pass.")
            return 1
        own = own_photos(s, x)
        p, want_i, want_o = item.get("product") or {}, inventory_item(own, [g["url"] for g in own["listing"]["gallery"]]), offer(s)
        for f, val in want_i["product"].items():
            if p.get(f) != val:
                diffs.append(f"LIVE {x['value']} item {f}: differs")
        for f in ("categoryId", "listingDescription", "pricingSummary", "availableQuantity"):
            if off.get(f) != want_o[f] and not (f == "pricingSummary" and same_price(off.get(f), want_o[f])):
                diffs.append(f"LIVE {x['value']} offer {f}: record {str(want_o[f])[:60]!r} vs live {str(off.get(f))[:60]!r}")
    # An owner's exception (ebay.minLatestDays, see its _deliveryNote) is checked against its own
    # floor, not the store rule, so the daily check stops re-raising a settled decision (owner
    # 2026-10-08: "I already confirmed ... like 1000 times").
    shown = SP.check_shown(r["ebay"]["itemId"], r["ebay"]["supplierMaxDays"],
                           r["ebay"].get("minLatestDays"))
    if shown is None:
        # A multi-option listing shows buyers no dates to read (2026-10-01, both colour
        # listings), but its offers carry the shipping policy: check that it is the one
        # policy_for() picks for the supplier's own maximum.
        want_pol = SP.policy_for(int(r["ebay"]["supplierMaxDays"]))
        pols = {x["value"]: ((L.api("GET", f"/sell/inventory/v1/offer/{x['offerId']}", token)[1]
                              or {}).get("listingPolicies") or {}).get("fulfillmentPolicyId")
                for x in options(r)}
        # A slower policy is still an honest one: only a latest date sooner than the rule fails
        # (2026-10-27, when Expedited 5d made Standard "slower than it could be" for 12 to 13 days).
        need = int(r["ebay"]["supplierMaxDays"]) + SP.BUY_DAYS + SP.MARGIN
        if all(str(v) == str(want_pol) or SP.SHOWN_LATEST.get(str(v), 0) >= need for v in pols.values()):
            shown = True
            print(f"SHIPPING CHECK OK by policy: every option on a policy that covers "
                  f"{r['ebay']['supplierMaxDays']} supplier days ({sorted(set(pols.values()))}; fastest {want_pol})")
        else:
            diffs.append(f"LIVE shipping policy {pols} is not {want_pol}, the one for "
                         f"{r['ebay']['supplierMaxDays']} supplier days")
            shown = True
    if shown is False:
        diffs.append("LIVE delivery promise is sooner than the supplier's own maximum")
    elif shown is None:
        diffs.append("LIVE delivery promise could not be read: not a pass")
    print(f"CHECK {key}: group of {len(o)} option(s) compared (registry and live eBay), {len(diffs)} difference(s)")
    for d in diffs:
        print(f"  {d}")
    return 10 if diffs else 0


def _reads_left():
    """eBay's Browse reads left today, or None. Each record's delivery promise costs one, outside
    scout.py's reserve: on 2026-11-10 a check of all 113 records spent the day's last 60."""
    try:
        import scout
        return scout.quota()
    except (Exception, SystemExit):
        return None


def _reads_spent(tool, before):
    """One line in product data/ebay_reads.jsonl (scout.reads_ledger). Never fails a check."""
    try:
        import scout
        scout.reads_ledger(tool, before, scout.quota())
    except (Exception, SystemExit):
        pass


def do_check_all():
    """check every record. 1 if any could not be read (never "fine"), else 10 if any differ."""
    codes = []
    before = _reads_left()
    for p in sorted(DIR.glob("*.json")):
        codes.append(do_check(p.stem))
    _reads_spent("products check all", before)
    print(f"\nALL {len(codes)} record(s): {codes.count(0)} match, {codes.count(10)} with differences, "
          f"{codes.count(1)} could not be read")
    return 1 if 1 in codes else (10 if 10 in codes else 0)


# ------------------------------------------------------------------ build

def put_item(L, token, r):
    """PUT the record's inventory item, or skip it when eBay already holds exactly that."""
    e = r["ebay"]
    want = inventory_item(r, [g["url"] for g in r["listing"]["gallery"]])
    ok, cur = L.api("GET", f"/sell/inventory/v1/inventory_item/{e['sku']}", token)
    qty = lambda it: ((it.get("availability") or {}).get("shipToLocationAvailability") or {}).get("quantity")
    if ok and cur.get("condition") == want["condition"] and qty(cur) == e["quantity"] and \
            all((cur.get("product") or {}).get(k) == v for k, v in want["product"].items()):
        print(f"ITEM   {e['sku']} already matches, PUT skipped")
        return
    ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{e['sku']}", token, want)
    if not ok:
        sys.exit("Stopped: inventory item PUT failed.")


def put_offer(L, token, r):
    """Create or update the record's offer (skipping a no-op PUT); returns its offerId."""
    sku = r["ebay"]["sku"]
    ok, found = L.api("GET", f"/sell/inventory/v1/offer?sku={sku}", token)
    oid = next((o.get("offerId") for o in (found.get("offers") or []) if o.get("sku") == sku), None) if ok else None
    want = offer(r)
    if oid:
        ok, cur = L.api("GET", f"/sell/inventory/v1/offer/{oid}", token)
        drift = {k: v for k, v in want.items() if k != "listingPolicies" and cur.get(k) != v} if ok else {"_": 1}
        if ok and not drift:
            print(f"OFFER  {oid} already matches, PUT skipped")
        else:
            ok, _ = L.api("PUT", f"/sell/inventory/v1/offer/{oid}", token, want)
    else:
        ok, resp = L.api("POST", "/sell/inventory/v1/offer", token, want)
        oid = resp.get("offerId") if ok else None
    if not ok or not oid:
        sys.exit("Stopped: offer create/update failed. Re-GET the offer: a 4xx PUT can still write.")
    return oid


def do_build_group(key, r, stage, commit, reupload):
    """do_build for a group record: the same checks, then each option's item and offer, the
    group, and ONE publish for the whole group (beach_dry_kit_v4_apply.py's proven order)."""
    import charter
    import list as L
    e, m, v = r["ebay"], r["money"], r["variants"]
    o = v["options"]
    if r["status"] == "live" and (stage or commit):
        sys.exit("Stopped: this product is live. A --stage or --commit would PUT to its published "
                 "offers, which revises the live listing at once. A change to a live listing is a "
                 "fix, shown to the owner with its own card, not a rebuild.")
    galleries = r["listing"]["gallery"] + [g for x in o for g in x.get("gallery") or []]
    if r["status"] != "live":
        ls = load(LISTINGS)["listings"]
        if any(x["key"] == key for x in ls):
            sys.exit(f"Stopped: {key} is already in listings.json but its record says "
                     f"{r['status']}: python products.py import {key}")
        for x in o:
            owner = next((y["key"] for y in ls for t in y["tiers"] if x["sku"] in t["skus"]), None)
            if owner:
                sys.exit(f"Stopped: SKU {x['sku']} belongs to {owner}; a PUT would rewrite that listing.")
        for g in galleries:
            if not g.get("url") and not (g.get("file") and (HERE / g["file"]).exists()):
                sys.exit(f"Missing {g.get('file')}. Compose the gallery first.")
    mode = "COMMIT (publish LIVE)" if commit else ("STAGE (draft)" if stage else "DRY-RUN")
    print(f"ENV    {L.env_name()}  mode={mode}  record product data/products/{key}.json")
    print(f"GROUP  {v['groupKey']}   CAT {e['categoryId']}   varies by {v['aspect']}")
    print(f"TITLE  ({len(r['listing']['title'])}) {r['listing']['title']}")
    for x in o:
        price, cost = float(x["price"]), x["costBeforeTax"]
        worst = charter.new_product_net(price, cost, m["promotedPct"], cat=e["categoryId"])
        best = charter.new_product_net(price, cost, m["promotedPct"], tax=0, cat=e["categoryId"])
        print(f"OPTION {x['value']:<8} SKU {x['sku']}  qty {x['quantity']}  ${x['price']}  cost ${cost} "
              f"(landed ${landed(cost)})  net ${worst:.2f} ({worst / price * 100:.1f}%) to ${best:.2f}  "
              f"photos {len(x.get('gallery') or [])} own + {len(r['listing']['gallery'])} shared")
    print(f"GUARD  {len(r['honesty']['banned'])} banned, {len(r['honesty']['required'])} required: clean")
    if not (stage or commit):
        print("\nDRY-RUN. Nothing sent." + ("" if r["status"] == "live" else
              " --stage makes drafts; --commit needs an approved card."))
        return 0

    card = None
    if commit:
        import tickets
        # One card, one price; its cost is the costliest option's, so the floor is checked at
        # the worst case.
        ok_, why, card = tickets.allowed("NEW_LISTING", key, price=o[0]["price"],
                                         cost=max(x["costBeforeTax"] for x in o), ad=m["promotedPct"],
                                         title=r["listing"]["title"], cat=r["ebay"]["categoryId"])
        if not ok_:
            sys.exit(f"Stopped before any write: {why}")
        print(f"TICKET card {card['id']}, approved {card['approved']} ({card.get('quote')!r})")
        r["evidence"]["card"] = card["id"]

    from pro_complete_images_apply import upload_local
    import shipping_policy_apply as SP
    token = L.mint_access_token()
    for g in galleries:
        if (reupload and g.get("file")) or not g.get("url"):
            g["url"] = upload_local(HERE / g["file"], g["slug"], token)
    save(DIR / f"{key}.json", r)
    for x in o:
        s = as_single(r, x)
        put_item(L, token, own_photos(s, x))
        x["offerId"] = put_offer(L, token, s)
        save(DIR / f"{key}.json", r)
    shared = [g["url"] for g in r["listing"]["gallery"]]
    want_g = group_body(r, shared)
    ok, cur = L.api("GET", f"/sell/inventory/v1/inventory_item_group/{v['groupKey']}", token)
    # Skip a no-op group PUT: publishing straight after one answered 25604 "Product not found"
    # (2026-09-30), eBay still settling the write it had just taken.
    if ok and all(cur.get(k) == want_g[k] for k in ("title", "description", "aspects", "imageUrls", "variesBy")) \
            and sorted(cur.get("variantSKUs") or []) == sorted(want_g["variantSKUs"]):
        print(f"GROUP  {v['groupKey']} already matches, PUT skipped")
    else:
        ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item_group/{v['groupKey']}", token, want_g)
        if not ok:
            sys.exit("Stopped: group PUT failed. The items and offers are written, nothing is live.")
    ok, grp = L.api("GET", f"/sell/inventory/v1/inventory_item_group/{v['groupKey']}", token)
    if not ok or sorted(grp.get("variantSKUs") or []) != sorted(x["sku"] for x in o) or \
            grp.get("imageUrls") != shared:
        sys.exit("Stopped: the stored group does not match what was built.")
    print(f"VERIFY group {v['groupKey']}: {len(o)} options, {len(shared)} shared photos, offers "
          + ", ".join(f"{x['value']} {x['offerId']}" for x in o))
    if not commit:
        print("STAGED as drafts. Nothing is live.")
        return 0

    ok, pub = L.api("POST", "/sell/inventory/v1/offer/publish_by_inventory_item_group", token,
                    {"inventoryItemGroupKey": v["groupKey"], "marketplaceId": "EBAY_US"})
    item_id = pub.get("listingId") if ok else None
    if not item_id:
        sys.exit("Stopped: publish refused, the offers are still UNPUBLISHED. A 25002 naming a "
                 "missing item specific is normal: add it to the record's aspects and re-run.")
    import tickets
    tickets.redeem(card["id"])
    e["itemId"], r["status"] = str(item_id), "live"
    save(DIR / f"{key}.json", r)
    lst_entry, ful_entry = registry_entries(r, dt.date.today())
    # The record is the only home of its registry rows (registry.py); the two files are rebuilt.
    import registry
    r["registry"] = {"listing": lst_entry, "listingsOrder": registry.next_order("listingsOrder"),
                     "fulfillment": ful_entry,
                     "fulfillmentOrder": registry.next_order("fulfillmentOrder")}
    save(DIR / f"{key}.json", r)
    registry.build()
    print(f"LIVE   ItemID {item_id}. Its registry rows are in its product file; listings.json and fulfillment.json rebuilt.")
    video_due(key, r)
    ad_after_publish(item_id, m["promotedPct"])
    for line in __import__("listing_events").sync():   # the volume discount, social, diary
        print(f"SYNC   {line}")
    if SP.check_shown(item_id, e["supplierMaxDays"]) is False:
        sys.exit("STOP: live, but buyers are promised delivery sooner than the supplier can manage. "
                 "Move it with shipping_policy_apply.py before anything else.")
    print(f"""
NOT DONE YET. The registry entries are written; these stay by hand:
  1. a listing this replaces is ended with its own LISTING card (end_listing.py)
  2. the video: its diary item above (video_attach.py, then video_audit.py, the only proof)
  Then: python verify.py, python coverage_audit.py, python order_path_audit.py and
        python products.py check {key}""")
    return 0


def ad_after_publish(item_id, pct):
    """The ad goes on with the listing: the NEW_LISTING card the owner approved already showed
    its rate, so one yes covers both (owner, 2026-10-01). A failure is printed, never fatal: the
    listing is live either way, and promoted_apply.py adds the ad later."""
    import list as L
    import promoted_apply as PA
    ok, text = PA.add_ad(L.mint_access_token(), item_id, pct)
    print(f"AD     {text}" if ok else f"AD     NOT ADDED ({text}): python promoted_apply.py <key> --commit")


def video_due(key, r):
    """The listing goes live first and its video follows (owner, 2026-10-01): a dated diary item,
    due 3 days after publishing, keeps it in the daily message until it is attached. Only a
    listing whose record says its supplier clip shows exactly what ships gets one."""
    cal_path = HERE / "product data" / "autonomy" / "calendar.json"
    cal = load(cal_path)
    oid = f"video-{key}"
    if any(o["id"] == oid for o in cal["obligations"]):
        return
    sv = r.get("supplierVideo") or {}
    # No qualified supplier clip, no video at all (owner, 2026-10-01): no photo showcase.
    if sv.get("showsWhatShips") is not True:
        print("VIDEO  none: no supplier clip that shows exactly what ships (owner's rule, 2026-10-01).")
        return
    kind = "a mascot video (compose_video.py reel) from the supplier clip it records"
    cal["obligations"].append({
        "id": oid, "due": (dt.date.today() + dt.timedelta(days=3)).isoformat(),
        "what": f"Build and attach {key}'s listing video",
        "why": "Owner, 2026-10-01: a new listing goes live before its video, and the video is added when it is made.",
        "then": f"Make {kind}, read its contact sheet, have the owner watch it, then video_upload.py <job> --stage "
                f"and video_attach.py <job> --commit (docs/video.md). video_audit.py is the only proof. Mark this done.",
        "repeat_days": None, "goal": "orders-arrive"})
    cal_path.write_text(json.dumps(cal, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"VIDEO  due {cal['obligations'][-1]['due']} in the diary ({oid}).")


def do_build(key, stage, commit, reupload):
    import charter
    import list as L
    r = record(key)
    left = unfilled(r)
    if left:
        sys.exit(f"NOT FILLED: {len(left)} REPLACE-ME left in product data/products/{key}.json: "
                 + ", ".join(left))
    problems = [f"COPY GUARD: {g}" for g in guard(r)] + shape(r)
    if r["status"] != "live":
        problems += aspect_gaps(r) + returns_gap(r)
    if problems:
        sys.exit("Stopped: " + "; ".join(problems))
    if options(r):
        return do_build_group(key, r, stage, commit, reupload)
    e, m = r["ebay"], r["money"]
    if r["status"] == "live" and (stage or commit):
        sys.exit("Stopped: this product is live. A --stage or --commit would PUT to its published "
                 "offer, which revises the live listing at once. A change to a live listing is a "
                 "fix, shown to the owner with its own card, not a rebuild.")
    if r["status"] != "live":
        ls = load(LISTINGS)["listings"]
        if any(x["key"] == key for x in ls):
            sys.exit(f"Stopped: {key} is already in listings.json but its record says "
                     f"{r['status']}: python products.py import {key}")
        owner = next((x["key"] for x in ls for t in x["tiers"] if e["sku"] in t["skus"]), None)
        if owner:
            sys.exit(f"Stopped: SKU {e['sku']} belongs to {owner}; a PUT would rewrite that listing.")
        for g in r["listing"]["gallery"]:
            if not g.get("url") and not (g.get("file") and (HERE / g["file"]).exists()):
                sys.exit(f"Missing {g.get('file')}. Compose the gallery first.")
    price, cost = float(m["price"]), m["costBeforeTax"]
    worst = charter.new_product_net(price, cost, m["promotedPct"], cat=e["categoryId"])
    best = charter.new_product_net(price, cost, m["promotedPct"], tax=0, cat=e["categoryId"])
    mode = "COMMIT (publish LIVE)" if commit else ("STAGE (draft)" if stage else "DRY-RUN")
    print(f"ENV    {L.env_name()}  mode={mode}  record product data/products/{key}.json")
    print(f"SKU    {e['sku']}   CAT {e['categoryId']}   qty {e['quantity']}")
    print(f"TITLE  ({len(r['listing']['title'])}) {r['listing']['title']}")
    print(f"PRICE  ${m['price']}   cost ${cost} before tax   landed ${landed(cost)} at the tax ceiling")
    print(f"NET    ${worst:.2f} ({worst / price * 100:.1f}%) worst case to ${best:.2f} with no "
          f"buyer tax, at {m['promotedPct'] * 100:.0f}% promoted")
    print(f"PHOTOS {len(r['listing']['gallery'])}: " + ", ".join(
        g["slug"] + (" (on eBay)" if g.get("url") else " (to upload)") for g in r["listing"]["gallery"]))
    print(f"GUARD  {len(r['honesty']['banned'])} banned, {len(r['honesty']['required'])} required: clean")
    if not r["honesty"]["banned"] and not r["honesty"]["required"]:
        print(f"NOTE   the copy guard is empty. Confirm that is deliberate ({r['honesty'].get('why')!r}).")
    if not (stage or commit):
        print("\nDRY-RUN. Nothing sent." + ("" if r["status"] == "live" else
              " --stage makes a draft; --commit needs an approved card."))
        return 0

    card = None
    if commit:
        import tickets
        ok_, why, card = tickets.allowed("NEW_LISTING", key, price=m["price"], cost=cost,
                                         ad=m["promotedPct"], title=r["listing"]["title"],
                                         cat=r["ebay"]["categoryId"])
        if not ok_:
            sys.exit(f"Stopped before any write: {why}")
        print(f"TICKET card {card['id']}, approved {card['approved']} ({card.get('quote')!r})")
        if r["evidence"].get("card") != card["id"]:
            print(f"NOTE   evidence.card {r['evidence'].get('card')!r} is not the matched card; "
                  f"the record takes {card['id']}")
            r["evidence"]["card"] = card["id"]

    from pro_complete_images_apply import upload_local
    import shipping_policy_apply as SP
    token = L.mint_access_token()
    for g in r["listing"]["gallery"]:
        if (reupload and g.get("file")) or not g.get("url"):
            if not g.get("file") or not (HERE / g["file"]).exists():
                sys.exit(f"Missing {g['file']}. Compose the gallery first.")
            g["url"] = upload_local(HERE / g["file"], g["slug"], token)
    save(DIR / f"{key}.json", r)   # the uploaded urls are part of the record from now on
    put_item(L, token, r)
    oid = put_offer(L, token, r)
    e["offerId"] = oid
    save(DIR / f"{key}.json", r)
    _, it = L.api("GET", f"/sell/inventory/v1/inventory_item/{e['sku']}", token)
    p = it.get("product") or {}
    if p.get("title") != r["listing"]["title"] or len(p.get("imageUrls") or []) != len(r["listing"]["gallery"]):
        sys.exit("Stopped: the stored item does not match what was built.")
    print(f"VERIFY stored title, {len(p.get('imageUrls') or [])} photos, offer {oid}")
    if not commit:
        print("STAGED as a draft. Nothing is live.")
        return 0

    ok, pub = L.api("POST", f"/sell/inventory/v1/offer/{oid}/publish", token, {})
    item_id = pub.get("listingId") if ok else None
    if not item_id:
        sys.exit("Stopped: publish refused, the offer is still UNPUBLISHED. A 25002 naming a missing "
                 "item specific is normal: add it to the record's aspects and re-run.")
    import tickets
    tickets.redeem(card["id"])
    e["itemId"], r["status"] = str(item_id), "live"
    save(DIR / f"{key}.json", r)
    today = dt.date.today()
    lst_entry, ful_entry = registry_entries(r, today)
    # The record is the only home of its registry rows (registry.py); the two files are rebuilt.
    import registry
    r["registry"] = {"listing": lst_entry, "listingsOrder": registry.next_order("listingsOrder"),
                     "fulfillment": ful_entry,
                     "fulfillmentOrder": registry.next_order("fulfillmentOrder")}
    save(DIR / f"{key}.json", r)
    registry.build()
    print(f"LIVE   ItemID {item_id}. Its registry rows are in its product file; listings.json and fulfillment.json rebuilt.")
    video_due(key, r)
    ad_after_publish(item_id, m["promotedPct"])
    for line in __import__("listing_events").sync():   # the volume discount, social, diary
        print(f"SYNC   {line}")
    if SP.check_shown(item_id, e["supplierMaxDays"]) is False:
        sys.exit("STOP: live, but buyers are promised delivery sooner than the supplier can manage. "
                 "Move it with shipping_policy_apply.py before anything else.")
    print(f"""
NOT DONE YET. The registry entries are written; these stay by hand:
  1. python volume_pricing_apply.py                    read the SENT vs STORED verify line
  2. the video: its diary item above (video_attach.py, then video_audit.py, the only proof)
  Then: python verify.py, python coverage_audit.py, python order_path_audit.py and
        python products.py check {key}""")
    return 0


def main():
    ap = argparse.ArgumentParser(description="One record per product, one shared builder")
    ap.add_argument("cmd", choices=["new", "show", "import", "check", "build"])
    ap.add_argument("key")
    ap.add_argument("--stage", action="store_true")
    ap.add_argument("--commit", action="store_true")
    ap.add_argument("--reupload", action="store_true")
    a = ap.parse_args()
    if a.cmd == "new":
        return do_new(a.key)
    if a.cmd == "check" and a.key == "all":
        return do_check_all()
    if a.cmd == "show":
        print(json.dumps(record(a.key), indent=1, ensure_ascii=False))
        return 0
    if a.cmd == "import":
        return do_import(a.key)
    if a.cmd == "check":
        return do_check(a.key)
    return do_build(a.key, a.stage, a.commit, a.reupload)


if __name__ == "__main__":
    sys.exit(main())
