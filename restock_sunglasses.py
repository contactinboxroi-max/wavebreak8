#!/usr/bin/env python3
"""restock_sunglasses.py - restock the two out-of-stock variants of the live
Polarized Sports Sunglasses listing (ItemID 157162832377).

Out of stock at eBay (qty 0):
  polarized-sports-sunglasses-uv-v03  Lens "A Black Brown"
  polarized-sports-sunglasses-uv-v24  Lens "B Camouflage Blue"

Sets each back to qty 3 (matches sibling variants). Live inventory PUT syncs to
the LIVE listing immediately -> OWNER runs --commit.

WARNING: sunglasses is NOT in fulfillment.json (no supplier map). Before restocking,
confirm the AliExpress supplier still carries BOTH lens colors. If a color is
discontinued, do NOT restock it (dead SKU = INR risk on the rehab account) - leave
it at 0 so eBay hides it.

    python restock_sunglasses.py            # dry-run: prints current qty, no write
    python restock_sunglasses.py --commit   # set qty 3 + GET-verify (OWNER runs)
"""
import sys
import list as L

SKUS = {
    "polarized-sports-sunglasses-uv-v03": 'A Black Brown',
    "polarized-sports-sunglasses-uv-v24": 'B Camouflage Blue',
}
TARGET_QTY = 3


def main():
    commit = "--commit" in sys.argv[1:]
    token = L.mint_access_token()
    print(f"ENV {L.env_name()}  mode={'COMMIT (live)' if commit else 'DRY-RUN'}")
    for sku, lens in SKUS.items():
        ok, it = L.api("GET", f"/sell/inventory/v1/inventory_item/{sku}", token)
        if not ok:
            print(f"  FAIL GET {sku}")
            continue
        cur = it.get("availability", {}).get("shipToLocationAvailability", {}).get("quantity")
        print(f"  {sku}  ({lens})  current qty={cur}")
        if not commit:
            continue
        it.setdefault("availability", {}).setdefault("shipToLocationAvailability", {})["quantity"] = TARGET_QTY
        body = {k: it[k] for k in ("availability", "condition", "product") if k in it}
        ok2, _ = L.api("PUT", f"/sell/inventory/v1/inventory_item/{sku}", token, body)
        ok3, chk = L.api("GET", f"/sell/inventory/v1/inventory_item/{sku}", token)
        q = chk.get("availability", {}).get("shipToLocationAvailability", {}).get("quantity")
        print(f"    PUT {'OK' if ok2 else 'FAIL'} -> qty now {q}  {'MATCH' if q == TARGET_QTY else 'MISMATCH'}")
    if not commit:
        print("\nDRY-RUN. Nothing written. Run --commit to restock (OWNER).")


if __name__ == "__main__":
    main()
