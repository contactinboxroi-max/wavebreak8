#!/usr/bin/env python3
"""reprice_apply.py - one-off, authorized live reprice (2026-07-17).

Pro Dive Mask-Only tier: 4 offers -> $39.99
Snorkel Care Kit (single): ItemID 158086617150 -> $23.95

Kids ($19.99) + Pro Complete ($59.99) unchanged (already ideal).

    python reprice_apply.py            # dry-run: show current -> target, write nothing
    python reprice_apply.py --commit   # live: PUT new prices, GET-verify each

Offer PUT syncs LIVE immediately. GET-verifies after each write.
"""
import sys

import list as L
import active_listings as A

MASK_OFFERS = ["208971921011", "208971919011", "208971917011", "208971922011"]
MASK_PRICE = "39.99"

CARE_ITEMID = "158086617150"
CARE_PRICE = "23.95"

READ_ONLY = ("offerId", "sku", "listing", "status")


def offer_price(off):
    return off.get("pricingSummary", {}).get("price", {}).get("value")


def reprice_offer(oid, price, token, commit):
    ok, off = L.api("GET", f"/sell/inventory/v1/offer/{oid}", token)
    if not ok:
        print(f"  FAIL GET offer {oid}")
        return
    old = offer_price(off)
    print(f"  offer {oid}: {old} -> {price}", end="")
    if not commit:
        print("  (dry-run)")
        return
    for k in READ_ONLY:
        off.pop(k, None)
    off.setdefault("pricingSummary", {})["price"] = {"value": price, "currency": "USD"}
    ok, _ = L.api("PUT", f"/sell/inventory/v1/offer/{oid}", token, off)
    ok2, v = L.api("GET", f"/sell/inventory/v1/offer/{oid}", token)
    now = offer_price(v) if ok2 else "?"
    print(f"   {'OK' if ok else 'FAIL'} -> live now {now}")


def care_sku(token):
    xml = A.trading("GetItem", token, f"<ItemID>{CARE_ITEMID}</ItemID>"
                                      f"<DetailLevel>ReturnAll</DetailLevel>")
    return A.tag(xml, "SKU")


def main():
    commit = "--commit" in sys.argv[1:]
    token = L.mint_access_token()
    print(f"ENV {L.env_name()}  mode={'COMMIT (LIVE)' if commit else 'DRY-RUN'}\n")

    print(f"Pro Dive Mask-Only -> ${MASK_PRICE}")
    for oid in MASK_OFFERS:
        reprice_offer(oid, MASK_PRICE, token, commit)

    print(f"\nSnorkel Care Kit (ItemID {CARE_ITEMID}) -> ${CARE_PRICE}")
    sku = care_sku(token)
    if not sku:
        print("  FAIL: could not resolve SKU from GetItem. Skipping care reprice.")
    else:
        print(f"  SKU {sku}")
        ok, resp = L.api("GET", f"/sell/inventory/v1/offer?sku={sku}", token)
        oid = None
        if ok:
            for off in resp.get("offers", []):
                if off.get("sku") == sku:
                    oid = off.get("offerId")
        if not oid:
            print("  FAIL: no offer found for SKU.")
        else:
            reprice_offer(oid, CARE_PRICE, token, commit)

    if not commit:
        print("\nDRY-RUN. Nothing written. --commit to push live.")


if __name__ == "__main__":
    main()
