#!/usr/bin/env python3
"""adventure_size_fix.py - correct the Adventure Dry Bag Kit's nesting-bag sizes on the LIVE listing.

WHY, and it is an honesty fix rather than a cosmetic one. The listing said the 5 nesting bags
were "2L / 5L / 10L / 15L / 20L". That came from the supplier's TITLE. The supplier's own size
chart, carried by both sellers of the identical set, reads 1.5L / 2.5L / 3.5L / 4.5L / 6L. On an
account whose two lifetime negatives are fulfilment failures, a buyer who reads "20L" and gets a
6L bag is an item-not-as-described case. Found 2026-09-23 while re-sourcing the kit's 5PC set.
Owner go 2026-09-23, a THIRD override of the 2026-09-16 freeze (this kit IS in the 14-kit test).

WHAT CHANGES, ALL ON ONE LISTING, 158121294734:
  offer.listingDescription   two sentences: the nesting-bag bullet and "a full size ladder".
  gallery [0] hero           re-rendered: "2-20L" -> "1.5-6L", and the 25-bag group photo ->
                             the ONE mixed set of 5 that ships. Also fixes two layout collisions.
  gallery [1] value          re-rendered: "ONE KIT, EVERY SIZE / 2L to 20L" and the 20/15/10/5/2L
                             rows -> the real sizes, same photo swap.
  gallery [3] nested         the 25-bag group photo -> the supplier's own labelled size chart.
  [2] bag and [4] pouch are KEPT (carried through by url, never re-uploaded).
Title, price, aspects, policies and the video do not change.

TWO RESOURCES, TWO FULL REPLACES, in this order: the inventory ITEM first (gallery), then the
OFFER (description). The offer PUT re-publishes the listing from the item record, so doing it
second publishes both. Both bodies are echoed from a GET of the same resource; no GET, no PUT.
Guards reused, not copied: title_apply.drop_bad_weight (25709), video_guard (the item carries
a video, see VIDEO_ID, and a full replace can drop it). The DRY RUN BUILDS BOTH
BODIES and runs both guards, because a dry run that stops before the body proves nothing
(docs/ebay-api.md, the 2026-09-16 dive-nav lesson).

    python adventure_size_fix.py              # dry run: reads eBay, builds both bodies, sends nothing
    python adventure_size_fix.py --commit     # LIVE
    python adventure_size_fix.py --revert --commit   # put the saved BEFORE state back

Re-runnable: a step whose live state already matches is skipped, so a half-landed run can be
finished by running it again without re-uploading pictures.
"""
import argparse
import json
import re
import sys
from pathlib import Path

import list as L
import journal
import video_guard
from active_listings import trading, tag
from eps_upload import upload_one
from pro_complete_images_apply import upload_local
from title_apply import drop_bad_weight

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

HERE = Path(__file__).parent
IMG_DIR = HERE / "kit images"
BEFORE = HERE / "product data" / "adventure_size_fix_before.json"

SKU = "KIT-adv-drybag"
OFFER_ID = "216897180011"
ITEM_ID = "158121294734"
# Was a7d9860219f0ab8e2f606bd3ffff787e until 2026-09-23, when that July video (which still showed
# "2-20L") was replaced. The guard must protect the video that is live NOW, or --revert refuses.
VIDEO_ID = "ce54814f1a00ab8e4243137affffc294"
EXPECTED_LIVE_COUNT = 5

# Exact live text -> replacement. Each OLD must appear exactly once or nothing is sent.
DESC_EDITS = [
    ("<li><b>5 nesting dry bags (2L / 5L / 10L / 15L / 20L):</b> a size for every job - "
     "electronics and docs in the small ones, food and clothes in the big ones. They nest "
     "together so they pack flat when you are not using them.</li>",
     "<li><b>5 small nesting dry bags (about 1.5L, 2.5L, 3.5L, 4.5L and 6L):</b> sort your "
     "gear inside the main bag. Keys and cards in the smallest, a spare shirt or snacks in the "
     "largest. They pack flat when you are not using them.</li>"),
    ("This gives you a full size ladder plus a floating phone pouch at one bundle price",
     "This gives you one big bag, five small ones and a floating phone pouch at one bundle price"),
]

LOCAL, URL = "local", "url"
GALLERY = {
    0: (LOCAL, IMG_DIR / "adv_drybag_hero.png", "adv-drybag-hero-sizes"),
    1: (LOCAL, IMG_DIR / "adv_drybag_value.png", "adv-drybag-value-sizes"),
    3: (URL, "https://ae01.alicdn.com/kf/Sd83db0a32cde4257a8d8d9201efd1f7eB.jpg",
        "adv-drybag-size-chart"),
}


def guard_copy(desc):
    """Refuse any nesting size above 6L, the old ladder, or a banned dash."""
    bad = []
    if re.search(r"(?<![\d.])(2|5|10|15)L\b", desc):
        bad.append("a 2L / 5L / 10L / 15L size is back")
    if "2-20L" in desc or "size ladder" in desc:
        bad.append("'2-20L' or 'size ladder' is back")
    if "\u2014" in desc or "\u2013" in desc:
        bad.append("em or en dash")
    for need in ("1.5L", "2.5L", "3.5L", "4.5L", "6L"):
        if need not in desc:
            bad.append(f"missing {need}")
    return bad


