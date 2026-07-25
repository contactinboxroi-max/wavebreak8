#!/usr/bin/env python3
"""pool_swim_kit_apply.py - build & list the Pool Swim Training Kit: a NEW single-SKU
curated bundle (nothing replaced). Anti-fog mirrored goggles + silicone swim cap +
ear plugs & nose clip 2-in-1 set (w/ case) + quick-dry drawstring mesh gear bag =
year-round indoor / lap-swim starter kit, one SKU.

Counter-seasonal (indoor pools run all year) - beats the summer-only snorkel/beach
seasonality. Positioning = INDOOR POOL / LAP SWIM / fitness training, deliberately
distinct from open-water snorkel/dive kits so it does NOT cannibalize Pro Dive /
Kids / Family / Care / Cruise. Single-SKU so no multi-variation 25005 risk.

CATEGORY 74051 (Sporting Goods > Water Sports > Swimming > Goggles). Chosen via
Trading GetItem on 8 live comparable swim-kit listings 2026-07-26: 74051 was the
most common leaf (3x, incl 2 near-identical "adult swim goggles combo + ear plugs +
nose clip" kits). FALLBACK if 74051 bounces at --commit publish = 36269 (Swimming >
Other Swimming, 2x, generic mixed-accessory leaf). GetCategoryFeatures/stage-POST
prove nothing; publish is the only real validator (docs/ebay-api.md).

Gallery: 2 composed PNGs (hero + value) EPS-hosted from local files (raw multipart
UploadSiteHostedPictures - the only method that works for local files) + the 4 raw
supplier photos, ALSO EPS-mirrored. Single-SKU listings reject a self-hosted(alicdn)
+EPS mix (error 25014) -> EPS ALL 6. NO packageWeightAndSize (FLAT_RATE free-ship
policy -> avoids error 25101).

SAFE BY DEFAULT:
    python pool_swim_kit_apply.py            # dry-run: prints plan + payloads, no network
    python pool_swim_kit_apply.py --stage    # EPS-upload + inventory item + DRAFT offer (unpublished), GET-verify
    python pool_swim_kit_apply.py --commit   # publish the staged offer -> LIVE (OWNER runs this)

--stage creates nothing buyer-visible (offer stays unpublished). --commit is the
single irreversible step: it publishes the staged offer. OWNER runs --commit after
reviewing the staged draft, then enrolls the NEW ItemID in Promoted Listings
General @ 12% via promoted_apply.py.
"""
import json
import sys
from pathlib import Path

import list as L
from pro_complete_images_apply import upload_local
from eps_upload import upload_one

KIT_PATH = Path(__file__).with_name("product data") / "kits" / "pool_swim_kit.json"
IMG_DIR = Path(__file__).with_name("kit images")
HERO = IMG_DIR / "pool_swim_hero.png"
VALUE = IMG_DIR / "pool_swim_value.png"

SKU = "KIT-pool-swim-kit"
QTY = 2  # slow-velocity rehab: low on-hand
PRICE = "24.99"
CATEGORY = "74051"  # Swimming > Goggles (see module docstring; fallback 36269)

# raw supplier photos of the 4 LOCKED components (main gallery alicdn images)
RAW_GOGGLES = "https://ae01.alicdn.com/kf/S5cbf58e0d16a46c79388352ede9979c9e.jpg"
RAW_CAP = "https://ae01.alicdn.com/kf/Sbf37fd6bfcd04013b7940de9c4d48cf2W.jpg"
RAW_EARNOSE = "https://ae01.alicdn.com/kf/S3226700fefaa4fd689fd15fd964f86cfk.jpg"
RAW_BAG = "https://ae01.alicdn.com/kf/S46e248305ee24f04bdca64e91fc21364y.jpg"

TITLE = "Swim Training Kit Anti-Fog Goggles Silicone Cap Ear Plugs Nose Clip Mesh Bag"

