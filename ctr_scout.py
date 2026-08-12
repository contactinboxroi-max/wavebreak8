#!/usr/bin/env python3
"""ctr_scout.py - why do our impressions not turn into clicks?

THE QUESTION THIS EXISTS TO ANSWER
----------------------------------
Traffic report 20260712..20260811: the 16 kits took 674 impressions and produced 33
views, about 3%. The untracked neck fan did 184 impressions -> 30 views, about 16%.
Impressions are being DELIVERED and buyers are not clicking. Two listings carry that
whole problem: scuba-mesh-gear-bag-kit (86 impressions, 0 views) and dive-nav-kit
(83 impressions, 1 view).

An impression means our title and thumbnail sat in a results page next to competitors.
So the levers visible at that moment are TITLE, PRICE and IMAGE. This script reads the
first two off the live market and says where we sit.

WHAT IT CANNOT TELL YOU, AND THE REPO HAS BEEN BURNED BY EXACTLY THIS
--------------------------------------------------------------------
Browse returns ACTIVE listings. It measures COMPETITION and ASKING price. It says
NOTHING about demand or about what sold. Terapeak SOLD is the other half of the paired
search and still needs a browser. So this can say "our title lacks the words that every
ranked competitor carries". It cannot say "this lane sells".

THE TITLE FILTER IS NOT OPTIONAL
--------------------------------
CLAUDE.md: keyword search drags in adjacent junk and a contaminated median looks
perfectly plausible. On the 2026-08-03 scout, 113 of 178 results were junk. So every
lane declares MUST-have and MUST-NOT-have terms, and the script PRINTS how many rows the
filter dropped, so the filter itself can be judged rather than trusted.
"""
import argparse
import base64
import collections
import json
import re
import statistics as st
from pathlib import Path

import requests

import list as L

HERE = Path(__file__).parent

# Words that carry no ranking signal. Kept small on purpose: an over-eager stoplist hides
# the very terms we are hunting for.
STOP = set("""a an the and or for with to of in on at by from is are this that it your you
new set kit pcs pc piece x 1 2 3 4 5 6 7 8 9 10 free ship shipping us usa""".split())

# lane -> query, category, MUST contain (any of each group), MUST NOT contain.
LANES = {
    "scuba-mesh-gear-bag-kit": {
        "q": "scuba dive gear mesh duffel bag",
        "cat": "29576",
        "must": [("bag", "duffel", "duffle", "backpack", "sack", "tote")],
        "must_not": ("wetsuit", "regulator", "bcd", "fin only", "tank"),
    },
    "dive-nav-kit": {
        "q": "scuba diving compass wrist navigation slate",
        "cat": "1300",
        "must": [("compass", "slate", "navigation", "nav")],
        "must_not": ("watch", "computer", "gopro", "camera"),
    },
    "dive-light-kit": {
        "q": "scuba diving flashlight underwater dive torch",
        "cat": "29575",
        "must": [("light", "torch", "flashlight", "lamp")],
        "must_not": ("bike", "headlamp only", "keychain"),
    },
    "snorkel-care-kit": {
        "q": "snorkel mask anti fog defog cleaning kit",
        "cat": None,
        "must": [("anti-fog", "anti fog", "defog", "antifog", "cleaner", "care")],
        "must_not": ("full face", "camera"),
    },
}


def token():
    """client_credentials, NOT the user token.

    Browse needs an application token. Passing the user token returns 403, which reads
    exactly like the Akamai blocks this repo documents elsewhere and sends you hunting a
    permissions problem that does not exist.
    """
    app = L.cfg("EBAY_APP_ID", required=True)
    cert = L.cfg("EBAY_CERT_ID", required=True)
    basic = base64.b64encode(f"{app}:{cert}".encode()).decode()
    r = requests.post(f"{L.base_url()}/identity/v1/oauth2/token",
                      headers={"Authorization": f"Basic {basic}",
                               "Content-Type": "application/x-www-form-urlencoded"},
                      data={"grant_type": "client_credentials",
                            "scope": "https://api.ebay.com/oauth/api_scope"}, timeout=30)
    r.raise_for_status()
    return r.json()["access_token"]


