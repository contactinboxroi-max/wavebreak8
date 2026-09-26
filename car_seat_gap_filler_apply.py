#!/usr/bin/env python3
"""car_seat_gap_filler_apply.py - build and publish the 2 pc car seat gap filler strip.

Stamped from _templates/kit_apply.py on 2026-09-26. A SINGLE product from the daily feedback batch
(docs/feedback-batch.md), card 3afd85c1 in tickets.py, owner's yes 2026-09-26 ("yes 1 and 2").

EVIDENCE: product data/batch_log.md, 2026-09-26 (AliExpress best-seller direction). Product data /
kits / car_seat_gap_filler_2pc.json has the lane read: 1,603 active, 45% of the sampled 20 sell,
12.3 units a month across them, usual (median sold) $14.49, and the same two-slot strip selling at
$9.31 (19 in 233 days), $12.99 (48 in 620 days) and $14.49 (11 in 153 days). Supplier AliExpress
1005007457696439 option black, $3.23 + $1.99 CAINIAO, CN 6-10 days, stock 274.

THE KEY IS THE CARD'S KEY, underscores and all: the card was proposed as
`car_seat_gap_filler_2pc_black` and --commit matches on it, so the listings.json key and the
fulfillment.json entry use the same string. Renaming it would need a new card and a new yes.

THE HONESTY RISK IS THE CLAIM, NOT THE SIZE: the supplier's title says PU and waterproof and one of
its captions says "for all car models", while its spec field carries no material at all. The copy
therefore claims no material and no fit, and says the gap width varies by car. The strip is NOT a
phone holder, though nearby eBay listings are, and the description says so.

RUN ORDER
    python car_seat_gap_filler_apply.py              dry run, prints the plan, touches nothing
    python car_seat_gap_filler_apply.py --stage      creates the offer as a DRAFT, not live
    python car_seat_gap_filler_apply.py --commit     publishes LIVE; stops unless card 3afd85c1 matches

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

KIT_KEY = "car_seat_gap_filler_2pc_black"  # EXACTLY the approved card's key (tickets.py, card 3afd85c1)
KIT_PATH = Path(__file__).with_name("product data") / "kits" / "car_seat_gap_filler_2pc.json"
IMG_DIR = Path(__file__).with_name("kit images")

SKU = "CAR-SEAT-GAP-FILLER-2PC"
QTY = 3                                  # low on-hand on purpose, not a typo
PRICE = "12.99"                          # OWNER-APPROVED 2026-09-26, card 3afd85c1
SUPPLIER_MAX_DAYS = 10                   # supplier's max quote, CAINIAO CN 6-10 days (read 2026-09-26)
CATEGORY = "66693"                       # Baby > Car Safety Seats > Car Seat Accessories. This is
                                         # where the lane actually lives: _probe_cat.py over 30 comps
                                         # of "car seat gap filler organizer storage" put 18 in
                                         # 66693, then 4 in 63690 and 2 in 9887. Three eBay Motors
                                         # leaves were tried FIRST and every one was refused at
                                         # publish with 25005 "the category is not valid" (9887,
                                         # 63690, 33701), so this account cannot list in that tree
                                         # (docs/ebay-api.md, 25005 case b). 66693 is not Motors and
                                         # is where the most comps for this product sit.
PROMOTED_PCT = 0.02                      # OWNER-APPROVED 2026-09-26, card 3afd85c1

TITLE = "2 Pack Car Seat Gap Filler Organizer Universal Seat Gap Blocker Strip Black"

# Gallery: python compose_car_seat_gap_filler_images.py
GALLERY_FILES = [
    (IMG_DIR / "gap_filler_hero.png", "gap-filler-hero"),
    (IMG_DIR / "gap_filler_value.png", "gap-filler-value"),
    (IMG_DIR / "gap_filler_fit.png", "gap-filler-fit"),
]

# Every number below is printed on the black option's own photo (the supplier's `sku_image` for
# the black variant, AliExpress 1005007457696439, read 2026-09-26): 40.9 cm / 16.11 in long,
# 6.5 cm / 2.56 in across the wide end, 3.3 cm / 1.3 in across the strip. NOT CLAIMED, though the
# supplier's text says so: PU, waterproof, an anti-slip pad, and "for all car models".
DESC_HTML = (
    "<h2>2 Pack Car Seat Gap Filler Organizer</h2>"
    "<p>Two flexible strips that sit in the gap between the front seat and the center console, so "
    "small items stay out of the gap instead of dropping under the seat.</p>"
    "<ul>"
    "<li>2 strips in the pack, colour black</li>"
    "<li>40.9 cm (16.1 in) long, 6.5 cm (2.6 in) across the wide end and 3.3 cm (1.3 in) across "
    "the strip</li>"
    "<li>A narrow slot and a wider opening, so keys, coins and cards rest in the strip</li>"
    "<li>Push the strip into the gap by hand</li>"
    "</ul>"
    "<p>Sizes come from the supplier's own measured photo of this strip. Gap width varies from car "
    "to car, so check your car's gap before you buy. This is a seat gap filler and organizer, not a "
    "phone holder, and no phone mount is included.</p>"
)

# Names kept to the plain words the lane's own listings use. Every value is on the supplier's
# record: black is the only variant, and the strip is two pieces per pack.
ASPECTS = {
    "Brand": ["Unbranded"],
    "MPN": ["Does Not Apply"],
    "Type": ["Organizer"],
    "Color": ["Black"],
    "Placement on Vehicle": ["Front"],
    "Country/Region of Manufacture": ["China"],
}

# The supplier's text claims PU, waterproof and "for all car models"; nearby eBay listings add a
# phone holder. None is on the supplier's record for this option, and our strip is not a holder.
BANNED_PHRASES = [" pu ", "waterproof", "water proof", "water-resistant", "leather", "suede",
                  "fits all", "fits every", "all car models", "most cars", "any car", "universal fit",
                  "heavy duty", "premium", "genuine", "oem", "anti-slip", "non-slip", "leak-proof",
                  "leak proof", "with phone holder", "phone holder included", "phone mount included",
                  "holds your phone", "gamertech", "xotic", "imna", "oktree"]
REQUIRED_PHRASES = ["check your car's gap before you buy", "2 strips in the pack", "not a phone holder"]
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

    # EPS-host every local PNG. ALL-EPS by construction: mixing self-hosted alicdn urls with EPS
    # urls is what 25014s a single-SKU listing.
    from pro_complete_images_apply import upload_local

    token = L.mint_access_token()

    # STAGE-THEN-COMMIT WITHOUT DUPLICATE WRITES: --commit runs after --stage, so reuse the staged
    # EPS gallery and skip any PUT whose body already matches (a no-op offer PUT answers a
    # misleading 25002, docs/ebay-api.md case 3).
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

    # GET-VERIFY what eBay stored, not what was sent (docs/ebay-api.md, "Sync model").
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
