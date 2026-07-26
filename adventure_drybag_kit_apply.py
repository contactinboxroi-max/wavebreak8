#!/usr/bin/env python3
"""adventure_drybag_kit_apply.py - build & list the Adventure Dry Bag Kit.

NEW 9th listing, single-SKU (KIT-adv-drybag), Path-2 China-dropship. NOT a Beach
clone - a DISTINCT outdoor/adventure listing (kayak/fishing/camping/rafting). Beach
Dry Set v3 (158106701694, cat 87089) stays UNTOUCHED (it holds the live traffic +
Aug-4 CVR window). Differentiation = a total dry-bag SYSTEM:

    1 heavy-duty 20L main haul bag  +  5 ultralight nesting bags (2/5/10/15/20L)
    +  IPX8 floating phone pouch

Moat = the graduated size ladder a single-bag shopper would not self-assemble.
Category 87089 (Water Sports > Kayaking/Canoeing/Rafting > Accessories) - PROVEN
listable + not gated (Beach v3 live there). Single SKU = cleanest cold-start under
the slow-velocity rehab rule.

Gallery: 2 composed PNGs (hero + size-ladder value) EPS-hosted from local files +
3 raw supplier photos ALSO EPS-mirrored. Single-SKU rejects a self-hosted(alicdn)+EPS
mix (error 25014) -> EPS ALL 5. NO packageWeightAndSize (FLAT_RATE free-ship policy
"WB8 Intl Free" -> avoids error 25101).

SAFE BY DEFAULT:
    python adventure_drybag_kit_apply.py           # dry-run: prints plan + payloads, no network
    python adventure_drybag_kit_apply.py --stage   # EPS-upload + inventory item + DRAFT offer (unpublished), GET-verify
    python adventure_drybag_kit_apply.py --commit  # publish -> LIVE (OWNER runs this)

--stage creates nothing buyer-visible (offer stays unpublished). --commit is the single
irreversible step (publish). OWNER runs --commit after reviewing the staged draft, then
enrolls the NEW ItemID in Promoted Listings General @ 12% (promoted_apply.py
"adventure-drybag-kit" --commit).
"""
import json
import sys
from pathlib import Path

import list as L
from pro_complete_images_apply import upload_local
from eps_upload import upload_one

KIT_PATH = Path(__file__).with_name("product data") / "kits" / "adventure_drybag_kit.json"
IMG_DIR = Path(__file__).with_name("kit images")
HERO = IMG_DIR / "adv_drybag_hero.png"
VALUE = IMG_DIR / "adv_drybag_value.png"

SKU = "KIT-adv-drybag"
QTY = 2  # slow-velocity rehab: low on-hand
PRICE = "34.99"
CATEGORY = "87089"

# raw supplier photos - honest to hero (rugged 20L Blue; 5PC nested set; IPX8 phone pouch)
RAW_BAG = "https://ae01.alicdn.com/kf/Sb466ec0d5c16485e96b79f8ad1e9bfcbR.jpg"
RAW_NESTED = "https://ae01.alicdn.com/kf/Sab04e7d11fa34905be63dfca450ad021v.jpg"
RAW_POUCH = "https://ae01.alicdn.com/kf/S2198115c82b443828a175c1496ac21c1c.jpg"

TITLE = "Waterproof Dry Bag Set 20L + 5 Nesting Bags 2-20L Floating Phone Pouch Kayak"

DESC_HTML = (
    "<h2>Adventure Dry Bag Kit - everything stays dry, on the water or the trail</h2>"
    "<p>One order, one box: a complete dry-bag SYSTEM. A tough 20L main bag for the "
    "haul, five ultralight nesting bags to sort your gear by size, and a floating phone "
    "pouch you can actually use in the water. Kayak, fishing, camping, rafting or the "
    "beach - your kit stays dry.</p>"
    "<ul>"
    "<li><b>Heavy-duty 20L main bag:</b> thick roll-top dry bag with a fold-and-clip "
    "seal and adjustable shoulder strap. Your towel, clothes and gear stay dry in the "
    "boat, on the shore or on the trail.</li>"
    "<li><b>5 nesting dry bags (2L / 5L / 10L / 15L / 20L):</b> a size for every job - "
    "electronics and docs in the small ones, food and clothes in the big ones. They "
    "nest together so they pack flat when you are not using them.</li>"
    "<li><b>IPX8 floating phone pouch:</b> clear touch-through window, full waterproof "
    "seal, and it <b>floats</b> - a dropped phone will not sink. Lanyard keeps it "
    "reachable.</li>"
    "</ul>"
    "<p><b>Why the kit:</b> one dry bag never covers every job. This gives you a full "
    "size ladder plus a floating phone pouch at one bundle price, instead of hunting "
    "several sellers and paying several shipments.</p>"
    "<p><b>Adventure-Dry Guarantee:</b> not happy within 30 days? Full refund - we even "
    "cover return shipping. Zero risk.</p>"
    "<p>Fast, tracked shipping. wavebreak8 - outdoor &amp; water gear that just works.</p>"
)

ASPECTS = {
    "Brand": ["Unbranded"],
    "MPN": ["Does Not Apply"],
    "Type": ["Dry Bag"],
    "Bundle Listing": ["Yes"],
    "Sport/Activity": ["Kayaking", "Fishing", "Camping", "Rafting"],
    "Color": ["Multicolor"],
    "Features": ["Waterproof", "Floating", "Roll-Top"],
    "Material": ["Nylon"],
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
            sys.exit(f"Missing {p}. Run: python compose_adventure_drybag_images.py")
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
        gallery = ["<EPS hero>", "<EPS value>", RAW_BAG, RAW_NESTED, RAW_POUCH]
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
        print("NEXT: add ItemID + offerId to listings.json + fulfillment.json, update CLAUDE.md"
              " Live listings, run verify.py, enroll the NEW ItemID in Promoted @ 12% via"
              " promoted_apply.py \"adventure-drybag-kit\" --commit.")
        return

    # ---- STAGE ----
    # 1) EPS-host the 2 local composed PNGs
    hero_eps = upload_local(HERO, "adv-drybag-hero", token)
    print(f"  OK hero   -> {hero_eps}")
    value_eps = upload_local(VALUE, "adv-drybag-value", token)
    print(f"  OK value  -> {value_eps}")
    # 2) raw supplier photos MUST also be EPS - single-SKU rejects self-hosted+EPS mix (25014)
    bag_eps = upload_one("adv-drybag-bag", RAW_BAG, token)
    print(f"  OK bag    -> {bag_eps}")
    nested_eps = upload_one("adv-drybag-nested", RAW_NESTED, token)
    print(f"  OK nested -> {nested_eps}")
    pouch_eps = upload_one("adv-drybag-pouch", RAW_POUCH, token)
    print(f"  OK pouch  -> {pouch_eps}")
    gallery = [hero_eps, value_eps, bag_eps, nested_eps, pouch_eps]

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
    print("Review, then go LIVE with:  python adventure_drybag_kit_apply.py --commit")


if __name__ == "__main__":
    main()
