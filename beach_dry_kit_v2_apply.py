#!/usr/bin/env python3
"""beach_dry_kit_v2_apply.py - upgrade the Beach Dry Kit from a single fixed combo
(Blue 6L bag + Black pouch) to a CURATED multi-variation listing: bag Capacity x
Color, from product data/kits/beach_dry_kit_v2.json.

eBay bans duplicate listings, so v2 (a variation GROUP -> new ItemID) REPLACES the
v1 single-SKU listing. --commit stages the whole group first (inventory items +
group + offers, all unpublished), THEN ends the old single offer and publishes the
group back-to-back for minimal downtime.

Two variation axes, curated subset (3 sizes x 3 colors = 9 SKUs, NOT the full 15).
PER-SIZE pricing (6L $21.99 / 12L $23.99 / 24L $25.99) - variation offers may each
carry their own price. Color adds no cost -> same price within a size.

Category 87089 - VariationsEnabled=true confirmed via GetCategoryFeatures 2026-07-21
(1300 does NOT -> error 25005). aspectsImageVariesBy OMITTED -> one shared gallery
reused from the LIVE v1 item (already all EPS -> no error 25014). NO
packageWeightAndSize (FLAT_RATE free-ship policy -> avoids error 25101).

SAFE BY DEFAULT: dry-run prints the plan + payloads, writes nothing.

    python beach_dry_kit_v2_apply.py            # dry-run
    python beach_dry_kit_v2_apply.py --stage    # write DRAFT group to eBay (unpublished), GET-verify
    python beach_dry_kit_v2_apply.py --commit    # stage + END v1 + publish v2 (LIVE)

--stage leaves v1 live and buyers see nothing new. Only --commit ends v1 and goes
live. OWNER runs --commit (ends a live listing = irreversible) + re-enrolls the new
ItemID in Promoted Listings @ 4% (token lacks sell.marketing).
"""
import json
import sys
from pathlib import Path

import list as L

KIT_PATH = Path(__file__).with_name("product data") / "kits" / "beach_dry_kit_v2.json"
QTY = 2  # slow-velocity rehab account: low on-hand per combo

# v1 listing to end on --commit (single-SKU Beach Dry Kit)
V1_OFFER_ID = "210886499011"
V1_ITEM_ID = "158098978138"
V1_SKU = "KIT-beach-dry-kit"

# color-neutral: buyer picks Size + Color above, so the copy names neither.
DESC_HTML = (
    "<h2>Beach Dry Kit - keep your phone, keys & wallet dry at the water</h2>"
    "<p>Two waterproof essentials in one bundle. Hit the beach, kayak, pool or "
    "boat the day it arrives - your valuables stay dry, and the phone pouch "
    "floats if it goes overboard.</p>"
    "<ul>"
    "<li><b>Roll-top dry bag</b> - fold-and-clip roll-top seal keeps water out. "
    "Adjustable shoulder strap. <b>Pick your size above</b> - 6L (phone, keys, "
    "wallet), 12L (add a towel & shirt), or 24L (a full day's kit).</li>"
    "<li><b>Floating waterproof phone pouch</b> - clear touch-through window, "
    "full waterproof seal, and it <b>floats</b> so a dropped phone won't sink. "
    "Neck strap included.</li>"
    "</ul>"
    "<p><b>Why the kit:</b> a dry bag keeps the bulk of your gear dry; the "
    "floating pouch protects the one thing you can't replace - your phone - and "
    "keeps it reachable. Buying both separately costs more and ships in two "
    "boxes. This is both, one bundle price, one order.</p>"
    "<p><b>Stay-Dry Guarantee:</b> not happy within 30 days? Full refund - we "
    "even cover return shipping. Pick your size & color above. Fast dispatch.</p>"
)

COMMON_ASPECTS = {
    "Brand": ["Unbranded"],
    "MPN": ["Does Not Apply"],
    "Type": ["Dry Bag"],
    "Bundle Listing": ["Yes"],
    "Sport/Activity": ["Kayaking", "Swimming", "Beach"],
    "Features": ["Waterproof", "Floating", "Roll-Top"],
    "Country/Region of Manufacture": ["China"],
}


def load_kit():
    kit = json.loads(KIT_PATH.read_text(encoding="utf-8"))
    if len(kit["title"]) > 80:
        sys.exit(f"Title {len(kit['title'])} > 80 cap: {kit['title']!r}")
    if (kit.get("score") or {}).get("verdict") != "GREEN":
        print(f"WARN verdict={(kit.get('score') or {}).get('verdict')} (not GREEN).")
    return kit


def fetch_v1_gallery(token):
    """Reuse the LIVE v1 item's EPS gallery as the shared v2 gallery."""
    ok, it = L.api("GET", f"/sell/inventory/v1/inventory_item/{V1_SKU}", token)
    if not ok:
        sys.exit(f"Stopped: could not GET v1 item {V1_SKU} for gallery reuse.")
    imgs = (it.get("product") or {}).get("imageUrls") or []
    if not imgs:
        sys.exit(f"Stopped: v1 item {V1_SKU} has no imageUrls - refuse to build imageless.")
    return imgs[:24]


def build_inventory_item(kit, v, gallery):
    return {
        "availability": {"shipToLocationAvailability": {"quantity": QTY}},
        "condition": "NEW",
        "product": {
            "title": kit["title"][:80],
            "description": DESC_HTML,
            "aspects": {
                **COMMON_ASPECTS,
                "Capacity": [v["capacity"]],
                "Color": [v["color"]],
            },
            "imageUrls": gallery,
        },
    }


