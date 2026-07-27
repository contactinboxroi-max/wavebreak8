#!/usr/bin/env python3
"""swim_buoy_kit_apply.py - build & list the Open Water Swim Buoy Safety Kit.

NEW 10th listing, single-SKU (KIT-swim-buoy), Path-2 China-dropship. DATA-DECIDED:
chosen over 5 other candidates on real eBay Terapeak sold data (26 sellers = low
competition, avg sold ~$24.75) + real AliExpress US-ship landed + Swim Training Kit
buyer adjacency. Differentiator = a SAFETY SYSTEM, not a bare buoy:

    hi-vis orange tow buoy (dry compartment + waist belt)
    +  floating waterproof phone pouch (reused Cruise component)
    +  emergency safety whistle

Persona = open-water swimmer / triathlete; hi-vis orange (dominant sold color); the
buoy is one-size inflatable = ZERO fit-return risk (key rehab-account criterion).
Category 79801 (Swimming > Inflatable Floats & Tubes) - breadcrumb-confirmed on a
comparable sold listing; VALIDATE at publish (publish is the only true test).

Gallery: 2 composed PNGs (hero + value) EPS-hosted from local files + 3 raw supplier
photos ALSO EPS-mirrored. Single-SKU rejects a self-hosted(alicdn)+EPS mix
(error 25014) -> EPS ALL 5. NO packageWeightAndSize (FLAT_RATE free-ship policy
"WB8 Intl Free" -> avoids error 25101).

SAFE BY DEFAULT:
    python swim_buoy_kit_apply.py           # dry-run: prints plan + payloads, no network
    python swim_buoy_kit_apply.py --stage   # EPS-upload + inventory item + DRAFT offer (unpublished), GET-verify
    python swim_buoy_kit_apply.py --commit  # publish -> LIVE (OWNER runs this)

--stage creates nothing buyer-visible (offer stays unpublished). --commit is the single
irreversible step (publish). OWNER runs --commit after reviewing the staged draft, then
enrolls the NEW ItemID in Promoted Listings General @ 12% (promoted_apply.py
"swim-buoy-kit" --commit) and attaches swim_buoy_branded.mp4 via Seller Hub.
"""
import json
import sys
from pathlib import Path

import list as L
from pro_complete_images_apply import upload_local
from eps_upload import upload_one

KIT_PATH = Path(__file__).with_name("product data") / "kits" / "swim_buoy_kit.json"
IMG_DIR = Path(__file__).with_name("kit images")
HERO = IMG_DIR / "swim_buoy_hero.png"
VALUE = IMG_DIR / "swim_buoy_value.png"

SKU = "KIT-swim-buoy"
QTY = 2  # slow-velocity rehab: low on-hand
PRICE = "29.99"
CATEGORY = "79801"

# raw supplier photos - honest to hero (hi-vis orange buoy; black floating pouch; orange whistle)
RAW_BUOY = "https://ae01.alicdn.com/kf/S15f084c84933473d96534aad3d3eb26fO.jpg"
RAW_POUCH = "https://ae-pic-a1.aliexpress-media.com/kf/Scc40d36ff3e4469fa0e3c097d568e162y.jpg"
RAW_WHISTLE = "https://ae01.alicdn.com/kf/S6aeeeedfc8384680a0a311f257ee79aat.jpg"

TITLE = "Open Water Swim Buoy Tow Float Dry Bag + Floating Phone Pouch + Whistle Kit"

DESC_HTML = (
    "<h2>Open Water Swim Buoy Kit - be seen, stay dry, swim safe</h2>"
    "<p>One order, one box: a complete open-water safety system for the swimmer who "
    "trains in lakes, bays and the ocean. A hi-vis tow buoy so boats can see you, a "
    "floating phone pouch so your phone stays dry, and an emergency whistle so you can "
    "signal for help. Built for triathletes, wild swimmers and anyone who swims solo.</p>"
    "<ul>"
    "<li><b>Hi-vis tow buoy with dry compartment:</b> bright orange so boats and "
    "jet-skis spot you in chop. A sealed compartment keeps your phone, keys and "
    "nutrition dry, and the included waist belt tows it behind you without slowing "
    "your stroke.</li>"
    "<li><b>Floating waterproof phone pouch:</b> full waterproof seal with a clear "
    "touch-through window, and it <b>floats</b> - a dropped phone will not sink. Slips "
    "into the buoy or clips to the belt.</li>"
    "<li><b>Emergency safety whistle:</b> a loud, hi-vis whistle to signal for help on "
    "a solo or early-morning swim. The piece a bare-buoy seller leaves out.</li>"
    "</ul>"
    "<p><b>Why the kit:</b> a bare buoy keeps you visible, but it does not keep your "
    "phone reachable or let you call for help. This gives you the full safety system - "
    "be seen, stay dry, be heard - at one bundle price instead of hunting three "
    "sellers and paying three shipments.</p>"
    "<p><b>Safe-Swim Guarantee:</b> not happy within 30 days? Full refund - we even "
    "cover return shipping. Zero risk.</p>"
    "<p>Fast, tracked shipping. wavebreak8 - water gear that just works.</p>"
)

