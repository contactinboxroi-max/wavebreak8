#!/usr/bin/env python3
"""family_guarantee_apply.py - add quantified save-math + Clear-View Guarantee to the
Family Snorkel Bundle group description (ItemID 158092139802, group
family-snorkel-bundle-grp).

DEPTH work (Hormozi value-stack + risk-reversal). Two levers:
  1. Quantified savings: adult $57.99 + kids $19.99 = $77.98 separate vs $64.99 bundle
     => save $12.99 (numbers per CLAUDE.md / listings.json). Stack clears price.
  2. Guarantee: verified truthful vs live return policy 417870064022 (returnsAccepted,
     30 DAY, MONEY_BACK, SELLER pays return shipping).

Group description PUT syncs to the LIVE listing immediately (no staging). A 400-
rejected PUT can still persist to the record while failing live sync, so ALWAYS
GET-verify after PUT (CLAUDE.md gotcha).

Usage:
    python family_guarantee_apply.py            # dry-run
    python family_guarantee_apply.py --commit   # PUT live, then GET-verify
"""
import argparse
import json
import sys

import list as L

GROUP_KEY = "family-snorkel-bundle-grp"

NEW_DESC = (
    "<h2>Family Snorkel Bundle - one kit for the grown-ups AND the kids</h2>"
    "<p>Everything two snorkelers need in a single bundle. Hit the water together the day "
    "it arrives - no foggy masks, nothing else to buy.</p>"
    "<p><b>Buy separately: adult set $57.99 + kids set $19.99 = $77.98. This bundle: $64.99 "
    "- you save $12.99</b>, and it ships in one box, not two.</p>"
    "<p><b>Clear-View Guarantee:</b> Snorkel it, test it, fog-check it. Not right for you? "
    "Return within 30 days for a full refund - we even cover return shipping. Zero risk.</p>"
    "<ul><li><b>Adult dive set</b> - tempered-glass diving mask + dry-top snorkel + "
    "GoPro-compatible mount. Wide clear view, comfortable silicone seal, film your dives "
    "hands-free.</li>"
    "<li><b>Kids snorkel set</b> - properly-sized kids mask + dry-top snorkel so little ones "
    "breathe easy and stay comfortable in the water.</li></ul>"
    "<p><b>Pick your colors above</b> - choose the adult set color and the kids set color that "
    "suit your crew. Fast dispatch. Message us with any question - we want the whole family "
    "diving happy.</p>"
)


def main():
    ap = argparse.ArgumentParser(description="Add save-math + guarantee to Family Bundle desc")
    ap.add_argument("--commit", action="store_true", help="PUT live (else dry-run)")
    args = ap.parse_args()

    if L.env_name() != "production":
        print(f"WARN env={L.env_name()} (expected production).")

    tok = L.mint_access_token()
    ok, g = L.api("GET", f"/sell/inventory/v1/inventory_item_group/{GROUP_KEY}", tok)
    if not ok:
        sys.exit("Stopped: GET group failed.")

    old = g.get("description") or ""
    print(f"OLD length {len(old)} | NEW length {len(NEW_DESC)}")
    print("guarantee in OLD:", "Clear-View Guarantee" in old)
    print("save $12.99 in OLD:", "save $12.99" in old.lower().replace("you save", "save"))

    if old == NEW_DESC:
        print("No change needed - live already matches NEW.")
        return

    if not args.commit:
        print("\n--- DRY RUN. New description below. Pass --commit to PUT live. ---\n")
        print(NEW_DESC)
        return

    g["description"] = NEW_DESC
    ok, resp = L.api("PUT", f"/sell/inventory/v1/inventory_item_group/{GROUP_KEY}", tok, g)
    if not ok:
        print(json.dumps(resp, ensure_ascii=False)[:800])
        sys.exit("Stopped: PUT failed.")

    ok, g2 = L.api("GET", f"/sell/inventory/v1/inventory_item_group/{GROUP_KEY}", tok)
    if not ok:
        sys.exit("PUT ok but GET-verify failed - check listing manually.")
    live = g2.get("description") or ""
    good = ("Clear-View Guarantee" in live) and ("save $12.99" in live) and ("$77.98" in live)
    print("\nGET-VERIFY:")
    print("  guarantee live:", "Clear-View Guarantee" in live)
    print("  save-math live:", ("save $12.99" in live) and ("$77.98" in live))
    print("  MATCH exact:", live == NEW_DESC)
    if good:
        print("\nDONE. Save-math + guarantee live on ItemID 158092139802.")
        print("Group edit keeps same ItemID - verify Seller Hub; if NEW ItemID minted, "
              "re-add to Promoted Listings @ 4%.")
    else:
        sys.exit("VERIFY MISMATCH - inspect live listing.")


if __name__ == "__main__":
    main()
