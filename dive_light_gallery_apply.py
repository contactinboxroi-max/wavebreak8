#!/usr/bin/env python3
"""dive_light_gallery_apply.py - publish the widened Dive Light gallery. 4 frames -> 8.

WHAT THIS CHANGES ON THE LIVE LISTING, and nothing else:
  1. The gallery grows from 4 images to 8.
  2. The LEAD frame becomes the real torch-underwater photo instead of the banner panel.
     In a search grid the thumbnail renders around 200px, where the banner's header text
     is an unreadable smear and the product occupies about a third of the frame. The
     banner moves to position 2, where there is room to read it.

Price, title, aspects, offer and promoted bid are untouched.

WHY IMAGE COUNT. Measured 2026-08-20: dive-light carried 4 images against a lane median
of 12 and a top-10 median of 11, and took 79 impressions with ZERO views over 30 days.
Image count is the one variable separating it from pro-dive, the only listing here with
real traffic (14 images, 602 impressions). Title and promoted spend were both ruled out
first: the title already leads with "Scuba Diving Flashlight Kit" and contains "Dive
Torch", and the A/B showed 2x the bid buys +50% impressions and zero extra clicks.

THE EPS UPLOAD IS BINARY, NOT ExternalPictureURL. eps_upload.py mirrors an existing
public URL into EPS, which is right for supplier images but useless here: these frames
were composed locally and no public URL exists. So this posts multipart/form-data with
the image bytes, which is the other half of UploadSiteHostedPictures and was not wired up
in this repo before.

THE PUT IS A FULL REPLACE of the inventory item, so the body is echoed from a GET of that
exact resource with only product.imageUrls swapped. It refuses to PUT a body it did not
read first. video_guard rides on list.api() and re-injects the staged videoId, which
matters here: this listing carries a video and a full replace that omits videoIds could
detach it.

    python dive_light_gallery_apply.py            # dry run, uploads nothing
    python dive_light_gallery_apply.py --commit   # upload to EPS, PUT the gallery
"""
import argparse
import json
import re
import sys
from pathlib import Path

import active_listings as A
import list as L

HERE = Path(__file__).parent
IMG = HERE / "kit images"
SKU = "KIT-dive-light"
ITEM_ID = "158124480574"
KEY = "dive-light-kit"

# Gallery order. Position 1 is the search thumbnail and it is a real product photo.
# The two existing composed panels are KEPT and re-fetched from the live listing, so the
# published order is fully specified here rather than half-inherited.
NEW_FRAMES = [
    "dl_g1_torch_underwater.png",   # 1  lead. real torch, underwater, beam on
    None,                           # 2  the existing banner panel (live URL, reused)
    "dl_g2_contents.png",           # 3  what is in the box, 2 pieces
    "dl_g3_spec.png",               # 4  honest spec, no lumen figure
    "dl_g6_torch_white.png",        # 5  torch on white with dimensions
    "dl_g4_strobe.png",             # 6  strobe, clean, pet inset cropped out
    "dl_g5_strobe_lit.png",         # 7  strobe lit
    None,                           # 8  the existing value panel (live URL, reused)
]
REUSE_LIVE = {1: 0, 7: 1}           # gallery position -> index in the CURRENT live gallery


def trading_upload(path, name, token):
    """UploadSiteHostedPictures with the image BYTES, via multipart/form-data.

    The XML part must come first and be named "XML Payload"; the binary part follows.
    Returns the EPS FullURL.
    """
    import requests
    payload = (
        '<?xml version="1.0" encoding="utf-8"?>'
        '<UploadSiteHostedPicturesRequest xmlns="urn:ebay:apis:eBLBaseComponents">'
        '<ErrorLanguage>en_US</ErrorLanguage><WarningLevel>High</WarningLevel>'
        f'<PictureName>{name}</PictureName>'
        '<PictureSet>Supersize</PictureSet>'
        '</UploadSiteHostedPicturesRequest>')
    files = {
        "XML Payload": (None, payload, "text/xml"),
        "dummy": (path.name, path.read_bytes(), "image/png"),
    }
    r = requests.post(
        "https://api.ebay.com/ws/api.dll",
        headers={"X-EBAY-API-CALL-NAME": "UploadSiteHostedPictures",
                 "X-EBAY-API-SITEID": "0",
                 "X-EBAY-API-COMPATIBILITY-LEVEL": "1155",
                 "X-EBAY-API-IAF-TOKEN": token},
        files=files, timeout=120)
    ack = A.tag(r.text, "Ack")
    full = A.tag(r.text, "FullURL")
    if ack not in ("Success", "Warning") or not full:
        errs = "; ".join(re.findall(r"<LongMessage>(.*?)</LongMessage>", r.text, re.S))
        raise RuntimeError(f"{name}: EPS upload failed ({ack}) {errs or r.text[:300]}")
    return full


def live_gallery(token):
    xml = A.trading("GetItem", token,
                    f"<ItemID>{ITEM_ID}</ItemID><DetailLevel>ReturnAll</DetailLevel>")
    return re.findall(r"<PictureURL>(.*?)</PictureURL>", xml)


def get_item(token):
    ok, body = L.api("GET", f"/sell/inventory/v1/inventory_item/{SKU}", token)
    if not ok or not isinstance(body, dict):
        sys.exit("GET of the inventory item failed. Refusing to PUT a body I did not "
                 "read first.")
    return body


