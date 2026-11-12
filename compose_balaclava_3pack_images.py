#!/usr/bin/env python3
"""compose_balaclava_3pack_images.py - gallery for the funny face balaclava 3 pack (owner "Pack only", 2026-11-09).

SOURCE FRAMES are the supplier's own option photos (item 3256813129266143, product.get, read 2026-11-09), one per
face, each on plain white with no mark: toothless grin sku 12000060836292657, moustache 12000060836292656,
cigarette 12000061066096355. The pack ships one of each, so every picture shows all three or names the one shown.

    python compose_balaclava_3pack_images.py
"""
from PIL import Image, ImageChops

from compose_batch_2026_10_26_images import H, W, fit, square, value
from compose_batch_2026_11_06_images import src

FACES = [("Se2de973fff2c48cbb36a079b38f7e213D", "grin"), ("S8e92e357392347629227c496f590e3d3f", "moustache"),
         ("S5e975b4d00fd4d7b83f2a9929831f187f", "cigarette")]


def trio():
    """The three masks as a triangle on white, each half the picture wide. `darker` keeps one photo's white
    margin from covering its neighbour."""
    c = Image.new("RGB", (W, H), (255, 255, 255))
    s = W // 2 + 40
    for (name, _), (x, y) in zip(FACES, [(0, H - s), ((W - s) // 2, 0), (W - s, H - s)]):
        im = fit(src(name), s, s)
        c.paste(ImageChops.darker(c.crop((x, y, x + im.width, y + im.height)), im), (x, y))
    return c


def main():
    three = trio()
    square(three, "balaclava_3pack_hero.png")
    value(three, "balaclava_3pack_value.png", "FUNNY FACE BALACLAVAS", "3 pack: three faces, one of each", [
        ("3 FACES", "grin, moustache, cigarette print"),
        ("FULL FACE", "head, face and neck"),
        ("EYE OPENING", "one wide opening"),
        ("POLYESTER", "one size, fits most adults"),
    ], "In the pack: 3 balaclavas")
    for name, face in FACES:
        square(src(name), f"balaclava_3pack_{face}.png")
    value(three, "balaclava_3pack_pack.png", "IN THE PACK", "Exactly what arrives", [
        ("3 x BALACLAVA", "one of each face shown"),
        ("NO GOGGLES", "the masks only"),
        ("PRINTED FABRIC", "colors vary a little"),
    ], "3 balaclavas, one of each face")


def lifestyle():
    """CANDIDATES, not in any gallery yet (owner to choose, 2026-11-10): the masks worn on a ski slope, cut from our
    own supplier's pictures (same item 3256813129266143) clear of the supplier's headline text and inset circles, so
    nothing is added and nothing is painted over. The supplier's pictures look computer-made; they are its
    advertising for the item. Each crop is 430 to 650 pixels wide before it is enlarged, so it is softer than the
    studio photos."""
    for name, box, out in [
        ("S634968aa94e043b694e87d1ef76857466", (0, 320, 650, 970), "balaclava_life_grin_ski.png"),          # D5
        ("S4a28f87d3cd14c6a852639df3299e7b5O", (560, 290, 1000, 730), "balaclava_life_grin_thumbs.png"),    # G2
        ("S8838bf652ca943ff9b064bd2029af6bbH", (440, 270, 1000, 830), "balaclava_life_moustache_ski.png"),  # D10
    ]:
        square(src(name).crop(box), out)


if __name__ == "__main__":
    main()
    lifestyle()
