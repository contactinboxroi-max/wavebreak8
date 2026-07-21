#!/usr/bin/env python3
"""dedupe.py - guard against listing a product wavebreak8 already sells.

Two of our four scored samples (keeper, antifog) duplicate live listings. eBay
penalizes duplicate listings and it hurts a rehabilitated account, so the
pipeline checks every new scrape against the store's active inventory BEFORE
listing.

Data source: inventory.json - a hand-captured snapshot of active listings
(STOPGAP). When the eBay Inventory API is approved, refresh_inventory() should
replace it with a live pull; the matching logic below stays the same.

Usage (standalone):
    python dedupe.py "20ml Anti Fog Spray for Glasses Windshield Defogger"
    python dedupe.py --json antifog.json

Programmatic:
    import dedupe
    hits = dedupe.find_duplicates(title)   # list of (listing, score) worst-first
    dedupe.is_duplicate(title)             # bool, uses DEFAULT_THRESHOLD
"""

import argparse
import json
import re
import sys
from pathlib import Path

INVENTORY = Path(__file__).with_name("inventory.json")

# Overlap coefficient at/above this = flag as probable duplicate.
# (|intersection| / |smaller set|. Robust to verbose AliExpress titles, which
#  Jaccard over-penalizes.)
DEFAULT_THRESHOLD = 0.50

# Require at least this many shared meaningful tokens. Guards against a single
# niche-common word (e.g. 'snorkel') scoring 50%+ on a short title like a kit
# name, which would false-flag every snorkel listing.
MIN_SHARED = 2

# Words too generic to signal a duplicate on their own (niche-wide vocab).
STOPWORDS = {
    "the", "a", "an", "for", "and", "with", "of", "to", "in", "is", "your",
    "set", "kit", "pack", "new", "us", "usa", "pcs", "pc", "ml", "cm", "mm",
    "portable", "premium", "quality", "professional", "universal",
}


def tokenize(text):
    """Lowercase alnum tokens, drop stopwords and pure numbers."""
    toks = re.findall(r"[a-z0-9]+", (text or "").lower())
    return {t for t in toks if t not in STOPWORDS and not t.isdigit()}


def load_inventory(path=INVENTORY):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return data.get("listings", [])


def _listing_tokens(listing):
    """Union of the listing's keyword tokens and its title tokens.

    Keywords are run through tokenize() too, so a hyphenated keyword like
    'anti-fog' becomes {'anti','fog'} and can match a title that writes it
    as two words.
    """
    toks = set()
    for k in listing.get("keywords", []):
        toks |= tokenize(k)
    toks |= tokenize(listing.get("title", ""))
    return toks


def similarity(new_tokens, listing):
    """Overlap coefficient: |intersection| / |smaller token set|.

    Returns 0 unless at least MIN_SHARED meaningful tokens overlap, so a lone
    niche-common word can't push a short title over the threshold.
    """
    lt = _listing_tokens(listing)
    if not new_tokens or not lt:
        return 0.0
    inter = new_tokens & lt
    if len(inter) < MIN_SHARED:
        return 0.0
    return len(inter) / min(len(new_tokens), len(lt))


def find_duplicates(title, listings=None, threshold=DEFAULT_THRESHOLD):
    """Return [(listing, score), ...] at/above threshold, highest score first."""
    if listings is None:
        listings = load_inventory()
    new_tokens = tokenize(title)
    hits = []
    for lst in listings:
        s = similarity(new_tokens, lst)
        if s >= threshold:
            hits.append((lst, s))
    hits.sort(key=lambda x: x[1], reverse=True)
    return hits


def is_duplicate(title, listings=None, threshold=DEFAULT_THRESHOLD):
    return bool(find_duplicates(title, listings, threshold))


def main():
    ap = argparse.ArgumentParser(description="Check a product title against active wavebreak8 listings")
    ap.add_argument("title", nargs="?", help="product title to check")
    ap.add_argument("--json", help="read title from a scraped product .json instead")
    ap.add_argument("--threshold", type=float, default=DEFAULT_THRESHOLD)
    args = ap.parse_args()

    if args.json:
        title = json.loads(Path(args.json).read_text(encoding="utf-8")).get("title", "")
    elif args.title:
        title = args.title
    else:
        sys.exit("Give a title or --json <file>.")

    hits = find_duplicates(title, threshold=args.threshold)
    print(f"New: {title[:70]}")
    if not hits:
        print("No duplicate in active listings. Clear to list.")
        sys.exit(0)

    print(f"\nDUPLICATE RISK - {len(hits)} match(es):")
    for lst, s in hits:
        idtxt = lst.get("itemId") or "(no id)"
        print(f"  {s*100:4.0f}%  {lst['title'][:60]}  ${lst['price']}  [{idtxt}]")
    sys.exit(1)


if __name__ == "__main__":
    main()
