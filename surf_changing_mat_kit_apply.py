#!/usr/bin/env python3
"""surf_changing_mat_kit_apply.py - build & list the Surf Wetsuit Changing Mat Kit.

NEW 15th listing, single-SKU (KIT-surf-changing-mat), Path-2 China-dropship. DATA-DECIDED:
picked after the cold-water swim lane was KILLED on margin (neoprene 3pc landed ~$18-22 vs
a $24.99 sold ceiling). Pivoted to a BAG lane (our best-margin SKUs are bags). A wetsuit
changing mat = ONE cheap fabric item (~$7.5 landed) that sells ~$28-32, low comp, one-size
(no fit-return risk). Owns THE CHANGING MOMENT - distinct from our other 4 bag kits.

    1 70cm waterproof-lined wetsuit changing mat that drawstrings into a carry bag (Blue Camo)
    +  floating waterproof phone pouch (reused Cruise/Swim-Buoy/Kayak component)

Category 87089 (Water Sports bag/accessory leaf) - REUSED proven-listable, NOT-gated leaf
(Beach v3 + Adventure Dry Bag + Kayak Deck Bag all LIVE there). VALIDATE at publish.

Gallery: 2 composed PNGs (hero + value) EPS-hosted from local files + 3 raw supplier photos
(mat dual-form + mat 70cm-dims + phone pouch) ALSO EPS-mirrored. Single-SKU rejects a
self-hosted(alicdn)+EPS mix (error 25014) -> EPS ALL 5. NO packageWeightAndSize (FLAT_RATE
free-ship policy "WB8 Intl Free" -> avoids error 25101).

MARGIN: $24.99 = below the ~$28-32 comp avg for velocity, net $7.07 / 28.3% @12% promoted
(CLEARS the 25% bar) on the pooled-free-ship landed; mature 4% = 36.3%. RISK: depends on the
two Choice components pooling to clear the $10 US free-ship threshold - reconfirm at cart.

SAFE BY DEFAULT:
    python surf_changing_mat_kit_apply.py           # dry-run: prints plan + payloads, no network
    python surf_changing_mat_kit_apply.py --stage   # EPS-upload + inventory item + DRAFT offer (unpublished), GET-verify
    python surf_changing_mat_kit_apply.py --commit  # publish -> LIVE (OWNER runs this)

--stage creates nothing buyer-visible (offer stays unpublished). --commit is the single
irreversible step (publish). OWNER runs --commit after reviewing the staged draft, then
enrolls the NEW ItemID in Promoted Listings General @ 12% (promoted_apply.py
"surf-changing-mat-kit" --commit), applies volume pricing, and attaches the video via Seller Hub.
"""
import json
import sys
from pathlib import Path

import list as L
from pro_complete_images_apply import upload_local
from eps_upload import upload_one

KIT_PATH = Path(__file__).with_name("product data") / "kits" / "surf_changing_mat_kit.json"
IMG_DIR = Path(__file__).with_name("kit images")
HERO = IMG_DIR / "surf_changing_mat_hero.png"
VALUE = IMG_DIR / "surf_changing_mat_value.png"

SKU = "KIT-surf-changing-mat"
QTY = 2  # slow-velocity rehab: low on-hand
PRICE = "24.99"
CATEGORY = "87089"  # Water Sports bag/accessory leaf (reused proven, not-gated leaf)

# raw supplier photos - honest to the shipped kit (dual-form mat + flat mat with dims + the
# floating phone pouch). alicdn host = server-side fetchable; the reused pouch ae-pic id was
# EPS-mirrored fine on the Kayak/Cruise kits.
RAW_MAT = "https://ae01.alicdn.com/kf/S21f16807dd26480e8cc325e48153697ba.jpg"       # dual form: flat mat + carry bag
RAW_MAT_DIMS = "https://ae01.alicdn.com/kf/S0bb79b2262f947edbaa8dfdb1d3347b8C.jpg"  # flat mat + 70cm/27.56in dims
RAW_POUCH = "https://ae-pic-a1.aliexpress-media.com/kf/Scc40d36ff3e4469fa0e3c097d568e162y.jpg"  # floating pouch (reused)

TITLE = "Surf Wetsuit Changing Mat Waterproof Carry Bag + Floating Phone Pouch Kit"

