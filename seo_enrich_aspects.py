#!/usr/bin/env python3
"""seo_enrich_aspects.py - backfill MISSING eBay item specifics (aspects) on live
listings for search surfacing. eBay uses item specifics as search facets, so thin
specifics = fewer filter/query matches = less free impression eligibility.

MULTI-VARIATION FIX (2026-07-25): shared item specifics on a grouped listing render
from inventory_item_GROUP.aspects, NOT from each per-SKU inventory_item (those only
carry the variation-axis values, e.g. Color / Package Option). The prior version PUT
the merged aspects onto every member SKU -> writes never surfaced on the live listing.
This version, for kind=="group", GETs the inventory_item_group, merges into its
`aspects`, PUTs the whole group body back, then republishes the group.

Single listings: PUT the inventory_item.product.aspects, then republish its offer.

Merge is NON-DESTRUCTIVE: a key already present is left untouched (never clobbered),
and variation-axis aspects are never touched (they live per-SKU / in variesBy).

REHAB VELOCITY: one listing per run. Pass a target NAME (substring, case-insensitive)
to scope the run to a single listing. No name = list the targets and exit.

SAFE BY DEFAULT: dry-run shows current vs merged aspects, writes nothing. Live sync
(inventory PUT + republish) only with --commit. Owner runs --commit.

    python seo_enrich_aspects.py                       # list targets
    python seo_enrich_aspects.py "Pro Dive"            # dry-run one listing
    python seo_enrich_aspects.py "Pro Dive" --commit   # merge + republish LIVE
"""
import sys

import list as L

# Material was MISSING on all 7 (audit 2026-07-25) -> add per-listing below.
# Merge never clobbers, so listing-specific values win where already set.

