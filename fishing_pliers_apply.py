#!/usr/bin/env python3
"""fishing_pliers_apply.py - build & list the single stainless fishing pliers.

THE SECOND LISTING BUILT FROM A MEASURED LANE (after the kayak seat), and the strongest lane
signal in the whole screen: fishing-pliers scored 100% soldShare and 268 units in 90 days,
against our own fishing-tool-kit's 40% in the same family. That paired result is why this is
a SINGLE rather than another bundle.

SUPPLIER 3256812556642215, chosen on FRAMES rather than price. The plier the store already
buys (3256809319525846, $4.10 VERIFIED) only appears alone in a 5-across colourway strip whose
black unit is 132x323 px native, so its hero would be a 3x-plus upscale. This supplier has
THREE clean single-product studio frames on white and 2000 orders, the highest in the lane.

*** --commit IS BLOCKED WHILE landedVerified IS FALSE, AND THAT IS THE POINT OF THIS FILE. ***
The $3.44 landed cost is a SEARCH CARD price. The product page could not be read: the
AliExpress anti-bot wall answered every attempt on 2026-09-18. The repo measured the same day
that a card can read 4x below the page (BISINNA trekking poles: $9.28 card, $37.10 page), and
a wrong number and a right one look identical in a table. So the listing may be STAGED (the
offer stays unpublished and buyer-invisible) but it must not go live on an unverified cost.
Resolve it with `python _probe_supplier_raw.py 3256812556642215` from a captcha-warm profile
(or from the desktop), set landedTotalEst and landedVerified true, and this unlocks.

MARGIN at $14.99, which is the lane's $14.90 SOLD median: $7.42 net (49.5%) if the card holds,
$3.58 (23.9%) at 2x the card, $3.04 (20.3%) at the full $7.42 goods budget. The price is
chosen for HEADROOM, not for maximum margin, precisely because the cost is unverified.

SAFE BY DEFAULT:
    python fishing_pliers_apply.py           # dry-run: prints the plan + payloads, no network
    python fishing_pliers_apply.py --stage   # EPS upload + inventory item + DRAFT offer
    python fishing_pliers_apply.py --commit  # BLOCKED until the landed cost is verified
"""
import json
import re
import sys
from pathlib import Path

import list as L
from pro_complete_images_apply import upload_local

KIT_PATH = Path(__file__).with_name("product data") / "kits" / "fishing_pliers.json"
IMG_DIR = Path(__file__).with_name("kit images")

GALLERY_FILES = [
    (IMG_DIR / "pliers_hero.png", "fishing-pliers-hero"),
    (IMG_DIR / "pliers_value.png", "fishing-pliers-value"),
    (IMG_DIR / "pliers_detail.png", "fishing-pliers-detail"),
    (IMG_DIR / "pliers_colors.png", "fishing-pliers-colors"),
]

SKU = "KIT-fishing-pliers"
KIT_KEY = "fishing-pliers"
QTY = 3  # cheap, small, and the lane moves 268 units/90d
PRICE = "14.99"
CATEGORY = "179997"
PROMOTED_PCT = 0.12

TITLE = "Fishing Pliers Stainless Steel Split Ring Hook Remover Line Cutter Braid Tool"

DESC_HTML = (
    "<h2>Stainless Fishing Pliers - split rings, hooks and braid in one pocket tool</h2>"
    "<p>The three jobs your hands should not do on a bank or a kayak: opening a split ring, "
    "backing a hook out of a jaw, and cutting braid that nail clippers will only chew. One "
    "tool, one pocket, no box to carry.</p>"
    "<ul>"
    "<li><b>Split ring tip:</b> change trebles and swap lures without your fingernails.</li>"
    "<li><b>Line cutter at the jaw:</b> cuts braid and PE line, which ordinary scissors and "
    "clippers will not do cleanly.</li>"
    "<li><b>Hook remover:</b> reach in and back the hook out instead of digging for it.</li>"
    "<li><b>Stainless steel:</b> rinse it after a saltwater session and it will keep going. "
    "We will not tell you it cannot rust, because no stainless tool at this price can promise "
    "that.</li>"
    "<li><b>Colour:</b> this listing ships <b>black</b>. The same tool is also made in red "
    "and blue, and the photos show all three so you know what you are looking at. The colour "
    "is the handle only; the tool is identical either way.</li>"
    "<li><b>Straight talk:</b> this is one tool, not a kit. No sheath, no lanyard, no split "
    "rings in the box. If you want the whole hand-tool layer, our Angler Tool Kit carries "
    "it; this listing is for the angler who wants the pliers and nothing else.</li>"
    "</ul>"
    "<p><b>Why this one:</b> at $14.99 it sits under the branded pliers in this category and "
    "above the throwaway ones. It is the tool that lives in your pocket and gets used every "
    "trip.</p>"
    "<p><b>30 day guarantee:</b> not happy within 30 days? Full refund, and we cover return "
    "shipping. Zero risk.</p>"
    "<p>Fast, tracked shipping. wavebreak8 - outdoor gear that just works.</p>"
)

