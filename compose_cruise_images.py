#!/usr/bin/env python3
"""compose_cruise_images.py - build marketing images for the Cruise Essentials Kit
(single-SKU KIT-cruise-kit): floating phone pouch + magnetic cabin hooks (3pc) +
RFID waterproof passport wallet + cruise lanyard w/ waterproof card holder +
retractable badge reel.

  cruise_hero.png  - 5-across item row + title + red "SHORE - SHIP - CABIN" band
  cruise_value.png - same row + yellow feature banner

Claims stay truthful to the sourced items: floating waterproof phone pouch,
heavy-duty magnetic hooks for steel cabin walls, RFID-blocking faux-leather
passport wallet, cruise lanyard with waterproof ID holder, retractable badge reel.
No extras - the kit ships exactly these 5 pieces.

Local only, no live change. Run: python compose_cruise_images.py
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
    ("PHONE POUCH",  "https://ae-pic-a1.aliexpress-media.com/kf/Scc40d36ff3e4469fa0e3c097d568e162y.jpg"),
    ("CABIN HOOKS",  "https://ae-pic-a1.aliexpress-media.com/kf/S98110551e29c40dd8f62233fcb9961f9k.jpg"),
    ("PASSPORT RFID", "https://ae-pic-a1.aliexpress-media.com/kf/S9b9ceecd36c94dabb70207bfcebab3227.jpg"),
    ("LANYARD",      "https://ae-pic-a1.aliexpress-media.com/kf/S57f36bf7de0b41d08c675ad47d108812q.jpg"),
    ("BADGE REEL",   "https://ae-pic-a1.aliexpress-media.com/kf/S0028ebcdda1f46ada48d5d63886b9423F.jpg"),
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
    ctext(d, W / 2, 55, title, font("impact.ttf", 128), "white")
    ctext(d, W / 2, 235, subtitle, font("arialbd.ttf", 40), "white")
    # 5-across item row, each tile labelled
    side = 280
    gap = (W - 5 * side) // 6
    y0 = 560
    for i, (name, im) in enumerate(photos):
        tx = gap + i * (side + gap)
        c.paste(fit_square(im, side), (tx, y0))
        ctext(d, tx + side / 2, y0 + side + 20, name, font("arialbd.ttf", 32), INK)
    return c, d


def main():
    photos = [(name, fetch(u)) for name, u in ITEMS]
    sub = "Shore Days + Cabin Hacks  -  5 Cruise Must-Haves"

    hero, dh = base(photos, "CRUISE ESSENTIALS KIT", sub)
    dh.rectangle([0, H - 150, W, H], fill=RED)
    check(dh, 380, H - 118, 70)
    ctext(dh, W / 2 + 55, H - 122, "SHORE  -  SHIP  -  CABIN",
          font("arialbd.ttf", 58), "white")
    hero.save(OUT_DIR / "cruise_hero.png")

    val, d = base(photos, "CRUISE ESSENTIALS KIT", sub)
    d.rectangle([0, H - 130, W, H], fill=YELLOW)
    ctext(d, W / 2, H - 106, "FLOATING POUCH  -  MAGNETIC HOOKS  -  RFID WALLET  -  LANYARD  -  BADGE REEL",
          font("arialbd.ttf", 34), INK)
    val.save(OUT_DIR / "cruise_value.png")
    print(f"wrote {OUT_DIR/'cruise_hero.png'}, {OUT_DIR/'cruise_value.png'}")


if __name__ == "__main__":
    main()
