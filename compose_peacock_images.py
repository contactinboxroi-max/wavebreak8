#!/usr/bin/env python3
"""compose_peacock_images.py - the gallery for card f69a0b9f (owner "Yes 1", 2026-10-02): the
metal peacock figurine, AE 3256811949280617 option A.

SOURCE FRAMES are the supplier's own 7 photos, read 2026-10-02. Every one carries the shop tag
"Nestly" in its top left corner, so every frame is cropped below it (top 60 px of 800).

NOT CLAIMED, though the supplier's title or the competitor does: brass (the spec says Metal),
handmade, vintage or antique age, a gift box. "Antique bronze color" names the finish's colour
only. Size and weight are the supplier's own measured photo (11.2 x 6.6 cm, 84 g).

Reuses the 2026-09-30 batch's hero and value frames, so the look matches the store.

    python compose_peacock_images.py
"""
from PIL import Image

import compose_batch_2026_09_30_images as C

C.SOURCES.update({
    "pc_bird": ("_pc_size.jpg", "S26bafe2ed6474e78a6b15f8ecbd6a866O.jpg", (60, 200, 690, 495)),
    "pc_size": ("_pc_size.jpg", "S26bafe2ed6474e78a6b15f8ecbd6a866O.jpg", (0, 60, 800, 800)),
    "pc_side": ("_pc_side.jpg", "Sc6d91b70759340d0bf9441f8682e1b9dT.jpg", (0, 60, 800, 800)),
    "pc_top": ("_pc_top.jpg", "Sa90ef55bcb62421790f82b7fc778302eC.jpg", (0, 60, 800, 800)),
    "pc_cloth": ("_pc_cloth.jpg", "Sb3f5a74d349a48a2909d5b48a240b4f5o.jpg", (0, 60, 800, 800)),
    "pc_feet": ("_pc_feet.jpg", "S7e447e9383924e1f84cf83b1a7ac3640U.jpg", (0, 60, 800, 800)),
})


def main():
    C.hero("pc_bird", "peacock_hero.png")
    C.value("pc_side", "peacock_value.png", "A SMALL METAL PEACOCK",
            "Antique bronze color figurine", [
                ("ABOUT 4.4 IN LONG", "11.2 x 6.6 cm, the supplier's measurement"),
                ("84 G", "about 3 oz"),
                ("METAL", "antique bronze color finish"),
                ("STANDS ON ITS BASE", "a desk, a shelf or a windowsill"),
            ], "In the pack: 1 peacock figurine",
            note="A decorative piece. Recommended for ages 14 and up.")
    C.hero("pc_size", "peacock_size.png")
    C.hero("pc_top", "peacock_top.png")
    C.hero("pc_cloth", "peacock_cloth.png")
    C.hero("pc_feet", "peacock_feet.png")
    for p in sorted(C.OUT_DIR.glob("peacock_*.png")):
        print(f"  {p.name:22} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
