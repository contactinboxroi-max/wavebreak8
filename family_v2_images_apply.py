#!/usr/bin/env python3
"""family_v2_images_apply.py - swap the fixed family hero + value composites into the
LIVE Family Snorkel Bundle v2 (multi-variation group, ItemID 158092139802).

WHY: the v1-era hero/value banners carried em dashes (project rule: NO em dashes in
ANY buyer-visible output). compose_family_images.py was corrected and the PNGs
recomposed; this pushes the corrected images live. The gallery is SHARED across every
color combo (aspectsImageVariesBy omitted), stored as family_bundle_v2.json
sharedGalleryEps ([0]=hero, [1]=value, [2:]=raw photos). We:

  1) EPS-host the 2 corrected local PNGs (raw multipart UploadSiteHostedPictures).
  2) new gallery = [hero_eps, value_eps] + sharedGalleryEps[2:]  (raw photos kept).
  3) GET each combo inventory_item + the group, replace imageUrls, PUT (preserves
     variations/aspects/variesBy).
  4) publish_by_inventory_item_group  (republish the live group with new gallery).
  5) rewrite sharedGalleryEps[0:2] in family_bundle_v2.json so future rebuilds stay correct.

SAFE BY DEFAULT: dry-run prints the plan, touches nothing. --commit is live +
irreversible (EPS upload + inventory PUT sync live + republish). OWNER runs --commit.

    python family_v2_images_apply.py            # dry-run
    python family_v2_images_apply.py --commit    # go LIVE (upload + swap + republish)
"""
import json
import sys
from pathlib import Path

import list as L
from pro_complete_images_apply import upload_local

KIT_PATH = Path(__file__).with_name("product data") / "kits" / "family_bundle_v2.json"
IMG_DIR = Path(__file__).with_name("kit images")
HERO = IMG_DIR / "family_hero.png"
VALUE = IMG_DIR / "family_value.png"


def get_item(sku, token):
    ok, it = L.api("GET", f"/sell/inventory/v1/inventory_item/{sku}", token)
    return it if ok else None


def main():
    commit = "--commit" in sys.argv[1:]
    mode = "COMMIT (LIVE)" if commit else "DRY-RUN"

    for p in (HERO, VALUE):
        if not p.exists():
            sys.exit(f"Missing {p}. Run: python compose_family_images.py")

    kit = json.loads(KIT_PATH.read_text(encoding="utf-8"))
    skus = [v["sku"] for v in kit["variations"]]
    group_key = kit["groupKey"]
    keep = kit["sharedGalleryEps"][2:]  # raw photos after hero+value

    print(f"ENV {L.env_name()}  mode={mode}")
    print(f"GROUP  {group_key}   ItemID {kit.get('itemId')}")
    print(f"COMBOS {len(skus)}: {', '.join(skus)}")
    print(f"NEW GALLERY: family_hero + family_value (fixed, no em dash) + {len(keep)} raw = {2+len(keep)}")

    if not commit:
        print("\nDRY-RUN. Nothing uploaded/written. Re-run with --commit to go live.")
        return

    token = L.mint_access_token()

    hero_eps = upload_local(HERO, "family-hero-fix", token)
    print(f"  OK hero  -> {hero_eps}")
    value_eps = upload_local(VALUE, "family-value-fix", token)
    print(f"  OK value -> {value_eps}")
    gallery = [hero_eps, value_eps] + keep

    # 1) each combo inventory item (GET-mutate-PUT preserves aspects/variation data)
    for sku in skus:
        it = get_item(sku, token)
        if it is None:
            sys.exit(f"Stopped: could not GET inventory item {sku}.")
        it.setdefault("product", {})["imageUrls"] = gallery[:24]
        # eBay auto-stamps packageWeightAndSize.weight.value=0.0 on weightless items
        # (family = FLAT_RATE free-ship, built with NO weight). 0.0 is valid on GET but
        # rejected on PUT (error 25709). Strip it so the PUT matches the original build.
        it.pop("packageWeightAndSize", None)
        ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{sku}", token, it)
        print(f"  {'OK' if ok else 'FAIL'} item {sku}")
        if not ok:
            sys.exit("Stopped: inventory item PUT failed. GET-verify before retry.")

    # 2) group
    ok, grp = L.api("GET", f"/sell/inventory/v1/inventory_item_group/{group_key}", token)
    if not ok:
        sys.exit("Stopped: could not GET group.")
    grp["imageUrls"] = gallery[:24]
    ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item_group/{group_key}", token, grp)
    print(f"  {'OK' if ok else 'FAIL'} group {group_key}")
    if not ok:
        sys.exit("Stopped: group PUT failed.")

    # 3) republish the live group with the new gallery
    ok, resp = L.api("POST", "/sell/inventory/v1/offer/publish_by_inventory_item_group",
                     token, {"inventoryItemGroupKey": group_key, "marketplaceId": "EBAY_US"})
    if not ok:
        sys.exit("Republish rejected - see error above.")
    print(f"\nLIVE. listingId={resp.get('listingId')}")

    # 4) persist corrected EPS urls back to the kit json
    kit["sharedGalleryEps"][0] = hero_eps
    kit["sharedGalleryEps"][1] = value_eps
    KIT_PATH.write_text(json.dumps(kit, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"  updated sharedGalleryEps[0:2] in {KIT_PATH.name}")

    # 5) GET-verify
    it = get_item(skus[0], token)
    imgs = it.get("product", {}).get("imageUrls", []) if it else []
    print("\nVERIFY (first combo):")
    print(f"  count {len(imgs)}")
    print(f"  [0] {'OK' if imgs and imgs[0] == hero_eps else 'MISMATCH'}")
    print(f"  [1] {'OK' if len(imgs) > 1 and imgs[1] == value_eps else 'MISMATCH'}")


if __name__ == "__main__":
    main()
