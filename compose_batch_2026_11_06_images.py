#!/usr/bin/env python3
"""compose_batch_2026_11_06_images.py - galleries for the cards approved 2026-11-06: the 2-in-1
vegetable peeler (640dc330) and the handheld UV blacklight (339382a3, title fixed).

SOURCE FRAMES are the suppliers' own photos (product.get image_urls, read 2026-11-06). Peeler: the
1 piece option photo, then its in-use photos cropped clear of the supplier's sales text; left out:
the 2 and 3 piece option photos and the size photo, whose width label disagrees with itself. Lamp:
left out the banner with sales text.

    python compose_batch_2026_11_06_images.py
"""
import subprocess

from PIL import Image

from compose_batch_2026_10_26_images import OUT_DIR, square, value

CACHE = OUT_DIR / "_cache_2026_11_06"
CACHE.mkdir(exist_ok=True)
AE = "https://ae01.alicdn.com/kf/"


def src(name):
    path = CACHE / f"{name}.jpg"
    if not path.exists() or path.stat().st_size == 0:
        subprocess.run(["curl", "-sS", "--retry", "3", "-A", "Mozilla/5.0", "-o", str(path), f"{AE}{name}.jpg"],
                       check=True)
    return Image.open(path).convert("RGB")


def pad(im, out):
    """Product shot on its own white ground: padded to the square, never cropped through the product."""
    s = max(im.size)
    c = Image.new("RGB", (s, s), (255, 255, 255))
    c.paste(im, ((s - im.width) // 2, (s - im.height) // 2))
    square(c, out)


def crop(name, box, out):
    """A square part of an 800 x 800 frame, clear of its sales text."""
    square(src(name).crop(box), out)


def peeler():
    hero = src("Sc87ef887146e468a9ca642fbf9fe6eaaf")
    pad(hero, "vegetable_peeler_hero.png")
    value(hero, "vegetable_peeler_value.png", "PEEL AND SHRED", "2-in-1 vegetable peeler, brown handle", [
        ("ABOUT 7.5 IN LONG", "19 cm, the supplier's figure"),
        ("PEELER AND COMB EDGE", "peels, or cuts thin strips"),
        ("BOTTLE OPENER", "a notch in the head"),
        ("STAINLESS STEEL BLADE", "the supplier's spec"),
    ], "In the pack: 1 peeler", note="Vegetables and bottle not included.")
    crop("S3796c75c278b42439f3de8f348a79f73p", (40, 390, 450, 800), "vegetable_peeler_potato.png")
    crop("Se80dc7cf8b074abea9ad3ff726e8891bC", (280, 280, 800, 800), "vegetable_peeler_leek.png")
    crop("S10ac37b005da46f6852135fc6470d20av", (307, 267, 800, 760), "vegetable_peeler_strips.png")
    crop("S93b93e15c5994f02a16161f0fd80456cE", (53, 107, 746, 800), "vegetable_peeler_rinse.png")


def lamp():
    hero = src("S029470bd81054130816045b1fd502e188")
    pad(hero, "uv_blacklight_hero.png")
    value(hero, "uv_blacklight_value.png", "CHECK WATERMARKS", "Handheld UV blacklight with LED torch", [
        ("ABOUT 6.5 IN LONG", "16.5 cm, the supplier's figure"),
        ("UV TUBE AND LED TORCH", "a switch picks which one"),
        ("BILLS AND DOCUMENTS", "watermarks, security strips"),
        ("RUNS ON 4 AA BATTERIES", "not included"),
    ], "In the pack: 1 UV lamp", note="Batteries not included.")
    pad(src("S90c72492d4c74f54ae9eb03a85234e1dq"), "uv_blacklight_lit.png")
    pad(src("Sbc813721acf94b3f8d5b5e29cd3b0ea2m"), "uv_blacklight_switch.png")
    pad(src("Sb5516405fcd84814a316e01854ee62faK"), "uv_blacklight_size.png")
    pad(src("Sb0c741f8c1774ae6be7c000caf2430eeq"), "uv_blacklight_glow.png")


if __name__ == "__main__":
    peeler()
    lamp()
