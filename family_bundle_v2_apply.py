#!/usr/bin/env python3
"""family_bundle_v2_apply.py - upgrade the Family Snorkel Bundle from a single fixed
combo to a CURATED multi-variation (Adult Color x Kids Color) listing, from
product data/kits/family_bundle_v2.json.

eBay bans duplicate listings, so v2 (a variation GROUP -> new ItemID) REPLACES the
v1 single-SKU listing. To keep downtime tiny, --commit stages the whole group first
(inventory items + group + offers, all unpublished), THEN in one quick sequence ends
the old single offer and publishes the group.

Two variation axes, curated subset (not the full cartesian): only the combos listed
in variations[] exist. aspectsImageVariesBy is omitted -> one shared gallery (the
composed family hero/value + raw photos) across every combo. Category 71161 (supports
multi-variation; 1300 does NOT -> error 25005). NO packageWeightAndSize (FLAT_RATE
free-ship policy -> avoids error 25101).

SAFE BY DEFAULT: dry-run prints the plan + payloads, writes nothing.

    python family_bundle_v2_apply.py            # dry-run
    python family_bundle_v2_apply.py --stage    # write DRAFT group to eBay (unpublished)
    python family_bundle_v2_apply.py --commit    # stage + END v1 + publish v2 (LIVE)

--stage leaves v1 live and buyers see nothing new. Only --commit ends v1 and goes
live. OWNER runs --commit (ends a live listing = irreversible).
"""
import json
import sys
from pathlib import Path

import list as L

# color-neutral bundle description (v1's ended "Adult set: Black. Kids set: Blue",
# wrong for a multi-color variation listing where buyer picks colors from dropdowns).
DESC_HTML = (
    "<h2>Family Snorkel Bundle - one kit for the grown-ups AND the kids</h2>"
    "<p>Everything two snorkelers need in a single bundle. Hit the water together "
    "the day it arrives - no foggy masks, nothing else to buy.</p>"
    "<ul>"
    "<li><b>Adult dive set</b> - tempered-glass diving mask + dry-top snorkel + "
    "GoPro-compatible mount. Wide clear view, comfortable silicone seal, film your "
    "dives hands-free.</li>"
    "<li><b>Kids snorkel set</b> - properly-sized kids mask + dry-top snorkel so "
    "little ones breathe easy and stay comfortable in the water.</li>"
    "</ul>"
    "<p><b>Why the family bundle:</b> buying an adult set and a kids set separately "
    "costs more and ships in two boxes. This is both, at one bundle price, in one "
    "order.</p>"
    "<p><b>Pick your colors above</b> - choose the adult set color and the kids set "
    "color that suit your crew. Fast dispatch. Message us with any question - we want "
    "the whole family diving happy.</p>"
)

KIT_PATH = Path(__file__).with_name("product data") / "kits" / "family_bundle_v2.json"
QTY = 2  # slow-velocity rehab account: low on-hand per combo

# v1 listing to end on --commit
V1_OFFER_ID = "209526661011"
V1_ITEM_ID = "158092018890"

COMMON_ASPECTS = {
    "Brand": ["Unbranded"],
    "MPN": ["Does Not Apply"],
    "Type": ["Snorkel Set"],
    "Bundle Listing": ["Yes"],
    "Sport/Activity": ["Snorkeling"],
    "Suitable For": ["Adults & Kids"],
    "Country/Region of Manufacture": ["China"],
}


def load_kit():
    kit = json.loads(KIT_PATH.read_text(encoding="utf-8"))
    if len(kit["title"]) > 80:
        sys.exit(f"Title {len(kit['title'])} > 80 cap: {kit['title']!r}")
    if not kit.get("sharedGalleryEps"):
        sys.exit("No sharedGalleryEps - refuse to build imageless.")
    if (kit.get("score") or {}).get("verdict") != "GREEN":
        print(f"WARN verdict={(kit.get('score') or {}).get('verdict')} (not GREEN).")
    return kit


def build_inventory_item(kit, v):
    return {
        "availability": {"shipToLocationAvailability": {"quantity": QTY}},
        "condition": "NEW",
        "product": {
            "title": kit["title"][:80],
            "description": DESC_HTML,
            "aspects": {
                **COMMON_ASPECTS,
                "Adult Color": [v["adultColor"]],
                "Kids Color": [v["kidsColor"]],
            },
            "imageUrls": kit["sharedGalleryEps"][:24],
        },
    }


def build_group(kit):
    return {
        "title": kit["title"][:80],
        "description": DESC_HTML,
        "imageUrls": kit["sharedGalleryEps"][:24],
        "variantSKUs": [v["sku"] for v in kit["variations"]],
        "variesBy": {
            # image set NOT varied by color -> one shared gallery for all combos
            "specifications": [
                {"name": "Adult Color", "values": kit["adultColors"]},
                {"name": "Kids Color", "values": kit["kidsColors"]},
            ],
        },
        "aspects": {
            "Brand": ["Unbranded"],
            "Type": ["Snorkel Set"],
            "Suitable For": ["Adults & Kids"],
        },
    }


