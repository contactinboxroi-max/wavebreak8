#!/usr/bin/env python3
"""inspect_hero.py - READ-ONLY. Dump the Inventory-API structure of the hero
snorkel-set listing so we know exactly what to revise for the Pro Dive Kit
upgrade (group title/description + per-offer price). Makes no changes.

    python inspect_hero.py [ItemID]   # default 157159947957
"""
import re
import sys

import list as L
from active_listings import trading, tag

ITEM = sys.argv[1] if len(sys.argv) > 1 else "157159947957"


def main():
    token = L.mint_access_token()
    print(f"ENV {L.env_name()}  ITEM {ITEM}\n")

    # 1) Trading GetItem -> SKUs (parent + per-variation)
    xml = trading("GetItem", token,
                  f"<ItemID>{ITEM}</ItemID><DetailLevel>ReturnAll</DetailLevel>")
    print("GetItem Ack:", tag(xml, "Ack"))
    parent_sku = (xml.split("<Variations>")[0]
                  if "<Variations>" in xml else xml)
    psku = tag(parent_sku, "SKU")
    print("Parent SKU:", psku or "(none)")
    var_skus = re.findall(r"<Variation>.*?<SKU>(.*?)</SKU>", xml, re.S)
    print("Variation SKUs:", var_skus or "(none)")
    print("Current title:", tag(xml, "Title"))

    # 2) Inventory item group (holds title + description shared across variants)
    for key in filter(None, [psku, (psku or "").replace("-grp", ""), ITEM]):
        ok, grp = L.api("GET", f"/sell/inventory/v1/inventory_item_group/{key}", token)
        if ok:
            print(f"\nGROUP KEY = {key}")
            print("  title:", grp.get("title"))
            print("  variantSKUs:", grp.get("variantSKUs"))
            break

    # 3) One offer -> price shape + offerId list
    print("\nOFFERS:")
    for sku in var_skus[:12]:
        ok, res = L.api("GET", f"/sell/inventory/v1/offer?sku={sku}", token)
        if ok:
            for off in res.get("offers", []):
                pr = (off.get("pricingSummary") or {}).get("price", {})
                print(f"  {sku}: offer {off.get('offerId')} "
                      f"{pr.get('value')} {pr.get('currency')} "
                      f"status={off.get('status')}")


if __name__ == "__main__":
    main()
