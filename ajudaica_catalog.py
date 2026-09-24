"""Reads aJudaica category prices (logged-out, first page of up to 32 items, default order).
Usage: python ajudaica_catalog.py  -> product data/ajudaica_catalog_<date>.json"""
import re, json, html, sys, requests, datetime
CATS = {
 "tefillin": [3], "hanukkah-menorah": [469, 775], "shabbat-candlesticks": [32], "wash-cup": [34],
 "torah-pointer": [164], "tzedakah-box": [100], "star-of-david-necklace": [482], "chai-necklace": [486],
 "hamsa-necklace": [1448], "hebrew-name-necklace": [563], "mezuzah-necklace": [484],
 "kabbalah-red-string": [491], "jewish-ring": [542], "seder-plate": [121], "matzah-plate": [122],
 "megillah": [118], "grogger": [169], "etrog-box": [320], "honey-dish": [141], "kittel": [78],
 "snood": [549, 552], "israeli-tshirt": [417], "idf-cap": [297, 348], "israel-flag": [327],
 "anointing-oil": [140], "biblical-perfume": [146], "dead-sea-cream": [136, 134], "ein-gedi": [285],
 "hamsa-wall": [2, 855], "home-blessing": [857], "havdalah-candle": [103], "judaica-keychain": [303],
}
def read(cid):
    t = requests.get(f"https://www.ajudaica.com/category/{cid}/x/", headers={"User-Agent": "Mozilla/5.0"}, timeout=60).text
    out = []
    for li in t.split('<li class="product ')[1:]:
        n = re.search(r'ga-data-name="([^"]+)"', li); p = re.search(r"itemprop='price' content='([\d.]+)'", li)
        i = re.search(r'ga-data-link="([^"]+)"', li)
        if n and p: out.append([float(p.group(1)), html.unescape(n.group(1)), "https://www.ajudaica.com" + i.group(1)])
    tot = re.search(r"out of (\d+) items", t)
    return out, int(tot.group(1)) if tot else len(out)
res = {}
for k, ids in CATS.items():
    items, total = [], 0
    for c in ids:
        it, n = read(c); items += it; total += n
    res[k] = {"shown": len(items), "total": total, "items": sorted(items)}
    print(f"{k:22} {len(items):3}/{total:<4} min ${items and min(x[0] for x in items)}", flush=True)
json.dump(res, open(f"product data/ajudaica_catalog_{datetime.date.today():%Y%m%d}.json", "w"), indent=1)
