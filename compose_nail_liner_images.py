#!/usr/bin/env python3
"""compose_nail_liner_images.py - gallery for the pink nail art liner brush set (2026-09-27).

SOURCE FRAMES are the supplier's own photos (AliExpress 1005008477234774, JinZi Nail Art Store),
read 2026-09-27: the five pink brushes laid side by side, and a hand drawing a line on a nail with
one of them.

THREE FRAMES:
  _hero   the five pink brushes. No text of ours.
  _value  the brush in use, beside four facts.
  _tips   a close crop of the tips, with the honesty lines ON THE IMAGE: what is in the box, that
          the handles are plastic, and that it is brushes only.

NOT CLAIMED: a bristle length or size in mm (the supplier's option photo labels them, its spec does
not), a bristle material, aluminum or metal handles, caps, "professional" or "salon grade". The
option photo that shows the mm labels is not used for that reason.

    python compose_nail_liner_images.py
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
    "set": ("_nail_set.jpg", "https://ae01.alicdn.com/kf/S1b70d062fe3e4b4fa0896eb2261bb514E.jpg"),
    "inuse": ("_nail_inuse.jpg", "https://ae01.alicdn.com/kf/S66f58c39faa74ad8a985f07630fa10992.jpg"),
}

# The tips frame is a close crop of the set photo: the fine tips and the rose gold ferrules. The
# set photo's three painted nails (top left) are left out of that crop.
TIPS_CROP = (0.0, 0.30, 0.80, 1.0)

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

    # ---------- HERO: the set, no text ----------
    c = Image.new("RGB", (W, H), (255, 255, 255))
    paste_center(c, fit(source("set"), W - 160, H - 160), W / 2, H / 2)
    c.save(OUT_DIR / "nail_liner_hero.png")

    # ---------- VALUE: in use, and the facts ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, "5 LINER BRUSHES", B.display(96), white, -2.0)
    ctext(d, W / 2, 168, "For fine lines and detail on nails", B.text(46, bold=True), white)
    paste_center(c, fit(source("inuse"), 760, 760), 430, 760)
    rows = [
        ("5 BRUSHES", "five fine tips, from short to long"),
        ("FINE LINES", "stripes, outlines and small detail"),
        ("PINK HANDLES", "plastic, with rose gold ferrules"),
        ("NAIL ART", "use with the polish or gel you have"),
    ]
    fx, fy = 860, 430
    for i, (title, use) in enumerate(rows):
        y = fy + i * 200
        check(d, fx, y, 54, B.col("gold", V))
        d.text((fx + 84, y - 16), title, font=B.display(46), fill=B.col("deep", V))
        d.text((fx + 84, y + 46), use, font=B.text(27), fill=B.col("ink_soft", V))
    band(c, H - 140, H)
    ctext(d, W / 2, H - 116, "5 BRUSHES   -   FINE LINES   -   PINK", B.text(40, bold=True), white)
    c.save(OUT_DIR / "nail_liner_value.png")

    # ---------- TIPS: the close crop, and the honesty lines ----------
    c = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, "FIVE FINE TIPS", B.display(100), white, -2.0)
    ctext(d, W / 2, 168, "Short tips for detail, long tips for lines", B.text(42, bold=True), white)
    paste_center(c, fit(crop_frac(source("set"), TIPS_CROP), W - 240, 900), W / 2, 740)
    # Honesty lines, ON THE IMAGE. Do NOT remove: the eBay seller of this set calls the handles
    # aluminum, but the supplier's spec says plastic, and no polish or lamp ships with it.
    ctext(d, W / 2, 1290, "In the box: 5 nail art liner brushes.",
          B.text(42, bold=True), B.col("ink", V))
    ctext(d, W / 2, 1360, "Plastic handles. Brushes only: no polish, gel or lamp.",
          B.text(36), B.col("ink_soft", V))
    c.save(OUT_DIR / "nail_liner_tips.png")

    print(B.describe(V).splitlines()[0])
    for name in ("nail_liner_hero.png", "nail_liner_value.png", "nail_liner_tips.png"):
        p = OUT_DIR / name
        print(f"  {name:30} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
