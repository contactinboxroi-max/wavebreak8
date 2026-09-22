#!/usr/bin/env python3
"""adventure_gallery_revise.py - put the LIVE replacement pouch into the Adventure Dry Bag gallery.

WHY, and it is a correctness fix rather than a cosmetic one. The kit's IPX8 pouch supplier
3256809762426441 went DEAD (re-confirmed live 2026-09-22: 'can not be found'). It was replaced
the same day with 3256811891315035, which is what fulfillment.json now records. But the PUBLISHED
gallery was built from the dead listing's photos, so the listing was showing a product we cannot
buy. The two pouches are an equivalent design, not an identical one, so the frame had to move.

TWO FRAMES CHANGE, THREE DO NOT, and that split was MEASURED rather than assumed:

  [0] hero   RE-UPLOADED. The composed hero pastes the pouch image, so re-rendering it changed
             this frame too. Leaving it would have kept the dead part's photo in the PRIMARY
             image, which is the one a buyer judges the listing on.
  [1] value  NOT TOUCHED. The first pass of this script DID re-upload it on the assumption that
             the value panel carried the pouch photo too. It does not: it pastes only the nesting
             set and writes the pouch as TEXT ('Phone pouch' / 'floats - use it IN the water').
             git confirms the re-render produced a byte-identical file. That upload minted a new
             EPS url for an identical picture, which is precisely what the paragraph below says
             not to do, so the entry was removed. The live url it created is harmless and was
             left alone rather than churning the listing a second time to undo it.
  [2] bag    KEPT AS IS. Nothing about the 20L bag changed.
  [3] nested KEPT AS IS. Nothing about the nesting set changed.
  [4] pouch  RE-UPLOADED. This is the frame that actually showed the dead product.

ONLY CONTENT-CHANGED FRAMES ARE TOUCHED, and the test is the FILE rather than an assumption:
re-uploading an unchanged frame mints a NEW EPS url for an identical picture, and every url that
moves is one more thing that can differ from what the registry claims. Check with `git status`
after a re-render; anything the compose script did not actually change stays put.

FULL REPLACE on ONE resource. Single-SKU listing, so imageUrls live on product.imageUrls of the
inventory ITEM and there is no group. The body is echoed from a GET of that exact resource; if the
GET fails nothing is written.

THE VIDEO IS THE HAZARD. This listing carries video a7d9860219f0ab8e2f606bd3ffff787e, which is the
asset that produced the store's one false detach report (two GetItem calls omitted it, later calls
returned it, nothing was re-attached in between). videoIds does not dependably round-trip on GET,
so the echo-the-GET body may not carry it and video_guard must inject it. This script ASSERTS the
injection happened before it sends, rather than trusting the hook.

    python adventure_gallery_revise.py            # dry run, prints the diff
    python adventure_gallery_revise.py --commit   # LIVE gallery change

ONE-SHOT. It fixes one specific swap (the dead pouch to its live replacement) and should not be
re-run: the live gallery now already holds the new frames, so a second run would EPS-upload
identical pictures again and mint new urls for them, which is the churn this file's own docstring
warns against. If the pouch is ever re-sourced again, update REPLACEMENTS rather than just
re-running.
"""
import argparse
import sys
from pathlib import Path

import list as L
import video_guard
from pro_complete_images_apply import upload_local
from eps_upload import upload_one
from active_listings import trading, tag
from title_apply import drop_bad_weight

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

HERE = Path(__file__).parent
IMG_DIR = HERE / "kit images"

SKU = "KIT-adv-drybag"
ITEM_ID = "158121294734"
VIDEO_ID = "a7d9860219f0ab8e2f606bd3ffff787e"
EXPECTED_LIVE_COUNT = 5

# Index -> (source, EPS name). Only the frames whose content changed.
#
# TWO SOURCE KINDS, because the two composed frames are local PNGs while the raw supplier
# frames are mirrored from a URL. upload_local() takes a path, upload_one() takes a url, and
# using the wrong one is a TypeError rather than a wrong picture, so it fails loudly.
LOCAL = "local"
URL = "url"
REPLACEMENTS = {
    0: (LOCAL, IMG_DIR / "adv_drybag_hero.png", "adv-drybag-hero"),
    4: (URL, "https://ae-pic-a1.aliexpress-media.com/kf/S83818ad803d645fdbb1304dcba6ee7fdB.jpg",
        "adv-drybag-pouch"),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", action="store_true", help="actually PUT. LIVE change.")
    a = ap.parse_args()

    for kind, src, _name in REPLACEMENTS.values():
        if kind == LOCAL and not src.exists():
            sys.exit(f"Missing {src.name}. Run: python compose_adventure_drybag_images.py")

    token = L.mint_access_token()
    ok, item = L.api("GET", f"/sell/inventory/v1/inventory_item/{SKU}", token)
    if not ok:
        sys.exit("GET of the inventory item failed. Refusing to PUT a body I did not read "
                 "first. A full replace built from guesses erases the listing.")

    live = (item.get("product") or {}).get("imageUrls") or []
    if len(live) != EXPECTED_LIVE_COUNT:
        sys.exit(f"live gallery has {len(live)} images, expected {EXPECTED_LIVE_COUNT}. "
                 f"Something changed it outside this repo (a second agent already did that "
                 f"once to this store, on the bids and a title). Refusing to guess.")

    print(f"sku {SKU}   itemId {ITEM_ID}")
    print(f"video    {VIDEO_ID}  (GET returns {(item.get('product') or {}).get('videoIds')!r}, "
          f"which is normal here and proves nothing)")
    print(f"gallery  {len(live)} frames, {len(REPLACEMENTS)} replaced in place:")
    for i, u in enumerate(live):
        if i in REPLACEMENTS:
            kind, src, _name = REPLACEMENTS[i]
            label = src.name if kind == LOCAL else src[:64]
            print(f"  [{i}] REPLACE with {label}")
            print(f"       was {u[:74]}")
        else:
            print(f"  [{i}] KEEP    {u[:74]}")

    if not a.commit:
        print("\nDRY RUN. Nothing sent. Would EPS-upload "
              f"{len(REPLACEMENTS)} PNG(s), then PUT 1 inventory item as a FULL REPLACE "
              "echoing the live record with those frames swapped.")
        return

    gallery = list(live)
    for i, (kind, src, eps_name) in REPLACEMENTS.items():
        if kind == LOCAL:
            url = upload_local(src, eps_name, token)
            print(f"\nEPS  OK {src.name} -> {url}")
        else:
            url = upload_one(eps_name, src, token)
            print(f"\nEPS  OK {eps_name} (mirrored) -> {url}")
        gallery[i] = url

    body = {k: v for k, v in item.items() if k != "sku"}
    prod = dict(body.get("product") or {})
    prod["imageUrls"] = gallery
    body["product"] = prod

    # 25709. The GET hands back packageWeightAndSize weight 0.0 POUND (bulk-migration residue)
    # and the PUT then REFUSES the value it just served, even though this script changes only
    # imageUrls. Reuses title_apply's guard rather than adding another copy.
    drop_bad_weight({"kind": "item"}, body)

    # video_guard runs inside L.api, but a silently-un-carried video is the one failure this
    # listing is exposed to, so prove the injection instead of trusting it.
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
