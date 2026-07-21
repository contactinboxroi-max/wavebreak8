#!/usr/bin/env python3
"""pro_complete_repricesharpen.py - one-off: reprice the Pro Dive Kit COMPLETE
tier $59.99 -> $57.99 (undercut branded Greatever @ $59.99) AND sharpen the
group title + description to make the bundled anti-fog + mesh bag the headline
(so same-price branded rivals read as 'less for the same money').

Mask-only tier price UNTOUCHED. Title/description are group-level (shared).

SAFE BY DEFAULT: dry-run prints the plan and writes nothing. Live, irreversible
change only with --commit. GET-verifies price after.

    python pro_complete_repricesharpen.py            # dry-run
    python pro_complete_repricesharpen.py --commit    # go LIVE (reprice + republish)
"""
import sys

import list as L

GROUP_KEY = "dive-mask-and-snorkel-set-with-grp"
SET_OFFERS = ["208971920011", "208971918011", "208971923011", "208971916011"]
NEW_PRICE = "57.99"

NEW_TITLE = ("Complete Snorkel Set Diving Mask Dry Snorkel GoPro Mount "
             "Anti-Fog + Mesh Bag")  # 76 chars, <= 80

NEW_DESC = (
    "<h2>Complete Pro Dive Kit - everything included, snorkel-ready out of the box</h2>"
    "<p><b>Same price as a bare mask-and-snorkel - but this kit throws in the "
    "anti-fog spray AND the mesh carry bag for free.</b> No foggy lens, no lost "
    "gear, nothing else to buy.</p>"
    "<p>Pick your option below:</p>"
    "<ul>"
    "<li><b>COMPLETE PRO DIVE KIT</b> - tempered-glass diving mask + dry-top "
    "snorkel + GoPro-compatible mount + <b>anti-fog spray (20ml)</b> + <b>mesh "
    "carry/drain bag</b>. The whole setup at one price.</li>"
    "<li><b>MASK ONLY</b> - the tempered-glass mask + mount on its own, for "
    "divers who already have a snorkel.</li>"
    "</ul>"
    "<p><b>Why buy this instead of the others:</b> most sellers charge the same "
    "$60 for JUST the mask and snorkel, then make you buy anti-fog and a bag "
    "separately. This Complete Kit bundles both in - so you save money and you're "
    "ready the day it arrives.</p>"
    "<ul>"
    "<li>Tempered-glass lens - wide, clear view; comfortable silicone seal.</li>"
    "<li>Dry-top snorkel - keeps water out at the surface.</li>"
    "<li>GoPro-compatible mount - film your dives hands-free.</li>"
    "<li>Anti-fog spray (Complete Kit) - a few drops = clear lens all day.</li>"
    "<li>Mesh carry bag (Complete Kit) - drains, dries, stores the whole set.</li>"
    "</ul>"
    "<p>Adult / universal fit. Fast dispatch. Message us with any question.</p>"
)

READ_ONLY = ("offerId", "sku", "listing", "status")


def main():
    commit = "--commit" in sys.argv[1:]
    mode = "COMMIT (LIVE)" if commit else "DRY-RUN"
    token = L.mint_access_token()
    print(f"ENV {L.env_name()}  mode={mode}\n")

    ok, grp = L.api("GET", f"/sell/inventory/v1/inventory_item_group/{GROUP_KEY}", token)
    if not ok:
        sys.exit("Could not fetch inventory item group.")

    print("TITLE")
    print("  from:", grp.get("title"))
    print("  to  :", f"{NEW_TITLE}  ({len(NEW_TITLE)} chars)")
    print(f"DESC  {len(grp.get('description') or '')} -> {len(NEW_DESC)} chars")
    print(f"PRICE Complete tier -> ${NEW_PRICE} on {len(SET_OFFERS)} offers {SET_OFFERS}")
    print("      Mask-only tier: UNCHANGED ($39.99)")

    if len(NEW_TITLE) > 80:
        sys.exit(f"Title {len(NEW_TITLE)} > 80 cap.")

    if not commit:
        print("\nDRY-RUN. Nothing written. Re-run with --commit to go live.")
        return

    # 1) group title + description
    grp["title"] = NEW_TITLE
    grp["description"] = NEW_DESC
    ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item_group/{GROUP_KEY}", token, grp)
    if not ok:
        sys.exit("Group update rejected.")
    print("  OK group title+desc")

    # 2) reprice complete-tier offers
    for oid in SET_OFFERS:
        ok, off = L.api("GET", f"/sell/inventory/v1/offer/{oid}", token)
        if not ok:
            print(f"  SKIP {oid}: fetch failed"); continue
        for k in READ_ONLY:
            off.pop(k, None)
        off.setdefault("pricingSummary", {})["price"] = {"value": NEW_PRICE, "currency": "USD"}
        ok, _ = L.api("PUT", f"/sell/inventory/v1/offer/{oid}", token, off)
        print(f"  {'OK' if ok else 'FAIL'} reprice {oid} -> ${NEW_PRICE}")

    # 3) republish group (go live)
    ok, resp = L.api("POST", "/sell/inventory/v1/offer/publish_by_inventory_item_group",
                     token, {"inventoryItemGroupKey": GROUP_KEY, "marketplaceId": "EBAY_US"})
    print(f"\n{'LIVE. listingId=' + str(resp.get('listingId')) if ok else 'Republish rejected.'}")

    # 4) GET-verify prices
    print("\nVERIFY:")
    for oid in SET_OFFERS:
        ok, off = L.api("GET", f"/sell/inventory/v1/offer/{oid}", token)
        p = off.get("pricingSummary", {}).get("price", {}).get("value") if ok else "?"
        print(f"  {oid} live=${p}  {'OK' if p == NEW_PRICE else 'MISMATCH'}")


if __name__ == "__main__":
    main()
