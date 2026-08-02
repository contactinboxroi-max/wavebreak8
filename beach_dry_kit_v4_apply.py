#!/usr/bin/env python3
"""beach_dry_kit_v4_apply.py - replace the live single-SKU Beach Dry Set v3 with a
SIZE-variation Beach Dry Set v4, from product data/kits/beach_dry_kit_v4.json.

WHY v4 EXISTS (two reasons, one strategic and one forced):
  STRATEGIC - v3 is the worst-performing kit of its age cohort (7 impressions / 0 views
  at 10 days). It is not a conversion problem, it is an invisibility problem, so v4 buys
  impression surface by going multi-variation on SIZE. Buyers type '20L dry bag'; they do
  not type 'blue dry bag'. Size is the axis that earns reach, which is why this is
  SIZE-ONLY (3 SKUs) and not the size x color 15-SKU build the v3 file floated. Color is
  the v5 idea.
  FORCED - the v3 BOM broke under the seller. Re-read live 2026-08-02: the floating pouch
  (3256811467458989) is DEAD under US ship-to, and the Pink card pouch (3256811824788746)
  lost Pink and doubled to $7.12. v4 swaps in the floating pouch already proven across 5
  other kits ($2.06) and a PVC waist pack ($2.86). Both are CHEAPER than the parts they
  replace, which is why v4's 12L tier beats v3 on margin at a dollar LOWER price.

eBay bans duplicate listings, so v4 (a variation GROUP -> new ItemID) REPLACES v3.
--commit stages the whole group first (inventory items + group + offers, all unpublished),
THEN withdraws the v3 offer and publishes the group back-to-back for minimal downtime.

PER-SIZE pricing ($23.99 / $26.99 / $29.99). Note the landed costs are NOT monotonic:
24L lands CHEAPER than 12L ($10.88 vs $12.05) because the bigger bag is what tips the
Choice cart over the $10 US free-ship threshold. See the kit JSON _landedNote.

Category 87089 - VARIATIONS CONFIRMED 2026-08-02 by _probe_87089_vars.py (GetCategoryFeatures
is Akamai-blocked on this account, so 30 live comps were tallied via GetItem: 28 in-category,
21 carrying <Variations>). No 25005 risk.

GALLERY: v2 could reuse v1's EPS gallery because only the axes changed. v4 CANNOT reuse v3's,
because layer 3 physically changed from a pink card pouch to a black PVC waist pack and every
v3 image showing the pink pouch is now a "not as described" liability. So this script
EPS-hosts a fresh set: 3 composed panels (local PNGs) + 3 raw component photos. ALL on EPS,
because a self-hosted(alicdn) + EPS mix is rejected at publish with error 25014.
aspectsImageVariesBy OMITTED -> one shared gallery across all 3 sizes. NO
packageWeightAndSize (FLAT_RATE free-ship policy -> avoids 25101).

SAFE BY DEFAULT: dry-run prints the plan + payloads, writes nothing.

    python beach_dry_kit_v4_apply.py            # dry-run
    python beach_dry_kit_v4_apply.py --stage    # EPS-upload + write DRAFT group (unpublished), GET-verify
    python beach_dry_kit_v4_apply.py --commit   # stage + END v3 + publish v4 (LIVE)

--stage leaves v3 live and buyers see nothing new. Only --commit ends v3 and goes live.
OWNER runs --commit: ending a live listing is IRREVERSIBLE.
"""
import json
import sys
from pathlib import Path

import list as L
from pro_complete_images_apply import upload_local
from eps_upload import upload_one

KIT_PATH = Path(__file__).with_name("product data") / "kits" / "beach_dry_kit_v4.json"
IMG_DIR = Path(__file__).with_name("kit images")
QTY = 2  # slow-velocity rehab account: low on-hand per size

# composed panels (run compose_beach_v4_images.py first)
HERO = IMG_DIR / "beach4_hero.png"
WORKFLOW = IMG_DIR / "beach4_workflow.png"
SIZES = IMG_DIR / "beach4_sizes.png"
# raw waist-pack photo: newly sourced part, downloaded + visually verified 2026-08-02
RAW_WAIST_LOCAL = IMG_DIR / "_src_beach4" / "waistpack_black.jpg"

# raw supplier photos on alicdn hosts = server-side fetchable by EPS
RAW_BAG = "https://ae-pic-a1.aliexpress-media.com/kf/S6cfe03f3bc2441139d0ac85f20fb9cf9Y.jpg"
RAW_POUCH = "https://ae-pic-a1.aliexpress-media.com/kf/Scc40d36ff3e4469fa0e3c097d568e162y.jpg"

