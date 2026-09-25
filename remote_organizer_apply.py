#!/usr/bin/env python3
"""remote_organizer_apply.py - build and publish the 4-slot remote-control organizer, IVORY only.

Stamped from _templates/kit_apply.py on 2026-09-24. A SINGLE product, not a kit: the owner's
2026-09-23 pivot override allows new single products while the 16 kits stay frozen, and lifts
nothing else (per-action confirm, velocity cap, honesty bar).

EVIDENCE: docs/lanes.md "REMOTE-CONTROL ORGANIZER, PHOTO-MATCHED" (2026-09-24). Weak lane: this
exact rack sells at $5.80 to $7.99 on eBay, about one sale a month across all sellers.

OWNER DECISIONS 2026-09-24: list it, $7.99, 2% promoted, and lead the gallery with the supplier's
own straw-mat photo (option "a", composed by compose_remote_organizer_images.py). The owner's
signed-in cart read White $2.14 on a limited deal ($4.40 with shipping and tax); planning landed is
the normal $2.52 -> $4.85. PUBLISHING STILL NEEDS ITS OWN PER-ACTION GO.

RUN ORDER
    python remote_organizer_apply.py              dry run, prints the plan, touches nothing
    python remote_organizer_apply.py --stage      creates the offer as a DRAFT, not live
    python remote_organizer_apply.py --commit     publishes LIVE, needs the per-action confirm first
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import list as L
    import shipping_policy_apply as SP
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

KIT_KEY = "remote-organizer-4"           # kebab-case, matches the listings.json key
KIT_PATH = Path(__file__).with_name("product data") / "kits" / "remote_organizer_4.json"
IMG_DIR = Path(__file__).with_name("kit images")

SKU = "RC-ORG-4-IVORY"
QTY = 2                                  # low on-hand on purpose, not a typo
PRICE = "7.99"                           # OWNER-APPROVED 2026-09-24. The top of what this exact rack
SUPPLIER_MAX_DAYS = 11                   # supplier's max quote, CAINIAO CN 6-11 days (read 2026-09-25). Picks the shipping policy.
                                         # has sold at (baba_distribution, 1 in 103d).
CATEGORY = "159897"                      # Home & Garden > Home Organization > Storage Boxes. All 3
                                         # sellers of this exact rack use it; 15 of ~40 remote-holder
                                         # listings read 2026-09-24 did too, the most of any leaf.
PROMOTED_PCT = 0.02                      # OWNER-APPROVED 2026-09-24. $1.34 / 16.8% at landed $4.85.

TITLE = "Remote Control Holder 4 Compartment Desk Organizer Ivory Plastic TV Remote Stand"

# Gallery: python compose_remote_organizer_images.py
GALLERY_FILES = [
    (IMG_DIR / "remote_organizer_hero.png", "remote-organizer-hero"),
    (IMG_DIR / "remote_organizer_value.png", "remote-organizer-value"),
    (IMG_DIR / "remote_organizer_in_use.png", "remote-organizer-in-use"),
]

# Every fact below is from the supplier's own record (AliExpress 1005009905982018, read
# 2026-09-24): PP plastic, 18 x 7 cm from its studio size chart (7 cm runs along the base, so it
# is DEPTH), 4 slots, no assembly.
# HEIGHT IS NOT DOCUMENTED, so it is not stated. Slot size is not documented, so there is no
# "fits all remotes" claim: the photos show ordinary TV and air-conditioner remotes, nothing more.
DESC_HTML = (
    "<h2>4-Compartment Remote Control Holder, Ivory</h2>"
    "<p>Keep your TV, streaming and air-conditioner remotes in one place instead of lost in "
    "the couch. Four slots hold four remotes upright on a coffee table, nightstand or desk.</p>"
    "<ul>"
    "<li>Color: ivory (a soft cream shade)</li>"
    "<li>Material: PP plastic</li>"
    "<li>Size: about 18 x 7 cm (7.1 x 2.8 in), length x depth</li>"
    "<li>4 compartments</li>"
    "<li>No assembly needed</li>"
    "<li>Also handy for pens, makeup or small bottles</li>"
    "</ul>"
    "<p>You get one holder. Remotes not included.</p>"
)

# Names read off the sellers of THIS rack in THIS leaf, Trading GetItem 2026-09-24 (398309358984,
# 800170771799, 398334544795, all 159897). "Type" is REQUIRED here: the first publish returned
# 25002 "The item specific Type is missing". Its value is free text in this leaf (the comps use
# "Holder", "Storage Holders & Racks", "Storage Holder / Desk Organiser"). Every value below is
# documented by the supplier record (4 slots, no assembly, Mainland China) or plain from the photos
# (it stands on a table, one holder per order).
ASPECTS = {
    "Brand": ["Unbranded"],
    "Type": ["Holder"],
    "Color": ["Ivory"],
    "Material": ["Plastic"],
    "Number of Compartments": ["4"],
    "Assembly Required": ["No"],
    "Mounting": ["Free Standing"],
    "Number in Pack": ["1"],
    "Country of Origin": ["China"],
    "Item Length": ["7.1 in"],
    "Item Width": ["2.8 in"],
    # REQUIRED in this leaf (second publish attempt: 25002 "Item Height is missing"). The supplier
    # documents NO height, so this states none: the comps of this rack use "AS SHOWN"/"Standard".
    "Item Height": ["See photos"],
}

# The supplier titles it "White" and its own option photo is cream. It also claims "stain
# resistant", which no record here supports. The eBay lane mixes this rack with clear acrylic
# boxes and leather or bamboo caddies, so none of those words may appear.
BANNED_PHRASES = ["white", "stain", "universal", "fits all", "leather", "bamboo", "wood",
                  "acrylic", "clear", "5 compartment", "heavy duty", "unbreakable", "non-slip"]
REQUIRED_PHRASES = ["ivory", "4 compartment", "remotes not included"]
NEGATED_FORMS = []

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
    for negated in NEGATED_FORMS:
        blob = blob.replace(negated.lower(), "")
    for word in BANNED_PHRASES:
        if word.lower() in blob:
            sys.exit(f"COPY GUARD: banned phrase {word!r} in title/description for {KIT_KEY}.")
    for phrase in REQUIRED_PHRASES:
        if phrase.lower() not in blob:
            sys.exit(f"COPY GUARD: required honesty line {phrase!r} is missing.")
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
            "fulfillmentPolicyId": SP.policy_for(SUPPLIER_MAX_DAYS),   # not the env default: docs/delivery.md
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

    # STAGE-THEN-COMMIT WITHOUT DUPLICATE WRITES (changed from the template, 2026-09-24).
    # --commit runs after --stage, so the item and offer usually exist already. Reuse the staged
    # EPS gallery rather than uploading it twice, and skip any PUT whose body already matches:
    # eBay rejects a no-op offer PUT with a misleading 25002 "Location information not found"
    # (docs/ebay-api.md, 25002 case 3; pattern from ski_snowboard_travel_kit_apply.py step 4).
    ok, cur_item = L.api("GET", f"/sell/inventory/v1/inventory_item/{SKU}", token)
    staged = ((cur_item.get("product") or {}).get("imageUrls") or []) if ok else []
    if len(staged) == len(GALLERY_FILES) and "--reupload" not in args:
        gallery = staged
        print(f"GALLERY reusing {len(staged)} staged EPS urls (pass --reupload to replace)")
    else:
        gallery = [upload_local(path, slug, token) for path, slug in GALLERY_FILES]

    # L.api returns (ok, resp), NOT a bare dict. Treating it as a dict makes existing_offer_id
    # always return None and crashes offer creation, which is why these three calls read the
    # tuple: 20 live builders in this repo use this form and it is the one that works.
    want_item = build_inventory_item(gallery)
    have = {"product": {k: (cur_item.get("product") or {}).get(k) for k in want_item["product"]},
            "condition": cur_item.get("condition"),
            "availability": cur_item.get("availability")} if ok else None
    if have == want_item:
        print(f"ITEM   {SKU} already matches, PUT skipped")
    else:
        ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{SKU}", token, want_item)
        if not ok:
            sys.exit("Stopped: inventory item PUT failed.")
    offer_id = existing_offer_id(SKU, token)
    if offer_id:
        ok, cur = L.api("GET", f"/sell/inventory/v1/offer/{offer_id}", token)
        want = build_offer()
        drift = {k: (cur.get(k), v) for k, v in want.items()
                 if k != "listingPolicies" and cur.get(k) != v} if ok else {"_": ("?", "?")}
        if ok and not drift:
            print(f"OFFER  {offer_id} already matches, PUT skipped")
        else:
            for k, (h, w) in drift.items():
                print(f"  drift {k}: live={h!r} -> want={w!r}")
            ok, _ = L.api("PUT", f"/sell/inventory/v1/offer/{offer_id}", token, want)
    else:
        ok, resp = L.api("POST", "/sell/inventory/v1/offer", token, build_offer())
        offer_id = resp.get("offerId") if ok else None
    if not ok or not offer_id:
        sys.exit("Stopped: offer create/update failed. Re-GET the offer: a 4xx PUT can still write.")
    print(f"OFFER  {offer_id}")

    # GET-VERIFY what eBay stored, not what was sent.
    _, it = L.api("GET", f"/sell/inventory/v1/inventory_item/{SKU}", token)
    _, of = L.api("GET", f"/sell/inventory/v1/offer/{offer_id}", token)
    p = it.get("product") or {}
    print(f"VERIFY title   {p.get('title')!r}")
    print(f"VERIFY aspects {p.get('aspects')}")
    print(f"VERIFY images  {len(p.get('imageUrls') or [])}  qty "
          f"{(it.get('availability') or {}).get('shipToLocationAvailability')}")
    print(f"VERIFY offer   status={of.get('status')} price={(of.get('pricingSummary') or {}).get('price')} "
          f"cat={of.get('categoryId')} qty={of.get('availableQuantity')}")
    if p.get("title") != TITLE or len(p.get("imageUrls") or []) != len(GALLERY_FILES):
        sys.exit("Stopped: the stored item does not match what was built.")

    if commit:
        ok, published = L.api("POST", f"/sell/inventory/v1/offer/{offer_id}/publish", token, {})
        item_id = published.get("listingId") if ok else None
        print(f"LIVE   ItemID {item_id}")
        if not item_id:
            # The template printed the after-publish checklist even when publish failed.
            sys.exit("Stopped: publish refused, the offer is still UNPUBLISHED. Fix the error above.")
        if SP.check_shown(item_id, SUPPLIER_MAX_DAYS) is False:
            sys.exit("STOP: live, but buyers are promised delivery sooner than the supplier can manage. "
                     "Move it with shipping_policy_apply.py before anything else.")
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
