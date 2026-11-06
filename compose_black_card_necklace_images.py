#!/usr/bin/env python3
"""compose_black_card_necklace_images.py - the gallery for the black card To My Daughter necklace
(product file daughter-love-knot-necklace-black-card, docs/meta-one-necklace-plan.md step 3).

SOURCE FRAMES are the supplier's own photos (Aoyou Jewelry Store, item 1005013097806077, product.get
image_urls, read 2026-11-06). Used: the card flat (also the option photo), the box held near pink
ribbon (the ribbon and flowers do not ship; the description says so), the size photo, the pendant in
the hand. Left out: the photo of a woman wearing it, whose chain reads gold toned against the
Silvery option, and which shows a person. The value card is cards.value (docs/building-kits.md).

    python compose_black_card_necklace_images.py
"""
import subprocess

import cards
from compose_batch_2026_10_26_images import OUT_DIR, square

from PIL import Image

CACHE = OUT_DIR / "_cache_black_card_necklace"
CACHE.mkdir(exist_ok=True)
AE = "https://ae01.alicdn.com/kf/"
CARD, HAND, SIZE, PENDANT = ("Sbdcf57d0d75942868a68959acf47c9eeW", "S24568091f4a4427d8d7301c58cfce139e",
                             "S3f5a132d8a104c32847134f38000be33Z", "Sde29a7269e4f4a97844423f9a27a4686x")


def src(name):
    path = CACHE / f"{name}.jpg"
    if not path.exists() or path.stat().st_size == 0:
        subprocess.run(["curl", "-sS", "--retry", "3", "-A", "Mozilla/5.0", "-o", str(path), f"{AE}{name}.jpg"],
                       check=True)
    return Image.open(path).convert("RGB")


if __name__ == "__main__":
    square(src(CARD), "black_card_neck_hero.png")
    square(src(HAND), "black_card_neck_hand.png")
    cards.value(str(OUT_DIR / "black_card_neck_hand.png"), "TO MY DAUGHTER",
                ["Love, Dad", "Black card", "18 to 20 in chain"],
                "In the pack: 1 necklace, 1 card, 1 box", str(OUT_DIR / "black_card_neck_value.png"))
    square(src(PENDANT), "black_card_neck_pendant.png")
    square(src(SIZE), "black_card_neck_size.png")
