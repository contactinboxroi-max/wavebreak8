#!/usr/bin/env python3
"""compose_batch_2026_10_29_images.py - gallery for the cards approved 2026-10-29 (owner "Yes cards"):
the standing squirrel figurine (brass-squirrel-figurine).

SOURCE FRAMES are the supplier's own photos (product.get image_urls, read 2026-10-29): studio shot on
white and four photos on a table, none with another seller's mark. The two frames with Chinese size
labels are left out. The figure is small in each frame, so each is cropped tight to the square, never padded.

    python compose_batch_2026_10_29_images.py
"""
import subprocess

from PIL import Image

from compose_batch_2026_10_26_images import OUT_DIR, square, value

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


if __name__ == "__main__":
    squirrel()
