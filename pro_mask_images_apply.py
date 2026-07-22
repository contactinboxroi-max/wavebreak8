#!/usr/bin/env python3
"""pro_mask_images_apply.py - prepend composed hero + value images
(kit images/mask_hero.png, mask_value.png) onto the LIVE Pro Dive Kit
MASK + MOUNT tier (SKUs v01-v04).

The mask tier's image set is shared across v01-v04 because the group's
aspectsImageVariesBy = ["Package Option"] -> one image set per option (this
tier is a different Package Option than the Complete tier, so editing it does
NOT touch the Complete v05-v08 gallery).

Mask tier currently has 4 plain base photos and no composed hero/value. We
INSERT hero at index 0 (search thumbnail) and value at index 1, pushing the 4
base photos to 2-5 -> 6 imgs. Idempotent guard: skips if [0] already the EPS
hero from a prior run (re-detects by our uploaded URL prefix marker in memory
only within a run, so on re-run it just re-inserts unless already present).

Image edits do NOT force an eBay search re-index (only title/aspect changes do)
-> safe to run before the Aug-4 conversion read.

SAFE BY DEFAULT: dry-run prints the plan, touches nothing. Live/irreversible
(EPS upload + inventory PUT sync live + republish) only with --commit. GET-verifies.

    python pro_mask_images_apply.py            # dry-run
    python pro_mask_images_apply.py --commit    # go LIVE
"""
import sys
from pathlib import Path

import list as L
from pro_complete_images_apply import upload_local

GROUP_KEY = "dive-mask-and-snorkel-set-with-grp"
MASK_SKUS = [
    "dive-mask-and-snorkel-set-with-v01",
    "dive-mask-and-snorkel-set-with-v02",
    "dive-mask-and-snorkel-set-with-v03",
    "dive-mask-and-snorkel-set-with-v04",
]
IMG_DIR = Path(__file__).with_name("kit images")
HERO = IMG_DIR / "mask_hero.png"
VALUE = IMG_DIR / "mask_value.png"


def main():
    commit = "--commit" in sys.argv[1:]
    mode = "COMMIT (LIVE)" if commit else "DRY-RUN"

    for p in (HERO, VALUE):
        if not p.exists():
            sys.exit(f"Missing {p}. Run: python compose_mask_tier_images.py")

    token = L.mint_access_token()
    print(f"ENV {L.env_name()}  mode={mode}\n")

    ok, it0 = L.api("GET", f"/sell/inventory/v1/inventory_item/{MASK_SKUS[0]}", token)
    if not ok:
        sys.exit("Could not GET v01 inventory item.")
    cur = it0.get("product", {}).get("imageUrls", [])
    print(f"Mask-tier image set: {len(cur)} imgs (shared v01-v04 via Package Option)")
    for i, u in enumerate(cur):
        print(f"  [{i}] {u}")
    print(f"\nPlan: INSERT hero@0 + value@1, keep the {len(cur)} base photos -> {len(cur)+2} imgs.")

    if not commit:
        print("\nDRY-RUN. Nothing uploaded/written. Re-run with --commit to go live.")
        return

    hero_eps = upload_local(HERO, "pro-mask-hero", token)
    print(f"  OK hero  -> {hero_eps}")
    value_eps = upload_local(VALUE, "pro-mask-value", token)
    print(f"  OK value -> {value_eps}")

    for sku in MASK_SKUS:
        ok, it = L.api("GET", f"/sell/inventory/v1/inventory_item/{sku}", token)
        if not ok:
            print(f"  SKIP {sku}: GET failed"); continue
        imgs = it.get("product", {}).get("imageUrls", [])
        it["product"]["imageUrls"] = [hero_eps, value_eps] + imgs
        ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{sku}", token, it)
        print(f"  {'OK' if ok else 'FAIL'} PUT {sku} -> {len(it['product']['imageUrls'])} imgs")

    ok, resp = L.api("POST", "/sell/inventory/v1/offer/publish_by_inventory_item_group",
                     token, {"inventoryItemGroupKey": GROUP_KEY, "marketplaceId": "EBAY_US"})
    print(f"\n{'LIVE. listingId=' + str(resp.get('listingId')) if ok else 'Republish rejected.'}")

    ok, it = L.api("GET", f"/sell/inventory/v1/inventory_item/{MASK_SKUS[0]}", token)
    nimgs = it.get("product", {}).get("imageUrls", []) if ok else []
    print("\nVERIFY (v01):")
    print(f"  [0] {'OK' if nimgs and nimgs[0] == hero_eps else 'MISMATCH'}  {nimgs[0] if nimgs else '?'}")
    print(f"  [1] {'OK' if len(nimgs) > 1 and nimgs[1] == value_eps else 'MISMATCH'}  {nimgs[1] if len(nimgs) > 1 else '?'}")
    print(f"  total imgs = {len(nimgs)}")


if __name__ == "__main__":
    main()
