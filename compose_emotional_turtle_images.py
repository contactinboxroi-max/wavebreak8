#!/usr/bin/env python3
"""compose_emotional_turtle_images.py - gallery for the emotional support turtle (2026-09-29).

SOURCE FRAME is the supplier's own option photo for Style-3, the turtle (AliExpress
3256812809067402, U's Store), read 2026-09-29: the turtle on paper filling in a clear bag, beside
its printed encouragement card.

THREE FRAMES:
  _hero   the pack as it arrives: turtle, card, clear bag. No text of ours.
  _value  a crop of the turtle, beside four facts.
  _card   a crop of the card, with the honesty lines ON THE IMAGE: what is in the pack, that the
          turtle is resin, and the pack size.

NOT CLAIMED: glass, recycled, handmade or hand blown. The supplier's title says "Handmade Craft
Glass", its description says "high-quality glass", and the printed card reads "I used to be a
mason jar", but its material spec says Resin, and the photo-matched eBay seller (ropeiner
800604452910) also sells it as resin. No figurine size either: the supplier gives only the pack
size, 13 x 12 cm. No claim that it relieves stress or anxiety.

    python compose_emotional_turtle_images.py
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
    "pack": ("_turtle_pack.jpg", "https://ae01.alicdn.com/kf/S508aa95576a24162ae30508034bf652c4.jpg"),
}

# Crops of the one option photo (fractions of width and height).
TURTLE_CROP = (0.14, 0.39, 0.49, 0.83)
CARD_CROP = (0.43, 0.19, 0.88, 0.86)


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

    # ---------- HERO: the pack as it arrives, no text ----------
    c = Image.new("RGB", (W, H), (255, 255, 255))
    paste_center(c, fit(source("pack"), W - 120, H - 120), W / 2, H / 2)
    c.save(OUT_DIR / "turtle_hero.png")

    # ---------- VALUE: the turtle, and the facts ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, "A LITTLE TURTLE", B.display(96), white, -2.0)
    ctext(d, W / 2, 168, "With a card that says: slow down, you matter", B.text(42, bold=True), white)
    paste_center(c, fit(crop_frac(source("pack"), TURTLE_CROP), 700, 820), 420, 780)
    rows = [
        ("RESIN TURTLE", "a see-through green figurine"),
        ("PRINTED CARD", "an encouragement note to give"),
        ("GIFT READY", "clear bag and paper filling"),
        ("SMALL", "for a desk, shelf or nightstand"),
    ]
    fx, fy = 860, 430
    for i, (title, use) in enumerate(rows):
        y = fy + i * 200
        check(d, fx, y, 54, B.col("gold", V))
        d.text((fx + 84, y - 16), title, font=B.display(46), fill=B.col("deep", V))
        d.text((fx + 84, y + 46), use, font=B.text(27), fill=B.col("ink_soft", V))
    band(c, H - 140, H)
    ctext(d, W / 2, H - 116, "TURTLE   -   CARD   -   GIFT BAG", B.text(40, bold=True), white)
    c.save(OUT_DIR / "turtle_value.png")

    # ---------- CARD: the card, and the honesty lines ----------
    c = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, "THE CARD", B.display(100), white, -2.0)
    ctext(d, W / 2, 168, "A short note of encouragement, printed", B.text(42, bold=True), white)
    paste_center(c, fit(crop_frac(source("pack"), CARD_CROP), W - 360, 940), W / 2, 760)
    # Honesty lines, ON THE IMAGE. Do NOT remove: the supplier's title and the card's own verse
    # speak of glass and a mason jar, but its material spec says resin.
    ctext(d, W / 2, 1290, "In the pack: 1 resin turtle figurine and 1 card.",
          B.text(42, bold=True), B.col("ink", V))
    ctext(d, W / 2, 1360, "The turtle is resin. Pack about 13 x 12 cm (5.1 x 4.7 in).",
          B.text(36), B.col("ink_soft", V))
    c.save(OUT_DIR / "turtle_card.png")

    print(B.describe(V).splitlines()[0])
    for name in ("turtle_hero.png", "turtle_value.png", "turtle_card.png"):
        p = OUT_DIR / name
        print(f"  {name:30} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
