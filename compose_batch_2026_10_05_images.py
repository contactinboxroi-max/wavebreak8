#!/usr/bin/env python3
"""compose_batch_2026_10_05_images.py - galleries for the cards approved 2026-10-05 (owner
"Yes 1 to 5"): funny face balaclava (401ac4e3), 3 in 1 steam hair brush (b5582461), toilet
flapper kit (bcf589f1), travel underwear bag (0c8a2aeb), solar dragon garden light (25811e77).

SOURCE FRAMES are each supplier's own photos of the OPTION WE BUY, read 2026-10-05:
  - balaclava: only the option 2 photo shows the toothless grin face; every gallery frame shows
    the moustache face or both, so its five photos are that one frame: whole, a close-up crop,
    and three cards built on it.

NOT CLAIMED, though a supplier title, a frame or the copied listing does: wool (the copied
listing says wool blend; the spec says polyester), windproof, waterproof, warm to any degree.

    python compose_batch_2026_10_05_images.py [balaclava]
"""
import sys

from PIL import Image

import compose_batch_2026_09_30_images as C

C.SOURCES.update({
    # balaclava, option 2 (toothless grin), sku 12000060836292657
    "fb_opt": ("_fb_opt.jpg", "Sbfe0e444e1bf4bb686742d697cddf7cdB.jpg", None),
    "fb_face": ("_fb_face.jpg", "Sbfe0e444e1bf4bb686742d697cddf7cdB.jpg", (190, 230, 850, 890)),
})


def balaclava():
    C.hero("fb_opt", "funny_balaclava_hero.png")
    C.hero("fb_face", "funny_balaclava_face.png")
    C.value("fb_opt", "funny_balaclava_value.png", "FUNNY FACE BALACLAVA",
            "Full face cover, toothless grin print", [
                ("FULL FACE", "head, face and neck"),
                ("GRIN PRINT", "the face shown"),
                ("EYE PANEL", "a light fabric panel"),
                ("POLYESTER", "the supplier's material"),
            ], "In the pack: 1 balaclava")
    C.value("fb_face", "funny_balaclava_size.png", "ONE SIZE",
            "Fits most adults, stretchy", [
                ("ADULT SIZE", "one size, unisex"),
                ("STRETCHY", "pulls over the head"),
                ("NECK COVER", "the print runs down it"),
            ], "One size fits most adults")
    C.value("fb_opt", "funny_balaclava_pack.png", "IN THE PACK",
            "Exactly what arrives", [
                ("1 x BALACLAVA", "the grin face shown"),
                ("NO GOGGLES", "the mask only"),
                ("PRINTED FABRIC", "colours vary a little"),
            ], "1 balaclava, grin face")


JOBS = {"balaclava": (balaclava, "funny_balaclava")}


def main():
    want = sys.argv[1:] or list(JOBS)
    for name in want:
        fn, prefix = JOBS[name]
        fn()
        for p in sorted(C.OUT_DIR.glob(prefix + "*.png")):
            print(f"  {p.name:40} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
