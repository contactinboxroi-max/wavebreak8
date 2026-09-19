#!/usr/bin/env python3
"""compose_kayak_seat_images.py - gallery for the kayak seat listing, ON THE BRAND SYSTEM.

REWRITTEN 2026-09-19 to draw from brand.py. What changed and why, because the old file was
not wrong so much as it was one of 26 independent taste calls:

  * TEAL BANDS BECAME DEEP BANDS. The old file put white text on TEAL in two frames. White on
    the sea glass teal #14B8A6 is 2.49:1, which FAILS every accessibility threshold there is.
    Deep #0F3D3A is 12.01:1. This is not a preference, it is arithmetic.
  * IMPACT BECAME ANTON. Impact does not exist on Linux, so the session hook maps it onto
    Liberation Sans and every title rendered a different width per machine. Anton ships in the
    repo and is loaded by path, so the two machines finally agree.
  * NAVY BECAME THE ACTIVE PALETTE. #0C4A6E is palette B. The store is palette C.
  * CHECKMARKS USE THE BRAND GOLD. They were a hardcoded (16, 185, 129) in the old file.
  * THE HERO IS UNCHANGED IN SUBSTANCE AND THAT IS CORRECT. It was already text-free, which is
    what brand.hero_clean() produces and what eBay's picture standards ask for. A frame that
    already complies does not need a new look, it needs to keep complying.

FOUR FRAMES, and the reasoning behind each survives the rewrite because it was sound:
  _hero       the product alone. Position 0.
  _value      what it is and what it does, as labelled callouts.
  _contents   what physically ships, INCLUDING the honesty line about it being ONE seat.
  _fit        what it attaches to.

THE HONESTY LINES ARE NOT DECORATION AND MUST SURVIVE ANY FUTURE EDIT. The lane's top comp is
a 2-pack at $44.99, so a buyer comparing thumbnails deserves to see that ours is one seat.
That line is on the image itself, not only in the description.

    python compose_kayak_seat_images.py
"""
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

import brand as B

OUT_DIR = Path(__file__).with_name("kit images")
OUT_DIR.mkdir(exist_ok=True)

W = H = B.SURFACES["ebay_image"][0]
V = B.ACTIVE

SRC_MAIN = OUT_DIR / "_seat_5.jpg"
SRC_PAIR = OUT_DIR / "_seat_4.jpg"

# The CDN urls these two frames came from, so a re-run works on a fresh clone where the raw
# frames are not committed. Fetched ONLY when the local file is missing.
SRC_URLS = {
    SRC_MAIN: "https://ae-pic-a1.aliexpress-media.com/kf/S03ed6e9d7c954d1ca319111871ab3b05a.jpg",
    SRC_PAIR: "https://ae-pic-a1.aliexpress-media.com/kf/S1761709639814d98b97f785dfd097b324.jpg",
}


def ensure(path):
    if not path.exists():
        import requests
        print(f"fetching {path.name}")
        path.write_bytes(requests.get(SRC_URLS[path], timeout=30).content)


def load_clean(path):
    """Whiten the studio background, then trim to the product.

    The supplier frames are not pure white (230-245 metering), and pasting one unchanged
    leaves a grey rectangle on our white canvas. Trimming first means the product can be
    scaled to fill the frame instead of floating in the supplier's own margins.
    """
    im = Image.open(path).convert("RGB").point(lambda v: 255 if v > 232 else v)
    box = ImageChops.difference(im, Image.new("RGB", im.size, "white")).convert("L") \
        .point(lambda v: 255 if v > 14 else 0).getbbox()
    return im.crop(box) if box else im


def fit(img, box_w, box_h):
    """Scale INTO the box, sharpened when it has to upscale (native frames are 1000px)."""
    scale = min(box_w / img.width, box_h / img.height)
    im = img.resize((max(1, round(img.width * scale)), max(1, round(img.height * scale))),
                    Image.LANCZOS)
    if scale > 1.15:
        im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=110, threshold=3))
    return im


def paste_center(canvas, img, cx, cy):
    canvas.paste(img, (int(cx - img.width / 2), int(cy - img.height / 2)))


