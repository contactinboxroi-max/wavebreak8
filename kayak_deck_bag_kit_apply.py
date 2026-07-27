#!/usr/bin/env python3
"""kayak_deck_bag_kit_apply.py - build & list the Kayak / SUP Deck Bag Kit.

NEW 12th listing, single-SKU (KIT-kayak-deck-bag), Path-2 China-dropship. DATA-DECIDED:
kayak deck bag = winner of a Terapeak 90d SOLD scout across 8 candidates (19 sellers LOW
competition, avg sold $34.53, 73% free-ship). DISTINCT from the Adventure Dry Bag Kit
(158121294734, cat 87089): that is a sealed roll-top dry-sack SYSTEM; this is a MESH
on-DECK quick-access storage bag (bungee-mounts to a kayak/SUP deck) + a floating
waterproof phone pouch for the one item that must stay sealed. Different job, different
buyer moment -> does NOT cannibalize Adventure Dry Bag.

    1 black mesh deck storage bag (37.5x29.5cm, 4 carabiners, one-size, bungee-mount)
    +  floating waterproof phone pouch (reused Cruise/Swim-Buoy component)

Category 87089 (Water Sports > Kayaking/Canoeing/Rafting > Accessories) - REUSED
proven-listable leaf (Beach v3 + Adventure Dry Bag both LIVE there). VALIDATE at publish.

Gallery: 2 composed PNGs (hero + value) EPS-hosted from local files + 3 raw supplier
photos (bag-with-dims + kayak-in-use + phone pouch) ALSO EPS-mirrored. Single-SKU rejects
a self-hosted(alicdn)+EPS mix (error 25014) -> EPS ALL 5. NO packageWeightAndSize
(FLAT_RATE free-ship policy "WB8 Intl Free" -> avoids error 25101).

OWNER-ACCEPTED MARGIN: $34.99 = Terapeak avg sold, net $8.70 / 24.9% @12% promoted (just
under the 25% GREEN bar) - a knowing velocity play at market avg; mature 4% = 32.9%.

SAFE BY DEFAULT:
    python kayak_deck_bag_kit_apply.py           # dry-run: prints plan + payloads, no network
    python kayak_deck_bag_kit_apply.py --stage   # EPS-upload + inventory item + DRAFT offer (unpublished), GET-verify
    python kayak_deck_bag_kit_apply.py --commit  # publish -> LIVE (OWNER runs this)

--stage creates nothing buyer-visible (offer stays unpublished). --commit is the single
irreversible step (publish). OWNER runs --commit after reviewing the staged draft, then
enrolls the NEW ItemID in Promoted Listings General @ 12% (promoted_apply.py
"kayak-deck-bag-kit" --commit) and attaches kayak_deck_bag_branded.mp4 via Seller Hub.
"""
import json
import sys
from pathlib import Path

import list as L
from pro_complete_images_apply import upload_local
from eps_upload import upload_one

KIT_PATH = Path(__file__).with_name("product data") / "kits" / "kayak_deck_bag_kit.json"
IMG_DIR = Path(__file__).with_name("kit images")
HERO = IMG_DIR / "kayak_deck_bag_hero.png"
VALUE = IMG_DIR / "kayak_deck_bag_value.png"

SKU = "KIT-kayak-deck-bag"
QTY = 2  # slow-velocity rehab: low on-hand
PRICE = "34.99"
CATEGORY = "87089"  # Water Sports > Kayaking/Canoeing/Rafting > Accessories (reused proven leaf)

# raw supplier photos - honest to the shipped kit (bag w/ dims + carabiners; bag on a
# real kayak deck; the floating phone pouch). alicdn host = server-side fetchable;
# the ae-pic gallery ids serve CDN junk to non-browser requests, so use these.
RAW_BAG = "https://ae01.alicdn.com/kf/Sd811a4ea926c46a79099ebe9622f83cdq.jpg"      # white-bg + dims + 4 carabiners
RAW_KAYAK = "https://ae01.alicdn.com/kf/S6b9b592a4b844e96804b9fa7ec590ed6t.jpg"    # bag on a red kayak bow, misty lake
RAW_POUCH = "https://ae-pic-a1.aliexpress-media.com/kf/Scc40d36ff3e4469fa0e3c097d568e162y.jpg"  # floating phone pouch (reused Cruise)

TITLE = "Kayak SUP Paddleboard Deck Storage Bag Mesh Net + Floating Phone Pouch Kit"

