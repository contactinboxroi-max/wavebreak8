#!/usr/bin/env python3
"""compose_kayak_deck_bag_images.py - Kayak / SUP Deck Bag Kit marketing images.

The MOAT is DECK ORGANIZATION + phone-safe, not a bare bag. Two jobs:
  CLIP IT ON  - mesh bag bungee-mounts to a kayak/SUP deck so gear stays put + drains
  KEEP IT DRY - a floating waterproof phone pouch for the one thing that must stay sealed

Honest framing: the deck bag is MESH (quick-dry, drains spray); the pouch is the
waterproof piece. Do NOT imply the mesh bag is waterproof.

Outputs:
  kayak_deck_bag_hero.png  - white-bg bag (4 carabiners + dims) + pouch inset +
                             real kayak/SUP in-use strip, teal header, red CTA band
  kayak_deck_bag_value.png - benefit infographic (deck-mount / quick-dry mesh /
                             floating pouch + paddle use cases)

    python compose_kayak_deck_bag_images.py
"""
import io
from pathlib import Path

import requests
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
# Downloaded 2026-07-27; alicdn ids: bag/dims Sd811a4ea..., kayak S6b9b592a...,
# SUP S0ca2a469..., marina S8a7a0500...; pouch reused Cruise Scc40d36f...
SRC = {
    "bag":    OUT_DIR / "_kayak_deckbag_main.jpg",   # white-bg product + dims + 4 carabiners
    "kayak":  OUT_DIR / "_kayak_deckbag_1.jpg",      # bag on red kayak bow, misty lake
    "sup":    OUT_DIR / "_kayak_deckbag_2.jpg",      # bag on SUP bow, clean water
    "pouch":  OUT_DIR / "_kayak_pouch.jpg",          # floating waterproof phone pouch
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

    # ---------- HERO (search thumbnail) ----------
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 300], fill=TEAL)
    ctext(d, W / 2, 40, "KAYAK DECK BAG KIT", font("impact.ttf", 118), "white")
    ctext(d, W / 2, 214, "Mesh Deck Storage Bag  +  Floating Waterproof Phone Pouch",
          font("arialbd.ttf", 42), "white")

    # main product (white-bg bag with dims + carabiners) left-center
    bag = fit(imgs["bag"], 900, 760)
    paste_center(c, bag, 560, 720)

    # floating pouch inset top-right
    pouch = fit(imgs["pouch"], 430, 430)
    px = paste_center(c, pouch, 1250, 560)
    d.rectangle([px[0] - 6, px[1] - 6, px[0] + px[2] + 6, px[1] + px[3] + 6], outline=DEEP, width=6)
    ctext(d, 1250, px[1] + px[3] + 8, "floats + waterproof", font("arialbd.ttf", 30), DEEP)

    # real in-use strip bottom-right (kayak on lake)
    kayak = cover(imgs["kayak"], 560, 300)
    paste_center(c, kayak, 1250, 1080)

    d.rectangle([0, H - 150, W, H], fill=RED)
    check(d, 250, H - 118, 70)
    ctext(d, W / 2 + 55, H - 122, "CLIP IT ON  -  KEEP YOUR PHONE DRY",
          font("arialbd.ttf", 58), "white")
    c.save(OUT_DIR / "kayak_deck_bag_hero.png")

    # ---------- VALUE (benefit infographic) ----------
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 230], fill=DEEP)
    ctext(d, W / 2, 26, "DECK GEAR, SORTED", font("impact.ttf", 122), "white")
    ctext(d, W / 2, 172, "Clip it on. Keep it handy. Keep your phone dry.",
          font("arialbd.ttf", 40), "white")

    sup = cover(imgs["sup"], 720, 780)
    paste_center(c, sup, 430, 720)

    rows = [
        ("BUNGEE DECK-MOUNT", "4 carabiners + elastic grid clip to any deck"),
        ("FITS KAYAK OR SUP", "one size 37.5 x 29.5 cm - no fit guesswork"),
        ("QUICK-DRY MESH", "spray drains straight through, gear stays put"),
        ("FLOATING PHONE POUCH", "waterproof, touch-through, floats if dropped"),
        ("GRAB WITHOUT A HATCH", "snacks, keys, sunglasses close at hand"),
    ]
    fx, fy = 880, 320
    for i, (cap, use) in enumerate(rows):
        y = fy + i * 156
        check(d, fx, y, 58)
        d.text((fx + 92, y - 18), cap, font=font("impact.ttf", 52), fill=DEEP)
        d.text((fx + 92, y + 50), use, font=font("arial.ttf", 33), fill=GREY)
    d.rectangle([0, H - 130, W, H], fill=YELLOW)
    ctext(d, W / 2, H - 106, "KAYAK  -  PADDLEBOARD  -  CANOE  -  LAKE  -  CALM COAST",
          font("arialbd.ttf", 46), INK)
    c.save(OUT_DIR / "kayak_deck_bag_value.png")

    print("wrote:", *(str(OUT_DIR / f) for f in
                       ("kayak_deck_bag_hero.png", "kayak_deck_bag_value.png")))


if __name__ == "__main__":
    main()
