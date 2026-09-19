#!/usr/bin/env python3
"""compose_beach_images.py - Beach Dry Kit marketing images (same style as
compose_kit_images.py): waterproof roll-top dry bag + floating phone pouch on a
white canvas, big title, callouts, banner.

  beach_hero.png  - kit on white + red "FLOATING PHONE POUCH INCLUDED" band (thumbnail)
  beach_value.png - kit + labelled callouts + yellow value banner (image 2)

    python compose_beach_images.py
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
GREY = B.col("ink_soft", V)
RED = B.col("deep", V)
SRC = {
    "bag":   "https://ae-pic-a1.aliexpress-media.com/kf/S6cfe03f3bc2441139d0ac85f20fb9cf9Y.jpg",  # Blue (code L)
    "pouch": "https://ae01.alicdn.com/kf/S948f27dee3fc4c719ba446a43cfc241aP.jpg",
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
    canvas.paste(img, (int(cx - img.width / 2), int(cy - img.height / 2)))


def ctext(d, cx, y, text, fnt, fill):
    w = d.textbbox((0, 0), text, font=fnt)[2]
    d.text((cx - w / 2, y), text, font=fnt, fill=fill)


def check(d, x, y, s, color=(16, 185, 129)):
    d.line([(x, y + s * 0.55), (x + s * 0.35, y + s * 0.9)], fill=color, width=max(3, s // 8))
    d.line([(x + s * 0.35, y + s * 0.9), (x + s, y)], fill=color, width=max(3, s // 8))


def base(imgs, title, subtitle):
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 300], fill=TEAL)
    ctext(d, W / 2, 55, title, font("impact.ttf", 165), "white")
    ctext(d, W / 2, 235, subtitle, font("arialbd.ttf", 40), "white")
    # big bag photo up top - crop top strip to drop watermark
    b = imgs["bag"]
    b = b.crop((0, int(b.height * 0.12), b.width, b.height))
    bag_im = fit(b, 820, 700)
    paste_center(c, bag_im, 560, 720)
    # pouch to the right
    pouch_im = fit(imgs["pouch"], 560, 560)
    paste_center(c, pouch_im, 1180, 780)
    return c, d


def main():
    imgs = {k: fetch(v) for k, v in SRC.items()}
    sub = "Waterproof Roll-Top Dry Bag  ·  Floating Phone Pouch"

    # ---- hero (search thumbnail) ----
    hero, dh = base(imgs, "BEACH DRY KIT", sub)
    dh.rectangle([0, H - 150, W, H], fill=RED)
    check(dh, 300, H - 118, 70)
    ctext(dh, W / 2 + 55, H - 122, "FLOATING PHONE POUCH INCLUDED FREE",
          font("arialbd.ttf", 54), "white")
    hero.save(OUT_DIR / "beach_hero.png")

    # ---- value image ----
    val, d = base(imgs, "BEACH DRY KIT", sub)
    ctext(d, 560, 1090, "6L DRY BAG", font("arialbd.ttf", 38), INK)
    ctext(d, 1180, 1090, "FLOATING POUCH", font("arialbd.ttf", 38), INK)
    d.rectangle([0, H - 130, W, H], fill=YELLOW)
    ctext(d, W / 2, H - 108, "KEEP PHONE, KEYS & WALLET DRY  —  FLOATS, WON'T SINK",
          font("arialbd.ttf", 46), INK)
    val.save(OUT_DIR / "beach_value.png")
    print(f"wrote {OUT_DIR/'beach_hero.png'}, {OUT_DIR/'beach_value.png'}")


if __name__ == "__main__":
    main()
