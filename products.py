#!/usr/bin/env python3
"""products.py - one record per product, one shared builder. DRAFT, 2026-09-28.

The layout and who writes what: product data/products/CONTEXT.md. In short: a product's
hand-kept facts (identity, copy, aspects, photos, price, honesty bans, parts, evidence) live in
`product data/products/<key>.json`, and this one command replaces the per-listing `*_apply.py`.

    python products.py show <key>             # the record, readable
    python products.py import <key>           # write a record for an EXISTING single-SKU listing,
                                              # from its builder, listings.json, fulfillment.json
                                              # and the live listing (read-only toward eBay)
    python products.py check <key>            # record vs registry vs LIVE eBay, field by field;
                                              # writes nothing. Exit 0 match, 10 differences
    python products.py build <key>            # dry run: what it would send, touches nothing
    python products.py build <key> --stage    # the offer as a DRAFT, not live
    python products.py build <key> --commit   # publish; stops unless an approved card matches,
                                              # then writes the listings.json and fulfillment.json
                                              # entries FROM the record (no hand steps)

THE BUILD MACHINERY IS THE TEMPLATE'S (_templates/kit_apply.py), carried over, not rewritten:
the copy guard with tags stripped, the card check before any write, the all-EPS gallery, the
no-op PUT skip (eBay answers a no-op offer PUT with a misleading 25002), the GET-verify of what
eBay stored, and the shipping-promise check after publish. Its comments there say why each exists.

Single-SKU only. A multi-variation listing refuses to import.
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

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def save(path, data):
    Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def record(key):
    p = DIR / f"{key}.json"
    if not p.exists():
        sys.exit(f"No record {p.relative_to(HERE)}. For a live listing: python products.py import {key}")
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
    blob = re.sub(r"<[^>]+>", " ", r["listing"]["title"] + " " + r["listing"]["descriptionHtml"])
    blob = re.sub(r"\s+", " ", blob).lower()
    for n in h.get("negated", []):
        blob = blob.replace(n.lower(), "")
    out = [f"banned phrase {w!r} in the title or description" for w in h.get("banned", [])
           if w.lower() in blob]
    out += [f"required honesty line {p!r} is missing" for p in h.get("required", [])
            if p.lower() not in blob]
    if len(r["listing"]["title"]) > 80:
        out.append(f"title is {len(r['listing']['title'])} characters, over eBay's 80")
    return out


# ------------------------------------------------------------------ what eBay is sent

def inventory_item(r, urls):
    return {"product": {"title": r["listing"]["title"],
                        "description": r["listing"]["descriptionHtml"],
                        "aspects": r["listing"]["aspects"], "imageUrls": urls},
            "condition": "NEW",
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


def registry_entries(r, today):
    """The listings.json listing and fulfillment.json block this record stands for."""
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


def do_import(key):
    import list as L
    lst = next((x for x in load(LISTINGS)["listings"] if x["key"] == key), None)
    if lst is None:
        sys.exit(f"{key} is not in listings.json")
    if len(lst["tiers"]) != 1 or len(lst["tiers"][0]["skus"]) != 1:
        sys.exit(f"{key} is multi-variation; this draft imports single-SKU listings only")
    ful = next((x for x in load(FULFILLMENT)["products"] if str(x["itemId"]) == str(lst["itemId"])), None)
    b = builder_for(key)
    if b is None:
        sys.exit(f"no *_apply.py declares KIT_KEY = {key!r}; import needs its builder")
    mod = importlib.import_module(b.stem)   # safe: the builders act only under __main__
    missing = [n for n in REQUIRED if not hasattr(mod, n)]
    if missing:
        sys.exit(f"{b.name} lacks {missing}: an older builder shape, import it by hand")
    t = lst["tiers"][0]
    token = L.mint_access_token()
    # WHAT IS ON EBAY COMES FROM EBAY. A builder is a copy of the listing at its first publish;
    # on 2026-09-28, 7 of 12 builders had fallen behind their own live listing (aspects and
    # photos added later by other tools), and re-running one would have deleted them. So the
    # live item and offer are the source for everything eBay holds, and the builder only for
    # what eBay does not: the honesty guard, the supplier's days and the photo file names.
    ok_i, item = L.api("GET", f"/sell/inventory/v1/inventory_item/{mod.SKU}", token)
    ok_o, off = L.api("GET", f"/sell/inventory/v1/offer/{t['offers'][0]}", token)
    if not (ok_i and ok_o):
        sys.exit("could not read the live item or offer; nothing written")
    lp = item.get("product") or {}
    urls = lp.get("imageUrls") or []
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
                       ("price", t["price"], ((off.get("pricingSummary") or {}).get("price") or {}).get("value"))):
        if ours != theirs:
            src = "the builder" if name == "description" else "listings.json"
            stale.append(f"{name} differs between {src} and eBay; the record takes eBay's")
    kit = load(mod.KIT_PATH) if Path(mod.KIT_PATH).exists() else {}
    comps = ful["tiers"][0]["components"] if ful else []
    rec = {
        "_note": "ONE product, ONE file. Layout and who writes what: product data/products/CONTEXT.md.",
        "key": key, "status": "live",
        "ebay": {"sku": mod.SKU, "itemId": str(lst["itemId"]), "offerId": t["offers"][0],
                 "categoryId": off.get("categoryId"), "quantity": off.get("availableQuantity"),
                 "supplierMaxDays": mod.SUPPLIER_MAX_DAYS},
        "listing": {"title": lp.get("title"), "descriptionHtml": lp.get("description"),
                    "aspects": lp.get("aspects"), "gallery": gal},
        "money": {"price": ((off.get("pricingSummary") or {}).get("price") or {}).get("value"), "promotedPct": lst.get("promotedPct", mod.PROMOTED_PCT),
                  "costBeforeTax": t["costBeforeTax"]},
        "honesty": {"banned": mod.BANNED_PHRASES, "required": mod.REQUIRED_PHRASES,
                    "negated": getattr(mod, "NEGATED_FORMS", []),
                    "why": " ".join((kit.get("score") or {}).get("flags", []))},
        "parts": [{"name": c["name"], "supplierUrl": c["supplierUrl"], "option": c.get("variantPick"),
                   "cost": c.get("cost"), "isChoice": c.get("isChoice"), "note": c.get("note", "")}
                  for c in comps],
        "cartRule": ful["tiers"][0].get("cartRule", "") if ful else "",
        "evidence": {"research": str(Path(mod.KIT_PATH).relative_to(HERE)),
                     "card": (re.search(r"card ([0-9a-f]{8})", lst.get("_note", "")) or [None, None])[1],
                     "summary": (lst.get("_note") or "")[:300]},
        "migratedFrom": {"builder": b.name, "date": str(dt.date.today())},
    }
    DIR.mkdir(parents=True, exist_ok=True)
    save(DIR / f"{key}.json", rec)
    print(f"Wrote product data/products/{key}.json: live eBay for the listing, {b.name} for the "
          f"honesty guard, fulfillment.json for the parts.")
    for x in stale:
        print(f"  THE OLD BUILDER WAS BEHIND: {x}")
    return 0


# ------------------------------------------------------------------ check

def do_check(key):
    """Every field the record shares with the registry or live eBay, compared. Writes nothing."""
    import list as L
    r = record(key)
    today = dt.date.today()
    diffs = [f"COPY GUARD: {g}" for g in guard(r)]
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
        print("CHECK COULD NOT READ the live item or offer: not a pass.")
        return 1
    urls = [g["url"] for g in r["listing"]["gallery"]]
    want_i, want_o = inventory_item(r, urls), offer(r)
    p = item.get("product") or {}
    for f, v in want_i["product"].items():
        if p.get(f) != v:
            diffs.append(f"LIVE item {f}: differs" + ("" if f in ("description",) else
                                                      f" (record {v!r} vs live {p.get(f)!r})"))
    for f in ("categoryId", "listingDescription", "pricingSummary", "availableQuantity"):
        if off.get(f) != want_o[f]:
            diffs.append(f"LIVE offer {f}: record {str(want_o[f])[:80]!r} vs live {str(off.get(f))[:80]!r}")
    # The offer GET of a published listing carries no policy ids (read 2026-09-28: only
    # eBayPlusIfEligible), so the shipping promise is checked where buyers see it.
    import shipping_policy_apply as SP
    shown = SP.check_shown(r["ebay"]["itemId"], r["ebay"]["supplierMaxDays"])
    if shown is False:
        diffs.append("LIVE delivery promise is sooner than the supplier's own maximum")
    elif shown is None:
        diffs.append("LIVE delivery promise could not be read: not a pass")
    n = 3 + 4 + 3 * len(r["parts"]) + len(want_i["product"]) + 5
    print(f"CHECK {key}: about {n} fields compared (registry and live eBay), {len(diffs)} difference(s)")
    for d in diffs:
        print(f"  {d}")
    return 10 if diffs else 0


# ------------------------------------------------------------------ build

def do_build(key, stage, commit, reupload):
    import charter
    import list as L
    r = record(key)
    problems = guard(r)
    if problems:
        sys.exit("COPY GUARD: " + "; ".join(problems))
    e, m = r["ebay"], r["money"]
    price, cost = float(m["price"]), m["costBeforeTax"]
    worst = charter.new_product_net(price, cost, m["promotedPct"])
    best = charter.new_product_net(price, cost, m["promotedPct"], tax=0)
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
    if not (stage or commit):
        print("\nDRY-RUN. Nothing sent. --stage makes a draft; --commit needs an approved card.")
        return 0
    if r["status"] == "live" and commit:
        sys.exit("Stopped: this record is already live. A change to a live listing is a fix, "
                 "shown to the owner with its own card, not a re-publish.")

    card = None
    if commit:
        import tickets
        try:
            card = tickets.check("NEW_LISTING", key, price=m["price"], cost=cost,
                                 ad=m["promotedPct"], title=r["listing"]["title"])
        except tickets.TicketError as ex:
            sys.exit(f"Stopped before any write: {ex}")
        print(f"TICKET card {card['id']}, approved {card['approved']} ({card.get('quote')!r})")

    from pro_complete_images_apply import upload_local
    import shipping_policy_apply as SP
    token = L.mint_access_token()
    for g in r["listing"]["gallery"]:
        if (reupload and g.get("file")) or not g.get("url"):
            if not g.get("file") or not (HERE / g["file"]).exists():
                sys.exit(f"Missing {g['file']}. Compose the gallery first.")
            g["url"] = upload_local(HERE / g["file"], g["slug"], token)
    save(DIR / f"{key}.json", r)   # the uploaded urls are part of the record from now on
    want_item = inventory_item(r, [g["url"] for g in r["listing"]["gallery"]])
    ok, cur = L.api("GET", f"/sell/inventory/v1/inventory_item/{e['sku']}", token)
    qty = lambda it: ((it.get("availability") or {}).get("shipToLocationAvailability") or {}).get("quantity")
    if ok and cur.get("condition") == "NEW" and qty(cur) == e["quantity"] and \
            all((cur.get("product") or {}).get(k) == v for k, v in want_item["product"].items()):
        print(f"ITEM   {e['sku']} already matches, PUT skipped")
    else:
        ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{e['sku']}", token, want_item)
        if not ok:
            sys.exit("Stopped: inventory item PUT failed.")
    ok, found = L.api("GET", f"/sell/inventory/v1/offer?sku={e['sku']}", token)
    oid = next((o.get("offerId") for o in (found.get("offers") or []) if o.get("sku") == e["sku"]), None) if ok else None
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
    ls, fs = load(LISTINGS), load(FULFILLMENT)
    ls["listings"].append(lst_entry)
    fs["products"].append(ful_entry)
    save(LISTINGS, ls)
    save(FULFILLMENT, fs)
    print(f"LIVE   ItemID {item_id}. listings.json and fulfillment.json entries written from the record.")
    if SP.check_shown(item_id, e["supplierMaxDays"]) is False:
        sys.exit("STOP: live, but buyers are promised delivery sooner than the supplier can manage. "
                 "Move it with shipping_policy_apply.py before anything else.")
    print(f"\nStill by hand: python promoted_apply.py \"{key}\" --commit; python volume_pricing_apply.py; "
          "then python verify.py and python products.py check " + key)
    return 0


def main():
    ap = argparse.ArgumentParser(description="One record per product, one shared builder")
    ap.add_argument("cmd", choices=["show", "import", "check", "build"])
    ap.add_argument("key")
    ap.add_argument("--stage", action="store_true")
    ap.add_argument("--commit", action="store_true")
    ap.add_argument("--reupload", action="store_true")
    a = ap.parse_args()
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
