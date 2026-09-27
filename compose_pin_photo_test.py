#!/usr/bin/env python3
"""compose_pin_photo_test.py - the two arms of the pooled pin test `pin-photo-2026-09` (2026-09-27).

THE QUESTION (registered in `product data/brand_ab.json` before any pin posts): does a photo of the
product IN USE earn more outbound clicks per impression than a PLAIN product photo? Pooled across
five listings, so every pin counts toward one answer instead of five thin ones.

ONE VARIABLE. Both arms of a listing share the P8a frame (gold head, deep foot), the hook from
marketing_pins.COPY, the price from listings.json, the verified shipping line and the same honesty
footnote. Only the photo in the middle changes. The photo is fitted whole inside the same box,
never cropped here beyond the fixed crops below, which remove supplier text and inset panels.

WHICH LISTINGS, AND WHY ONLY FIVE. Each needs BOTH a plain photo and a real in-use photo of the
option sold, from the supplier's own gallery, read 2026-09-26/27:
  in:  remote-organizer-4, mop-holder-6, car_seat_gap_filler_2pc_black, manicure_set_18pc_green,
       knife_sharpener_4stage_red
  out: curtain-lights-100 (every supplier frame is a lit room; no plain photo exists)
       fuse-kit-300 (no in-use frame on record)
       door_draft_stopper_36in_black (the only in-use frames show grey or brown stoppers, one with
       water and insects implying claims the record does not carry; the listing sells black)

HONESTY. Every in-use frame shows the option sold. The remote rack's only ivory in-use frame holds
makeup, not remotes, so its footnote says remotes are not included, on BOTH arms. "Free shipping,
30 day returns" was read live off Browse for all five on 2026-09-27 (shippingCost 0.00, 30 days,
seller pays return shipping).

    python compose_pin_photo_test.py            # all ten images -> kit images/pins/<key>__PH<arm>.png
NO em dashes anywhere (project rule).
"""
import json
from pathlib import Path

import requests
from PIL import Image, ImageDraw

import brand as B
from brand_pin_styles import _head

ROOT = Path(__file__).parent
IMG_DIR = ROOT / "kit images"
OUT_DIR = IMG_DIR / "pins"
W, H = B.SURFACES["pin"]
KF = "https://ae01.alicdn.com/kf/"

# key -> arm -> (source, crop box or None). A source is a listing frame already in kit images/, or
# a supplier URL cached under kit images/_pt_* (gitignored). Arm A is PLAIN, arm B is IN USE.
SOURCES = {
    "remote-organizer-4": {
        "A": ("remote_organizer_hero.png", None),
        # The listing's own in-use frame, photo only: its heading and caption are cropped away.
        "B": ("remote_organizer_in_use.png", (250, 205, 1350, 1310)),
    },
    "mop-holder-6": {
        "A": ("mop_holder_hero.png", None),
        "B": (KF + "S928e393358394f919ba782fa89052263g.jpg", None),
    },
    "car_seat_gap_filler_2pc_black": {
        "A": ("gap_filler_hero.png", None),
        "B": (KF + "S43790234e2bb43f1a9ff91abb192cbfeN.jpg", None),
    },
    "manicure_set_18pc_green": {
        "A": ("manicure_set_hero.png", None),
        # The nipper in use; the two inset panels below it are cropped away.
        "B": (KF + "S03f70a40f33f42efbbfc0d5a919fb66eo.jpg", (0, 0, 800, 465)),
    },
    "knife_sharpener_4stage_red": {
        # The listing hero is a counter scene, so the plain arm uses the supplier's white-ground shot.
        "A": (KF + "Sd9dc24fac1d94b9e86646bf823682af19.jpg", None),
        "B": (KF + "S0a5e8b9300fe48f8b39c94bbfcef290aN.jpg", None),
    },
}

# The same line on both arms of a listing, so it is not a second variable.
FOOTNOTE = {
    "remote-organizer-4": "Ivory. Remotes and makeup not included.",
    "mop-holder-6": "Mop and broom not included. Smooth walls only.",
    "car_seat_gap_filler_2pc_black": "Two strips, black. Gap width varies from car to car.",
    "manicure_set_18pc_green": "18 tools in a green zip case.",
    "knife_sharpener_4stage_red": "Knife not included. A hand tool, not electric.",
}


def load(src, crop):
    if src.startswith("http"):
        cache = IMG_DIR / ("_pt_" + src.rsplit("/", 1)[1])
        if not cache.exists():
            r = requests.get(src, timeout=40, headers={"User-Agent": "Mozilla/5.0"})
            r.raise_for_status()
            cache.write_bytes(r.content)
        im = Image.open(cache)
    else:
        im = Image.open(IMG_DIR / src)
    im = im.convert("RGB")
    return im.crop(crop) if crop else im


def foot(img, price, variant):
    """Deep foot band, price over the shipping line. Not brand_pin_styles._foot: its 150 px price
    runs into the shipping line inside a 200 px band (seen on the P8a layout-test pins)."""
    d = ImageDraw.Draw(img)
    top = H - 220
    d.rectangle([0, top, W, H], fill=B.rgba(B.col("deep", variant), 255))
    gold = B.rgba(B.col("gold", variant), 255)
    B.draw_text(d, W / 2, top + 22, price, B.display(104), gold, -2.0, "center")
    B.draw_text(d, W / 2, top + 160, "FREE SHIPPING  -  30 DAY RETURNS", B.text(32, bold=True), gold,
                align="center")
    return top


def compose(key, arm, hook, price, variant=None):
    variant = variant or B.ACTIVE
    canvas = Image.new("RGB", (W, H), B.col("surface", variant)).convert("RGBA")
    head = _head(canvas, hook, "gold", "ink", variant, pad=56)
    # _head sizes its band to the line pitch, so the last line's feet touch the edge; extend it.
    ImageDraw.Draw(canvas).rectangle([0, head, W, head + 18], fill=B.rgba(B.col("gold", variant), 255))
    head += 18
    top = foot(canvas, price, variant)
    note_y = top - 62
    photo = B.fit_inside(load(*SOURCES[key][arm]), W - 120, note_y - head - 70)
    canvas.paste(photo, (int((W - photo.width) / 2), int(head + (note_y - head - photo.height) / 2)))
    d = ImageDraw.Draw(canvas)
    B.draw_text(d, W / 2, note_y, FOOTNOTE[key], B.text(28), B.rgba(B.col("ink_soft", variant), 255),
                0.3, "center")
    out = OUT_DIR / f"{key}__PH{arm}.png"
    canvas.convert("RGB").save(out)
    return out


def main():
    from marketing_pins import COPY
    live = {x["key"]: x for x in json.loads((ROOT / "listings.json").read_text())["listings"]}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for key in SOURCES:
        price = f"${float(live[key]['tiers'][0]['price']):.2f}"
        for arm in "AB":
            out = compose(key, arm, COPY[key]["hook"], price)
            print(f"  {out.name}")


if __name__ == "__main__":
    main()
