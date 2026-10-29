#!/usr/bin/env python3
"""compose_batch_2026_10_29_images.py - gallery for the cards approved 2026-10-29 (owner "Yes cards"):
the standing squirrel figurine (brass-squirrel-figurine) and the red hand grip trainer
(grip-strength-trainer-counter-red).

SOURCE FRAMES are the supplier's own photos (product.get image_urls, read 2026-10-29): studio shot on
white and four photos on a table, none with another seller's mark. The two frames with Chinese size
labels are left out. The figure is small in each frame, so each is cropped tight to the square, never padded.

    python compose_batch_2026_10_29_images.py
"""
import subprocess

from PIL import Image, ImageChops, ImageDraw

import brand as B
from compose_batch_2026_10_26_images import H, OUT_DIR, V, W, ctext, fit, square, value

CACHE = OUT_DIR / "_cache_2026_10_29"
CACHE.mkdir(exist_ok=True)
AE = "https://ae01.alicdn.com/kf/"
SQ = "3256811556623120"
SQ_URLS = [AE + f for f in ["S14d9401c423748eda95f1083ba212fc9V.jpg", "Sf4c0fc35906f41aab124f5fcf61b2d32s.jpg",
                            "S1705488f71104739b00b55f9262d8218T.jpg", "Sc0ed3a120def47778d5772989824d2679.jpg",
                            "S50c7f01ec7794d74a5e502c9badde0b0L.jpg", "S982a9c26050841f181cea4df78699effR.jpg"]]
# (frame, left, top, side) in the 800 px frame: a square tight around the figure
BOX = {0: (120, 150, 520), 1: (60, 150, 520), 2: (110, 150, 520), 3: (110, 150, 520), 5: (0, 0, 800)}


def src(i):
    path = CACHE / f"{SQ}_{i}.jpg"
    if not path.exists():
        subprocess.run(["curl", "-sS", "--retry", "2", "-A", "Mozilla/5.0", "-o", str(path), SQ_URLS[i]], check=True)
    return Image.open(path).convert("RGB")


def tight(i):
    im = src(i)
    k = im.width / 800
    x, y, s = (round(v * k) for v in BOX[i])
    return im.crop((x, y, x + s, y + s))


def squirrel():
    square(tight(5), "brass_squirrel_hero.png")
    square(tight(1), "brass_squirrel_branch.png")
    square(tight(2), "brass_squirrel_face.png")
    square(tight(3), "brass_squirrel_back.png")
    square(tight(0), "brass_squirrel_front.png")
    value(tight(1), "brass_squirrel_value.png", "A TINY SQUIRREL FIGURINE",
          "Metal squirrel with a branch", [
              ("4.3 x 4.5 CM", "about 1.7 x 1.8 in, length x height"),
              ("ABOUT 49 G", "the supplier's weight"),
              ("DESK SIZE", "a small piece for a shelf or desk"),
              ("1 FIGURINE", "one squirrel with its branch"),
          ], "In the pack: 1 squirrel figurine",
          note="Sizes are the supplier's measurements.")


GR = "3256813316471565"
GR_URLS = {6: "https://ae-pic-a1.aliexpress-media.com/kf/S5136ef5c190548a29717f8646285a7caA.jpg",
           3: "https://ae-pic-a1.aliexpress-media.com/kf/Sc4ae6782e2b34691b3903adf9716e0911.jpg"}


def grip_src(i):
    path = CACHE / f"{GR}_{i}.jpg"
    if not path.exists():
        subprocess.run(["curl", "-sS", "--retry", "3", "-A", "Mozilla/5.0", "-o", str(path), GR_URLS[i]], check=True)
    return Image.open(path).convert("RGB")


def grip_size(im, out):
    """The red option's own photo with the supplier's 16 x 13.4 cm size drawn on it (inches first)."""
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 250], fill=B.col("deep", V))
    white = B.rgba(B.col("on_dark", V), 255)
    ctext(d, W / 2, 30, "SIZE", B.display(96), white, -2.0)
    ctext(d, W / 2, 168, "Hand grip trainer, red", B.text(46, bold=True), white)
    panel = fit(im, 1000, 1000)
    x0, y0 = int((W - panel.width) / 2) - 90, 330
    c.paste(panel, (x0, y0))
    ink = B.col("deep", V)
    bx0, by0, bx1, by1 = ImageChops.difference(panel, Image.new("RGB", panel.size, "white")).point(
        lambda v: 255 if v > 40 else 0).getbbox()
    bx0, bx1, by0, by1 = x0 + bx0, x0 + bx1, y0 + by0, y0 + by1
    d.line([(bx0, by0 - 30), (bx1, by0 - 30)], fill=ink, width=5)
    ctext(d, (bx0 + bx1) / 2, by0 - 90, "5.28 in wide (13.4 cm)", B.text(40, bold=True), ink)
    xr = bx1 + 40
    d.line([(xr, by0), (xr, by1)], fill=ink, width=5)
    d.text((xr + 16, (by0 + by1) / 2 - 24), "6.3 in", font=B.text(40, bold=True), fill=ink)
    d.text((xr + 16, (by0 + by1) / 2 + 26), "(16 cm)", font=B.text(34), fill=ink)
    ctext(d, W / 2, H - 215, "Sizes are the supplier's measurements.", B.text(34), B.col("ink_soft", V))
    d.rectangle([0, H - 140, W, H], fill=B.col("deep", V))
    ctext(d, W / 2, H - 116, "In the pack: 1 hand grip trainer", B.text(44, bold=True), white)
    c.save(OUT_DIR / out)


def grip():
    red, lcd = grip_src(6), grip_src(3)
    k = red.width / 1000
    square(red, "grip_trainer_hero.png")
    square(lcd.crop((0, round(330 * k), round(670 * k), round(1000 * k))), "grip_trainer_counter.png")
    square(red.crop((round(90 * k), round(20 * k), round(660 * k), round(590 * k))), "grip_trainer_spring.png")
    grip_size(red, "grip_trainer_size.png")
    value(red, "grip_trainer_value.png", "A HAND GRIP TRAINER",
          "With a built-in press counter", [
              ("5 TO 165 KG", "adjustable resistance, the supplier's range"),
              ("COUNTS 0 TO 9999", "presses, with a reset button"),
              ("6.3 x 5.28 IN", "16 x 13.4 cm, the supplier's size"),
              ("ABOUT 395 G", "steel and TPR rubber, the supplier's spec"),
          ], "In the pack: 1 hand grip trainer",
          note="Sizes and weight are the supplier's figures.")


if __name__ == "__main__":
    squirrel()
    grip()
