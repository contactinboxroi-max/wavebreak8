#!/usr/bin/env python3
"""compose_kit_images.py - build the Pro Dive Kit marketing images the way the
manual Snorkel Care Kit listing does it:

  kit_hero.png  - whole kit on white, big title  (becomes listing hero image)
  kit_value.png - whole kit + labelled callouts + yellow "SAVE" banner (image 2)

Downloads the real component photos (set / anti-fog / bag), composites on a
white canvas with Impact/Arial-Bold text. No external services.

    python compose_kit_images.py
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
    "set":  "https://i.ebayimg.com/00/s/NzUwWDc1MA==/z/NWkAAeSwgRBobK9s/$_57.JPG",
    "fog":  "https://ae01.alicdn.com/kf/Se58bafb608df44cba350c81c938fbc4fy.jpg",
    "bag":  "https://i.ebayimg.com/00/s/MTAwMFgxMDAw/z/hAAAAeSw2S9qWcZd/$_12.JPG",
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
    r = requests.get(url, timeout=30,
                     headers={"User-Agent": "Mozilla/5.0"})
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
    """draw a checkmark glyph manually (Arial has no reliable check)."""
    d.line([(x, y + s * 0.55), (x + s * 0.35, y + s * 0.9)], fill=color, width=max(3, s // 8))
    d.line([(x + s * 0.35, y + s * 0.9), (x + s, y)], fill=color, width=max(3, s // 8))


def base(imgs, title, subtitle):
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    # header band
    d.rectangle([0, 0, W, 300], fill=TEAL)
    ctext(d, W / 2, 55, title, font("impact.ttf", 165), "white")
    ctext(d, W / 2, 235, subtitle, font("arialbd.ttf", 38), "white")
    # big set photo up top - crop off top strip to drop supplier watermark
    s = imgs["set"]
    s = s.crop((0, int(s.height * 0.15), s.width, s.height))
    set_im = fit(s, 1000, 640)
    paste_center(c, set_im, W / 2, 660)
    # two component boxes across, evenly spaced
    fog_im = fit(imgs["fog"], 430, 430)
    paste_center(c, fog_im, 560, 1170)
    bag_im = fit(imgs["bag"], 430, 430)
    paste_center(c, bag_im, 1040, 1170)
    return c, d


def main():
    imgs = {k: fetch(v) for k, v in SRC.items()}
    sub = "Diving Mask  ·  Dry Snorkel  ·  GoPro Mount  ·  Anti-Fog  ·  Mesh Bag"

    # ---- hero (this is the SEARCH THUMBNAIL - must scream the value-add) ----
    hero, dh = base(imgs, "PRO DIVE KIT", sub)
    # red "INCLUDED FREE" band across the bottom so the thumbnail beats branded
    # rivals that show only a bare mask + snorkel at the same price.
    dh.rectangle([0, H - 150, W, H], fill=RED)
    check(dh, 300, H - 118, 70)
    ctext(dh, W / 2 + 55, H - 122, "ANTI-FOG SPRAY + MESH BAG INCLUDED FREE",
          font("arialbd.ttf", 52), "white")
    hero.save(OUT_DIR / "kit_hero.png")

    # ---- value image ----
    val, d = base(imgs, "PRO DIVE KIT", sub)
    ctext(d, 560, 1400, "ANTI-FOG SPRAY", font("arialbd.ttf", 36), INK)
    ctext(d, 1040, 1400, "MESH CARRY BAG", font("arialbd.ttf", 36), INK)
    # yellow savings banner bottom - the same-price wedge vs branded rivals
    d.rectangle([0, H - 130, W, H], fill=YELLOW)
    ctext(d, W / 2, H - 108, "SAME PRICE AS A BARE SET  -  ANTI-FOG + BAG INCLUDED FREE",
          font("arialbd.ttf", 42), INK)
    val.save(OUT_DIR / "kit_value.png")
    print(f"wrote {OUT_DIR/'kit_hero.png'}, {OUT_DIR/'kit_value.png'}")


if __name__ == "__main__":
    main()
