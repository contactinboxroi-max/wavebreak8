#!/usr/bin/env python3
"""migrate_all.py - bring existing live listings into the Inventory API and stamp
our business policies + merchant location onto them.

Per listing:
  1) ensure a SKU / Custom Label exists  (Trading API ReviseFixedPriceItem)
     - single item:      set <SKU>
     - variation item:   set <Variation><SKU> for every variation
  2) migrate             (POST /sell/inventory/v1/bulk_migrate_listing)
  3) apply policies      (apply_policies.apply -> updateOffer + republish)

SKUs are deterministic slugs of the title (+ a per-variation suffix), so re-runs
are idempotent and safe.

Run:
  python migrate_all.py --singles          # only no-variation listings
  python migrate_all.py --variations        # only multi-variation listings
  python migrate_all.py --items 158083640902 158083681968
  add --dry-run to print what it WOULD do without writing.
"""

import argparse
import re
import sys

import list as L
import apply_policies as AP
from active_listings import trading, tag


def slug(title, maxlen=45):
    s = re.sub(r"&amp;|&", " and ", title)
    s = "".join(c if c.isalnum() else "-" for c in s.lower())
    s = "-".join(p for p in s.split("-") if p)[:maxlen].strip("-")
    return s


def get_active(token):
    inner = ("<ActiveList><Include>true</Include>"
             "<Pagination><EntriesPerPage>200</EntriesPerPage>"
             "<PageNumber>1</PageNumber></Pagination></ActiveList>")
    xml = trading("GetMyeBaySelling", token, inner)
    out = []
    for it in re.findall(r"<Item>(.*?)</Item>", xml, re.S):
        head = it.split("<Variations>")[0]  # item-level SKU only, not variation SKUs
        out.append({
            "id": tag(it, "ItemID"),
            "title": tag(it, "Title") or "",
            "sku": tag(head, "SKU"),
            "nvar": len(re.findall(r"<Variation>", it)),
        })
    return out


def get_item(token, iid):
    """Fetch full item to read variation specifics + existing SKUs."""
    inner = (f"<ItemID>{iid}</ItemID>"
             f"<DetailLevel>ReturnAll</DetailLevel>"
             f"<IncludeItemSpecifics>true</IncludeItemSpecifics>")
    return trading("GetItem", token, inner)


def variation_specifics_xml(var_block):
    """Re-emit the <VariationSpecifics> exactly as returned so ReviseFixedPriceItem
    can key on the right variation."""
    m = re.search(r"<VariationSpecifics>.*?</VariationSpecifics>", var_block, re.S)
    return m.group(0) if m else ""


def seller_profiles_xml():
    """Assign our business policies to a live listing (Trading API). ProfileIDs
    are the same IDs the Sell Account API returned for our policies. Without this
    a listing created on per-item shipping fails migration with 25002."""
    return (
        "<SellerProfiles>"
        f"<SellerShippingProfile><ShippingProfileID>"
        f"{L.cfg('EBAY_FULFILLMENT_POLICY_ID', required=True)}"
        f"</ShippingProfileID></SellerShippingProfile>"
        f"<SellerPaymentProfile><PaymentProfileID>"
        f"{L.cfg('EBAY_PAYMENT_POLICY_ID', required=True)}"
        f"</PaymentProfileID></SellerPaymentProfile>"
        f"<SellerReturnProfile><ReturnProfileID>"
        f"{L.cfg('EBAY_RETURN_POLICY_ID', required=True)}"
        f"</ReturnProfileID></SellerReturnProfile>"
        "</SellerProfiles>"
    )


def ensure_sku_single(token, item, dry):
    sku = item["sku"] or slug(item["title"])
    sku_xml = "" if item["sku"] else f"<SKU>{sku}</SKU>"
    print(f"    SKU {sku}{' (existing)' if item['sku'] else ' (new)'} + assign policies")
    if dry:
        return sku
    inner = (f"<Item><ItemID>{item['id']}</ItemID>{sku_xml}"
             f"{seller_profiles_xml()}</Item>")
    xml = trading("ReviseFixedPriceItem", token, inner)
    ack = tag(xml, "Ack")
    if ack not in ("Success", "Warning"):
        print("    ReviseFixedPriceItem FAILED:")
        print("    " + (tag(xml, "LongMessage") or xml[:400]))
        return None
    return sku