def check(d, x, y, s, colour):
    """A checkmark drawn with two lines. Arial ships no glyph for it, so drawing it is the
    only way it renders identically on both machines."""
    d.line([(x, y + s * 0.55), (x + s * 0.35, y + s * 0.9)], fill=colour,
           width=max(3, s // 8))
    d.line([(x + s * 0.35, y + s * 0.9), (x + s, y)], fill=colour, width=max(3, s // 8))


def band(img, top, bottom, role):
    """A full-width band in a brand role. Bands are deep or gold, NEVER teal: white text on
    the brand teal is 2.49:1 and fails."""
    ImageDraw.Draw(img).rectangle([0, top, W, bottom], fill=B.col(role, V))
    return img


def ctext(d, cx, y, s, fnt, fill, tracking=0.0):
    B.draw_text(d, cx, y, s, fnt, fill, tracking, "center")


def main():
    ensure(SRC_MAIN)
    ensure(SRC_PAIR)
    main_im = load_clean(SRC_MAIN)
    # The pair frame carries a faint non-product strip along its bottom edge (near-white, but
    # not white: it survives the whitening pass and would read as a grey line at the bottom of
    # our panel). It sits BELOW the storage bag, so cutting 3 percent off the bottom removes
    # it without touching the product.
    pair_im = load_clean(SRC_PAIR)
    pair_im = pair_im.crop((0, 0, pair_im.width, int(pair_im.height * 0.97)))

    # ---------- HERO (search thumbnail): clean product, NO text ----------
    # Already compliant, so this is the same frame in the same style. Kept explicit rather
    # than skipped, so the whole gallery is produced by one script.
    c = Image.new("RGB", (W, H), B.col("surface", V))
    product = fit(main_im, 1460, 1460)
    paste_center(c, product, W / 2, H / 2 + 20)
    c.save(OUT_DIR / "kayak_seat_hero.png")

    # ---------- VALUE (infographic) ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    band(c, 0, 250, "deep")
    ctext(d, W / 2, 30, "KAYAK SEAT", B.display(104),
          B.rgba(B.col("on_dark", V), 255), -2.1)
    ctext(d, W / 2, 168, "Adjustable backrest  +  storage bag included",
          B.text(46, bold=True), B.rgba(B.col("on_dark", V), 255))

    photo = fit(main_im, 700, 760)
    paste_center(c, photo, 430, 780)

    rows = [
        ("ADJUSTABLE BACKREST", "sit upright to paddle, lean back to rest"),
        ("NON-SLIP BASE", "grips the hull when you shift your weight"),
        ("STORAGE BAG INCLUDED", "phone, keys and a snack off the deck"),
        ("STRAP-ON MOUNT", "kayak, canoe, paddle board or rowboat"),
    ]
    fx, fy = 830, 380
    for i, (title, use) in enumerate(rows):
        y = fy + i * 210
        check(d, fx, y, 54, B.col("gold", V))
        d.text((fx + 84, y - 16), title, font=B.display(46), fill=B.col("deep", V))
        d.text((fx + 84, y + 46), use, font=B.text(29), fill=B.col("ink_soft", V))

    band(c, H - 140, H, "deep")
    ctext(d, W / 2, H - 116, "KAYAK   -   CANOE   -   PADDLE BOARD   -   ROWBOAT",
          B.text(44, bold=True), B.rgba(B.col("on_dark", V), 255))
    c.save(OUT_DIR / "kayak_seat_value.png")

    # ---------- CONTENTS (seat + storage bag) ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    ctext(d, W / 2, 46, "WHAT SHIPS", B.display(100), B.col("deep", V), -2.0)
    photo = fit(pair_im, 1420, 1060)
    paste_center(c, photo, W / 2, 760)
    ctext(d, W / 2, 1300, "One kayak seat (Green)  +  one storage bag",
          B.text(52, bold=True), B.col("ink", V))
    # Honesty line, ON THE IMAGE: the lane's top comp is a 2-pack and a buyer comparing
    # thumbnails has to be able to see that we are not one. Do NOT remove this line.
    ctext(d, W / 2, 1380, "This listing is ONE seat. Not a two-pack.",
          B.text(40), B.col("ink_soft", V))
    c.save(OUT_DIR / "kayak_seat_contents.png")

    # ---------- FIT ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    band(c, 0, 236, "deep")
    ctext(d, W / 2, 24, "STRAPS ON. NO FRAME NEEDED.", B.display(86),
          B.rgba(B.col("on_dark", V), 255), -1.7)
    ctext(d, W / 2, 150, "attaches with adjustable straps to the deck you already have",
          B.text(38, bold=True), B.rgba(B.col("on_dark", V), 255))
    photo = fit(main_im, 980, 820)
    paste_center(c, photo, W / 2, 800)
    words = ["KAYAK", "CANOE", "PADDLE BOARD", "ROWBOAT"]
    for i, wd in enumerate(words):
        bx = 130 + i * 345
        d.rectangle([bx, 1290, bx + 300, 1392], fill=B.col("sky", V),
                    outline=B.col("deep", V), width=4)
        ctext(d, bx + 150, 1312, wd, B.text(34, bold=True), B.col("deep", V))
    ctext(d, W / 2, 1450, "Non-slip base  -  adjustable backrest  -  storage bag",
          B.text(38), B.col("ink_soft", V))
    c.save(OUT_DIR / "kayak_seat_fit.png")

    print(B.describe(V))
    print()
    for name in ("kayak_seat_hero.png", "kayak_seat_value.png",
                 "kayak_seat_contents.png", "kayak_seat_fit.png"):
        p = OUT_DIR / name
        print(f"  {name:28} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
