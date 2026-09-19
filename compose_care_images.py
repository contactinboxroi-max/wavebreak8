#!/usr/bin/env python3
"""compose_care_images.py - Snorkel Care Kit hero (replaces the lazy live hero).

WHY: the LIVE care hero (pulled from the listing) is unpolished - 3 product photos
floating on white with no header band, mismatched sizes, and visible raw backgrounds
(mouthpiece on newspaper, antifog with goggle clutter). The care VALUE card is already
clean (teal header + 3 labeled cards + save band), so this rebuilds ONLY the hero in
the same wavebreak8 style so the pair looks intentional and distinct.

Design: teal header band, 3 framed white cards (border masks the mouthpiece's raw
supplier background, same trick the value card uses), a big-center / flank layout so
it reads differently from the value grid, red benefit band at the base.

Sources (curated clean supplier crops, kept local in `kit images`):
  _care_c1.jpg = anti-fog spray bottle (clean, goggles behind = use-case)
  _care_c4.jpg = strap keeper double-ring (crop off the zoom-insets on the right)
  _mp1.jpg     = mouthpiece pair; crop the BLUE one (kit ships blue)

    python compose_care_images.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import brand as B

# The active palette. ONE constant in brand.py re-skins every script that uses
# these roles, which is why they are lookups rather than tuples now.
V = B.ACTIVE

IMG_DIR = Path(__file__).with_name("kit images")

W = H = 1600
TEAL = B.col("deep", V)
DEEP = B.col("deep", V)
INK = B.col("ink", V)
GREY = B.col("ink_soft", V)
LINE = B.col("surface_alt", V)
RED = B.col("deep", V)
GREEN = B.col("good", V)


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

def fit(img, box_w, box_h):
    im = img.copy()
    im.thumbnail((box_w, box_h), Image.LANCZOS)
    return im


def ctext(d, cx, y, text, fnt, fill):
    w = d.textbbox((0, 0), text, font=fnt)[2]
    d.text((cx - w / 2, y), text, font=fnt, fill=fill)


def check(d, x, y, s, color=GREEN):
    d.line([(x, y + s * 0.55), (x + s * 0.35, y + s * 0.9)], fill=color, width=max(3, s // 8))
    d.line([(x + s * 0.35, y + s * 0.9), (x + s, y)], fill=color, width=max(3, s // 8))


def card(canvas, d, cx, cy, cw, ch, product, label):
    """White rounded card + border, product fit inside, teal label bar at base.
    Border masks any raw supplier background on the product photo."""
    x0, y0, x1, y1 = int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2)
    # soft shadow
    d.rounded_rectangle([x0 + 8, y0 + 10, x1 + 8, y1 + 10], radius=28, fill=(226, 232, 240))
    d.rounded_rectangle([x0, y0, x1, y1], radius=28, fill="white", outline=LINE, width=4)
    label_h = 92
    img_area_h = ch - label_h - 40
    p = fit(product, cw - 56, img_area_h)
    px = int(cx - p.width / 2)
    py = int(y0 + 20 + (img_area_h - p.height) / 2)
    canvas.paste(p, (px, py))
    # label bar
    d.rounded_rectangle([x0, y1 - label_h, x1, y1], radius=28, fill=DEEP)
    d.rectangle([x0, y1 - label_h, x1, y1 - label_h + 28], fill=DEEP)  # square top of bar
    ctext(d, cx, y1 - label_h + 22, label, font("arialbd.ttf", 34), "white")


def main():
    antifog = Image.open(IMG_DIR / "_care_c1.jpg").convert("RGB")
    keeper_raw = Image.open(IMG_DIR / "_care_c4.jpg").convert("RGB")
    mp_raw = Image.open(IMG_DIR / "_mp1.jpg").convert("RGB")

    # CROPS MADE CONDITIONAL, 2026-09-19. The originals these were calibrated against were
    # multi-item shots: a mouthpiece PAIR side by side, and a keeper frame with zoom-inset
    # circles on the right. Both were replaced with SINGLE-product photos recovered from
    # `Aliexpress suppliers/Photos/Snorkel Care Kit/` (01_keeper, 02_antifog,
    # 03_mouthpiece_blue), because the originals were never committed and are gone.
    #
    # THE CROPS CANNOT SIMPLY BE DELETED. Applying the old pair-crop to a single centred
    # mouthpiece took the left 3 to 55 percent and produced a fragment, which is a
    # not-as-described risk rather than a cosmetic one. So the crop is applied ONLY when the
    # source still looks like a pair, which is decided by aspect ratio: the pair shot was far
    # wider than tall, and a single product shot is close to square.
    #
    # IF THE ORIGINAL FILES ARE EVER RESTORED, this reverts on its own, because the restored
    # pair would trip the ratio test again.
    mp_w, mp_h = mp_raw.size
    if mp_w / mp_h > 1.6:                      # the old pair layout
        mouth = mp_raw.crop((int(mp_w * 0.03), int(mp_h * 0.30),
                             int(mp_w * 0.55), int(mp_h * 0.92)))
    else:                                      # a single mouthpiece: use it whole
        mouth = mp_raw

    kw, kh = keeper_raw.size
    if kw / kh > 1.6:                          # the old frame with zoom-insets on the right
        keeper = keeper_raw.crop((0, 0, int(kw * 0.56), kh))
    else:                                      # a single keeper: use it whole
        keeper = keeper_raw

    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)

    # header
    d.rectangle([0, 0, W, 300], fill=TEAL)
    ctext(d, W / 2, 40, "SNORKEL CARE KIT", font("impact.ttf", 138), "white")
    ctext(d, W / 2, 220, "Anti-Fog Spray  +  Mouthpiece  +  Strap Keeper",
          font("arialbd.ttf", 42), "white")

    # big center card (anti-fog = the star) + two flanking cards (distinct from value grid).
    # positions checked for NO overlap: L 20-480 | C 490-1110 | R 1120-1580.
    card(c, d, W / 2, 780, 620, 820, antifog, "ANTI-FOG SPRAY 20ml")
    card(c, d, 250, 830, 460, 680, mouth, "MOUTHPIECE (BLUE)")
    card(c, d, 1350, 830, 460, 680, keeper, "STRAP KEEPER CLIP")

    # benefit band
    d.rectangle([0, H - 150, W, H], fill=RED)
    check(d, 250, H - 118, 70)
    ctext(d, W / 2 + 55, H - 122, "3-IN-1 GEAR CARE  -  KEEP MASKS FOG-FREE",
          font("arialbd.ttf", 54), "white")

    out = IMG_DIR / "care_hero.png"
    c.save(out)
    print("wrote:", out)


if __name__ == "__main__":
    main()
