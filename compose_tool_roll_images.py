#!/usr/bin/env python3
"""compose_tool_roll_images.py - gallery for the 14 pocket wrench roll (2026-09-27).

SOURCE FRAMES are the supplier's own photos (AliExpress 1005011810126437, Shop1105002131 Store),
read 2026-09-27: the empty roll laid flat with the same roll rolled up above it, the front and back
of the roll, and the roll filled with wrenches.

THREE FRAMES:
  _hero   the empty roll laid flat, cropped clear of the supplier's captions. No text of ours.
  _value  rolled up and the plain back, beside four facts.
  _fit    the roll filled with wrenches, with the honesty lines ON THE IMAGE: wrenches are not
          included, they are shown only to show the fit.

NOT CLAIMED: canvas, Oxford, 600D, waterproof, "thickened", "drop forged" or a size in inches. The
spec field says Material COTTON and Fabric and gives no size; the gallery's canvas, waterproof icon
and 55 x 35 cm are not repeated. The pockets are described by the sizes printed on them.

    python compose_tool_roll_images.py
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
    "flat": ("_roll_flat.jpg", "https://ae01.alicdn.com/kf/S758e33574a5140d5823aaae1a4f862b5W.jpg"),
    "back": ("_roll_back.jpg", "https://ae01.alicdn.com/kf/S4945df8a89154929bc757f30e6537483U.jpg"),
    "fit": ("_roll_fit.jpg", "https://ae01.alicdn.com/kf/S4aff49a7462c4ce990091b491aa152eel.jpg"),
}

# Every supplier frame carries its own captions ("1PC", "No wrench", "Multi-tool model",
# "Thickened canvas is more wear-resistant"), so each is cropped to the roll alone.
FLAT_CROP = (0.02, 0.25, 0.98, 0.84)     # the roll laid flat, without "1PC" and "No wrench"
ROLLED_CROP = (0.44, 0.02, 0.98, 0.22)   # the same roll, rolled up
BACK_CROP = (0.74, 0.21, 0.99, 0.46)     # the plain back of the roll, from the front/back frame
FIT_CROP = (0.0, 0.25, 1.0, 0.81)        # wrenches in the pockets, captions cut off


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

    # ---------- HERO: the roll laid flat, empty, no text ----------
    c = Image.new("RGB", (W, H), (255, 255, 255))
    paste_center(c, fit(crop_frac(source("flat"), FLAT_CROP), W - 140, H - 140), W / 2, H / 2)
    c.save(OUT_DIR / "tool_roll_hero.png")

    # ---------- VALUE: rolled up, and the facts ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, "14 POCKET WRENCH ROLL", B.display(90), white, -2.0)
    ctext(d, W / 2, 168, "Lay it flat to fill it, roll it up to carry it", B.text(46, bold=True), white)
    paste_center(c, fit(crop_frac(source("flat"), ROLLED_CROP), 720, 300), 430, 560)
    paste_center(c, fit(crop_frac(source("back"), BACK_CROP), 560, 400), 430, 1000)
    ctext(d, 430, 1220, "Rolled up, and the plain back", B.text(28), B.col("ink_soft", V))
    rows = [
        ("14 POCKETS", "printed with sizes 8 to 24 mm"),
        ("ROLL UP", "rolls up for the toolbox or truck"),
        ("HANGING HOLES", "two, at the top corners"),
        ("EMPTY ROLL", "no tools are included"),
    ]
    fx, fy = 860, 430
    for i, (title, use) in enumerate(rows):
        y = fy + i * 200
        check(d, fx, y, 54, B.col("gold", V))
        d.text((fx + 84, y - 16), title, font=B.display(46), fill=B.col("deep", V))
        d.text((fx + 84, y + 46), use, font=B.text(27), fill=B.col("ink_soft", V))
    band(c, H - 140, H)
    ctext(d, W / 2, H - 116, "14 POCKETS   -   8 TO 24 MM   -   TOOLS NOT INCLUDED", B.text(40, bold=True), white)
    c.save(OUT_DIR / "tool_roll_value.png")

    # ---------- FIT: wrenches in the pockets, and the honesty lines ----------
    c = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, "HOW IT LOOKS FILLED", B.display(100), white, -2.0)
    ctext(d, W / 2, 168, "One wrench to a pocket, smallest to largest", B.text(42, bold=True), white)
    paste_center(c, fit(crop_frac(source("fit"), FIT_CROP), W - 200, 900), W / 2, 740)
    # Honesty lines, ON THE IMAGE. Do NOT remove: the roll is printed "COMBINATION SPANNER SET,
    # 14PCS, DROP FORGED", which reads like a wrench set. The buyer gets the empty roll.
    ctext(d, W / 2, 1270, "WRENCHES ARE NOT INCLUDED. You get the empty roll.",
          B.text(44, bold=True), B.col("ink", V))
    ctext(d, W / 2, 1345, "The wrenches are shown only to show the fit.",
          B.text(36), B.col("ink_soft", V))
    c.save(OUT_DIR / "tool_roll_fit.png")

    print(B.describe(V).splitlines()[0])
    for name in ("tool_roll_hero.png", "tool_roll_value.png", "tool_roll_fit.png"):
        p = OUT_DIR / name
        print(f"  {name:30} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
