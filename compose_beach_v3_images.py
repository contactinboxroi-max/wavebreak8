#!/usr/bin/env python3
"""compose_beach_v3_images.py - Beach Dry SET v3 marketing images.

v3 = a coherent 3-LAYER "keep every valuable dry" SYSTEM (not a pouch pile):
  LAYER 1 roll-top dry bag (shore/boat) + LAYER 2 floating phone pouch (in water)
  + LAYER 3 on-body card/cash pouch (worn while swimming).

The MOAT is the infographic - sell the WORKFLOW, not 3 pouches. Outputs:
  beach3_hero.png     - all 3 items on white, teal header, red "3 LAYERS" band (thumbnail)
  beach3_workflow.png - beach scene split into 3 numbered zones (shore / water / on-body)
  beach3_fits.png     - the 12L bag with "what fits" icon call-outs

    python compose_beach_v3_images.py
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
SAND = (250, 240, 214)
SEA = (186, 230, 253)

# real component photos (alicdn / aliexpress-media)
SRC = {
    "bag":   "https://ae-pic-a1.aliexpress-media.com/kf/S6cfe03f3bc2441139d0ac85f20fb9cf9Y.jpg",   # Blue 12L (code L)
    "pouch": "https://ae01.alicdn.com/kf/S948f27dee3fc4c719ba446a43cfc241aP.jpg",                   # Black floating phone pouch
    "card":  "https://ae-pic-a1.aliexpress-media.com/kf/S2a02d65dde05498e9a89ef698473a6c6T.jpg",    # waist card/cash pouch worn (item 3256811824788746), 800px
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

def fetch(url):
    r = requests.get(url, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
    r.raise_for_status()
    return Image.open(io.BytesIO(r.content)).convert("RGB")


def fit(img, box_w, box_h):
    im = img.copy()
    im.thumbnail((box_w, box_h), Image.LANCZOS)
    return im


def paste_center(canvas, img, cx, cy):
    x0, y0 = int(cx - img.width / 2), int(cy - img.height / 2)
    canvas.paste(img, (x0, y0))
    return (x0, y0, img.width, img.height)


def stamp_size(d, box, label="12L"):
    """Cover the bag's printed size number with a teal '12L' badge.
    The supplier's blue photo is printed '6L'; the kit ships 12L. Badge sits
    at ~x0.5, ~y0.61 of the (crop_top 0.12) bag image."""
    x0, y0, w, h = box
    cx = x0 + w * 0.50
    cy = y0 + h * 0.605
    bw, bh = w * 0.40, h * 0.20
    d.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2],
                        radius=int(bh * 0.28), fill=DEEP)
    f = font("impact.ttf", int(bh * 0.82))
    tw = d.textbbox((0, 0), label, font=f)
    d.text((cx - (tw[2] - tw[0]) / 2, cy - (tw[3] - tw[1]) / 2 - tw[1]),
           label, font=f, fill="white")


def ctext(d, cx, y, text, fnt, fill):
    w = d.textbbox((0, 0), text, font=fnt)[2]
    d.text((cx - w / 2, y), text, font=fnt, fill=fill)


def check(d, x, y, s, color=(16, 185, 129)):
    d.line([(x, y + s * 0.55), (x + s * 0.35, y + s * 0.9)], fill=color, width=max(3, s // 8))
    d.line([(x + s * 0.35, y + s * 0.9), (x + s, y)], fill=color, width=max(3, s // 8))


def crop_top(img, frac=0.12):
    return img.crop((0, int(img.height * frac), img.width, img.height))


def badge(d, cx, cy, n, r=46, fill=RED):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
    ctext(d, cx, cy - r + 6, str(n), font("arialbd.ttf", int(r * 1.4)), "white")


def main():
    imgs = {k: fetch(v) for k, v in SRC.items()}

    # ---------- HERO (search thumbnail) ----------
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 300], fill=TEAL)
    ctext(d, W / 2, 42, "BEACH DRY SET", font("impact.ttf", 150), "white")
    ctext(d, W / 2, 228, "Dry Bag  +  Floating Phone Pouch  +  Cash/Card Pouch",
          font("arialbd.ttf", 40), "white")
    bag = fit(crop_top(imgs["bag"]), 780, 640)
    stamp_size(d, paste_center(c, bag, 470, 700))
    pouch = fit(imgs["pouch"], 520, 520)
    paste_center(c, pouch, 1080, 620)
    card = fit(imgs["card"], 460, 460)
    paste_center(c, card, 1160, 1050)
    d.rectangle([0, H - 150, W, H], fill=RED)
    check(d, 285, H - 118, 70)
    ctext(d, W / 2 + 55, H - 122, "3 LAYERS - EVERYTHING STAYS DRY",
          font("arialbd.ttf", 58), "white")
    c.save(OUT_DIR / "beach3_hero.png")

    # ---------- WORKFLOW (the moat infographic) ----------
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 210], fill=DEEP)
    ctext(d, W / 2, 30, "SHORE  ->  SWIM  ->  ON YOU", font("impact.ttf", 120), "white")
    ctext(d, W / 2, 165, "one system keeps every valuable dry", font("arialbd.ttf", 34), "white")
    zones = [
        (SAND, "SHORE / BOAT", "12L roll-top dry bag", "towel, shirt & day kit", "bag", 1),
        (SEA,  "IN THE WATER", "floating phone pouch", "floats - won't sink", "pouch", 2),
        (SEA,  "ON YOUR BODY", "cash / card pouch", "keys, cash & cards on you", "card", 3),
    ]
    zh = (H - 210) // 3
    for i, (bg, head, item, sub, key, n) in enumerate(zones):
        y0 = 210 + i * zh
        d.rectangle([0, y0, W, y0 + zh], fill=bg)
        d.line([(0, y0), (W, y0)], fill="white", width=6)
        photo = fit(crop_top(imgs[key]) if key == "bag" else imgs[key], 360, zh - 60)
        pbox = paste_center(c, photo, 250, y0 + zh / 2)
        if key == "bag":
            stamp_size(d, pbox)
        badge(d, 560, y0 + 70, n)
        d.text((630, y0 + 34), head, font=font("impact.ttf", 78), fill=INK)
        d.text((632, y0 + 150), item, font=font("arialbd.ttf", 52), fill=DEEP)
        d.text((632, y0 + 220), sub, font=font("arial.ttf", 40), fill=GREY)
    c.save(OUT_DIR / "beach3_workflow.png")

    # ---------- WHAT FITS ----------
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 260], fill=TEAL)
    ctext(d, W / 2, 40, "12L HOLDS A DAY AT THE BEACH", font("impact.ttf", 108), "white")
    ctext(d, W / 2, 190, "roll-top seal  -  adjustable shoulder strap", font("arialbd.ttf", 38), "white")
    bag = fit(crop_top(imgs["bag"]), 720, 820)
    stamp_size(d, paste_center(c, bag, 470, 780))
    fits = ["Beach towel", "Spare shirt", "Sunscreen", "Sandals", "Snacks & keys"]
    fx, fy = 960, 470
    for i, t in enumerate(fits):
        y = fy + i * 130
        check(d, fx, y, 60)
        d.text((fx + 100, y - 4), t, font=font("arialbd.ttf", 62), fill=INK)
    d.rectangle([0, H - 130, W, H], fill=YELLOW)
    ctext(d, W / 2, H - 108, "KEEP THE BULK DRY ON THE SAND OR IN THE KAYAK",
          font("arialbd.ttf", 46), INK)
    c.save(OUT_DIR / "beach3_fits.png")

    print("wrote:", *(str(OUT_DIR / f) for f in
          ("beach3_hero.png", "beach3_workflow.png", "beach3_fits.png")))


if __name__ == "__main__":
    main()
