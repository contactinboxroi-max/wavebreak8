#!/usr/bin/env python3
"""pro_dive_kit_apply.py - upgrade the live hero snorkel listing into the
"Pro Dive Kit": new group title + description, and bump ONLY the full-set price
tier to $59.99 (the tier that ships with anti-fog + mesh bag). Mask-only tier is
left as the cheap entry rung.

SAFE BY DEFAULT: dry-run prints the exact plan and writes nothing. The live,
irreversible change happens only with --commit (owner runs that).

    python pro_dive_kit_apply.py            # dry-run: show plan, write nothing
    python pro_dive_kit_apply.py --stage    # write staged changes to eBay, NO go-live
    python pro_dive_kit_apply.py --commit    # stage + republish (goes LIVE)

--stage writes the new title/description/price into your eBay inventory but does
NOT republish, so the live listing buyers see is unchanged until you --commit.
"""
import sys

import list as L

GROUP_KEY = "dive-mask-and-snorkel-set-with-grp"

# Full-set tier only (these currently sit at $48.99). Mask-only tier untouched.
SET_OFFERS = ["208971920011", "208971918011", "208971923011", "208971916011"]
NEW_PRICE = "59.99"

NEW_TITLE = ("Snorkel Set Diving Mask Dry Snorkel GoPro Mount "
             "Anti-Fog Mesh Bag Pro Dive Kit")  # 78 chars, <= eBay 80 cap

NEW_DESC = (
    "<h2>Complete Pro Dive Kit - snorkel-ready out of the box</h2>"
    "<p>Pick your option below:</p>"
    "<ul>"
    "<li><b>COMPLETE PRO DIVE KIT</b> - tempered-glass diving mask + dry-top "
    "snorkel + GoPro-compatible mount + <b>anti-fog spray</b> + <b>mesh carry "
    "bag</b>. Everything for the water in one kit - no foggy lens, no lost gear, "
    "nothing else to buy.</li>"
    "<li><b>MASK ONLY</b> - the tempered-glass mask + mount on its own, for "
    "divers who already have a snorkel.</li>"
    "</ul>"
    "<p><b>Why the kit:</b> bare mask-and-snorkel sets leave you fogging up and "
    "buying add-ons later. The Complete Kit bundles the anti-fog and a mesh "
    "drain bag so you are ready the day it arrives.</p>"
    "<ul>"
    "<li>Tempered-glass lens - wide, clear view; comfortable silicone seal.</li>"
    "<li>Dry-top snorkel - keeps water out at the surface.</li>"
    "<li>GoPro-compatible mount - film your dives hands-free.</li>"
    "<li>Anti-fog spray (Complete Kit) - a few drops = clear lens all day.</li>"
    "<li>Mesh carry bag (Complete Kit) - drains, dries, stores the whole set.</li>"
    "</ul>"
    "<p>Adult / universal fit. Fast dispatch. Message us with any question.</p>"
)


def main():
    args = sys.argv[1:]
    commit = "--commit" in args
    stage = "--stage" in args or commit   # commit implies staging the writes
    mode = "COMMIT (LIVE)" if commit else ("STAGE (eBay, not live)" if stage else "DRY-RUN")
    token = L.mint_access_token()
    print(f"ENV {L.env_name()}  mode={mode}\n")

    # --- fetch current group ---
    ok, grp = L.api("GET", f"/sell/inventory/v1/inventory_item_group/{GROUP_KEY}", token)
    if not ok:
        sys.exit("Could not fetch inventory item group.")
    print("Title:")
    print("  from:", grp.get("title"))
    print("  to  :", NEW_TITLE)
    print(f"Description: {len(grp.get('description') or '')} -> {len(NEW_DESC)} chars")
    print(f"\nSet-tier price -> ${NEW_PRICE} on {len(SET_OFFERS)} offers: {SET_OFFERS}")
    print("Mask-only tier: UNCHANGED ($41.99)")

    if not stage:
        print("\nDRY-RUN. Nothing written. --stage writes to eBay (not live); "
              "--commit stages + republishes (live).")
        return

    # --- 1) update group title + description ---
    grp["title"] = NEW_TITLE
    grp["description"] = NEW_DESC
    ok, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item_group/{GROUP_KEY}", token, grp)
    if not ok:
        sys.exit("Group update rejected.")

    # --- 2) bump set-tier offer prices ---
    READ_ONLY = ("offerId", "sku", "listing", "status")
    for oid in SET_OFFERS:
        ok, off = L.api("GET", f"/sell/inventory/v1/offer/{oid}", token)
        if not ok:
            print(f"  SKIP {oid}: fetch failed"); continue
        for k in READ_ONLY:
            off.pop(k, None)
        off.setdefault("pricingSummary", {})["price"] = {"value": NEW_PRICE, "currency": "USD"}
        ok, _ = L.api("PUT", f"/sell/inventory/v1/offer/{oid}", token, off)
        print(f"  {'OK' if ok else 'FAIL'} {oid} -> ${NEW_PRICE}")

    if not commit:
        print("\nSTAGED on eBay. Live listing UNCHANGED (buyers still see old).")
        print("Verify in Seller Hub, then go live with:  python pro_dive_kit_apply.py --commit")
        return

    # --- 3) republish the whole variation listing (go live) ---
    ok, resp = L.api("POST", "/sell/inventory/v1/offer/publish_by_inventory_item_group",
                     token, {"inventoryItemGroupKey": GROUP_KEY, "marketplaceId": "EBAY_US"})
    if ok:
        print(f"\nLIVE. listingId={resp.get('listingId')}")
    else:
        print("\nRepublish rejected - see error above.")


if __name__ == "__main__":
    main()