def build_offer(kit, sku):
    return {
        "sku": sku,
        "marketplaceId": "EBAY_US",
        "format": "FIXED_PRICE",
        "availableQuantity": QTY,
        "categoryId": kit.get("categoryId", "71161"),
        "listingDescription": DESC_HTML,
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


def print_reorder(kit):
    r = kit["reorder"]
    print("\nREORDER MAP (per combo -> order both as ONE Choice cart >$10, free ship):")
    for v in kit["variations"]:
        print(f"  {v['sku']}: adult '{v['adultVariant']}' ({r['adultUrl']})  +  "
              f"kids code {v['kidsCode']} ({v['kidsColor']}) ({r['kidsUrl']})  landed ${v['landed']}")


def main():
    args = sys.argv[1:]
    commit = "--commit" in args
    stage = "--stage" in args or commit
    mode = "COMMIT (LIVE)" if commit else ("STAGE (draft, not live)" if stage else "DRY-RUN")

    kit = load_kit()
    group = build_group(kit)

    print(f"ENV {L.env_name()}  mode={mode}")
    print(f"GROUP  {kit['groupKey']}   CAT {kit['categoryId']}")
    print(f"TITLE  ({len(kit['title'])}) {kit['title']}")
    print(f"PRICE  ${kit['price']}   landed ${kit['landedCost']}   qty/combo {QTY}")
    print(f"COMBOS {len(kit['variations'])}: "
          + ", ".join(f"{v['adultColor']}+{v['kidsColor']}" for v in kit["variations"]))
    print(f"AXES   Adult Color {kit['adultColors']} x Kids Color {kit['kidsColors']}")
    print(f"IMAGES {len(kit['sharedGalleryEps'])} shared (no per-color image vary)")
    print(f"REPLACES v1 single listing ItemID {V1_ITEM_ID} (offer {V1_OFFER_ID} ended on --commit)")

    if not stage:
        print("\n--- DRY-RUN (no network). Payloads below. ---")
        for v in kit["variations"]:
            print(f"\n[item] PUT /sell/inventory/v1/inventory_item/{v['sku']}")
            print(json.dumps(build_inventory_item(kit, v), indent=2, ensure_ascii=False))
        print(f"\n[group] PUT /sell/inventory/v1/inventory_item_group/{kit['groupKey']}")
        print(json.dumps(group, indent=2, ensure_ascii=False))
        print(f"\n[offer] POST /sell/inventory/v1/offer  x{len(kit['variations'])} (one per sku, $"
              f"{kit['price']})")
        print(f"\n[--commit only] POST /sell/inventory/v1/offer/{V1_OFFER_ID}/withdraw  (end v1)")
        print("[--commit only] POST /sell/inventory/v1/offer/publish_by_inventory_item_group")
        print_reorder(kit)
        print("\nDRY-RUN done. Nothing written. --stage writes the draft (unpublished).")
        return

    token = L.mint_access_token()

    # 1) per-combo inventory items
    for v in kit["variations"]:
        ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{v['sku']}", token,
                      build_inventory_item(kit, v))
        print(f"  {'OK' if ok else 'FAIL'} item {v['sku']} ({v['adultColor']}+{v['kidsColor']})")
        if not ok:
            sys.exit("Stopped: inventory item failed. GET-verify before retry.")

    # 2) variation group
    ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item_group/{kit['groupKey']}", token, group)
    if not ok:
        sys.exit("Stopped: group create failed.")
    print(f"  OK group {kit['groupKey']}")

    # 3) one offer per sku (unpublished)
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
        print("\nDRAFT staged (unpublished). v1 still LIVE, buyers see nothing new.")
        print("Verify in Seller Hub, then go live with:  python family_bundle_v2_apply.py --commit")
        return

    # 4) end v1 (withdraw single offer) then publish v2 group - back to back, minimal downtime
    print(f"\n[end v1] POST /sell/inventory/v1/offer/{V1_OFFER_ID}/withdraw")
    ok, _ = L.api("POST", f"/sell/inventory/v1/offer/{V1_OFFER_ID}/withdraw", token)
    print(f"  {'OK v1 ended' if ok else 'WARN v1 withdraw failed (maybe already ended) - continuing'}")

    ok, resp = L.api("POST", "/sell/inventory/v1/offer/publish_by_inventory_item_group",
                     token, {"inventoryItemGroupKey": kit["groupKey"], "marketplaceId": "EBAY_US"})
    if ok:
        print(f"\nLIVE. new listingId={resp.get('listingId')}")
        print("NEXT: backfill listings.json + fulfillment.json with new ItemID + per-sku offerIds,"
              " update REORDER NOTES, mark family_bundle_v2.json listed, run: python verify.py")
        print_reorder(kit)
    else:
        print("\nPublish rejected - see error above. v1 already withdrawn; re-check before retry.")


if __name__ == "__main__":
    main()