def search(tok, q, cat=None, limit=100):
    params = {"q": q, "limit": limit,
              "filter": "buyingOptions:{FIXED_PRICE},conditions:{NEW}"}
    if cat:
        params["category_ids"] = cat
    r = requests.get(f"{L.base_url()}/buy/browse/v1/item_summary/search",
                     headers={"Authorization": f"Bearer {tok}",
                              "X-EBAY-C-MARKETPLACE-ID": "EBAY_US"},
                     params=params, timeout=40)
    r.raise_for_status()
    d = r.json()
    out = []
    for it in d.get("itemSummaries", []) or []:
        p = (it.get("price") or {}).get("value")
        if p is None:
            continue
        ship = 0.0
        for so in it.get("shippingOptions") or []:
            c = (so.get("shippingCost") or {}).get("value")
            if c is not None:
                ship = float(c)
                break
        out.append({"title": it.get("title", ""), "total": float(p) + ship,
                    "seller": (it.get("seller") or {}).get("username", "")})
    return d.get("total"), out


def keep(title, must, must_not):
    low = title.lower()
    if any(bad in low for bad in must_not):
        return False
    return all(any(term in low for term in group) for group in must)


def words(title):
    return [w for w in re.findall(r"[a-z0-9\-]+", title.lower())
            if w not in STOP and len(w) > 2]


def our_row(key):
    d = json.loads((HERE / "listings.json").read_text(encoding="utf-8"))
    r = [x for x in d["listings"] if x["key"] == key]
    if not r:
        raise SystemExit(f"not in listings.json: {key}")
    return r[0]


def scout(tok, key, show=8):
    lane = LANES.get(key)
    if not lane:
        raise SystemExit(f"no lane defined for {key}. Add one to LANES.")
    row = our_row(key)
    mine = float(row["tiers"][0]["price"])
    my_title = row.get("title", "")

    total, raw = search(tok, lane["q"], lane["cat"])
    kept = [r for r in raw if keep(r["title"], lane["must"], lane["must_not"])]
    dropped = len(raw) - len(kept)

    print(f"\n{'='*78}\n{key}   our price ${mine:.2f}   itemId {row['itemId']}")
    print(f"OUR TITLE: {my_title}")
    print(f"query: {lane['q']!r}  cat={lane['cat']}")
    print(f"active matching lane (eBay total): {total}")
    print(f"fetched {len(raw)}, kept {len(kept)}, DROPPED {dropped} as junk "
          f"({100*dropped//max(len(raw),1)}%)")
    if not kept:
        print("nothing survived the filter. Widen the lane or check must/must_not.")
        return

    prices = sorted(r["total"] for r in kept)
    med = st.median(prices)
    cheaper = sum(1 for p in prices if p < mine)
    print(f"\nPRICE  min ${prices[0]:.2f}  p25 ${prices[len(prices)//4]:.2f}  "
          f"median ${med:.2f}  max ${prices[-1]:.2f}")
    print(f"       we are ${mine:.2f}, which is {mine/med:.2f}x the median; "
          f"{cheaper}/{len(prices)} ({100*cheaper//len(prices)}%) are cheaper than us")

    # Token gap. Browse returns Best Match order, so the head of the list is roughly what
    # a buyer sees beside us. Words common there and absent from our title are the
    # concrete, checkable version of "our title does not look like this lane".
    head = kept[:25]
    freq = collections.Counter()
    for r in head:
        freq.update(set(words(r["title"])))
    mine_words = set(words(my_title))
    print(f"\nTOP-25 TITLE TOKENS WE DO NOT CARRY (freq out of {len(head)}):")
    missing = [(w, c) for w, c in freq.most_common(40)
               if w not in mine_words and c >= max(3, len(head)//5)]
    if missing:
        for w, c in missing[:12]:
            print(f"   {c:>3}/{len(head)}  {w}")
    else:
        print("   none above threshold. Title vocabulary is not the gap here.")

    print(f"\nWHAT RANKS ABOVE US (first {show} by Best Match):")
    for r in kept[:show]:
        print(f"   ${r['total']:7.2f}  {r['title'][:66]}")


def main():
    ap = argparse.ArgumentParser(description="Why impressions do not become clicks")
    ap.add_argument("keys", nargs="*", default=["scuba-mesh-gear-bag-kit", "dive-nav-kit"])
    args = ap.parse_args()
    tok = token()
    for k in args.keys:
        scout(tok, k)
    print(f"\n{'='*78}")
    print("ACTIVE-SIDE ONLY. This is competition and asking price, never demand.")
    print("A title change is cheap and reversible; a price change is neither. Read the")
    print("margin table in verify.py before touching price, and never clear a floor")
    print("against a margin quoted from prose.")


if __name__ == "__main__":
    main()
