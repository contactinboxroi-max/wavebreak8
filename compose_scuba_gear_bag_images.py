#!/usr/bin/env python3
"""compose_scuba_gear_bag_images.py - Scuba / Snorkel Mesh Gear Bag Kit marketing images.

The MOAT is a DIVE GEAR-HAUL system, not a bare bag. Three pieces:
  HAUL IT ALL   - a big mesh duffle that drains + dries your fins/mask/snorkel/wetsuit
  KEEP IT DRY   - a floating waterproof phone pouch for the one item that must stay sealed
  CLEAR FIRST DIVE - a bottle of mask anti-fog

Honest framing: the duffle is MESH (drains, quick-dry, NOT sealed); the pouch is the
waterproof piece. Do NOT imply the mesh bag is waterproof.

Outputs:
  scuba_gear_bag_hero.png  - white-bg mesh duffle + floating pouch inset + anti-fog inset +
                             real beach/ocean in-use strip, teal header, red CTA band
  scuba_gear_bag_value.png - benefit infographic (drains/quick-dry / big-mouth duffle /
                             floating pouch / anti-fog + dive/snorkel use cases)

    python compose_scuba_gear_bag_images.py
"""
import io
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import brand as B

# The active palette. ONE constant in brand.py re-skins every script that uses
# these roles, which is why they are lookups rather than tuples now.
V = B.ACTIVE

OUT_DIR = Path(__file__).with_name("kit images")
OUT_DIR.mkdir(exist_ok=True)

W = H = 1600
TEAL = B.col("deep", V)
DEEP = B.col("deep", V)
INK = B.col("ink", V)
YELLOW = B.col("gold", V)
GREY = B.col("ink_soft", V)
RED = B.col("deep", V)
GREEN = B.col("good", V)
#   bag_a = white-bg mesh duffle (dual handles + side zip pocket) with busy sport insets
#           on the left third -> cropped to the clean product on the right.
#   bag_c = real man carrying a gear-loaded mesh duffle on a beach with surf behind.
#   pouch = reused Cruise floating waterproof phone pouch.
#   antifog = reused Snorkel Care 20ml anti-fog bottle.
SRC = {
    "bag":     OUT_DIR / "_scuba_bag_a.jpg",
    "beach":   OUT_DIR / "_scuba_bag_c.jpg",
    "pouch":   OUT_DIR / "_kayak_pouch.jpg",
    "antifog": OUT_DIR / "_scuba_antifog.jpg",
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


def main():
    imgs = {k: load(v) for k, v in SRC.items()}
    # bag_a has busy basketball insets on the LEFT third -> crop to the clean product (right).
    bw, bh = imgs["bag"].size
    imgs["bag"] = imgs["bag"].crop((int(bw * 0.37), 0, bw, bh))

    # ---------- HERO (search thumbnail) ----------
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 300], fill=TEAL)
    ctext(d, W / 2, 40, "SCUBA GEAR BAG KIT", font("impact.ttf", 118), "white")
    ctext(d, W / 2, 214, "Mesh Dive Duffle  +  Floating Phone Pouch  +  Mask Anti-Fog",
          font("arialbd.ttf", 40), "white")

    # main product (white-bg mesh duffle) left-center
    bag = fit(imgs["bag"], 900, 760)
    paste_center(c, bag, 560, 720)

    # floating pouch inset top-right
    pouch = fit(imgs["pouch"], 400, 400)
    px = paste_center(c, pouch, 1270, 540)
    d.rectangle([px[0] - 6, px[1] - 6, px[0] + px[2] + 6, px[1] + px[3] + 6], outline=DEEP, width=6)
    ctext(d, 1270, px[1] + px[3] + 8, "floats + waterproof", font("arialbd.ttf", 28), DEEP)

    # anti-fog inset bottom-right
    af = fit(imgs["antifog"], 300, 300)
    ax = paste_center(c, af, 1300, 1030)
    d.rectangle([ax[0] - 6, ax[1] - 6, ax[0] + ax[2] + 6, ax[1] + ax[3] + 6], outline=DEEP, width=6)
    ctext(d, 1300, ax[1] + ax[3] + 8, "clear first dive", font("arialbd.ttf", 28), DEEP)

    d.rectangle([0, H - 150, W, H], fill=RED)
    check(d, 250, H - 118, 70)
    ctext(d, W / 2 + 55, H - 122, "HAUL IT ALL  -  KEEP YOUR PHONE DRY",
          font("arialbd.ttf", 58), "white")
    c.save(OUT_DIR / "scuba_gear_bag_hero.png")

    # ---------- VALUE (benefit infographic) ----------
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 230], fill=DEEP)
    ctext(d, W / 2, 26, "ALL YOUR GEAR, ONE BAG", font("impact.ttf", 108), "white")
    ctext(d, W / 2, 168, "Drains, dries, and hauls it all. Phone stays dry.",
          font("arialbd.ttf", 40), "white")

    beach = cover(imgs["beach"], 720, 780)
    paste_center(c, beach, 430, 720)

    rows = [
        ("DRAINS + QUICK-DRY MESH", "wet fins, mask, snorkel - no soaked bag"),
        ("BIG-MOUTH DUFFLE", "70x28x28cm, dual handles + side pocket"),
        ("FLOATING PHONE POUCH", "waterproof, touch-through, floats"),
        ("MASK ANTI-FOG", "clear vision from the first descent"),
        ("ONE-SIZE, FOLDS FLAT", "packs down empty - no fit guesswork"),
    ]
    fx, fy = 880, 320
    for i, (cap, use) in enumerate(rows):
        y = fy + i * 156
        check(d, fx, y, 58)
        d.text((fx + 92, y - 18), cap, font=font("impact.ttf", 48), fill=DEEP)
        d.text((fx + 92, y + 48), use, font=font("arial.ttf", 31), fill=GREY)
    d.rectangle([0, H - 130, W, H], fill=YELLOW)
    ctext(d, W / 2, H - 106, "SCUBA  -  SNORKEL  -  FREEDIVE  -  BEACH  -  BOAT",
          font("arialbd.ttf", 46), INK)
    c.save(OUT_DIR / "scuba_gear_bag_value.png")

    print("wrote:", *(str(OUT_DIR / f) for f in
                       ("scuba_gear_bag_hero.png", "scuba_gear_bag_value.png")))


if __name__ == "__main__":
    main()
