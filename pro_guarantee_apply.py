#!/usr/bin/env python3
"""pro_guarantee_apply.py - add Clear-View Guarantee + fix stale $60->$58 in the
Pro Dive Kit multi-variation group description (ItemID 157159947957).

DEPTH work (Hormozi risk-reversal lever): live copy already had value-stack + bonus
framing; this adds the missing guarantee. Guarantee wording verified truthful against
live return policy 417870064022 (returnsAccepted, 30 DAY, MONEY_BACK, SELLER pays
return shipping -> "we even cover return shipping" is literally true).

Group description PUT syncs to the LIVE listing immediately (no staging). A 400-
rejected PUT can still persist to the inventory record while failing live sync, so
we ALWAYS GET-verify after the PUT (per CLAUDE.md gotcha).

Usage:
    python pro_guarantee_apply.py            # dry-run: GET live, print diff, no write
    python pro_guarantee_apply.py --commit   # PUT live group desc, then GET-verify
"""
import argparse
import json
import sys

import list as L

GROUP_KEY = "dive-mask-and-snorkel-set-with-grp"

NEW_DESC = (
    "<h2>Complete Pro Dive Kit - everything included, snorkel-ready out of the box</h2>"
    "<p><b>Same price as a bare mask-and-snorkel - but this kit throws in the anti-fog "
    "spray AND the mesh carry bag for free.</b> No foggy lens, no lost gear, nothing else "
    "to buy.</p>"
    "<p><b>Clear-View Guarantee:</b> Snorkel it, test it, fog-check it. Not right for you? "
    "Return within 30 days for a full refund - we even cover return shipping. Zero risk.</p>"
    "<p>Pick your option below:</p>"
    "<ul><li><b>COMPLETE PRO DIVE KIT</b> - tempered-glass diving mask + dry-top snorkel + "
    "GoPro-compatible mount + <b>anti-fog spray (20ml)</b> + <b>mesh carry/drain bag</b>. "
    "The whole setup at one price.</li>"
    "<li><b>MASK ONLY</b> - the tempered-glass mask + mount on its own, for divers who "
    "already have a snorkel.</li></ul>"
    "<p><b>Why buy this instead of the others:</b> most sellers charge the same $58 for JUST "
    "the mask and snorkel, then make you buy anti-fog and a bag separately. This Complete Kit "
    "bundles both in - so you save money and you are ready the day it arrives.</p>"
    "<ul><li>Tempered-glass lens - wide, clear view; comfortable silicone seal.</li>"
    "<li>Dry-top snorkel - keeps water out at the surface.</li>"
    "<li>GoPro-compatible mount - film your dives hands-free.</li>"
    "<li>Anti-fog spray (Complete Kit) - a few drops = clear lens all day.</li>"
    "<li>Mesh carry bag (Complete Kit) - drains, dries, stores the whole set.</li></ul>"
    "<p>Adult / universal fit. Fast dispatch. Message us with any question.</p>"
)


def main():
    ap = argparse.ArgumentParser(description="Add guarantee to Pro Dive Kit group desc")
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
    print("$60 in OLD:", "$60" in old, "| $58 in OLD:", "$58" in old)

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

    # GET-verify (PUT can persist to record while failing live sync)
    ok, g2 = L.api("GET", f"/sell/inventory/v1/inventory_item_group/{GROUP_KEY}", tok)
    if not ok:
        sys.exit("PUT ok but GET-verify failed - check listing manually.")
    live = g2.get("description") or ""
    good = ("Clear-View Guarantee" in live) and ("$58" in live) and ("$60" not in live)
    print("\nGET-VERIFY:")
    print("  guarantee live:", "Clear-View Guarantee" in live)
    print("  $58 live:", "$58" in live, "| $60 gone:", "$60" not in live)
    print("  MATCH exact:", live == NEW_DESC)
    if good:
        print("\nDONE. Guarantee live on ItemID 157159947957.")
        print("Republish kept same ItemID (group edit) - verify in Seller Hub; "
              "if a NEW ItemID minted, re-add to Promoted Listings @ 4%.")
    else:
        sys.exit("VERIFY MISMATCH - inspect live listing.")


if __name__ == "__main__":
    main()
