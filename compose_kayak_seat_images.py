#!/usr/bin/env python3
"""compose_kayak_seat_images.py - gallery for the kayak seat listing.

THE FIRST LISTING BUILT FROM A MEASURED LANE rather than from a kit idea: the lane was
screened (lane_screen.py), priced (sold_scout.py on the SOLD median) and sourced
(supplier_search.py + a PDP read), and it is a SINGLE PRODUCT, not a bundle, because six
for six the single-product lane outsold the bundle lane beside it.

FOUR FRAMES, and only TWO supplier photos are used, both WHOLE:
  _seat_5.jpg  clean product shot, green colorway, single seat on white   -> hero
  _seat_4.jpg  the seat with its storage bag on white                     -> contents
The other four frames are NOT used, and the reason is recorded rather than implied:
  _seat_0, _seat_3  busy scenes (0 to 34 percent studio white); _seat_3 carries a small
                    yellow/red mark at 64x32 resolution that is very likely a logo.
  _seat_1, _seat_2  lifestyle scenes whose content could not be verified. A wrong or
                    branded lifestyle frame is a not-as-described risk, and this listing
                    is otherwise one clean studio photo.
Every frame was classified by colour content before use; see the build notes in
product data/kits/kayak_seat.json. The GREEN reading (green panel, black surround) holds
in both used frames, and the shipped variant is pinned to Green at cart time.

THE HERO CARRIES NO TEXT, deliberately. The 2026-09-16 rule: added text and borders on
the PRIMARY image are against eBay's own picture standards, and the store's
best-clicking listing is a raw product shot filling the frame. Secondary frames carry
the captions.

    python compose_kayak_seat_images.py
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


def font(name, size):
    return ImageFont.truetype(f"C:/Windows/Fonts/{name}", size)


def load_clean(path):
    """Whiten the studio background, then trim to the product.

    The supplier frames are not pure white (230-245 range metering), and pasting one
    unchanged leaves a grey rectangle on our white canvas. Trimming first means the
    product can be scaled to fill the frame instead of floating in the supplier's own
    margins.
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


def ctext(d, cx, y, text, fnt, fill):
    w = d.textbbox((0, 0), text, font=fnt)[2]
    d.text((cx - w / 2, y), text, font=fnt, fill=fill)


def check(d, x, y, s, color=GREEN):
    # Arial ships no checkmark glyph, so draw it with two lines (same trick as the fishing kit).
    d.line([(x, y + s * 0.55), (x + s * 0.35, y + s * 0.9)], fill=color, width=max(3, s // 8))
    d.line([(x + s * 0.35, y + s * 0.9), (x + s, y)], fill=color, width=max(3, s // 8))


def main():
    ensure(SRC_MAIN)
    ensure(SRC_PAIR)
    main_im = load_clean(SRC_MAIN)
    # The pair frame carries a faint non-product strip along its bottom edge (near-white,
    # but not white: it survives the whitening pass and would read as a grey line at the
    # bottom of our panel). It sits BELOW the storage bag, so cutting 3 percent off the
    # bottom removes it without touching the product.
    pair_im = load_clean(SRC_PAIR)
    pair_im = pair_im.crop((0, 0, pair_im.width, int(pair_im.height * 0.97)))

    # ---------- HERO (search thumbnail): clean product, NO text ----------
    c = Image.new("RGB", (W, H), "white")
    product = fit(main_im, 1460, 1460)
    paste_center(c, product, W / 2, H / 2 + 20)
    c.save(OUT_DIR / "kayak_seat_hero.png")

    # ---------- VALUE (infographic) ----------
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 250], fill=NAVY)
    ctext(d, W / 2, 30, "KAYAK SEAT", font("impact.ttf", 108), "white")
    ctext(d, W / 2, 168, "Adjustable backrest  +  storage bag included",
          font("arialbd.ttf", 46), "white")

    photo = fit(main_im, 700, 760)
    paste_center(c, photo, 430, 780)

    rows = [
        ("ADJUSTABLE BACKREST", "sit upright to paddle, lean back to rest"),
        ("NON-SLIP BASE", "grips the hull when you shift your weight"),
        ("STORAGE BAG INCLUDED", "phone, keys and a snack off the deck"),
        ("STRAP-ON MOUNT", "kayak, canoe, paddle board or rowboat"),
    ]
    fx, fy = 830, 380
    for i, (t, use) in enumerate(rows):
        y = fy + i * 210
        check(d, fx, y, 54)
        d.text((fx + 84, y - 16), t, font=font("impact.ttf", 46), fill=NAVY)
        d.text((fx + 84, y + 46), use, font=font("arial.ttf", 29), fill=GREY)

    d.rectangle([0, H - 140, W, H], fill=TEAL)
    ctext(d, W / 2, H - 116, "KAYAK   -   CANOE   -   PADDLE BOARD   -   ROWBOAT",
          font("arialbd.ttf", 44), "white")
    c.save(OUT_DIR / "kayak_seat_value.png")

    # ---------- CONTENTS (seat + storage bag) ----------
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    ctext(d, W / 2, 46, "WHAT SHIPS", font("impact.ttf", 100), NAVY)
    photo = fit(pair_im, 1420, 1060)
    paste_center(c, photo, W / 2, 760)
    ctext(d, W / 2, 1300, "One kayak seat (Green)  +  one storage bag",
          font("arialbd.ttf", 52), INK)
    # Honesty line, ON THE IMAGE: the lane's top comp is a 2-pack and a buyer comparing
    # thumbnails has to be able to see that we are not one.
    ctext(d, W / 2, 1380, "This listing is ONE seat. Not a two-pack.",
          font("arial.ttf", 40), GREY)
    c.save(OUT_DIR / "kayak_seat_contents.png")

    # ---------- FIT ----------
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 236], fill=TEAL)
    ctext(d, W / 2, 24, "STRAPS ON. NO FRAME NEEDED.", font("impact.ttf", 88), "white")
    ctext(d, W / 2, 150, "attaches with adjustable straps to the deck you already have",
          font("arialbd.ttf", 38), "white")
    photo = fit(main_im, 980, 820)
    paste_center(c, photo, W / 2, 800)
    words = ["KAYAK", "CANOE", "PADDLE BOARD", "ROWBOAT"]
    for i, wd in enumerate(words):
        bx = 130 + i * 345
        d.rectangle([bx, 1290, bx + 300, 1392], fill=(241, 245, 249), outline=TEAL, width=4)
        ctext(d, bx + 150, 1312, wd, font("arialbd.ttf", 34), NAVY)
    ctext(d, W / 2, 1450, "Non-slip base  -  adjustable backrest  -  storage bag",
          font("arial.ttf", 38), GREY)
    c.save(OUT_DIR / "kayak_seat_fit.png")

    for name in ("kayak_seat_hero.png", "kayak_seat_value.png",
                 "kayak_seat_contents.png", "kayak_seat_fit.png"):
        p = OUT_DIR / name
        print(f"{name:28} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
