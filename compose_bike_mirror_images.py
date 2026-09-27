#!/usr/bin/env python3
"""compose_bike_mirror_images.py - gallery for the bike handlebar mirror 2 pack (2026-09-27).

SOURCE FRAMES are the supplier's own photos (AliExpress 1005007393308549, YC Go Outdoor Cycling
Store), read 2026-09-27: the photo of the exact option sold ("2pcs": two mirrors, each with its
clamp, two rubber strips and a ring shim), the pair with the arms bent, and the supplier's six-step
fitting sheet.

THREE FRAMES:
  _hero   the option photo, the one that ships. No text of ours.
  _value  the pair with the arms bent, beside four facts.
  _fit    the fitting steps, with the honesty lines ON THE IMAGE: what is in the box, and that the
          buyer should check the clamp against their own handlebar.

NOT CLAIMED: a handlebar diameter (the supplier's gallery says 22 to 32 mm in one frame and 21 to
22 mm in another, and its spec gives none), wide angle, convex, HD, shatterproof, a material, and
any motorcycle fit.

    python compose_bike_mirror_images.py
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
    "option": ("_mirror_option.jpg", "https://ae01.alicdn.com/kf/S66403c2eaf0c49f1bcba8945f5b763cc1.jpg"),
    "pair": ("_mirror_pair.jpg", "https://ae01.alicdn.com/kf/S28b9153e3b8f493fad2ea6b91efdda2ax.jpg"),
    "steps": ("_mirror_steps.jpg", "https://ae01.alicdn.com/kf/Sb05c1a1d514d4703bb24e935ace74137k.jpg"),
}

# The steps frame carries the supplier's "Easy to Install, No Tools Required" banner on top;
# it is cropped off, because "no tools" is the supplier's claim, not ours.
STEPS_CROP = (0.0, 0.085, 1.0, 1.0)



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
    c.save(OUT_DIR / "bike_mirror_hero.png")

    # ---------- VALUE: the pair, and the facts ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, "2 BIKE MIRRORS", B.display(96), white, -2.0)
    ctext(d, W / 2, 168, "One for each side of the handlebar", B.text(46, bold=True), white)
    paste_center(c, fit(source("pair"), 760, 760), 430, 760)
    rows = [
        ("2 MIRRORS", "two of the same round mirror"),
        ("BENDABLE ARM", "bend it to where you can see"),
        ("MIRROR TURNS", "on the end of the arm"),
        ("CLAMP ON", "a thumb screw and rubber shims"),
    ]
    fx, fy = 860, 430
    for i, (title, use) in enumerate(rows):
        y = fy + i * 200
        check(d, fx, y, 54, B.col("gold", V))
        d.text((fx + 84, y - 16), title, font=B.display(46), fill=B.col("deep", V))
        d.text((fx + 84, y + 46), use, font=B.text(27), fill=B.col("ink_soft", V))
    band(c, H - 140, H)
    ctext(d, W / 2, H - 116, "2 PACK   -   BENDABLE ARM   -   CLAMP ON", B.text(40, bold=True), white)
    c.save(OUT_DIR / "bike_mirror_value.png")

    # ---------- FIT: the steps, and the honesty lines ----------
    c = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, "FITTING IT", B.display(100), white, -2.0)
    ctext(d, W / 2, 168, "Shim, clamp, tighten, bend to suit", B.text(42, bold=True), white)
    paste_center(c, fit(crop_frac(source("steps"), STEPS_CROP), W - 240, 900), W / 2, 740)
    # Honesty lines, ON THE IMAGE. Do NOT remove: the supplier gives two different handlebar
    # sizes in its own gallery, so the buyer is told what ships and asked to check their bar.
    ctext(d, W / 2, 1290, "In the box: 2 mirrors, 4 rubber strips, 2 ring shims.",
          B.text(42, bold=True), B.col("ink", V))
    ctext(d, W / 2, 1360, "Check the clamp against your handlebar before you ride.",
          B.text(36), B.col("ink_soft", V))
    c.save(OUT_DIR / "bike_mirror_fit.png")

    print(B.describe(V).splitlines()[0])
    for name in ("bike_mirror_hero.png", "bike_mirror_value.png", "bike_mirror_fit.png"):
        p = OUT_DIR / name
        print(f"  {name:30} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
