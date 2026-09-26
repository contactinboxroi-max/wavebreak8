#!/usr/bin/env python3
"""claw_clips_apply.py - build and publish the 4 pack 5 inch claw clips (assorted colours).

Stamped from _templates/kit_apply.py on 2026-09-26. A SINGLE product from the daily feedback batch
(docs/feedback-batch.md), card 24975d06 in tickets.py, owner's yes 2026-09-26 ("Yes 1, 2 and 3.").

EVIDENCE: product data/batch_log.md, 2026-09-26 (third session). Product data / kits /
claw_clips_4pk.json has the lane read: 142 active, 40% of the sampled 20 sell, 4.9 units a month
across them, median sold $12.04, and the photo-matched unbranded seller at $14.38 (2 sold in 40
days). Supplier AliExpress 1005006393537564 option 4PCS, $4.81 + $1.99 CAINIAO, CN 8-13 days,
stock 801.

WHAT SHIPS IS AN ASSORTED PACK: the option's colour is listed as MULTI and its own photo shows four
different colourways, so the listing says four clips in assorted colours and never names one.

RUN ORDER
    python claw_clips_apply.py              dry run, prints the plan, touches nothing
    python claw_clips_apply.py --stage      creates the offer as a DRAFT, not live
    python claw_clips_apply.py --commit     publishes LIVE; stops unless card 24975d06 matches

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

KIT_KEY = "claw_clips_4pk_assorted"      # EXACTLY the approved card's key (tickets.py, card 24975d06)
KIT_PATH = Path(__file__).with_name("product data") / "kits" / "claw_clips_4pk.json"
IMG_DIR = Path(__file__).with_name("kit images")

SKU = "CLAW-CLIPS-4PK"
QTY = 3                                  # low on-hand on purpose, not a typo
PRICE = "12.99"                          # OWNER-APPROVED 2026-09-26, card 24975d06
SUPPLIER_MAX_DAYS = 13                   # supplier's max quote, CAINIAO CN 8-13 days (read 2026-09-26)
CATEGORY = "45220"                       # Clothing, Shoes & Accessories > Women > Women's
                                         # Accessories > Hair Accessories. GetItem 2026-09-26: all
                                         # three selling comps sit here and none carries an item
                                         # specific.
PROMOTED_PCT = 0.02                      # OWNER-APPROVED 2026-09-26, card 24975d06

TITLE = "4 Pack 5 Inch Extra Large Claw Clips for Thick Hair Matte Assorted Colors"

# Gallery: python compose_claw_clips_images.py
GALLERY_FILES = [
    (IMG_DIR / "claw_clips_hero.png", "claw-clips-hero"),
    (IMG_DIR / "claw_clips_value.png", "claw-clips-value"),
    (IMG_DIR / "claw_clips_colours.png", "claw-clips-colours"),
]

# Every number below is from the supplier's own comparison chart (AliExpress 1005006393537564, read
# 2026-09-26): 5.0 inches against the common 4.0 inch clip, four pieces in the pack, a matte finish,
# a metal spring and inner teeth, Material Plastic in its spec field. NOT CLAIMED: that it holds
# every hair type, that it is non-slip, that it is high quality, or any material other than Plastic
# (one of the supplier's own callouts says rubber, so the copy says neither).
DESC_HTML = (
    "<h2>4 Pack 5 Inch Extra Large Claw Clips</h2>"
    "<p>Four matte claw clips, each 5 inches long, for holding long or thick hair up in a twist or "
    "a bun.</p>"
    "<ul>"
    "<li>Four clips in the pack, in assorted colours</li>"
    "<li>5 inch (12.7 cm) extra large clips, against the common 4 inch clip</li>"
    "<li>Matte finish, with a metal spring and inner teeth</li>"
    "<li>Four clips in the pack, so one can live in a bag</li>"
    "</ul>"
    "<p>The clip length comes from the supplier's own comparison chart. The four clips in each pack "
    "are assorted colours, so the mix can differ from the photos.</p>"
)

ASPECTS = {
    "Brand": ["Unbranded"],
    "MPN": ["Does Not Apply"],
    "Type": ["Claw Clip"],
    "Color": ["Multicolor"],
    "Material": ["Plastic"],
    "Country/Region of Manufacture": ["China"],
}

BANNED_PHRASES = ["non-slip", "nonslip", "strong hold", "super strong", "high quality", "premium",
                  "unbreakable", "holds all", "for all hair types", "salon", "professional",
                  "minmunjiu", "zytj", "crystal", "acetate", "rubber", "handmade", "for kids",
                  "children"]
REQUIRED_PHRASES = ["four clips", "assorted colours", "5 inch"]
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
    ("non<b>slip</b>") would otherwise sail straight through the guard.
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

    # THE OWNER'S YES, CHECKED BEFORE ANYTHING GOES LIVE.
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

    ok, cur_item = L.api("GET", f"/sell/inventory/v1/inventory_item/{SKU}", token)
    staged = ((cur_item.get("product") or {}).get("imageUrls") or []) if ok else []
    if len(staged) == len(GALLERY_FILES) and "--reupload" not in args:
        gallery = staged
        print(f"GALLERY reusing {len(staged)} staged EPS urls (pass --reupload to replace)")
    else:
        gallery = [upload_local(path, slug, token) for path, slug in GALLERY_FILES]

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
