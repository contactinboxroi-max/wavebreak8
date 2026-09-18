#!/usr/bin/env python3
"""kayak_seat_kit_apply.py - build & list the Kayak Seat.

THE FIRST LISTING BUILT FROM A MEASURED LANE, and the first SINGLE PRODUCT rather than a
bundle. The pipeline that produced it is the one docs/strategy.md "WHAT TO TAKE TO
TERAPEAK" called for, and every step of it ran unattended:

  1. lane_screen.py     40 candidate lanes ranked on eBay's sold-through proxy. kayak-seat
                        66.7% soldShare, best listing 7.9 units/mo, median $45.99.
  2. sold_scout.py      the REAL Terapeak SOLD table, 90 days, signed-in profile.
                        kayak seat sold median $44.99, 99 units/90d across 27 listings.
                        Every proxy claim was high; this lane's was the closest.
  3. price_gate         at the SOLD median, $23.20 goods budget. PASS.
  4. supplier_search.py AliExpress, US ship-to, sorted by orders. Cheapest candidate
                        $17.98, 362 orders. THE CARD IS NOT THE COST: on the same run two
                        trekking-pole cards read $9.28 and $9.55 against product pages of
                        $37.10 and $14.03. This one was then read on the page.
  5. PDP read           3256806944049999, identity holds, $17.98 on the card AND the page,
                        free shipping reported, variants Grey / Green.

MARGIN: $39.99 with $17.98 landed = net $10.60 / 26.5% at 12% promoted. At the $44.99 lane
median it is 31.6%. At $34.99 it is 19.9% (AMBER). HOLD $39.99 OR ABOVE.
No-pool downside (cart does not clear free shipping, +$1.99) is $8.61 / 21.5%, still above
the 20% keep margin. DO NOT REPRICE BELOW $39.99.

CATEGORY 87089 = Sporting Goods > Water Sports > Kayaking, Canoeing & Rafting > Accessories.
GetItem-tallied 25 live "kayak seat" comps: 23 in 87089, 1 in 36122, 1 in 87090. The store
already publishes FOUR live listings in this leaf (beach v4, adventure drybag, kayak deck
bag, surf mat), so gating is not a risk here and the leaf is proven.

THE HONESTY NOTES, and they are the same bar as everywhere else in this store:
  * "padded" is NOT claimed anywhere. The lane's top comps are "Universal Padded Kayak
    Seat" and it is a tempting keyword, but the supplier title does not say padded and
    nothing on the page we could read documents it. Same call as the ski kit's bag.
  * "waterproof" is NOT claimed. It is a seat.
  * The listing says ONE seat, not a two-pack, because the lane's top comp is a 2-pack at
    $44.99 and a buyer comparing thumbnails deserves to know what the price is for.
  * Colour is pinned to Green, the variant shown in the two composed product frames. The
    variant names come from the 2026-09-18 PDP read; a re-read this session hit the
    AliExpress captcha wall three times, so the CART remains the authority at order time.

GALLERY: four own-composed PNGs, EPS-hosted, from two WHOLE supplier frames (_seat_5 hero,
_seat_4 contents). The other four frames were classified by colour content and rejected:
two are busy scenes, one carries a likely logo mark, and the lifestyle pair could not be
verified. See compose_kayak_seat_images.py.

SAFE BY DEFAULT:
    python kayak_seat_kit_apply.py           # dry-run: prints the plan + payloads, no network
    python kayak_seat_kit_apply.py --stage   # EPS upload + inventory item + DRAFT offer
    python kayak_seat_kit_apply.py --commit  # publish -> LIVE, after the per-action confirm
"""
import json
import sys
from pathlib import Path

import list as L
from pro_complete_images_apply import upload_local

KIT_PATH = Path(__file__).with_name("product data") / "kits" / "kayak_seat.json"
IMG_DIR = Path(__file__).with_name("kit images")

GALLERY_FILES = [
    (IMG_DIR / "kayak_seat_hero.png", "kayak-seat-hero"),
    (IMG_DIR / "kayak_seat_value.png", "kayak-seat-value"),
    (IMG_DIR / "kayak_seat_contents.png", "kayak-seat-contents"),
    (IMG_DIR / "kayak_seat_fit.png", "kayak-seat-fit"),
]

SKU = "KIT-kayak-seat"
KIT_KEY = "kayak-seat-kit"
QTY = 2  # rehab account: low on-hand on purpose
PRICE = "39.99"
CATEGORY = "87089"
PROMOTED_PCT = 0.12

TITLE = "Kayak Seat Universal Paddle Board SUP Adjustable Backrest Storage Bag Non-Slip"

