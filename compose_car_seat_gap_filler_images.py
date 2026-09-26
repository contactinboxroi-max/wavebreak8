#!/usr/bin/env python3
"""compose_car_seat_gap_filler_images.py - gallery for the 2 pc car seat gap filler (2026-09-26).

SOURCE FRAMES are the supplier's own photos (AliExpress 1005007457696439), read 2026-09-26: the
black option's own photo (its measured drawing), the pair-of-strips frame and the installed frame
from the gallery. None carries a watermark or another seller's branding.

THREE FRAMES, every claim on them documented by the supplier's own record:
  _hero   the black option's own photo: the pair on white with the supplier's own three
          measurements (40.9 cm / 16.1 in long, 6.5 cm / 2.6 in across the wide end, 3.3 cm /
          1.3 in across the strip).
  _value  what the buyer gets: 2 strips, black, with the in-use photo beside the numbers. The
          numbers are the ones printed on the black option's own photo (the supplier's
          `sku_image` for the black variant).
  _fit    the strip in the gap between the seat and the center console, from the supplier's own
          installed frame, with the honesty line ON THE IMAGE: gap width varies by car, so the
          buyer checks the gap first.

NOT CLAIMED, though the supplier's text does: PU, waterproof, and "for all car models". Its spec
field carries no material at all and no measurement, and one photo cannot prove a waterproofing.

    python compose_car_seat_gap_filler_images.py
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
    "sizes": ("_gap_filler_sizes.jpg", "https://ae01.alicdn.com/kf/Sf871e454a6dc48ac9e32f2cf1174d9ffe.jpg"),
    "inuse": ("_gap_filler_inuse.jpg", "https://ae01.alicdn.com/kf/S43790234e2bb43f1a9ff91abb192cbfeN.jpg"),
    "fitted": ("_gap_filler_fitted.jpg", "https://ae01.alicdn.com/kf/Sfa00c16abffe4172b542ea94b7fa3250o.jpg"),
}

# The black option's own photo is a 1000 x 1000 measured drawing of the pair on white. Used as the
# HERO: it is the supplier's own shot of the exact black variant, and our value frame repeats its
# three measurements.
# The in-use frame is 1500 x 1500, a single photo (a hand and keys in the slot, no captions).
INUSE_CROP = (0, 260, 1500, 1260)
# The fitted frame is a 1464 x 1464 composite: the top panel is the strip installed and the panel
# below it carries the supplier's own English caption. Keep the photo, drop the caption.
FITTED_CROP = (0, 30, 1464, 600)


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

    # ---------- HERO: the black option's own photo, the pair on white ----------
    c = Image.new("RGB", (W, H), (255, 255, 255))
    paste_center(c, fit(source("sizes"), W - 120, H - 120), W / 2, H / 2)
    c.save(OUT_DIR / "gap_filler_hero.png")

    # ---------- VALUE: what is in the pack, with the supplier's own measurements ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, "CAR SEAT GAP FILLER", B.display(100), white, -2.0)
    ctext(d, W / 2, 168, "2 strips that keep small items out of the gap", B.text(46, bold=True), white)
    panel = fit(source("inuse").crop(INUSE_CROP), 800, 800)
    paste_center(c, panel, 430, 800)
    rows = [
        ("2 STRIPS", "both in the pack, colour black"),
        ("40.9 CM LONG", "16.1 in, end to end"),
        ("6.5 CM WIDE END", "2.6 in, the oval opening"),
        ("3.3 CM ACROSS", "1.3 in, the strip itself"),
    ]
    fx, fy = 860, 430
    for i, (title, use) in enumerate(rows):
        y = fy + i * 200
        check(d, fx, y, 54, B.col("gold", V))
        d.text((fx + 84, y - 16), title, font=B.display(46), fill=B.col("deep", V))
        d.text((fx + 84, y + 46), use, font=B.text(27), fill=B.col("ink_soft", V))
    band(c, H - 140, H)
    ctext(d, W / 2, H - 116, "TWO STRIPS   -   BLACK   -   40.9 CM (16.1 IN)", B.text(44, bold=True), white)
    c.save(OUT_DIR / "gap_filler_value.png")

    # ---------- FIT: where it goes, and the honesty line ----------
    c = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, "WHERE IT GOES", B.display(100), white, -2.0)
    ctext(d, W / 2, 168, "In the gap between the front seat and the console",
          B.text(46, bold=True), white)
    shot = source("fitted").crop(FITTED_CROP)
    paste_center(c, fit(shot, W - 120, 780), W / 2, 720)
    ctext(d, W / 2, 1230, "Push it into the gap by hand, then drop small items in the slot.",
          B.text(40), B.col("ink", V))
    # Honesty lines, ON THE IMAGE. Do NOT remove: seat gaps and console shapes differ by car, and
    # the supplier's own text says "for all car models" without showing a single measurement.
    ctext(d, W / 2, 1340, "Gap width varies from car to car.", B.text(44, bold=True), B.col("ink", V))
    ctext(d, W / 2, 1410, "Check your car's gap before you buy.", B.text(44, bold=True), B.col("ink", V))
    c.save(OUT_DIR / "gap_filler_fit.png")

    print(B.describe(V).splitlines()[0])
    for name in ("gap_filler_hero.png", "gap_filler_value.png", "gap_filler_fit.png"):
        p = OUT_DIR / name
        print(f"  {name:30} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
