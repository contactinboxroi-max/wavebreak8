#!/usr/bin/env python3
"""dive_light_kit_apply.py - build & list the Dive Light Safety Set.

NEW 11th listing, single-SKU (KIT-dive-light), Path-2 China-dropship. DATA-DECIDED:
diving flashlight = best price+demand lane after a Terapeak scout of 5+ low-comp niches
($30.08 avg sold, 56 sellers, 75% free-ship, 90d). Owner accepted the ELECTRONICS risk
(lithium 18650 torch = ship/defect/return risk on a rehab account) knowingly. The MOAT is
an HONEST-SPEC SAFETY SET, not the fake-'300000LM' single-torch junk that floods eBay:

    IP68 / 100M rechargeable 18650 dive torch (battery + hand rope incl)
    +  water-activated clip-on LED marker strobe (300hr, carabiner)

Persona = safety-minded recreational diver (night / wreck / spearfishing). Pro Dive Kit
buyer adjacency, non-cannibalizing. Category 29575 (Scuba & Snorkeling > Lights) -
GetItem-confirmed on 4 live comparables; VALIDATE at publish (publish is the only true test).

Gallery: 2 composed PNGs (hero + value) EPS-hosted from local files + 2 raw supplier
photos (torch + strobe) ALSO EPS-mirrored. Single-SKU rejects a self-hosted(alicdn)+EPS
mix (error 25014) -> EPS ALL 4. NO packageWeightAndSize (FLAT_RATE free-ship policy
"WB8 Intl Free" -> avoids error 25101).

SAFE BY DEFAULT:
    python dive_light_kit_apply.py           # dry-run: prints plan + payloads, no network
    python dive_light_kit_apply.py --stage   # EPS-upload + inventory item + DRAFT offer (unpublished), GET-verify
    python dive_light_kit_apply.py --commit  # publish -> LIVE (OWNER runs this)

--stage creates nothing buyer-visible (offer stays unpublished). --commit is the single
irreversible step (publish). OWNER runs --commit after reviewing the staged draft, then
enrolls the NEW ItemID in Promoted Listings General @ 12% (promoted_apply.py
"dive-light-kit" --commit) and attaches dive_light_branded.mp4 via Seller Hub.
"""
import json
import sys
from pathlib import Path

import list as L
from pro_complete_images_apply import upload_local
from eps_upload import upload_one

KIT_PATH = Path(__file__).with_name("product data") / "kits" / "dive_light_kit.json"
IMG_DIR = Path(__file__).with_name("kit images")
HERO = IMG_DIR / "dive_light_hero.png"
VALUE = IMG_DIR / "dive_light_value.png"

SKU = "KIT-dive-light"
QTY = 2  # slow-velocity rehab: low on-hand
PRICE = "39.99"
CATEGORY = "29575"  # Sporting Goods > Water Sports > Scuba & Snorkeling > Lights

# raw supplier photos - honest to the shipped kit (black IP68 torch; clip-on LED strobe)
RAW_TORCH = "https://ae-pic-a1.aliexpress-media.com/kf/S7eec1ed073844dddbddaac5b7f4b0879J.jpg"
RAW_STROBE = "https://ae-pic-a1.aliexpress-media.com/kf/Sa978fd9d868e427cbc1e31a2511bc3e0G.jpg"

TITLE = "Scuba Diving Flashlight Kit IP68 100M Rechargeable Dive Torch + Safety Strobe"

DESC_HTML = (
    "<h2>Dive Light Safety Set - see, and be seen, underwater</h2>"
    "<p>One order, one box: an honest-spec dive lighting set for the diver who trains "
    "after dark, works wrecks and reefs, or spearfishes in low light. A genuinely "
    "waterproof primary torch to see by, and a water-activated marker strobe so your "
    "buddy and the boat can see you. Built for night divers, spearfishers and dive "
    "students who follow the rule: never dive without a backup light.</p>"
    "<ul>"
    "<li><b>IP68 100M rechargeable dive torch:</b> a real, tested waterproof rating - "
    "not a fake '300000-lumen' claim. Rechargeable 18650 battery and a wrist hand-rope "
    "are included, so it is ready to dive out of the box.</li>"
    "<li><b>Water-activated safety strobe:</b> a clip-on LED marker beacon that switches "
    "on the moment it hits the water. Up to 300 hours of runtime, and a carabiner clips "
    "it to your BCD or gear so you stay visible in dark or choppy water.</li>"
    "<li><b>A set, not a single torch:</b> the light to see with and the beacon to be "
    "seen with, together - the be-seen safety piece a single-torch seller leaves out.</li>"
    "</ul>"
    "<p><b>Why the set:</b> a bright torch lets you see, but it does not make YOU easy to "
    "spot if you surface away from the boat or lose your buddy in the dark. This gives you "
    "both jobs - see and be seen - at one bundle price instead of hunting two sellers and "
    "paying two shipments.</p>"
    "<p><b>Bright-Dive Guarantee:</b> not happy within 30 days? Full refund - we even "
    "cover return shipping. Zero risk.</p>"
    "<p>Fast, tracked shipping. wavebreak8 - water gear that just works.</p>"
)

ASPECTS = {
    "Brand": ["Unbranded"],
    "MPN": ["Does Not Apply"],
    "Type": ["Dive Light"],
    "Bundle Listing": ["Yes"],
    "Sport/Activity": ["Scuba Diving", "Snorkeling", "Spearfishing", "Swimming"],
    "Color": ["Black"],
    "Power Source": ["Rechargeable Battery"],
    "Battery Type": ["Lithium-Ion (18650)"],
    "Waterproof Rating": ["IP68"],
    "Features": ["Rechargeable", "Waterproof", "High Visibility"],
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
            sys.exit(f"Missing {p}. Run: python compose_dive_light_images.py")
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

    if not (stage or commit):
        print("\n--- DRY-RUN (no network). Payloads below. ---")
        gallery = ["<EPS hero>", "<EPS value>", RAW_TORCH, RAW_STROBE]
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
        print("NEXT: apply readyBlocks from dive_light_kit.json to listings.json +"
              " fulfillment.json, update CLAUDE.md Live listings, run verify.py, enroll the"
              " NEW ItemID in Promoted @ 12% via promoted_apply.py \"dive-light-kit\""
              " --commit, and attach dive_light_branded.mp4 via Seller Hub.")
        return

    # ---- STAGE ----
    # 1) EPS-host the 2 local composed PNGs
    hero_eps = upload_local(HERO, "dive-light-hero", token)
    print(f"  OK hero   -> {hero_eps}")
    value_eps = upload_local(VALUE, "dive-light-value", token)
    print(f"  OK value  -> {value_eps}")
    # 2) raw supplier photos MUST also be EPS - single-SKU rejects self-hosted+EPS mix (25014)
    torch_eps = upload_one("dive-light-torch", RAW_TORCH, token)
    print(f"  OK torch  -> {torch_eps}")
    strobe_eps = upload_one("dive-light-strobe", RAW_STROBE, token)
    print(f"  OK strobe -> {strobe_eps}")
    gallery = [hero_eps, value_eps, torch_eps, strobe_eps]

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
    print("Review, then go LIVE with:  python dive_light_kit_apply.py --commit")


if __name__ == "__main__":
    main()
