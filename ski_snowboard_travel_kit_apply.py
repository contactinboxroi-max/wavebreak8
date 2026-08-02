#!/usr/bin/env python3
"""ski_snowboard_travel_kit_apply.py - build & list the Ski & Snowboard Travel Bag Kit.

NEW 16th listing, single-SKU (KIT-ski-travel), Path-2 China-dropship. FIRST listing this
store has ever placed in a SNOW lane. DATA-DECIDED after three owner-selected
counter-seasonal lanes were killed on data (travel organizer: 4.91% sell-through commodity;
Q4 gift dive set: 1 seller / 1 unit in the whole Nov-Dec window; ski BOOT bag: great traffic
but the US AliExpress floor is $36-40 so $59.99 nets 10.5%). Pivoted within the ski lane from
BOOT bag to BOARD/SKI bag.

    1 182cm waterproof polyester ski / snowboard carry bag, zippered, carry handles (Black)
    +  2 ski fastener straps that clamp the pair base-to-base (Black)

Category 21229 = Sporting Goods > Snow Sports > Skiing, Snowboarding & Snowshoeing >
Accessories > Bags & Backpacks. RESOLVED 2026-07-30 by running Trading GetItem against 25
LIVE competitor listings: 25 of 25 returned 21229, unanimous. GetCategoryFeatures confirms it
is a real listable leaf with VariationsEnabled=true (category override), so the v2
length x color multi-var idea is viable here later.

  *** GATING IS THE ONE UNRESOLVED RISK. *** 25019 only surfaces on publish and this account
  has never listed in Snow Sports. --stage is account-safe (the offer stays unpublished and
  buyer-invisible), so stage freely. If --commit returns 25019, do NOT fight it: kill the
  lane, end the build, and leave the offer unpublished.

Gallery: 2 composed PNGs (hero + value) EPS-hosted from local files + 3 raw supplier photos
(bag full view + 182cm dims + black strap pair) ALSO EPS-mirrored. Single-SKU rejects a
self-hosted(alicdn)+EPS mix (error 25014) -> EPS ALL 5. NO packageWeightAndSize (FLAT_RATE
free-ship policy -> avoids 25101, and a 0.0 weight would trigger 25709 on every later PUT).

MARGIN: $39.99 sits right on the $39.10 non-branded comp that moved 9 units, under the
$54-55 padded comps and far under the DAKINE brand tier. Net $10.75 / 26.9% @12% promoted;
mature 4% = 34.9%; even the worst cart (straps failing to pool, ~$20.78 landed) holds 21.5%.

HONESTY IS LOAD-BEARING. The bag is an UNPADDED polyester sleeve and 7 of 79 supplier
reviews flag "thin material". The hero image, the value panel and the description all say
"unpadded sleeve" and position it as car transport and storage, NOT airline armour. On an
85.7% rehab account one overclaim-driven return plus a negative costs more than the extra
sales the overclaim wins. Do NOT soften this copy. Do NOT add the word "padded".

SEASONAL: listed 2026-07-30 into a lane whose data window is Nov-Feb. Expect near-zero
traffic until roughly October. This is a park-and-wait bet, not a velocity play. Do not
judge it, reprice it, or end it on August traffic.

SAFE BY DEFAULT:
    python ski_snowboard_travel_kit_apply.py           # dry-run: prints plan + payloads, no network
    python ski_snowboard_travel_kit_apply.py --stage   # EPS-upload + inventory item + DRAFT offer (unpublished), GET-verify
    python ski_snowboard_travel_kit_apply.py --commit  # publish -> LIVE (OWNER runs this)

--stage creates nothing buyer-visible. --commit is the single irreversible step (publish).
OWNER runs --commit after reviewing the staged draft, then enrolls the NEW ItemID in Promoted
Listings General @ 12% (promoted_apply.py "ski-snowboard-travel-kit" --commit) and applies
volume pricing.
"""
import json
import sys
from pathlib import Path

import list as L
from pro_complete_images_apply import upload_local
from eps_upload import upload_one

KIT_PATH = Path(__file__).with_name("product data") / "kits" / "ski_snowboard_travel_kit.json"
IMG_DIR = Path(__file__).with_name("kit images")
HERO = IMG_DIR / "ski_travel_hero.png"
VALUE = IMG_DIR / "ski_travel_value.png"

