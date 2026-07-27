#!/usr/bin/env python3
"""scuba_mesh_gear_bag_kit_apply.py - build & list the Scuba / Snorkel Mesh Gear Bag Kit.

NEW 13th listing, single-SKU (KIT-scuba-gear-bag), Path-2 China-dropship. DATA-DECIDED:
scuba mesh gear bag = a freight-SAFE pivot after a broad Terapeak 90d SOLD scout. The scout
top-pick (kayak anchor lane) was KILLED on a BOM reality-check (dense metal = freight trap).
This lane = 36 sellers, avg sold $34.70, 43% free-ship, light foldable fabric = no freight
trap. A dive/snorkel GEAR-HAUL bag - a job no existing kit does.

    1 large black mesh gear duffle (70x28x28cm, drains + dries, dual handles + side pocket)
    +  floating waterproof phone pouch (reused Cruise/Swim/Kayak component)
    +  20ml mask anti-fog (reused Snorkel Care component)

Category 29576 (Sporting Goods > Water Sports > Scuba & Snorkeling > Gear Bags) - the PROPER
scuba home, GetItem-confirmed on 5 live comparables. VALIDATE not-gated at publish; fallback
87089 (proven-listable) if 25019 gated.

Gallery: 2 composed PNGs (hero + value) EPS-hosted from local files + 4 raw supplier photos
(bag product + beach in-use + phone pouch + anti-fog) ALSO EPS-mirrored. Single-SKU rejects
a self-hosted(alicdn)+EPS mix (error 25014) -> EPS ALL 6. NO packageWeightAndSize (FLAT_RATE
free-ship policy "WB8 Intl Free" -> avoids error 25101).

MARGIN: $34.99 = Terapeak avg sold, net $11.02 / 31.5% @12% promoted = GREEN. Mature 4% =
39.5%. CONDITIONAL on the 3 Choice components pooling into one $10 free-ship cart (planned,
reconfirm at first cart - RED ~13% if they do not pool).

SAFE BY DEFAULT:
    python scuba_mesh_gear_bag_kit_apply.py           # dry-run: prints plan + payloads, no network
    python scuba_mesh_gear_bag_kit_apply.py --stage   # EPS-upload + inventory item + DRAFT offer (unpublished), GET-verify
    python scuba_mesh_gear_bag_kit_apply.py --commit  # publish -> LIVE (OWNER runs this)

--stage creates nothing buyer-visible (offer stays unpublished). --commit is the single
irreversible step (publish). OWNER runs --commit after reviewing the staged draft, then
enrolls the NEW ItemID in Promoted Listings General @ 12% (promoted_apply.py
"scuba-mesh-gear-bag-kit" --commit) and (optionally) attaches the video via Seller Hub.
"""
import json
import sys
from pathlib import Path

import list as L
from pro_complete_images_apply import upload_local
from eps_upload import upload_one

KIT_PATH = Path(__file__).with_name("product data") / "kits" / "scuba_mesh_gear_bag_kit.json"
IMG_DIR = Path(__file__).with_name("kit images")
HERO = IMG_DIR / "scuba_gear_bag_hero.png"
VALUE = IMG_DIR / "scuba_gear_bag_value.png"

SKU = "KIT-scuba-gear-bag"
QTY = 2  # slow-velocity rehab: low on-hand
PRICE = "34.99"
CATEGORY = "29576"  # Scuba & Snorkeling > Gear Bags (GetItem-confirmed on 5 comps). Fallback 87089 if gated.

# raw supplier photos - honest to the shipped kit. ae-pic jpgs are server-side fetchable
# (verified download 2026-07-27); the ae01 antifog jpg is reused from Snorkel Care.
RAW_BAG = "https://ae-pic-a1.aliexpress-media.com/kf/S8a139dc0527d479ea936fdbd47eca421i.jpg"    # white-bg mesh duffle + side zip pocket
RAW_BEACH = "https://ae-pic-a1.aliexpress-media.com/kf/Sfeafc96c3ed14ebab65d4318245241a1W.jpg"  # man carrying gear-loaded duffle on a beach
RAW_POUCH = "https://ae-pic-a1.aliexpress-media.com/kf/Scc40d36ff3e4469fa0e3c097d568e162y.jpg"  # floating phone pouch (reused Cruise)
RAW_ANTIFOG = "https://ae01.alicdn.com/kf/Se58bafb608df44cba350c81c938fbc4fy.jpg"               # 20ml mask anti-fog (reused Snorkel Care)

TITLE = "Scuba Snorkel Dive Gear Mesh Bag Duffel + Floating Phone Pouch + Anti-Fog Kit"

