#!/usr/bin/env python3
"""family_images_apply.py - swap the composed family hero + value images into the
LIVE Family Snorkel Bundle listing (single SKU KIT-family-bundle).

The listing was published with images copied wholesale from the adult Complete-tier
SKU, so its first two images are the PRO DIVE KIT composites (wrong brand text) and
it carries a mesh-bag photo the bundle does not include. This fixes the gallery:

  [0] family_hero.png  (EPS-hosted)   <- was PRO DIVE KIT composite hero
  [1] family_value.png (EPS-hosted)   <- was PRO DIVE KIT composite value banner
  [2..] raw adult gear photos + kids Blue set photo  (mesh-bag photo dropped)

Local PNG upload uses raw multipart UploadSiteHostedPictures (CLAUDE.md gotcha:
the text/xml <PictureData> helper fails).

SAFE BY DEFAULT: dry-run prints the plan, touches nothing. Live (EPS upload +
inventory PUT sync live + republish offer) only with --commit. GET-verifies.

    python family_images_apply.py            # dry-run
    python family_images_apply.py --commit    # go LIVE (upload + swap + republish)
"""
import sys
import uuid
import re
from pathlib import Path

import requests

import active_listings as A
import list as L

SKU = "KIT-family-bundle"
IMG_DIR = Path(__file__).with_name("kit images")
HERO = IMG_DIR / "family_hero.png"
VALUE = IMG_DIR / "family_value.png"

# raw product photos to KEEP after the two composites (adult gear shots + kids).
# mesh-bag / anti-fog photos deliberately excluded - not in this bundle.
KEEP_IMAGES = [
    "https://i.ebayimg.com/00/s/NzUwWDc1MA==/z/NWkAAeSwgRBobK9s/$_57.JPG?set_id=880000500F",
    "https://i.ebayimg.com/00/s/NzUwWDc1MA==/z/o-MAAeSwq61obK9s/$_57.JPG?set_id=880000500F",
    "https://i.ebayimg.com/00/s/ODAwWDgwMA==/z/VR4AAeSwkXdobK9s/$_57.JPG?set_id=880000500F",
    "https://i.ebayimg.com/00/s/ODAwWDgwMA==/z/mMMAAeSwOdFobK9s/$_57.JPG?set_id=880000500F",
    "https://i.ebayimg.com/00/s/ODAwWDgwMA==/z/GZwAAeSwpx9qWddX/$_12.JPG?set_id=880000500F",
]

TRADING_HOST = {
    "sandbox":    "https://api.sandbox.ebay.com/ws/api.dll",
    "production": "https://api.ebay.com/ws/api.dll",
}


def upload_local(path, name, token):
    """Raw multipart UploadSiteHostedPictures for a LOCAL file -> EPS FullURL."""
    boundary = "----ebaymime" + uuid.uuid4().hex
    xml = ('<?xml version="1.0" encoding="utf-8"?>'
           '<UploadSiteHostedPicturesRequest xmlns="urn:ebay:apis:eBLBaseComponents">'
           '<ErrorLanguage>en_US</ErrorLanguage><WarningLevel>High</WarningLevel>'
           f'<PictureName>{name}</PictureName>'
           '<PictureSet>Supersize</PictureSet>'
           '</UploadSiteHostedPicturesRequest>')
    data = path.read_bytes()
    body = b"".join([
        f"--{boundary}\r\n".encode(),
        b'Content-Disposition: form-data; name="XML Payload"\r\n',
        b"Content-Type: text/xml; charset=utf-8\r\n\r\n",
        xml.encode("utf-8"), b"\r\n",
        f"--{boundary}\r\n".encode(),
        f'Content-Disposition: form-data; name="image"; filename="{path.name}"\r\n'.encode(),
        b"Content-Type: application/octet-stream\r\n\r\n",
        data, b"\r\n",
        f"--{boundary}--\r\n".encode(),
    ])
    headers = {
        "X-EBAY-API-CALL-NAME": "UploadSiteHostedPictures",
        "X-EBAY-API-SITEID": "0",
        "X-EBAY-API-COMPATIBILITY-LEVEL": "1155",
        "X-EBAY-API-IAF-TOKEN": token,
        "Content-Type": f"multipart/form-data; boundary={boundary}",
    }
    r = requests.post(TRADING_HOST[L.env_name()], headers=headers, data=body, timeout=90)
    xmlr = r.text
    ack = A.tag(xmlr, "Ack")
    full = A.tag(xmlr, "FullURL")
    if ack not in ("Success", "Warning") or not full:
        errs = "; ".join(re.findall(r"<LongMessage>(.*?)</LongMessage>", xmlr, re.S)) or xmlr[:400]
        raise RuntimeError(f"{name}: EPS upload failed ({ack}): {errs}")
    return full


