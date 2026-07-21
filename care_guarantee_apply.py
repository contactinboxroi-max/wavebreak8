#!/usr/bin/env python3
"""care_guarantee_apply.py - clean up + Hormozi-stack the Snorkel Care Kit
(single-SKU, ItemID 158086617150, SKU KIT-snorkel-care-kit, offer 208951241011).

Three DEPTH edits:
  1. Fix mojibake: live copy has broken em-dash bytes (rendered as U+FFFD) -> normalize
     to ASCII " - " to match the other listings and kill any live-render garbage.
  2. Add Clear-View Guarantee (risk-reversal), verified truthful vs return policy
     417870064022 (returnsAccepted, 30 DAY, MONEY_BACK, SELLER pays return shipping).
  3. Quantify the save: existing copy anchors ~$41 separately; kit is $23.95 -> state
     "save around $17" (keeps the already-live $41 anchor, just sharpens the delta).

Full-description replacement (not an inject) because of the dash cleanup. Description
lives on offer.listingDescription (authoritative live) + item.description (synced).

Offer/item PUT syncs LIVE immediately; a rejected PUT can persist to the record while
failing live sync -> ALWAYS GET-verify (CLAUDE.md gotcha).

Usage:
    python care_guarantee_apply.py            # dry-run
    python care_guarantee_apply.py --commit   # PUT live (offer + item), then GET-verify
"""
import argparse
import json
import sys

import list as L

SKU = "KIT-snorkel-care-kit"
OFFER_ID = "208951241011"

NEW_DESC = (
    "<h2>Snorkel Care Kit - Clear, Comfortable &amp; Secure</h2>"
    "<p>Everything you need to keep your snorkel gear performing like new - in one kit. "
    "Perfect for snorkelers, freedivers and scuba divers.</p>"
    "<p><b>Clear-View Guarantee:</b> Not right for you? Return within 30 days for a full "
    "refund - we even cover return shipping. Zero risk.</p>"
    "<ul><li><strong>Anti-Fog Spray</strong> - crystal-clear mask and lenses, no more "
    "mid-dive fogging.</li>"
    "<li><strong>Silicone Mouthpiece (Blue)</strong> - soft, comfortable bite. Replaces "
    "worn or uncomfortable mouthpieces.</li>"
    "<li><strong>Strap Keeper Clip</strong> - holds your snorkel securely to the mask strap "
    "so it never slips.</li></ul>"
    "<p><b>Why buy the kit?</b> Bought separately these three items run about $41. This kit: "
    "$23.95 - you save around $17.</p>"
    "<ul><li>Universal fit - works with most snorkel and dive masks.</li>"
    "<li>Durable, skin-safe silicone.</li>"
    "<li>Fast, tracked shipping.</li></ul>"
    "<p>Add the Snorkel Care Kit to your gear bag and dive with a clear view every time.</p>"
)


def main():
    ap = argparse.ArgumentParser(description="Clean + stack Snorkel Care Kit desc")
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

    old = offer.get("listingDescription") or ""
    print(f"OLD length {len(old)} | NEW length {len(NEW_DESC)}")
    print("guarantee in OLD:", "Clear-View Guarantee" in old)
    print("mojibake (U+FFFD) in OLD:", "�" in old)
    print("save ~$17 in OLD:", "save around $17" in old)

    if old == NEW_DESC:
        print("No change needed - live already matches NEW.")
        return

    if not args.commit:
        print("\n--- DRY RUN. New listingDescription below. --commit to PUT live. ---\n")
        print(NEW_DESC)
        return

    offer["listingDescription"] = NEW_DESC
    ok, resp = L.api("PUT", f"/sell/inventory/v1/offer/{OFFER_ID}", tok, offer)
    if not ok:
        print(json.dumps(resp, ensure_ascii=False)[:800])
        sys.exit("Stopped: offer PUT failed.")

    item.setdefault("product", {})["description"] = NEW_DESC
    ok, resp = L.api("PUT", f"/sell/inventory/v1/inventory_item/{SKU}", tok, item)
    if not ok:
        print(json.dumps(resp, ensure_ascii=False)[:800])
        print("WARN: item PUT failed (offer already live-synced). GET-verify below.")

    ok, o2 = L.api("GET", f"/sell/inventory/v1/offer/{OFFER_ID}", tok)
    live = (o2.get("listingDescription") or "") if ok else ""
    good = ("Clear-View Guarantee" in live) and ("�" not in live) and ("save around $17" in live)
    print("\nGET-VERIFY (offer):")
    print("  guarantee live:", "Clear-View Guarantee" in live)
    print("  mojibake gone:", "�" not in live)
    print("  save-math live:", "save around $17" in live)
    print("  MATCH exact:", live == NEW_DESC)
    if good:
        print("\nDONE. Cleaned + guarantee + save-math live on ItemID 158086617150.")
        print("Single-SKU offer edit keeps same ItemID - verify Seller Hub; if NEW ItemID "
              "minted, re-add to Promoted Listings @ 4%.")
    else:
        sys.exit("VERIFY MISMATCH - inspect live listing.")


if __name__ == "__main__":
    main()
