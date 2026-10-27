#!/usr/bin/env python3
"""compose_batch_2026_10_27_images.py - gallery for the card approved 2026-10-27 (owner "Publish honest"):
the copper tone magnetic cuff bracelet, card for copper-magnet-bracelet-hammered.

SOURCE FRAMES are the supplier's own photos (product.get image_urls, read 2026-10-27): the option's own
studio shot and three real photos on a table, none with another seller's mark. The two frames that show a
gift box or a velvet bag are left out: they belong to the dearer options, and ours ships in a plain bag.
Layout helpers come from the 2026-10-26 batch.

    python compose_batch_2026_10_27_images.py
"""
import subprocess

from PIL import Image

from compose_batch_2026_10_26_images import OUT_DIR, square, value

CACHE = OUT_DIR / "_cache_2026_10_27"
CACHE.mkdir(exist_ok=True)
AE = "https://ae01.alicdn.com/kf/"
CUFF = "3256810599003903"
CUFF_URLS = [AE + f for f in ["S367a819d9daa4787b1b84db3c4d4f237A.jpg", "S75b29fbeaa194ad99cf177db6c858630a.jpg",
                              "S9fcbe00b90c84e8ba8f7c91b93b4eca9q.jpg", "Sf2c7cdd45bb74b63b1243cd32db627784.jpg"]]


def src(i):
    path = CACHE / f"{CUFF}_{i}.jpg"
    if not path.exists():
        subprocess.run(["curl", "-sS", "--retry", "2", "-A", "Mozilla/5.0", "-o", str(path), CUFF_URLS[i]], check=True)
    return Image.open(path).convert("RGB")


def cuff():
    square(src(0), "copper_cuff_hero.png")
    square(src(1), "copper_cuff_glass.png")
    square(src(2), "copper_cuff_magnets.png")
    square(src(3), "copper_cuff_front.png")
    value(src(0), "copper_cuff_value.png", "SIX MAGNETS, HAMMERED",
          "Copper tone cuff bracelet", [
              ("6 MAGNETS", "3 on the inside of each end"),
              ("ZINC ALLOY", "copper colour finish, not solid copper"),
              ("68 TO 72 MM ACROSS", "about 2.7 to 2.8 in, the supplier's size"),
              ("OPEN CUFF", "the supplier says the opening adjusts"),
          ], "In the pack: 1 cuff bracelet, no gift box",
          note="The glass, bowl and wood in the photos are not included.")


if __name__ == "__main__":
    cuff()
