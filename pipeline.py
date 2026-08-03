#!/usr/bin/env python3
"""pipeline.py - scrape an AliExpress URL, then score it in one shot.

Ties scrape.py + score.py together for the "30-second human decision" the spec
asks for: paste a URL, glance at the product, type the landed cost from your
AliExpress checkout and the eBay price you plan to charge -> green/amber/red.

Usage (interactive):
    python pipeline.py "https://www.aliexpress.us/item/....html"
    python pipeline.py "Aliexpress suppliers/Snorkel keeper clip.url"

Usage (non-interactive - pass the numbers):
    python pipeline.py <url> --landed 4.11 --price 12.95 --flags fragile
    python pipeline.py <url> --headless          # once the profile is warm

Landed cost = your AliExpress checkout total, ship-to US, incl. 'Additional
charges'. NOT the listing price. (Scraped price is a reference only - it's the
seller's regional price and often a promo.)
"""

import argparse
import json
import sys
from pathlib import Path

import dedupe
import scrape
import score


def ask_float(prompt, default=None):
    while True:
        raw = input(prompt).strip()
        if not raw and default is not None:
            return default
        try:
            return float(raw)
        except ValueError:
            print("  Enter a number.")


def main():
    ap = argparse.ArgumentParser(description="Scrape + score an AliExpress product")
    ap.add_argument("url", help="AliExpress product URL or a .url shortcut file")
    ap.add_argument("-o", "--out", default="product.json")
    ap.add_argument("--headless", action="store_true",
                    help="run scraper without a window (profile must be warm)")
    ap.add_argument("--gallery-only", action="store_true",
                    help="skip product API; just gallery (no scoring)")
    ap.add_argument("--landed", type=float, help="supplier landed cost (skip prompt)")
    ap.add_argument("--price", type=float, help="planned eBay price (skip prompt)")
    ap.add_argument("--flags", default=None,
                    help=f"risk flags: {', '.join(score.KNOWN_FLAGS)}")
    ap.add_argument("--allow-dup", action="store_true",
                    help="list even if it matches an active wavebreak8 listing")
    args = ap.parse_args()

    url = scrape.read_url(args.url)
    print("Scraping... (a browser window may open - solve any captcha)")
    product = scrape.scrape(url, headless=args.headless,
                            gallery_only=args.gallery_only)

    print("\n--- SCRAPED ---")
    print(f"Title      {product['title'][:70] or '(none)'}")
    ref = product.get("listingPriceText") or product.get("listingPrice") or "(none)"
    promo = product.get("listingPricePromo")
    print(f"Ref price  {ref}" + (f"   (promo shown: {promo})" if promo else "")
          + ("" if product["priceIsUS"] else f"   NON-US {product['region']}"))
    print(f"Gallery    {len(product['imageUrls'])} images")
    print(f"Variations {len(product['variations'])}"
          + (f" (by {product['variesBy']})" if product["variesBy"] else ""))

    if args.gallery_only:
        Path(args.out).write_text(json.dumps(product, indent=2, ensure_ascii=False),
                                  encoding="utf-8")
        print(f"\nWrote {args.out} (gallery-only, not scored).")
        return

    if not product["imageUrls"]:
        print("\nWARNING: no gallery images - check the page before listing.")

    # --- Duplicate guard: don't relist something the store already sells ---
    dups = dedupe.find_duplicates(product["title"])
    if dups:
        print("\n*** DUPLICATE RISK - matches active wavebreak8 listing(s):")
        for lst, s in dups:
            idtxt = lst.get("itemId") or "(no id)"
            print(f"    {s*100:4.0f}%  {lst['title'][:55]}  ${lst['price']}  [{idtxt}]")
        if not args.allow_dup:
            batch = args.landed is not None and args.price is not None
            if batch:
                print("Aborting (batch). Re-run with --allow-dup to override.")
                sys.exit(2)
            try:
                if input("Continue anyway? [y/N]: ").strip().lower() != "y":
                    sys.exit(2)
            except EOFError:
                sys.exit(2)

    # --- Scoring inputs ---
    print("\n--- SCORE ---")
    landed = args.landed if args.landed is not None else ask_float(
        "Landed cost $ (AliExpress checkout total, ship-to US): ")
    price = args.price if args.price is not None else ask_float(
        "Planned eBay price $: ")

    # Batch mode: both numbers supplied on the CLI -> never prompt.
    batch = args.landed is not None and args.price is not None
    if args.flags is not None:
        flags = score.parse_flags(args.flags)
    elif batch:
        flags = []
    else:
        try:
            raw = input(f"Risk flags (comma; {', '.join(score.KNOWN_FLAGS)}; blank=none): ")
        except EOFError:
            raw = ""
        flags = score.parse_flags(raw)

    verdict, fees, profit, margin, reasons = score.grade(price, landed, flags)

    print()
    print(f"Price          ${price:.2f}")
    print(f"Landed cost    ${landed:.2f}")
    print(f"eBay fees      ${fees:.2f}  ({score.FEE_PCT*100:.2f}% + ${score.FIXED_PER_ORDER:.2f})")
    print(f"Profit         ${profit:.2f}")
    print(f"Margin         {margin*100:.1f}%")
    print(f"VERDICT        {verdict}")
    for r in reasons:
        print(f"  - {r}")

    product["score"] = {
        "landedCost": landed,
        "plannedPrice": price,
        "flags": flags,
        "fees": round(fees, 2),
        "profit": round(profit, 2),
        "margin": round(margin, 4),
        "verdict": verdict,
    }
    Path(args.out).write_text(json.dumps(product, indent=2, ensure_ascii=False),
                              encoding="utf-8")
    print(f"\nWrote {args.out}")
    sys.exit(0 if verdict == "GREEN" else 1)


if __name__ == "__main__":
    main()
