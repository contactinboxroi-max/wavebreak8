#!/usr/bin/env python3
"""compose_pliers_images.py - gallery for the single fishing pliers listing, ON THE BRAND SYSTEM.

REWRITTEN 2026-09-19 to draw from brand.py. Same four frames, same claims, new system:

  * NAVY AND TEAL BANDS BECAME DEEP BANDS. White on the old teal was 3.79:1, which fails for
    small text. Deep is 12.01:1. The old file used teal as a text background in two frames.
  * IMPACT BECAME ANTON, which ships in the repo and renders identically on Windows and Linux.
    Impact does not exist on Linux, so the session hook mapped it to Liberation Sans and every
    title was a different width per machine.
  * GREEN BECAME THE BRAND `good` ROLE. It was already the same hex, just hardcoded, so this
    is about it being swappable with the palette rather than about the colour changing.

THE FRAMES, and the sourcing reasoning is unchanged because it was sound:
  _hero     the BLACK plier, single product on white, NO text
  _value    the four jobs it does, as labelled callouts
  _detail   the jaw end, zoomed from the SAME photo as the hero
  _colors   the three colourways, labelled as options

COLOUR: the listing pins BLACK, which is what the hero shows and what the store buys for its
kit. The other two colourways appear ONLY on the options frame, labelled as options rather
than as what ships. If the cart shows the black variant missing, STOP.

WHY THIS SUPPLIER, kept because it is a sourcing decision rather than a design one:
  3256809319525846  $4.10 VERIFIED, but its only clean frame is a 5-across COLOURWAY STRIP.
                    The black unit inside it is 132x323 px native, so a hero would be a
                    3x-plus upscale. Rejected.
  3256812556642215  chosen on the frames: THREE clean single-product studio shots on white.

    python compose_pliers_images.py
NO em dashes anywhere (project rule).
"""
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

import brand as B

OUT_DIR = Path(__file__).with_name("kit images")
OUT_DIR.mkdir(exist_ok=True)

W = H = B.SURFACES["ebay_image"][0]
V = B.ACTIVE

SRC = {
    "black": OUT_DIR / "_palt1_1.jpg",
    "red": OUT_DIR / "_palt1_2.jpg",
    "blue": OUT_DIR / "_palt1_0.jpg",
}
SRC_URLS = {
    SRC["black"]: "https://ae-pic-a1.aliexpress-media.com/kf/Sdd66d9a303744402b77f2fbb8f753bfbi.jpg",
    SRC["red"]: "https://ae-pic-a1.aliexpress-media.com/kf/S4be76bb9d6ca413499b7fcdb4a77358bF.jpg",
    SRC["blue"]: "https://ae-pic-a1.aliexpress-media.com/kf/S862f02c18e9c4b46ad42af81423991f30.jpg",
}


def ensure(path):
    if not path.exists():
        import requests
        print(f"fetching {path.name}")
        path.write_bytes(requests.get(SRC_URLS[path], timeout=30).content)


def load_clean(path):
    """Whiten the studio background, then trim to the product."""
    im = Image.open(path).convert("RGB").point(lambda v: 255 if v > 232 else v)
    box = ImageChops.difference(im, Image.new("RGB", im.size, "white")).convert("L") \
        .point(lambda v: 255 if v > 14 else 0).getbbox()
    return im.crop(box) if box else im


def fit(img, box_w, box_h):
    scale = min(box_w / img.width, box_h / img.height)
    im = img.resize((max(1, round(img.width * scale)), max(1, round(img.height * scale))),
                    Image.LANCZOS)
    if scale > 1.15:
        im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=110, threshold=3))
    return im


def paste_center(canvas, img, cx, cy):
    canvas.paste(img, (int(cx - img.width / 2), int(cy - img.height / 2)))


def ctext(d, cx, y, text, fnt, fill, tracking=0.0):
    B.draw_text(d, cx, y, text, fnt, fill, tracking, "center")