DESC_HTML = (
    "<h2>Kayak Seat with Adjustable Backrest and Storage Bag</h2>"
    "<p>A strap-on seat that gives you back support on a kayak, canoe, paddle board or "
    "rowboat, plus a bag for the things you do not want rolling around the deck. One order, "
    "one seat, ready to strap on.</p>"
    "<ul>"
    "<li><b>What ships:</b> one kayak seat in Green and one storage bag. This listing is a "
    "SINGLE seat, not a two-pack. Several listings in this category sell pairs, so check "
    "what you are comparing before you compare price.</li>"
    "<li><b>Adjustable backrest:</b> angle it upright for paddling and lean it back when you "
    "stop to drift. The straps run to the deck fittings you already have.</li>"
    "<li><b>Non-slip base:</b> the underside grips the hull so the seat stays put when you "
    "shift your weight.</li>"
    "<li><b>Storage bag included:</b> clips on for a phone, keys and a snack, so they are "
    "not loose in the hull.</li>"
    "<li><b>Strap-on mount:</b> kayaks, canoes, paddle boards and rowboats. No frame and no "
    "drilling, just the adjustable straps.</li>"
    "<li><b>Straight talk:</b> a simple strap-on seat with an adjustable backrest at a fair "
    "price. We describe what ships and nothing more, because a surprise on delivery helps "
    "nobody.</li>"
    "</ul>"
    "<p><b>Why this seat:</b> back support is the difference between a two hour paddle and "
    "a forty minute one, and the storage bag keeps the small stuff where you can reach it. "
    "Green, as pictured.</p>"
    "<p><b>30 day guarantee:</b> not happy within 30 days? Full refund, and we cover return "
    "shipping. Zero risk.</p>"
    "<p>Fast, tracked shipping. wavebreak8 - outdoor gear that just works.</p>"
)

ASPECTS = {
    "Brand": ["Unbranded"],
    "MPN": ["Does Not Apply"],
    "Type": ["Kayak Seat"],
    "Sport/Activity": ["Kayaking", "Canoeing", "Paddleboarding (SUP)"],
    "Color": ["Green"],
    "Features": ["Adjustable", "Storage Bag Included", "Non-Slip"],
    "Country/Region of Manufacture": ["China"],
}

# The phrases that would creep back in from the supplier's title or a lane comp, and the
# honesty line that must survive. "Padded" is the important one: the lane's top comps use
# it, the supplier title does not, and we cannot document it.
BANNED_PHRASES = ["padded", "waterproof", "memory foam", "fits all", "fits every",
                  "weight capacity", "load capacity", "marine grade", "2 pack", "two pack",
                  "two-pack", "heavy duty"]
NEGATED_FORMS = ["not a two-pack"]  # the disclaimer is deliberate; scan for a bare claim
REQUIRED_PHRASES = ["one kayak seat"]


def guard_copy():
    """Fail the build if the honesty positioning has been softened. Same bar as every kit."""
    blob = (TITLE + " " + DESC_HTML).lower()
    for negated in NEGATED_FORMS:
        blob = blob.replace(negated.lower(), "")
    for word in BANNED_PHRASES:
        if word.lower() in blob:
            sys.exit(f"COPY GUARD: banned phrase {word!r} in title/description for {KIT_KEY}.")
    for phrase in REQUIRED_PHRASES:
        if phrase.lower() not in blob:
            sys.exit(f"COPY GUARD: required honesty line {phrase!r} is missing.")


def margin_line(landed):
    """Net + margin from the REGISTRY fee model. Never a fee constant written here."""
    fvf_pct, fvf_fixed = L.fees_model()
    price = float(PRICE)
    net = price * (1 - fvf_pct - PROMOTED_PCT) - fvf_fixed - float(landed)
    return f"NET    ${net:.2f} / {net / price * 100:.1f}% at {PROMOTED_PCT * 100:.0f}% promoted"


