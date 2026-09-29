#!/usr/bin/env python3
"""compose_highland_cow_calendar_images.py - gallery for the Highland cow advent calendar (2026-09-29).

SOURCE FRAMES are the supplier's own photos (AliExpress 3256812958610894, Shop1103037668 Store),
read 2026-09-29: the box above its 24 numbered charms, and the box with its size marked. The
supplier's description says its images are AI-generated and the real product may vary slightly;
the listing copy says so too.

THREE FRAMES:
  _hero    the box and the 24 charms. No text of ours.
  _value   the box with its size, beside four facts.
  _charms  a crop of the 24 charms, with the honesty lines ON THE IMAGE: what is in the box, that
           the charms are flat, and the box size.

NOT CLAIMED: 3D figures (the photo-matched eBay seller's title says 3D; the supplier's
description says "2D flat"), key rings (the description calls them keychains but no photo shows a
ring), acrylic (the spec says plastic), a box material, or any age or safety rating. The four
supplier photos with people in them are not used.

    python compose_highland_cow_calendar_images.py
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
    "set": ("_cow_calendar_set.jpg", "https://ae01.alicdn.com/kf/S38cb49ddd7624b2d8404ac9a476320ccb.jpg"),
    "size": ("_cow_calendar_size.jpg", "https://ae01.alicdn.com/kf/Sb3e82dceda3f478f863d958e10dd66afR.jpg"),
}

# The 24 charms in the set photo (fractions of width and height), without the box above them.
CHARMS_CROP = (0.06, 0.49, 0.94, 0.94)
# The box and its size marks in the size photo, without the white margin around them.
SIZE_CROP = (0.1, 0.08, 0.98, 0.92)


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


def crop_frac(img, box):
    l, t, r, b = box
    return img.crop((round(img.width * l), round(img.height * t),
                     round(img.width * r), round(img.height * b)))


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

    # ---------- HERO: the box and the 24 charms, no text ----------
    c = Image.new("RGB", (W, H), (255, 255, 255))
    paste_center(c, fit(source("set"), W - 80, H - 80), W / 2, H / 2)
    c.save(OUT_DIR / "cow_calendar_hero.png")

    # ---------- VALUE: the box with its size, and the facts ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, "24 DAYS OF COWS", B.display(96), white, -2.0)
    ctext(d, W / 2, 168, "One Highland cow charm a day, up to Christmas", B.text(42, bold=True), white)
    paste_center(c, fit(crop_frac(source("size"), SIZE_CROP), 780, 900), 420, 800)
    rows = [
        ("24 CHARMS", "flat plastic cows, numbered 1 to 24"),
        ("24 DESIGNS", "each cow dressed differently"),
        ("COUNTDOWN", "open one a day until Christmas"),
        ("GIFT BOX", "about 26 x 18 x 3 cm"),
    ]
    fx, fy = 860, 430
    for i, (title, use) in enumerate(rows):
        y = fy + i * 200
        check(d, fx, y, 54, B.col("gold", V))
        d.text((fx + 84, y - 16), title, font=B.display(46), fill=B.col("deep", V))
        d.text((fx + 84, y + 46), use, font=B.text(27), fill=B.col("ink_soft", V))
    band(c, H - 140, H)
    ctext(d, W / 2, H - 116, "24 DAYS   -   24 CHARMS   -   GIFT BOX", B.text(40, bold=True), white)
    c.save(OUT_DIR / "cow_calendar_value.png")

    # ---------- CHARMS: the 24 charms, and the honesty lines ----------
    c = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, "THE 24 CHARMS", B.display(100), white, -2.0)
    ctext(d, W / 2, 168, "A different Highland cow behind each day", B.text(42, bold=True), white)
    paste_center(c, fit(crop_frac(source("set"), CHARMS_CROP), W - 120, 900), W / 2, 740)
    # Honesty lines, ON THE IMAGE. Do NOT remove: the photo-matched eBay listing says 3D, but the
    # supplier's description says the charms are 2D flat.
    ctext(d, W / 2, 1290, "In the box: 24 flat plastic Highland cow charms, numbered 1 to 24.",
          B.text(40, bold=True), B.col("ink", V))
    ctext(d, W / 2, 1360, "Flat charms, not 3D figures. Box about 26 x 18 x 3 cm (10.2 x 7.1 x 1.2 in).",
          B.text(34), B.col("ink_soft", V))
    c.save(OUT_DIR / "cow_calendar_charms.png")

    print(B.describe(V).splitlines()[0])
    for name in ("cow_calendar_hero.png", "cow_calendar_value.png", "cow_calendar_charms.png"):
        p = OUT_DIR / name
        print(f"  {name:30} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
