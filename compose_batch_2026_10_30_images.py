#!/usr/bin/env python3
"""compose_batch_2026_10_30_images.py - gallery for the card approved 2026-10-30 (owner "Yes 1"):
the blue zirconia halo jewelry set (blue-zirconia-halo-jewelry-set-3pc).

SOURCE FRAMES are the supplier's own photos (product.get image_urls, read 2026-10-30): one on white,
one on a table, two worn by a model and two in a black display box with drawn sparkles. The box
frames are left out (the box does not ship). None carries another seller's mark. Each frame is
1000 px square; the hero is cropped tight to the set, never padded.

    python compose_batch_2026_10_30_images.py
"""
import subprocess

from PIL import Image

from compose_batch_2026_10_26_images import OUT_DIR, square, value

CACHE = OUT_DIR / "_cache_2026_10_30"
CACHE.mkdir(exist_ok=True)
AE = "https://ae01.alicdn.com/kf/"
ZI = "3256812835098789"
ZI_URLS = [AE + f for f in ["Sc986bbcbe9a841f081370d621753592dO.jpg", "S4dd5756f5eb7472cb1838c325af6a71bw.jpg",
                            "Sd52157edad7e46a3b31bae3bead8a7f23.jpg", "S11eb093a31c14fcd941be3ebc143c8b5m.jpg",
                            "S78de9375b009433899576dea6449d426U.jpg", "S6da69473b2ee4118ba5d618b910b87d7C.jpg"]]
# (frame, left, top, side) in the 1000 px frame
BOX = {5: (0, 80, 920), 2: (0, 0, 1000), 1: (0, 0, 1000), 3: (0, 0, 1000), "earrings": (2, 20, 200, 400)}


def src(i):
    path = CACHE / f"{ZI}_{i}.jpg"
    if not path.exists():
        subprocess.run(["curl", "-sS", "--retry", "2", "-A", "Mozilla/5.0", "-o", str(path), ZI_URLS[i]], check=True)
    return Image.open(path).convert("RGB")


def tight(key):
    i, x, y, s = (key, *BOX[key]) if isinstance(key, int) else BOX[key]
    im = src(i)
    k = im.width / 1000
    x, y, s = (round(v * k) for v in (x, y, s))
    return im.crop((x, y, x + s, y + s))


def zirconia():
    square(tight(5), "zirconia_set_hero.png")
    value(tight(5), "zirconia_set_value.png", "A BLUE STONE SET", "Necklace, earrings and ring", [
        ("1 NECKLACE", "oval blue stone pendant on a chain"),
        ("2 EARRINGS", "a pair of two-tier drop earrings"),
        ("1 RING", "oval blue stone in a clear-stone halo"),
        ("CUBIC ZIRCONIA", "the supplier's stone material"),
    ], "In the pack: 1 necklace, 2 earrings, 1 ring",
        note="The supplier gives no ring size or chain length.")
    square(tight(2), "zirconia_set_table.png")
    square(tight("earrings"), "zirconia_set_earrings.png")
    square(tight(1), "zirconia_set_worn.png")
    square(tight(3), "zirconia_set_pendant.png")


if __name__ == "__main__":
    zirconia()
