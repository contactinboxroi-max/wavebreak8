#!/usr/bin/env python3
"""compose_dive_nav_hero_clean.py - a TEXT-FREE primary gallery image for the
Dive Navigation Kit (158112804122, SKU KIT-dive-nav-kit).

WHY THIS EXISTS, measured 2026-09-15. Over 2026-08-15..09-14 the promoted
campaign served this listing 637 ad impressions, MORE than any other listing in
the store including pro-dive, and it produced ZERO clicks. Across the same
window pro-dive took 11 clicks on 576 ad impressions (1.91%) while the other 15
kits took 1 click on 2643 (0.04%). Exposure is therefore NOT the binding
constraint and raising the promoted bid buys more of something nobody clicks.

The variable never tested is the FIRST gallery image. `dive_nav_hero.png` is a
composed banner: a teal header bar carrying "DIVE NAVIGATION KIT", three small
items floating on white, and a red footer band. In a search grid the product
occupies maybe 15% of the pixels. pro-dive uses the SAME template but its
centre photo is large and instantly readable as a mask and snorkel, and the
best-clicking listing in the store (the legacy sunglasses) is a raw product
shot filling the frame with no text at all.

Added text, borders and watermarks on the PRIMARY image are also against
eBay's own picture standards, so the banner is a ranking exposure on top of a
click-through one.

So: product large, edge to edge, on white, NO text, NO bars, NO borders. All
three pieces stay visible because the listing sells a 3 piece kit and showing
one item would misrepresent it. The composed panels are NOT deleted, they move
down the gallery where the buyer has already clicked and the text earns its
place.

Sources are the same three locked component photos compose_dive_nav_images.py
uses. NOTE: the AliExpress PDP is unreachable from a cloud session but
`ae-pic-a1.aliexpress-media.com` answers 200, so this runs anywhere.

Local only, no live change. Run: python compose_dive_nav_hero_clean.py
"""
import io
from pathlib import Path

import requests
from PIL import Image

import brand as B

# The active palette. ONE constant in brand.py re-skins every script that uses
# these roles, which is why they are lookups rather than tuples now.
V = B.ACTIVE

OUT_DIR = Path(__file__).with_name("kit images")
OUT_DIR.mkdir(exist_ok=True)

W = H = 1600

# Same locked component photos as compose_dive_nav_images.py.
COMPASS = "https://ae-pic-a1.aliexpress-media.com/kf/Secd6d4622454479fb406f78deb6b85ac8.jpg"
SLATE = "https://ae-pic-a1.aliexpress-media.com/kf/Sebaa95c0d29b4df98d7c6205fbd65f6dr.jpg"
LANYARD = "https://ae-pic-a1.aliexpress-media.com/kf/Sfc9c84f26cf64f648bfef110a26b251bQ.jpg"

# Pre-crops that drop the supplier's own inset panels. Those insets are small,
# low-contrast and carry their own baked-in captions, which is exactly the
# clutter this image exists to remove.
PRECROP = {
    "compass": (395, 0, 800, 760),   # keep the main wrist compass, drop glow + side views
    "slate": None,
    "lanyard": (0, 0, 1000, 755),    # drop the pale grey "how it clips" inset
}

# x0, y0, x1, y1 boxes each item is scaled to FIT and then centred inside.
# Deliberately non-overlapping: every source sits on white, so an overlap would
# paste one item's white background over another item.
REGIONS = {
    "compass": (55, 60, 655, 1545),
    "slate": (700, 55, 1560, 895),
    "lanyard": (690, 925, 1570, 1550),
}


def fetch(url):
    r = requests.get(url, timeout=40, headers={"User-Agent": "Mozilla/5.0"})
    r.raise_for_status()
    return Image.open(io.BytesIO(r.content)).convert("RGB")


def trim(im, thresh=244, pad=4):
    """Crop away the white studio background so scaling fills the region."""
    mask = im.convert("L").point(lambda p: 0 if p >= thresh else 255)
    bb = mask.getbbox()
    if not bb:
        return im
    l, t, r, b = bb
    return im.crop((max(0, l - pad), max(0, t - pad),
                    min(im.width, r + pad), min(im.height, b + pad)))


def place(canvas, im, box):
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    s = min(bw / im.width, bh / im.height)
    im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))),
                   Image.LANCZOS)
    canvas.paste(im, (x0 + (bw - im.width) // 2, y0 + (bh - im.height) // 2))


def build():
    canvas = Image.new("RGB", (W, H), "white")
    for name, url in (("compass", COMPASS), ("slate", SLATE), ("lanyard", LANYARD)):
        im = fetch(url)
        cb = PRECROP.get(name)
        if cb:
            im = im.crop(cb)
        place(canvas, trim(im), REGIONS[name])
    out = OUT_DIR / "dive_nav_hero_clean.png"
    canvas.save(out)
    print(f"wrote {out}  {canvas.size}")
    return out


if __name__ == "__main__":
    build()
