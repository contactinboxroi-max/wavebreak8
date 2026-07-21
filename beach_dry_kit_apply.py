#!/usr/bin/env python3
"""beach_dry_kit_apply.py - build & list the Beach Dry Kit: a single-SKU curated
bundle (waterproof 6L roll-top dry bag + floating waterproof phone pouch). New
need-segment (haul + protect valuables at the water), zero overlap with the
snorkel/mask listings, natural upsell to every snorkel buyer.

Single SKU (KIT-beach-dry-kit), no variations -> cleanest cold-start listing under
the slow-velocity rehab rule. Category 87089 (Water Sports > Kayaking, Canoeing &
Rafting > Accessories) - the modal leaf real dry-bag listings use (Browse-verified).

Gallery: composed hero + value PNGs (EPS-hosted from local files - raw multipart
UploadSiteHostedPictures, the ONLY method that works for local files) followed by
the raw supplier bag + pouch photos. Mixing EPS + alicdn URLs is fine for a
single-SKU listing (error 25014 only bites variation image sets). NO
packageWeightAndSize (FLAT_RATE free-ship policy -> avoids error 25101).

SAFE BY DEFAULT:
    python beach_dry_kit_apply.py            # dry-run: prints plan + payloads, no network
    python beach_dry_kit_apply.py --stage    # EPS-upload + create inventory item + DRAFT offer (unpublished), GET-verify
    python beach_dry_kit_apply.py --publish   # publish the staged offer -> LIVE (OWNER runs this)

--stage creates nothing buyer-visible (offer stays unpublished). --publish is the
single irreversible step: OWNER runs it after reviewing the staged draft.
"""
import json
import sys
from pathlib import Path

import active_listings as A
import list as L
from pro_complete_images_apply import upload_local
from eps_upload import upload_one

KIT_PATH = Path(__file__).with_name("product data") / "kits" / "beach_dry_kit.json"
IMG_DIR = Path(__file__).with_name("kit images")
HERO = IMG_DIR / "beach_hero.png"
VALUE = IMG_DIR / "beach_value.png"

SKU = "KIT-beach-dry-kit"
QTY = 2  # slow-velocity rehab: low on-hand
PRICE = "21.99"
CATEGORY = "87089"

# raw supplier photos (Blue 6L bag = code L; Black floating pouch) - honest to hero
RAW_BAG = "https://ae-pic-a1.aliexpress-media.com/kf/S6cfe03f3bc2441139d0ac85f20fb9cf9Y.jpg"
RAW_POUCH = "https://ae01.alicdn.com/kf/S948f27dee3fc4c719ba446a43cfc241aP.jpg"

TITLE = "Beach Dry Kit: Waterproof 6L Roll-Top Dry Bag + Floating Phone Pouch"

DESC_HTML = (
    "<h2>Beach Dry Kit - keep your phone, keys & wallet dry at the water</h2>"
    "<p>Two waterproof essentials in one bundle. Hit the beach, kayak, pool or "
    "boat the day it arrives - your valuables stay dry, and the phone pouch "
    "floats if it goes overboard.</p>"
    "<ul>"
    "<li><b>6L roll-top dry bag</b> - fold-and-clip roll-top seal keeps water "
    "out. Holds phone, keys, wallet, a shirt and snacks. Adjustable strap.</li>"
    "<li><b>Floating waterproof phone pouch</b> - clear touch-through window, "
    "full waterproof seal, and it <b>floats</b> so a dropped phone won't sink. "
    "Neck strap included.</li>"
    "</ul>"
    "<p><b>Why the kit:</b> a dry bag keeps the bulk of your gear dry; the "
    "floating pouch protects the one thing you can't replace - your phone - and "
    "keeps it reachable. Buying both separately costs more and ships in two "
    "boxes. This is both, one bundle price, one order.</p>"
    "<p>Fast dispatch. Message us with any question.</p>"
)

ASPECTS = {
    "Brand": ["Unbranded"],
    "MPN": ["Does Not Apply"],
    "Type": ["Dry Bag"],
    "Bundle Listing": ["Yes"],
    "Sport/Activity": ["Kayaking", "Swimming", "Beach"],
    "Color": ["Blue"],
    "Features": ["Waterproof", "Floating", "Roll-Top"],
    "Country/Region of Manufacture": ["China"],
}


def build_inventory_item(gallery):
    return {
        "availability": {"shipToLocationAvailability": {"quantity": QTY}},
        "condition": "NEW",
        "product": {
            "title": TITLE[:80],
            "description": DESC_HTML,
            "aspects": ASPECTS,
            "imageUrls": gallery[:24],
        },
    }


def build_offer():
    return {
        "sku": SKU,
        "marketplaceId": "EBAY_US",
        "format": "FIXED_PRICE",
        "availableQuantity": QTY,
        "categoryId": CATEGORY,
        "listingDescription": DESC_HTML,
        "pricingSummary": {"price": {"value": PRICE, "currency": "USD"}},
        "listingPolicies": {
            "fulfillmentPolicyId": L.cfg("EBAY_FULFILLMENT_POLICY_ID", required=True),
            "paymentPolicyId": L.cfg("EBAY_PAYMENT_POLICY_ID", required=True),
            "returnPolicyId": L.cfg("EBAY_RETURN_POLICY_ID", required=True),
        },
        "merchantLocationKey": L.cfg("EBAY_MERCHANT_LOCATION_KEY", required=True),
    }


