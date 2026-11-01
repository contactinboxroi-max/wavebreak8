#!/usr/bin/env python3
"""compose_batch_2026_11_01_images.py - gallery for the card approved 2026-11-01 (owner "Yes 1, 2 and 3"):
the copper color magnetic cuff, 6 magnets (card 7f3858cd).

SOURCE FRAMES are the supplier's own photos (product.get image_urls and sku_image, read 2026-11-01).
Left out: the therapy and arthritis panels, the "Pure Copper" and gauss labels, the dimension
diagram (it says "Copper material") and the 9 magnet option. The hero is the 6 magnet option photo
with its caption, its pointer dot and its inset cut away; the wrist photo with the store's logo is
cropped below the logo.

    python compose_batch_2026_11_01_images.py
"""
import subprocess

from PIL import Image

from compose_batch_2026_10_26_images import OUT_DIR, square, value

CACHE = OUT_DIR / "_cache_2026_11_01"
CACHE.mkdir(exist_ok=True)
AE = "https://ae01.alicdn.com/kf/"


def src(name):
    path = CACHE / f"cuff_{name}.jpg"
    if not path.exists():
        subprocess.run(["curl", "-sS", "--retry", "2", "-A", "Mozilla/5.0", "-o", str(path), AE + name + ".jpg"], check=True)
    return Image.open(path).convert("RGB")


def pad(im, out):
    """Product shot on its own white ground: padded to the square, never cropped through the product."""
    s = max(im.size)
    c = Image.new("RGB", (s, s), (255, 255, 255))
    c.paste(im, ((s - im.width) // 2, (s - im.height) // 2))
    square(c, out)


def mend(im, x0, x1, y0, y1):
    """Fill x0..x1 on each row y0..y1 by blending the row's own pixels either side. The band's
    brushing runs along the row, so this hides a small mark without a visible patch."""
    px = im.load()
    for y in range(y0, y1 + 1):
        a, b = px[x0 - 1, y], px[x1 + 1, y]
        for x in range(x0, x1 + 1):
            t = (x - x0 + 1) / (x1 - x0 + 2)
            px[x, y] = tuple(round(a[i] * (1 - t) + b[i] * t) for i in range(3))


def cuff():
    opt = src("S3d3af32bed7b48b7911d0380d22181c68")            # option photo, inlay 6pcs magnets
    mend(opt, 484, 516, 576, 610)    # the supplier's pointer ring on the band
    mend(opt, 495, 506, 608, 672)    # its line down to the inset
    band = opt.crop((60, 340, 940, 665))
    pad(band, "magnet_cuff_hero.png")
    value(band, "magnet_cuff_value.png", "6 MAGNETS INSIDE", "Copper color open cuff", [
        ("1 CUFF BRACELET", "3 magnets inside each end"),
        ("8 MM WIDE", "about 0.3 in, 2 mm thick"),
        ("ABOUT 17 CM INSIDE", "6.7 in, the supplier's figure"),
        ("OPEN CUFF", "ease the ends to fit"),
    ], "In the pack: 1 cuff bracelet",
        note="A fashion bracelet. No health claim is made for the magnets.")
    square(src("S243866c05fde41e0b5122e23c0631545R"), "magnet_cuff_wrist.png")
    square(src("Sa4d0387c89834aa6abdd1a70da38003d0"), "magnet_cuff_close.png")
    square(src("Se2f692237d764fb89cd8601417b0a03f1"), "magnet_cuff_two.png")
    square(src("Sa12022ea345a4cb6992a1df708e49cba0").crop((50, 100, 950, 1000)), "magnet_cuff_arm.png")


if __name__ == "__main__":
    cuff()
