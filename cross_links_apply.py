#!/usr/bin/env python3
"""cross_links_apply.py - inject the "You may also like" cross-link block into ONE live listing.

Owner-gated, ONE listing at a time (rehab velocity - no mass-revise). Reads the block from
docs/marketing/cross_link_blocks/<key>.html (run cross_links.py first), fetches the listing's
CURRENT description LIVE from eBay, injects the block idempotently, and PUTs it back.

Idempotent: the block is wrapped in <!--wb8-xlink-start--> / <!--wb8-xlink-end--> markers. Re-running
strips any prior marked region first, then appends the fresh block - never duplicates.

Single-SKU listings (offer + inventory_item): updates the offer listingDescription AND the
inventory_item product.description. Multi-variation listings (groupKey set - pro-dive / kids /
family): updates the inventory_item_group description.

SAFE BY DEFAULT:
    python cross_links_apply.py <key>            # dry-run: shows current desc length + injected result, no network write
    python cross_links_apply.py <key> --commit   # PUT the revised description LIVE (OWNER runs this)

<key> = a listings.json key, e.g. beach-dry-set-v3. Revising a live description is a public change,
so --commit is OWNER-only. NO em dashes anywhere (project rule).
"""
import json
import re
import sys
from pathlib import Path

import list as L

ROOT = Path(__file__).parent
LISTINGS = ROOT / "listings.json"
BLOCK_DIR = ROOT / "docs" / "marketing" / "cross_link_blocks"

START = "<!--wb8-xlink-start-->"
END = "<!--wb8-xlink-end-->"


def strip_prior(desc):
    """Remove any previously injected marker region (idempotency)."""
    return re.sub(re.escape(START) + r".*?" + re.escape(END), "", desc, flags=re.DOTALL).rstrip()


def inject(desc, block):
    return f"{strip_prior(desc)}\n{START}{block}{END}"


def load_listing(key):
    data = json.loads(LISTINGS.read_text(encoding="utf-8"))
    for lst in data["listings"]:
        if lst["key"] == key:
            return lst
    sys.exit(f"key {key!r} not in listings.json. Valid: "
             + ", ".join(x["key"] for x in data["listings"]))


def main():
    args = sys.argv[1:]
    commit = "--commit" in args
    keys = [a for a in args if not a.startswith("--")]
    if len(keys) != 1:
        sys.exit("usage: python cross_links_apply.py <key> [--commit]")
    key = keys[0]

    block_path = BLOCK_DIR / f"{key}.html"
    if not block_path.exists():
        sys.exit(f"Missing {block_path}. Run: python cross_links.py")
    block = block_path.read_text(encoding="utf-8").strip()

    lst = load_listing(key)
    group_key = lst.get("groupKey") or ""
    sku = lst["tiers"][0]["skus"][0]
    offer_id = lst["tiers"][0]["offers"][0]
    mode = "COMMIT (LIVE revise)" if commit else "DRY-RUN"
    print(f"ENV {L.env_name()}  mode={mode}")
    print(f"key {key}  item {lst['itemId']}  {'GROUP ' + group_key if group_key else 'single-SKU ' + sku}")

    token = L.mint_access_token()

    if group_key:
        ok, grp = L.api("GET", f"/sell/inventory/v1/inventory_item_group/{group_key}", token)
        if not ok:
            sys.exit("Stopped: could not GET inventory_item_group.")
        cur = grp.get("description", "") or ""
        new = inject(cur, block)
        print(f"  group description {len(cur)} -> {len(new)} chars")
        if not commit:
            print("\nDRY-RUN. Would PUT inventory_item_group with injected description. No write.")
            return
        grp["description"] = new
        ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item_group/{group_key}", token, grp)
        if not ok:
            sys.exit("PUT inventory_item_group failed.")
        print("  OK group description revised LIVE.")
        return

    # single-SKU: offer listingDescription (buyer-visible) + inventory_item product.description
    ok, off = L.api("GET", f"/sell/inventory/v1/offer/{offer_id}", token)
    if not ok:
        sys.exit("Stopped: could not GET offer.")
    cur_off = off.get("listingDescription", "") or ""
    new_off = inject(cur_off, block)
    ok2, it = L.api("GET", f"/sell/inventory/v1/inventory_item/{sku}", token)
    prod = it.get("product", {}) if ok2 else {}
    cur_it = prod.get("description", "") or ""
    new_it = inject(cur_it, block)
    print(f"  offer listingDescription {len(cur_off)} -> {len(new_off)} chars")
    print(f"  inventory_item description {len(cur_it)} -> {len(new_it)} chars")

    if not commit:
        print("\nDRY-RUN. Would PUT offer + inventory_item with injected description. No write.")
        return

    off["listingDescription"] = new_off
    ok, _ = L.api("PUT", f"/sell/inventory/v1/offer/{offer_id}", token, off)
    if not ok:
        sys.exit("PUT offer failed.")
    if prod and cur_it:  # only touch inventory_item if it actually carries a description
        prod["description"] = new_it
        it["product"] = prod
        ok2, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{sku}", token, it)
        print(f"  {'OK' if ok2 else 'WARN'} inventory_item description "
              f"{'revised' if ok2 else 'NOT updated (offer already live-revised)'}")
    else:
        print("  (inventory_item has no description - offer listingDescription is buyer-visible, skipped)")
    print("  OK offer description revised LIVE.")


if __name__ == "__main__":
    main()
