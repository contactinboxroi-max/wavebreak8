#!/usr/bin/env python3
"""compose_heatless_headband_images.py - gallery for the heatless curling headband, coffee (2026-09-29).

SOURCE FRAME is the supplier's own Coffee option photo (AliExpress 3256812591969415, let us into
Store), read 2026-09-29: a model wrapping hair around the band, beside the band laid flat. The
photo-matched eBay seller (gem_4389 206549424414) uses the same photos.

TWO FRAMES:
  _hero   the option photo on white. No text of ours.
  _value  the photo, beside four facts from the supplier's record.

CLAIMED ONLY FROM THE RECORD: polyester (material spec), about 58 x 23 cm (description), 1 piece
(package). NOT CLAIMED: satin or silk, soft, gentle, no damage or hair protection, all hair
types, washable. The supplier's title says "Soft Curling Rod"; its spec does not.

    python compose_heatless_headband_images.py
"""
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

import brand as B

OUT_DIR = Path(__file__).with_name("kit images")
OUT_DIR.mkdir(exist_ok=True)

W = H = B.SURFACES["ebay_image"][0]
V = B.ACTIVE
SOURCE = ("_headband_coffee.jpg", "https://ae01.alicdn.com/kf/S29e6cc2b7f064c70a92f245793aab737B.jpg")


def source():
    """Fetched with curl and a browser agent: the supplier CDN refuses python-requests."""
    name, url = SOURCE
    path = OUT_DIR / name
    if not path.exists():
        subprocess.run(["curl", "-sS", "--retry", "2", "-A", "Mozilla/5.0", "-o", str(path), url], check=True)
    return Image.open(path).convert("RGB")


def fit(img, box_w, box_h):
    scale = min(box_w / img.width, box_h / img.height)
    im = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    if scale > 1.15:
        im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=90, threshold=3))
    return im


def paste_center(canvas, img, cx, cy):
    canvas.paste(img, (int(cx - img.width / 2), int(cy - img.height / 2)))


def check(d, x, y, s, colour):
    d.line([(x, y + s * 0.55), (x + s * 0.35, y + s * 0.9)], fill=colour, width=max(3, s // 8))
    d.line([(x + s * 0.35, y + s * 0.9), (x + s, y)], fill=colour, width=max(3, s // 8))


def band(img, top, bottom):
    ImageDraw.Draw(img).rectangle([0, top, W, bottom], fill=B.col("deep", V))


def ctext(d, cx, y, s, fnt, fill, tracking=0.0):
    B.draw_text(d, cx, y, s, fnt, fill, tracking, "center")


def main():
    white = B.rgba(B.col("on_dark", V), 255)

    c = Image.new("RGB", (W, H), (255, 255, 255))
    paste_center(c, fit(source(), W - 120, H - 120), W / 2, H / 2)
    c.save(OUT_DIR / "headband_hero.png")

    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, "CURLS WITHOUT HEAT", B.display(92), white, -2.0)
    ctext(d, W / 2, 168, "Wrap your hair around the band overnight", B.text(42, bold=True), white)
    paste_center(c, fit(source(), 760, 760), 430, 800)
    rows = [
        ("NO HEAT", "no curling iron needed"),
        ("POLYESTER", "one headband, coffee color"),
        ("ABOUT 58 x 23 CM", "about 22.8 x 9.1 in"),
        ("TWO USES", "a curler at night, a band by day"),
    ]
    fx, fy = 860, 450
    for i, (title, use) in enumerate(rows):
        y = fy + i * 200
        check(d, fx, y, 54, B.col("gold", V))
        d.text((fx + 84, y - 16), title, font=B.display(44), fill=B.col("deep", V))
        d.text((fx + 84, y + 46), use, font=B.text(27), fill=B.col("ink_soft", V))
    band(c, H - 140, H)
    ctext(d, W / 2, H - 116, "In the pack: 1 headband", B.text(40, bold=True), white)
    c.save(OUT_DIR / "headband_value.png")

    for name in ("headband_hero.png", "headband_value.png"):
        p = OUT_DIR / name
        print(f"  {name:24} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
