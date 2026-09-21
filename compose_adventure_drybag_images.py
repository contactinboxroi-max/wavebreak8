#!/usr/bin/env python3
"""compose_adventure_drybag_images.py - Adventure Dry Bag Kit marketing images.

The MOAT is the SIZE LADDER, not one bag. Sell the total dry-bag SYSTEM:
  1 heavy-duty 20L main bag (the haul) + 5 ultralight nesting bags 2-20L
  (sort gear by size/activity) + IPX8 floating phone pouch (in the water).

Outputs:
  adv_drybag_hero.png  - all 3 items on white, teal header, red "6 DRY BAGS" band (thumbnail)
  adv_drybag_value.png - size-ladder infographic (2L->20L capacities + use cases)

    python compose_adventure_drybag_images.py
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
DEEP = B.col("deep", V)
INK = B.col("ink", V)
YELLOW = B.col("gold", V)
GREY = B.col("ink_soft", V)
RED = B.col("deep", V)
GREEN = B.col("good", V)
SRC = {
    "bag":    "https://ae01.alicdn.com/kf/Sb466ec0d5c16485e96b79f8ad1e9bfcbR.jpg",   # rugged 20L roll-top
    "nested": "https://ae01.alicdn.com/kf/Sab04e7d11fa34905be63dfca450ad021v.jpg",   # 5PC nested set 2-20L
    # REPLACED 2026-09-22. The original pouch supplier 3256809762426441 went DEAD (renders
    # "can not be found"), so this points at the live replacement 3256811891315035 instead.
    # **THE PUBLISHED GALLERY WAS BUILT FROM THE OLD URL AND HAS NOT BEEN REPUBLISHED.** The
    # recipe is correct and the live frame is not, which is a pending state rather than a
    # finished one: re-render this script, EPS-upload, and PUT before treating the live
    # adventure hero as showing what ships. See fulfillment.json for the swap record.
    "pouch":  "https://ae-pic-a1.aliexpress-media.com/kf/S83818ad803d645fdbb1304dcba6ee7fdB.jpg",   # IPX8 floating phone pouch
}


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


def fit(img, box_w, box_h):
    im = img.copy()
    im.thumbnail((box_w, box_h), Image.LANCZOS)
    return im


def paste_center(canvas, img, cx, cy):
    x0, y0 = int(cx - img.width / 2), int(cy - img.height / 2)
    canvas.paste(img, (x0, y0))
    return (x0, y0, img.width, img.height)


def ctext(d, cx, y, text, fnt, fill):
    w = d.textbbox((0, 0), text, font=fnt)[2]
    d.text((cx - w / 2, y), text, font=fnt, fill=fill)


def check(d, x, y, s, color=GREEN):
    d.line([(x, y + s * 0.55), (x + s * 0.35, y + s * 0.9)], fill=color, width=max(3, s // 8))
    d.line([(x + s * 0.35, y + s * 0.9), (x + s, y)], fill=color, width=max(3, s // 8))


def main():
    imgs = {k: fetch(v) for k, v in SRC.items()}

    # ---------- HERO (search thumbnail) ----------
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 300], fill=TEAL)
    ctext(d, W / 2, 40, "DRY BAG KIT", font("impact.ttf", 150), "white")
    ctext(d, W / 2, 228, "20L Bag  +  5 Nesting Bags 2-20L  +  Floating Phone Pouch",
          font("arialbd.ttf", 40), "white")
    # bag source is a 4-color array (purple/green/orange/blue); only BLUE ships,
    # so crop to the rightmost (Blue) bag - honest to the shipped item, no "4 bags" optics.
    bw, bh = imgs["bag"].size
    bag_blue = imgs["bag"].crop((int(bw * 0.72), int(bh * 0.16), bw, int(bh * 0.97)))
    bag = fit(bag_blue, 620, 660)
    paste_center(c, bag, 430, 700)
    nested = fit(imgs["nested"], 640, 600)
    paste_center(c, nested, 1120, 640)
    pouch = fit(imgs["pouch"], 380, 380)
    paste_center(c, pouch, 1210, 1060)
    d.rectangle([0, H - 150, W, H], fill=RED)
    check(d, 250, H - 118, 70)
    ctext(d, W / 2 + 55, H - 122, "6 DRY BAGS + PHONE POUCH - ALL SIZES",
          font("arialbd.ttf", 56), "white")
    c.save(OUT_DIR / "adv_drybag_hero.png")

    # ---------- VALUE (size-ladder infographic) ----------
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 230], fill=DEEP)
    ctext(d, W / 2, 26, "ONE KIT, EVERY SIZE", font("impact.ttf", 128), "white")
    ctext(d, W / 2, 172, "2L to 20L - a dry bag for every job", font("arialbd.ttf", 40), "white")
    nested = fit(imgs["nested"], 720, 760)
    paste_center(c, nested, 440, 700)
    rows = [
        ("20L", "main haul - towel, clothes, gear"),
        ("15L", "day pack - jacket + kit"),
        ("10L", "food & snacks dry"),
        ("5L",  "electronics & docs"),
        ("2L",  "keys, cash, cards"),
        ("Phone pouch", "floats - use it IN the water"),
    ]
    fx, fy = 880, 330
    for i, (cap, use) in enumerate(rows):
        y = fy + i * 138
        check(d, fx, y, 58)
        d.text((fx + 92, y - 18), cap, font=font("impact.ttf", 62), fill=DEEP)
        d.text((fx + 92, y + 52), use, font=font("arial.ttf", 36), fill=GREY)
    d.rectangle([0, H - 130, W, H], fill=YELLOW)
    ctext(d, W / 2, H - 106, "KAYAK  -  FISHING  -  CAMPING  -  RAFTING  -  BEACH",
          font("arialbd.ttf", 50), INK)
    c.save(OUT_DIR / "adv_drybag_value.png")

    print("wrote:", *(str(OUT_DIR / f) for f in ("adv_drybag_hero.png", "adv_drybag_value.png")))


if __name__ == "__main__":
    main()