ASPECTS = {
    "Brand": ["Unbranded"],
    "MPN": ["Does Not Apply"],
    "Type": ["Swim Buoy"],
    "Bundle Listing": ["Yes"],
    "Sport/Activity": ["Open Water Swimming", "Triathlon", "Swimming", "Wild Swimming"],
    "Color": ["Orange"],
    "Features": ["High Visibility", "Waterproof", "Inflatable", "Floating"],
    "Material": ["PVC"],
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
            sys.exit(f"Missing {p}. Run: python compose_swim_buoy_images.py")
    if len(TITLE) > 80:
        sys.exit(f"Title {len(TITLE)} > 80: {TITLE!r}")

    kit = json.loads(KIT_PATH.read_text(encoding="utf-8"))
    if (kit.get("score") or {}).get("verdict") != "GREEN":
        print(f"WARN verdict={(kit.get('score') or {}).get('verdict')} (not GREEN).")

    print(f"ENV {L.env_name()}  mode={mode}")
    print(f"SKU    {SKU}   CAT {CATEGORY}")
    print(f"TITLE  ({len(TITLE)}) {TITLE}")
    print(f"PRICE  ${PRICE}   landed ${kit.get('landedTotalEst')}   qty {QTY}")
    print(f"IMAGES hero+value (EPS) + 3 raw supplier photos = 5")

    if not (stage or commit):
        print("\n--- DRY-RUN (no network). Payloads below. ---")
        gallery = ["<EPS hero>", "<EPS value>", RAW_BUOY, RAW_POUCH, RAW_WHISTLE]
        print(f"\n[item] PUT /sell/inventory/v1/inventory_item/{SKU}")
        print(json.dumps(build_inventory_item(gallery), indent=2, ensure_ascii=False))
        print(f"\n[offer] POST /sell/inventory/v1/offer")
        print(json.dumps(build_offer(), indent=2, ensure_ascii=False))
        print(f"\n[--commit only] POST /sell/inventory/v1/offer/{{offerId}}/publish")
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
        print("NEXT: apply readyBlocks from swim_buoy_kit.json to listings.json +"
              " fulfillment.json, update CLAUDE.md Live listings, run verify.py, enroll the"
              " NEW ItemID in Promoted @ 12% via promoted_apply.py \"swim-buoy-kit\""
              " --commit, and attach swim_buoy_branded.mp4 via Seller Hub.")
        return

    # ---- STAGE ----
    # 1) EPS-host the 2 local composed PNGs
    hero_eps = upload_local(HERO, "swim-buoy-hero", token)
    print(f"  OK hero    -> {hero_eps}")
    value_eps = upload_local(VALUE, "swim-buoy-value", token)
    print(f"  OK value   -> {value_eps}")
    # 2) raw supplier photos MUST also be EPS - single-SKU rejects self-hosted+EPS mix (25014)
    buoy_eps = upload_one("swim-buoy-buoy", RAW_BUOY, token)
    print(f"  OK buoy    -> {buoy_eps}")
    pouch_eps = upload_one("swim-buoy-pouch", RAW_POUCH, token)
    print(f"  OK pouch   -> {pouch_eps}")
    whistle_eps = upload_one("swim-buoy-whistle", RAW_WHISTLE, token)
    print(f"  OK whistle -> {whistle_eps}")
    gallery = [hero_eps, value_eps, buoy_eps, pouch_eps, whistle_eps]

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
    print("Review, then go LIVE with:  python swim_buoy_kit_apply.py --commit")


if __name__ == "__main__":
    main()