def check(d, x, y, s, colour):
    """A checkmark drawn with two lines. Arial ships no glyph for it, so drawing it is the
    only way it renders identically on both machines."""
    d.line([(x, y + s * 0.55), (x + s * 0.35, y + s * 0.9)], fill=colour,
           width=max(3, s // 8))
    d.line([(x + s * 0.35, y + s * 0.9), (x + s, y)], fill=colour, width=max(3, s // 8))


def band(img, top, bottom, role):
    """A full-width band in a brand role. Bands are deep or gold, NEVER teal."""
    ImageDraw.Draw(img).rectangle([0, top, W, bottom], fill=B.col(role, V))
    return img


def main():
    for p in SRC.values():
        ensure(p)
    black, red, blue = (load_clean(SRC["black"]), load_clean(SRC["red"]),
                        load_clean(SRC["blue"]))

    # ---------- HERO (search thumbnail): clean product, NO text ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    paste_center(c, fit(black, 1180, 1420), W / 2, H / 2 + 10)
    c.save(OUT_DIR / "pliers_hero.png")

    # ---------- VALUE ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    band(c, 0, 250, "deep")
    ctext(d, W / 2, 28, "FISHING PLIERS", B.display(100),
          B.rgba(B.col("on_dark", V), 255), -2.0)
    ctext(d, W / 2, 168, "one tool that does the four jobs your hands should not",
          B.text(42, bold=True), B.rgba(B.col("on_dark", V), 255))

    paste_center(c, fit(black, 620, 900), 430, 800)
    rows = [
        ("SPLIT RING TIP", "change trebles without your fingernails"),
        ("LINE CUTTER", "cut braid and mono at the jaw"),
        ("HOOK REMOVER", "back a hook out of a jaw"),
        ("STAINLESS STEEL", "rinse it after saltwater and it keeps going"),
    ]
    fx, fy = 810, 400
    for i, (title, use) in enumerate(rows):
        y = fy + i * 210
        check(d, fx, y, 54, B.col("gold", V))
        d.text((fx + 84, y - 16), title, font=B.display(46), fill=B.col("deep", V))
        d.text((fx + 84, y + 46), use, font=B.text(29), fill=B.col("ink_soft", V))

    band(c, H - 140, H, "deep")
    ctext(d, W / 2, H - 116, "CLIPS TO A VEST, BELT OR LANYARD LOOP",
          B.text(46, bold=True), B.rgba(B.col("on_dark", V), 255))
    c.save(OUT_DIR / "pliers_value.png")

    # ---------- DETAIL: the jaw end, zoomed from the same photo ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    ctext(d, W / 2, 44, "THE BUSINESS END", B.display(96), B.col("deep", V), -1.9)
    head = black.crop((0, 0, black.width, int(black.height * 0.42)))
    paste_center(c, fit(head, 1240, 900), W / 2, 780)
    ctext(d, W / 2, 1300, "Split ring tip, cutting jaw, hook remover",
          B.text(50, bold=True), B.col("ink", V))
    # The provenance line stays. It is a small honesty claim: this frame is a CROP of the same
    # photo, not a different product or a stock shot.
    ctext(d, W / 2, 1380, "Zoomed from the same photo as the first image.",
          B.text(38), B.col("ink_soft", V))
    c.save(OUT_DIR / "pliers_detail.png")

    # ---------- COLOUR OPTIONS ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    band(c, 0, 236, "deep")
    ctext(d, W / 2, 24, "COLOUR OPTIONS", B.display(90),
          B.rgba(B.col("on_dark", V), 255), -1.8)
    ctext(d, W / 2, 150, "Same tool in every colour. This listing ships BLACK.",
          B.text(38, bold=True), B.rgba(B.col("on_dark", V), 255))
    for i, (im, label) in enumerate([(black, "BLACK"), (red, "RED"), (blue, "BLUE")]):
        cx = 300 + i * 500
        paste_center(c, fit(im, 400, 700), cx, 800)
        # The shipped colourway is emphasised with the brand `good` role; the others are
        # muted. That distinction is the point of the frame and must survive any restyle.
        ctext(d, cx, 1210, label, B.text(52, bold=True),
              B.col("ink", V) if i == 0 else B.col("ink_soft", V))
        ctext(d, cx, 1282, "ships" if i == 0 else "also made", B.text(32),
              B.col("good", V) if i == 0 else B.col("ink_soft", V))
    ctext(d, W / 2, 1420, "The colour is the handle only. The tool is identical either way.",
          B.text(40), B.col("ink_soft", V))
    c.save(OUT_DIR / "pliers_colors.png")

    print(B.describe(V))
    print()
    for name in ("pliers_hero.png", "pliers_value.png", "pliers_detail.png",
                 "pliers_colors.png"):
        p = OUT_DIR / name
        print(f"  {name:26} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
