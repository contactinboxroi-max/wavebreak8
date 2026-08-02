#!/usr/bin/env python3
"""title_apply.py - SEO title rewrite for the low-traffic listings, ONE at a time.

WHY: baseline traffic (2026-07-21) shows the 4 non-Pro-Dive listings near-invisible
in eBay search (Beach 1 impr, Kids 6, Care 8, Family 14). Titles are the primary
surfacing lever. Pro Dive (196 impr) is DELIBERATELY excluded here: it's the only
listing with a live conversion window (depth-pass guarantee just added) and a title
change forces a search re-index -> brief rank dip that would confound the Aug-4 read.

Title lives:
  - multi-variation listing -> inventory_item_group.title  (kids, family)
  - single-SKU listing       -> inventory_item.product.title (care, beach)

Inventory PUT syncs to the LIVE listing and keeps the SAME ItemID (group/item edit,
not a relist) -> Promoted Listings enrollment stays intact, no re-add needed. But a
rejected PUT can persist to the record while failing live sync -> ALWAYS GET-verify.

Rehab-velocity rule: ONE listing per invocation, deliberate. Owner runs --commit.

Usage:
    python title_apply.py kids                 # dry-run (default)
    python title_apply.py kids --commit        # PUT live, then GET-verify
    python title_apply.py {kids|family|care|beach}
"""
import argparse
import json
import sys

import list as L

# target -> how to reach it. New SEO titles all <= 80 chars (eBay cap).
TARGETS = {
    "kids": {
        "kind": "group", "key": "kids-snorkel-set-grp", "itemId": "158091394019",
        "title": "Kids Snorkel Set Diving Mask Dry Snorkel Anti-Fog Boys Girls Youth Swim Goggles",
    },
    "family": {
        "kind": "group", "key": "family-snorkel-bundle-grp", "itemId": "158092139802",
        "title": "Family Snorkel Set Bundle Adult Kids 2 Pack Diving Mask Dry Snorkel GoPro Mount",
    },
    "care": {
        "kind": "item", "sku": "KIT-snorkel-care-kit", "itemId": "158086617150",
        "title": "Snorkel Care Kit Anti-Fog Spray Silicone Mouthpiece Strap Keeper Diving Gear",
    },
    # Repointed 2026-07-30. Was aimed at the v1 6L kit (KIT-beach-dry-kit / 158098978138),
    # which was ENDED and replaced by Beach Dry Set v3. The v1 inventory record still
    # resolves on GET, so the stale target looked healthy and would have edited a dead
    # listing. Title below is what is already live on v3 -> runs as "No change needed"
    # until someone deliberately rewrites it.
    "beach": {
        "kind": "item", "sku": "KIT-beach3-set", "itemId": "158106701694",
        "title": "Waterproof Beach Dry Set 12L Bag + Floating Phone Pouch + Cash Card Pouch Kayak",
    },
    # Winter-season keyword shift (2026-07-30). Drops "Bags" + "2-20L" (redundant with
    # "5 Nesting" and "20L"), buys room for Ski + Snowboard. Same product, same ItemID.
    "drybag": {
        "kind": "item", "sku": "KIT-adv-drybag", "itemId": "158121294734",
        "title": "Waterproof Dry Bag Set 20L + 5 Nesting Floating Phone Pouch Kayak Ski Snowboard",
    },
}


def get_current(t, tok):
    """Return (record, old_title, put_path). record is the full body to re-PUT."""
    if t["kind"] == "group":
        path = f"/sell/inventory/v1/inventory_item_group/{t['key']}"
        ok, rec = L.api("GET", path, tok)
        if not ok:
            sys.exit("Stopped: GET group failed.")
        return rec, (rec.get("title") or ""), path
    else:
        path = f"/sell/inventory/v1/inventory_item/{t['sku']}"
        ok, rec = L.api("GET", path, tok)
        if not ok:
            sys.exit("Stopped: GET item failed.")
        return rec, ((rec.get("product") or {}).get("title") or ""), path


def set_title(t, rec, new):
    if t["kind"] == "group":
        rec["title"] = new
    else:
        rec.setdefault("product", {})["title"] = new
    return rec


def drop_bad_weight(t, rec):
    """Drop stale/invalid packageWeightAndSize before PUT.

    Bulk migration left some inventory items at weight 0.0 POUND, which the
    Inventory API rejects on write with 25709 "Invalid value for weight.value."
    even when the title is the only field changing. These listings are FLAT_RATE
    free ship, so the block is not needed. Items only (groups carry no weight).
    """
    if t["kind"] != "item":
        return
    pw = rec.get("packageWeightAndSize")
    if not pw:
        return
    wv = (pw.get("weight") or {}).get("value")
    if not wv or float(wv) <= 0:
        rec.pop("packageWeightAndSize", None)
        print(f"  (dropped invalid packageWeightAndSize weight={wv} to avoid 25709)")


def read_title(t, rec):
    if t["kind"] == "group":
        return rec.get("title") or ""
    return (rec.get("product") or {}).get("title") or ""


def main():
    ap = argparse.ArgumentParser(description="SEO title rewrite (one listing at a time)")
    ap.add_argument("target", choices=sorted(TARGETS.keys()), help="which listing")
    ap.add_argument("--commit", action="store_true", help="PUT live (else dry-run)")
    args = ap.parse_args()

    t = TARGETS[args.target]
    new = t["title"]
    if len(new) > 80:
        sys.exit(f"New title {len(new)} > 80: {new!r}")

    if L.env_name() != "production":
        print(f"WARN env={L.env_name()} (expected production).")

    tok = L.mint_access_token()
    rec, old, path = get_current(t, tok)

    print(f"TARGET  {args.target}  (ItemID {t['itemId']}, {t['kind']})")
    print(f"OLD ({len(old)}): {old}")
    print(f"NEW ({len(new)}): {new}")

    if old == new:
        print("No change needed - title already live.")
        return

    if not args.commit:
        print("\n--- DRY RUN. --commit to PUT live. ---")
        return

    rec = set_title(t, rec, new)
    drop_bad_weight(t, rec)
    ok, resp = L.api("PUT", path, tok, rec)
    if not ok:
        print(json.dumps(resp, ensure_ascii=False)[:800])
        sys.exit("Stopped: PUT failed.")

    # GET-verify against the LIVE record
    ok2, rec2 = L.api("GET", path, tok)
    if not ok2:
        sys.exit("PUT ok but GET-verify failed - check listing manually.")
    live = read_title(t, rec2)
    print("\nGET-VERIFY:")
    print(f"  live title: {live}")
    print("  MATCH exact:", live == new)
    if live == new:
        print(f"\nDONE. New title live on ItemID {t['itemId']}.")
        print("Inventory edit keeps same ItemID -> Promoted enrollment intact. Verify in "
              "Seller Hub; if a NEW ItemID was minted, re-add to Promoted Listings @ 4%.")
    else:
        sys.exit("VERIFY MISMATCH - inspect live listing.")


if __name__ == "__main__":
    main()
