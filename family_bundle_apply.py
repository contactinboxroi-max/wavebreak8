#!/usr/bin/env python3
"""family_bundle_apply.py - create the Family Snorkel Bundle as a NEW single-SKU
(no variation) fixed-price listing from product data/kits/family_bundle.json.

v1 = single fixed combo: adult Black Set Mount + kids Blue. One SKU, one offer.

SAFE BY DEFAULT: dry-run prints the exact plan + every payload and writes nothing.

    python family_bundle_apply.py            # dry-run: show plan, no network
    python family_bundle_apply.py --stage    # create DRAFT on eBay (unpublished), NO go-live
    python family_bundle_apply.py --commit    # stage + publish the offer (goes LIVE)

--stage creates the inventory item + offer but does NOT publish - buyers see
nothing until --commit. OWNER runs --commit (rehab account: deliberate, slow).

After --commit, backfill listings.json + fulfillment.json with the printed
ItemID/offerId, then run: python verify.py
"""
import json
import sys
from pathlib import Path

import list as L

KIT_PATH = Path(__file__).with_name("product data") / "kits" / "family_bundle.json"
SKU = "KIT-family-bundle"
QTY = 2  # slow-velocity rehab account: low on-hand

# eBay live-sync PUTs echo these back on GET; strip before re-PUT.
OFFER_READ_ONLY = ("offerId", "sku", "listing", "status")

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
    "<p>Adult set: Black. Kids set: Blue. Fast dispatch. Message us with any "
    "question - we want the whole family diving happy.</p>"
)


def load_kit():
    kit = json.loads(KIT_PATH.read_text(encoding="utf-8"))
    title = kit["title"]
    if len(title) > 80:
        sys.exit(f"Title {len(title)} chars > eBay 80 cap: {title!r}")
    imgs = [u for u in (kit.get("imageUrls") or []) if u.startswith("https://")]
    if not imgs:
        sys.exit("No imageUrls in family_bundle.json - refuse to publish imageless.")
    if (kit.get("score") or {}).get("verdict") != "GREEN":
        print(f"WARN verdict={(kit.get('score') or {}).get('verdict')} (not GREEN).")
    return kit, imgs


def build_inventory_item(kit, imgs):
    # NOTE: no packageWeightAndSize - fulfillment policy is FLAT_RATE free ship
    # ("WB8 Intl Free"); sending weight/dims triggers publish error 25101.
    return {
        "availability": {"shipToLocationAvailability": {"quantity": QTY}},
        "condition": "NEW",
        "product": {
            "title": kit["title"][:80],
            "description": DESC_HTML,
            "aspects": {
                "Brand": ["Unbranded"],
                "MPN": ["Does Not Apply"],
                "Type": ["Snorkel Set"],
                "Bundle Listing": ["Yes"],
                "Sport/Activity": ["Snorkeling"],
                "Suitable For": ["Adults & Kids"],
                "Color": ["Black / Blue"],
                "Country/Region of Manufacture": ["China"],
            },
            "imageUrls": imgs[:24],
        },
    }


def build_offer(kit):
    price = f"{(kit.get('score') or {}).get('plannedPrice'):.2f}"
    return {
        "sku": SKU,
        "marketplaceId": "EBAY_US",
        "format": "FIXED_PRICE",
        "availableQuantity": QTY,
        "categoryId": kit.get("categoryId", "71161"),
        "listingDescription": DESC_HTML,
        "pricingSummary": {"price": {"value": price, "currency": "USD"}},
        "listingPolicies": {
            "fulfillmentPolicyId": L.cfg("EBAY_FULFILLMENT_POLICY_ID", required=True),
            "paymentPolicyId": L.cfg("EBAY_PAYMENT_POLICY_ID", required=True),
            "returnPolicyId": L.cfg("EBAY_RETURN_POLICY_ID", required=True),
        },
        "merchantLocationKey": L.cfg("EBAY_MERCHANT_LOCATION_KEY", required=True),
    }


def existing_offer_id(token):
    ok, resp = L.api("GET", f"/sell/inventory/v1/offer?sku={SKU}", token)
    if ok:
        for off in resp.get("offers", []):
            if off.get("sku") == SKU:
                return off.get("offerId")
    return None


def main():
    args = sys.argv[1:]
    commit = "--commit" in args
    stage = "--stage" in args or commit
    mode = "COMMIT (LIVE)" if commit else ("STAGE (draft, not live)" if stage else "DRY-RUN")

    kit, imgs = load_kit()
    item = build_inventory_item(kit, imgs)
    offer = build_offer(kit)

    print(f"ENV {L.env_name()}  mode={mode}")
    print(f"SKU    {SKU}")
    print(f"TITLE  ({len(kit['title'])}) {kit['title']}")
    print(f"PRICE  ${offer['pricingSummary']['price']['value']}   "
          f"landed ${(kit.get('score') or {}).get('landedCost')}   "
          f"net ${(kit.get('score') or {}).get('profit')}   qty {QTY}")
    print(f"CAT    {offer['categoryId']}   IMAGES {len(item['product']['imageUrls'])}")

    if not stage:
        print("\n--- DRY-RUN (no network). Payloads below. ---")
        print(f"\n[1] PUT /sell/inventory/v1/inventory_item/{SKU}")
        print(json.dumps(item, indent=2, ensure_ascii=False))
        print("\n[2] POST /sell/inventory/v1/offer  (or PUT if offer for SKU already exists)")
        print(json.dumps(offer, indent=2, ensure_ascii=False))
        print("\n[3] POST /sell/inventory/v1/offer/{offerId}/publish")
        print("\nDRY-RUN done. Nothing written. --stage writes the draft (unpublished).")
        return

    token = L.mint_access_token()

    # 1) inventory item
    print("\n[1] create/replace inventory item")
    ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{SKU}", token, item)
    if not ok:
        sys.exit("Stopped: inventory_item failed. GET-verify before retry.")

    # 2) offer: create if new, else PUT-update (keep price/category in sync)
    print("[2] create/update offer")
    oid = existing_offer_id(token)
    if oid:
        ok, _ = L.api("PUT", f"/sell/inventory/v1/offer/{oid}", token, offer)
        print(f"  {'OK' if ok else 'FAIL'} offer update ({oid})")
    else:
        ok, resp = L.api("POST", "/sell/inventory/v1/offer", token, offer)
        oid = resp.get("offerId") if ok else None
        print(f"  {'OK' if ok else 'FAIL'} offer create -> {oid}")
    if not ok:
        sys.exit("Stopped: offer create/update failed.")

    if not commit:
        print(f"\nDRAFT staged on eBay (unpublished). offerId={oid}. Buyers see nothing yet.")
        print("Verify in Seller Hub, then publish with:  python family_bundle_apply.py --commit")
        return

    # 3) publish the single offer (LIVE)
    print(f"[3] publish offer {oid}")
    ok, resp = L.api("POST", f"/sell/inventory/v1/offer/{oid}/publish", token)
    if ok:
        print(f"\nLIVE. listingId={resp.get('listingId')}  offerId={oid}")
        print("NEXT: put listingId(ItemID) + offerId into listings.json (family-bundle) "
              "and fulfillment.json, then run: python verify.py")
    else:
        print("\nPublish rejected - see error above.")


if __name__ == "__main__":
    main()