def build_inventory_item(gallery):
    return {
        "availability": {"shipToLocationAvailability": {"quantity": QTY}},
        "condition": "NEW",
        "product": {
            "title": TITLE,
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
    if not ok:
        return None
    for off in resp.get("offers", []):
        if off.get("sku") == sku:
            return off.get("offerId")
    return None


def main():
    args = sys.argv[1:]
    commit = "--commit" in args
    stage = "--stage" in args
    mode = "COMMIT (publish LIVE)" if commit else ("STAGE (draft, not live)" if stage else "DRY-RUN")

    for path, _ in GALLERY_FILES:
        if not path.exists():
            sys.exit(f"Missing {path}. Run: python compose_kayak_seat_images.py")
    if len(TITLE) > 80:
        sys.exit(f"Title {len(TITLE)} > 80: {TITLE!r}")
    guard_copy()

    if not KIT_PATH.exists():
        sys.exit(f"Missing {KIT_PATH}. Copy _templates/kit.json and fill it in.")
    kit = json.loads(KIT_PATH.read_text(encoding="utf-8"))
    verdict = (kit.get("score") or {}).get("verdict")
    if verdict != "GREEN":
        print(f"NOTE verdict={verdict} - review margin before publishing.")

    landed = kit.get("landedTotalEst", 0)
    print(f"ENV    {L.env_name()}  mode={mode}")
    print(f"SKU    {SKU}   CAT {CATEGORY} (proven leaf: 4 live listings already publish here)")
    print(f"TITLE  ({len(TITLE)}) {TITLE}")
    print(f"PRICE  ${PRICE}   landed ${landed}   qty {QTY}")
    print(margin_line(landed))
    print(f"IMAGES {len(GALLERY_FILES)} own-composed PNGs, EPS-hosted, hero carries NO text")

    if not (stage or commit):
        print("\n--- DRY-RUN (no network). Payloads below. ---")
        gallery = [f"<EPS {slug}>" for _, slug in GALLERY_FILES]
        print(f"\n[item] PUT /sell/inventory/v1/inventory_item/{SKU}")
        print(json.dumps(build_inventory_item(gallery), indent=2, ensure_ascii=False))
        print("\n[offer] POST /sell/inventory/v1/offer")
        print(json.dumps(build_offer(), indent=2, ensure_ascii=False))
        print("\n[--commit only] POST /sell/inventory/v1/offer/{offerId}/publish")
        print("\nDRY-RUN done. Nothing written. --stage builds the draft (unpublished).")
        return

    token = L.mint_access_token()

    if commit:
        oid = existing_offer_id(SKU, token)
        if not oid:
            sys.exit("No staged offer found. Run --stage first.")
        ok, resp = L.api("POST", f"/sell/inventory/v1/offer/{oid}/publish", token)
        if not ok:
            print("\nPublish rejected. 87089 is a PROVEN leaf (4 live listings), so a 25019")
            print("here would be a surprise; 25002 means one required aspect, added one at")
            print("a time, re-stage and retry. Read the message before changing anything.")
            sys.exit("Publish rejected - see error above.")
        print(f"\nLIVE. listingId={resp.get('listingId')}  offerId={oid}")
        print("NEXT, and the listing is NOT done until all of it is done:")
        print(f"  1. Append listingsJsonEntry  (buildPlan.readyBlocks in {KIT_PATH.name})")
        print("  2. Append fulfillmentJsonBlock")
        print(f'  3. python promoted_apply.py "{KIT_KEY}" --commit')
        print("  4. python volume_pricing_apply.py   (read the SENT vs STORED verify line)")
        print("  5. python verify.py  and  python coverage_audit.py")
        return

    # ---- STAGE ----
    # EPS-host all four local PNGs. All-EPS by construction: the self-hosted-alicdn + EPS
    # mix is what 25014s a single-SKU listing.
    gallery = []
    for path, slug in GALLERY_FILES:
        url = upload_local(path, slug, token)
        print(f"  OK {slug:<22} -> {url}")
        gallery.append(url)

    ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{SKU}", token,
                  build_inventory_item(gallery))
    if not ok:
        sys.exit("Stopped: inventory item PUT failed.")
    print(f"  OK inventory_item {SKU}")

    # Offer create or update, stays UNPUBLISHED. Diff first: eBay rejects a no-op offer PUT
    # with a misleading 25002 "Location information not found" even when the location key is
    # valid and ENABLED, so only PUT when a field we own actually differs.
    oid = existing_offer_id(SKU, token)
    if oid:
        ok, cur = L.api("GET", f"/sell/inventory/v1/offer/{oid}", token)
        want = build_offer()
        drift = {k: (cur.get(k), v) for k, v in want.items()
                 if k not in ("listingPolicies",) and cur.get(k) != v} if ok else {"_": ("?", "?")}
        if ok and not drift:
            print(f"  OK offer {oid} already matches - PUT skipped (no-op PUT 25002s)")
        else:
            for k, (have, wantv) in drift.items():
                print(f"  drift {k}: live={have!r} -> want={wantv!r}")
            ok, _ = L.api("PUT", f"/sell/inventory/v1/offer/{oid}", token, want)
            print(f"  {'OK' if ok else 'FAIL'} offer update ({oid})")
    else:
        ok, resp = L.api("POST", "/sell/inventory/v1/offer", token, build_offer())
        oid = resp.get("offerId") if ok else None
        print(f"  {'OK' if ok else 'FAIL'} offer create -> {oid}")
    if not ok:
        sys.exit("Stopped: offer create/update failed.")

    # GET-verify the staged pair, image ORDER included: skus/offers and galleries are
    # positional, and a reordered gallery would put a value panel in the search thumbnail.
    ok, it = L.api("GET", f"/sell/inventory/v1/inventory_item/{SKU}", token)
    imgs = it.get("product", {}).get("imageUrls", []) if ok else []
    ok2, off = L.api("GET", f"/sell/inventory/v1/offer/{oid}", token)
    print("\nVERIFY (staged, unpublished):")
    print(f"  images {len(imgs)} of {len(GALLERY_FILES)}: "
          f"{'ORDER OK' if imgs == gallery else 'MISMATCH - check gallery order'}")
    print(f"  price  {off.get('pricingSummary', {}).get('price', {}).get('value')}  "
          f"cat {off.get('categoryId')}  status {off.get('status')}")
    print(f"\nSTAGED. offerId={oid}. Nothing buyer-visible yet.")
    print("Review, then go LIVE with:  python kayak_seat_kit_apply.py --commit")


if __name__ == "__main__":
    main()