def new_description(old):
    new = old
    for a, b in DESC_EDITS:
        if new.count(a) != 1:
            return None, f"expected the live text exactly once, found {new.count(a)}: {a[:60]!r}"
        new = new.replace(a, b)
    return new, None


def item_body(item, gallery, desc):
    body = {k: v for k, v in item.items() if k != "sku"}
    prod = dict(body.get("product") or {})
    prod["imageUrls"] = gallery
    prod["description"] = desc  # synced copy; offer.listingDescription is what renders
    body["product"] = prod
    drop_bad_weight({"kind": "item"}, body)
    probe = video_guard.carry_video_forward(f"/sell/inventory/v1/inventory_item/{SKU}", body)
    carried = (probe[0] if isinstance(probe, (list, tuple)) else probe) if probe else body
    got = (carried.get("product") or {}).get("videoIds") or []
    if VIDEO_ID not in got:
        sys.exit(f"video_guard did NOT carry {VIDEO_ID} (got {got!r}). Refusing a full replace "
                 f"that could detach the video.")
    return carried


def read(token):
    ok, item = L.api("GET", f"/sell/inventory/v1/inventory_item/{SKU}", token)
    if not ok:
        sys.exit("GET inventory item failed. Refusing to PUT a body I did not read first.")
    ok, offer = L.api("GET", f"/sell/inventory/v1/offer/{OFFER_ID}", token)
    if not ok:
        sys.exit("GET offer failed. Refusing to PUT a body I did not read first.")
    return item, offer


def verify(token, gallery, desc):
    ok, back = L.api("GET", f"/sell/inventory/v1/inventory_item/{SKU}", token)
    stored = (back.get("product") or {}).get("imageUrls") or []
    ok2, o2 = L.api("GET", f"/sell/inventory/v1/offer/{OFFER_ID}", token)
    live = (o2.get("listingDescription") or "") if ok2 else ""
    print(f"\nverify: stored gallery {'AS SENT' if stored == gallery else 'DIFFERENT'} "
          f"({len(stored)} images)")
    print(f"verify: offer description {'AS SENT' if live == desc else 'DIFFERENT'}")
    xml = trading("GetItem", token,
                  f"<ItemID>{ITEM_ID}</ItemID><DetailLevel>ReturnAll</DetailLevel>")
    first = xml.split("<PictureURL>")[1].split("</PictureURL>")[0] if "<PictureURL>" in xml else None
    print(f"verify: GetItem first PictureURL {str(first)[:74]}  (sent {gallery[0][:40]}...)")
    print(f"verify: GetItem video {tag(xml, 'VideoID')!r}  (expected {VIDEO_ID})")
    shown = tag(xml, "Description") or ""
    print(f"verify: GetItem description has 1.5L: {'1.5L' in shown}, "
          f"old '15L' gone: {'15L' not in shown}")
    return stored == gallery and live == desc


