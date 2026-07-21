#!/usr/bin/env python3
"""pro_complete_images_apply.py - swap the freshly-composed hero + value images
(kit images/kit_hero.png, kit_value.png) into the LIVE Pro Dive Kit Complete tier.

The Complete tier's 8-image set is shared across SKUs v05-v08 because the group's
aspectsImageVariesBy = ["Package Option"] (NOT Color) -> one image set per option.
Index 0 = hero (search thumbnail), index 1 = value banner. We EPS-host the two
local PNGs, replace indices 0 and 1, keep indices 2-7 (bag/anti-fog/base photos),
then republish.

Local PNG upload MUST use raw multipart UploadSiteHostedPictures - the text/xml
<PictureData> helper fails (CLAUDE.md gotcha). <ExternalPictureURL> is for remote
URLs only, so it cannot host a local file.

SAFE BY DEFAULT: dry-run prints the plan and touches nothing. Live, irreversible
(EPS upload + inventory PUT sync live + republish) only with --commit. GET-verifies.

    python pro_complete_images_apply.py            # dry-run
    python pro_complete_images_apply.py --commit    # go LIVE (upload + swap + republish)
"""
import sys
import uuid
import re
from pathlib import Path

import requests

import active_listings as A
import list as L

GROUP_KEY = "dive-mask-and-snorkel-set-with-grp"
COMPLETE_SKUS = [
    "dive-mask-and-snorkel-set-with-v05",
    "dive-mask-and-snorkel-set-with-v06",
    "dive-mask-and-snorkel-set-with-v07",
    "dive-mask-and-snorkel-set-with-v08",
]
IMG_DIR = Path(__file__).with_name("kit images")
HERO = IMG_DIR / "kit_hero.png"   # -> replaces imageUrls[0]
VALUE = IMG_DIR / "kit_value.png"  # -> replaces imageUrls[1]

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


def main():
    commit = "--commit" in sys.argv[1:]
    mode = "COMMIT (LIVE)" if commit else "DRY-RUN"

    for p in (HERO, VALUE):
        if not p.exists():
            sys.exit(f"Missing {p}. Run: python compose_kit_images.py")

    token = L.mint_access_token()
    print(f"ENV {L.env_name()}  mode={mode}\n")

    # show current set from v05 (all 4 complete SKUs share it)
    ok, it0 = L.api("GET", f"/sell/inventory/v1/inventory_item/{COMPLETE_SKUS[0]}", token)
    if not ok:
        sys.exit("Could not GET v05 inventory item.")
    cur = it0.get("product", {}).get("imageUrls", [])
    print(f"Complete-tier image set: {len(cur)} imgs (shared v05-v08 via Package Option)")
    print(f"  [0] hero  from: {cur[0] if cur else '?'}")
    print(f"  [1] value from: {cur[1] if len(cur) > 1 else '?'}")
    print(f"  [2..{len(cur)-1}] KEPT (bag / anti-fog / base photos)")
    print(f"\nUpload local -> EPS, then set [0]=hero [1]=value on {len(COMPLETE_SKUS)} SKUs, republish.")

    if not commit:
        print("\nDRY-RUN. Nothing uploaded/written. Re-run with --commit to go live.")
        return

    # 1) EPS-host the two local PNGs
    hero_eps = upload_local(HERO, "pro-complete-hero", token)
    print(f"  OK hero  -> {hero_eps}")
    value_eps = upload_local(VALUE, "pro-complete-value", token)
    print(f"  OK value -> {value_eps}")

    # 2) swap [0]/[1] on every complete-tier SKU (must stay identical - shared set)
    for sku in COMPLETE_SKUS:
        ok, it = L.api("GET", f"/sell/inventory/v1/inventory_item/{sku}", token)
        if not ok:
            print(f"  SKIP {sku}: GET failed"); continue
        imgs = it.get("product", {}).get("imageUrls", [])
        if len(imgs) < 2:
            print(f"  SKIP {sku}: only {len(imgs)} imgs"); continue
        imgs[0] = hero_eps
        imgs[1] = value_eps
        it["product"]["imageUrls"] = imgs
        ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{sku}", token, it)
        print(f"  {'OK' if ok else 'FAIL'} PUT {sku}")

    # 3) republish group (go live)
    ok, resp = L.api("POST", "/sell/inventory/v1/offer/publish_by_inventory_item_group",
                     token, {"inventoryItemGroupKey": GROUP_KEY, "marketplaceId": "EBAY_US"})
    print(f"\n{'LIVE. listingId=' + str(resp.get('listingId')) if ok else 'Republish rejected.'}")

    # 4) GET-verify new [0]/[1]
    ok, it = L.api("GET", f"/sell/inventory/v1/inventory_item/{COMPLETE_SKUS[0]}", token)
    nimgs = it.get("product", {}).get("imageUrls", []) if ok else []
    print("\nVERIFY (v05):")
    print(f"  [0] {'OK' if nimgs and nimgs[0] == hero_eps else 'MISMATCH'}  {nimgs[0] if nimgs else '?'}")
    print(f"  [1] {'OK' if len(nimgs) > 1 and nimgs[1] == value_eps else 'MISMATCH'}  {nimgs[1] if len(nimgs) > 1 else '?'}")


if __name__ == "__main__":
    main()
