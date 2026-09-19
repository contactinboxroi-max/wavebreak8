#!/usr/bin/env python3
"""compose_pool_swim_images.py - build marketing images for the Pool Swim Training
Kit (single-SKU KIT-pool-swim-kit): anti-fog mirrored goggles + silicone swim cap
+ ear plugs & nose clip 2-in-1 set (w/ case) + quick-dry drawstring mesh gear bag.

  pool_swim_hero.png  - 4-across item row + title + red "SEE - SEAL - CARRY" band
  pool_swim_value.png - same row + yellow feature banner

Claims stay truthful to the sourced items: anti-fog mirrored/tinted goggles,
solid silicone swim cap, silicone ear plugs + nose clip set with case, quick-dry
drawstring ventilated mesh bag. No extras - the kit ships exactly these 4 pieces.

Local only, no live change. Run: python compose_pool_swim_images.py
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
    ("ANTI-FOG GOGGLES", "https://ae01.alicdn.com/kf/S5cbf58e0d16a46c79388352ede9979c9e.jpg"),
    ("SILICONE CAP",     "https://ae01.alicdn.com/kf/Sbf37fd6bfcd04013b7940de9c4d48cf2W.jpg"),
    ("EAR + NOSE SET",   "https://ae01.alicdn.com/kf/S3226700fefaa4fd689fd15fd964f86cfk.jpg"),
    ("MESH GEAR BAG",    "https://ae01.alicdn.com/kf/S46e248305ee24f04bdca64e91fc21364y.jpg"),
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
    ctext(d, W / 2, 55, title, font("impact.ttf", 118), "white")
    ctext(d, W / 2, 235, subtitle, font("arialbd.ttf", 40), "white")
    # 4-across item row, each tile labelled
    side = 320
    gap = (W - 4 * side) // 5
    y0 = 560
    for i, (name, im) in enumerate(photos):
        tx = gap + i * (side + gap)
        c.paste(fit_square(im, side), (tx, y0))
        ctext(d, tx + side / 2, y0 + side + 20, name, font("arialbd.ttf", 34), INK)
    return c, d


def main():
    photos = [(name, fetch(u)) for name, u in ITEMS]
    sub = "Everything a Lap Swimmer Needs  -  4 Pool Essentials"

    hero, dh = base(photos, "SWIM TRAINING KIT", sub)
    dh.rectangle([0, H - 150, W, H], fill=RED)
    check(dh, 470, H - 118, 70)
    ctext(dh, W / 2 + 55, H - 122, "SEE  -  SEAL  -  CARRY",
          font("arialbd.ttf", 58), "white")
    hero.save(OUT_DIR / "pool_swim_hero.png")

    val, d = base(photos, "SWIM TRAINING KIT", sub)
    d.rectangle([0, H - 130, W, H], fill=YELLOW)
    ctext(d, W / 2, H - 106, "ANTI-FOG GOGGLES  -  SILICONE CAP  -  EAR & NOSE SET  -  MESH BAG",
          font("arialbd.ttf", 36), INK)
    val.save(OUT_DIR / "pool_swim_value.png")
    print(f"wrote {OUT_DIR/'pool_swim_hero.png'}, {OUT_DIR/'pool_swim_value.png'}")


if __name__ == "__main__":
    main()
