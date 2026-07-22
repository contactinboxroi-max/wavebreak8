#!/usr/bin/env python3
"""kids_images_apply.py - prepend composed hero + value images
(kit images/kids_hero.png, kids_value.png) onto the LIVE Kids Snorkel Set
GROUP gallery (ItemID 158091394019, group kids-snorkel-set-grp).

The listing varies by Color with aspectsImageVariesBy=Color: per-color picker
swatches come from each SKU's own product.imageUrls and are NOT touched here.
We only edit the GROUP imageUrls (the search thumbnail + main gallery), so the
color picker stays intact. Hero -> group[0] becomes the search thumbnail.

Currently 6 group imgs -> INSERT hero@0 + value@1 -> 8. Image edits do NOT force
a search re-index (only title/aspect changes do).

SAFE BY DEFAULT: dry-run prints the plan, touches nothing. Live/irreversible
(EPS upload + group PUT sync live + republish) only with --commit. GET-verifies.

    python kids_images_apply.py            # dry-run
    python kids_images_apply.py --commit    # go LIVE
"""
import sys
from pathlib import Path

import list as L
from pro_complete_images_apply import upload_local

GROUP_KEY = "kids-snorkel-set-grp"
IMG_DIR = Path(__file__).with_name("kit images")
HERO = IMG_DIR / "kids_hero.png"
VALUE = IMG_DIR / "kids_value.png"


def main():
    commit = "--commit" in sys.argv[1:]
    mode = "COMMIT (LIVE)" if commit else "DRY-RUN"

    for p in (HERO, VALUE):
        if not p.exists():
            sys.exit(f"Missing {p}. Run: python compose_kids_images.py")

    token = L.mint_access_token()
    print(f"ENV {L.env_name()}  mode={mode}\n")

    ok, g = L.api("GET", f"/sell/inventory/v1/inventory_item_group/{GROUP_KEY}", token)
    if not ok:
        sys.exit("Could not GET group.")
    cur = g.get("imageUrls", [])
    print(f"Group gallery: {len(cur)} imgs (aspectsImageVariesBy={g.get('variesBy',{}).get('aspectsImageVariesBy')})")
    for i, u in enumerate(cur):
        print(f"  [{i}] {u}")
    print(f"\nPlan: INSERT hero@0 + value@1, keep the {len(cur)} group photos -> {len(cur)+2} imgs.")
    print("Per-color picker swatches (per-SKU imageUrls) untouched.")

    if not commit:
        print("\nDRY-RUN. Nothing uploaded/written. Re-run with --commit to go live.")
        return

    hero_eps = upload_local(HERO, "kids-hero", token)
    print(f"  OK hero  -> {hero_eps}")
    value_eps = upload_local(VALUE, "kids-value", token)
    print(f"  OK value -> {value_eps}")

    g["imageUrls"] = [hero_eps, value_eps] + cur
    ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item_group/{GROUP_KEY}", token, g)
    print(f"  {'OK' if ok else 'FAIL'} PUT group -> {len(g['imageUrls'])} imgs")

    ok, resp = L.api("POST", "/sell/inventory/v1/offer/publish_by_inventory_item_group",
                     token, {"inventoryItemGroupKey": GROUP_KEY, "marketplaceId": "EBAY_US"})
    print(f"\n{'LIVE. listingId=' + str(resp.get('listingId')) if ok else 'Republish rejected.'}")

    ok, g2 = L.api("GET", f"/sell/inventory/v1/inventory_item_group/{GROUP_KEY}", token)
    nimgs = g2.get("imageUrls", []) if ok else []
    print("\nVERIFY (group):")
    print(f"  [0] {'OK' if nimgs and nimgs[0] == hero_eps else 'MISMATCH'}  {nimgs[0] if nimgs else '?'}")
    print(f"  [1] {'OK' if len(nimgs) > 1 and nimgs[1] == value_eps else 'MISMATCH'}  {nimgs[1] if len(nimgs) > 1 else '?'}")
    print(f"  total imgs = {len(nimgs)}")


if __name__ == "__main__":
    main()