# v3 listing to end on --commit (single-SKU Beach Dry Set v3)
V3_OFFER_ID = "212826159011"
V3_ITEM_ID = "158106701694"
V3_SKU = "KIT-beach3-set"

# size-neutral copy: the buyer picks Capacity above, so the prose names no single size.
DESC_HTML = (
    "<h2>Beach Dry Set - everything you bring to the water stays dry, shore to swim</h2>"
    "<p>Three waterproof layers in one bundle, sized to your day. A dry bag for the bulk, "
    "a floating pouch for your phone, and a waist pack so your keys, cash and cards stay "
    "dry <b>on you</b> while you are in the water.</p>"
    "<ul>"
    "<li><b>PICK YOUR SIZE ABOVE</b> - 6L (phone, wallet, keys, a spare shirt), 12L (add a "
    "beach towel, sunscreen and a day's kit), or 24L (towels and clothes for two). The "
    "phone pouch and the waist pack are included with every size.</li>"
    "<li><b>LAYER 1 - ROLL-TOP DRY BAG:</b> fold-and-clip roll-top seal with an adjustable "
    "shoulder strap. Keeps the bulk dry on the sand, in the kayak or in the bottom of the "
    "boat.</li>"
    "<li><b>LAYER 2 - FLOATING PHONE POUCH:</b> clear touch-through window, full waterproof "
    "seal, and it <b>floats</b>, so a dropped phone will not sink. Neck strap keeps it "
    "reachable.</li>"
    "<li><b>LAYER 3 - WATERPROOF WAIST PACK:</b> clear front window, adjustable webbing belt, "
    "twin side-release buckles. Hotel keycard, cash, bank cards and keys ride on your waist "
    "and stay dry while you swim. This is the piece nobody remembers to pack.</li>"
    "</ul>"
    "<p><b>Why the set:</b> a plain dry bag only solves half the problem. Your phone and your "
    "cash still need protecting, in different ways. This solves all three at one bundle price, "
    "instead of hunting three sellers and paying three shipments.</p>"
    "<p><b>Stay-Dry Guarantee:</b> not happy within 30 days? Full refund, and we cover return "
    "shipping. Zero risk.</p>"
    "<p>Fast, tracked shipping. wavebreak8 - beach &amp; water gear that just works.</p>"
)

# Aspects copied from the v3 apply script, which PUBLISHED CLEAN in 87089. The 3-value
# Sport/Activity is proven in this leaf (cat 21229 caps that aspect at 1 value and 25002s,
# 87089 does not). Color stays Blue: the bag is Blue at every size, colour is not an axis.
COMMON_ASPECTS = {
    "Brand": ["Unbranded"],
    "MPN": ["Does Not Apply"],
    "Type": ["Dry Bag"],
    "Bundle Listing": ["Yes"],
    "Sport/Activity": ["Kayaking", "Swimming", "Beach"],
    "Color": ["Blue"],
    "Features": ["Waterproof", "Floating", "Roll-Top"],
    "Country/Region of Manufacture": ["China"],
}


def load_kit():
    kit = json.loads(KIT_PATH.read_text(encoding="utf-8"))
    if len(kit["title"]) > 80:
        sys.exit(f"Title {len(kit['title'])} > 80 cap: {kit['title']!r}")
    if (kit.get("score") or {}).get("verdict") != "GREEN":
        print(f"WARN verdict={(kit.get('score') or {}).get('verdict')} (not GREEN).")
    sizes = kit["sizes"]
    if [v["size"] for v in kit["variations"]] != sizes:
        sys.exit("Stopped: variations do not match the declared sizes list.")
    return kit


def check_images():
    for p in (HERO, WORKFLOW, SIZES):
        if not p.exists():
            sys.exit(f"Missing {p.name}. Run: python compose_beach_v4_images.py")
    if not RAW_WAIST_LOCAL.exists():
        sys.exit(f"Missing {RAW_WAIST_LOCAL}. Re-download the waist-pack supplier photo.")


def build_gallery(token):
    """EPS-host everything. Mixing alicdn + EPS URLs is rejected with 25014."""
    hero = upload_local(HERO, "beach4-hero", token)
    print(f"  OK hero     -> {hero}")
    flow = upload_local(WORKFLOW, "beach4-workflow", token)
    print(f"  OK workflow -> {flow}")
    szs = upload_local(SIZES, "beach4-sizes", token)
    print(f"  OK sizes    -> {szs}")
    waist = upload_local(RAW_WAIST_LOCAL, "beach4-waistpack", token)
    print(f"  OK waist    -> {waist}")
    bag = upload_one("beach4-bag", RAW_BAG, token)
    print(f"  OK bag      -> {bag}")
    pouch = upload_one("beach4-pouch", RAW_POUCH, token)
    print(f"  OK pouch    -> {pouch}")
    return [hero, flow, szs, bag, pouch, waist]


