#!/usr/bin/env python3
"""compose_mop_holder_images.py - gallery for the 6-pack mop and broom holder, WHITE (2026-09-25).

SOURCE FRAMES are the supplier's own photos (AliExpress 1005008059797629, Global Best Store), read
2026-09-25: the "6pcs-White" option photo and one wall-mounted lifestyle frame. Neither carries a
watermark or another seller's branding.

THREE FRAMES, every claim on them documented by the supplier's own record:
  _hero     the option's own photo: six white clips on clear adhesive pads. Cropped above the
            supplier's "6pcs" caption, no text of ours. Position 0.
  _value    what the buyer gets: 6 clips, self-adhesive pads (no drilling, the supplier's "punch
            free"), white, plastic. NO SIZE: the supplier's frames disagree with each other (a
            75 mm pad in its text, a 60 mm pad in its drawing; a 30 mm handle in its text, 40 mm
            in a frame), so no dimension is stated anywhere in this listing.
  _in_use   the supplier's frame of one white clip holding a mop pole, with the honesty lines ON
            THE IMAGE: mop and broom not included, smooth walls only.

NOT CLAIMED, though the supplier's frames do: a load rating (a frame hangs a water bottle), "no
marks" on removal, "waterproof".

--colors (owner 2026-09-30, the colour-option pilot, product data/products/mop-holder-6-colors.json)
adds the frames for ONE listing sold in white or grey, from the same supplier's photos, read
2026-09-30. Shared by both options: _colors_hero (both option photos side by side, no text of
ours), _colors_value (what is in the pack, either colour), _colors_in_use (the supplier's
bathroom frame with one grey and one white clip, cropped off its "2/4PCS" caption because the
pack is 6). The hero carries one word, OR, so two six-packs do not read as twelve. The grey option's own: _grey_hero, _grey_in_use (cropped off the supplier's heading).
Left out: the "waterproof" frame, the "thick and thin handles" frame (a fit claim), the water
bottle frame (a load claim).

    python compose_mop_holder_images.py            # the white listing's frames
    python compose_mop_holder_images.py --colors   # the white-or-grey listing's frames
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

import brand as B

OUT_DIR = Path(__file__).with_name("kit images")
OUT_DIR.mkdir(exist_ok=True)

W = H = B.SURFACES["ebay_image"][0]
V = B.ACTIVE

# (local cache name, supplier URL, crop box on the source)
SOURCES = {
    "hero": ("_mop_holder_6_white.jpg",
             "https://ae01.alicdn.com/kf/Sb2676ecd1fe7439b9a0adf101c44b7443.jpg", (0, 55, 800, 590)),
    "in_use": ("_mop_holder_wall.jpg",
               "https://ae01.alicdn.com/kf/S928e393358394f919ba782fa89052263g.jpg", (0, 0, 800, 800)),
    "grey": ("_mop_holder_6_grey.jpg",
             "https://ae01.alicdn.com/kf/Se76fc82dd2de4329973fd541c08a47740.jpg", (0, 55, 800, 590)),
    "both_in_use": ("_mop_holder_bath.jpg",
                    "https://ae01.alicdn.com/kf/S732672a490bc4426935e233ddbdc5d35L.jpg", (330, 0, 800, 800)),
    "grey_in_use": ("_mop_holder_grey_wall.jpg",
                    "https://ae01.alicdn.com/kf/S27bdfe86ecf04821a5f303d3f286185a9.jpg", (0, 200, 800, 800)),
}


def source(key):
    """The cropped source frame. Fetched with curl: the supplier CDN refuses python-requests."""
    name, url, box = SOURCES[key]
    path = OUT_DIR / name
    if not path.exists():
        subprocess.run(["curl", "-sS", "--retry", "2", "-o", str(path), url], check=True)
    try:
        return Image.open(path).convert("RGB").crop(box)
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
    hero = source("hero")
    grey = hero.getpixel((6, 6))

    # ---------- HERO: the option's own photo on its own grey, no text ----------
    c = Image.new("RGB", (W, H), grey)
    paste_center(c, fit(hero, W - 40, H - 40), W / 2, H / 2)
    c.save(OUT_DIR / "mop_holder_hero.png")

    # ---------- VALUE: what is in the pack ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, "MOP AND BROOM HOLDER", B.display(100), white, -2.0)
    ctext(d, W / 2, 168, "6 wall clips  -  white", B.text(46, bold=True), white)
    panel = Image.new("RGB", (760, 560), grey)
    paste_center(panel, fit(hero, 740, 540), 380, 280)
    paste_center(c, panel, 430, 760)
    rows = [
        ("6 CLIPS", "one handle in each"),
        ("SELF-ADHESIVE", "no drilling, peel and stick"),
        ("WHITE", "white clips, clear pads"),
        ("PLASTIC", "a roller grip holds the handle"),
    ]
    fx, fy = 870, 420
    for i, (title, use) in enumerate(rows):
        y = fy + i * 200
        check(d, fx, y, 54, B.col("gold", V))
        d.text((fx + 84, y - 16), title, font=B.display(46), fill=B.col("deep", V))
        d.text((fx + 84, y + 46), use, font=B.text(29), fill=B.col("ink_soft", V))
    band(c, H - 140, H)
    ctext(d, W / 2, H - 116, "KITCHEN   -   BATHROOM   -   LAUNDRY", B.text(44, bold=True), white)
    c.save(OUT_DIR / "mop_holder_value.png")

    # ---------- IN USE: one clip on a wall, with the honesty lines ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    ctext(d, W / 2, 46, "OFF THE FLOOR", B.display(100), B.col("deep", V), -2.0)
    paste_center(c, fit(source("in_use"), 1120, 1120), W / 2, 760)
    ctext(d, W / 2, 1360, "Hang a mop or broom by its handle", B.text(52, bold=True), B.col("ink", V))
    # Honesty lines, ON THE IMAGE. Do NOT remove: the photo shows a mop, and the pads need a
    # smooth surface (the supplier's own note).
    ctext(d, W / 2, 1440, "Mop and broom not included. Smooth walls only, not stucco or wallpaper.",
          B.text(36), B.col("ink_soft", V))
    c.save(OUT_DIR / "mop_holder_in_use.png")

    print(B.describe(V).splitlines()[0])
    for name in ("mop_holder_hero.png", "mop_holder_value.png", "mop_holder_in_use.png"):
        p = OUT_DIR / name
        print(f"  {name:30} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


def in_use_frame(img, title, name):
    """A wall frame with the honesty lines ON THE IMAGE, as the white listing's _in_use has."""
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    ctext(d, W / 2, 46, title, B.display(100), B.col("deep", V), -2.0)
    paste_center(c, fit(img, 1120, 1120), W / 2, 760)
    ctext(d, W / 2, 1360, "Hang a mop or broom by its handle", B.text(52, bold=True), B.col("ink", V))
    ctext(d, W / 2, 1440, "Mop and broom not included. Smooth walls only, not stucco or wallpaper.",
          B.text(36), B.col("ink_soft", V))
    c.save(OUT_DIR / name)


