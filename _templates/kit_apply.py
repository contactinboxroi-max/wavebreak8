#!/usr/bin/env python3
"""TEMPLATE - build and publish ONE single-SKU kit listing. Copy, do not edit in place.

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
    add --reupload to either write mode to replace the staged EPS gallery instead of reusing it

EXPECT MORE THAN ONE --commit. Publish is the only real validator of a category (docs/ebay-api.md,
"Category validation"), and eBay names a missing REQUIRED aspect ONE PER ATTEMPT as a 25002. On
2026-09-24 leaf 159897 (Storage Boxes) asked for `Type`, then `Item Height`, on two consecutive
publishes of remote_organizer_apply.py. That is normal, not a fault: add the aspect (a value the
supplier record or the comps support, never an invented spec), re-run, and repeat. Retries are
account-safe because the offer stays UNPUBLISHED until a publish succeeds.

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

KIT_KEY = "REPLACE-ME-kit-key"          # kebab-case, matches the listings.json key
KIT_PATH = Path(__file__).with_name("product data") / "kits" / "REPLACE-ME_kit.json"
IMG_DIR = Path(__file__).with_name("kit images")

SKU = "KIT-REPLACE-ME"
QTY = 2                                  # rehab account: low on-hand on purpose, not a typo
PRICE = "REPLACE-ME"                     # string, matches plannedPrice in the kit json
SUPPLIER_MAX_DAYS = "REPLACE-ME"          # the supplier's own MAX delivery days for the variant sold (freight read on the card). Picks the shipping policy.
CATEGORY = "REPLACE-ME"                  # leaf id. See the category note below.
PROMOTED_PCT = 0.12                      # control-arm default. Read the A/B before changing.

# Title: 80 char HARD limit, checked below. Lead with the words buyers actually type. A size word
# belongs here if the lane uses one: every ranked comp in the scuba bag lane led with size and ours
# carried none, which cost 86 impressions and 0 views over 30 days.
TITLE = "REPLACE-ME"

# Gallery: own-composed PNGs only. Raw supplier frames carry other sellers' branding and get the
# listing into not-as-described territory. Build them with compose_<kit>_images.py first.
GALLERY_FILES = [
    (IMG_DIR / "REPLACE-ME_hero.png", "hero"),
    (IMG_DIR / "REPLACE-ME_value.png", "value"),
]

DESC_HTML = "REPLACE-ME"

# Aspects: names are CATEGORY-SPECIFIC. Do not copy a set from another kit and do not fill one
# because an audit flagged it. GetItem-tally live comps in THIS leaf to confirm the category uses
# the name, then confirm the value is documented somewhere rather than assumed. An invented spec
# claim on this account is worse than a missing aspect.
ASPECTS = {
    "Brand": ["Unbranded"],
}

# Copy guard: the banned phrases for THIS kit, and the honesty line that must survive. Write these
# for the kit in front of you. An empty guard is a decision you are making, not a default.
# Worked example: fishing_tool_kit_apply.py:193 bans "sheath", "lanyard", "rustproof" and every
# padded piece count, because the supplier title claims all of them and the kit has none.
BANNED_PHRASES = []       # e.g. ["padded", "waterproof", "6 piece"]
REQUIRED_PHRASES = []     # e.g. ["4 real tools"]
NEGATED_FORMS = []        # phrases that legitimately appear negated, stripped before scanning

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
        ("SUPPLIER_MAX_DAYS", SUPPLIER_MAX_DAYS),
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


def margin_line(cost):
    """Net for a buyer at the highest US tax (the charter's buyer_tax_ceiling) and for a buyer
    who pays none, from the REGISTRY fee basis. Never hardcode a fee constant here: three
    scripts once carried a hardcoded 0.135 and kept computing margins too generously."""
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

    # THE OWNER'S YES, CHECKED BEFORE ANYTHING GOES LIVE (added 2026-09-24). --commit needs an
    # approved, unused card whose price, title, cost before tax and ad match this build exactly
    # (tickets.py). A changed number matches nothing and stops here. --stage (a draft) needs none.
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
    # upload_local lives in pro_complete_images_apply.py rather than in list.py. That is a wart
    # inherited from the copy-the-instance era, not a design. Import it, do not reimplement it.
    from pro_complete_images_apply import upload_local

    token = L.mint_access_token()

    # STAGE-THEN-COMMIT WITHOUT DUPLICATE WRITES (added 2026-09-24, from remote_organizer_apply.py).
    # --commit runs after --stage, so the item and offer usually exist already. Reuse the staged
    # EPS gallery rather than uploading it twice, and skip any PUT whose body already matches:
    # eBay rejects a no-op offer PUT with a misleading 25002 "Location information not found"
    # (docs/ebay-api.md, 25002 case 3; same pattern as ski_snowboard_travel_kit_apply.py step 4).
    # Before this, the template re-sent the unchanged offer on every --commit after a --stage.
    ok, cur_item = L.api("GET", f"/sell/inventory/v1/inventory_item/{SKU}", token)
    staged = ((cur_item.get("product") or {}).get("imageUrls") or []) if ok else []
    if len(staged) == len(GALLERY_FILES) and "--reupload" not in args:
        gallery = staged
        print(f"GALLERY reusing {len(staged)} staged EPS urls (pass --reupload to replace)")
    else:
        gallery = [upload_local(path, slug, token) for path, slug in GALLERY_FILES]

    # L.api returns (ok, resp), NOT a bare dict. Treating it as a dict makes existing_offer_id
    # always return None and crashes offer creation, which is why these calls read the tuple:
    # 20 live builders in this repo use this form and it is the one that works.
    want_item = build_inventory_item(gallery)
    # Compare QUANTITY, not the whole availability block: the GET adds allocationByFormat, so a
    # whole-block compare never matches (it made the item PUT run on every commit of the
    # organizer). A redundant item PUT is harmless (204), a no-op OFFER PUT is not.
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
            # Before 2026-09-24 the template fell through to the checklist below on a refused
            # publish, printing "LIVE ItemID None" and then "NOT DONE YET ... Do all five".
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

  Then: python verify.py  and  python coverage_audit.py
""")


if __name__ == "__main__":
    main()
