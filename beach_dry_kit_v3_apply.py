#!/usr/bin/env python3
"""beach_dry_kit_v3_apply.py - build & list Beach Dry SET v3: a single-SKU curated
3-LAYER "keep every valuable dry" system that REPLACES the v1 Beach Dry Kit.

  LAYER 1  roll-top 12L dry bag (shore/boat)  -> big stuff stays dry
  LAYER 2  floating phone pouch (in the water) -> phone floats + usable
  LAYER 3  on-body cash/card/keys pouch (worn) -> the non-obvious deep-moat piece

v3 is the DEEP-moat fork of v2 (Path-2): a 3-piece coherent workflow a single-item
dry-bag shopper would not self-assemble -> escapes the commodity price-compare ceiling.
Single SKU (KIT-beach3-set), no variations -> cleanest cold-start under slow-velocity
rehab rule. Category 87089 (Water Sports > Kayaking/Canoeing/Rafting > Accessories).

Gallery: 3 composed PNGs (hero + workflow infographic + what-fits) EPS-hosted from
local files (raw multipart UploadSiteHostedPictures - the only method that works for
local files) + the 3 raw supplier photos, ALSO EPS-mirrored. Single-SKU listings STILL
reject a self-hosted(alicdn)+EPS mix (error 25014, confirmed on Beach v1) -> EPS ALL 6.
NO packageWeightAndSize (FLAT_RATE free-ship policy -> avoids error 25101).

SAFE BY DEFAULT:
    python beach_dry_kit_v3_apply.py            # dry-run: prints plan + payloads, no network
    python beach_dry_kit_v3_apply.py --stage    # EPS-upload + inventory item + DRAFT offer (unpublished), GET-verify
    python beach_dry_kit_v3_apply.py --commit   # end v1 Beach offer -> publish v3 -> LIVE (OWNER runs this)

--stage creates nothing buyer-visible (offer stays unpublished). --commit is the single
irreversible step: it WITHDRAWS the live v1 Beach offer (210886499011 / ItemID
158098978138) then publishes v3, back-to-back. OWNER runs --commit after reviewing the
staged draft, then enrolls the NEW ItemID in Promoted Listings General @ 4%.
"""
import json
import sys
from pathlib import Path

import active_listings as A
import list as L
from pro_complete_images_apply import upload_local
from eps_upload import upload_one

KIT_PATH = Path(__file__).with_name("product data") / "kits" / "beach_dry_kit_v3.json"
IMG_DIR = Path(__file__).with_name("kit images")
HERO = IMG_DIR / "beach3_hero.png"
WORKFLOW = IMG_DIR / "beach3_workflow.png"
FITS = IMG_DIR / "beach3_fits.png"

SKU = "KIT-beach3-set"
QTY = 2  # slow-velocity rehab: low on-hand
PRICE = "27.99"
CATEGORY = "87089"

# v1 Beach (single-SKU) being REPLACED - withdraw its offer on --commit
V1_OFFER_ID = "210886499011"
V1_ITEM_ID = "158098978138"

# raw supplier photos - honest to hero (Blue 12L bag=code L; Black floating pouch; Pink card pouch)
RAW_BAG = "https://ae-pic-a1.aliexpress-media.com/kf/S6cfe03f3bc2441139d0ac85f20fb9cf9Y.jpg"
RAW_POUCH = "https://ae01.alicdn.com/kf/S948f27dee3fc4c719ba446a43cfc241aP.jpg"
RAW_CARD = "https://ae-pic-a1.aliexpress-media.com/kf/S2a02d65dde05498e9a89ef698473a6c6T.jpg"

TITLE = "Waterproof Beach Dry Set 12L Bag + Floating Phone Pouch + Cash Card Pouch Kayak"