TARGETS = [
    {
        "name": "Pro Dive Kit",
        "kind": "group",
        "groupKey": "dive-mask-and-snorkel-set-with-grp",
        # weakest specifics in store (only Brand/Country/Size) AND only listing
        # with real traffic -> highest-leverage fill.
        "add": {
            "Type": ["Snorkel Set"],
            "MPN": ["Does Not Apply"],
            "Sport/Activity": ["Snorkeling", "Scuba Diving", "Freediving"],
            "Department": ["Unisex Adult"],
            "Material": ["Silicone", "Tempered Glass"],
            "Features": ["Anti-Fog", "Dry-Top Snorkel", "GoPro Mount Compatible"],
            "Bundle Listing": ["Yes"],
        },
    },
    {
        "name": "Kids Snorkel Set",
        "kind": "group",
        "groupKey": "kids-snorkel-set-grp",
        "add": {
            "Sport/Activity": ["Snorkeling", "Swimming"],
            "Department": ["Boys & Girls"],
            "Material": ["Silicone", "Tempered Glass"],
            "MPN": ["Does Not Apply"],
            "Bundle Listing": ["Yes"],
            "Features": ["Anti-Fog", "Dry-Top Snorkel"],
        },
    },
    {
        "name": "Family Snorkel Bundle",
        "kind": "group",
        "groupKey": "family-snorkel-bundle-grp",
        "add": {
            "Sport/Activity": ["Snorkeling", "Swimming"],
            "Department": ["Unisex Adult"],
            "Material": ["Silicone", "Tempered Glass"],
            "MPN": ["Does Not Apply"],
            "Bundle Listing": ["Yes"],
            "Features": ["Anti-Fog", "Dry-Top Snorkel", "GoPro Mount Compatible"],
        },
    },
    {
        "name": "Snorkel Care Kit",
        "kind": "single",
        "sku": "KIT-snorkel-care-kit",
        "offerId": "208951241011",
        "add": {
            "Color": ["Green"],
            "Material": ["Silicone"],
            "Sport/Activity": ["Snorkeling", "Scuba Diving", "Freediving"],
            "Features": ["Anti-Fog", "Cleaning Kit"],
            "Number of Items in Set": ["3"],
        },
    },
    {
        "name": "Beach Dry Set",
        "kind": "single",
        "sku": "KIT-beach3-set",
        "offerId": "212826159011",
        "add": {
            "Capacity": ["12 L"],
            "Material": ["Nylon", "TPU"],
            "Department": ["Unisex Adult"],
        },
    },
    {
        "name": "Dive Navigation Kit",
        "kind": "single",
        "sku": "KIT-dive-nav-kit",
        "offerId": "214653726011",
        "add": {
            "Color": ["Black"],
            "Material": ["Plastic"],
            "Department": ["Unisex Adult"],
        },
    },
    {
        "name": "Cruise Essentials Kit",
        "kind": "single",
        "sku": "KIT-cruise-kit",
        "offerId": "215442472011",
        "add": {
            "Material": ["Silicone", "Nylon"],
            "Number of Items in Set": ["5"],
            "Sport/Activity": ["Travel", "Cruise"],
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


def _drop_bad_weight(it):
    """Drop stale/invalid packageWeightAndSize (bulk migration left some at 0.0
    POUND -> 25709 on PUT). These listings are FLAT_RATE free ship -> not needed."""
    pw = it.get("packageWeightAndSize")
    if pw:
        wv = (pw.get("weight") or {}).get("value")
        if not wv or float(wv) <= 0:
            it.pop("packageWeightAndSize", None)
            print(f"      (dropped invalid packageWeightAndSize weight={wv})")


def enrich_single(sku, add, token, commit):
    ok, it = L.api("GET", f"/sell/inventory/v1/inventory_item/{sku}", token)
    if not ok:
        print(f"    SKIP {sku}: GET failed -> {it}")
        return False
    prod = it.setdefault("product", {})
    cur = prod.get("aspects", {}) or {}
    new, added = merge_aspects(cur, add)
    print(f"    {sku}: have [{', '.join(sorted(cur))}]")
    print(f"      +add [{', '.join(added) or 'none (already complete)'}]")
    if not commit or not added:
        return True
    prod["aspects"] = new
    _drop_bad_weight(it)
    ok, resp = L.api("PUT", f"/sell/inventory/v1/inventory_item/{sku}", token, it)
    print(f"      {'OK' if ok else 'FAIL -> ' + str(resp)} PUT {sku}")
    return ok


def enrich_group(group_key, add, token, commit):
    """Shared specifics live on the GROUP, not the member SKUs."""
    ok, g = L.api("GET", f"/sell/inventory/v1/inventory_item_group/{group_key}", token)
    if not ok:
        print(f"    SKIP group {group_key}: GET failed -> {g}")
        return False
    cur = g.get("aspects", {}) or {}
    new, added = merge_aspects(cur, add)
    print(f"    group {group_key}: have [{', '.join(sorted(cur))}]")
    print(f"      +add [{', '.join(added) or 'none (already complete)'}]")
    if not commit or not added:
        return True
    g["aspects"] = new
    ok, resp = L.api("PUT", f"/sell/inventory/v1/inventory_item_group/{group_key}", token, g)
    print(f"      {'OK' if ok else 'FAIL -> ' + str(resp)} PUT group {group_key}")
    return ok


def republish(t, token):
    if t["kind"] == "group":
        ok, resp = L.api("POST", "/sell/inventory/v1/offer/publish_by_inventory_item_group",
                         token, {"inventoryItemGroupKey": t["groupKey"], "marketplaceId": "EBAY_US"})
    else:
        ok, resp = L.api("POST", f"/sell/inventory/v1/offer/{t['offerId']}/publish", token)
    if ok:
        print(f"    republished listingId={resp.get('listingId')}")
    else:
        print(f"    republish FAILED -> {resp}")
    return ok


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    commit = "--commit" in sys.argv[1:]

    if not args:
        print("Pass a target NAME to scope the run (one listing at a time). Targets:")
        for t in TARGETS:
            print(f"  - {t['name']}  ({t['kind']})")
        return

    q = args[0].lower()
    matches = [t for t in TARGETS if q in t["name"].lower()]
    if len(matches) != 1:
        print(f"'{args[0]}' matched {len(matches)} targets: "
              f"{', '.join(m['name'] for m in matches) or '(none)'}. Be specific.")
        return
    t = matches[0]

    mode = "COMMIT (LIVE)" if commit else "DRY-RUN"
    token = L.mint_access_token()
    print(f"ENV {L.env_name()}  mode={mode}\n")
    print(f"== {t['name']}  ({t['kind']})")

    if t["kind"] == "group":
        ok = enrich_group(t["groupKey"], t["add"], token, commit)
    else:
        ok = enrich_single(t["sku"], t["add"], token, commit)

    if commit:
        if ok:
            republish(t, token)
        else:
            print("    write failed -> skipping republish.")
    else:
        print("\nDRY-RUN. Nothing written. Re-run with --commit to merge + republish live.")


if __name__ == "__main__":
    main()
