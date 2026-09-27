#!/usr/bin/env python3
"""compose_windshield_wand_images.py - gallery for the windshield cleaning wand with 4 pads (2026-09-27).

SOURCE FRAMES are the supplier's own photos (AliExpress 1005006893741431, Shop1102659735 Store),
read 2026-09-27: the option photo of the exact option sold ("Blue and 3pcs Rag": the wand with a
blue pad fitted, beside three spare pads), the wand in use inside a car, and a hand pulling a pad
off the head.

THREE FRAMES:
  _hero   the option photo, the one that ships. No text of ours.
  _value  the wand in use, beside four facts, with a note that the pads in that photo are green.
  _pads   a hand changing the pad, with the honesty lines ON THE IMAGE: what is in the box, and
          that it is a hand tool with no cleaner included.

NOT CLAIMED: microfiber, anti-fog, a rotating head, a length, "scratch-free" or "streak-free". The
supplier's gallery says microfiber, a 180 degree head and 40 cm, but its spec field shows only
Material PP and a blade width of 12.5, and its own box is 34 cm long, so the gallery is not repeated.

    python compose_windshield_wand_images.py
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
    "option": ("_wand_option.jpg", "https://ae01.alicdn.com/kf/S9dae1ca4db024a6aaaee6b4db41076c46.jpg"),
    "inuse": ("_wand_inuse.jpg", "https://ae01.alicdn.com/kf/S28b83d2d51034f0d8ace0f25a5e7bdd96.jpg"),
    "pad": ("_wand_pad.jpg", "https://ae01.alicdn.com/kf/S03a2b6b2ded74e2e86935defb1b8ebafh.jpg"),
}

# The in-use frame carries the supplier's round inset (bottom right) of the blue kit; it is kept,
# because it shows the option that ships. The pad frame carries the supplier's own
# "Replaceable Easy to clean" caption top right, so it is cropped to the lower part.
PAD_CROP = (0.0, 0.30, 1.0, 1.0)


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

    # ---------- HERO: the option that ships, no text ----------
    c = Image.new("RGB", (W, H), (255, 255, 255))
    paste_center(c, fit(source("option"), W - 160, H - 160), W / 2, H / 2)
    c.save(OUT_DIR / "windshield_wand_hero.png")

    # ---------- VALUE: in use, and the facts ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, "WINDSHIELD WAND", B.display(96), white, -2.0)
    ctext(d, W / 2, 168, "Reach the inside of the glass from the seat", B.text(46, bold=True), white)
    paste_center(c, fit(source("inuse"), 760, 760), 430, 760)
    ctext(d, 430, 1160, "Shown with green pads. Yours ship blue.", B.text(28), B.col("ink_soft", V))
    rows = [
        ("LONG HANDLE", "for the inside of the windshield"),
        ("4 PADS", "1 fitted and 3 spares"),
        ("SLIP-ON PADS", "pull one off, fit the next"),
        ("HANGING HOLE", "at the end of the handle"),
    ]
    fx, fy = 860, 430
    for i, (title, use) in enumerate(rows):
        y = fy + i * 200
        check(d, fx, y, 54, B.col("gold", V))
        d.text((fx + 84, y - 16), title, font=B.display(46), fill=B.col("deep", V))
        d.text((fx + 84, y + 46), use, font=B.text(27), fill=B.col("ink_soft", V))
    band(c, H - 140, H)
    ctext(d, W / 2, H - 116, "LONG HANDLE   -   4 PADS   -   INSIDE GLASS", B.text(40, bold=True), white)
    c.save(OUT_DIR / "windshield_wand_value.png")

    # ---------- PADS: changing a pad, and the honesty lines ----------
    c = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, "4 PADS IN THE BOX", B.display(100), white, -2.0)
    ctext(d, W / 2, 168, "One on the wand, three to swap in", B.text(42, bold=True), white)
    paste_center(c, fit(crop_frac(source("pad"), PAD_CROP), W - 240, 880), W / 2, 740)
    # Honesty lines, ON THE IMAGE. Do NOT remove: the supplier's gallery claims materials and a
    # rotating head that its spec does not show, and a buyer should know no cleaner comes with it.
    ctext(d, W / 2, 1290, "In the box: 1 wand and 4 pads (1 fitted, 3 spare).",
          B.text(42, bold=True), B.col("ink", V))
    ctext(d, W / 2, 1360, "A hand tool. No cleaning spray is included. Pads shown here are green.",
          B.text(36), B.col("ink_soft", V))
    c.save(OUT_DIR / "windshield_wand_pads.png")

    print(B.describe(V).splitlines()[0])
    for name in ("windshield_wand_hero.png", "windshield_wand_value.png", "windshield_wand_pads.png"):
        p = OUT_DIR / name
        print(f"  {name:30} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
