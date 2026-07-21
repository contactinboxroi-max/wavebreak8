#!/usr/bin/env python3
"""kids_guarantee_apply.py - add Clear-View Guarantee to the Kids Snorkel Set group
description (ItemID 158091394019, group kids-snorkel-set-grp).

DEPTH work (Hormozi risk-reversal, parent-trust angle). Light touch: copy is already
clean/feature-focused; only the guarantee is missing. Not a bundle -> no value-stack.

Guarantee wording verified truthful vs live return policy 417870064022 (returnsAccepted,
30 DAY, MONEY_BACK, SELLER pays return shipping). Shared "Clear-View Guarantee" name now
unifies Pro Dive / Family / Care / Kids (store-wide guarantee brand).

Group description PUT syncs LIVE immediately; a rejected PUT can persist to the record
while failing live sync -> ALWAYS GET-verify (CLAUDE.md gotcha).

Usage:
    python kids_guarantee_apply.py            # dry-run
    python kids_guarantee_apply.py --commit   # PUT live, then GET-verify
"""
import argparse
import json
import sys

import list as L

GROUP_KEY = "kids-snorkel-set-grp"

GUARANTEE = (
    "<p><b>Clear-View Guarantee:</b> If the set isn't right for your child, return within "
    "30 days for a full refund - we even cover return shipping. Shop risk-free.</p>"
)


def inject(desc):
    if "Clear-View Guarantee" in desc:
        return desc  # idempotent
    marker = "</p>"
    i = desc.find(marker)
    if i == -1:
        return desc + GUARANTEE
    cut = i + len(marker)
    return desc[:cut] + GUARANTEE + desc[cut:]


def main():
    ap = argparse.ArgumentParser(description="Add guarantee to Kids Snorkel Set desc")
    ap.add_argument("--commit", action="store_true", help="PUT live (else dry-run)")
    args = ap.parse_args()

    if L.env_name() != "production":
        print(f"WARN env={L.env_name()} (expected production).")

    tok = L.mint_access_token()
    ok, g = L.api("GET", f"/sell/inventory/v1/inventory_item_group/{GROUP_KEY}", tok)
    if not ok:
        sys.exit("Stopped: GET group failed.")

    old = g.get("description") or ""
    new = inject(old)
    print(f"OLD length {len(old)} | NEW length {len(new)}")
    print("guarantee in OLD:", "Clear-View Guarantee" in old)

    if new == old:
        print("No change needed - guarantee already live.")
        return

    if not args.commit:
        print("\n--- DRY RUN. New description below. --commit to PUT live. ---\n")
        print(new)
        return

    g["description"] = new
    ok, resp = L.api("PUT", f"/sell/inventory/v1/inventory_item_group/{GROUP_KEY}", tok, g)
    if not ok:
        print(json.dumps(resp, ensure_ascii=False)[:800])
        sys.exit("Stopped: PUT failed.")

    ok, g2 = L.api("GET", f"/sell/inventory/v1/inventory_item_group/{GROUP_KEY}", tok)
    if not ok:
        sys.exit("PUT ok but GET-verify failed - check listing manually.")
    live = g2.get("description") or ""
    print("\nGET-VERIFY:")
    print("  guarantee live:", "Clear-View Guarantee" in live)
    print("  MATCH exact:", live == new)
    if "Clear-View Guarantee" in live:
        print("\nDONE. Guarantee live on ItemID 158091394019.")
        print("Group edit keeps same ItemID - verify Seller Hub; if NEW ItemID minted, "
              "re-add to Promoted Listings @ 4%.")
    else:
        sys.exit("VERIFY MISMATCH - inspect live listing.")


if __name__ == "__main__":
    main()
