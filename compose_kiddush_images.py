#!/usr/bin/env python3
"""compose_kiddush_images.py - gallery for the aJudaica kiddush cup test listing (2026-09-24).

ONE source frame exists: aJudaica's product photo for SKU AG-avi117ln (item1067), 920x800,
white studio background, no watermark. Using it is ASKED, NOT YET CONFIRMED: the owner's
2026-09-24 email to aJudaica asks whether their photos may be used in eBay listings. Do not
publish this gallery before that answer is yes.

THREE FRAMES, every claim on them documented on aJudaica's own product page:
  _hero      the product alone on white. Position 0, no text.
  _value     the four documented facts: silver plated, 6.3" / 16 cm tall, cup + matching
             plate, Jerusalem design.
  _contents  what ships, with the honesty line ON THE IMAGE: silver plated, NOT sterling
             silver. The lane mixes plated and sterling cups at very different prices, and a
             buyer comparing thumbnails deserves to see which one this is.

NO store promise on these frames. brand.PROMISE ("The layer around your gear") was written for
the water-gear kits and means nothing on a kiddush cup.

    python compose_kiddush_images.py
"""
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

import brand as B

OUT_DIR = Path(__file__).with_name("kit images")
OUT_DIR.mkdir(exist_ok=True)

W = H = B.SURFACES["ebay_image"][0]
V = B.ACTIVE

SRC = OUT_DIR / "_kiddush_aj.jpg"
SRC_URL = ("https://www.ajudaica.com/photos/products/"
           "Silver-Plated-Stem-Kiddush-Cup-and-Plate--Jerusalem-Design+85-1067-920x800.jpg")


def ensure():
    if not SRC.exists():
        import requests
        print(f"fetching {SRC.name}")
        SRC.write_bytes(requests.get(SRC_URL, headers={"User-Agent": "Mozilla/5.0"},
                                     timeout=30).content)


def load_clean(path):
    """Whiten the near-white studio background, then trim to the product."""
    im = Image.open(path).convert("RGB").point(lambda v: 255 if v > 238 else v)
    box = ImageChops.difference(im, Image.new("RGB", im.size, "white")).convert("L") \
        .point(lambda v: 255 if v > 14 else 0).getbbox()
    return im.crop(box) if box else im


def fit(img, box_w, box_h):
    """Scale INTO the box, sharpened when it upscales (the source is only 920x800)."""
    scale = min(box_w / img.width, box_h / img.height)
    im = img.resize((max(1, round(img.width * scale)), max(1, round(img.height * scale))),
                    Image.LANCZOS)
    if scale > 1.15:
        im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=110, threshold=3))
    return im


def paste_center(canvas, img, cx, cy):
    canvas.paste(img, (int(cx - img.width / 2), int(cy - img.height / 2)))


def check(d, x, y, s, colour):
    """Checkmark drawn with two lines, so it renders the same on every machine."""
    d.line([(x, y + s * 0.55), (x + s * 0.35, y + s * 0.9)], fill=colour, width=max(3, s // 8))
    d.line([(x + s * 0.35, y + s * 0.9), (x + s, y)], fill=colour, width=max(3, s // 8))


def band(img, top, bottom, role):
    """Bands are deep, never teal: white on the brand teal is 2.49:1 and fails."""
    ImageDraw.Draw(img).rectangle([0, top, W, bottom], fill=B.col(role, V))


def ctext(d, cx, y, s, fnt, fill, tracking=0.0):
    B.draw_text(d, cx, y, s, fnt, fill, tracking, "center")


def main():
    ensure()
    cup = load_clean(SRC)
    white = B.rgba(B.col("on_dark", V), 255)

    # ---------- HERO: product alone, no text ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    paste_center(c, fit(cup, int(W * 0.89), int(H * 0.89)), W / 2, H / 2)
    c.save(OUT_DIR / "kiddush_hero.png")

    # ---------- VALUE: the four documented facts ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    band(c, 0, 250, "deep")
    ctext(d, W / 2, 30, "KIDDUSH CUP + PLATE", B.display(100), white, -2.0)
    ctext(d, W / 2, 168, "Jerusalem design  -  silver plated", B.text(46, bold=True), white)
    paste_center(c, fit(cup, 700, 900), 430, 800)
    rows = [
        ("SILVER PLATED", "a bright plated finish, not sterling silver"),
        ('6.3" / 16 CM TALL', "a classic stem cup for Shabbat"),
        ("CUP + MATCHING PLATE", "the wall design repeats on the plate"),
        ("JERUSALEM DESIGN", "Old City walls, arches and rooftops"),
    ]
    fx, fy = 830, 400
    for i, (title, use) in enumerate(rows):
        y = fy + i * 210
        check(d, fx, y, 54, B.col("gold", V))
        d.text((fx + 84, y - 16), title, font=B.display(46), fill=B.col("deep", V))
        d.text((fx + 84, y + 46), use, font=B.text(29), fill=B.col("ink_soft", V))
    band(c, H - 140, H, "deep")
    ctext(d, W / 2, H - 116, "SHABBAT   -   HOLIDAYS   -   GIFT", B.text(44, bold=True), white)
    c.save(OUT_DIR / "kiddush_value.png")

    # ---------- CONTENTS: what ships, with the honesty line ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    ctext(d, W / 2, 46, "WHAT SHIPS", B.display(100), B.col("deep", V), -2.0)
    paste_center(c, fit(cup, 1100, 1060), W / 2, 760)
    ctext(d, W / 2, 1300, "One kiddush cup  +  one matching plate", B.text(52, bold=True),
          B.col("ink", V))
    # Honesty line, ON THE IMAGE. Do NOT remove: plated and sterling cups share this lane.
    ctext(d, W / 2, 1380, "Silver plated. Not sterling silver.", B.text(40), B.col("ink_soft", V))
    c.save(OUT_DIR / "kiddush_contents.png")

    print(B.describe(V))
    for name in ("kiddush_hero.png", "kiddush_value.png", "kiddush_contents.png"):
        p = OUT_DIR / name
        print(f"  {name:22} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