DESC_HTML = (
    "<h2>Surf Changing Mat Kit - change out of your wetsuit anywhere, sand-free</h2>"
    "<p>One order, one box: a 70 cm waterproof-lined changing mat that drawstrings into a "
    "carry bag, plus a floating waterproof phone pouch. For the surfer, open-water swimmer, "
    "triathlete or diver who has to peel off a wetsuit at the beach or the car park and wants "
    "to keep their feet off the sand, the wet suit off the car, and their phone dry.</p>"
    "<ul>"
    "<li><b>Stand-on changing mat:</b> lay the 70 cm (27.56 in) mat flat, stand on it and "
    "change - your feet stay off cold sand, gravel and wet tarmac. One size fits everyone, "
    "no fit guesswork.</li>"
    "<li><b>Cinches into a carry bag:</b> pull the drawstring and the whole mat closes around "
    "your gear into a carry bag with handles - the wet wetsuit rides home off your car seats, "
    "not soaking them.</li>"
    "<li><b>Waterproof-lined:</b> the silver interior holds a dripping wetsuit so the water "
    "stays inside the bag. (It is a lined carry bag, not a submersible dry bag - the pouch "
    "below is the fully-sealed piece.)</li>"
    "<li><b>Floating waterproof phone pouch:</b> clear touch-through window, full waterproof "
    "seal, and it <b>floats</b> - a dropped phone will not sink. Keeps the one thing that must "
    "stay dry, dry.</li>"
    "</ul>"
    "<p><b>Why the kit:</b> changing on a bare beach means sandy feet and a soaked car, and a "
    "bare phone gets wet. This gives you the changing mat AND a floating phone pouch at one "
    "bundle price, instead of hunting two sellers and paying two shipments.</p>"
    "<p><b>Change-Dry Guarantee:</b> not happy within 30 days? Full refund - we even cover "
    "return shipping. Zero risk.</p>"
    "<p>Fast, tracked shipping. wavebreak8 - water gear that just works.</p>"
)

ASPECTS = {
    "Brand": ["Unbranded"],
    "MPN": ["Does Not Apply"],
    "Type": ["Changing Mat"],
    "Bundle Listing": ["Yes"],
    "Sport/Activity": ["Surfing", "Scuba Diving", "Swimming", "Triathlon"],
    "Color": ["Blue Camo"],
    "Features": ["Waterproof", "Foldable", "Sand-Free", "Drawstring"],
    "Material": ["Oxford Cloth", "Polyester"],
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
            sys.exit(f"Missing {p}. Run: python compose_surf_changing_mat_images.py")
    if len(TITLE) > 80:
        sys.exit(f"Title {len(TITLE)} > 80: {TITLE!r}")

    kit = json.loads(KIT_PATH.read_text(encoding="utf-8"))
    verdict = (kit.get("score") or {}).get("verdict")
    if verdict != "GREEN":
        print(f"NOTE verdict={verdict} - review margin before publishing.")

    print(f"ENV {L.env_name()}  mode={mode}")
    print(f"SKU    {SKU}   CAT {CATEGORY}")
    print(f"TITLE  ({len(TITLE)}) {TITLE}")
    print(f"PRICE  ${PRICE}   landed ${kit.get('landedTotalEst')}   qty {QTY}")
    print(f"IMAGES hero+value (EPS) + 3 raw supplier photos = 5")

    if not (stage or commit):
        print("\n--- DRY-RUN (no network). Payloads below. ---")
        gallery = ["<EPS hero>", "<EPS value>", RAW_MAT, RAW_MAT_DIMS, RAW_POUCH]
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
        print("NEXT: apply readyBlocks from surf_changing_mat_kit.json to listings.json +"
              " fulfillment.json, update CLAUDE.md Live listings, run verify.py, enroll the"
              " NEW ItemID in Promoted @ 12% via promoted_apply.py \"surf-changing-mat-kit\""
              " --commit, apply volume pricing, and attach the video via Seller Hub.")
        return

    # ---- STAGE ----
    # 1) EPS-host the 2 local composed PNGs
    hero_eps = upload_local(HERO, "surf-mat-hero", token)
    print(f"  OK hero   -> {hero_eps}")
    value_eps = upload_local(VALUE, "surf-mat-value", token)
    print(f"  OK value  -> {value_eps}")
    # 2) raw supplier photos MUST also be EPS - single-SKU rejects self-hosted+EPS mix (25014)
    mat_eps = upload_one("surf-mat-dual", RAW_MAT, token)
    print(f"  OK mat    -> {mat_eps}")
    dims_eps = upload_one("surf-mat-dims", RAW_MAT_DIMS, token)
    print(f"  OK dims   -> {dims_eps}")
    pouch_eps = upload_one("surf-mat-pouch", RAW_POUCH, token)
    print(f"  OK pouch  -> {pouch_eps}")
    gallery = [hero_eps, value_eps, mat_eps, dims_eps, pouch_eps]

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
    print("Review, then go LIVE with:  python surf_changing_mat_kit_apply.py --commit")


if __name__ == "__main__":
    main()
