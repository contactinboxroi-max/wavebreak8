#!/usr/bin/env python3
"""compose_dive_light_images.py - Dive Light Safety Set marketing images.

The MOAT is an HONEST-SPEC SAFETY SET, not a fake-'300000LM' single torch. Two jobs:
  SEE      - bright real IP68 / 100M rechargeable 18650 dive torch
  BE SEEN  - water-activated clip-on LED marker strobe (300hr) so buddy + boat spot you

Outputs:
  dive_light_hero.png  - torch + strobe on white, navy header, red SEE/BE SEEN band (thumbnail)
  dive_light_value.png - 2-benefit infographic (torch / strobe + honest-spec callout)

    python compose_dive_light_images.py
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
NAVY = B.col("deep", V)
DEEP = B.col("deep", V)
TEAL = B.col("deep", V)
INK = B.col("ink", V)
YELLOW = B.col("gold", V)
GREY = B.col("ink_soft", V)
RED = B.col("deep", V)
GREEN = B.col("good", V)
SRC = {
    "torch":  OUT_DIR / "_dive_primary_1.jpg",   # black torch underwater, IP68 100M
    "torch2": OUT_DIR / "_dive_primary_2.jpg",   # clean torch product shot
    "strobe": OUT_DIR / "_dive_strobe_1.jpg",    # clip-on water-activated LED beacon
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


def paste_center(canvas, img, cx, cy):
    x0, y0 = int(cx - img.width / 2), int(cy - img.height / 2)
    canvas.paste(img, (x0, y0))
    return (x0, y0, img.width, img.height)


def ctext(d, cx, y, text, fnt, fill):
    w = d.textbbox((0, 0), text, font=fnt)[2]
    d.text((cx - w / 2, y), text, font=fnt, fill=fill)


def check(d, x, y, s, color=GREEN):
    d.line([(x, y + s * 0.55), (x + s * 0.35, y + s * 0.9)], fill=color, width=max(3, s // 8))
    d.line([(x + s * 0.35, y + s * 0.9), (x + s, y)], fill=color, width=max(3, s // 8))


def badge(d, cx, cy, r, top, bot, ring=YELLOW):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=NAVY, outline=ring, width=max(4, r // 12))
    ctext(d, cx, cy - r * 0.55, top, font("impact.ttf", int(r * 0.62)), ring)
    ctext(d, cx, cy + r * 0.05, bot, font("arialbd.ttf", int(r * 0.30)), "white")


def main():
    imgs = {k: load(v) for k, v in SRC.items()}

    # ---------- HERO (search thumbnail) ----------
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 300], fill=NAVY)
    ctext(d, W / 2, 40, "DIVE LIGHT KIT", font("impact.ttf", 140), "white")
    ctext(d, W / 2, 228, "IP68 Rechargeable Torch  +  Water-Activated Safety Strobe",
          font("arialbd.ttf", 40), "white")
    torch = fit(imgs["torch"], 820, 760)
    paste_center(c, torch, 560, 730)
    strobe = fit(imgs["strobe"], 520, 520)
    paste_center(c, strobe, 1230, 760)
    # honest-spec badge
    badge(d, 1300, 400, 130, "IP68", "100M RATED")
    d.rectangle([0, H - 150, W, H], fill=RED)
    check(d, 300, H - 118, 70)
    ctext(d, W / 2 + 55, H - 122, "SEE  -  BE SEEN  -  DIVE SAFE",
          font("arialbd.ttf", 60), "white")
    c.save(OUT_DIR / "dive_light_hero.png")

    # ---------- VALUE (2-benefit infographic) ----------
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 230], fill=DEEP)
    ctext(d, W / 2, 26, "SEE. BE SEEN.", font("impact.ttf", 128), "white")
    ctext(d, W / 2, 172, "A real dive light + a real safety strobe.", font("arialbd.ttf", 40), "white")
    torch = fit(imgs["torch2"], 700, 780)
    paste_center(c, torch, 430, 730)
    rows = [
        ("BRIGHT IP68 TORCH", "real 100M waterproof rating, not fake lumens"),
        ("RECHARGEABLE 18650", "battery + wrist hand-rope included"),
        ("WATER-ACTIVATED STROBE", "auto-on clip-on LED marker beacon"),
        ("BE-SEEN SAFETY", "buddy & boat spot you in dark or chop"),
        ("300-HOUR RUNTIME", "clips to BCD or gear with a carabiner"),
    ]
    fx, fy = 880, 320
    for i, (cap, use) in enumerate(rows):
        y = fy + i * 156
        check(d, fx, y, 58)
        d.text((fx + 92, y - 18), cap, font=font("impact.ttf", 52), fill=DEEP)
        d.text((fx + 92, y + 50), use, font=font("arial.ttf", 32), fill=GREY)
    d.rectangle([0, H - 130, W, H], fill=YELLOW)
    ctext(d, W / 2, H - 106, "NIGHT DIVE  -  WRECK  -  SPEARFISHING  -  SNORKEL  -  CAVE",
          font("arialbd.ttf", 46), INK)
    c.save(OUT_DIR / "dive_light_value.png")

    print("wrote:", *(str(OUT_DIR / f) for f in ("dive_light_hero.png", "dive_light_value.png")))


if __name__ == "__main__":
    main()