def ensure_sku_variations(token, item, dry):
    xml = get_item(token, item["id"])
    var_blocks = re.findall(r"<Variation>(.*?)</Variation>", xml, re.S)
    if not var_blocks:
        print("    no variations found in GetItem")
        return None
    base = slug(item["title"], maxlen=30)
    revise_vars = []
    for i, vb in enumerate(var_blocks, 1):
        existing = tag(vb, "SKU")
        vspec = variation_specifics_xml(vb)
        vsku = existing or f"{base}-v{i:02d}"
        if existing:
            print(f"    var {i:02d} SKU already {existing}")
        else:
            print(f"    var {i:02d} set SKU -> {vsku}")
        revise_vars.append(f"<Variation>{vspec}<SKU>{vsku}</SKU></Variation>")
    parent_sku = item["sku"] or f"{base}-grp"
    parent_xml = "" if item["sku"] else f"<SKU>{parent_sku}</SKU>"
    print(f"    parent SKU {parent_sku} + assign policies + {len(revise_vars)} variation SKUs")
    if dry:
        return True
    inner = (f"<Item><ItemID>{item['id']}</ItemID>{parent_xml}{seller_profiles_xml()}"
             f"<Variations>{''.join(revise_vars)}</Variations></Item>")
    rxml = trading("ReviseFixedPriceItem", token, inner)
    ack = tag(rxml, "Ack")
    if ack not in ("Success", "Warning"):
        print("    ReviseFixedPriceItem FAILED:")
        print("    " + (tag(rxml, "LongMessage") or rxml[:600]))
        return None
    return True


def offer_id_for_sku(token, sku):
    """Fallback: look up the offer eBay created for this SKU."""
    ok, resp = L.api("GET", f"/sell/inventory/v1/offer?sku={sku}", token)
    offers = resp.get("offers", []) if ok else []
    return offers[0].get("offerId") if offers else None


def migrate(token, iid, sku, dry):
    """Return list of offerIds created (one per variation, or one for a single)."""
    if dry:
        print(f"    would migrate listingId {iid}")
        return []
    ok, resp = L.api("POST", "/sell/inventory/v1/bulk_migrate_listing", token,
                     {"requests": [{"listingId": iid}]})
    oids = []
    for r0 in resp.get("responses", []) or []:
        # single-variation: offers[]; multi-variation: inventoryItems[].offerId
        for o in (r0.get("offers", []) or []):
            if o.get("offerId"):
                oids.append(o["offerId"])
        for it in (r0.get("inventoryItems", []) or []):
            if it.get("offerId"):
                oids.append(it["offerId"])
    oids = list(dict.fromkeys(oids))  # dedupe, keep order
    if not oids and sku and isinstance(sku, str):
        oid = offer_id_for_sku(token, sku)
        if oid:
            oids = [oid]
    if not oids:
        print(f"    migrate: no offerId found; resp={str(resp)[:300]}")
    return oids


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--singles", action="store_true")
    ap.add_argument("--variations", action="store_true")
    ap.add_argument("--items", nargs="*", default=None)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-publish", action="store_true")
    args = ap.parse_args()

    token = L.mint_access_token()
    print(f"ENV {L.env_name()}  dry_run={args.dry_run}\n")

    items = get_active(token)
    # skip the already-migrated kit and anything already carrying our SKU scheme
    targets = []
    for it in items:
        if args.items is not None:
            if it["id"] in args.items:
                targets.append(it)
            continue
        if it["id"] == "158086617150":  # kit, already done
            continue
        if args.singles and it["nvar"] == 0:
            targets.append(it)
        elif args.variations and it["nvar"] > 0:
            targets.append(it)
    if not targets:
        sys.exit("no targets (use --singles / --variations / --items)")

    done_offers = []
    for it in targets:
        print(f"[{it['id']}] {it['title'][:50]}  ({it['nvar']} vars)")
        sku = None
        if it["nvar"] == 0:
            sku = ensure_sku_single(token, it, args.dry_run)
            ok = sku is not None
        else:
            ok = ensure_sku_variations(token, it, args.dry_run)
        if not ok:
            print("    -> SKU step failed, skipping\n")
            continue
        oids = migrate(token, it["id"], sku, args.dry_run)
        if not oids:
            print("    -> migrate step failed/skipped\n")
            continue
        print(f"    migrated -> {len(oids)} offer(s): {oids}")
        if not args.dry_run:
            for oid in oids:
                AP.apply(token, oid, publish=not args.no_publish)
        done_offers.extend(oids)
        print()

    print(f"\nDONE. offers touched: {done_offers}")


if __name__ == "__main__":
    main()
