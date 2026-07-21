#!/usr/bin/env python3
"""seo_enrich_aspects.py - backfill MISSING eBay item specifics (aspects) on live
listings for search surfacing. eBay uses item specifics as search filters, so thin
specifics = fewer filter matches = less free traffic.

Audit (2026-07-17) found the flagship Pro Dive Kit carrying only Color + Package
Option, Snorkel Care only Brand/Country/MPN. This merges a set of safe, well-known
specifics WITHOUT overwriting anything already present and WITHOUT touching the
variation-axis aspects (Color, Package Option) that eBay maps SKUs by.

Grouped listings: PUT each member inventory_item, then republish the group.
Single listings: PUT the inventory_item, then republish its offer.

SAFE BY DEFAULT: dry-run shows current vs merged aspects, writes nothing. Live
(inventory PUT syncs live + republish) only with --commit. Owner runs --commit.

    python seo_enrich_aspects.py            # dry-run: show adds per SKU
    python seo_enrich_aspects.py --commit    # merge + republish LIVE
"""
import sys

import list as L

# additions are MERGED: a key already on the item is left untouched (never clobbered).
COMMON = {
    "Sport/Activity": ["Snorkeling"],
    "Department": ["Unisex Adult"],
    "Country/Region of Manufacture": ["China"],
}

TARGETS = [
    {
        "name": "Pro Dive Kit",
        "kind": "group",
        "groupKey": "dive-mask-and-snorkel-set-with-grp",
        "skus": [f"dive-mask-and-snorkel-set-with-v0{i}" for i in range(1, 9)],
        "add": {
            "Brand": ["Unbranded"],
            "MPN": ["Does Not Apply"],
            "Type": ["Snorkel Set"],
            **COMMON,
        },
    },
    {
        "name": "Snorkel Care Kit",
        "kind": "single",
        "sku": "KIT-snorkel-care-kit",
        "offerId": "208951241011",
        "add": {
            "Type": ["Snorkel Accessory Kit"],
            "Bundle Listing": ["Yes"],
            "Sport/Activity": ["Snorkeling", "Scuba Diving", "Freediving"],
            "Department": ["Unisex Adult"],
            "Features": ["Anti-Fog", "Cleaning Kit"],
            "Color": ["Green"],
            "Number of Items in Set": ["3"],
        },
    },
    {
        "name": "Kids Snorkel Set",
        "kind": "group",
        "groupKey": "kids-snorkel-set-grp",
        "skus": [f"kids-snorkel-v0{i}" for i in range(1, 5)],
        "add": {
            "Sport/Activity": ["Snorkeling", "Swimming"],
            "Department": ["Boys & Girls"],
            "Type": ["Snorkel Set"],
            "Brand": ["Unbranded"],
            "MPN": ["Does Not Apply"],
            "Bundle Listing": ["Yes"],
            "Age Level": ["Kids"],
            "Features": ["Anti-Fog", "Dry-Top Snorkel"],
        },
    },
    {
        "name": "Beach Dry Kit",
        "kind": "single",
        "sku": "KIT-beach-dry-kit",
        "offerId": "210886499011",
        "add": {
            "Type": ["Dry Bag"],
            "Bundle Listing": ["Yes"],
            "Brand": ["Unbranded"],
            "MPN": ["Does Not Apply"],
            "Capacity": ["6 L"],
            "Waterproof": ["Yes"],
            "Sport/Activity": ["Kayaking", "Swimming", "Boating", "Beach"],
            "Department": ["Unisex Adult"],
            "Features": ["Waterproof", "Floating", "Roll-Top Closure"],
            "Country/Region of Manufacture": ["China"],
        },
    },
]


def merge_aspects(cur, add):
    """Return (new_aspects, added_keys). Never overwrites an existing key."""
    new = dict(cur)
    added = []
    for k, v in add.items():
        if k not in new:
            new[k] = v
            added.append(k)
    return new, added


def enrich_sku(sku, add, token, commit):
    ok, it = L.api("GET", f"/sell/inventory/v1/inventory_item/{sku}", token)
    if not ok:
        print(f"    SKIP {sku}: GET failed")
        return False
    prod = it.setdefault("product", {})
    cur = prod.get("aspects", {}) or {}
    new, added = merge_aspects(cur, add)
    print(f"    {sku}: have [{', '.join(sorted(cur))}]  +add [{', '.join(added) or 'none'}]")
    if not commit or not added:
        return True
    prod["aspects"] = new
    # drop a stale/invalid packageWeightAndSize (bulk-migration left some at 0.0
    # POUND -> error 25709 on PUT). These listings are FLAT_RATE free ship, so
    # weight/dims are not needed anyway.
    pw = it.get("packageWeightAndSize")
    if pw:
        wv = (pw.get("weight") or {}).get("value")
        if not wv or float(wv) <= 0:
            it.pop("packageWeightAndSize", None)
            print(f"      (dropped invalid packageWeightAndSize weight={wv})")
    ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{sku}", token, it)
    print(f"      {'OK' if ok else 'FAIL'} PUT {sku}")
    return ok


def main():
    commit = "--commit" in sys.argv[1:]
    mode = "COMMIT (LIVE)" if commit else "DRY-RUN"
    token = L.mint_access_token()
    print(f"ENV {L.env_name()}  mode={mode}\n")

    for t in TARGETS:
        print(f"== {t['name']}  ({t['kind']})")
        skus = t["skus"] if t["kind"] == "group" else [t["sku"]]
        all_ok = True
        for sku in skus:
            all_ok = enrich_sku(sku, t["add"], token, commit) and all_ok

        if not commit:
            continue
        if not all_ok:
            print("    WARN some items failed - skipping republish for this listing.")
            continue
        # republish so the new specifics go live
        if t["kind"] == "group":
            ok, resp = L.api("POST", "/sell/inventory/v1/offer/publish_by_inventory_item_group",
                             token, {"inventoryItemGroupKey": t["groupKey"], "marketplaceId": "EBAY_US"})
            print(f"    {'republished listingId=' + str(resp.get('listingId')) if ok else 'republish FAILED'}")
        else:
            ok, resp = L.api("POST", f"/sell/inventory/v1/offer/{t['offerId']}/publish", token)
            print(f"    {'republished listingId=' + str(resp.get('listingId')) if ok else 'republish FAILED'}")

    if not commit:
        print("\nDRY-RUN. Nothing written. Re-run with --commit to merge + republish live.")


if __name__ == "__main__":
    main()
