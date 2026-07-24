#!/usr/bin/env python3
"""cruise_kit_apply.py - build & list the Cruise Essentials Kit: a NEW single-SKU
curated bundle (nothing replaced). Floating phone pouch + magnetic cabin hooks (3pc)
+ RFID waterproof passport wallet + cruise lanyard w/ waterproof card holder +
retractable badge reel = shore days + cabin hacks, one SKU.

Counter-seasonal (winter Caribbean cruise) - fills the summer snorkel/dive trough.
Positioning = cruise cabin + shore essentials, NOT dry-focused (avoids cannibalizing
Beach v3). Category 33697 (Travel Accessories, NOT scuba) - single-SKU so no
multi-variation 25005 risk.

Gallery: 2 composed PNGs (hero + value) EPS-hosted from local files (raw multipart
UploadSiteHostedPictures - the only method that works for local files) + the 5 raw
supplier photos, ALSO EPS-mirrored. Single-SKU listings STILL reject a
self-hosted(alicdn)+EPS mix (error 25014, confirmed on Beach) -> EPS ALL 7. NO
packageWeightAndSize (FLAT_RATE free-ship policy -> avoids error 25101).

SAFE BY DEFAULT:
    python cruise_kit_apply.py            # dry-run: prints plan + payloads, no network
    python cruise_kit_apply.py --stage    # EPS-upload + inventory item + DRAFT offer (unpublished), GET-verify
    python cruise_kit_apply.py --commit   # publish the staged offer -> LIVE (OWNER runs this)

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

KIT_PATH = Path(__file__).with_name("product data") / "kits" / "cruise_kit.json"
IMG_DIR = Path(__file__).with_name("kit images")
HERO = IMG_DIR / "cruise_hero.png"
VALUE = IMG_DIR / "cruise_value.png"

SKU = "KIT-cruise-kit"
QTY = 2  # slow-velocity rehab: low on-hand
PRICE = "29.99"
CATEGORY = "93839"  # Travel > Travel Accessories > Other Travel Accessories (leaf
# under 33697's parent). Category odyssey: 33697 (parent, not a leaf) -> 25005;
# 169271 (ID & Document Holders, a real leaf) -> 25019 "account not approved for
# this high-risk category" (gated for rehab acct). 93839 = mainstream Travel
# leaf, proven listable by 4 live comparable travel-kit listings (Trading
# GetItem), low-risk -> not gated. GetCategoryFeatures/stage-POST both proved
# nothing; publish is the only real validator.

# raw supplier photos of the 5 LOCKED components (main gallery alicdn images)
RAW_POUCH = "https://ae-pic-a1.aliexpress-media.com/kf/Scc40d36ff3e4469fa0e3c097d568e162y.jpg"
RAW_HOOKS = "https://ae-pic-a1.aliexpress-media.com/kf/S98110551e29c40dd8f62233fcb9961f9k.jpg"
RAW_RFID = "https://ae-pic-a1.aliexpress-media.com/kf/S9b9ceecd36c94dabb70207bfcebab3227.jpg"
RAW_LANYARD = "https://ae-pic-a1.aliexpress-media.com/kf/S57f36bf7de0b41d08c675ad47d108812q.jpg"
RAW_BADGE = "https://ae-pic-a1.aliexpress-media.com/kf/S0028ebcdda1f46ada48d5d63886b9423F.jpg"

TITLE = "Cruise Essentials Kit Floating Phone Pouch Magnetic Hooks RFID Passport Lanyard"

DESC_HTML = (
    "<h2>Cruise Essentials Kit - shore days &amp; cabin hacks, all in one bundle</h2>"
    "<p>Five things every cruiser wishes they packed, together as one kit: keep your "
    "phone dry, tame a tiny cabin, protect your documents, and keep your room card on "
    "you. One order, one box.</p>"
    "<ul>"
    "<li><b>KEEP YOUR PHONE DRY - floating airbag pouch:</b> seals out water and floats "
    "if it goes overboard or into the pool. Touchscreen still works through the window; "
    "perfect for shore excursions and beach days.</li>"
    "<li><b>TAME THE CABIN - 3 magnetic hooks:</b> cruise cabin walls are steel. Three "
    "heavy-duty magnetic hooks hang wet swimsuits, hats, keys and lanyards to free up "
    "scarce space. No adhesive, no damage.</li>"
    "<li><b>PROTECT YOUR DOCS - RFID passport wallet:</b> RFID-blocking faux-leather "
    "cover shields your passport and cards from skimming, with a water-resistant shell "
    "for splashes at the rail.</li>"
    "<li><b>WEAR YOUR CARD - lanyard + badge reel:</b> a cruise lanyard with a waterproof "
    "sleeve plus a retractable badge reel so your room card is always on you at the "
    "gangway scan-out.</li>"
    "</ul>"
    "<p><b>Why the kit:</b> a cruiser buying these one at a time pays five shipments from "
    "five sellers. This is the whole set at one bundle price, ready to sail.</p>"
    "<p><b>Smooth-Sailing Guarantee:</b> not satisfied within 30 days? Full refund - we "
    "even cover return shipping. Zero risk.</p>"
    "<p>Fast, tracked shipping. wavebreak8 - travel &amp; water gear that just works.</p>"
)

ASPECTS = {
    "Brand": ["Unbranded"],
    "MPN": ["Does Not Apply"],
    "Type": ["Travel Accessory Set"],
    "Color": ["Multicolor"],  # REQUIRED by 169271 (publish 25002). Kit = mostly
    # black/dark pieces + mixed-color wallet -> Multicolor is the honest bundle value.
    "Department": ["Unisex Adults"],  # REQUIRED by 169271 (publish 25002). Cruise
    # kit is gender-neutral adult travel gear.
    "Bundle Listing": ["Yes"],
    "Features": ["RFID Blocking", "Waterproof", "Floating"],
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
            sys.exit(f"Missing {p}. Run: python compose_cruise_images.py")
    if len(TITLE) > 80:
        sys.exit(f"Title {len(TITLE)} > 80: {TITLE!r}")

    kit = json.loads(KIT_PATH.read_text(encoding="utf-8"))

    print(f"ENV {L.env_name()}  mode={mode}")
    print(f"SKU    {SKU}   CAT {CATEGORY}")
    print(f"TITLE  ({len(TITLE)}) {TITLE}")
    print(f"PRICE  ${PRICE}   landed ${kit.get('landedTotalEst')}   qty {QTY}")
    print(f"IMAGES hero+value (EPS) + 5 raw supplier photos = 7")

    if not (stage or commit):
        print("\n--- DRY-RUN (no network). Payloads below. ---")
        gallery = ["<EPS hero>", "<EPS value>", RAW_POUCH, RAW_HOOKS, RAW_RFID, RAW_LANYARD, RAW_BADGE]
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
    hero_eps = upload_local(HERO, "cruise-hero", token)
    print(f"  OK hero     -> {hero_eps}")
    value_eps = upload_local(VALUE, "cruise-value", token)
    print(f"  OK value    -> {value_eps}")
    # 2) raw supplier photos MUST also be EPS - single-SKU rejects self-hosted+EPS mix (25014)
    pouch_eps = upload_one("cruise-pouch", RAW_POUCH, token)
    print(f"  OK pouch    -> {pouch_eps}")
    hooks_eps = upload_one("cruise-hooks", RAW_HOOKS, token)
    print(f"  OK hooks    -> {hooks_eps}")
    rfid_eps = upload_one("cruise-rfid", RAW_RFID, token)
    print(f"  OK rfid     -> {rfid_eps}")
    lanyard_eps = upload_one("cruise-lanyard", RAW_LANYARD, token)
    print(f"  OK lanyard  -> {lanyard_eps}")
    badge_eps = upload_one("cruise-badge", RAW_BADGE, token)
    print(f"  OK badge    -> {badge_eps}")
    gallery = [hero_eps, value_eps, pouch_eps, hooks_eps, rfid_eps, lanyard_eps, badge_eps]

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
        sys.exit("Stopped: offer create/update failed (check categoryId 33697 leaf-validity above).")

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
    print("Review, then go LIVE with:  python cruise_kit_apply.py --commit")


if __name__ == "__main__":
    main()