ASPECTS = {
    "Brand": ["Unbranded"],
    "MPN": ["Does Not Apply"],
    "Type": ["Fishing Pliers"],
    "Color": ["Black"],
    "Material": ["Stainless Steel"],
    "Features": ["Split Ring Tool", "Line Cutter", "Hook Remover", "Corrosion Resistant"],
    "Country/Region of Manufacture": ["China"],
}

BANNED_PHRASES = ["rustproof", "rust proof", "saltwater proof", "waterproof", "aircraft grade",
                  "420 steel", "440 steel", "hardened", "titanium", "fits all", "fits every",
                  "sheath", "lanyard", "4 piece", "5 piece", "6 piece"]
NEGATED_FORMS = ["no sheath", "no lanyard", "no split rings"]
REQUIRED_PHRASES = ["ships black"]


def guard_copy():
    """Fail the build if the honesty positioning has been softened. Same bar as every kit.

    TAGS ARE STRIPPED BEFORE SCANNING, and that is not cosmetic: the copy is HTML, so a banned
    word split by markup ("rust<b>proof</b>") would otherwise sail straight through the guard,
    and a required line with a tag inside it would read as missing. This guard is the only
    thing between a supplier's marketing claim and this store's copy.
    """
    blob = re.sub(r"<[^>]+>", " ", TITLE + " " + DESC_HTML).lower()
    blob = re.sub(r"\s+", " ", blob)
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
            sys.exit(f"Missing {path}. Run: python compose_pliers_images.py")
    if len(TITLE) > 80:
        sys.exit(f"Title {len(TITLE)} > 80: {TITLE!r}")
    guard_copy()

    if not KIT_PATH.exists():
        sys.exit(f"Missing {KIT_PATH}. Copy _templates/kit.json and fill it in.")
    kit = json.loads(KIT_PATH.read_text(encoding="utf-8"))
    landed = kit.get("landedTotalEst", 0)
    verified = bool(kit.get("landedVerified"))

    print(f"ENV    {L.env_name()}  mode={mode}")
    print(f"SKU    {SKU}   CAT {CATEGORY} (proven leaf: fishing-tool-kit already publishes here)")
    print(f"TITLE  ({len(TITLE)}) {TITLE}")
    print(f"PRICE  ${PRICE}   landed ${landed}   qty {QTY}")
    print(margin_line(landed))
    print(f"IMAGES {len(GALLERY_FILES)} own-composed PNGs, EPS-hosted, hero carries NO text")
    if not verified:
        print("\n*** LANDED COST IS UNVERIFIED (a search card price, not a page read). ***")
        print("    The listing may be staged, but publishing on this number is refused.")
        print("    Resolve with:  python _probe_supplier_raw.py 3256812556642215")
        print("    then set landedTotalEst and landedVerified true in the kit json.")

    if commit and not verified:
        sys.exit("\nREFUSING --commit: landedVerified is false. The repo measured on 2026-09-18")
    if commit and verified and float(landed) > 7.42:
        sys.exit(f"\nREFUSING --commit: landed ${landed} exceeds the $7.42 goods budget, so the")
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
            print("\nPublish rejected. 179997 is a PROVEN leaf, so read the error: a 25002 that")
            print("says 'try again later' is the TRANSIENT variant and a plain retry is the")
            print("first move (docs/ebay-api.md, 25002 meaning 0).")
            sys.exit("Publish rejected - see error above.")
        print(f"\nLIVE. listingId={resp.get('listingId')}  offerId={oid}")
        print("NEXT: apply readyBlocks to listings.json + fulfillment.json, then")
        print(f'  python promoted_apply.py "{KIT_KEY}" --commit')
        print("  python volume_pricing_apply.py  (read the SENT vs STORED verify line)")
        print("  python verify.py  and  python coverage_audit.py")
        return

    # ---- STAGE ----
    gallery = []
    for path, slug in GALLERY_FILES:
        url = upload_local(path, slug, token)
        print(f"  OK {slug:<24} -> {url}")
        gallery.append(url)

    ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{SKU}", token,
                  build_inventory_item(gallery))
    if not ok:
        sys.exit("Stopped: inventory item PUT failed.")
    print(f"  OK inventory_item {SKU}")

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

    ok, it = L.api("GET", f"/sell/inventory/v1/inventory_item/{SKU}", token)
    imgs = it.get("product", {}).get("imageUrls", []) if ok else []
    ok2, off = L.api("GET", f"/sell/inventory/v1/offer/{oid}", token)
    print("\nVERIFY (staged, unpublished):")
    print(f"  images {len(imgs)} of {len(GALLERY_FILES)}: "
          f"{'ORDER OK' if imgs == gallery else 'MISMATCH - check gallery order'}")
    print(f"  price  {off.get('pricingSummary', {}).get('price', {}).get('value')}  "
          f"cat {off.get('categoryId')}  status {off.get('status')}")
    print(f"\nSTAGED. offerId={oid}. Nothing buyer-visible yet.")
    if not verified:
        print("PUBLISH IS BLOCKED until landedVerified is true. See the kit json.")


if __name__ == "__main__":
    main()
