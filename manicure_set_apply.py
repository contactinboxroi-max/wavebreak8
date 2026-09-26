#!/usr/bin/env python3
"""manicure_set_apply.py - build and publish the 18 piece manicure set (green case).

Stamped from _templates/kit_apply.py on 2026-09-26. A SINGLE product from the daily feedback batch
(docs/feedback-batch.md), card 4c746ccd in tickets.py, owner's yes 2026-09-26 ("Yes 1, 2 and 3.").

EVIDENCE: product data/batch_log.md, 2026-09-26 (third session). Product data / kits /
manicure_set_18pc.json has the lane read: 202 active, 50% of the sampled 20 sell, 13.0 units a
month across them, usual (median sold) $13.97, and the photo-matched seller at $16.99 (2 sold in 53
days). Supplier AliExpress 1005007456970647 option SET086-18pcs set, $6.92 + $1.99 CAINIAO,
CN 6-10 days, stock 180.

THREE SUPPLIER RECORDS CONTRADICT EACH OTHER, and the copy follows the option PHOTO:
  - the option NAME for the 18 piece set says Red while its own option photo is a green case;
  - gallery 1 carries an OURINER brand mark and a German flag, which the listing does not claim;
  - gallery 8 prints 217 g while the spec field says 0.114 kg, so no weight is claimed.
Gallery 1 and gallery 8 are therefore not used in the gallery at all.

RUN ORDER
    python manicure_set_apply.py              dry run, prints the plan, touches nothing
    python manicure_set_apply.py --stage      creates the offer as a DRAFT, not live
    python manicure_set_apply.py --commit     publishes LIVE; stops unless card 4c746ccd matches

EXPECT MORE THAN ONE --commit: eBay names a missing REQUIRED aspect one per attempt (25002).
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
    sys.exit(
        "This file must run from the repo root.\n"
        "  cp _templates/kit_apply.py <kit>_kit_apply.py\n"
        "  cp _templates/kit.json 'product data/kits/<kit>.json'\n"
        "then fill every REPLACE-ME in the copies."
    )

# --------------------------------------------------------------------------------------
# FILL THIS BLOCK. Every REPLACE-ME is checked before anything runs.
# --------------------------------------------------------------------------------------

KIT_KEY = "manicure_set_18pc_green"      # EXACTLY the approved card's key (tickets.py, card 4c746ccd)
KIT_PATH = Path(__file__).with_name("product data") / "kits" / "manicure_set_18pc.json"
IMG_DIR = Path(__file__).with_name("kit images")

SKU = "MANICURE-SET-18PC"
QTY = 3                                  # low on-hand on purpose, not a typo
PRICE = "16.99"                          # OWNER-APPROVED 2026-09-26, card 4c746ccd
SUPPLIER_MAX_DAYS = 10                   # supplier's max quote, CAINIAO CN 6-10 days (read 2026-09-26)
CATEGORY = "11872"                       # Health & Beauty > Nail Care, Manicure & Pedicure > Nail
                                         # Care Tools > Manicure & Pedicure Tools & Kits. GetItem
                                         # 2026-09-26: all three selling comps sit here and none
                                         # carries an item specific.
PROMOTED_PCT = 0.02                      # OWNER-APPROVED 2026-09-26, card 4c746ccd

TITLE = "18 Piece Manicure Pedicure Set Stainless Steel Nail Clippers Kit Green Case"

# Gallery: python compose_manicure_set_images.py
GALLERY_FILES = [
    (IMG_DIR / "manicure_set_hero.png", "manicure-set-hero"),
    (IMG_DIR / "manicure_set_value.png", "manicure-set-value"),
    (IMG_DIR / "manicure_set_count.png", "manicure-set-count"),
]

# Every fact below is from the supplier's own record for this option: 18 pieces (the option name and
# its own pack-size chart), Material Stainless Steel (its spec field), and the green case in its own
# option photo. NOT CLAIMED: a brand (its gallery shows OURINER and a German flag), Germany, German
# steel, sterilisation, professional or salon use, rust proofing, a weight, and dishwashing.
DESC_HTML = (
    "<h2>18 Piece Manicure and Pedicure Set</h2>"
    "<p>Eighteen nail care tools in one hinged case, held in place by elastic straps.</p>"
    "<ul>"
    "<li>18 piece set: this listing is the 18 tool pack, not the 7, 10 or 12 piece sets the same "
    "supplier also sells</li>"
    "<li>Stainless steel tools with green handles, in the dark green case shown in the photos</li>"
    "<li>Nail clippers, cuticle nippers, nail scissors, tweezers, files and the small cleaning and "
    "pushing tools</li>"
    "<li>Hinged case with elastic straps that hold each tool</li>"
    "</ul>"
    "<p>These are nail care tools for use at home. They are not sterilised, and this is not a "
    "professional or salon kit.</p>"
)

ASPECTS = {
    "Brand": ["Unbranded"],
    "MPN": ["Does Not Apply"],
    "Type": ["Manicure and Pedicure Set"],
    "Color": ["Green"],
    "Material": ["Stainless Steel"],
    "Country/Region of Manufacture": ["China"],
}

# The supplier's gallery carries an OURINER mark, a German flag and a 217 g label, and its option
# name says Red while the photo is green. None of that is on its spec field, so none is claimed.
BANNED_PHRASES = ["ouriner", "german", "germany", "solingen", "surgical", "sterile", "premium",
                  "rustproof", "rust proof", "dishwasher", "lifetime", "hospital", "medical",
                  "professional grade", "salon quality", "manicure set for men"]
REQUIRED_PHRASES = ["18 piece set", "stainless steel tools", "green case",
                    "not a professional or salon kit"]
NEGATED_FORMS = []

# --------------------------------------------------------------------------------------
# Below here is the same for every single-SKU kit. Read it, but you should not need to edit it.
# --------------------------------------------------------------------------------------

PLACEHOLDER = "REPLACE-ME"


def check_template_filled():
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

    TAGS ARE STRIPPED BEFORE SCANNING: the copy is HTML, so a banned word split by markup
    ("rust<b>proof</b>") would otherwise sail straight through the guard.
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


def margin_line(cost):
    """Net for a buyer at the highest US tax and for a buyer who pays none, from the REGISTRY fee
    basis. Never hardcode a fee constant here."""
    import charter
    price = float(PRICE)
    worst = charter.new_product_net(price, cost, PROMOTED_PCT)
    best = charter.new_product_net(price, cost, PROMOTED_PCT, tax=0)
    return (f"NET    ${worst:.2f} ({worst / price * 100:.1f}%) worst case to ${best:.2f} "
            f"with no buyer tax, at {PROMOTED_PCT * 100:.0f}% promoted")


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

    cost = kit.get("costBeforeTax", 0)
    print(f"ENV    {L.env_name()}  mode={mode}")
    print(f"SKU    {SKU}   CAT {CATEGORY}")
    print(f"TITLE  ({len(TITLE)}) {TITLE}")
    print(f"PRICE  ${PRICE}   cost ${cost} before tax   qty {QTY}")
    print(margin_line(cost))
    print(f"IMAGES {len(GALLERY_FILES)} own-composed PNGs")

    if not (commit or stage):
        for _, slug in GALLERY_FILES:
            print(f"       <EPS {slug}>")
        print("\nDRY-RUN. Nothing sent. Re-run with --stage, then --commit after the confirm.")
        return

    # THE OWNER'S YES, CHECKED BEFORE ANYTHING GOES LIVE: --commit needs an approved, unused card
    # whose price, title, cost before tax and ad match this build exactly (tickets.py).
    card = None
    if commit:
        import tickets
        try:
            card = tickets.check("NEW_LISTING", KIT_KEY, price=PRICE, cost=cost,
                                 ad=PROMOTED_PCT, title=TITLE)
        except tickets.TicketError as e:
            sys.exit(f"Stopped before any write: {e}")
        print(f"TICKET card {card['id']}, approved {card['approved']} ({card.get('quote')!r})")

    # EPS-host every local PNG. ALL-EPS by construction.
    from pro_complete_images_apply import upload_local

    token = L.mint_access_token()

    # STAGE-THEN-COMMIT WITHOUT DUPLICATE WRITES: reuse the staged EPS gallery and skip any PUT
    # whose body already matches (a no-op offer PUT answers a misleading 25002).
    ok, cur_item = L.api("GET", f"/sell/inventory/v1/inventory_item/{SKU}", token)
    staged = ((cur_item.get("product") or {}).get("imageUrls") or []) if ok else []
    if len(staged) == len(GALLERY_FILES) and "--reupload" not in args:
        gallery = staged
        print(f"GALLERY reusing {len(staged)} staged EPS urls (pass --reupload to replace)")
    else:
        gallery = [upload_local(path, slug, token) for path, slug in GALLERY_FILES]

    # L.api returns (ok, resp), NOT a bare dict.
    want_item = build_inventory_item(gallery)
    qty = lambda item: ((item.get("availability") or {}).get("shipToLocationAvailability") or {}).get("quantity")
    item_matches = ok and cur_item.get("condition") == want_item["condition"] \
        and qty(cur_item) == qty(want_item) \
        and all((cur_item.get("product") or {}).get(k) == v for k, v in want_item["product"].items())
    if item_matches:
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
    print(f"VERIFY images  {len(p.get('imageUrls') or [])}  qty {qty(it)}")
    print(f"VERIFY offer   status={of.get('status')} price={(of.get('pricingSummary') or {}).get('price')} "
          f"cat={of.get('categoryId')} qty={of.get('availableQuantity')}")
    if p.get("title") != TITLE or len(p.get("imageUrls") or []) != len(GALLERY_FILES):
        sys.exit("Stopped: the stored item does not match what was built.")

    if commit:
        ok, published = L.api("POST", f"/sell/inventory/v1/offer/{offer_id}/publish", token, {})
        item_id = published.get("listingId") if ok else None
        print(f"LIVE   ItemID {item_id}")
        if item_id:
            import tickets
            tickets.redeem(card["id"])      # one yes, one publish
        if not item_id:
            sys.exit("Stopped: publish refused, the offer is still UNPUBLISHED. Fix the error above "
                     "(a 25002 naming a missing item specific is normal, see RUN ORDER) and re-run.")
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

  Then: python verify.py  and  python order_path_audit.py
""")


if __name__ == "__main__":
    main()
