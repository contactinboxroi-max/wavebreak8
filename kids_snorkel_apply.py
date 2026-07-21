#!/usr/bin/env python3
"""kids_snorkel_apply.py - create the Kids Snorkel Set as a 4-color variation
listing from product data/kits/kids_snorkel_kit.json.

SAFE BY DEFAULT: dry-run prints the exact plan + every payload and writes nothing.

    python kids_snorkel_apply.py            # dry-run: show plan, no network
    python kids_snorkel_apply.py --stage    # write DRAFT to eBay (unpublished), NO go-live
    python kids_snorkel_apply.py --commit    # stage + publish the group (goes LIVE)

--stage creates the per-color inventory items + the variation group + one offer
per SKU, but does NOT publish. Nothing is live/visible to buyers until --commit.
Owner runs --commit.
"""
import json
import sys
from pathlib import Path

import list as L

KIT_PATH = Path(__file__).with_name("product data") / "kits" / "kids_snorkel_kit.json"
QTY = 3  # slow-velocity account: keep on-hand qty low per color

# eBay live-sync PUTs echo these back on GET; strip before re-PUT.
OFFER_READ_ONLY = ("offerId", "sku", "listing", "status")


def load_kit():
    kit = json.loads(KIT_PATH.read_text(encoding="utf-8"))
    title = kit["title"]
    if len(title) > 80:
        sys.exit(f"Title {len(title)} chars > eBay 80 cap: {title!r}")
    return kit


def build_inventory_item(kit, var):
    item = {
        "availability": {"shipToLocationAvailability": {"quantity": QTY}},
        "condition": "NEW",
        "product": {
            "title": kit["title"][:80],
            "description": kit["description_html"],
            "aspects": {
                "Brand": ["Unbranded"],
                "MPN": ["Does Not Apply"],
                "Type": ["Snorkel Set"],
                "Color": [var["color"]],
                "Age Level": ["Kids"],
                "Country/Region of Manufacture": ["China"],
            },
            # Prefer eBay-hosted (EPS) image once uploaded, to avoid error 25014
            # (mixing self-hosted alicdn + EPS) at publish.
            "imageUrls": [var.get("epsImageUrl") or var["imageUrl"]],
        },
    }
    if kit.get("packaging"):
        item["packageWeightAndSize"] = kit["packaging"]
    return item


def build_group(kit):
    colors = [v["color"] for v in kit["variations"]]
    return {
        "title": kit["title"][:80],
        "description": kit["description_html"],
        "imageUrls": kit.get("epsGroupImageUrls") or kit["groupImageUrls"],
        "variantSKUs": [v["sku"] for v in kit["variations"]],
        "variesBy": {
            "aspectsImageVariesBy": ["Color"],
            "specifications": [{"name": "Color", "values": colors}],
        },
        "aspects": {
            "Brand": ["Unbranded"],
            "Type": ["Snorkel Set"],
            "Age Level": ["Kids"],
        },
    }


def build_offer(kit, sku):
    return {
        "sku": sku,
        "marketplaceId": "EBAY_US",
        "format": "FIXED_PRICE",
        "availableQuantity": QTY,
        "categoryId": kit.get("categoryId", L.cfg("EBAY_CATEGORY_ID", default="1300")),
        "listingDescription": kit["description_html"],
        "pricingSummary": {"price": {"value": kit["price"], "currency": "USD"}},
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
    stage = "--stage" in args or commit
    mode = "COMMIT (LIVE)" if commit else ("STAGE (draft, not live)" if stage else "DRY-RUN")

    kit = load_kit()
    group = build_group(kit)

    print(f"ENV {L.env_name()}  mode={mode}")
    print(f"GROUP  {kit['groupKey']}")
    print(f"TITLE  ({len(kit['title'])}) {kit['title']}")
    print(f"PRICE  ${kit['price']}   landed ${kit['landedCost']}   qty/color {QTY}")
    print(f"COLORS {[v['color'] for v in kit['variations']]}  (from codes "
          f"{[v['sourceColorCode'] for v in kit['variations']]})")

    if not stage:
        print("\n--- DRY-RUN (no network). Payloads below. ---")
        for v in kit["variations"]:
            print(f"\n[item] PUT /sell/inventory/v1/inventory_item/{v['sku']}")
            print(json.dumps(build_inventory_item(kit, v), indent=2, ensure_ascii=False))
        print(f"\n[group] PUT /sell/inventory/v1/inventory_item_group/{kit['groupKey']}")
        print(json.dumps(group, indent=2, ensure_ascii=False))
        for v in kit["variations"]:
            print(f"\n[offer] POST /sell/inventory/v1/offer  (sku {v['sku']})")
            print(json.dumps(build_offer(kit, v["sku"]), indent=2, ensure_ascii=False))
        print("\nDRY-RUN done. Nothing written. --stage writes the draft (unpublished).")
        return

    token = L.mint_access_token()

    # 1) per-color inventory items
    for v in kit["variations"]:
        ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{v['sku']}", token,
                      build_inventory_item(kit, v))
        print(f"  {'OK' if ok else 'FAIL'} item {v['sku']} ({v['color']})")
        if not ok:
            sys.exit("Stopped: inventory item failed. GET-verify before retry.")

    # 2) variation group
    ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item_group/{kit['groupKey']}",
                  token, group)
    if not ok:
        sys.exit("Stopped: group create failed.")
    print(f"  OK group {kit['groupKey']}")

    # 3) one offer per sku. Create if new, else PUT-update (keeps price/category
    #    in sync with the kit JSON). NOT published here.
    for v in kit["variations"]:
        oid = existing_offer_id(v["sku"], token)
        if oid:
            ok, _ = L.api("PUT", f"/sell/inventory/v1/offer/{oid}", token, build_offer(kit, v["sku"]))
            print(f"  {'OK' if ok else 'FAIL'} offer {v['sku']} update ({oid})")
        else:
            ok, resp = L.api("POST", "/sell/inventory/v1/offer", token, build_offer(kit, v["sku"]))
            print(f"  {'OK' if ok else 'FAIL'} offer {v['sku']} -> {resp.get('offerId') if ok else ''}")
        if not ok:
            sys.exit("Stopped: offer create/update failed.")

    if not commit:
        print("\nDRAFT staged on eBay (unpublished). Buyers see nothing yet.")
        print("Verify in Seller Hub, then publish with:  python kids_snorkel_apply.py --commit")
        return

    # 4) publish the whole variation group (LIVE)
    ok, resp = L.api("POST", "/sell/inventory/v1/offer/publish_by_inventory_item_group",
                     token, {"inventoryItemGroupKey": kit["groupKey"], "marketplaceId": "EBAY_US"})
    if ok:
        print(f"\nLIVE. listingId={resp.get('listingId')}")
    else:
        print("\nPublish rejected - see error above.")


if __name__ == "__main__":
    main()