def sanitize_for_put(body):
    """Strip fields the GET returns but the PUT refuses. Returns (body, [notes]).

    THE ECHO-THE-GET ASSUMPTION IS NOT SAFE, AND THIS IS THE PROOF. Every full-replace
    script here reads the live resource and writes it back, on the reasonable theory that
    what eBay just told us must be acceptable to eBay. It is not. This item's GET returns

        packageWeightAndSize.weight = {"value": 0.0, "unit": "POUND"}

    and PUTting that exact value back earns errorId 25709 "Invalid value for weight.value".
    A weight was never set on this kit, so eBay reports the unset state as 0.0 and then
    rejects 0.0 as out of range. The first publish attempt died here with the images
    already uploaded to EPS.

    A zero weight carries no information, so dropping the key loses nothing real. A weight
    that is actually set is left alone. Same family as the video guard: a general repair
    applied at the point every body passes through, not a per-script patch.
    """
    notes = []
    pk = body.get("packageWeightAndSize")
    if isinstance(pk, dict):
        w = pk.get("weight")
        if isinstance(w, dict) and not float(w.get("value") or 0):
            pk.pop("weight", None)
            notes.append("dropped packageWeightAndSize.weight (was 0.0, which eBay "
                         "returns on GET and rejects on PUT with 25709)")
        if not pk:
            body.pop("packageWeightAndSize", None)
            notes.append("dropped an empty packageWeightAndSize")
    return body, notes


def main():
    ap = argparse.ArgumentParser(description="Publish the widened dive-light gallery")
    ap.add_argument("--commit", action="store_true", help="upload + PUT live (else dry run)")
    ap.add_argument("--revert", action="store_true",
                    help="restore the 4-frame gallery from the saved snapshot")
    a = ap.parse_args()

    if a.revert:
        snap = json.loads((HERE / "product data" / "autonomy" /
                           "dive_light_gallery_before.json").read_text(encoding="utf-8"))
        old = snap["imageUrls"]
        print(f"REVERT to the {len(old)} frames captured {snap['captured']}")
        for i, u in enumerate(old, 1):
            print(f"  {i}. {u[:78]}")
        if not a.commit:
            print("\nDRY RUN. Add --commit to actually restore.")
            return 0
        token = L.mint_access_token()
        body = get_item(token)
        body.setdefault("product", {})["imageUrls"] = old
        body, notes = sanitize_for_put(body)
        for n in notes:
            print(f"  {n}")
        ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{SKU}", token, body)
        if not ok:
            sys.exit("revert PUT rejected. Listing unchanged.")
        back = (get_item(token).get("product") or {}).get("imageUrls") or []
        print(f"verify: {len(back)} imageUrls ({'MATCH' if back == old else 'MISMATCH'})")
        return 0

    missing = [f for f in NEW_FRAMES if f and not (IMG / f).exists()]
    if missing:
        sys.exit(f"missing composed frames: {missing}. Run "
                 f"`python compose_dive_light_gallery.py` first.")

    token = L.mint_access_token()
    current = live_gallery(token)
    print(f"live gallery: {len(current)} image(s)")
    if len(current) < 2:
        sys.exit("expected at least 2 live images to reuse. Re-check the listing.")

    plan = []
    for pos, frame in enumerate(NEW_FRAMES):
        if frame is None:
            idx = REUSE_LIVE[pos]
            plan.append(("REUSE", current[idx], f"live #{idx + 1}"))
        else:
            plan.append(("UPLOAD", IMG / frame, frame))

    print(f"\nPLAN  {len(plan)} gallery positions (was {len(current)})")
    for i, (kind, src, label) in enumerate(plan, 1):
        lead = "  <- SEARCH THUMBNAIL" if i == 1 else ""
        print(f"  {i}. {kind:<7}{label}{lead}")

    if not a.commit:
        print("\nDRY RUN. Nothing uploaded, nothing changed.")
        print("  Would upload 6 composed PNGs to EPS and PUT product.imageUrls on "
              f"inventory item {SKU}.")
        print("  Price, title, aspects, offer and promoted bid are NOT touched.")
        return 0

    urls = []
    for i, (kind, src, label) in enumerate(plan, 1):
        if kind == "REUSE":
            urls.append(src)
            print(f"  {i}. reuse {label}")
        else:
            u = trading_upload(src, f"divelight-{i:02d}", token)
            urls.append(u)
            print(f"  {i}. uploaded {label} -> {u[:70]}")

    body = get_item(token)
    prod = body.setdefault("product", {})
    before = list(prod.get("imageUrls") or [])
    prod["imageUrls"] = urls
    body, notes = sanitize_for_put(body)
    for n in notes:
        print(f"  {n}")
    ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{SKU}", token, body)
    if not ok:
        sys.exit("PUT rejected. Images are on EPS but the listing is UNCHANGED.")

    back = get_item(token)
    now = (back.get("product") or {}).get("imageUrls") or []
    print(f"\nverify: inventory item now carries {len(now)} imageUrls "
          f"({'MATCH' if now == urls else 'MISMATCH'})")

    live = live_gallery(token)
    print(f"verify: live LISTING now shows {len(live)} pictures (was {len(current)})")
    if len(live) < len(urls):
        print("  NOTE eBay can lag a gallery change by a few minutes. Re-run to confirm.")

    print(f"\n  before: {len(before)} imageUrls on the inventory item")
    print(f"  after:  {len(urls)}")
    print("  reversal is recorded in the journal by the caller.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
