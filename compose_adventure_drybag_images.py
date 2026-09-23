#!/usr/bin/env python3
"""compose_adventure_drybag_images.py - Adventure Dry Bag Kit marketing images.

Sell the total dry-bag SYSTEM:
  1 heavy-duty 20L main bag (the haul) + 5 small nesting bags, about 1.5L to 6L
  (sort gear inside the main bag) + IPX8 floating phone pouch (in the water).

**THE NESTING SIZES WERE CORRECTED 2026-09-23 (owner go, freeze override).** Both frames said
"2-20L" and the value frame listed 20L / 15L / 10L / 5L / 2L rows for the set. Those numbers came
from the supplier's TITLE; the supplier's own size chart (S950385e592a5492e81c1ffca2542c90b0)
reads 1.5L / 2.5L / 3.5L / 4.5L / 6L. Do not put a nesting-bag size above 6L back on any frame.
The same pass fixed two layout collisions the re-skin had introduced: the pouch photo covered the
bottom of the nested-set photo, and the footer check mark was drawn on top of the "6".

Outputs:
  adv_drybag_hero.png  - all 3 items on white, teal header, "6 DRY BAGS" band (thumbnail)
  adv_drybag_value.png - what is in the box: the 20L bag, the 5 real nesting sizes, the pouch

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
    # SWAPPED 2026-09-23. The old photo (Sab04e7d11fa34905be63dfca450ad021v) showed FIVE single-colour
    # sets, 25 bags, while one mixed set of 5 ships. This is the supplier's own "mixed 5pcs"
    # swatch (3256806958014542): navy, black, green, orange, red, which is exactly what ships.
    "nested": "https://ae01.alicdn.com/kf/S4c38750fcbd04426920354091e48fd2eU.jpg",   # 5PC mixed set, 1.5L to 6L
    # REPLACED 2026-09-22. The original pouch supplier 3256809762426441 went DEAD (renders
    # "can not be found"), so this points at the live replacement 3256811891315035 instead.
    # Republished the same day by adventure_gallery_revise.py (commit ac7e3ed).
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
    ctext(d, W / 2, 228, "20L Bag  +  5 Nesting Bags 1.5-6L  +  Floating Phone Pouch",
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
    # cy 1150, not 1060: at 1060 the pouch covered the bottom 70px of the nested-set photo.
    paste_center(c, pouch, 1210, 1150)
    d.rectangle([0, H - 150, W, H], fill=RED)
    # The check is placed from the MEASURED text width. At a fixed x it landed on the "6"
    # once the brand face (wider than Arial Bold) replaced the old one.
    foot, ffnt = "6 DRY BAGS + FLOATING PHONE POUCH", font("arialbd.ttf", 56)
    fw = d.textbbox((0, 0), foot, font=ffnt)[2]
    x0 = (W - (fw + 100)) / 2
    check(d, x0, H - 118, 70)
    d.text((x0 + 100, H - 122), foot, font=ffnt, fill="white")
    c.save(OUT_DIR / "adv_drybag_hero.png")

    # ---------- VALUE (size-ladder infographic) ----------
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    # Band 250 with the title at 12 and the subline at 186: at 230 / 26 / 172 the subline ran
    # into the bottom of the display face.
    d.rectangle([0, 0, W, 250], fill=DEEP)
    ctext(d, W / 2, 12, "ONE KIT, SIX DRY BAGS", font("impact.ttf", 128), "white")
    ctext(d, W / 2, 186, "1 big 20L bag + 5 small bags from 1.5L to 6L", font("arialbd.ttf", 40), "white")
    nested = fit(imgs["nested"], 720, 760)
    paste_center(c, nested, 440, 700)
    # The five nesting sizes are the supplier's own size chart, NOT its title (see docstring).
    rows = [
        ("20L bag", "main haul - towel, clothes, gear"),
        ("6L",   "spare shirt & snacks"),
        ("4.5L", "lunch & water bottle"),
        ("3.5L", "first aid & toiletries"),
        ("2.5L", "charger, cables, papers"),
        ("1.5L", "keys, cash, cards"),
        ("Phone pouch", "floats - use it IN the water"),
    ]
    fx, fy = 880, 320
    for i, (cap, use) in enumerate(rows):
        y = fy + i * 126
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
