#!/usr/bin/env python3
"""audit_specifics.py - READ-ONLY. Item-specifics completeness audit.

For each live listing: pull current ItemSpecifics (Trading GetItem) and diff
against eBay's recommended specifics for that leaf category (Trading
GetCategorySpecifics). Prints a per-listing "missing recommended specifics"
punch list = free impression eligibility. Makes NO changes.

    python audit_specifics.py
"""
import re
import sys

import list as L
from active_listings import trading, tag

LISTINGS = {
    "157159947957": "Pro Dive",
    "158086617150": "Snorkel Care",
    "158091394019": "Kids",
    "158092139802": "Family",
    "158106701694": "Beach",
    "158112804122": "Dive Nav",
    "158117343063": "Cruise",
}


def item_specifics(xml):
    """Return dict {name: value} from the top-level ItemSpecifics block
    (ignores variation-specific NameValueLists inside <Variations>)."""
    top = xml.split("<Variations>")[0]
    block = ""
    m = re.search(r"<ItemSpecifics>(.*?)</ItemSpecifics>", top, re.S)
    if m:
        block = m.group(1)
    out = {}
    for nv in re.findall(r"<NameValueList>(.*?)</NameValueList>", block, re.S):
        n = tag(nv, "Name")
        v = "; ".join(re.findall(r"<Value>(.*?)</Value>", nv, re.S))
        if n:
            out[n] = v
    return out


def recommended(token, cat, cache):
    """eBay recommended specific NAMES for a category, with importance flag."""
    if cat in cache:
        return cache[cat]
    xml = trading("GetCategorySpecifics", token, f"<CategoryID>{cat}</CategoryID>")
    ack = tag(xml, "Ack")
    recs = []
    for nr in re.findall(r"<NameRecommendation>(.*?)</NameRecommendation>", xml, re.S):
        name = tag(nr, "Name")
        # ValidationRules/MinValues>=1 => eBay treats it as required/important
        minv = tag(nr, "MinValues")
        usage = tag(nr, "RelationshipLength")  # not always present
        if name:
            recs.append((name, minv))
    cache[cat] = (ack, recs)
    return cache[cat]


def main():
    tok = L.mint_access_token()
    print(f"ENV {L.env_name()}  item-specifics audit\n")
    cache = {}
    for iid, name in LISTINGS.items():
        xml = trading("GetItem", tok,
                      f"<ItemID>{iid}</ItemID><DetailLevel>ReturnAll</DetailLevel>")
        cat = tag(xml, "PrimaryCategoryID") or tag(xml, "CategoryID")
        have = item_specifics(xml)
        ack, recs = recommended(tok, cat, cache)
        have_keys = {k.lower() for k in have}
        missing = [rn for rn, _ in recs if rn.lower() not in have_keys]
        print(f"=== {name}  {iid}  cat {cat}  (GetCategorySpecifics Ack={ack}) ===")
        print(f"  HAVE ({len(have)}): {', '.join(sorted(have)) or '(none)'}")
        if recs:
            print(f"  MISSING recommended ({len(missing)}): "
                  f"{', '.join(missing) or '(none - complete)'}")
        else:
            print("  MISSING recommended: (no reco list returned - see note)")
        print()


if __name__ == "__main__":
    main()
