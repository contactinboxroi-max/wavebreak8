#!/usr/bin/env python3
"""compose_claw_clips_images.py - gallery for the 4 pack 5 inch claw clips (2026-09-26).

SOURCE FRAMES are the supplier's own photos (AliExpress 1005006393537564, NanliAccessory Apparel
Accessories Store), read 2026-09-26: the clip worn in the hair beside its four colourways, the size
comparison chart, and the clip with its spring and teeth.

THREE FRAMES:
  _hero    the clip worn in a bun, with the four colourways beside it. No text of ours.
  _value   the measured clip cropped out of the supplier's own size chart, keeping its 5.0 inch
           dimension line, with our own bands and four facts. The rest of that chart is left out
           because it carries the supplier's own marketing lines.
  _colours the four colourways on white, with the honesty line ON THE IMAGE: the pack is assorted
           colours, so the mix can differ.

NOT CLAIMED: "non-slip", a strength claim, "high quality", a material beyond Plastic (the spec
field says Plastic; one of the supplier's own callouts says rubber, so the copy says neither), and
no claim to hold every hair type.

    python compose_claw_clips_images.py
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
    "worn": ("_claw_clips_worn.jpg", "https://ae01.alicdn.com/kf/S29b97608a99f404dae57afe18b47078dP.jpg"),
    "size": ("_claw_clips_size.jpg", "https://ae01.alicdn.com/kf/Sd438f253fb934a46a38d69f4e26dc122V.jpg"),
    "detail": ("_claw_clips_detail.jpg", "https://ae01.alicdn.com/kf/Sd64c95a3bdd84fe7accb9b8043a5e63ay.jpg"),
}

# Crops are given as fractions of the frame, so they hold whatever size the supplier serves.
# The size chart is 1500 x 1500-ish: the measured clip and its 5.0 inch line sit in the middle, the
# supplier's headline above it, the phone on the left and the "others" clip and its cross on the
# right. This window keeps the measured clip and the 5.0 inch dimension only.
SIZE_CROP = (0.345, 0.25, 0.70, 0.82)
# The four colourways sit on white down the right of the worn frame.
COLOURS_CROP = (0.60, 0.0, 1.0, 1.0)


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

    # ---------- HERO: the clip worn, with its colourways, no text of ours ----------
    c = Image.new("RGB", (W, H), (255, 255, 255))
    paste_center(c, fit(source("worn"), W - 60, H - 60), W / 2, H / 2)
    c.save(OUT_DIR / "claw_clips_hero.png")

    # ---------- VALUE: the measured clip and the facts ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, "5 INCH CLAW CLIPS", B.display(96), white, -2.0)
    ctext(d, W / 2, 168, "Extra large, against the common 4 inch clip", B.text(44, bold=True), white)
    paste_center(c, fit(crop_frac(source("size"), SIZE_CROP), 760, 760), 430, 800)
    rows = [
        ("4 CLIPS", "four in the pack"),
        ("5.0 INCHES", "12.7 cm, the supplier's own chart"),
        ("MATTE FINISH", "as shown in the photos"),
        ("METAL SPRING", "with inner teeth"),
    ]
    fx, fy = 860, 430
    for i, (title, use) in enumerate(rows):
        y = fy + i * 200
        check(d, fx, y, 54, B.col("gold", V))
        d.text((fx + 84, y - 16), title, font=B.display(46), fill=B.col("deep", V))
        d.text((fx + 84, y + 46), use, font=B.text(27), fill=B.col("ink_soft", V))
    band(c, H - 140, H)
    ctext(d, W / 2, H - 116, "FOUR CLIPS   -   5.0 INCH   -   ASSORTED COLOURS", B.text(42, bold=True), white)
    c.save(OUT_DIR / "claw_clips_value.png")

    # ---------- COLOURS: the four colourways and the honesty line ----------
    c = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, "ASSORTED COLOURS", B.display(96), white, -2.0)
    ctext(d, W / 2, 168, "The pack holds four clips in assorted colours", B.text(44, bold=True), white)
    paste_center(c, fit(crop_frac(source("worn"), COLOURS_CROP), 980, 980), W / 2, 770)
    # Honesty line, ON THE IMAGE. Do NOT remove: the pack is assorted, so the exact mix varies.
    ctext(d, W / 2, 1330, "Four matte clips, 5.0 inches long.", B.text(44, bold=True), B.col("ink", V))
    ctext(d, W / 2, 1400, "The colour mix in each pack is assorted, so it can differ from the photo.",
          B.text(36), B.col("ink_soft", V))
    c.save(OUT_DIR / "claw_clips_colours.png")

    print(B.describe(V).splitlines()[0])
    for name in ("claw_clips_hero.png", "claw_clips_value.png", "claw_clips_colours.png"):
        p = OUT_DIR / name
        print(f"  {name:30} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