def existing_offer_id(sku, token):
    ok, resp = L.api("GET", f"/sell/inventory/v1/offer?sku={sku}", token)
    if ok:
        for off in resp.get("offers", []):
            if off.get("sku") == sku:
                return off.get("offerId")
    return None


def main():
    args = sys.argv[1:]
    publish = "--publish" in args
    stage = "--stage" in args
    mode = "PUBLISH (LIVE)" if publish else ("STAGE (draft, not live)" if stage else "DRY-RUN")

    for p in (HERO, VALUE):
        if not p.exists():
            sys.exit(f"Missing {p}. Run: python compose_beach_images.py")
    if len(TITLE) > 80:
        sys.exit(f"Title {len(TITLE)} > 80: {TITLE!r}")

    kit = json.loads(KIT_PATH.read_text(encoding="utf-8"))
    if (kit.get("score") or {}).get("verdict") != "GREEN":
        print(f"WARN verdict={(kit.get('score') or {}).get('verdict')} (not GREEN).")

    print(f"ENV {L.env_name()}  mode={mode}")
    print(f"SKU    {SKU}   CAT {CATEGORY}")
    print(f"TITLE  ({len(TITLE)}) {TITLE}")
    print(f"PRICE  ${PRICE}   landed ${kit.get('landedTotalEst')}   qty {QTY}")
    print(f"IMAGES hero+value (EPS) + 2 raw supplier photos = 4")

    if not (stage or publish):
        print("\n--- DRY-RUN (no network). Payloads below. ---")
        gallery = ["<EPS hero>", "<EPS value>", RAW_BAG, RAW_POUCH]
        print(f"\n[item] PUT /sell/inventory/v1/inventory_item/{SKU}")
        print(json.dumps(build_inventory_item(gallery), indent=2, ensure_ascii=False))
        print(f"\n[offer] POST /sell/inventory/v1/offer")
        print(json.dumps(build_offer(), indent=2, ensure_ascii=False))
        print(f"\n[--publish only] POST /sell/inventory/v1/offer/{{offerId}}/publish")
        print("\nDRY-RUN done. Nothing written. --stage builds the draft (unpublished).")
        return

    token = L.mint_access_token()

    if publish:
        # publish the already-staged offer -> LIVE
        oid = existing_offer_id(SKU, token)
        if not oid:
            sys.exit("No staged offer found. Run --stage first.")
        ok, resp = L.api("POST", f"/sell/inventory/v1/offer/{oid}/publish", token)
        if not ok:
            sys.exit("Publish rejected - see error above.")
        print(f"\nLIVE. listingId={resp.get('listingId')}  offerId={oid}")
        print("NEXT: add ItemID + offerId to listings.json + fulfillment.json, run verify.py,"
              " REMIND owner to enroll ItemID in Promoted Listings General @ 4%.")
        return

    # ---- STAGE ----
    # 1) EPS-host the two local composed PNGs
    hero_eps = upload_local(HERO, "beach-dry-hero", token)
    print(f"  OK hero  -> {hero_eps}")
    value_eps = upload_local(VALUE, "beach-dry-value", token)
    print(f"  OK value -> {value_eps}")
    # raw supplier photos MUST also be EPS - eBay rejects self-hosted+EPS mix (error 25014),
    # even for a single-SKU listing. Mirror the alicdn URLs into EPS.
    bag_eps = upload_one("beach-dry-bag", RAW_BAG, token)
    print(f"  OK bag   -> {bag_eps}")
    pouch_eps = upload_one("beach-dry-pouch", RAW_POUCH, token)
    print(f"  OK pouch -> {pouch_eps}")
    gallery = [hero_eps, value_eps, bag_eps, pouch_eps]

    # 2) inventory item
    ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{SKU}", token,
                  build_inventory_item(gallery))
    if not ok:
        sys.exit("Stopped: inventory item PUT failed.")
    print(f"  OK inventory_item {SKU}")

    # 3) offer (create or update, stays UNPUBLISHED)
    oid = existing_offer_id(SKU, token)
    if oid:
        ok, _ = L.api("PUT", f"/sell/inventory/v1/offer/{oid}", token, build_offer())
        print(f"  {'OK' if ok else 'FAIL'} offer update ({oid})")
    else:
        ok, resp = L.api("POST", "/sell/inventory/v1/offer", token, build_offer())
        oid = resp.get("offerId") if ok else None
        print(f"  {'OK' if ok else 'FAIL'} offer create -> {oid}")
    if not ok:
        sys.exit("Stopped: offer create/update failed.")

    # 4) GET-verify staged item + offer
    ok, it = L.api("GET", f"/sell/inventory/v1/inventory_item/{SKU}", token)
    imgs = it.get("product", {}).get("imageUrls", []) if ok else []
    ok2, off = L.api("GET", f"/sell/inventory/v1/offer/{oid}", token)
    print("\nVERIFY (staged, unpublished):")
    print(f"  images {len(imgs)}: [0]={'hero OK' if imgs and imgs[0]==hero_eps else 'MISMATCH'}"
          f" [1]={'value OK' if len(imgs)>1 and imgs[1]==value_eps else 'MISMATCH'}")
    print(f"  price  {off.get('pricingSummary',{}).get('price',{}).get('value')}  "
          f"cat {off.get('categoryId')}  status {off.get('status')}")
    print(f"\nSTAGED. offerId={oid}. Nothing buyer-visible yet.")
    print("Review, then go LIVE with:  python beach_dry_kit_apply.py --publish")


if __name__ == "__main__":
    main()
