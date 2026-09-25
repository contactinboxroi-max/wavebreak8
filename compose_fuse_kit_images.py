#!/usr/bin/env python3
"""compose_fuse_kit_images.py - gallery for the 300 pc car blade fuse kit (2026-09-25).

SOURCE FRAMES are the supplier's own photos (AliExpress 1005010593119574, Shop1102826156 Store),
read 2026-09-25: the "300B" option photo, its per-size breakdown chart and its size chart. None
carries a watermark or another seller's branding.

THREE FRAMES, every claim on them documented by the supplier's own record:
  _hero     the 300B option's own photo: the labeled case of 300 fuses. No text of ours.
  _value    what the buyer gets: 50 micro-size, 160 mini and 90 standard blade fuses, 2A to 40A in
            each size (11 ratings), colour coded, in a case with the amp chart on the lid. The
            panel is the supplier's breakdown chart (its counts add up to 50, 160 and 90).
  _sizes    the three fuse drawings cropped from the supplier's size chart, WITHOUT its labels:
            the chart prints "3.9 in / 10 mm" for the low-profile fuse, a misprint for 0.39 in.
            Our labels carry the millimetres from that chart and inches worked out from them.
            Honesty lines ON THE IMAGE: the "micro" size is the low-profile mini, not Micro2 or
            Micro3, and the buyer checks the fuse box first.

NOT CLAIMED, though the supplier's text does: an aluminum build, heat resistance, an extractor
tool (the option photo shows one in a compartment, the option name does not say it is included).

    python compose_fuse_kit_images.py
"""
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

import brand as B

OUT_DIR = Path(__file__).with_name("kit images")
OUT_DIR.mkdir(exist_ok=True)

W = H = B.SURFACES["ebay_image"][0]
V = B.ACTIVE

# (local cache name, supplier URL)
SOURCES = {
    "hero": ("_fuse_kit_300b.jpg", "https://ae01.alicdn.com/kf/Sbe4d80958d6b439c8653798ecace1aafi.jpg"),
    "chart": ("_fuse_kit_chart.jpg", "https://ae01.alicdn.com/kf/S0c31defdbd32479686bbddbef7a6e0218.jpg"),
    "sizes": ("_fuse_kit_sizes.jpg", "https://ae01.alicdn.com/kf/S9fee4f3f3449464dbd07ae1904e5803ay.jpg"),
}

# Crop boxes on the 1000 x 1000 size chart: each fuse drawing alone, no dimension text.
SIZE_CROPS = {
    "standard": (70, 335, 418, 686),
    "mini": (500, 405, 682, 686),
    "low": (766, 505, 970, 686),
}


def source(key):
    """The source frame. Fetched with curl and a browser agent: the supplier CDN refuses
    python-requests and answers a bare curl with 403."""
    name, url = SOURCES[key]
    path = OUT_DIR / name
    if not path.exists():
        subprocess.run(["curl", "-sS", "--retry", "2", "-A", "Mozilla/5.0", "-o", str(path), url], check=True)
    try:
        return Image.open(path).convert("RGB")
    except OSError:
        path.unlink(missing_ok=True)
        raise SystemExit(f"{name}: the supplier CDN did not return an image. Re-run.")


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
    """Bands are deep, never teal: white on the brand teal is 2.49:1 and fails."""
    ImageDraw.Draw(img).rectangle([0, top, W, bottom], fill=B.col("deep", V))


def ctext(d, cx, y, s, fnt, fill, tracking=0.0):
    B.draw_text(d, cx, y, s, fnt, fill, tracking, "center")


def main():
    white = B.rgba(B.col("on_dark", V), 255)

    # ---------- HERO: the option's own photo on white, no text ----------
    c = Image.new("RGB", (W, H), (255, 255, 255))
    paste_center(c, fit(source("hero"), W - 40, H - 40), W / 2, H / 2)
    c.save(OUT_DIR / "fuse_kit_hero.png")

    # ---------- VALUE: what is in the case ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, "CAR FUSE ASSORTMENT", B.display(100), white, -2.0)
    ctext(d, W / 2, 168, "300 blade fuses in a labeled case", B.text(46, bold=True), white)
    panel = fit(source("chart"), 780, 780)
    paste_center(c, panel, 440, 780)
    rows = [
        ("300 FUSES", "50 micro-size, 160 mini, 90 standard"),
        ("2A TO 40A", "11 ratings in every size"),
        ("COLOR CODED", "each rating has its own color"),
        ("LABELED CASE", "amp chart printed on the lid"),
    ]
    fx, fy = 880, 420
    for i, (title, use) in enumerate(rows):
        y = fy + i * 200
        check(d, fx, y, 54, B.col("gold", V))
        d.text((fx + 84, y - 16), title, font=B.display(46), fill=B.col("deep", V))
        d.text((fx + 84, y + 46), use, font=B.text(27), fill=B.col("ink_soft", V))
    band(c, H - 140, H)
    ctext(d, W / 2, H - 116, "BLADE FUSES   -   3 SIZES   -   11 RATINGS", B.text(44, bold=True), white)
    c.save(OUT_DIR / "fuse_kit_value.png")

    # ---------- SIZES: the three fuses, our labels, the honesty lines ----------
    chart = source("sizes")
    c = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, "CHECK YOUR SIZE", B.display(100), white, -2.0)
    ctext(d, W / 2, 168, "Three blade sizes, from the supplier's size chart", B.text(46, bold=True), white)
    # One scale for all three drawings, so their relative sizes stay true.
    scale = 1.45
    cols = [
        ("standard", 330, "STANDARD", "90 fuses", "19.4 x 19 mm", "(0.76 x 0.74 in)"),
        ("mini", 800, "MINI", "160 fuses", "11 x 16.4 mm", "(0.43 x 0.64 in)"),
        ("low", 1260, "MICRO-SIZE", "50 fuses", "11 x 10 mm", "(0.43 x 0.39 in)"),
    ]
    base_y = 900
    for key, cx, name, count, mm, inch in cols:
        im = chart.crop(SIZE_CROPS[key])
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
        c.paste(im, (int(cx - im.width / 2), base_y - im.height))
        ctext(d, cx, base_y + 40, name, B.display(52), B.col("deep", V))
        ctext(d, cx, base_y + 110, count, B.text(38, bold=True), B.col("ink", V))
        ctext(d, cx, base_y + 165, mm, B.text(38), B.col("ink", V))
        ctext(d, cx, base_y + 215, inch, B.text(32), B.col("ink_soft", V))
    # Honesty lines, ON THE IMAGE. Do NOT remove: the case lid says "Micro Size", the supplier's
    # own size chart calls the same fuse "Low Profile Mini". A Micro2 or Micro3 slot will not take it.
    ctext(d, W / 2, 1360, "Micro-size here means low-profile mini (11 x 10 mm).",
          B.text(40, bold=True), B.col("ink", V))
    ctext(d, W / 2, 1430, "Not Micro2 or Micro3 fuses. Check your fuse box before you buy.",
          B.text(36), B.col("ink_soft", V))
    c.save(OUT_DIR / "fuse_kit_sizes.png")

    print(B.describe(V).splitlines()[0])
    for name in ("fuse_kit_hero.png", "fuse_kit_value.png", "fuse_kit_sizes.png"):
        p = OUT_DIR / name
        print(f"  {name:30} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