DESC_HTML = (
    "<h2>Kayak Deck Bag Kit - keep your gear on deck, keep your phone dry</h2>"
    "<p>One order, one box: a mesh deck storage bag that bungee-mounts to your kayak "
    "or paddleboard, plus a floating waterproof phone pouch. For the recreational "
    "paddler who wants snacks, keys, sunglasses and a drink within arm's reach on the "
    "water, and a phone that stays dry and floats if it goes overboard.</p>"
    "<ul>"
    "<li><b>Bungee-mount mesh deck bag:</b> four adjustable carabiner straps and an "
    "elastic bungee grid clip to the deck D-rings on almost any kayak, SUP or canoe. "
    "One size (37.5 x 29.5 cm / 14.76 x 11.61 in) - no fit guesswork.</li>"
    "<li><b>Quick-dry mesh:</b> spray and splash drain straight through, so the bag and "
    "your gear are not sitting in a puddle. Built for on-deck items you grab often, not "
    "for sealed storage - that is what the pouch is for.</li>"
    "<li><b>Floating waterproof phone pouch:</b> clear touch-through window, full "
    "waterproof seal, and it <b>floats</b> - a dropped phone will not sink. Keeps the "
    "one thing that must stay dry, dry.</li>"
    "</ul>"
    "<p><b>Why the kit:</b> a bare deck loses gear to the water and a bare phone gets "
    "soaked. This gives you deck storage AND a floating phone pouch at one bundle price, "
    "instead of hunting two sellers and paying two shipments.</p>"
    "<p><b>Deck-Ready Guarantee:</b> not happy within 30 days? Full refund - we even "
    "cover return shipping. Zero risk.</p>"
    "<p>Fast, tracked shipping. wavebreak8 - water gear that just works.</p>"
)

ASPECTS = {
    "Brand": ["Unbranded"],
    "MPN": ["Does Not Apply"],
    "Type": ["Deck Bag"],
    "Bundle Listing": ["Yes"],
    "Sport/Activity": ["Kayaking", "Paddleboarding (SUP)", "Canoeing"],
    "Color": ["Black"],
    "Features": ["Quick-Dry", "Floating", "Adjustable", "Mesh"],
    "Material": ["Mesh", "Nylon"],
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
            sys.exit(f"Missing {p}. Run: python compose_kayak_deck_bag_images.py")
    if len(TITLE) > 80:
        sys.exit(f"Title {len(TITLE)} > 80: {TITLE!r}")

    kit = json.loads(KIT_PATH.read_text(encoding="utf-8"))
    verdict = (kit.get("score") or {}).get("verdict")
    if verdict != "GREEN":
        print(f"NOTE verdict={verdict} (24.9% @12% - OWNER-ACCEPTED velocity play at market avg; mature 4% = 32.9%).")

    print(f"ENV {L.env_name()}  mode={mode}")
    print(f"SKU    {SKU}   CAT {CATEGORY}")
    print(f"TITLE  ({len(TITLE)}) {TITLE}")
    print(f"PRICE  ${PRICE}   landed ${kit.get('landedTotalEst')}   qty {QTY}")
    print(f"IMAGES hero+value (EPS) + 3 raw supplier photos = 5")

    if not (stage or commit):
        print("\n--- DRY-RUN (no network). Payloads below. ---")
        gallery = ["<EPS hero>", "<EPS value>", RAW_BAG, RAW_KAYAK, RAW_POUCH]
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
        print("NEXT: apply readyBlocks from kayak_deck_bag_kit.json to listings.json +"
              " fulfillment.json, update CLAUDE.md Live listings, run verify.py, enroll the"
              " NEW ItemID in Promoted @ 12% via promoted_apply.py \"kayak-deck-bag-kit\""
              " --commit, and attach kayak_deck_bag_branded.mp4 via Seller Hub.")
        return

    # ---- STAGE ----
    # 1) EPS-host the 2 local composed PNGs
    hero_eps = upload_local(HERO, "kayak-deckbag-hero", token)
    print(f"  OK hero   -> {hero_eps}")
    value_eps = upload_local(VALUE, "kayak-deckbag-value", token)
    print(f"  OK value  -> {value_eps}")
    # 2) raw supplier photos MUST also be EPS - single-SKU rejects self-hosted+EPS mix (25014)
    bag_eps = upload_one("kayak-deckbag-bag", RAW_BAG, token)
    print(f"  OK bag    -> {bag_eps}")
    kayak_eps = upload_one("kayak-deckbag-kayak", RAW_KAYAK, token)
    print(f"  OK kayak  -> {kayak_eps}")
    pouch_eps = upload_one("kayak-deckbag-pouch", RAW_POUCH, token)
    print(f"  OK pouch  -> {pouch_eps}")
    gallery = [hero_eps, value_eps, bag_eps, kayak_eps, pouch_eps]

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
    print("Review, then go LIVE with:  python kayak_deck_bag_kit_apply.py --commit")


if __name__ == "__main__":
    main()
