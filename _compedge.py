#!/usr/bin/env python3
"""throwaway: live eBay competitive price scan per wavebreak8 product via Browse API.
Shows where we sit vs the market (min / p25 / median) so we can price for max leverage."""
import base64, statistics as st
import requests
import list as L

app = L.cfg("EBAY_APP_ID", required=True); cert = L.cfg("EBAY_CERT_ID", required=True)
basic = base64.b64encode(f"{app}:{cert}".encode()).decode()
tok = requests.post(f"{L.base_url()}/identity/v1/oauth2/token",
                    headers={"Authorization": f"Basic {basic}", "Content-Type": "application/x-www-form-urlencoded"},
                    data={"grant_type": "client_credentials", "scope": "https://api.ebay.com/oauth/api_scope"},
                    timeout=30).json()["access_token"]

def scan(label, q, mine, cat=None):
    params = {"q": q, "limit": 100, "filter": "buyingOptions:{FIXED_PRICE},conditions:{NEW}"}
    if cat:
        params["category_ids"] = cat
    r = requests.get(f"{L.base_url()}/buy/browse/v1/item_summary/search",
                     headers={"Authorization": f"Bearer {tok}", "X-EBAY-C-MARKETPLACE-ID": "EBAY_US"},
                     params=params, timeout=30).json()
    prices, cheaper, titles = [], 0, []
    for it in r.get("itemSummaries", []):
        p = it.get("price", {}).get("value")
        if p is None:
            continue
        p = float(p)
        # add shipping if present
        ship = 0.0
        for so in it.get("shippingOptions", []) or []:
            c = so.get("shippingCost", {}).get("value")
            if c is not None:
                ship = float(c); break
        tot = p + ship
        prices.append(tot)
        if tot < mine:
            cheaper += 1
        titles.append((tot, it.get("title", "")[:60]))
    if not prices:
        print(f"\n{label}: no results"); return
    prices.sort()
    p25 = prices[len(prices)//4]
    med = st.median(prices)
    print(f"\n{label}  (mine ${mine})   n={len(prices)}")
    print(f"   market: min ${prices[0]:.2f}  p25 ${p25:.2f}  median ${med:.2f}  max ${prices[-1]:.2f}")
    print(f"   cheaper-than-me: {cheaper}/{len(prices)} ({100*cheaper//len(prices)}%)")
    titles.sort()
    print("   3 cheapest:")
    for t, name in titles[:3]:
        print(f"     ${t:6.2f}  {name}")

scan("Beach Dry Kit",   "waterproof dry bag floating phone pouch set", 21.99, "87089")
scan("Pro Dive Complete","snorkel set diving mask dry snorkel gopro mount", 57.99)
scan("Pro Mask-Only",    "diving mask gopro mount snorkel", 39.99)
scan("Kids Snorkel Set", "kids snorkel set mask dry snorkel", 19.99)
scan("Family Snorkel",   "family snorkel set adult kids mask", 64.99)
scan("Snorkel Care Kit", "snorkel cleaning anti fog kit mouthpiece", 23.95)
