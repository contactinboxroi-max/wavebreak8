#!/usr/bin/env python3
"""compose_kids_images.py - build marketing images for the Kids Snorkel Set.

  kids_hero.png  - 2x2 grid of the 4 color masks + title + red wedge band
  kids_value.png - same grid + yellow feature banner

The listing varies by Color (aspectsImageVariesBy=Color): the per-color picker
swatches come from each SKU's own photo, while the GROUP gallery drives the
search thumbnail + main gallery. These composed images go into the GROUP gallery
only (via pro-style apply), so the color picker is untouched.

Claims stay truthful to the listing: anti-fog lens, dry-top snorkel, soft
silicone seal, shatter-resistant lens, 4 colors, youth fit. No extras.

Local only, no live change. Run: python compose_kids_images.py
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
COLOR_SRC = [
    ("Green",  "https://ae-pic-a1.aliexpress-media.com/kf/Scdaf8490ff8b4c9c8c2e523c2aa919a77.jpg"),
    ("Yellow", "https://ae-pic-a1.aliexpress-media.com/kf/S2b97e90673b944039771c94d01431c99S.jpg"),
    ("Red",    "https://ae-pic-a1.aliexpress-media.com/kf/Sc743e16393d74c18b52ccf13411351b1N.jpg"),
    ("Blue",   "https://ae-pic-a1.aliexpress-media.com/kf/S47fbc4038e7748c3a812d0925d00c049S.jpg"),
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
    ctext(d, W / 2, 55, title, font("impact.ttf", 150), "white")
    ctext(d, W / 2, 235, subtitle, font("arialbd.ttf", 40), "white")
    # 2x2 color grid, each tile labelled
    side = 560
    x0, y0 = (W - 2 * side) // 2, 340
    for i, (name, im) in enumerate(photos):
        r, cc = divmod(i, 2)
        tx, ty = x0 + cc * side, y0 + r * side
        c.paste(fit_square(im, side - 20), (tx + 10, ty + 10))
        ctext(d, tx + side / 2, ty + side - 66, name.upper(), font("arialbd.ttf", 40), INK)
    return c, d


def main():
    photos = [(name, fetch(u)) for name, u in COLOR_SRC]
    sub = "Anti-Fog Mask  ·  Dry-Top Snorkel  ·  Youth Fit"

    hero, dh = base(photos, "KIDS SNORKEL SET", sub)
    dh.rectangle([0, H - 150, W, H], fill=RED)
    check(dh, 300, H - 118, 70)
    ctext(dh, W / 2 + 55, H - 122, "4 COLORS  -  ANTI-FOG  -  DRY-TOP SNORKEL",
          font("arialbd.ttf", 54), "white")
    hero.save(OUT_DIR / "kids_hero.png")

    val, d = base(photos, "KIDS SNORKEL SET", sub)
    d.rectangle([0, H - 130, W, H], fill=YELLOW)
    ctext(d, W / 2, H - 108, "SOFT SILICONE SEAL  -  SHATTER-RESISTANT LENS  -  KID-SIZED",
          font("arialbd.ttf", 44), INK)
    val.save(OUT_DIR / "kids_value.png")
    print(f"wrote {OUT_DIR/'kids_hero.png'}, {OUT_DIR/'kids_value.png'}")


if __name__ == "__main__":
    main()
