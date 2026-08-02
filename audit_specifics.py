#!/usr/bin/env python3
"""audit_specifics.py - READ-ONLY. Item-aspect coverage across tracked listings.

READ THIS BEFORE TRUSTING ANY ASPECT AUDIT. Trading GetItem does NOT project
Inventory-API aspects into <ItemSpecifics>. On an Inventory-API listing the
element is absent entirely, so a GetItem-based audit reports "HAVE (0)" for
every listing and looks like a store-wide catastrophe. It is a projection gap,
not a missing aspect. This script had that bug and reported zero aspects on
2026-08-02 while the live listings carried 8 to 11 each. Aspects live on the
INVENTORY ITEM (product.aspects), so that is what this reads.

Second trap, same day: on a MULTI-VARIATION listing the aspects are SPLIT. The
per-SKU inventory item holds only the variation axes and the item GROUP holds
every shared descriptive aspect. Reading just the SKU reported 1-2 aspects on
three perfectly healthy listings. This merges item + group.

The old version also called GetCategorySpecifics to diff against eBay's
recommended aspect list. That call is Akamai-blocked on this account (returns
an HTML page, Ack=None), same as GetCategoryFeatures and GetSuggestedCategories.
So there is no authoritative "recommended" list available here. Instead this
compares each listing against the union of aspect names used across the store,
which surfaces outliers without inventing an authority we cannot query.

Targets are resolved from listings.json, never hardcoded. The previous
hardcoded map still pointed at the ENDED Beach v3.

    python audit_specifics.py
"""
import json
import sys
import time
from pathlib import Path

import list as L

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

HERE = Path(__file__).parent


def skus_for(row):
    """Every SKU behind a listing, across all tiers."""
    out = []
    for t in row.get("tiers") or []:
        out.extend(t.get("skus") or [])
    return out


def _get(path, token):
    """GET with one retry. eBay returns a transient 25001 'system error' here;
    on 2026-08-02 it hit exactly one SKU and, before this retry existed, was
    rendered as '0 aspects' - a read failure wearing the costume of a real gap.
    Returns None only when the read genuinely could not be completed."""
    for _ in range(2):
        ok, d = L.api("GET", path, token)
        if ok:
            return d or {}
        time.sleep(1.5)
    return None


def aspects_for(sku, token):
    d = _get(f"/sell/inventory/v1/inventory_item/{sku}", token)
    if d is None:
        return None
    return (d.get("product") or {}).get("aspects") or {}


def group_aspects_for(group_key, token):
    d = _get(f"/sell/inventory/v1/inventory_item_group/{group_key}", token)
    if d is None:
        return None
    return d.get("aspects") or {}


def main():
    data = json.loads((HERE / "listings.json").read_text(encoding="utf-8"))
    rows = data["listings"] if isinstance(data, dict) else data
    token = L.mint_access_token()

    print(f"ENV {L.env_name()}  item-aspect coverage (source: Inventory API)\n")

    found = {}
    src = {}
    for row in rows:
        key = row.get("key") or row.get("itemId")
        skus = skus_for(row)
        if not skus:
            found[key] = None
            continue
        # A multi-variation listing splits its aspects across TWO resources: the
        # per-SKU inventory item carries the variation axes (Capacity, Color) and
        # the GROUP carries every shared descriptive aspect. Reading only the SKU
        # reports 1-2 aspects on a healthy listing and looks like a gap.
        item = aspects_for(skus[0], token)
        grp = row.get("groupKey")
        g = group_aspects_for(grp, token) if grp else {}
        if item is None or g is None:
            # Never let a failed read masquerade as an empty aspect set.
            found[key] = None
            continue
        merged = dict(item)
        merged.update(g)
        src[key] = f"item+group({len(item)}+{len(g)})" if grp else f"item({len(item)})"
        found[key] = merged

    universe = set()
    for asp in found.values():
        if asp:
            universe |= set(asp)

    print(f"{'LISTING':<28}{'N':>3}  {'SOURCE':<18}ASPECTS")
    print("-" * 130)
    for key, asp in found.items():
        if asp is None:
            print(f"{key[:27]:<28}{'?':>3}  (could not read inventory item)")
            continue
        names = ", ".join(sorted(asp))
        print(f"{key[:27]:<28}{len(asp):>3}  {src.get(key, ''):<18}{names[:80]}")

    # Diffing against the full union is useless noise: it flags Battery Type on
    # every listing that is not a torch. Only aspects most listings carry are
    # plausibly cross-category, so those are the ones whose absence means
    # something.
    #
    # ALIASES MATTER MORE THAN THEY LOOK. eBay names the same idea differently
    # per category: cat 74051 calls it "Sport", the outdoor cats call it
    # "Sport/Activity". Unfolded, that printed pool-swim-kit as missing an
    # aspect it has carried since launch. Same for Country of Origin vs
    # Country/Region of Manufacture.
    ALIAS = {"Country/Region of Manufacture": "Country of Origin",
             "Sport": "Sport/Activity"}
    live = [(k, {ALIAS.get(n, n) for n in a}) for k, a in found.items() if a]
    counts = {}
    for _, names in live:
        for n in names:
            counts[n] = counts.get(n, 0) + 1
    common = {n for n, c in counts.items() if c >= len(live) * 0.6}

    print(f"\n\nGAPS vs the {len(common)} aspects most of the store carries")
    print("(store-relative, NOT eBay's recommended list - that call is blocked here)")
    print(f"common set: {', '.join(sorted(common))}")
    print("TREAT EVERY LINE BELOW AS A QUESTION, NOT A FINDING. Aspect names are")
    print("CATEGORY-specific, so a store-wide diff produces false positives. On")
    print("2026-08-02 all four flagged gaps turned out to be non-gaps: two were")
    print("alias mismatches, one (Sport/Activity on fishing-tool-kit) is an aspect")
    print("cat 179997 does not use at all, and one was a deliberate split (Adult")
    print("Color + Kids Color). Before filling anything, GetItem-tally live comps")
    print("in that leaf to see whether the category even uses the name.")
    print("-" * 120)
    for key, names in live:
        missing = sorted(common - names)
        flag = "OK" if not missing else f"missing {len(missing)}"
        print(f"{key[:27]:<28}{flag:<12} {', '.join(missing)[:76]}")


if __name__ == "__main__":
    main()
