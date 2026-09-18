#!/usr/bin/env python3
"""compose_pin_images.py - TALL (2:3) pin images, one per live listing.

WHY THIS EXISTS, AND IT IS A MEASURED GAP RATHER THAN A TASTE CALL. Every pin so far used the
eBay listing's PRIMARY image, which is SQUARE (1600x1600), because that is what eBay's gallery
wants. Pinterest's feed is built for 2:3 VERTICAL (1000x1500). A square pin therefore occupies
about two thirds of the vertical space a tall pin does in the same feed, which is the space that
decides whether someone stops scrolling. Nothing is wrong with the square pins; they simply give
up a third of their own real estate.

WHAT THIS COMPOSES. A 1000x1500 frame per listing: a navy header carrying the kit name, the
existing hero PNG large in the middle on white, and a teal footer carrying the price, the free
shipping line and the store name. It REUSES the hero PNGs that are already composed, measured and
EPS-hosted for the listings, so no new artwork is invented and the product shown is exactly the
product the listing ships. That matters on an account with two negatives: a pin image that shows
something we do not sell is the not-as-described failure class, and it is the reason stock photos
were declined for this store.

The hero is PADDED, never cropped. A crop could cut a product's edges off, and these heroes are
already composed at a deliberate scale.

    python compose_pin_images.py                 # compose all
    python compose_pin_images.py kayak-seat-kit  # just one
NO em dashes anywhere (project rule).
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = Path(__file__).parent
IMG_DIR = ROOT / "kit images"
OUT_DIR = IMG_DIR / "pins"
OUT_DIR.mkdir(parents=True, exist_ok=True)

W, H = 1000, 1500                    # 2:3, Pinterest's preferred pin ratio
NAVY = (12, 74, 110)
TEAL = (13, 148, 136)
INK = (17, 24, 39)
GREY = (107, 114, 128)
WHITE = (255, 255, 255)

# listing key -> the hero PNG that listing already publishes. Verified present for all 18.
HERO = {
    "pro-dive-kit": "kit_hero.png",
    "snorkel-care-kit": "care_hero.png",
    "kids-snorkel-set": "kids_hero.png",
    "family-bundle": "family_hero.png",
    "beach-dry-set-v4": "beach4_hero.png",
    "dive-nav-kit": "dive_nav_hero_clean.png",
    "cruise-kit": "cruise_hero.png",
    "pool-swim-kit": "pool_swim_hero.png",
    "adventure-drybag-kit": "adv_drybag_hero.png",
    "swim-buoy-kit": "swim_buoy_hero.png",
    "dive-light-kit": "dive_light_hero.png",
    "kayak-deck-bag-kit": "kayak_deck_bag_hero.png",
    "scuba-mesh-gear-bag-kit": "scuba_gear_bag_hero.png",
    "surf-changing-mat-kit": "surf_changing_mat_hero.png",
    "ski-snowboard-travel-kit": "ski_travel_hero.png",
    "fishing-tool-kit": "fishing_tool_hero.png",
    "kayak-seat-kit": "kayak_seat_hero.png",
    "fishing-pliers": "pliers_hero.png",
}


def font(name, size):
    """Windows font names, symlinked to Liberation Sans on Linux by the session-start hook.

    Same trap the other compose scripts document: on Linux none of these names resolve and
    Pillow silently falls back to a bitmap face, which renders text at roughly a fifth of the
    intended width with no error. If pin text ever looks wrong on a new machine, check fonts first.
    """
    return ImageFont.truetype(f"C:/Windows/Fonts/{name}", size)


def load_hero(path):
    """Whiten the studio background and trim, so the product can be scaled to fill the frame."""
    im = Image.open(path).convert("RGB").point(lambda v: 255 if v > 232 else v)
    box = ImageChops.difference(im, Image.new("RGB", im.size, WHITE)).convert("L") \
        .point(lambda v: 255 if v > 14 else 0).getbbox()
    return im.crop(box) if box else im


def fit_inside(img, box_w, box_h):
    """Scale to FIT, never to fill: a crop could cut a product's edges off."""
    scale = min(box_w / img.width, box_h / img.height)
    return img.resize((max(1, round(img.width * scale)), max(1, round(img.height * scale))),
                      Image.LANCZOS)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap. Returns lines that each fit max_w."""
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textbbox((0, 0), trial, font=fnt)[2] <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def ctext(d, cx, y, text, fnt, fill):
    w = d.textbbox((0, 0), text, font=fnt)[2]
    d.text((cx - w / 2, y), text, font=fnt, fill=fill)


def compose(key, hook, price):
    src = IMG_DIR / HERO[key]
    if not src.exists():
        print(f"  SKIP {key}: missing {src.name}")
        return None

    canvas = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(canvas)

    # ---- HEADER: the kit name, wrapped, on brand navy ----
    head_f = font("impact.ttf", 64)
    lines = wrap(d, hook.upper(), head_f, W - 120)[:3]
    head_h = 60 + len(lines) * 78
    d.rectangle([0, 0, W, head_h], fill=NAVY)
    y = 34
    for ln in lines:
        ctext(d, W / 2, y, ln, head_f, WHITE)
        y += 78

    # ---- FOOTER: price, shipping, store ----
    foot_h = 210
    foot_y = H - foot_h
    d.rectangle([0, foot_y, W, H], fill=TEAL)
    ctext(d, W / 2, foot_y + 30, f"${price}", font("impact.ttf", 84), WHITE)
    ctext(d, W / 2, foot_y + 128, "FREE SHIPPING  -  30 DAY RETURNS",
          font("arialbd.ttf", 34), WHITE)
    ctext(d, W / 2, foot_y + 172, "wavebreak8", font("arial.ttf", 28), (206, 240, 236))

    # ---- PRODUCT: fit the hero into whatever vertical space is left, padded ----
    top, bottom = head_h + 40, foot_y - 40
    hero = fit_inside(load_hero(src), W - 130, bottom - top)
    canvas.paste(hero, (int(W / 2 - hero.width / 2), int(top + (bottom - top) / 2 - hero.height / 2)))

    out = OUT_DIR / f"{key}.png"
    canvas.save(out)
    return out


def main():
    data = json.loads((ROOT / "listings.json").read_text(encoding="utf-8"))
    live = {x["key"]: x for x in data["listings"]}
    keys = sys.argv[1:] or [k for k in HERO if k in live]
    unknown = [k for k in keys if k not in live]
    if unknown:
        sys.exit(f"Not a live listing key: {unknown}")

    made = 0
    for key in keys:
        lst = live[key]
        # The hook comes from marketing_pins.COPY, so the pin IMAGE and the pin TEXT always agree.
        from marketing_pins import COPY
        hook = COPY[key]["hook"]
        price = lst["tiers"][0]["price"]
        out = compose(key, hook, price)
        if out:
            made += 1
            print(f"  {key:28} {out.name:28} {Image.open(out).size}  {out.stat().st_size // 1024} KB")
    print(f"\n{made} tall pin image(s) in {OUT_DIR}")
    print("Next: upload each to EPS and point the pin at it, so the pin is 2:3 instead of square.")


if __name__ == "__main__":
    main()
