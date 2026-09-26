#!/usr/bin/env python3
"""compose_knife_sharpener_images.py - gallery for the 4 stage kitchen knife sharpener (2026-09-26).

SOURCE FRAMES are the supplier's own photos (AliExpress 1005007062364830, Shop1103515678 Store),
read 2026-09-26: the sharpener on a counter, and the underside showing the four slotted cutters and
the anti-slip base pads.

THREE FRAMES:
  _hero   the supplier's counter shot. No text of ours.
  _value  the underside: the four slots and the red anti-slip pads, beside four facts.
  _slots  a zoom on the slots themselves, with the honesty lines ON THE IMAGE: four slots, a
          hand-held tool, and not an electric sharpener.

NOT CLAIMED: a metal (the spec says Material "Other" and Metal Type "Aluminum alloy", while the
photos show steel-coloured cutters, so no metal is named), a slot function such as coarse or fine,
tungsten, ceramic or diamond, an angle guide, a claim to sharpen every knife, and the supplier's own
"Eco-Friendly" line.

    python compose_knife_sharpener_images.py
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
    "counter": ("_sharpener_counter.jpg", "https://ae01.alicdn.com/kf/Sdc0e2fd97502488c9e4f5ebf28239d78M.jpg"),
    "base": ("_sharpener_base.jpg", "https://ae01.alicdn.com/kf/S79b2831bea384e88a9b8be7abe058524n.jpg"),
}

# Fractions of the base frame: the four slotted cutters run across the middle, with the red anti-slip
# pads along the bottom edge. The supplier's own "Detachable design" caption sits bottom right, so a
# second frame is built from a zoom of the slots that leaves the caption out.
SLOTS_CROP = (0.02, 0.10, 0.72, 0.70)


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

    # ---------- HERO: the supplier's counter shot, no text ----------
    c = Image.new("RGB", (W, H), (255, 255, 255))
    paste_center(c, fit(source("counter"), W - 100, H - 100), W / 2, H / 2)
    c.save(OUT_DIR / "knife_sharpener_hero.png")

    # ---------- VALUE: the underside and the facts ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, "4 STAGE SHARPENER", B.display(96), white, -2.0)
    ctext(d, W / 2, 168, "Four slots and an anti-slip base", B.text(46, bold=True), white)
    paste_center(c, fit(source("base"), 780, 780), 430, 800)
    rows = [
        ("FOUR SLOTS", "each with its own cutters"),
        ("ANTI-SLIP BASE", "the red pads, as in the photos"),
        ("RED AND BLACK", "the colour that ships"),
        ("HAND-HELD", "a handle and a hanging loop"),
    ]
    fx, fy = 860, 430
    for i, (title, use) in enumerate(rows):
        y = fy + i * 200
        check(d, fx, y, 54, B.col("gold", V))
        d.text((fx + 84, y - 16), title, font=B.display(46), fill=B.col("deep", V))
        d.text((fx + 84, y + 46), use, font=B.text(27), fill=B.col("ink_soft", V))
    band(c, H - 140, H)
    ctext(d, W / 2, H - 116, "FOUR SLOTS   -   ANTI-SLIP BASE   -   RED AND BLACK", B.text(40, bold=True), white)
    c.save(OUT_DIR / "knife_sharpener_value.png")

    # ---------- SLOTS: the cutters themselves and the honesty lines ----------
    c = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, "FOUR SLOTS", B.display(100), white, -2.0)
    ctext(d, W / 2, 168, "Draw the blade through a slot, one after another", B.text(42, bold=True), white)
    paste_center(c, fit(crop_frac(source("base"), SLOTS_CROP), W - 240, 900), W / 2, 760)
    # Honesty lines, ON THE IMAGE. Do NOT remove: the run of slots is the whole product, and the
    # supplier's own text adds metals and slot functions that its spec field does not show.
    ctext(d, W / 2, 1300, "A hand-held sharpener with four sharpening slots.",
          B.text(42, bold=True), B.col("ink", V))
    ctext(d, W / 2, 1370, "Not an electric sharpener, and no slot is labelled fine or coarse here.",
          B.text(36), B.col("ink_soft", V))
    c.save(OUT_DIR / "knife_sharpener_slots.png")

    print(B.describe(V).splitlines()[0])
    for name in ("knife_sharpener_hero.png", "knife_sharpener_value.png", "knife_sharpener_slots.png"):
        p = OUT_DIR / name
        print(f"  {name:30} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