DESC_HTML = (
    "<h2>Pool Swim Training Kit - everything a lap swimmer needs, one bundle</h2>"
    "<p>Anti-fog goggles, a silicone cap, an ear plugs and nose clip set, and a "
    "quick-dry mesh bag to carry it all. Built for indoor pools, gym laps and swim "
    "training - year round, not just summer. One order, one box.</p>"
    "<ul>"
    "<li><b>SEE CLEARLY, SWIM LONGER - anti-fog mirrored goggles:</b> anti-fog, "
    "UV-tinted lenses give a clear leak-free view lap after lap. Soft silicone "
    "gaskets seal without leaving pressure marks, with an adjustable strap.</li>"
    "<li><b>CUT DRAG, PROTECT HAIR - silicone swim cap:</b> a snug solid silicone "
    "cap keeps hair out of your face, reduces drag and shields hair from chlorine.</li>"
    "<li><b>KEEP WATER OUT - ear plugs and nose clip set:</b> soft silicone ear "
    "plugs plus a nose clip keep water and chlorine out of your ears and sinuses, "
    "with a small carry case so nothing gets lost.</li>"
    "<li><b>CARRY AND DRAIN - quick-dry mesh bag:</b> a ventilated drawstring mesh "
    "bag holds the whole kit, drains pool water and dries fast so nothing sits wet.</li>"
    "</ul>"
    "<p><b>Why the kit:</b> a swimmer buying these one at a time pays multiple "
    "shipments from multiple sellers. This is the whole set at one bundle price, "
    "ready for the pool.</p>"
    "<p><b>Clear-View Guarantee:</b> not satisfied within 30 days? Full refund - we "
    "even cover return shipping. Zero risk.</p>"
    "<p>Fast, tracked shipping. wavebreak8 - water gear that just works.</p>"
)

