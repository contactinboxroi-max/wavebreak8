#!/usr/bin/env python3
"""compose_batch_2026_10_26_images.py - galleries for the cards approved 2026-10-26 (owner "Yes cards"):
brass gentleman dog, angel wing figurine, LED rose dome, soulmate love knot necklace.

SOURCE FRAMES are each supplier's own photos (product.get image_urls, read 2026-10-26), none with
another seller's mark. Photos are cropped to the square, never padded. One value card per product with
the facts from the supplier's record and the honesty line ON the image.

    python compose_batch_2026_10_26_images.py [slug ...]
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

import brand as B

OUT_DIR = Path(__file__).with_name("kit images")
CACHE = OUT_DIR / "_cache_2026_10_26"
CACHE.mkdir(exist_ok=True)
W = H = B.SURFACES["ebay_image"][0]
V = B.ACTIVE


def src(pid, i, urls):
    path = CACHE / f"{pid}_{i}.jpg"
    if not path.exists():
        subprocess.run(["curl", "-sS", "--retry", "2", "-A", "Mozilla/5.0", "-o", str(path), urls[i]], check=True)
    return Image.open(path).convert("RGB")


def square(im, out):
    s = min(im.size)
    im = im.crop(((im.width - s) // 2, (im.height - s) // 2, (im.width + s) // 2, (im.height + s) // 2))
    im = im.resize((W, H), Image.LANCZOS)
    im.save(OUT_DIR / out)


def fit(img, bw, bh):
    scale = min(bw / img.width, bh / img.height)
    return img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)


def check(d, x, y, s, colour):
    d.line([(x, y + s * 0.55), (x + s * 0.35, y + s * 0.9)], fill=colour, width=max(3, s // 8))
    d.line([(x + s * 0.35, y + s * 0.9), (x + s, y)], fill=colour, width=max(3, s // 8))


def ctext(d, cx, y, s, fnt, fill, tracking=0.0):
    B.draw_text(d, cx, y, s, fnt, fill, tracking, "center")


def value(im, out, head, sub, rows, foot, note=None):
    white = B.rgba(B.col("on_dark", V), 255)
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 250], fill=B.col("deep", V))
    ctext(d, W / 2, 30, head, B.display(96), white, -2.0)
    ctext(d, W / 2, 168, sub, B.text(46, bold=True), white)
    panel = fit(im, 760, 760)
    c.paste(panel, (int(430 - panel.width / 2), int(790 - panel.height / 2)))
    fx, fy = 870, 470
    for i, (title, use) in enumerate(rows):
        y = fy + i * 190
        check(d, fx, y, 54, B.col("gold", V))
        d.text((fx + 84, y - 16), title, font=B.display(46), fill=B.col("deep", V))
        d.text((fx + 84, y + 46), use, font=B.text(29), fill=B.col("ink_soft", V))
    if note:
        ctext(d, W / 2, H - 215, note, B.text(34), B.col("ink_soft", V))
    d.rectangle([0, H - 140, W, H], fill=B.col("deep", V))
    ctext(d, W / 2, H - 116, foot, B.text(44, bold=True), white)
    c.save(OUT_DIR / out)


AE = "https://ae01.alicdn.com/kf/"
DOG = "3256813000085339"
DOG_URLS = [AE + f for f in ["Sb258135119de462db44e01b4a02d792en.jpg", "S1e3d1f8fe4f2473d9df7c0f51b245d86c.jpg",
                             "Sda5622c7326a43fea53e2d68febfbcebf.jpg", "Sa177dfdf3a6d4caba2efb188d7b889f6w.jpg",
                             "Sf6933d2e922d4c24afd82b09647dd4e0v.jpg"]]
ANGEL = "3256811655989759"
ANGEL_URLS = [AE + f for f in ["S8df597735aea4e529d382d9163e186dbQ.jpg", "S206b3a320b754c79b4f9022c4b0889d8T.jpg",
                               "S51af2d6a445b4aaea9cab63202898110U.jpg", "S220aa00f5a1245ebb362a210d64ea6aa8.jpg",
                               "S2183ffc47ae04b4e8a91f3d4f9c9ad4bM.jpg", "S1e94a64e5b5042719d2285c6cdd2b6dbc.jpg"]]


def dog():
    square(src(DOG, 0, DOG_URLS), "brass_dog_hero.png")
    square(src(DOG, 2, DOG_URLS), "brass_dog_angle.png")
    square(src(DOG, 1, DOG_URLS), "brass_dog_size.png")
    square(src(DOG, 3, DOG_URLS), "brass_dog_back.png")
    value(src(DOG, 4, DOG_URLS), "brass_dog_value.png", "A DOG IN A SUIT, IN BRASS",
          "Gentleman dog figurine", [
              ("1 BRASS FIGURINE", "dog in suit and bow tie, holding a cup"),
              ("4.5 CM TALL", "about 1.8 in, a mini desk piece"),
              ("1.5 CM WIDE", "about 0.6 in"),
              ("DESK OR SHELF", "stands on its own feet"),
          ], "In the pack: 1 brass dog figurine",
          note="Each piece is a little different in colour. Size is measured by hand.")


def angel():
    square(src(ANGEL, 0, ANGEL_URLS), "angel_wing_hero.png")
    square(src(ANGEL, 1, ANGEL_URLS), "angel_wing_room.png")
    square(src(ANGEL, 4, ANGEL_URLS), "angel_wing_back.png")
    square(src(ANGEL, 5, ANGEL_URLS), "angel_wing_size.png")
    value(src(ANGEL, 0, ANGEL_URLS), "angel_wing_value.png", "WINGS SPREAD, HEAD DOWN",
          "White resin angel figurine", [
              ("1 ANGEL FIGURINE", "seated, wings open wide"),
              ("RESIN", "white, with carved feathers"),
              ("SMALL PIECE", "for a shelf, desk or mantel"),
              ("A GIFT", "housewarming or birthday"),
          ], "In the pack: 1 angel wing statue",
          note="The vases, book and cloth in the photos are not included. Size is measured by hand.")


ROSE = "3256811431675561"
ROSE_OPT = "https://ae01.alicdn.com/kf/S0d3793f8ec4648419941e299f32ac07bc.jpg"


def rose():
    """The option we ship (the pink rose, black base, kissing couple), from its own option photo."""
    path = CACHE / "rose_opt.jpg"
    if not path.exists():
        subprocess.run(["curl", "-sS", "--retry", "2", "-A", "Mozilla/5.0", "-o", str(path), ROSE_OPT], check=True)
    im = Image.open(path).convert("RGB")
    square(im, "led_rose_hero.png")
    square(im.crop((680, 560, 1320, 1200)), "led_rose_bloom.png")
    square(im.crop((680, 1000, 1320, 1640)), "led_rose_couple.png")
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    white = B.rgba(B.col("on_dark", V), 255)
    d.rectangle([0, 0, W, 250], fill=B.col("deep", V))
    ctext(d, W / 2, 30, "SIZE AND POWER", B.display(96), white, -2.0)
    ctext(d, W / 2, 168, "Light up rose in a dome", B.text(46, bold=True), white)
    p = fit(im.crop((560, 400, 1360, 1700)), 640, 1000)
    c.paste(p, (120, 300))
    rows = [("ABOUT 20 CM TALL", "supplier size sheets say 20 to 21 cm"),
            ("ABOUT 9 CM ACROSS", "base about 9 to 11 cm, about 3.5 to 4.3 in"),
            ("BATTERIES NOT INCLUDED", "takes 3 AAA, switch on the base"),
            ("PINK ROSE, BLACK BASE", "with a kissing couple figure")]
    for i, (t, u) in enumerate(rows):
        y = 420 + i * 190
        check(d, 870, y, 54, B.col("gold", V))
        d.text((954, y - 16), t, font=B.display(46), fill=B.col("deep", V))
        d.text((954, y + 46), u, font=B.text(29), fill=B.col("ink_soft", V))
    d.rectangle([0, H - 140, W, H], fill=B.col("deep", V))
    ctext(d, W / 2, H - 116, "In the pack: 1 rose dome, no batteries", B.text(44, bold=True), white)
    c.save(OUT_DIR / "led_rose_size.png")
    value(im.crop((300, 300, 1620, 1620)), "led_rose_value.png", "A ROSE THAT LIGHTS UP",
          "Galaxy rose in a dome, pink", [
              ("1 ROSE DOME", "pink rose, gold stem, string lights"),
              ("KISSING COUPLE", "a small couple figure at the base"),
              ("BLACK BASE", "with an on and off switch"),
              ("A GIFT", "anniversary or birthday"),
          ], "In the pack: 1 rose dome, no batteries",
          note="Batteries (3 AAA) are not included. Other colours in the supplier photos do not ship.")


NECK_OPT = "https://ae01.alicdn.com/kf/S264936b6a4b54ed98ab92df61a4afad01.jpeg"


def neck():
    """The option we ship (silver plated love knot, white To My Daughter card, normal box), from its own photo."""
    path = CACHE / "neck_opt.jpg"
    if not path.exists():
        subprocess.run(["curl", "-sS", "--retry", "2", "-A", "Mozilla/5.0", "-o", str(path), NECK_OPT], check=True)
    im = Image.open(path).convert("RGB")
    square(im, "daughter_neck_hero.png")
    square(im.crop((150, 160, 660, 670)), "daughter_neck_card.png")
    square(im.crop((300, 330, 520, 550)), "daughter_neck_pendant.png")
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    white = B.rgba(B.col("on_dark", V), 255)
    d.rectangle([0, 0, W, 250], fill=B.col("deep", V))
    ctext(d, W / 2, 30, "WHAT IS IN THE BOX", B.display(96), white, -2.0)
    ctext(d, W / 2, 168, "Daughter love knot necklace", B.text(46, bold=True), white)
    p2 = fit(im.crop((140, 150, 670, 680)), 700, 700)
    c.paste(p2, (60, 420))
    rows = [("1 LOVE KNOT NECKLACE", "silver plated, with zircon stones"),
            ("1 MESSAGE CARD", "To My Daughter, Love Your Dad"),
            ("1 GIFT BOX", "white card, normal box"),
            ("NOT SHOWN HERE", "other cards and boxes in the supplier gallery")]
    for i, (t, u) in enumerate(rows):
        y = 420 + i * 190
        check(d, 870, y, 54, B.col("gold", V))
        d.text((954, y - 16), t, font=B.display(46), fill=B.col("deep", V))
        d.text((954, y + 46), u, font=B.text(29), fill=B.col("ink_soft", V))
    d.rectangle([0, H - 140, W, H], fill=B.col("deep", V))
    ctext(d, W / 2, H - 116, "In the pack: 1 necklace, 1 card, 1 box", B.text(44, bold=True), white)
    c.save(OUT_DIR / "daughter_neck_value.png")
    square(im.crop((60, 100, 740, 780)), "daughter_neck_hand.png")


if __name__ == "__main__":
    want = sys.argv[1:] or ["dog", "angel", "rose", "neck"]
    for w in want:
        globals()[w]()
    print(B.describe(V).splitlines()[0])