def build_inventory_item(kit, v, gallery):
    return {
        "availability": {"shipToLocationAvailability": {"quantity": QTY}},
        "condition": "NEW",
        "product": {
            "title": kit["title"][:80],
            "description": DESC_HTML,
            "aspects": {**COMMON_ASPECTS, "Capacity": [v["size"]]},
            "imageUrls": gallery[:24],
        },
    }


def build_group(kit, gallery):
    return {
        "title": kit["title"][:80],
        "description": DESC_HTML,
        "imageUrls": gallery[:24],
        "variantSKUs": [v["sku"] for v in kit["variations"]],
        "variesBy": {
            # image set NOT varied -> one shared gallery for all sizes (no 25014 surface)
            "specifications": [
                {"name": "Capacity", "values": kit["sizes"]},
            ],
        },
        "aspects": {
            "Brand": ["Unbranded"],
            "Type": ["Dry Bag"],
            "Features": ["Waterproof", "Floating", "Roll-Top"],
        },
    }


def build_offer(kit, v):
    return {
        "sku": v["sku"],
        "marketplaceId": "EBAY_US",
        "format": "FIXED_PRICE",
        "availableQuantity": QTY,
        "categoryId": kit.get("categoryId", "87089"),
        "listingDescription": DESC_HTML,
        "pricingSummary": {"price": {"value": v["price"], "currency": "USD"}},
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


def print_reorder(kit):
    r = kit["reorder"]
    s = kit["score"]["perSize"]
    print("\nREORDER MAP (per sale -> ONE Choice cart, ship-to = buyer address, US context):")
    for v in kit["variations"]:
        m = s[v["size"]]
        print(f"  {v['sku']}: bag Blue (code {v['bagCode']}) {v['bagSize']} + Black pouch "
              f"+ Black waist pack   ${v['price']}  landed ${v['landed']}  "
              f"net ${m['profit']:.2f} / {m['margin']*100:.1f}%")
    print(f"  bag:   {r['bagUrl']}")
    print(f"  pouch: {r['pouchUrl']}")
    print(f"  waist: {r['waistPackUrl']}")
    print("  6L and 12L carts do NOT clear $10 -> ~$1.99 flat ship. 24L clears -> FREE.")
    print("  STOP AT CART. Owner pays.")


def main():
    args = sys.argv[1:]
    commit = "--commit" in args
    stage = "--stage" in args or commit
    mode = "COMMIT (LIVE)" if commit else ("STAGE (draft, not live)" if stage else "DRY-RUN")

    kit = load_kit()
    check_images()

    print(f"ENV {L.env_name()}  mode={mode}")
    print(f"GROUP  {kit['groupKey']}   CAT {kit['categoryId']}")
    print(f"TITLE  ({len(kit['title'])}) {kit['title']}")
    print(f"SKUS   {len(kit['variations'])} = Capacity {kit['sizes']} (SIZE-ONLY, color is v5)")
    print(f"PRICE  by size {kit['priceBySize']}   landed {kit['landedBySize']}   qty/size {QTY}")
    print(f"IMAGES 3 composed panels + 3 raw component photos = 6, ALL EPS")
    print(f"REPLACES v3 single listing ItemID {V3_ITEM_ID} (offer {V3_OFFER_ID} ended on --commit)")

    if not stage:
        print("\n--- DRY-RUN (no network). Payloads below. ---")
        gallery = ["<EPS hero>", "<EPS workflow>", "<EPS sizes>",
                   "<EPS bag>", "<EPS pouch>", "<EPS waistpack>"]
        for v in kit["variations"]:
            print(f"\n[item] PUT /sell/inventory/v1/inventory_item/{v['sku']}  "
                  f"({v['size']} @ ${v['price']})")
            print(json.dumps(build_inventory_item(kit, v, gallery), indent=2, ensure_ascii=False))
        print(f"\n[group] PUT /sell/inventory/v1/inventory_item_group/{kit['groupKey']}")
        print(json.dumps(build_group(kit, gallery), indent=2, ensure_ascii=False))
        print(f"\n[offer] POST /sell/inventory/v1/offer  x{len(kit['variations'])} "
              f"(one per sku, per-size price)")
        print(f"\n[--commit only] POST /sell/inventory/v1/offer/{V3_OFFER_ID}/withdraw  (end v3)")
        print("[--commit only] POST /sell/inventory/v1/offer/publish_by_inventory_item_group")
        print_reorder(kit)
        print("\nDRY-RUN done. Nothing written. --stage writes the draft (unpublished).")
        return

    token = L.mint_access_token()

    # 0) EPS-host the gallery
    print("\nEPS upload:")
    gallery = build_gallery(token)

    # 1) per-size inventory items
    for v in kit["variations"]:
        ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{v['sku']}", token,
                      build_inventory_item(kit, v, gallery))
        print(f"  {'OK' if ok else 'FAIL'} item {v['sku']} ({v['size']})")
        if not ok:
            sys.exit("Stopped: inventory item failed. GET-verify before retry.")

    # 2) variation group
    ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item_group/{kit['groupKey']}", token,
                  build_group(kit, gallery))
    if not ok:
        sys.exit("Stopped: group create failed.")
    print(f"  OK group {kit['groupKey']}")

    # 3) one offer per sku (unpublished), per-size price
    for v in kit["variations"]:
        oid = existing_offer_id(v["sku"], token)
        if oid:
            ok, _ = L.api("PUT", f"/sell/inventory/v1/offer/{oid}", token, build_offer(kit, v))
            print(f"  {'OK' if ok else 'FAIL'} offer {v['sku']} update ({oid}) ${v['price']}")
        else:
            ok, resp = L.api("POST", "/sell/inventory/v1/offer", token, build_offer(kit, v))
            print(f"  {'OK' if ok else 'FAIL'} offer {v['sku']} -> "
                  f"{resp.get('offerId') if ok else ''} ${v['price']}")
        if not ok:
            sys.exit("Stopped: offer create/update failed.")

    # 3b) GET-verify staged group + every offer price (only 3, cheap to check all)
    ok, grp = L.api("GET", f"/sell/inventory/v1/inventory_item_group/{kit['groupKey']}", token)
    print("\nVERIFY (staged, unpublished):")
    print(f"  group variantSKUs: {len(grp.get('variantSKUs', [])) if ok else 'GET FAIL'} "
          f"(expected {len(kit['variations'])})")
    print(f"  group images: {len(grp.get('imageUrls', [])) if ok else '?'} (expected 6)")
    for v in kit["variations"]:
        oid = existing_offer_id(v["sku"], token)
        ok2, off = L.api("GET", f"/sell/inventory/v1/offer/{oid}", token) if oid else (False, {})
        pv = off.get("pricingSummary", {}).get("price", {}).get("value") if ok2 else "?"
        flag = "OK" if str(pv) == str(v["price"]) else "MISMATCH"
        print(f"  {v['sku']}: price {pv} (expected {v['price']}) {flag}  "
              f"status {off.get('status') if ok2 else '?'}")

    if not commit:
        print("\nDRAFT staged (unpublished). v3 still LIVE, buyers see nothing new.")
        print("Review in Seller Hub, then go live with:  python beach_dry_kit_v4_apply.py --commit")
        return

    # 4) end v3 then publish v4 group - back to back, minimal downtime
    print(f"\n[end v3] POST /sell/inventory/v1/offer/{V3_OFFER_ID}/withdraw")
    ok, _ = L.api("POST", f"/sell/inventory/v1/offer/{V3_OFFER_ID}/withdraw", token)
    print(f"  {'OK v3 ended' if ok else 'WARN v3 withdraw failed (maybe already ended) - continuing'}")

    ok, resp = L.api("POST", "/sell/inventory/v1/offer/publish_by_inventory_item_group",
                     token, {"inventoryItemGroupKey": kit["groupKey"], "marketplaceId": "EBAY_US"})
    if ok:
        print(f"\nLIVE. new listingId={resp.get('listingId')}")
        print("\nPOST-PUBLISH REGISTRY PASS (none of this is automatic):")
        print("  1. promoted_apply.py \"beach-dry-set-v4\" --commit  (12%), and unpromote.py the v3 ad")
        print("  2. volume_pricing_apply.py: APPEND the new ItemID to the HARDCODED LISTING_IDS")
        print("     list and REMOVE 158106701694, then --commit. That list does NOT read")
        print("     listings.json, so an un-appended kit is invisible and the script will")
        print("     falsely report full coverage.")
        print("  3. listings.json (new ItemID + per-sku offerIds/prices/landed), fulfillment.json")
        print("     (replace the BOM-BROKEN v3 Beach block wholesale), CLAUDE.md Live listings")
        print("  4. mark beach_dry_kit_v4.json listed:true, then verify.py + coverage_audit.py")
        print_reorder(kit)
    else:
        print("\nPublish rejected - see error above. v3 already withdrawn; re-check before retry.")


if __name__ == "__main__":
    main()
