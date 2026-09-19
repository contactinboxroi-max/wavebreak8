#!/usr/bin/env python3
"""compose_swim_buoy_images.py - Open Water Swim Buoy Safety Kit marketing images.

The MOAT is the SAFETY SYSTEM, not a bare buoy. Sell three jobs at once:
  BE SEEN   - hi-vis orange tow buoy so boats/jet-skis spot a lone swimmer
  STAY DRY  - buoy dry compartment + a floating phone pouch
  BE HEARD  - emergency whistle for solo/early-morning swims

Outputs:
  swim_buoy_hero.png  - all 3 items on white, teal header, red BE SEEN band (thumbnail)
  swim_buoy_value.png - 3-benefit infographic (visibility / dry / signal + use cases)

    python compose_swim_buoy_images.py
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
ORANGE = (234, 88, 12)

# real component photos - honest to the shipped kit
SRC = {
    "buoy":    "https://ae01.alicdn.com/kf/S15f084c84933473d96534aad3d3eb26fO.jpg",   # hi-vis tow buoy + belt
    "pouch":   "https://ae-pic-a1.aliexpress-media.com/kf/Scc40d36ff3e4469fa0e3c097d568e162y.jpg",  # floating phone pouch
    "whistle": "https://ae01.alicdn.com/kf/S6aeeeedfc8384680a0a311f257ee79aat.jpg",   # emergency whistle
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


def ctext(d, cx, y, text, fnt, fill):
    w = d.textbbox((0, 0), text, font=fnt)[2]
    d.text((cx - w / 2, y), text, font=fnt, fill=fill)


def check(d, x, y, s, color=GREEN):
    d.line([(x, y + s * 0.55), (x + s * 0.35, y + s * 0.9)], fill=color, width=max(3, s // 8))
    d.line([(x + s * 0.35, y + s * 0.9), (x + s, y)], fill=color, width=max(3, s // 8))


def main():
    imgs = {k: fetch(v) for k, v in SRC.items()}

    # ---------- HERO (search thumbnail) ----------
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 300], fill=TEAL)
    ctext(d, W / 2, 40, "SWIM BUOY KIT", font("impact.ttf", 140), "white")
    ctext(d, W / 2, 228, "Hi-Vis Tow Float  +  Floating Phone Pouch  +  Safety Whistle",
          font("arialbd.ttf", 40), "white")
    buoy = fit(imgs["buoy"], 780, 720)
    paste_center(c, buoy, 560, 720)
    pouch = fit(imgs["pouch"], 460, 460)
    paste_center(c, pouch, 1230, 620)
    whistle = fit(imgs["whistle"], 420, 420)
    paste_center(c, whistle, 1240, 1050)
    d.rectangle([0, H - 150, W, H], fill=RED)
    check(d, 250, H - 118, 70)
    ctext(d, W / 2 + 55, H - 122, "BE SEEN  -  STAY DRY  -  SWIM SAFE",
          font("arialbd.ttf", 60), "white")
    c.save(OUT_DIR / "swim_buoy_hero.png")

    # ---------- VALUE (3-benefit infographic) ----------
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 230], fill=DEEP)
    ctext(d, W / 2, 26, "SWIM SAFE, SOLO", font("impact.ttf", 128), "white")
    ctext(d, W / 2, 172, "Be seen. Stay dry. Be heard.", font("arialbd.ttf", 40), "white")
    buoy = fit(imgs["buoy"], 700, 760)
    paste_center(c, buoy, 430, 720)
    rows = [
        ("HIGH VISIBILITY", "hi-vis orange - boats & jet-skis see you"),
        ("TOW, DON'T CARRY", "waist belt tows the buoy behind you"),
        ("DRY STORAGE", "sealed compartment for phone, keys, gels"),
        ("FLOATING PHONE POUCH", "phone stays dry and floats if dropped"),
        ("EMERGENCY WHISTLE", "signal for help on a solo swim"),
    ]
    fx, fy = 880, 320
    for i, (cap, use) in enumerate(rows):
        y = fy + i * 156
        check(d, fx, y, 58)
        d.text((fx + 92, y - 18), cap, font=font("impact.ttf", 54), fill=DEEP)
        d.text((fx + 92, y + 50), use, font=font("arial.ttf", 34), fill=GREY)
    d.rectangle([0, H - 130, W, H], fill=YELLOW)
    ctext(d, W / 2, H - 106, "OPEN WATER  -  LAKE  -  OCEAN  -  TRIATHLON  -  WILD SWIM",
          font("arialbd.ttf", 46), INK)
    c.save(OUT_DIR / "swim_buoy_value.png")

    print("wrote:", *(str(OUT_DIR / f) for f in ("swim_buoy_hero.png", "swim_buoy_value.png")))


if __name__ == "__main__":
    main()
