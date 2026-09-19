#!/usr/bin/env python3
"""compose_mask_tier_images.py - build marketing images for the Pro Dive Kit
MASK + MOUNT tier (SKUs v01-v04), NOT the Complete tier.

This tier ships: Diving Mask + Dry Snorkel + GoPro Mount ONLY. It does NOT
include the anti-fog spray or mesh bag (those are Complete-tier extras) - so
the wedge here is the CAMERA MOUNT vs a bare mask+snorkel, never anti-fog/bag.
Do not overclaim contents this tier does not ship.

  mask_hero.png  - set on white, big title + red "GOPRO MOUNT" wedge band
  mask_value.png - set + camera-mount callout + yellow feature banner

Local only, no live change. Run: python compose_mask_tier_images.py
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
# Complete tier uses; this IS the mask-tier product.
SRC = {
    "set": "https://i.ebayimg.com/00/s/NzUwWDc1MA==/z/NWkAAeSwgRBobK9s/$_57.JPG",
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


def base(setimg, title, subtitle):
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 300], fill=TEAL)
    ctext(d, W / 2, 55, title, font("impact.ttf", 165), "white")
    ctext(d, W / 2, 235, subtitle, font("arialbd.ttf", 40), "white")
    # crop top strip off supplier photo to drop watermark, then big + centered
    s = setimg.crop((0, int(setimg.height * 0.15), setimg.width, setimg.height))
    paste_center(c, fit(s, 1180, 950), W / 2, 830)
    return c, d


def main():
    setimg = fetch(SRC["set"])
    sub = "Diving Mask  ·  Dry Snorkel  ·  GoPro Mount"

    # ---- hero (search thumbnail - lead with the mount, the true differentiator) ----
    hero, dh = base(setimg, "PRO DIVE KIT", sub)
    dh.rectangle([0, H - 150, W, H], fill=RED)
    check(dh, 300, H - 118, 70)
    ctext(dh, W / 2 + 55, H - 122, "GOPRO MOUNT INCLUDED - FILM YOUR DIVE",
          font("arialbd.ttf", 54), "white")
    hero.save(OUT_DIR / "mask_hero.png")

    # ---- value image ----
    val, d = base(setimg, "PRO DIVE KIT", sub)
    d.rectangle([0, H - 130, W, H], fill=YELLOW)
    ctext(d, W / 2, H - 108, "MOUNT ANY ACTION CAM  -  HANDS-FREE DIVE FOOTAGE",
          font("arialbd.ttf", 46), INK)
    val.save(OUT_DIR / "mask_value.png")
    print(f"wrote {OUT_DIR/'mask_hero.png'}, {OUT_DIR/'mask_value.png'}")


if __name__ == "__main__":
    main()