SKU = "KIT-ski-travel"
QTY = 2  # slow-velocity rehab: low on-hand
PRICE = "39.99"
CATEGORY = "21229"  # Snow Sports > Skiing, Snowboarding & Snowshoeing > Accessories > Bags & Backpacks

# Raw supplier photos, honest to the shipped kit. alicdn host = server-side fetchable by EPS.
#   bag   item 3256810086129447 (OutdoorExplore Store)
#   strap item 3256810386577265 (Stone Fully Managed Store)
RAW_BAG = "https://ae01.alicdn.com/kf/Sbd50df3995e3448a9d0792c43b11085fO.jpg"    # full bag, open, white bg
RAW_DIMS = "https://ae01.alicdn.com/kf/S53b8653a8e8e4a47b74475813fece986I.jpg"   # 182cm / 35cm dimensioned
RAW_STRAP = "https://ae01.alicdn.com/kf/Sd2aafb5254d241f6ae4cf847a3de76822.jpg"  # strap pair (black + blue)

TITLE = "Ski Bag 182cm Snowboard Travel Carry Case Waterproof + 2 Ski Fastener Straps"

DESC_HTML = (
    "<h2>Ski &amp; Snowboard Travel Bag Kit - strap them, bag them, go</h2>"
    "<p>One order, one box: a full-length 182 cm waterproof carry bag plus two ski fastener "
    "straps. Built for the drive to the mountain and the months in the garage between trips. "
    "For the skier or snowboarder who owns the gear already and just needs to move it without "
    "shredding the car interior or paying brand-tier prices for a bag.</p>"
    "<ul>"
    "<li><b>Straight talk first:</b> this is an <b>unpadded waterproof polyester sleeve</b>, "
    "not a padded travel case. It is built for car transport, storage and keeping your gear "
    "covered. We do not recommend it as checked-baggage armour, and we would rather tell you "
    "that here than have you find out at the airport.</li>"
    "<li><b>2 ski fastener straps:</b> clamp your skis base-to-base so the pair stops flopping "
    "apart and the edges stop chewing the topsheets. Adjustable, quick to fit, and they work "
    "just as well on poles or a board.</li>"
    "<li><b>Full 182 cm (71.6 in) length:</b> takes skis and poles together, or a snowboard. "
    "35 cm (17.8 in) wide. Full-length zipper so you load it flat instead of wrestling gear "
    "through a narrow opening.</li>"
    "<li><b>Waterproof shell:</b> snow melts on the drive home. The shell keeps that water off "
    "your seats and trim, and keeps road salt and grit off your bases.</li>"
    "<li><b>Carry handles:</b> webbing handles so you can shoulder it from the car park to the "
    "lift, and hang it up out of the way in the off-season.</li>"
    "</ul>"
    "<p><b>Why the kit:</b> a bag alone still lets your skis rattle around loose inside it. "
    "The straps are the piece most people buy second, after the first scratched topsheet. This "
    "gives you both at one bundle price, instead of hunting two sellers and paying twice for "
    "shipping.</p>"
    "<p><b>Snow-Ready Guarantee:</b> not happy within 30 days? Full refund - we even cover "
    "return shipping. Zero risk.</p>"
    "<p>Fast, tracked shipping. wavebreak8 - outdoor gear that just works.</p>"
)

