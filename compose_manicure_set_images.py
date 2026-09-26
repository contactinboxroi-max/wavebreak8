#!/usr/bin/env python3
"""compose_manicure_set_images.py - gallery for the 18 piece manicure set (2026-09-26).

SOURCE FRAMES are the supplier's own photos (AliExpress 1005007456970647, OURINER High-Quality
Store), read 2026-09-26: the 18-piece option's own photo, a close-up of the cuticle nippers, and
its pack-size chart.

THREE FRAMES:
  _hero   the 18-piece option's own photo: the open case with its 18 tools, on white. No text.
  _value  the nipper close-up beside the facts: 18 tools, stainless steel, green handles, a hinged
          case with elastic straps, the dark green case as shown.
  _count  the supplier's own pack-size chart (18, 12, 10 and 7 pieces) with the honesty lines ON
          THE IMAGE: this listing is the 18 piece set, and the smaller sets are different packs.

TWO SUPPLIER IMAGES ARE DELIBERATELY NOT USED:
  - gallery 1 carries the supplier's own brand mark ("OURINER") and a German flag, so it would put
    a brand and a country of origin in our gallery that the listing does not claim.
  - gallery 8 prints "217g" on the product, while the supplier's own spec field says gross weight
    0.114 kg. Two records disagree, so neither number is used and no weight is claimed.

NOT CLAIMED: a brand, Germany or German steel, sterilisation, professional or salon use, rust
proofing, and dishwashing.

    python compose_manicure_set_images.py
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
    "set18": ("_manicure_18pc.jpg", "https://ae01.alicdn.com/kf/Sa3623ef1e9bd4476a9a9daddd442efb2x.jpg"),
    "nipper": ("_manicure_nipper.jpg", "https://ae01.alicdn.com/kf/S03f70a40f33f42efbbfc0d5a919fb66eo.jpg"),
    "counts": ("_manicure_counts.jpg", "https://ae01.alicdn.com/kf/S7dcb041097bf42299bc28f713dfeb9e8d.jpg"),
}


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

    # ---------- HERO: the 18-piece option's own photo, no text ----------
    c = Image.new("RGB", (W, H), (255, 255, 255))
    paste_center(c, fit(source("set18"), W - 80, H - 80), W / 2, H / 2)
    c.save(OUT_DIR / "manicure_set_hero.png")

    # ---------- VALUE: the tools and the facts ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, "18 PIECE MANICURE SET", B.display(88), white, -2.0)
    ctext(d, W / 2, 168, "Clippers, nippers, scissors and files in one case", B.text(42, bold=True), white)
    paste_center(c, fit(source("nipper"), 780, 780), 430, 800)
    rows = [
        ("18 TOOLS", "the set in this listing"),
        ("STAINLESS STEEL", "green handled tools"),
        ("HINGED CASE", "elastic straps hold each tool"),
        ("GREEN CASE", "the colour shown in the photos"),
    ]
    fx, fy = 860, 430
    for i, (title, use) in enumerate(rows):
        y = fy + i * 200
        check(d, fx, y, 54, B.col("gold", V))
        d.text((fx + 84, y - 16), title, font=B.display(46), fill=B.col("deep", V))
        d.text((fx + 84, y + 46), use, font=B.text(27), fill=B.col("ink_soft", V))
    band(c, H - 140, H)
    ctext(d, W / 2, H - 116, "18 PIECES   -   STAINLESS STEEL   -   GREEN CASE", B.text(42, bold=True), white)
    c.save(OUT_DIR / "manicure_set_value.png")

    # ---------- COUNT: the supplier's own chart and the honesty lines ----------
    c = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, "WHICH SET IS THIS", B.display(96), white, -2.0)
    ctext(d, W / 2, 168, "The supplier's own pack sizes, side by side", B.text(44, bold=True), white)
    paste_center(c, fit(source("counts"), W - 160, 980), W / 2, 790)
    # Honesty lines, ON THE IMAGE. Do NOT remove: the supplier sells this case as a 7, 10, 12 and
    # 18 piece set, so the number of tools in THIS pack has to be unmistakable.
    ctext(d, W / 2, 1330, "This listing is the 18 piece set, top left in the chart.",
          B.text(42, bold=True), B.col("ink", V))
    ctext(d, W / 2, 1400, "The 7, 10 and 12 piece sets are different packs, not this one.",
          B.text(38), B.col("ink_soft", V))
    c.save(OUT_DIR / "manicure_set_count.png")

    print(B.describe(V).splitlines()[0])
    for name in ("manicure_set_hero.png", "manicure_set_value.png", "manicure_set_count.png"):
        p = OUT_DIR / name
        print(f"  {name:30} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
