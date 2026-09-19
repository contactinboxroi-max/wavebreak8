#!/usr/bin/env python3
"""compose_dive_nav_images.py - build marketing images for the Dive Navigation Kit
(single-SKU KIT-dive-nav-kit): wrist dive compass + underwater writing slate
w/ pencil + quick-release coil gear lanyard.

  dive_nav_hero.png  - 3-across item row + title + red "NAVIGATE-LOG-SECURE" band
  dive_nav_value.png - same row + yellow feature banner

Claims stay truthful to the sourced items: luminous side-read wrist compass,
waterproof reusable writing slate WITH pencil, quick-release spring-coil lanyard.
No extras - the kit ships exactly these 3 pieces.

Local only, no live change. Run: python compose_dive_nav_images.py
"""
import io
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFont

import brand as B

# The active palette. ONE constant in brand.py re-skins every script that uses
# these roles, which is why they are lookups rather than tuples now.
V = B.ACTIVE

OUT_DIR = Path(__file__).with_name("kit images")
OUT_DIR.mkdir(exist_ok=True)

W = H = 1600
TEAL = B.col("deep", V)
INK = B.col("ink", V)
YELLOW = B.col("gold", V)
RED = B.col("deep", V)
ITEMS = [
    ("COMPASS",       "https://ae-pic-a1.aliexpress-media.com/kf/Secd6d4622454479fb406f78deb6b85ac8.jpg"),
    ("SLATE + PENCIL", "https://ae-pic-a1.aliexpress-media.com/kf/Sebaa95c0d29b4df98d7c6205fbd65f6dr.jpg"),
    ("COIL LANYARD",   "https://ae-pic-a1.aliexpress-media.com/kf/Sfc9c84f26cf64f648bfef110a26b251bQ.jpg"),
]


def font(name, size):
    """Brand faces, resolved by the brand loader.

    MIGRATED 2026-09-19. The old version asked for `C:/Windows/Fonts/<name>`, which on Linux
    does not exist, so Pillow silently fell back to a bitmap face and every title rendered at
    roughly a fifth of the intended width with no error. brand.load() fails loud instead, and
    the display face ships in the repo so both machines render the same width.
    """
    low = name.lower()
    if "impact" in low or "ariblk" in low or "black" in low:
        return B.display(size)
    return B.text(size, bold=("bd" in low or "bold" in low))

def fetch(url):
    r = requests.get(url, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
    r.raise_for_status()
    return Image.open(io.BytesIO(r.content)).convert("RGB")


def fit_square(img, side):
    im = img.copy()
    im.thumbnail((side, side), Image.LANCZOS)
    sq = Image.new("RGB", (side, side), "white")
    sq.paste(im, ((side - im.width) // 2, (side - im.height) // 2))
    return sq


def ctext(d, cx, y, text, fnt, fill):
    w = d.textbbox((0, 0), text, font=fnt)[2]
    d.text((cx - w / 2, y), text, font=fnt, fill=fill)


def check(d, x, y, s, color=(16, 185, 129)):
    d.line([(x, y + s * 0.55), (x + s * 0.35, y + s * 0.9)], fill=color, width=max(3, s // 8))
    d.line([(x + s * 0.35, y + s * 0.9), (x + s, y)], fill=color, width=max(3, s // 8))


def base(photos, title, subtitle):
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 300], fill=TEAL)
    ctext(d, W / 2, 55, title, font("impact.ttf", 140), "white")
    ctext(d, W / 2, 235, subtitle, font("arialbd.ttf", 38), "white")
    # 3-across item row, each tile labelled
    side = 460
    gap = (W - 3 * side) // 4
    y0 = 440
    for i, (name, im) in enumerate(photos):
        tx = gap + i * (side + gap)
        c.paste(fit_square(im, side), (tx, y0))
        ctext(d, tx + side / 2, y0 + side + 24, name, font("arialbd.ttf", 40), INK)
    return c, d


def main():
    photos = [(name, fetch(u)) for name, u in ITEMS]
    sub = "Wrist Compass  ·  Writing Slate + Pencil  ·  Coil Gear Lanyard"

    hero, dh = base(photos, "DIVE NAVIGATION KIT", sub)
    dh.rectangle([0, H - 150, W, H], fill=RED)
    check(dh, 340, H - 118, 70)
    ctext(dh, W / 2 + 55, H - 122, "NAVIGATE  -  LOG  -  SECURE",
          font("arialbd.ttf", 58), "white")
    hero.save(OUT_DIR / "dive_nav_hero.png")

    val, d = base(photos, "DIVE NAVIGATION KIT", sub)
    d.rectangle([0, H - 130, W, H], fill=YELLOW)
    ctext(d, W / 2, H - 108, "LUMINOUS COMPASS  -  WATERPROOF SLATE  -  QUICK-RELEASE COIL",
          font("arialbd.ttf", 42), INK)
    val.save(OUT_DIR / "dive_nav_value.png")
    print(f"wrote {OUT_DIR/'dive_nav_hero.png'}, {OUT_DIR/'dive_nav_value.png'}")


if __name__ == "__main__":
    main()