ASPECTS = {
    "Brand": ["Unbranded"],
    "MPN": ["Does Not Apply"],
    "Type": ["Ski Bag"],
    "Bundle Listing": ["Yes"],
    # SINGLE value only. Publish rejected 2026-07-31 with 25002 "Sport/Activity should
    # contain only one value" when this was ["Skiing", "Snowboarding"]. Cat 21229 caps this
    # aspect at maxValues=1 even though the leaf name covers all three snow sports. Picked
    # Skiing (not Snowboarding) because the bag is 182cm, a SKI length, and the title leads
    # "Ski Bag". Snowboard reach is carried by the title keyword and by Type, which costs
    # nothing. Do NOT re-add a second value here.
    "Sport/Activity": ["Skiing"],
    "Color": ["Black"],
    "Features": ["Waterproof", "Zippered", "Carry Handle", "Foldable"],
    "Material": ["Polyester"],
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
            sys.exit(f"Missing {p}. Run: python compose_ski_travel_images.py")
    if len(TITLE) > 80:
        sys.exit(f"Title {len(TITLE)} > 80: {TITLE!r}")

    kit = json.loads(KIT_PATH.read_text(encoding="utf-8"))
    verdict = (kit.get("score") or {}).get("verdict")
    if verdict != "GREEN":
        print(f"NOTE verdict={verdict} - review margin before publishing.")

    print(f"ENV {L.env_name()}  mode={mode}")
    print(f"SKU    {SKU}   CAT {CATEGORY} (Snow Sports - NEVER LISTED HERE BEFORE, gating unknown)")
    print(f"TITLE  ({len(TITLE)}) {TITLE}")
    print(f"PRICE  ${PRICE}   landed ${kit.get('landedTotalEst')}   qty {QTY}")
    print("IMAGES hero+value (EPS) + 3 raw supplier photos = 5")

    if not (stage or commit):
        print("\n--- DRY-RUN (no network). Payloads below. ---")
        gallery = ["<EPS hero>", "<EPS value>", RAW_BAG, RAW_DIMS, RAW_STRAP]
        print(f"\n[item] PUT /sell/inventory/v1/inventory_item/{SKU}")
        print(json.dumps(build_inventory_item(gallery), indent=2, ensure_ascii=False))
        print("\n[offer] POST /sell/inventory/v1/offer")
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
            print("\nPublish rejected. If the errorId is 25019 the Snow Sports leaf is GATED "
                  "for this account - per the kit plan, KILL the lane rather than fight it. "
                  "The offer stays unpublished and nothing is buyer-visible.")
            sys.exit("Publish rejected - see error above.")
        print(f"\nLIVE. listingId={resp.get('listingId')}  offerId={oid}")
        print("NEXT: add the kit to listings.json + fulfillment.json, update CLAUDE.md Live"
              " listings, run verify.py + coverage_audit.py, enroll the NEW ItemID in Promoted"
              " @ 12% via promoted_apply.py \"ski-snowboard-travel-kit\" --commit, and apply"
              " volume pricing.")
        return

    # ---- STAGE ----
    # 1) EPS-host the 2 local composed PNGs
    hero_eps = upload_local(HERO, "ski-travel-hero", token)
    print(f"  OK hero   -> {hero_eps}")
    value_eps = upload_local(VALUE, "ski-travel-value", token)
    print(f"  OK value  -> {value_eps}")
    # 2) raw supplier photos MUST also be EPS - single-SKU rejects self-hosted+EPS mix (25014)
    bag_eps = upload_one("ski-travel-bag", RAW_BAG, token)
    print(f"  OK bag    -> {bag_eps}")
    dims_eps = upload_one("ski-travel-dims", RAW_DIMS, token)
    print(f"  OK dims   -> {dims_eps}")
    strap_eps = upload_one("ski-travel-strap", RAW_STRAP, token)
    print(f"  OK strap  -> {strap_eps}")
    gallery = [hero_eps, value_eps, bag_eps, dims_eps, strap_eps]

    # 3) inventory item
    ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{SKU}", token,
                  build_inventory_item(gallery))
    if not ok:
        sys.exit("Stopped: inventory item PUT failed.")
    print(f"  OK inventory_item {SKU}")

    # 4) offer (create or update, stays UNPUBLISHED)
    #
    # Re-staging is normal: aspects live on the inventory_item, so any aspect fix means a
    # second --stage run against an offer that already exists and already matches. eBay
    # rejects a no-op offer PUT with a misleading 25002 "Location information not found"
    # even when merchantLocationKey is valid and ENABLED (WB8IL1 confirmed present via
    # GET /sell/inventory/v1/location on 2026-07-31). So: diff first, and only PUT when a
    # field we own actually differs. Skipping the write is strictly safer than sending it.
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
    print("Review, then go LIVE with:  python ski_snowboard_travel_kit_apply.py --commit")


if __name__ == "__main__":
    main()
