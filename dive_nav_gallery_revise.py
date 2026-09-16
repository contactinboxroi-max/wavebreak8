#!/usr/bin/env python3
"""dive_nav_gallery_revise.py - put a TEXT-FREE primary image on LIVE Dive Navigation Kit.

WHY, measured 2026-09-15 from the Promoted Listings LISTING_PERFORMANCE_REPORT over
2026-08-15..09-14. The campaign served this listing 637 ad impressions, MORE than any other
listing in the store, for ZERO clicks. Store-wide the split was pro-dive 11 clicks on 576
(1.91%) against 1 click on 2643 (0.04%) for the other 15 kits. Exposure is not the binding
constraint, so raising the promoted bid buys more of something nobody clicks.

The untested variable is the first gallery image. Position 0 today is a composed banner:
teal header bar, three small items on white, red footer band, product roughly 15% of the
frame. pro-dive runs the SAME template but its centre photo is large and readable, and the
best-clicking listing in the store is a raw product shot carrying no text at all. Added
text and borders on the PRIMARY image are also against eBay's own picture standards, so the
banner is a ranking exposure on top of a click-through one.

NOTHING IS DELETED. The new clean hero is INSERTED at position 0 and all 5 existing images
shift down one, so the composed panels keep doing their job on the product page where the
buyer has already clicked and the labels earn their place. Gallery goes 5 -> 6.

FULL REPLACE on ONE resource. Single-SKU listing, so imageUrls live on product.imageUrls of
the inventory ITEM and there is no group. The body is echoed from a GET of that exact
resource with one key changed; if the GET fails, nothing is written.

THE VIDEO IS THE HAZARD AND THIS LISTING IS THE AMBIGUOUS CASE. dive-nav carries video
a04f12dc19f0ab8d2df2e61affff7b18 (video_audit.py, GetItem-confirmed) but the inventory item
GET returns NO videoIds, which CLAUDE.md records as normal and as proof of nothing either
way. So the echo-the-GET body would NOT carry the video and video_guard must inject it.
This script asserts the injection happened BEFORE it sends, rather than trusting the hook.

    python dive_nav_gallery_revise.py            # dry run, prints the diff
    python dive_nav_gallery_revise.py --commit   # LIVE gallery change
"""
import argparse
import sys
from pathlib import Path

import list as L
import video_guard
from pro_complete_images_apply import upload_local
from active_listings import trading, tag
from title_apply import drop_bad_weight

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

HERE = Path(__file__).parent
SKU = "KIT-dive-nav-kit"
ITEM_ID = "158112804122"
VIDEO_ID = "a04f12dc19f0ab8d2df2e61affff7b18"
NEW_HERO = HERE / "kit images" / "dive_nav_hero_clean.png"
EPS_NAME = "dive-nav-hero-clean"
EXPECTED_LIVE_COUNT = 5


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", action="store_true", help="actually PUT. LIVE change.")
    a = ap.parse_args()

    if not NEW_HERO.exists():
        sys.exit(f"Missing {NEW_HERO.name}. Run: python compose_dive_nav_hero_clean.py")

    token = L.mint_access_token()
    ok, item = L.api("GET", f"/sell/inventory/v1/inventory_item/{SKU}", token)
    if not ok:
        sys.exit("GET of the inventory item failed. Refusing to PUT a body I did not read "
                 "first. A full replace built from guesses erases the listing.")

    live = (item.get("product") or {}).get("imageUrls") or []
    if len(live) != EXPECTED_LIVE_COUNT:
        sys.exit(f"live gallery has {len(live)} images, expected {EXPECTED_LIVE_COUNT}. "
                 f"Something changed it outside this repo (a second agent already did that "
                 f"once to this store on the bids and a title). Refusing to guess.")

    print(f"sku {SKU}   itemId {ITEM_ID}")
    print(f"video    {VIDEO_ID}  (GET returns {(item.get('product') or {}).get('videoIds')!r}, "
          f"which is normal here and proves nothing)")
    print(f"gallery  {len(live)} -> {len(live) + 1}, INSERT at 0, nothing removed:")
    print(f"  [0] NEW     {NEW_HERO.name}  (text-free, products fill the frame)")
    for i, u in enumerate(live):
        print(f"  [{i + 1}] was [{i}] {u[:74]}")

    if not a.commit:
        print("\nDRY RUN. Nothing sent. Would EPS-upload 1 PNG, then PUT 1 inventory item "
              "as a FULL REPLACE echoing the live record with imageUrls swapped.")
        return

    url = upload_local(NEW_HERO, EPS_NAME, token)
    print(f"\nEPS  OK {NEW_HERO.name} -> {url}")
    gallery = [url] + live

    body = {k: v for k, v in item.items() if k != "sku"}
    prod = dict(body.get("product") or {})
    prod["imageUrls"] = gallery
    body["product"] = prod

    # 25709. The GET hands back packageWeightAndSize weight 0.0 POUND (bulk-migration
    # residue on 65 of 79 inventory items, this SKU among them) and the PUT then REFUSES
    # the value it just served, even though this script changes only imageUrls. The first
    # --commit on 2026-09-16 died here. docs/ebay-api.md says to check every new apply
    # script for this before its first commit; this one was not. Dropping it is safe: the
    # kit is FLAT_RATE free ship, so the block is unused. Reuses title_apply's guard rather
    # than adding a third copy. Single-SKU listing, so the target is always an item.
    drop_bad_weight({"kind": "item"}, body)

    # video_guard runs inside L.api, but a video that silently fails to be carried is the
    # one failure this listing is exposed to, so prove the injection instead of trusting it.
    probe = video_guard.carry_video_forward(
        f"/sell/inventory/v1/inventory_item/{SKU}", body)
    carried = (probe[0] if isinstance(probe, (list, tuple)) else probe) if probe else body
    got = (carried.get("product") or {}).get("videoIds") or []
    if VIDEO_ID not in got:
        sys.exit(f"video_guard did NOT put {VIDEO_ID} into the body (got {got!r}). "
                 f"Refusing to send a full replace that could detach the video.")
    print(f"guard OK product.videoIds carries {VIDEO_ID}")

    ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{SKU}", token, body)
    print(f"PUT  {'OK' if ok else 'FAIL'} inventory_item/{SKU}")
    if not ok:
        sys.exit("PUT rejected. Listing unchanged.")

    # A 2xx is not proof. Same lesson updateItemPromotion taught on 2026-08-02.
    ok, back = L.api("GET", f"/sell/inventory/v1/inventory_item/{SKU}", token)
    stored = (back.get("product") or {}).get("imageUrls") or []
    print(f"\nverify: stored gallery {'AS SENT' if stored == gallery else 'DIFFERENT'} "
          f"({len(stored)} images)")
    xml = trading("GetItem", token,
                  f"<ItemID>{ITEM_ID}</ItemID><DetailLevel>ReturnAll</DetailLevel>")
    print(f"verify: GetItem video {tag(xml, 'VideoID')!r}  (expected {VIDEO_ID})")
    first = xml.split("<PictureURL>")[1].split("</PictureURL>")[0] if "<PictureURL>" in xml else None
    print(f"verify: GetItem first PictureURL {str(first)[:74]}")
    print("\neBay takes a few minutes to re-render the gallery. Then run video_audit.py and "
          "verify.py: a gallery change touches no price or offer, so both must stay clean.")


if __name__ == "__main__":
    main()
