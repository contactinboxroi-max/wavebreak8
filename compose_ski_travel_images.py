#!/usr/bin/env python3
"""compose_ski_travel_images.py - Ski & Snowboard Travel Bag Kit marketing images.

The MOAT is CAR-TO-MOUNTAIN TRANSPORT, not armour. Two jobs:
  STRAP THEM  - fastener straps clamp skis base-to-base so the pair stops flopping
                apart and the edges stop chewing the topsheets
  BAG THEM    - 182cm full-length waterproof polyester sleeve keeps skis, poles or a
                board off the car seats and stops edges gouging the trim

HONESTY IS THE DIFFERENTIATOR AND IT IS DELIBERATE. This bag is an UNPADDED
polyester sleeve. 7 of 79 supplier reviews flag "thin material". The lane is full
of listings implying airline-grade protection on bags exactly like this one. We say
"unpadded sleeve" on the hero, in the value panel, and in the description. On an
85.7% rehab account an overclaim that triggers one return plus one negative costs
far more than the handful of sales the overclaim would win. Do NOT soften this
copy later. Do NOT add the word "padded" anywhere.

Outputs:
  ski_travel_hero.png   - white-bg full bag + black strap inset + 182cm dims strip,
                          navy header, red CTA band
  ski_travel_value.png  - benefit infographic (strap pair / full length / waterproof
                          shell / carry handles / honest unpadded note)

    python compose_ski_travel_images.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import brand as B

# The active palette. ONE constant in brand.py re-skins every script that uses
# these roles, which is why they are lookups rather than tuples now.
V = B.ACTIVE

OUT_DIR = Path(__file__).with_name("kit images")
OUT_DIR.mkdir(exist_ok=True)

W = H = 1600
# Winter palette. Deliberately NOT the teal used by the water kits, so the snow
# lane reads as its own product family in the seller's gallery.
ICE = (56, 132, 255)
NAVY = B.col("deep", V)
INK = B.col("ink", V)
YELLOW = B.col("gold", V)
GREY = B.col("ink_soft", V)
RED = B.col("deep", V)
GREEN = B.col("good", V)
# under confirmed US ship-to context.
#   bag   item 3256810086129447 (OutdoorExplore Store, $15.07, free ship)
#   strap item 3256810386577265 (Stone Fully Managed Store, $2.27)
SRC = {
    "bag":     OUT_DIR / "_skibag_3.jpg",    # full bag, open, white bg
    "dims":    OUT_DIR / "_skibag_0.jpg",    # 182cm / 35cm dimensioned shot
    "handles": OUT_DIR / "_skibag_1.jpg",    # webbing carry handles detail
    "strap":   OUT_DIR / "_skistrap_0.jpg",  # strap pair, blue over BLACK
    "inuse":   OUT_DIR / "_skistrap_3.jpg",  # black strap clamping real skis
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

def load(p):
    return Image.open(p).convert("RGB")


def fit(img, box_w, box_h):
    im = img.copy()
    im.thumbnail((box_w, box_h), Image.LANCZOS)
    return im


def cover(img, box_w, box_h):
    """Scale + center-crop to exactly fill box_w x box_h."""
    im = img.copy()
    src_r = im.width / im.height
    box_r = box_w / box_h
    if src_r > box_r:
        nh = box_h
        nw = int(nh * src_r)
    else:
        nw = box_w
        nh = int(nw / src_r)
    im = im.resize((nw, nh), Image.LANCZOS)
    l = (nw - box_w) // 2
    t = (nh - box_h) // 2
    return im.crop((l, t, l + box_w, t + box_h))


def crop_frac(img, x0, y0, x1, y1):
    """Crop by fractional box. Used to isolate the BLACK strap from the supplier
    photo, which stacks a blue strap on top of the black one. We sell Black."""
    return img.crop((int(img.width * x0), int(img.height * y0),
                     int(img.width * x1), int(img.height * y1)))


def paste_center(canvas, img, cx, cy):
    x0, y0 = int(cx - img.width / 2), int(cy - img.height / 2)
    canvas.paste(img, (x0, y0))
    return (x0, y0, img.width, img.height)


def ctext(d, cx, y, text, fnt, fill):
    w = d.textbbox((0, 0), text, font=fnt)[2]
    d.text((cx - w / 2, y), text, font=fnt, fill=fill)


def check(d, x, y, s, color=GREEN):
    # Arial has no checkmark glyph, so draw it with two lines.
    d.line([(x, y + s * 0.55), (x + s * 0.35, y + s * 0.9)], fill=color, width=max(3, s // 8))
    d.line([(x + s * 0.35, y + s * 0.9), (x + s, y)], fill=color, width=max(3, s // 8))


def main():
    imgs = {k: load(v) for k, v in SRC.items()}
    # Bottom half of the strap photo is the BLACK pair (blue sits above it).
    # 0.50 not 0.45: at 0.45 a blue sliver survives along the top edge.
    black_strap = crop_frac(imgs["strap"], 0.04, 0.50, 0.96, 0.98)
    # The dims photo stacks the labelled bag over a ghosted skis-and-poles diagram.
    # Keep only the top band, otherwise a center-crop throws the 182cm label away.
    dims_top = crop_frac(imgs["dims"], 0.0, 0.10, 1.0, 0.56)
    # Trim the dead white margin around the bag so it fills its slot.
    bag_tight = crop_frac(imgs["bag"], 0.02, 0.18, 0.98, 0.88)

    # ---------- HERO (search thumbnail) ----------
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 300], fill=NAVY)
    ctext(d, W / 2, 40, "SKI & SNOWBOARD BAG KIT", font("impact.ttf", 104), "white")
    ctext(d, W / 2, 214, "182cm Waterproof Carry Bag  +  2 Ski Fastener Straps",
          font("arialbd.ttf", 42), "white")

    bag = fit(bag_tight, 1000, 820)
    paste_center(c, bag, 545, 715)

    st = fit(black_strap, 430, 290)
    px = paste_center(c, st, 1265, 545)
    d.rectangle([px[0] - 6, px[1] - 6, px[0] + px[2] + 6, px[1] + px[3] + 6],
                outline=ICE, width=6)
    ctext(d, 1265, px[1] + px[3] + 14, "2 fastener straps", font("arialbd.ttf", 30), ICE)

    dims = fit(dims_top, 600, 330)
    paste_center(c, dims, 1265, 1010)
    ctext(d, 1265, 1168, "182 cm / 71.6 in", font("arialbd.ttf", 36), NAVY)

    # Honest disclosure ON THE HERO, not buried in the description.
    ctext(d, W / 2, H - 232, "Unpadded polyester sleeve  -  built for car transport & storage",
          font("arialbd.ttf", 33), GREY)

    d.rectangle([0, H - 150, W, H], fill=RED)
    check(d, 250, H - 118, 70)
    ctext(d, W / 2 + 55, H - 122, "STRAP THEM.  BAG THEM.  GO.",
          font("arialbd.ttf", 58), "white")
    c.save(OUT_DIR / "ski_travel_hero.png")

    # ---------- VALUE (benefit infographic) ----------
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 230], fill=ICE)
    ctext(d, W / 2, 26, "GET THEM TO THE MOUNTAIN", font("impact.ttf", 96), "white")
    ctext(d, W / 2, 168, "Strap the pair together. Slide them in. Load the car.",
          font("arialbd.ttf", 40), "white")

    inuse = cover(imgs["inuse"], 720, 780)
    paste_center(c, inuse, 430, 720)

    rows = [
        ("2 FASTENER STRAPS", "clamp skis base-to-base, no flopping"),
        ("FULL 182 cm LENGTH", "fits skis + poles, or a board"),
        ("WATERPROOF SHELL", "wet gear stays off your car seats"),
        ("CARRY HANDLES + ZIP", "shoulder it, full-length zipper"),
        ("UNPADDED SLEEVE", "honest: transport & storage, not armour"),
    ]
    fx, fy = 880, 320
    for i, (cap, use) in enumerate(rows):
        y = fy + i * 156
        last = i == len(rows) - 1
        check(d, fx, y, 58, GREY if last else GREEN)
        d.text((fx + 92, y - 18), cap, font=font("impact.ttf", 50),
               fill=GREY if last else NAVY)
        d.text((fx + 92, y + 50), use, font=font("arial.ttf", 32), fill=GREY)

    d.rectangle([0, H - 130, W, H], fill=YELLOW)
    ctext(d, W / 2, H - 106, "SKI  -  SNOWBOARD  -  CAR  -  STORAGE  -  TRAVEL",
          font("arialbd.ttf", 46), INK)
    c.save(OUT_DIR / "ski_travel_value.png")

    print("wrote:", *(str(OUT_DIR / f) for f in
                      ("ski_travel_hero.png", "ski_travel_value.png")))


if __name__ == "__main__":
    main()
