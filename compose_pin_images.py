#!/usr/bin/env python3
"""compose_pin_images.py - TALL (2:3) pin images, one per live listing.

WHY THIS EXISTS, AND IT IS A MEASURED GAP RATHER THAN A TASTE CALL. Every pin so far used the
eBay listing's PRIMARY image, which is SQUARE (1600x1600), because that is what eBay's gallery
wants. Pinterest's feed is built for 2:3 VERTICAL (1000x1500). A square pin therefore occupies
about two thirds of the vertical space a tall pin does in the same feed, which is the space that
decides whether someone stops scrolling. Nothing is wrong with the square pins; they simply give
up a third of their own real estate.

WHAT THIS COMPOSES. A 1000x1500 frame per listing: a deep header carrying the kit name, the
existing hero PNG large in the middle on white, and a footer carrying the price, the free
shipping line and the store promise. It REUSES the hero PNGs that are already composed, measured
and EPS-hosted for the listings, so no new artwork is invented and the product shown is exactly
the product the listing ships. That matters on an account with two negatives: a pin image that
shows something we do not sell is the not-as-described failure class, and it is the reason stock
photos were declined for this store.

TWO CHANGES FROM THE FIRST VERSION, both from brand.py:

1. THE FOOTER WAS TEAL AND IS NOW GOLD. White on the old teal #0D9488 is 3.79:1, which is only
   just acceptable for large text and fails for anything small. Gold with ink on it is 12.8:1,
   and it makes the price the loudest thing in the frame, which is what a shopper is scanning for.

2. TYPE AND PALETTE COME FROM brand.py. The old file hardcoded its own navy, teal, ink and grey,
   so it could drift from the listing images. It cannot now.

The hero is PADDED, never cropped. A crop could cut a product's edges off, and these heroes are
already composed at a deliberate scale.

    python compose_pin_images.py                 # all, active palette
    python compose_pin_images.py kayak-seat-kit  # just one
    python compose_pin_images.py --variant B     # the other palette, suffixed filenames
NO em dashes anywhere (project rule).
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import brand as B

ROOT = Path(__file__).parent
IMG_DIR = ROOT / "kit images"
OUT_DIR = IMG_DIR / "pins"
OUT_DIR.mkdir(parents=True, exist_ok=True)

W, H = B.SURFACES["pin"]

# listing key -> the hero PNG that listing already publishes. Verified present for all 18.
HERO = {
    "pro-dive-kit": "kit_hero.png",
    "snorkel-care-kit": "care_hero.png",
    "kids-snorkel-set": "kids_hero.png",
    "family-bundle": "family_hero.png",
    "beach-dry-set-v4": "beach4_hero.png",
    "dive-nav-kit": "dive_nav_hero_clean.png",
    "cruise-kit": "cruise_hero.png",
    "pool-swim-kit": "pool_swim_hero.png",
    "adventure-drybag-kit": "adv_drybag_hero.png",
    "swim-buoy-kit": "swim_buoy_hero.png",
    "dive-light-kit": "dive_light_hero.png",
    "kayak-deck-bag-kit": "kayak_deck_bag_hero.png",
    "scuba-mesh-gear-bag-kit": "scuba_gear_bag_hero.png",
    "surf-changing-mat-kit": "surf_changing_mat_hero.png",
    "ski-snowboard-travel-kit": "ski_travel_hero.png",
    "fishing-tool-kit": "fishing_tool_hero.png",
    "kayak-seat-kit": "kayak_seat_hero.png",
    "fishing-pliers": "pliers_hero.png",
}


def compose(key, hook, price, variant, style="P3a"):
    """One pin. The LAYOUT comes from brand_pin_styles, the product from the listing's hero.

    The hero PNG is REUSED rather than re-rendered, so the pin shows exactly the product the
    listing ships. On an account with two negatives, a pin image showing something we do not
    sell is the not-as-described failure class, and it is why stock photos were declined.
    """
    from brand_pin_styles import STYLES

    if style not in STYLES:
        raise KeyError(f"unknown pin style {style!r}; known: {sorted(STYLES)}")
    src = IMG_DIR / HERO[key]
    if not src.exists():
        print(f"  SKIP {key}: missing {src.name}")
        return None

    canvas = Image.new("RGB", (W, H), B.col("surface", variant)).convert("RGBA")
    canvas = STYLES[style][1](canvas, hook, price, variant, path=src)

    suffix = "" if variant == B.ACTIVE else f"_{variant}"
    out = OUT_DIR / f"{key}__{style}{suffix}.png"
    canvas.convert("RGB").save(out)
    return out


def main():
    args = [a for a in sys.argv[1:]]
    variant = B.ACTIVE
    style = "P3a"
    if "--variant" in args:
        i = args.index("--variant")
        variant = args[i + 1].upper()
        del args[i:i + 2]
    if "--style" in args:
        i = args.index("--style")
        style = args[i + 1]
        del args[i:i + 2]
    if variant not in B.PALETTES:
        sys.exit(f"unknown palette {variant!r}; expected one of {sorted(B.PALETTES)}")

    from brand_pin_styles import STYLES
    if style not in STYLES:
        sys.exit(f"unknown style {style!r}; known: {', '.join(sorted(STYLES))}")

    data = json.loads((ROOT / "listings.json").read_text(encoding="utf-8"))
    live = {x["key"]: x for x in data["listings"]}
    keys = args or [k for k in HERO if k in live]
    unknown = [k for k in keys if k not in live]
    if unknown:
        sys.exit(f"Not a live listing key: {unknown}")

    print(B.describe(variant))
    print(f"style {style}: {STYLES[style][0]}\n")
    made = 0
    for key in keys:
        lst = live[key]
        # The hook comes from marketing_pins.COPY, so the pin IMAGE and the pin TEXT always agree.
        from marketing_pins import COPY
        hook = COPY[key]["hook"]
        price = lst["tiers"][0]["price"]
        out = compose(key, hook, price, variant, style)
        if out:
            made += 1
            print(f"  {key:28} {out.name:36} {Image.open(out).size}  "
                  f"{out.stat().st_size // 1024} KB")
    print(f"\n{made} pin image(s) in {OUT_DIR}")
    print("Next: upload each to EPS and point the pin at it, so the pin is 2:3 instead of square.")


def compose_test_set(keys, variant=None):
    """Compose EVERY style for every key, for the layout A/B.

    All eight styles for one listing share the hook, the price and the product, so the ONLY
    variable between them is the LAYOUT. That is what makes the comparison mean something:
    if the hooks differed too, a win could be the copy rather than the design.
    """
    from brand_pin_styles import STYLES
    from marketing_pins import COPY

    variant = variant or B.ACTIVE
    data = json.loads((ROOT / "listings.json").read_text(encoding="utf-8"))
    live = {x["key"]: x for x in data["listings"]}
    made = []
    for key in keys:
        if key not in live:
            print(f"  SKIP {key}: not a live listing")
            continue
        hook = COPY[key]["hook"]
        price = live[key]["tiers"][0]["price"]
        for style in sorted(STYLES):
            out = compose(key, hook, price, variant, style)
            if out:
                made.append((key, style, out))
        print(f"  {key:28} {len(STYLES)} styles")
    print(f"\n{len(made)} test pin(s) in {OUT_DIR}")
    return made


if __name__ == "__main__":
    main()