def revert(a, token):
    if not BEFORE.exists():
        sys.exit(f"No saved state at {BEFORE}. Nothing to revert to.")
    was = json.loads(BEFORE.read_text(encoding="utf-8"))
    item, offer = read(token)
    print("REVERT to the state saved before the 2026-09-23 fix:")
    print(f"  gallery -> {len(was['imageUrls'])} saved urls; description -> saved text "
          f"({len(was['listingDescription'])} chars)")
    if not a.commit:
        print("\nDRY RUN. Nothing sent.")
        return
    body = item_body(item, was["imageUrls"], was.get("itemDescription") or was["listingDescription"])
    if was.get("itemDescription") is None:
        body["product"].pop("description", None)
    ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{SKU}", token, body)
    print(f"PUT  {'OK' if ok else 'FAIL'} inventory_item/{SKU}")
    offer["listingDescription"] = was["listingDescription"]
    ok, _ = L.api("PUT", f"/sell/inventory/v1/offer/{OFFER_ID}", token, offer)
    print(f"PUT  {'OK' if ok else 'FAIL'} offer/{OFFER_ID}")
    verify(token, was["imageUrls"], was["listingDescription"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", action="store_true", help="actually PUT. LIVE change.")
    ap.add_argument("--revert", action="store_true", help="restore the saved BEFORE state")
    a = ap.parse_args()

    if L.env_name() != "production":
        sys.exit(f"env={L.env_name()}, expected production.")
    token = L.mint_access_token()
    if a.revert:
        return revert(a, token)

    for kind, src, _ in GALLERY.values():
        if kind == LOCAL and not src.exists():
            sys.exit(f"Missing {src.name}. Run: python compose_adventure_drybag_images.py")

    item, offer = read(token)
    live_imgs = (item.get("product") or {}).get("imageUrls") or []
    live_desc = offer.get("listingDescription") or ""
    saved = json.loads(BEFORE.read_text(encoding="utf-8")) if BEFORE.exists() else None

    # Step status. A step is DONE when the live state already carries the fix.
    desc_done = not guard_copy(live_desc)
    gallery_done = bool(saved and saved.get("newImageUrls") == live_imgs)
    if not gallery_done and len(live_imgs) != EXPECTED_LIVE_COUNT:
        sys.exit(f"live gallery has {len(live_imgs)} images, expected {EXPECTED_LIVE_COUNT}. "
                 f"Something changed it outside this run. Refusing to guess.")
    if not gallery_done and saved and live_imgs != saved["imageUrls"]:
        sys.exit("live gallery matches neither the saved BEFORE state nor the saved NEW one. "
                 "Refusing to guess.")

    if desc_done:
        new_desc = live_desc
    else:
        new_desc, err = new_description(live_desc)
        if err:
            sys.exit(f"description: {err}. The live copy is not what this script was written "
                     f"against. Nothing sent.")
    bad = guard_copy(new_desc)
    if bad:
        sys.exit(f"guard_copy refused the new description: {bad}")

    print(f"sku {SKU}   offer {OFFER_ID}   itemId {ITEM_ID}")
    print(f"\nDESCRIPTION  {'ALREADY FIXED, skip' if desc_done else 'CHANGE'}")
    if not desc_done:
        for old, new in DESC_EDITS:
            print(f"  - {old}\n  + {new}\n")
    print(f"GALLERY  {'ALREADY FIXED, skip' if gallery_done else 'CHANGE'}")
    for i, u in enumerate(live_imgs):
        if i in GALLERY and not gallery_done:
            kind, src, _ = GALLERY[i]
            print(f"  [{i}] REPLACE with {src.name if kind == LOCAL else src[:64]}")
        else:
            print(f"  [{i}] KEEP    {u[:74]}")

    # Build BOTH bodies now, with placeholder urls for the new frames, so the dry run exercises
    # the weight drop and the video guard on the real shape of the PUT.
    probe_gallery = [f"<new {i}>" if i in GALLERY else u for i, u in enumerate(live_imgs)]
    item_body(item, probe_gallery, new_desc)
    print(f"\nguards OK: weight dropped if stale, video {VIDEO_ID} carried, copy passes guard_copy")

    if not a.commit:
        print("\nDRY RUN. Nothing sent. --commit would EPS-upload "
              f"{0 if gallery_done else len(GALLERY)} picture(s), PUT the inventory item, then "
              f"PUT the offer, then GET-verify both and GetItem.")
        return

    if not saved:
        BEFORE.write_text(json.dumps({
            "saved": "2026-09-23, before adventure_size_fix.py --commit",
            "imageUrls": live_imgs,
            "itemDescription": (item.get("product") or {}).get("description"),
            "listingDescription": live_desc,
        }, indent=1) + "\n", encoding="utf-8")
        saved = json.loads(BEFORE.read_text(encoding="utf-8"))
        print(f"\nsaved BEFORE state -> {BEFORE.name}")

    gallery = list(live_imgs)
    if not gallery_done:
        for i, (kind, src, name) in GALLERY.items():
            url = upload_local(src, name, token) if kind == LOCAL else upload_one(name, src, token)
            print(f"EPS  OK [{i}] {name} -> {url}")
            gallery[i] = url
        ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{SKU}", token,
                      item_body(item, gallery, new_desc))
        print(f"PUT  {'OK' if ok else 'FAIL'} inventory_item/{SKU}")
        if not ok:
            sys.exit("item PUT rejected. Offer not touched. GET-verify before retrying.")
        saved["newImageUrls"] = gallery
        BEFORE.write_text(json.dumps(saved, indent=1) + "\n", encoding="utf-8")

    if not desc_done:
        offer["listingDescription"] = new_desc
        ok, resp = L.api("PUT", f"/sell/inventory/v1/offer/{OFFER_ID}", token, offer)
        print(f"PUT  {'OK' if ok else 'FAIL'} offer/{OFFER_ID}")
        if not ok:
            print(json.dumps(resp, ensure_ascii=False)[:800])
            sys.exit("offer PUT rejected. The gallery may already be live. Re-GET, then re-run.")

    good = verify(token, gallery, new_desc)
    if not good:
        sys.exit("VERIFY MISMATCH. Inspect the live listing.")
    e = journal.record(
        "COPY", "adventure-drybag-kit",
        "nesting sizes 2L/5L/10L/15L/20L -> 1.5L/2.5L/3.5L/4.5L/6L in the description and "
        "gallery [0] [1]; [3] -> supplier size chart; hero and value show the one mixed set "
        "that ships instead of 25 bags",
        "Honesty fix: the set's own size chart contradicts the supplier title the listing "
        "copied. Owner go 2026-09-23, third freeze override.",
        "python adventure_size_fix.py --revert --commit",
        before="2-20L", after="1.5-6L", metric=None, play="honesty-fix")
    print(f"\njournal {e['id']}. eBay takes a few minutes to re-render the gallery. Then run "
          f"video_audit.py and verify.py; neither price nor offer terms changed.")


if __name__ == "__main__":
    main()
