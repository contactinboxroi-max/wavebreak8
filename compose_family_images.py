#!/usr/bin/env python3
"""compose_family_images.py - build the Family Snorkel Bundle marketing images the
same way compose_kit_images.py does the Pro Dive Kit:

  family_hero.png  - adult set + kids set on white, big title (listing hero/thumbnail)
  family_value.png - both sets + labels + yellow "SAVE vs SEPARATE" banner (image 2)

The point the images must scream: this is ONE bundle for the grown-ups AND the kids,
cheaper than buying the two sets separately, ships in one box.

Sources = EPS-hosted photos from the live listings (adult base set + kids Blue set).

    python compose_family_images.py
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
SRC = {
    "adult": "https://i.ebayimg.com/00/s/NzUwWDc1MA==/z/NWkAAeSwgRBobK9s/$_57.JPG",
    "kids":  "https://i.ebayimg.com/00/s/ODAwWDgwMA==/z/GZwAAeSwpx9qWddX/$_12.JPG",
}

# what buyer pays for the two sets bought SEPARATELY on the store (adult $57.99 +
# kids $19.99 = $77.98) vs the $64.99 bundle -> save $12.99.
SAVE = "12.99"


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
    canvas.paste(img, (int(cx - img.width / 2), int(cy - img.height / 2)))


def ctext(d, cx, y, text, fnt, fill):
    w = d.textbbox((0, 0), text, font=fnt)[2]
    d.text((cx - w / 2, y), text, font=fnt, fill=fill)


def base(imgs, title, subtitle):
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    # header band
    d.rectangle([0, 0, W, 300], fill=TEAL)
    ctext(d, W / 2, 55, title, font("impact.ttf", 150), "white")
    ctext(d, W / 2, 235, subtitle, font("arialbd.ttf", 40), "white")
    # two panels side by side: adult (left, bigger) + kids (right)
    # crop off top strip of adult photo to drop supplier watermark
    a = imgs["adult"]
    a = a.crop((0, int(a.height * 0.14), a.width, a.height))
    adult = fit(a, 820, 760)
    paste_center(c, adult, 470, 780)
    kids = fit(imgs["kids"], 640, 640)
    paste_center(c, kids, 1180, 800)
    # panel labels
    ctext(d, 470, 1210, "ADULT DIVE SET", font("arialbd.ttf", 46), INK)
    ctext(d, 1180, 1210, "KIDS SNORKEL SET", font("arialbd.ttf", 46), INK)
    return c, d


def main():
    imgs = {k: fetch(v) for k, v in SRC.items()}
    sub = "Adult Dive Set  +  Kids Snorkel Set  ·  Mask + Dry Snorkel + GoPro Mount"

    # ---- hero (search thumbnail - must read 'whole family' at a glance) ----
    hero, dh = base(imgs, "FAMILY SNORKEL BUNDLE", sub)
    dh.rectangle([0, H - 150, W, H], fill=RED)
    ctext(dh, W / 2, H - 122, "ADULT + KIDS  -  ONE BUNDLE, SHIPS IN ONE BOX",
          font("arialbd.ttf", 52), "white")
    hero.save(OUT_DIR / "family_hero.png")

    # ---- value image ----
    val, d = base(imgs, "FAMILY SNORKEL BUNDLE", sub)
    d.rectangle([0, H - 130, W, H], fill=YELLOW)
    ctext(d, W / 2, H - 108, f"SAVE ${SAVE}  -  CHEAPER THAN BUYING THE TWO SETS SEPARATELY",
          font("arialbd.ttf", 42), INK)
    val.save(OUT_DIR / "family_value.png")
    print(f"wrote {OUT_DIR/'family_hero.png'}, {OUT_DIR/'family_value.png'}")


if __name__ == "__main__":
    main()
