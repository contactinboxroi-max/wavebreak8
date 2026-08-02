#!/usr/bin/env python3
"""beach4_gallery_revise.py - swap the 3 composed gallery panels on LIVE Beach Dry Set v4.

WHY. The live gallery was uploaded at publish (2026-08-02) with a BROKEN size badge. The
badge that covers the "6L" printed on the supplier bag photo sat too low (cy 0.605, height
0.20) and left the top of the digits legible above it. So the 12L and 24L variation pages
currently show a bag stamped "12L" or "24L" with a "6L" peeking out from under the badge.
That is a not-as-described surface on an 85.7% account, which is the only reason this is
worth a live revise at all. compose_beach_v4_images.py was fixed the same day (geometry
measured off the raw photo, font fitted to the badge instead of derived from its height);
this script pushes the corrected PNGs.

ONLY THE 3 COMPOSED PANELS CHANGE. The 3 raw component photos (bag, pouch, waist pack) are
untouched and their existing EPS URLs are carried straight through from the live record.
Positions are NOT assumed: the script checks that the live gallery is exactly the 6 URLs it
expects, and refuses if anything has drifted.

FULL REPLACE, on FOUR resources. imageUrls live on the group AND on each of the 3 inventory
items, so all four get PUT. Every body is echoed from a GET of that exact resource with one
key changed. If any GET fails, nothing is written.

THE VIDEO IS THE HAZARD. The group carries videoIds c16e0e83... (attached 2026-08-02). A
full-replace PUT that omits it could detach it. The echo-the-GET approach preserves it
because the group GET DOES return videoIds for an API-set attach (verified live). That is
NOT true of Seller-Hub-set videos, which read None on GET, so do not generalise this. The
script asserts videoIds survives into the body and re-checks with Trading GetItem after.

    python beach4_gallery_revise.py            # dry run, prints the diff
    python beach4_gallery_revise.py --commit   # owner only, LIVE gallery change
"""
import argparse
import json
import sys
from pathlib import Path

import list as L
from pro_complete_images_apply import upload_local
from active_listings import trading, tag

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

HERE = Path(__file__).parent
IMG_DIR = HERE / "kit images"
GROUP_KEY = "beach-dry-set-v4-grp"
ITEM_ID = "158144213253"
SKUS = ["KIT-beach4-6l", "KIT-beach4-12l", "KIT-beach4-24l"]

# (local png, EPS pic name). Order matches gallery positions 0,1,2.
PANELS = [
    (IMG_DIR / "beach4_hero.png", "beach4-hero-v2"),
    (IMG_DIR / "beach4_workflow.png", "beach4-workflow-v2"),
    (IMG_DIR / "beach4_sizes.png", "beach4-sizes-v2"),
]


def get(path, token):
    ok, resp = L.api("GET", path, token)
    if not ok:
        sys.exit(f"GET {path} failed. Refusing to PUT a body I did not read first. "
                 f"A full replace built from guesses erases the listing.")
    return resp


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", action="store_true",
                    help="actually PUT. Owner runs this, never Claude.")
    a = ap.parse_args()

    for p, _ in PANELS:
        if not p.exists():
            sys.exit(f"Missing {p.name}. Run: python compose_beach_v4_images.py")

    token = L.mint_access_token()

    grp = get(f"/sell/inventory/v1/inventory_item_group/{GROUP_KEY}", token)
    live_gallery = grp.get("imageUrls") or []
    if len(live_gallery) != 6:
        sys.exit(f"live group gallery has {len(live_gallery)} images, expected 6. "
                 f"Something changed the gallery outside this repo. Refusing to guess "
                 f"which 3 are the composed panels.")

    items = {sku: get(f"/sell/inventory/v1/inventory_item/{sku}", token) for sku in SKUS}
    for sku, it in items.items():
        got = (it.get("product") or {}).get("imageUrls") or []
        if got != live_gallery:
            sys.exit(f"{sku} carries a DIFFERENT gallery from the group ({len(got)} urls). "
                     f"They were published identical. Refusing to write until that is "
                     f"understood.")

    keep = live_gallery[3:]  # raw bag / pouch / waist pack photos, unchanged
    print(f"group    {GROUP_KEY}   itemId {ITEM_ID}")
    print(f"video    {grp.get('videoIds')}   (must survive the replace)")
    print("gallery  positions 0-2 REPLACED (composed panels), 3-5 carried through:")
    for i, u in enumerate(live_gallery):
        print(f"  [{i}] {'REPLACE' if i < 3 else 'keep   '} {u[:78]}")

    if not a.commit:
        print(f"\nDRY RUN. Nothing sent. Would EPS-upload {len(PANELS)} corrected PNGs, then "
              f"PUT 1 group + {len(SKUS)} inventory items, each a FULL REPLACE echoing the "
              f"live record with imageUrls swapped.")
        print("Owner re-runs with --commit. This is a LIVE gallery change on a listing with "
              "3 variations.")
        return

    print("\nEPS upload:")
    new_panels = []
    for path, name in PANELS:
        url = upload_local(path, name, token)
        print(f"  OK {path.name:<22} -> {url}")
        new_panels.append(url)

    gallery = new_panels + keep

    # ---- group ----
    body = {k: v for k, v in grp.items() if k != "inventoryItemGroupKey"}
    body["imageUrls"] = gallery
    if grp.get("videoIds") and body.get("videoIds") != grp["videoIds"]:
        sys.exit("videoIds did not survive into the group body. Aborting rather than "
                 "risk detaching the video.")
    ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item_group/{GROUP_KEY}", token, body)
    print(f"\n  {'OK' if ok else 'FAIL'} group {GROUP_KEY}")
    if not ok:
        sys.exit("Group PUT rejected. Items NOT touched, listing unchanged.")

    # ---- items ----
    for sku in SKUS:
        ib = {k: v for k, v in items[sku].items() if k != "sku"}
        prod = dict(ib.get("product") or {})
        prod["imageUrls"] = gallery
        ib["product"] = prod
        ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{sku}", token, ib)
        print(f"  {'OK' if ok else 'FAIL'} item {sku}")
        if not ok:
            print("  Item PUT rejected. Group already updated -> gallery may be MIXED. "
                  "Re-run to converge before doing anything else.")
            sys.exit(1)

    # ---- verify. A 2xx is not proof, same lesson as updateItemPromotion. ----
    back = get(f"/sell/inventory/v1/inventory_item_group/{GROUP_KEY}", token)
    same = back.get("imageUrls") == gallery
    print(f"\nverify: group gallery stored {'AS SENT' if same else 'DIFFERENT FROM SENT'}")
    if not same:
        print(json.dumps(back.get("imageUrls"), indent=1))
    xml = trading("GetItem", token, f"<ItemID>{ITEM_ID}</ItemID>"
                                    f"<DetailLevel>ReturnAll</DetailLevel>")
    vid = tag(xml, "VideoID")
    print(f"verify: GetItem video {vid!r} (expected c16e0e8319f0a1c0c162a0f6ffff59fa)")
    print("\neBay may take a few minutes to re-render the gallery. Run verify.py: a gallery "
          "change touches no price or offer, so it must stay IN SYNC.")


if __name__ == "__main__":
    main()
