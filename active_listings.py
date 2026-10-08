#!/usr/bin/env python3
"""active_listings.py - list this seller's ACTIVE listings via Trading API
GetMyeBaySelling, showing ItemID, SKU (Custom Label), variation count, and
whether every SKU needed for migration is present.

bulk_migrate_listing needs the listing (and each variation) to already carry a
SKU; this tells us which listings still need one set.

Run:  python active_listings.py
"""

import re
import sys
import time

import requests

import list as L

TRADING_HOST = {
    "sandbox":    "https://api.sandbox.ebay.com/ws/api.dll",
    "production": "https://api.ebay.com/ws/api.dll",
}


def trading(call, token, xml_inner):
    url = TRADING_HOST[L.env_name()]
    headers = {
        "X-EBAY-API-CALL-NAME": call,
        "X-EBAY-API-SITEID": "0",
        "X-EBAY-API-COMPATIBILITY-LEVEL": "1155",
        "X-EBAY-API-IAF-TOKEN": token,
        "Content-Type": "text/xml",
    }
    body = (f'<?xml version="1.0" encoding="utf-8"?>'
            f'<{call}Request xmlns="urn:ebay:apis:eBLBaseComponents">'
            f'<ErrorLanguage>en_US</ErrorLanguage>'
            f'<WarningLevel>High</WarningLevel>'
            f'{xml_inner}'
            f'</{call}Request>')
    # Get* calls are reads: retried twice on a timeout or an eBay 5xx, like list.api().
    tries = 3 if call.startswith("Get") else 1
    for i in range(tries):
        try:
            r = requests.post(url, headers=headers, data=body.encode("utf-8"), timeout=30)
        except (requests.Timeout, requests.ConnectionError):
            if i == tries - 1:
                raise
            time.sleep(5 * (i + 1))
            continue
        if r.status_code < 500 or i == tries - 1:
            break
        time.sleep(5 * (i + 1))
    return r.text


def tag(block, name):
    m = re.search(rf"<{name}>(.*?)</{name}>", block, re.S)
    return m.group(1) if m else None


def main():
    token = L.mint_access_token()
    print(f"ENV {L.env_name()}\n")

    inner = ("<ActiveList><Include>true</Include>"
             "<Pagination><EntriesPerPage>200</EntriesPerPage>"
             "<PageNumber>1</PageNumber></Pagination></ActiveList>")
    xml = trading("GetMyeBaySelling", token, inner)

    ack = tag(xml, "Ack")
    if ack not in ("Success", "Warning"):
        print("Trading API error:")
        print(xml[:1500])
        sys.exit(1)

    items = re.findall(r"<Item>(.*?)</Item>", xml, re.S)
    print(f"{len(items)} active listing(s):\n")
    print(f"{'ItemID':<14} {'SKU':<26} {'vars':<5} {'title'}")
    print("-" * 90)
    for it in items:
        iid = tag(it, "ItemID") or "?"
        sku = tag(it, "SKU") or ""
        title = (tag(it, "Title") or "")[:34]
        var_skus = re.findall(r"<Variation>.*?<SKU>(.*?)</SKU>.*?</Variation>", it, re.S)
        var_blocks = re.findall(r"<Variation>", it)
        nvar = len(var_blocks)
        if nvar:
            flag = "OK" if len(var_skus) == nvar else f"NEED {nvar-len(var_skus)}"
            skucol = f"[{len(var_skus)}/{nvar} var SKUs {flag}]"
        else:
            skucol = sku if sku else "-- NONE --"
        print(f"{iid:<14} {skucol:<26} {nvar:<5} {title}")


if __name__ == "__main__":
    main()