def build_group(kit, gallery):
    return {
        "title": kit["title"][:80],
        "description": DESC_HTML,
        "imageUrls": gallery,
        "variantSKUs": [v["sku"] for v in kit["variations"]],
        "variesBy": {
            # image set NOT varied -> one shared gallery for all combos
            "specifications": [
                {"name": "Capacity", "values": kit["capacities"]},
                {"name": "Color", "values": kit["colors"]},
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
    print("\nREORDER MAP (per sale -> bag + Black pouch as ONE Choice cart):")
    for v in kit["variations"]:
        print(f"  {v['sku']}: bag '{v['color']} {v['capacity']}' (code {v['bagCode']}) "
              f"+ Black pouch  ${v['price']}  landed ${v['landed']}")
    print(f"  bag: {r['bagUrl']}   pouch: {r['pouchUrl']}")


def main():
    args = sys.argv[1:]
    commit = "--commit" in args
    stage = "--stage" in args or commit
    mode = "COMMIT (LIVE)" if commit else ("STAGE (draft, not live)" if stage else "DRY-RUN")

    kit = load_kit()

    print(f"ENV {L.env_name()}  mode={mode}")
    print(f"GROUP  {kit['groupKey']}   CAT {kit['categoryId']}")
    print(f"TITLE  ({len(kit['title'])}) {kit['title']}")
    print(f"SKUS   {len(kit['variations'])} = {kit['capacities']} x {kit['colors']}")
    print(f"PRICE  by size {kit['priceBySize']}  qty/combo {QTY}")
    print(f"REPLACES v1 single listing ItemID {V1_ITEM_ID} (offer {V1_OFFER_ID} ended on --commit)")

    if not stage:
        print("\n--- DRY-RUN (no network). Payloads below. ---")
        gallery = ["<reused from LIVE v1 item KIT-beach-dry-kit imageUrls at stage time>"]
        for v in kit["variations"]:
            print(f"\n[item] PUT /sell/inventory/v1/inventory_item/{v['sku']}  "
                  f"({v['color']} {v['capacity']} @ ${v['price']})")
            print(json.dumps(build_inventory_item(kit, v, gallery), indent=2, ensure_ascii=False))
        print(f"\n[group] PUT /sell/inventory/v1/inventory_item_group/{kit['groupKey']}")
        print(json.dumps(build_group(kit, gallery), indent=2, ensure_ascii=False))
        print(f"\n[offer] POST /sell/inventory/v1/offer  x{len(kit['variations'])} "
              f"(one per sku, per-size price)")
        print(f"\n[--commit only] POST /sell/inventory/v1/offer/{V1_OFFER_ID}/withdraw  (end v1)")
        print("[--commit only] POST /sell/inventory/v1/offer/publish_by_inventory_item_group")
        print_reorder(kit)
        print("\nDRY-RUN done. Nothing written. --stage writes the draft (unpublished).")
        return

    token = L.mint_access_token()
    gallery = fetch_v1_gallery(token)
    print(f"  gallery reused from v1: {len(gallery)} EPS images")

    # 1) per-combo inventory items
    for v in kit["variations"]:
        ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{v['sku']}", token,
                      build_inventory_item(kit, v, gallery))
        print(f"  {'OK' if ok else 'FAIL'} item {v['sku']} ({v['color']} {v['capacity']})")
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
            print(f"  {'OK' if ok else 'FAIL'} offer {v['sku']} -> {resp.get('offerId') if ok else ''} ${v['price']}")
        if not ok:
            sys.exit("Stopped: offer create/update failed.")

    # 3b) GET-verify staged group + a sample offer price
    ok, grp = L.api("GET", f"/sell/inventory/v1/inventory_item_group/{kit['groupKey']}", token)
    print("\nVERIFY (staged, unpublished):")
    print(f"  group variantSKUs: {len(grp.get('variantSKUs', [])) if ok else 'GET FAIL'}")
    for v in kit["variations"][:1] + kit["variations"][-1:]:
        oid = existing_offer_id(v["sku"], token)
        ok2, off = L.api("GET", f"/sell/inventory/v1/offer/{oid}", token) if oid else (False, {})
        pv = off.get("pricingSummary", {}).get("price", {}).get("value") if ok2 else "?"
        print(f"  {v['sku']}: price {pv} (expected {v['price']})  status {off.get('status') if ok2 else '?'}")

    if not commit:
        print("\nDRAFT staged (unpublished). v1 still LIVE, buyers see nothing new.")
        print("Review in Seller Hub, then go live with:  python beach_dry_kit_v2_apply.py --commit")
        return

    # 4) end v1 then publish v2 group - back to back, minimal downtime
    print(f"\n[end v1] POST /sell/inventory/v1/offer/{V1_OFFER_ID}/withdraw")
    ok, _ = L.api("POST", f"/sell/inventory/v1/offer/{V1_OFFER_ID}/withdraw", token)
    print(f"  {'OK v1 ended' if ok else 'WARN v1 withdraw failed (maybe already ended) - continuing'}")

    ok, resp = L.api("POST", "/sell/inventory/v1/offer/publish_by_inventory_item_group",
                     token, {"inventoryItemGroupKey": kit["groupKey"], "marketplaceId": "EBAY_US"})
    if ok:
        print(f"\nLIVE. new listingId={resp.get('listingId')}")
        print("NEXT: backfill listings.json (new ItemID + per-sku offerIds/tiers) + fulfillment.json"
              " (per-variant bag color+size picks), mark beach_dry_kit_v2.json listed, run verify.py.")
        print("REMIND OWNER: enroll the NEW ItemID in Promoted Listings General @ 4% (token lacks sell.marketing).")
        print_reorder(kit)
    else:
        print("\nPublish rejected - see error above. v1 already withdrawn; re-check before retry.")


if __name__ == "__main__":
    main()
