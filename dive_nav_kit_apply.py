#!/usr/bin/env python3
"""dive_nav_kit_apply.py - build & list the Dive Navigation Kit: a NEW single-SKU
curated bundle (nothing replaced). Wrist dive compass + underwater writing slate
w/ pencil + quick-release coil gear lanyard = navigate / log / secure, one SKU.

New need-segment (underwater navigation + note-taking + gear retention), zero
overlap with the mask/snorkel/beach listings -> natural upsell to snorkel + Pro
Dive buyers. Single SKU (KIT-dive-nav-kit), no variations -> cleanest cold-start
under the slow-velocity rehab rule. Category 1300 (Other Scuba & Snorkeling) -
single-SKU so no multi-variation 25005 risk.

Gallery: 2 composed PNGs (hero + value) EPS-hosted from local files (raw multipart
UploadSiteHostedPictures - the only method that works for local files) + the 3 raw
supplier photos, ALSO EPS-mirrored. Single-SKU listings STILL reject a
self-hosted(alicdn)+EPS mix (error 25014, confirmed on Beach) -> EPS ALL 5. NO
packageWeightAndSize (FLAT_RATE free-ship policy -> avoids error 25101).

SAFE BY DEFAULT:
    python dive_nav_kit_apply.py            # dry-run: prints plan + payloads, no network
    python dive_nav_kit_apply.py --stage    # EPS-upload + inventory item + DRAFT offer (unpublished), GET-verify
    python dive_nav_kit_apply.py --commit   # publish the staged offer -> LIVE (OWNER runs this)

--stage creates nothing buyer-visible (offer stays unpublished). --commit is the
single irreversible step: it publishes the staged offer. OWNER runs --commit after
reviewing the staged draft, then enrolls the NEW ItemID in Promoted Listings
General @ 12% (token lacks sell.marketing).
"""
import json
import sys
from pathlib import Path

import list as L
from pro_complete_images_apply import upload_local
from eps_upload import upload_one

KIT_PATH = Path(__file__).with_name("product data") / "kits" / "dive_nav_kit.json"
IMG_DIR = Path(__file__).with_name("kit images")
HERO = IMG_DIR / "dive_nav_hero.png"
VALUE = IMG_DIR / "dive_nav_value.png"

SKU = "KIT-dive-nav-kit"
QTY = 2  # slow-velocity rehab: low on-hand
PRICE = "34.99"
CATEGORY = "1300"

# raw supplier photos of the 3 LOCKED components (main gallery alicdn images)
RAW_COMPASS = "https://ae-pic-a1.aliexpress-media.com/kf/Secd6d4622454479fb406f78deb6b85ac8.jpg"
RAW_SLATE = "https://ae-pic-a1.aliexpress-media.com/kf/Sebaa95c0d29b4df98d7c6205fbd65f6dr.jpg"
RAW_LANYARD = "https://ae-pic-a1.aliexpress-media.com/kf/Sfc9c84f26cf64f648bfef110a26b251bQ.jpg"

TITLE = "Scuba Diving Navigation Kit Wrist Compass + Slate + Pencil + Coil Gear Lanyard"

DESC_HTML = (
    "<h2>Dive Navigation Kit - navigate, log &amp; secure, all in one bundle</h2>"
    "<p>Three tools every diver needs, packed as one kit: find your way, record your "
    "dive, and keep it all clipped on so nothing floats off. One order, one box.</p>"
    "<ul>"
    "<li><b>NAVIGATE - luminous wrist compass:</b> side-read bearing with a rotating "
    "bezel to lock a heading and find your way back to the boat or shore. Luminous "
    "face reads in low light; adjustable strap fits over a wetsuit.</li>"
    "<li><b>LOG IT - waterproof slate + pencil:</b> attached pencil to record depth, "
    "air, times or sketch a site map underwater. Wipes clean and reuses every dive.</li>"
    "<li><b>SECURE IT - quick-release coil lanyard:</b> spring coil clips your compass "
    "&amp; slate to a BCD D-ring so gear can't drift away or drop to the seabed. "
    "Quick-release buckle to detach in a second.</li>"
    "</ul>"
    "<p><b>Why the kit:</b> a diver hunting these one at a time pays three shipments "
    "from three sellers. This is the whole navigation set at one bundle price, ready "
    "to dive.</p>"
    "<p><b>Clear-View Guarantee:</b> not satisfied within 30 days? Full refund - we "
    "even cover return shipping. Zero risk.</p>"
    "<p>Fast, tracked shipping. wavebreak8 - snorkel &amp; dive gear that just works.</p>"
)

ASPECTS = {
    "Brand": ["Unbranded"],
    "MPN": ["Does Not Apply"],
    "Type": ["Compass"],
    "Bundle Listing": ["Yes"],
    "Sport/Activity": ["Scuba Diving", "Snorkeling"],
    "Features": ["Luminous", "Waterproof"],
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
            sys.exit(f"Missing {p}. Run: python compose_dive_nav_images.py")
    if len(TITLE) > 80:
        sys.exit(f"Title {len(TITLE)} > 80: {TITLE!r}")

    kit = json.loads(KIT_PATH.read_text(encoding="utf-8"))

    print(f"ENV {L.env_name()}  mode={mode}")
    print(f"SKU    {SKU}   CAT {CATEGORY}")
    print(f"TITLE  ({len(TITLE)}) {TITLE}")
    print(f"PRICE  ${PRICE}   landed ${kit.get('landedTotalEst')}   qty {QTY}")
    print(f"IMAGES hero+value (EPS) + 3 raw supplier photos = 5")

    if not (stage or commit):
        print("\n--- DRY-RUN (no network). Payloads below. ---")
        gallery = ["<EPS hero>", "<EPS value>", RAW_COMPASS, RAW_SLATE, RAW_LANYARD]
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
            sys.exit("Publish rejected - see error above.")
        print(f"\nLIVE. listingId={resp.get('listingId')}  offerId={oid}")
        print("NEXT: add ItemID + offerId to listings.json + fulfillment.json, update CLAUDE.md"
              " Live listings, run verify.py, REMIND owner to enroll the NEW ItemID in Promoted"
              " Listings General @ 12% (token lacks sell.marketing).")
        return

    # ---- STAGE ----
    # 1) EPS-host the 2 local composed PNGs
    hero_eps = upload_local(HERO, "dive-nav-hero", token)
    print(f"  OK hero     -> {hero_eps}")
    value_eps = upload_local(VALUE, "dive-nav-value", token)
    print(f"  OK value    -> {value_eps}")
    # 2) raw supplier photos MUST also be EPS - single-SKU rejects self-hosted+EPS mix (25014)
    compass_eps = upload_one("dive-nav-compass", RAW_COMPASS, token)
    print(f"  OK compass  -> {compass_eps}")
    slate_eps = upload_one("dive-nav-slate", RAW_SLATE, token)
    print(f"  OK slate    -> {slate_eps}")
    lanyard_eps = upload_one("dive-nav-lanyard", RAW_LANYARD, token)
    print(f"  OK lanyard  -> {lanyard_eps}")
    gallery = [hero_eps, value_eps, compass_eps, slate_eps, lanyard_eps]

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
        sys.exit("Stopped: offer create/update failed.")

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
    print("Review, then go LIVE with:  python dive_nav_kit_apply.py --commit")


if __name__ == "__main__":
    main()
