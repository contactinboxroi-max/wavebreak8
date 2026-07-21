#!/usr/bin/env python3
"""bundle.py - merge 2-3 scraped products into one wavebreak8 KIT listing.

Bundling is the store's differentiation lever: a kit is a unique SKU nobody
else lists, so buyers can't paste your title into search and undercut you.

Takes existing scraped product .json files (from scrape.py / pipeline.py),
merges their galleries, sums their landed costs (each component is a separate
AliExpress order, so landed costs add), then dedupe-checks and scores the kit
as a single-config listing.

Usage:
    python bundle.py --name "Snorkel Care Kit" --price 24.95 \\
        keeper.json antifog.json mouthpiece.json

    # override total landed (e.g. you re-checked AliExpress carts):
    python bundle.py --name "GoPro Water Combo" --price 29.95 \\
        --landed 11.50 gripfloat.json wriststrap.json lensprotect.json

Notes:
- Kit is sold as ONE configuration (variesBy=null). Pick the component colors
  you'll actually stock; per-component variation grids don't bundle cleanly.
- Multi-supplier reality: a bundle from N AliExpress orders ships as N packages.
  Fine, but factor handling time; eBay rewards fast dispatch.
- eBay gallery cap is 24; we keep the best 12 across components.
"""

import argparse
import json
import sys
from pathlib import Path

import dedupe
import score

EBAY_IMG_CAP = 12


def load_component(path):
    p = Path(path)
    data = json.loads(p.read_text(encoding="utf-8"))
    landed = (data.get("score") or {}).get("landedCost")
    return {
        "file": p.name,
        "title": data.get("title", ""),
        "images": data.get("imageUrls", []) or [],
        "landed": landed,
        "isChoice": bool(data.get("isChoice")),
        "sourceUrl": data.get("sourceUrl", ""),
    }


def merge_images(components, cap=EBAY_IMG_CAP):
    """Round-robin one image from each component so the gallery leads with
    variety, then fill. De-duplicated, capped."""
    out, seen = [], set()
    pools = [list(c["images"]) for c in components]
    while any(pools) and len(out) < cap:
        for pool in pools:
            if pool and len(out) < cap:
                url = pool.pop(0)
                if url not in seen:
                    seen.add(url)
                    out.append(url)
    return out


def main():
    ap = argparse.ArgumentParser(description="Merge scraped products into one kit listing")
    ap.add_argument("components", nargs="+", help="2-3 scraped product .json files")
    ap.add_argument("--name", required=True, help="kit title, e.g. 'Snorkel Care Kit'")
    ap.add_argument("--price", type=float, required=True, help="planned eBay kit price")
    ap.add_argument("--landed", type=float, default=None,
                    help="override total landed (default = sum of components)")
    ap.add_argument("--flags", default="", help=f"risk flags: {', '.join(score.KNOWN_FLAGS)}")
    ap.add_argument("-o", "--out", default=None, help="output json (default from --name)")
    ap.add_argument("--allow-dup", action="store_true")
    args = ap.parse_args()

    if not 2 <= len(args.components) <= 3:
        sys.exit("A kit needs 2-3 components.")

    comps = [load_component(c) for c in args.components]

    # --- Landed cost: sum components, or use override ---
    missing = [c["file"] for c in comps if c["landed"] is None]
    if args.landed is not None:
        landed = args.landed
        landed_note = f"override ${landed:.2f}"
    elif missing:
        sys.exit("Missing landedCost in: " + ", ".join(missing) +
                 ". Score those first, or pass --landed <total>.")
    else:
        landed = sum(c["landed"] for c in comps)
        parts = " + ".join(f"${c['landed']:.2f}" for c in comps)
        landed_note = (f"{parts} = ${landed:.2f}  "
                       "[UPPER BOUND: sums each component's standalone landed, so it "
                       "triple-counts shipping. A bundle checks out as ONE cart with a "
                       "single shipping fee, so the real landed is lower. Verify with a "
                       "live 3-item cart and pass --landed <real total>.]")

    images = merge_images(comps)

    print("=== KIT ===")
    print(f"Name    {args.name}")
    print("Parts   " + " | ".join(c["title"][:32] for c in comps))
    print(f"Images  {len(images)} (merged from {len(comps)} products)")
    print(f"Landed  {landed_note}")

    # Choice check: free ship on $10+ carts (cross-seller) + consolidated
    # shipment only applies if EVERY component is Choice-tagged.
    non_choice = [c["file"] for c in comps if not c["isChoice"]]
    if non_choice:
        print("Choice  MIXED - not Choice: " + ", ".join(non_choice))
        print("        -> free-ship $10+ threshold may not apply; landed carries "
              "shipping and the kit may ship as separate parcels.")
    else:
        print("Choice  all components Choice -> free ship $10+, consolidated shipment")

    # --- Duplicate guard (kit titles are usually unique, but check) ---
    dups = dedupe.find_duplicates(args.name)
    if dups:
        print("\n*** DUPLICATE RISK:")
        for lst, s in dups:
            print(f"    {s*100:4.0f}%  {lst['title'][:50]}  ${lst['price']}")
        if not args.allow_dup:
            sys.exit("Aborting. Re-run with --allow-dup to override.")

    # --- Score ---
    flags = score.parse_flags(args.flags)
    verdict, fees, profit, margin, reasons = score.grade(args.price, landed, flags)

    print("\n=== SCORE ===")
    print(f"Price          ${args.price:.2f}")
    print(f"Landed cost    ${landed:.2f}")
    print(f"eBay fees      ${fees:.2f}  ({score.FEE_PCT*100:.2f}% + ${score.FIXED_PER_ORDER:.2f})")
    print(f"Profit         ${profit:.2f}")
    print(f"Margin         {margin*100:.1f}%")
    print(f"VERDICT        {verdict}")
    for r in reasons:
        print(f"  - {r}")

    kit = {
        "title": args.name,
        "type": "bundle",
        "variesBy": None,
        "variations": [],
        "allChoice": not non_choice,
        "components": [
            {"title": c["title"], "landed": c["landed"], "isChoice": c["isChoice"],
             "sourceUrl": c["sourceUrl"], "file": c["file"]} for c in comps
        ],
        "imageUrls": images,
        "score": {
            "landedCost": round(landed, 2),
            "plannedPrice": args.price,
            "flags": flags,
            "fees": round(fees, 2),
            "profit": round(profit, 2),
            "margin": round(margin, 4),
            "verdict": verdict,
        },
    }
    out = args.out or (args.name.lower().replace(" ", "_") + ".json")
    Path(out).write_text(json.dumps(kit, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nWrote {out}")
    sys.exit(0 if verdict == "GREEN" else 1)


if __name__ == "__main__":
    main()