DESC_HTML = (
    "<h2>Scuba Gear Bag Kit - haul all your gear, keep your phone dry</h2>"
    "<p>One order, one box: a large mesh dive duffle that drains and dries your wet gear, "
    "plus a floating waterproof phone pouch and a bottle of mask anti-fog. For the "
    "recreational scuba diver, snorkeler or freediver who needs one bag to carry fins, "
    "mask, snorkel, booties and a wetsuit from the car to the boat to the shore without "
    "soaking everything.</p>"
    "<ul>"
    "<li><b>Drains and quick-dries:</b> open mesh construction lets water and sand fall "
    "straight through, so wet fins and a dripping wetsuit do not sit in a puddle. Built "
    "for wet gear, not for sealed storage - that is what the pouch is for.</li>"
    "<li><b>Big-mouth duffle:</b> roomy 70 x 28 x 28 cm barrel with dual carry handles and "
    "a zippered side pocket for small items. One size, folds flat when empty - no fit "
    "guesswork and easy to stow.</li>"
    "<li><b>Floating waterproof phone pouch:</b> clear touch-through window, full "
    "waterproof seal, and it <b>floats</b> - a dropped phone will not sink off the boat or "
    "dock. Keeps the one thing that must stay dry, dry.</li>"
    "<li><b>Mask anti-fog:</b> a bottle of anti-fog so your mask stays clear from the very "
    "first descent - no more surfacing to rinse a fogged lens.</li>"
    "</ul>"
    "<p><b>Why the kit:</b> a normal bag gets soaked by wet gear, a bare phone gets ruined, "
    "and a fogged mask wrecks the first dive. This gives you a drains-dry gear duffle, a "
    "floating phone pouch AND anti-fog at one bundle price, instead of hunting three "
    "sellers and paying three shipments.</p>"
    "<p><b>Dive-Ready Guarantee:</b> not happy within 30 days? Full refund - we even cover "
    "return shipping. Zero risk.</p>"
    "<p>Fast, tracked shipping. wavebreak8 - water gear that just works.</p>"
)

ASPECTS = {
    "Brand": ["Unbranded"],
    "MPN": ["Does Not Apply"],
    "Type": ["Gear Bag"],
    "Bundle Listing": ["Yes"],
    "Sport/Activity": ["Scuba Diving", "Snorkeling", "Freediving"],
    "Color": ["Black"],
    "Features": ["Mesh", "Quick-Dry", "Foldable", "Lightweight"],
    "Material": ["Mesh", "Polyester"],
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
            sys.exit(f"Missing {p}. Run: python compose_scuba_gear_bag_images.py")
    if len(TITLE) > 80:
        sys.exit(f"Title {len(TITLE)} > 80: {TITLE!r}")

    kit = json.loads(KIT_PATH.read_text(encoding="utf-8"))
    verdict = (kit.get("score") or {}).get("verdict")
    if verdict != "GREEN":
        print(f"NOTE verdict={verdict}.")

    print(f"ENV {L.env_name()}  mode={mode}")
    print(f"SKU    {SKU}   CAT {CATEGORY}")
    print(f"TITLE  ({len(TITLE)}) {TITLE}")
    print(f"PRICE  ${PRICE}   landed ${kit.get('landedTotalEst')}   qty {QTY}")
    print(f"IMAGES hero+value (EPS) + 4 raw supplier photos = 6")
    print("MARGIN GREEN 31.5% @12% - CONDITIONAL on 3 Choice items pooling into one $10 free-ship cart (reconfirm at first cart).")

    if not (stage or commit):
        print("\n--- DRY-RUN (no network). Payloads below. ---")
        gallery = ["<EPS hero>", "<EPS value>", RAW_BAG, RAW_BEACH, RAW_POUCH, RAW_ANTIFOG]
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
        print("NEXT: apply readyBlocks from scuba_mesh_gear_bag_kit.json to listings.json +"
              " fulfillment.json, update CLAUDE.md Live listings, run verify.py, enroll the"
              " NEW ItemID in Promoted @ 12% via promoted_apply.py \"scuba-mesh-gear-bag-kit\""
              " --commit, and (optionally) attach the video via Seller Hub.")
        return

    # ---- STAGE ----
    # 1) EPS-host the 2 local composed PNGs
    hero_eps = upload_local(HERO, "scuba-gearbag-hero", token)
    print(f"  OK hero    -> {hero_eps}")
    value_eps = upload_local(VALUE, "scuba-gearbag-value", token)
    print(f"  OK value   -> {value_eps}")
    # 2) raw supplier photos MUST also be EPS - single-SKU rejects self-hosted+EPS mix (25014)
    bag_eps = upload_one("scuba-gearbag-bag", RAW_BAG, token)
    print(f"  OK bag     -> {bag_eps}")
    beach_eps = upload_one("scuba-gearbag-beach", RAW_BEACH, token)
    print(f"  OK beach   -> {beach_eps}")
    pouch_eps = upload_one("scuba-gearbag-pouch", RAW_POUCH, token)
    print(f"  OK pouch   -> {pouch_eps}")
    antifog_eps = upload_one("scuba-gearbag-antifog", RAW_ANTIFOG, token)
    print(f"  OK antifog -> {antifog_eps}")
    gallery = [hero_eps, value_eps, bag_eps, beach_eps, pouch_eps, antifog_eps]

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
    print("Review, then go LIVE with:  python scuba_mesh_gear_bag_kit_apply.py --commit")


if __name__ == "__main__":
    main()