def offer_id(token):
    ok, resp = L.api("GET", f"/sell/inventory/v1/offer?sku={SKU}", token)
    if ok:
        for off in resp.get("offers", []):
            if off.get("sku") == SKU:
                return off.get("offerId")
    return None


def main():
    commit = "--commit" in sys.argv[1:]
    mode = "COMMIT (LIVE)" if commit else "DRY-RUN"

    for p in (HERO, VALUE):
        if not p.exists():
            sys.exit(f"Missing {p}. Run: python compose_family_images.py")

    token = L.mint_access_token()
    print(f"ENV {L.env_name()}  mode={mode}\n")

    ok, it = L.api("GET", f"/sell/inventory/v1/inventory_item/{SKU}", token)
    if not ok:
        sys.exit(f"Could not GET inventory item {SKU}.")
    cur = it.get("product", {}).get("imageUrls", [])
    print(f"Current gallery: {len(cur)} imgs")
    print(f"  [0] {cur[0] if cur else '?'}  (PRO composite -> replace)")
    print(f"  [1] {cur[1] if len(cur) > 1 else '?'}  (PRO composite -> replace)")
    print(f"\nNew gallery: family_hero, family_value + {len(KEEP_IMAGES)} raw photos "
          f"= {2 + len(KEEP_IMAGES)} imgs (mesh-bag photo dropped).")

    if not commit:
        print("\nDRY-RUN. Nothing uploaded/written. Re-run with --commit to go live.")
        return

    hero_eps = upload_local(HERO, "family-hero", token)
    print(f"  OK hero  -> {hero_eps}")
    value_eps = upload_local(VALUE, "family-value", token)
    print(f"  OK value -> {value_eps}")

    it["product"]["imageUrls"] = [hero_eps, value_eps] + KEEP_IMAGES
    ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{SKU}", token, it)
    print(f"  {'OK' if ok else 'FAIL'} PUT {SKU} ({2 + len(KEEP_IMAGES)} imgs)")
    if not ok:
        sys.exit("Stopped: inventory PUT failed.")

    oid = offer_id(token)
    if not oid:
        sys.exit("Could not resolve offerId for republish.")
    ok, resp = L.api("POST", f"/sell/inventory/v1/offer/{oid}/publish", token)
    print(f"\n{'LIVE. listingId=' + str(resp.get('listingId')) if ok else 'Republish rejected.'}")

    ok, it = L.api("GET", f"/sell/inventory/v1/inventory_item/{SKU}", token)
    nimgs = it.get("product", {}).get("imageUrls", []) if ok else []
    print("\nVERIFY:")
    print(f"  count {len(nimgs)}")
    print(f"  [0] {'OK' if nimgs and nimgs[0] == hero_eps else 'MISMATCH'}  {nimgs[0] if nimgs else '?'}")
    print(f"  [1] {'OK' if len(nimgs) > 1 and nimgs[1] == value_eps else 'MISMATCH'}  {nimgs[1] if len(nimgs) > 1 else '?'}")


if __name__ == "__main__":
    main()
