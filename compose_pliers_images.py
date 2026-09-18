#!/usr/bin/env python3
"""compose_pliers_images.py - gallery for the single fishing pliers listing.

THE SECOND LISTING BUILT FROM A MEASURED LANE, and the first SINGLE PRODUCT sourced from a
supplier we did not already buy from. The lane (fishing pliers, 100% soldShare, 268 units in
90 days) is the one docs/strategy.md calls "specable without new sourcing", but the supplier
choice came down to IMAGE QUALITY rather than price:

  3256809319525846  $4.10 VERIFIED (the plier already inside fishing-tool-kit), but its only
                    clean frame is a 5-across COLOURWAY STRIP. The black unit inside it is
                    132x323 px native, so a hero would be a 3x-plus upscale. Rejected.
  3256812556642215  $3.44 CARD price (page read blocked, see the kit json), 2000 orders, and
                    THREE clean single-product studio frames on white. Chosen on the frames.

FOUR FRAMES, and three of them come from whole supplier photos with nothing but a background
whitening and a trim:
  _palt1_1.jpg  the BLACK plier, single product on white   -> hero (NO text, per the 09-16 rule)
  _palt1_1.jpg  same frame, upper portion zoomed           -> detail (the jaw end)
  _palt1_2.jpg  the RED colorway, single product on white  -> colour options frame
  _palt1_0.jpg  the BLUE colorway, single product on white -> colour options frame
The other two frames from this supplier are a lifestyle shot and a busy scene, both rejected.

COLOUR: the listing pins BLACK, which is what the hero shows and what the store already buys
for its kit. The other two colourways appear ONLY on the colour-options frame, labelled as
options rather than as what ships. If the cart shows the black variant missing, STOP.

    python compose_pliers_images.py
NO em dashes anywhere (project rule).
"""
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

OUT_DIR = Path(__file__).with_name("kit images")
OUT_DIR.mkdir(exist_ok=True)

W = H = 1600
TEAL = (13, 148, 136)
NAVY = (12, 74, 110)
INK = (17, 24, 39)
GREY = (107, 114, 128)
GREEN = (16, 185, 129)
YELLOW = (250, 204, 21)
RED = (220, 38, 38)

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


def font(name, size):
    return ImageFont.truetype(f"C:/Windows/Fonts/{name}", size)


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


def ctext(d, cx, y, text, fnt, fill):
    w = d.textbbox((0, 0), text, font=fnt)[2]
    d.text((cx - w / 2, y), text, font=fnt, fill=fill)


def check(d, x, y, s, color=GREEN):
    d.line([(x, y + s * 0.55), (x + s * 0.35, y + s * 0.9)], fill=color, width=max(3, s // 8))
    d.line([(x + s * 0.35, y + s * 0.9), (x + s, y)], fill=color, width=max(3, s // 8))


def main():
    for p in SRC.values():
        ensure(p)
    black, red, blue = (load_clean(SRC["black"]), load_clean(SRC["red"]), load_clean(SRC["blue"]))

    # ---------- HERO (search thumbnail): clean product, NO text ----------
    c = Image.new("RGB", (W, H), "white")
    paste_center(c, fit(black, 1180, 1420), W / 2, H / 2 + 10)
    c.save(OUT_DIR / "pliers_hero.png")

    # ---------- VALUE ----------
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 250], fill=NAVY)
    ctext(d, W / 2, 28, "FISHING PLIERS", font("impact.ttf", 104), "white")
    ctext(d, W / 2, 168, "one tool that does the four jobs your hands should not",
          font("arialbd.ttf", 42), "white")

    paste_center(c, fit(black, 620, 900), 430, 800)
    rows = [
        ("SPLIT RING TIP", "change trebles without your fingernails"),
        ("LINE CUTTER", "cut braid and mono at the jaw"),
        ("HOOK REMOVER", "back a hook out of a jaw"),
        ("STAINLESS STEEL", "rinse it after saltwater and it keeps going"),
    ]
    fx, fy = 810, 400
    for i, (t, use) in enumerate(rows):
        y = fy + i * 210
        check(d, fx, y, 54)
        d.text((fx + 84, y - 16), t, font=font("impact.ttf", 46), fill=NAVY)
        d.text((fx + 84, y + 46), use, font=font("arial.ttf", 29), fill=GREY)

    d.rectangle([0, H - 140, W, H], fill=TEAL)
    ctext(d, W / 2, H - 116, "CLIPS TO A VEST, BELT OR LANYARD LOOP",
          font("arialbd.ttf", 46), "white")
    c.save(OUT_DIR / "pliers_value.png")

    # ---------- DETAIL: the jaw end, zoomed from the same photo ----------
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    ctext(d, W / 2, 44, "THE BUSINESS END", font("impact.ttf", 96), NAVY)
    head = black.crop((0, 0, black.width, int(black.height * 0.42)))
    paste_center(c, fit(head, 1240, 900), W / 2, 780)
    ctext(d, W / 2, 1300, "Split ring tip, cutting jaw, hook remover",
          font("arialbd.ttf", 50), INK)
    ctext(d, W / 2, 1380, "Zoomed from the same photo as the first image.",
          font("arial.ttf", 38), GREY)
    c.save(OUT_DIR / "pliers_detail.png")

    # ---------- COLOUR OPTIONS ----------
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 236], fill=TEAL)
    ctext(d, W / 2, 24, "COLOUR OPTIONS", font("impact.ttf", 92), "white")
    ctext(d, W / 2, 150, "Same tool in every colour. This listing ships BLACK.",
          font("arialbd.ttf", 38), "white")
    for i, (im, label) in enumerate([(black, "BLACK"), (red, "RED"), (blue, "BLUE")]):
        cx = 300 + i * 500
        paste_center(c, fit(im, 400, 700), cx, 800)
        ctext(d, cx, 1210, label, font("arialbd.ttf", 52), INK if i == 0 else GREY)
        ctext(d, cx, 1282, "ships" if i == 0 else "also made", font("arial.ttf", 32),
              GREEN if i == 0 else GREY)
    ctext(d, W / 2, 1420, "The colour is the handle only. The tool is identical either way.",
          font("arial.ttf", 40), GREY)
    c.save(OUT_DIR / "pliers_colors.png")

    for name in ("pliers_hero.png", "pliers_value.png", "pliers_detail.png",
                 "pliers_colors.png"):
        p = OUT_DIR / name
        print(f"{name:26} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