ASPECTS = {
    "Brand": ["Unbranded"],
    "MPN": ["Does Not Apply"],
    "Type": ["Swim Training Set"],
    "Color": ["Black"],
    "Department": ["Unisex Adults"],
    "Bundle Listing": ["Yes"],
    "Sport": ["Swimming"],
    "Material": ["Silicone"],
    "Lens Color": ["Mirrored"],
    "Features": ["Anti-Fog", "UV Protection", "Adjustable Strap"],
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
    commit = "--commit" in args
    stage = "--stage" in args
    mode = "COMMIT (publish LIVE)" if commit else ("STAGE (draft, not live)" if stage else "DRY-RUN")

    for p in (HERO, VALUE):
        if not p.exists():
            sys.exit(f"Missing {p}. Run: python compose_pool_swim_images.py")
    if len(TITLE) > 80:
        sys.exit(f"Title {len(TITLE)} > 80: {TITLE!r}")

    kit = json.loads(KIT_PATH.read_text(encoding="utf-8"))

    print(f"ENV {L.env_name()}  mode={mode}")
    print(f"SKU    {SKU}   CAT {CATEGORY}")
    print(f"TITLE  ({len(TITLE)}) {TITLE}")
    print(f"PRICE  ${PRICE}   landed ${kit.get('landedTotalEst')}   qty {QTY}")
    print(f"IMAGES hero+value (EPS) + 4 raw supplier photos = 6")

    if not (stage or commit):
        print("\n--- DRY-RUN (no network). Payloads below. ---")
        gallery = ["<EPS hero>", "<EPS value>", RAW_GOGGLES, RAW_CAP, RAW_EARNOSE, RAW_BAG]
        print(f"\n[item] PUT /sell/inventory/v1/inventory_item/{SKU}")
        print(json.dumps(build_inventory_item(gallery), indent=2, ensure_ascii=False))
        print(f"\n[offer] POST /sell/inventory/v1/offer")
        print(json.dumps(build_offer(), indent=2, ensure_ascii=False))
        print(f"\n[--commit only] POST /sell/inventory/v1/offer/{{offerId}}/publish  (go live)")
        print("\nDRY-RUN done. Nothing written. --stage builds the draft (unpublished).")
        return

    token = L.mint_access_token()

    if commit:
        oid = existing_offer_id(SKU, token)
        if not oid:
            sys.exit("No staged offer found. Run --stage first.")
        ok, resp = L.api("POST", f"/sell/inventory/v1/offer/{oid}/publish", token)
        if not ok:
            sys.exit("Publish rejected - see error above (if categoryId 74051 fails, try 36269).")
        print(f"\nLIVE. listingId={resp.get('listingId')}  offerId={oid}")
        print("NEXT: add ItemID + offerId to listings.json + fulfillment.json, update CLAUDE.md"
              " Live listings, run verify.py, then enroll the NEW ItemID in Promoted Listings"
              " @ 12% via promoted_apply.py.")
        return

    # ---- STAGE ----
    # 1) EPS-host the 2 local composed PNGs
    hero_eps = upload_local(HERO, "pool-swim-hero", token)
    print(f"  OK hero     -> {hero_eps}")
    value_eps = upload_local(VALUE, "pool-swim-value", token)
    print(f"  OK value    -> {value_eps}")
    # 2) raw supplier photos MUST also be EPS - single-SKU rejects self-hosted+EPS mix (25014)
    goggles_eps = upload_one("pool-swim-goggles", RAW_GOGGLES, token)
    print(f"  OK goggles  -> {goggles_eps}")
    cap_eps = upload_one("pool-swim-cap", RAW_CAP, token)
    print(f"  OK cap      -> {cap_eps}")
    earnose_eps = upload_one("pool-swim-earnose", RAW_EARNOSE, token)
    print(f"  OK earnose  -> {earnose_eps}")
    bag_eps = upload_one("pool-swim-bag", RAW_BAG, token)
    print(f"  OK bag      -> {bag_eps}")
    gallery = [hero_eps, value_eps, goggles_eps, cap_eps, earnose_eps, bag_eps]

    # 3) inventory item
    ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{SKU}", token,
                  build_inventory_item(gallery))
    if not ok:
        sys.exit("Stopped: inventory item PUT failed.")
    print(f"  OK inventory_item {SKU}")

    # 4) offer (create or update, stays UNPUBLISHED)
    oid = existing_offer_id(SKU, token)
    if oid:
        ok, _ = L.api("PUT", f"/sell/inventory/v1/offer/{oid}", token, build_offer())
        print(f"  {'OK' if ok else 'FAIL'} offer update ({oid})")
    else:
        ok, resp = L.api("POST", "/sell/inventory/v1/offer", token, build_offer())
        oid = resp.get("offerId") if ok else None
        print(f"  {'OK' if ok else 'FAIL'} offer create -> {oid}")
    if not ok:
        sys.exit("Stopped: offer create/update failed (check categoryId 74051 leaf-validity above).")

    # 5) GET-verify staged item + offer
    ok, it = L.api("GET", f"/sell/inventory/v1/inventory_item/{SKU}", token)
    imgs = it.get("product", {}).get("imageUrls", []) if ok else []
    ok2, off = L.api("GET", f"/sell/inventory/v1/offer/{oid}", token)
    print("\nVERIFY (staged, unpublished):")
    print(f"  images {len(imgs)}: [0]={'hero OK' if imgs and imgs[0]==hero_eps else 'MISMATCH'}"
          f" [1]={'value OK' if len(imgs)>1 and imgs[1]==value_eps else 'MISMATCH'}")
    print(f"  price  {off.get('pricingSummary',{}).get('price',{}).get('value')}  "
          f"cat {off.get('categoryId')}  status {off.get('status')}")
    print(f"\nSTAGED. offerId={oid}. Nothing buyer-visible yet.")
    print("Review, then go LIVE with:  python pool_swim_kit_apply.py --commit")


if __name__ == "__main__":
    main()
