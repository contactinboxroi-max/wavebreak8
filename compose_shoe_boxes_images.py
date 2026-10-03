#!/usr/bin/env python3
"""compose_shoe_boxes_images.py - the gallery for card 6e326999 (owner "Yes 2", 2026-10-03): 12 clear
stackable shoe boxes with a front door, black frame, AE 3256812692853949 option United States, Black.

SOURCE FRAMES are the supplier's own, read 2026-10-03:
  - the plain 12 box stack (gallery 2). Its top right corner held a small inset of a WHITE version,
    which does not ship; it sat on plain white and is painted white, as is a faint blur above the
    boxes, and the near-white patches of its background are lifted to white. The boxes are untouched.
  - the room photo (gallery 1), cropped to the woman and the two left columns: the right column
    holds sneakers whose logos could not be ruled out.
  - the closet photo (description 3), cropped to the hanging clothes and 8 boxes; the handbag with
    its emblem is left out.
  - the folded boxes on the floor (description 2).
LEFT OUT on purpose: the size picture and the dust comparison (a faint "Kuject" is printed on the
rendered door), the comparison picture naming Kuject, the option photo and the sneaker stack
(Nike, Jordan, Converse and other branded shoes), and the copied "Reli." banner.

NOT CLAIMED, though the supplier or the competitor does: dust-proof, pet hair proof, breathable,
durable, X-Large, any shoe brand. The size and fit are the supplier's: its size picture (13.2 x
10.1 x 6.42 in) and its description (up to US men's 11, women's 12).

    python compose_shoe_boxes_images.py
"""
from PIL import Image, ImageDraw

import compose_batch_2026_09_30_images as C

C.SOURCES.update({
    "sb_stack": ("_sb_stack.jpg", "Sf9f331023f9e4977a64dfc907576fd978.jpg", None),
    "sb_stack_clean": ("_sb_stack_clean.png", None, None),  # written by stack() below, never fetched
    "sb_room": ("_sb_room.jpg", "S60f5a0d9544444cd8ff4f7e40db3aa7fR.jpg", (0, 120, 528, 800)),
    "sb_closet": ("_sb_closet.jpg", "S3ec71eb0730540a7b8ae19a35704ded3G.jpg", (560, 0, 1500, 1500)),
    "sb_flat": ("_sb_flat.jpg", "S4e217858183b48df88a2ac956a3f210eP.jpg", None),
})


def stack():
    """The plain stack with the white version's inset (top right) and a faint blur above the boxes
    (top strip) painted out, both on plain white."""
    im = C.source("sb_stack")
    d = ImageDraw.Draw(im)
    d.rectangle([525, 0, im.width, 275], fill=(255, 255, 255))
    d.rectangle([0, 0, im.width, 110], fill=(255, 255, 255))
    # The render sits on patches of near-white; lift only those to white so the field is even.
    im = im.point(lambda v: 255 if v >= 232 else v)
    im.save(C.OUT_DIR / "_sb_stack_clean.png")


def main():
    stack()
    C.hero("sb_stack_clean", "shoe_boxes_hero.png")
    C.value("sb_stack_clean", "shoe_boxes_value.png", "12 SHOE BOXES",
            "Clear front door, black frame", [
                ("13.2 x 10.1 x 6.42 IN", "each box, the supplier's size"),
                ("UP TO MEN'S 11", "and women's 12, the supplier's fit"),
                ("FRONT DOOR", "clear, opens at the front"),
                ("STACKABLE", "build the wall in any shape"),
            ], "In the pack: 12 shoe boxes",
            note="Measure your shoes before you buy.")
    C.hero("sb_room", "shoe_boxes_room.png")
    C.hero("sb_closet", "shoe_boxes_closet.png")
    C.hero("sb_flat", "shoe_boxes_flat.png")
    for p in sorted(C.OUT_DIR.glob("shoe_boxes_*.png")):
        print(f"  {p.name:28} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