def colors():
    white = B.rgba(B.col("on_dark", V), 255)
    w_img, g_img = source("hero"), source("grey")
    bg_w, bg_g = w_img.getpixel((6, 6)), g_img.getpixel((6, 6))

    # ---------- GREY HERO: the grey option's own photo, no text ----------
    c = Image.new("RGB", (W, H), bg_g)
    paste_center(c, fit(g_img, W - 40, H - 40), W / 2, H / 2)
    c.save(OUT_DIR / "mop_grey_hero.png")

    # ---------- COLORS HERO: both option photos with an OR between them ----------
    # The one word of ours is there on purpose: two six-packs stacked with no divider read as
    # a pack of 12, and the pack is 6 of ONE colour.
    c = Image.new("RGB", (W, H), bg_w)
    d = ImageDraw.Draw(c)
    d.rectangle([0, H / 2, W, H], fill=bg_g)
    paste_center(c, fit(w_img, W - 80, H / 2 - 110), W / 2, H / 4 - 30)
    paste_center(c, fit(g_img, W - 80, H / 2 - 110), W / 2, 3 * H / 4 + 30)
    band(c, H / 2 - 60, H / 2 + 60)
    ctext(d, W / 2, H / 2 - 52, "OR", B.display(96), white, -1.0)
    c.save(OUT_DIR / "mop_colors_hero.png")

    # ---------- COLORS VALUE: what is in the pack ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, "MOP AND BROOM HOLDER", B.display(100), white, -2.0)
    ctext(d, W / 2, 168, "6 wall clips  -  white or grey", B.text(46, bold=True), white)
    for i, (img, bg) in enumerate(((w_img, bg_w), (g_img, bg_g))):
        panel = Image.new("RGB", (760, 360), bg)
        paste_center(panel, fit(img, 740, 340), 380, 180)
        paste_center(c, panel, 430, 560 + i * 400)
    rows = [
        ("6 CLIPS", "one handle in each"),
        ("SELF-ADHESIVE", "no drilling, peel and stick"),
        ("WHITE OR GREY", "pick one: 6 clips of that colour"),
        ("PLASTIC", "a roller grip holds the handle"),
    ]
    fx, fy = 870, 420
    for i, (title, use) in enumerate(rows):
        y = fy + i * 200
        check(d, fx, y, 54, B.col("gold", V))
        d.text((fx + 84, y - 16), title, font=B.display(46), fill=B.col("deep", V))
        d.text((fx + 84, y + 46), use, font=B.text(29), fill=B.col("ink_soft", V))
    band(c, H - 140, H)
    ctext(d, W / 2, H - 116, "KITCHEN   -   BATHROOM   -   LAUNDRY", B.text(44, bold=True), white)
    c.save(OUT_DIR / "mop_colors_value.png")

    in_use_frame(source("both_in_use"), "WHITE OR GREY", "mop_colors_in_use.png")
    in_use_frame(source("grey_in_use"), "OFF THE FLOOR", "mop_grey_in_use.png")
    for name in ("mop_colors_hero.png", "mop_colors_value.png", "mop_colors_in_use.png",
                 "mop_grey_hero.png", "mop_grey_in_use.png"):
        p = OUT_DIR / name
        print(f"  {name:30} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    colors() if "--colors" in sys.argv else main()
