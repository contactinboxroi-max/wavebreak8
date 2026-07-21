#!/usr/bin/env python3
"""beach_guarantee_apply.py - add Stay-Dry Guarantee to the Beach Dry Kit
(single-SKU bundle, ItemID 158098978138, SKU KIT-beach-dry-kit, offer 210886499011).

DEPTH work (Hormozi risk-reversal). Single-SKU listing: the description lives on BOTH
the offer.listingDescription (authoritative for the live listing) AND the
inventory_item product.description (kept in sync). We PUT both.

Guarantee wording is a satisfaction/return promise (NOT a waterproof warranty - avoid
inviting leak claims), verified truthful vs live return policy 417870064022
(returnsAccepted, 30 DAY, MONEY_BACK, SELLER pays return shipping).

Offer/item PUT syncs to the LIVE listing immediately. A 400-rejected PUT can still
persist to the record while failing live sync, so ALWAYS GET-verify after (CLAUDE.md).

Usage:
    python beach_guarantee_apply.py            # dry-run
    python beach_guarantee_apply.py --commit   # PUT live (offer + item), then GET-verify
"""
import argparse
import json
import sys

import list as L

SKU = "KIT-beach-dry-kit"
OFFER_ID = "210886499011"

GUARANTEE = (
    "<p><b>Stay-Dry Guarantee:</b> Not right for you? Return within 30 days for a full "
    "refund - we even cover return shipping. Zero risk.</p>"
)


def inject(desc):
    """Insert the guarantee para right after the first closing </p>."""
    if "Stay-Dry Guarantee" in desc:
        return desc  # idempotent
    marker = "</p>"
    i = desc.find(marker)
    if i == -1:
        return desc + GUARANTEE
    cut = i + len(marker)
    return desc[:cut] + GUARANTEE + desc[cut:]


def main():
    ap = argparse.ArgumentParser(description="Add Stay-Dry Guarantee to Beach Dry Kit")
    ap.add_argument("--commit", action="store_true", help="PUT live (else dry-run)")
    args = ap.parse_args()

    if L.env_name() != "production":
        print(f"WARN env={L.env_name()} (expected production).")

    tok = L.mint_access_token()

    ok, offer = L.api("GET", f"/sell/inventory/v1/offer/{OFFER_ID}", tok)
    if not ok:
        sys.exit("Stopped: GET offer failed.")
    ok, item = L.api("GET", f"/sell/inventory/v1/inventory_item/{SKU}", tok)
    if not ok:
        sys.exit("Stopped: GET item failed.")

    old_offer_desc = offer.get("listingDescription") or ""
    old_item_desc = (item.get("product") or {}).get("description") or ""
    new_offer_desc = inject(old_offer_desc)
    new_item_desc = inject(old_item_desc)

    print("guarantee in OFFER OLD:", "Stay-Dry Guarantee" in old_offer_desc)
    print("guarantee in ITEM  OLD:", "Stay-Dry Guarantee" in old_item_desc)

    if new_offer_desc == old_offer_desc and new_item_desc == old_item_desc:
        print("No change needed - guarantee already live.")
        return

    if not args.commit:
        print("\n--- DRY RUN. New offer listingDescription below. --commit to PUT live. ---\n")
        print(new_offer_desc)
        return

    # PUT offer (full body, description swapped). Offer PUT needs the full offer payload.
    offer["listingDescription"] = new_offer_desc
    ok, resp = L.api("PUT", f"/sell/inventory/v1/offer/{OFFER_ID}", tok, offer)
    if not ok:
        print(json.dumps(resp, ensure_ascii=False)[:800])
        sys.exit("Stopped: offer PUT failed.")

    # PUT inventory item (keep item description in sync)
    item.setdefault("product", {})["description"] = new_item_desc
    ok, resp = L.api("PUT", f"/sell/inventory/v1/inventory_item/{SKU}", tok, item)
    if not ok:
        print(json.dumps(resp, ensure_ascii=False)[:800])
        sys.exit("offer PUT ok but item PUT failed - listing may be live-synced via offer; "
                 "GET-verify manually.")

    # GET-verify both
    ok, o2 = L.api("GET", f"/sell/inventory/v1/offer/{OFFER_ID}", tok)
    ok2, i2 = L.api("GET", f"/sell/inventory/v1/inventory_item/{SKU}", tok)
    olive = (o2.get("listingDescription") or "") if ok else ""
    ilive = ((i2.get("product") or {}).get("description") or "") if ok2 else ""
    good = ("Stay-Dry Guarantee" in olive) and ("Stay-Dry Guarantee" in ilive)
    print("\nGET-VERIFY:")
    print("  guarantee OFFER live:", "Stay-Dry Guarantee" in olive)
    print("  guarantee ITEM  live:", "Stay-Dry Guarantee" in ilive)
    if good:
        print("\nDONE. Stay-Dry Guarantee live on ItemID 158098978138.")
        print("Single-SKU offer edit keeps same ItemID - verify Seller Hub; if NEW ItemID "
              "minted, re-add to Promoted Listings @ 4%.")
    else:
        sys.exit("VERIFY MISMATCH - inspect live listing.")


if __name__ == "__main__":
    main()
