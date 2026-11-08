#!/usr/bin/env python3
"""compose_batch_2026_11_08_images.py - gallery for the card approved 2026-11-08: the 20mm stainless
steel jubilee watch band (0c6c227d, owner "Band only").

SOURCE FRAMES are the supplier's own photos (item 3256813332913018, product.get, read 2026-11-08).
Every one carries the supplier's QING watermark: a logo in the top left corner and a faint store
line about 70% down. Each frame is CROPPED clear of both (x from 200, y to 690 of 1000), never
painted over. Left out: the frames with a watch on the band (the watch does not ship and its dial
could carry a brand), the frames showing 3 to 6 bands (a count we do not ship), and the size frame,
whose arrows a crop would cut.

    python compose_batch_2026_11_08_images.py
"""
from compose_batch_2026_11_06_images import src
from compose_batch_2026_10_26_images import square, value

CLEAR = (200, 0, 890, 690)   # clear of the logo (x < 140, y < 165) and the store line (y > 695)


def band():
    hero = src("S5f60fe21932c43398e8637d3494792b3Y").crop(CLEAR)
    square(hero, "jubilee_band_20mm_hero.png")
    value(hero, "jubilee_band_20mm_value.png", "20MM JUBILEE BAND", "Stainless steel watch band, silver", [
        ("20 MM WIDE", "for a watch with 20 mm lug width"),
        ("ABOUT 7.2 IN LONG", "184 mm, the supplier's figure"),
        ("FOLDING CLASP", "the supplier's spec"),
        ("STAINLESS STEEL", "the supplier's spec"),
    ], "In the pack: 1 watch band", note="Watch not included. Spring bars are not promised.")
    square(src("S90e040631f584402850ebf03d7785f60y").crop(CLEAR), "jubilee_band_20mm_dark.png")
    square(src("S9dc30eb85ac74dc2a6da8613a83819a8g").crop(CLEAR), "jubilee_band_20mm_angle.png")
    square(src("Sb087a2f7742b4b2a86f893b25fc9a61au").crop(CLEAR), "jubilee_band_20mm_clasp_open.png")
    square(src("S5354f9feec694ee9bb890dd3399c4223N").crop(CLEAR), "jubilee_band_20mm_clasp.png")


if __name__ == "__main__":
    band()
