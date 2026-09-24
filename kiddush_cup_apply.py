#!/usr/bin/env python3
"""kiddush_cup_apply.py - the aJudaica kiddush cup TEST listing (2026-09-24). Built from _templates/.

DO NOT --commit BEFORE aJudaica answers the 2026-09-24 email: tracking on Air mail / ECO, and
permission to use their product photo. Both are open. Template text follows.

TEMPLATE - build and publish ONE single-SKU kit listing. Copy, do not edit in place.

    cp _templates/kit_apply.py <kit>_kit_apply.py
    cp _templates/kit.json "product data/kits/<kit>.json"

Then fill every REPLACE-ME. This file HARD-EXITS while any placeholder remains, so a half-filled
copy cannot reach eBay.

WHY A TEMPLATE EXISTS AT ALL. Every kit before 2026-08-16 was built by copying the previous kit's
builder. Copying an instance carries its decisions forward invisibly: the fishing kit's copy guard
bans the exact words that would creep back from ITS supplier's title, which is either wrong or
quietly deleted on any other kit. It is also how 21 kit specs ended up behind 16 live listings.

SHAPE. This covers the SINGLE-SKU listing (12 of 16 live kits): one inventory item, one offer, no
group. For a multi-variation kit read beach_dry_kit_v4_apply.py, which adds build_group(), a
per-variation build_inventory_item(), and one offer per variation.

RUN ORDER
    python <kit>_kit_apply.py              dry run, prints the plan, touches nothing
    python <kit>_kit_apply.py --stage      creates the offer as a DRAFT, not live
    python <kit>_kit_apply.py --commit     publishes LIVE, needs the per-action confirm first

AFTER PUBLISH the listing is not done. See the checklist main() prints. A kit that is published but
not enrolled and not in listings.json is invisible to every check in this repo.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import list as L
except ModuleNotFoundError:
    # Running the template from inside _templates/. Expected: every path in this file is relative
    # to the file itself, so it only resolves once copied to the repo root. Fail with the
    # instruction rather than a traceback.
    sys.exit(
        "This is a TEMPLATE and cannot run from _templates/.\n"
        "  cp _templates/kit_apply.py <kit>_kit_apply.py\n"
        "  cp _templates/kit.json 'product data/kits/<kit>.json'\n"
        "then fill every REPLACE-ME in the copies."
    )

# --------------------------------------------------------------------------------------
# FILL THIS BLOCK. Every REPLACE-ME is checked before anything runs.
# --------------------------------------------------------------------------------------

KIT_KEY = "kiddush-cup-jerusalem"       # kebab-case, matches the listings.json key
KIT_PATH = Path(__file__).with_name("product data") / "kits" / "kiddush-cup-jerusalem.json"
IMG_DIR = Path(__file__).with_name("kit images")

# FIRST aJudaica product, and the store's first NON-kit single product sourced from Israel
# (2026-09-24). The SKU prefix is AJ- rather than KIT- on purpose: it is not a bundle, and the
# prefix tells an order handler at a glance which supplier fulfils it. Nothing in the repo keys
# off the KIT- prefix (grepped 2026-09-24).
SKU = "AJ-kiddush-jerusalem"
QTY = 2                                  # rehab account: low on-hand on purpose, not a typo
PRICE = "79.99"                          # owner-chosen 2026-09-24, see the kit json _priceNote
CATEGORY = "35829"                       # Judaism > Cups & Plates, 22 of 26 live comps agree
PROMOTED_PCT = 0.12                      # control-arm default. Read the A/B before changing.

# The item REALLY ships from Israel here, unlike the AliExpress kits, so the store's standard
# IL location and the WB8 Intl Standard policy are both literally true for this listing.
# HARD LOCK on --commit until aJudaica answers the owner's 2026-09-24 email. Flip a value to
# True ONLY when their written answer says so, and note the date beside it. --stage (a draft
# that no buyer can see) is allowed meanwhile.
AJUDAICA_CONFIRMED = {
    "tracking": False,   # Air mail / ECO gives the buyer a tracking number
    "photos": False,     # we may use their product photo in the listing
}

FULFILLMENT_POLICY_ID = "424678066022"   # WB8 Intl Standard, what every live listing uses

TITLE = "Silver Plated Kiddush Cup & Plate Set Jerusalem Design 6.3 inch Shabbat Judaica"

GALLERY_FILES = [
    (IMG_DIR / "kiddush_hero.png", "hero"),
    (IMG_DIR / "kiddush_value.png", "value"),
    (IMG_DIR / "kiddush_contents.png", "contents"),
]

# Every fact below is on aJudaica's own product page for AG-avi117ln (read 2026-09-24):
# silver plate, height 6.3" / 16 cm, cup and matching plate, the Jerusalem engraving and the
# word Jerusalem around the base. Nothing else is claimed. Plate diameter, weight, country of
# manufacture and capacity are NOT documented and are therefore not stated.
DESC_HTML = (
    "<h2>Silver Plated Kiddush Cup and Plate, Jerusalem Design</h2>"
    "<p>A stem kiddush cup with a matching plate. The cup is engraved with Jerusalem's "
    "landmarks: the Citadel of David, arches, rooftops and a brick wall that recalls the "
    "Western Wall. The word Jerusalem runs around the base, and the wall design repeats on "
    "the plate.</p>"
    "<ul>"
    "<li>Silver plated. Not sterling silver.</li>"
    "<li>Height: 6.3 inches (16 cm).</li>"
    "<li>What ships: one kiddush cup and one matching plate.</li>"
    "<li>For Shabbat, holidays, or as a gift.</li>"
    "</ul>"
    "<p><b>Shipping:</b> ships from Israel. eBay shows the delivery estimate at checkout.</p>"
    "<p>30-day returns. Questions? Send us a message and we will reply.</p>"
)

# Aspect names seen on live comps in 35829 (Browse item read, 26 listings, 2026-09-24).
# Only values documented on the supplier page are filled. Country of Origin is used by 16 of
# the comps but is NOT filled: aJudaica ships from Israel but does not say where it was made.
ASPECTS = {
    "Brand": ["Avraham Judaica"],
    "Religion": ["Judaism"],
    "Material": ["Silver-Plated"],
    "Color": ["Silver"],
}

# The lane mixes sterling and plated cups at very different prices, so the plated line is the
# one that must survive, and every word implying solid silver or an undocumented origin/craft
# claim is banned. "tracking" is banned until aJudaica confirms Air mail / ECO carries it.
BANNED_PHRASES = ["sterling", "925", "solid silver", "pure silver", "handmade", "hand made",
                  "made in israel", "kosher", "tracking", "tracked", "free returns"]
REQUIRED_PHRASES = ["silver plated", "not sterling silver", "ships from israel"]
NEGATED_FORMS = ["not sterling silver"]

# --------------------------------------------------------------------------------------
# Below here is the same for every single-SKU kit. Read it, but you should not need to edit it.
# --------------------------------------------------------------------------------------

PLACEHOLDER = "REPLACE-ME"


def check_template_filled():
    """Refuse to run while any placeholder survives.

    A template that can run half-filled is worse than no template: it produces a listing with a
    literal REPLACE-ME in the title on a rehab account. Checked before anything else, including
    before a dry run, so the failure is loud and early.
    """
    unfilled = []
    for name, value in (
        ("KIT_KEY", KIT_KEY), ("SKU", SKU), ("PRICE", PRICE), ("CATEGORY", CATEGORY),
        ("TITLE", TITLE), ("DESC_HTML", DESC_HTML), ("KIT_PATH", str(KIT_PATH)),
    ):
        if PLACEHOLDER in str(value):
            unfilled.append(name)
    for path, label in GALLERY_FILES:
        if PLACEHOLDER in path.name:
            unfilled.append(f"GALLERY_FILES[{label}]")
    if unfilled:
        sys.exit(
            "TEMPLATE NOT FILLED. Still carrying placeholders: " + ", ".join(unfilled) +
            "\nCopy this file to <kit>_kit_apply.py and fill it in. Do not edit the template."
        )


def guard_copy():
    """Fail the build if the honesty positioning has been softened.

    This is a real guard, not decoration, and it is the reason this store can say what it says.
    The account sits at 83.3% feedback: one overclaim-driven return plus a negative costs more
    than the sales the overclaim wins.

    TAGS ARE STRIPPED BEFORE SCANNING, and that is not cosmetic: the copy is HTML, so a banned
    word split by markup ("rust<b>proof</b>") would otherwise sail straight through the guard,
    and a required line with a tag inside it would read as missing.
    """
    blob = re.sub(r"<[^>]+>", " ", TITLE + " " + DESC_HTML).lower()
    blob = re.sub(r"\s+", " ", blob)
    # Required lines are checked BEFORE the negated forms are stripped. Here the required line
    # IS the negated form ("not sterling silver"), and checking after the strip made the guard
    # refuse its own honesty line (caught on the first dry run, 2026-09-24).
    for phrase in REQUIRED_PHRASES:
        if phrase.lower() not in blob:
            sys.exit(f"COPY GUARD: required honesty line {phrase!r} is missing.")
    for negated in NEGATED_FORMS:
        blob = blob.replace(negated.lower(), "")
    for word in BANNED_PHRASES:
        if word.lower() in blob:
            sys.exit(f"COPY GUARD: banned phrase {word!r} in title/description for {KIT_KEY}.")
    if not BANNED_PHRASES and not REQUIRED_PHRASES:
        print("NOTE copy guard is empty. Confirm that is deliberate for this kit.")


def margin_line(landed):
    """Print net and margin using the REGISTRY fee model. Never hardcode a fee constant here.

    list.fees_model() hard-exits rather than defaulting, because three scripts once carried a
    hardcoded 0.135 and kept computing margins 2 percentage points too generously after the model
    was corrected.
    """
    fvf_pct, fvf_fixed = L.fees_model()
    price = float(PRICE)
    net = price * (1 - fvf_pct - PROMOTED_PCT) - fvf_fixed - float(landed)
    return f"NET    ${net:.2f} / {net / price * 100:.1f}% at {PROMOTED_PCT * 100:.0f}% promoted"


def build_inventory_item(gallery):
    return {
        "product": {
            "title": TITLE,
            "description": DESC_HTML,
            "aspects": ASPECTS,
            "imageUrls": gallery,
        },
        "condition": "NEW",
        "availability": {"shipToLocationAvailability": {"quantity": QTY}},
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
        "merchantLocationKey": L.cfg("EBAY_MERCHANT_LOCATION_KEY", required=True),
        "listingPolicies": {
            "fulfillmentPolicyId": FULFILLMENT_POLICY_ID,
            "paymentPolicyId": L.cfg("EBAY_PAYMENT_POLICY_ID", required=True),
            "returnPolicyId": L.cfg("EBAY_RETURN_POLICY_ID", required=True),
        },
    }


def existing_offer_id(sku, token):
    ok, resp = L.api("GET", f"/sell/inventory/v1/offer?sku={sku}", token)
    if not ok:
        return None
    for o in resp.get("offers", []):
        if o.get("sku") == sku:
            return o.get("offerId")
    return None


def main():
    check_template_filled()

    args = sys.argv[1:]
    commit = "--commit" in args
    stage = "--stage" in args
    mode = "COMMIT (publish LIVE)" if commit else ("STAGE (draft)" if stage else "DRY-RUN")
    if commit and not all(AJUDAICA_CONFIRMED.values()):
        missing = [k for k, v in AJUDAICA_CONFIRMED.items() if not v]
        sys.exit(f"REFUSED: aJudaica has not confirmed {missing}. See AJUDAICA_CONFIRMED.")

    for path, _ in GALLERY_FILES:
        if not path.exists():
            sys.exit(f"Missing {path}. Compose the gallery first.")
    if len(TITLE) > 80:
        sys.exit(f"Title {len(TITLE)} > 80: {TITLE!r}")
    guard_copy()

    if not KIT_PATH.exists():
        sys.exit(f"Missing {KIT_PATH}. Copy _templates/kit.json and fill it in.")
    kit = json.loads(KIT_PATH.read_text(encoding="utf-8"))
    verdict = (kit.get("score") or {}).get("verdict")
    if verdict != "GREEN":
        print(f"NOTE verdict={verdict}. Review margin before publishing.")

    landed = kit.get("landedTotalEst", 0)
    print(f"ENV    {L.env_name()}  mode={mode}")
    print(f"SKU    {SKU}   CAT {CATEGORY}")
    print(f"TITLE  ({len(TITLE)}) {TITLE}")
    print(f"PRICE  ${PRICE}   landed ${landed}   qty {QTY}")
    print(margin_line(landed))
    print(f"IMAGES {len(GALLERY_FILES)} own-composed PNGs")

    if not (commit or stage):
        for _, slug in GALLERY_FILES:
            print(f"       <EPS {slug}>")
        print("\nDRY-RUN. Nothing sent. Re-run with --stage, then --commit after the confirm.")
        return

    # EPS-host every local PNG. ALL-EPS by construction: mixing self-hosted alicdn urls with EPS
    # urls is what 25014s a single-SKU listing.
    # upload_local lives in pro_complete_images_apply.py rather than in list.py. That is a wart
    # inherited from the copy-the-instance era, not a design. Import it, do not reimplement it.
    from pro_complete_images_apply import upload_local

    token = L.mint_access_token()
    gallery = [upload_local(path, slug, token) for path, slug in GALLERY_FILES]

    # L.api returns (ok, resp), NOT a bare dict. Treating it as a dict makes existing_offer_id
    # always return None and crashes offer creation, which is why these three calls read the
    # tuple: 20 live builders in this repo use this form and it is the one that works.
    ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{SKU}", token,
                  build_inventory_item(gallery))
    if not ok:
        sys.exit("Stopped: inventory item PUT failed.")
    offer_id = existing_offer_id(SKU, token)
    if offer_id:
        ok, _ = L.api("PUT", f"/sell/inventory/v1/offer/{offer_id}", token, build_offer())
    else:
        ok, resp = L.api("POST", "/sell/inventory/v1/offer", token, build_offer())
        offer_id = resp.get("offerId") if ok else None
    if not ok or not offer_id:
        sys.exit("Stopped: offer create/update failed.")
    print(f"OFFER  {offer_id}")

    if commit:
        ok, published = L.api("POST", f"/sell/inventory/v1/offer/{offer_id}/publish", token, {})
        item_id = published.get("listingId") if ok else None
        print(f"LIVE   ItemID {item_id}")
        print(f"""
NOT DONE YET. A published listing that is not enrolled and not in the registry is invisible to
every check in this repo. Do all five:

  1. Append the listings.json entry     (buildPlan.readyBlocks.listingsJsonEntry in {KIT_PATH.name})
  2. Append the fulfillment.json block  (buildPlan.readyBlocks.fulfillmentJsonBlock)
  3. python promoted_apply.py "{KIT_KEY}" --commit        add the ad, ADD-ONLY
  4. python volume_pricing_apply.py                       read the SENT vs STORED verify line
  5. python video_attach.py <job> --commit, then video_audit.py, which is the only proof

  Then: python verify.py  and  python coverage_audit.py
""")


if __name__ == "__main__":
    main()
