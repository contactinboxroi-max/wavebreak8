#!/usr/bin/env python3
"""compose_parrot_eggs_images.py - the gallery for card 901519b0 (owner "Yes 1", 2026-10-02):
5 artificial parrot eggs, AE 3256807353824588 option White.

SOURCE FRAMES are the supplier's own photos, read 2026-10-02. None carries a watermark or another
seller's branding. LEFT OUT on purpose: the two basket photos, which show 20 or more eggs and
would suggest a bigger pack than the 5 that ship.

NOT CLAIMED, though the supplier's title or the competitor does: "solid", a hatching or breeding
result, a fit for any named species beyond the supplier's own wording, a non-toxic rating. Size
is the supplier's spec (3.5 x 2.5 cm) and its own measured photo.

Reuses the 2026-09-30 batch's hero and value frames, so the look matches the store.

    python compose_parrot_eggs_images.py
"""
from PIL import Image

import compose_batch_2026_09_30_images as C

C.SOURCES.update({
    "eg_five_white": ("_eg_five_white.jpg", "S3bf2864eaeb64d88ad5e4edb616d80a87.jpg", None),
    "eg_five_dark": ("_eg_five_dark.jpg", "S6f73569c38694223afe08ffbcc2858b6R.jpg", None),
    "eg_size": ("_eg_size.jpg", "S4aa6c3e7a33148978d178aed29f8a4546.jpg", None),
    "eg_hand": ("_eg_hand.jpg", "S54b47523d1d144d08b672885c90d40d4k.jpg", None),
    "eg_one": ("_eg_one.jpg", "S1a4c4c93b7d14b6fbb60ce7634d87757x.jpg", None),
    "eg_five_ring": ("_eg_five_ring.jpg", "Sadcbc83561c144e4b6348eb32f85076bb.jpg", None),
})


def main():
    C.hero("eg_five_white", "parrot_eggs_hero.png")
    C.value("eg_five_dark", "parrot_eggs_value.png", "5 DUMMY EGGS",
            "Artificial parrot eggs, white", [
                ("5 EGGS", "white, artificial, not real eggs"),
                ("3.5 x 2.5 CM", "about 1.4 x 1 in, the supplier's measurement"),
                ("PLASTIC", "the supplier's material"),
                ("FOR THE NEST", "set them in a nest box or basket"),
            ], "In the pack: 5 artificial eggs",
            note="Not food. Not real or fertile eggs.")
    C.hero("eg_size", "parrot_eggs_size.png")
    C.hero("eg_hand", "parrot_eggs_hand.png")
    C.hero("eg_one", "parrot_eggs_one.png")
    C.hero("eg_five_ring", "parrot_eggs_ring.png")
    for p in sorted(C.OUT_DIR.glob("parrot_eggs_*.png")):
        print(f"  {p.name:26} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