DESC_HTML = (
    "<h2>Beach Dry Set - everything you bring to the water stays dry, shore to swim</h2>"
    "<p>One order, one box: a 3-layer system that protects your gear the way you "
    "actually use the water - the big stuff on shore, your phone in the water, and "
    "your cash &amp; cards on your body while you swim.</p>"
    "<ul>"
    "<li><b>LAYER 1 - 12L roll-top dry bag:</b> fold-and-clip roll-top seal, "
    "adjustable shoulder strap. Fits a towel, shirt, sunscreen &amp; a day's kit. "
    "Keeps the bulk dry on the sand or in the kayak.</li>"
    "<li><b>LAYER 2 - floating phone pouch:</b> clear touch-through window, full "
    "waterproof seal, and it <b>floats</b> - a dropped phone won't sink. Neck strap "
    "so it's always reachable.</li>"
    "<li><b>LAYER 3 - cash/card pouch:</b> small waterproof pouch worn on your waist "
    "or wrist - hotel keycard, cash, bank cards &amp; keys stay dry ON YOU while "
    "you're in the water. This is the piece nobody remembers to pack.</li>"
    "</ul>"
    "<p><b>Why the set:</b> a plain dry bag only solves half the problem - your phone "
    "and your cash still need protecting, in different ways. This solves all three, at "
    "one bundle price, instead of hunting three sellers and paying three shipments.</p>"
    "<p><b>Stay-Dry Guarantee:</b> not happy within 30 days? Full refund - we even "
    "cover return shipping. Zero risk.</p>"
    "<p>Fast, tracked shipping. wavebreak8 - beach &amp; water gear that just works.</p>"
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
    commit = "--commit" in args
    stage = "--stage" in args
    mode = "COMMIT (end v1 + publish v3 LIVE)" if commit else ("STAGE (draft, not live)" if stage else "DRY-RUN")

    for p in (HERO, WORKFLOW, FITS):
        if not p.exists():
            sys.exit(f"Missing {p}. Run: python compose_beach_v3_images.py")
    if len(TITLE) > 80:
        sys.exit(f"Title {len(TITLE)} > 80: {TITLE!r}")

    kit = json.loads(KIT_PATH.read_text(encoding="utf-8"))
    if (kit.get("score") or {}).get("verdict") != "GREEN":
        print(f"WARN verdict={(kit.get('score') or {}).get('verdict')} (not GREEN).")

    print(f"ENV {L.env_name()}  mode={mode}")
    print(f"SKU    {SKU}   CAT {CATEGORY}")
    print(f"TITLE  ({len(TITLE)}) {TITLE}")
    print(f"PRICE  ${PRICE}   landed ${kit.get('landedTotalEst')}   qty {QTY}")
    print(f"REPLACES v1 Beach ItemID {V1_ITEM_ID} (offer {V1_OFFER_ID} withdrawn on --commit)")
    print(f"IMAGES hero+workflow+fits (EPS) + 3 raw supplier photos = 6")

    if not (stage or commit):
        print("\n--- DRY-RUN (no network). Payloads below. ---")
        gallery = ["<EPS hero>", "<EPS workflow>", "<EPS fits>", RAW_BAG, RAW_POUCH, RAW_CARD]
        print(f"\n[item] PUT /sell/inventory/v1/inventory_item/{SKU}")
        print(json.dumps(build_inventory_item(gallery), indent=2, ensure_ascii=False))
        print(f"\n[offer] POST /sell/inventory/v1/offer")
        print(json.dumps(build_offer(), indent=2, ensure_ascii=False))
        print(f"\n[--commit only] POST /sell/inventory/v1/offer/{V1_OFFER_ID}/withdraw  (end v1)")
        print(f"[--commit only] POST /sell/inventory/v1/offer/{{offerId}}/publish  (v3 live)")
        print("\nDRY-RUN done. Nothing written. --stage builds the draft (unpublished).")
        return

    token = L.mint_access_token()

    if commit:
        # end v1 Beach (withdraw offer) then publish staged v3 - back to back, minimal downtime
        oid = existing_offer_id(SKU, token)
        if not oid:
            sys.exit("No staged v3 offer found. Run --stage first.")
        print(f"\n[end v1] POST /sell/inventory/v1/offer/{V1_OFFER_ID}/withdraw")
        ok, _ = L.api("POST", f"/sell/inventory/v1/offer/{V1_OFFER_ID}/withdraw", token)
        print(f"  {'OK v1 ended' if ok else 'WARN v1 withdraw failed (maybe already ended) - continuing'}")
        ok, resp = L.api("POST", f"/sell/inventory/v1/offer/{oid}/publish", token)
        if not ok:
            sys.exit("Publish rejected - see error above. v1 already withdrawn; re-check before retry.")
        print(f"\nLIVE. listingId={resp.get('listingId')}  offerId={oid}")
        print("NEXT: add ItemID + offerId to listings.json + fulfillment.json, update CLAUDE.md"
              " Live listings, run verify.py, REMIND owner to enroll the NEW ItemID in Promoted"
              " Listings General @ 4% (token lacks sell.marketing).")
        return

    # ---- STAGE ----
    # 1) EPS-host the 3 local composed PNGs
    hero_eps = upload_local(HERO, "beach3-hero", token)
    print(f"  OK hero     -> {hero_eps}")
    workflow_eps = upload_local(WORKFLOW, "beach3-workflow", token)
    print(f"  OK workflow -> {workflow_eps}")
    fits_eps = upload_local(FITS, "beach3-fits", token)
    print(f"  OK fits     -> {fits_eps}")
    # 2) raw supplier photos MUST also be EPS - single-SKU rejects self-hosted+EPS mix (25014)
    bag_eps = upload_one("beach3-bag", RAW_BAG, token)
    print(f"  OK bag      -> {bag_eps}")
    pouch_eps = upload_one("beach3-pouch", RAW_POUCH, token)
    print(f"  OK pouch    -> {pouch_eps}")
    card_eps = upload_one("beach3-card", RAW_CARD, token)
    print(f"  OK card     -> {card_eps}")
    gallery = [hero_eps, workflow_eps, fits_eps, bag_eps, pouch_eps, card_eps]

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
          f" [1]={'workflow OK' if len(imgs)>1 and imgs[1]==workflow_eps else 'MISMATCH'}"
          f" [2]={'fits OK' if len(imgs)>2 and imgs[2]==fits_eps else 'MISMATCH'}")
    print(f"  price  {off.get('pricingSummary',{}).get('price',{}).get('value')}  "
          f"cat {off.get('categoryId')}  status {off.get('status')}")
    print(f"\nSTAGED. offerId={oid}. Nothing buyer-visible yet.")
    print("Review, then go LIVE with:  python beach_dry_kit_v3_apply.py --commit")
    print("(--commit ends v1 Beach then publishes v3 back-to-back.)")


if __name__ == "__main__":
    main()
