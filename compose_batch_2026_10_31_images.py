#!/usr/bin/env python3
"""compose_batch_2026_10_31_images.py - galleries for the cards approved 2026-10-31 (owner "Yes cards 1 and 2"):
car cup holder clip (style A, black) and the manual citrus juicer (silver).

SOURCE FRAMES are the supplier's own photos (product.get image_urls and sku_image, read 2026-10-31),
none with another seller's mark. The cup holder hero is the option's own photo (1pc style A), cropped
tight; the two-holder photo is cropped to style A only. Photos with the supplier's text claims are left out.

    python compose_batch_2026_10_31_images.py
"""
import subprocess

from PIL import Image

from compose_batch_2026_10_26_images import OUT_DIR, square, value

CACHE = OUT_DIR / "_cache_2026_10_31"
CACHE.mkdir(exist_ok=True)
AE = "https://ae01.alicdn.com/kf/"


def src(pid, name):
    path = CACHE / f"{pid}_{name}.jpg"
    if not path.exists():
        subprocess.run(["curl", "-sS", "--retry", "2", "-A", "Mozilla/5.0", "-o", str(path), AE + name + ".jpg"], check=True)
    return Image.open(path).convert("RGB")


def crop(im, box):
    k = im.width / 800
    return im.crop(tuple(round(v * k) for v in box))


CUP = "3256808083752768"
JUICE = "3256806485714318"


def pad(im, out):
    """Product shot on its own white ground: padded to the square, never cropped through the product."""
    s = max(im.size)
    c = Image.new("RGB", (s, s), (255, 255, 255))
    c.paste(im, ((s - im.width) // 2, (s - im.height) // 2))
    square(c, out)


def cup():
    a = src(CUP, "S82463e9cb9ae453c90505e374ded9744E")          # option photo, 1pc style A
    two = src(CUP, "S0c36311e84d64c438cf7e6c731877842y")        # two holders; the left one is style A
    hero = crop(a, (180, 170, 580, 570))
    square(hero, "cup_holder_hero.png")
    value(hero, "cup_holder_value.png", "A CLIP-ON CUP HOLDER", "Black plastic, 1 piece", [
        ("1 CUP HOLDER", "black plastic (PP), style A"),
        ("ABOUT 8 X 5 CM", "the supplier's own size"),
        ("CLIPS ON", "hooks onto a car or vehicle"),
        ("FOR A DRINK", "check your cup fits first"),
    ], "In the pack: 1 cup holder",
        note="Photos with a cup in a holder show the same kind of clip-on holder.")
    square(crop(two, (0, 130, 395, 525)), "cup_holder_side.png")
    square(src(CUP, "S87a5ffc47d93432b8728bec65da58e5aw"), "cup_holder_use.png")
    square(src(CUP, "S302a1795f0ba446bbd3c35f1ba18bc29N"), "cup_holder_close.png")


def juicer():
    g1 = src(JUICE, "S3c9a4b98507d40cb8270c118ce0c82e8n")
    pad(g1, "citrus_juicer_hero.png")
    value(g1, "citrus_juicer_value.png", "SQUEEZE BY HAND", "Silver aluminum citrus juicer", [
        ("1 HAND JUICER", "silver aluminum, lever press"),
        ("NO POWER", "you press the handle by hand"),
        ("REMOVABLE PARTS", "lift out the part for rinsing"),
        ("CITRUS FRUIT", "lemons, limes and oranges"),
    ], "In the pack: 1 manual juicer",
        note="Sizes are on the size photo. Rinse by hand.")
    square(src(JUICE, "S5f521e0feccf428593c4e44444d418e4V"), "citrus_juicer_size.png")
    square(src(JUICE, "S764c888ba038489692f570bb6a2bb576l"), "citrus_juicer_steps.png")
    square(src(JUICE, "S49e4590cde624bc6be33a7e6a76ea5f2U"), "citrus_juicer_parts.png")


if __name__ == "__main__":
    cup()
    juicer()
