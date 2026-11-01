#!/usr/bin/env python3
"""compose_gift_pins.py - tall (2:3) Pinterest pins for the five gifts on wavebreak8.pages.dev/gifts.

Owner "Yes 2-5", 2026-11-01 (docs/shop.md section 4): one pin per gift, each linking to the gift
page at that gift. The photo is the gift page's own first photo of each gift (our listing photos),
full width and never cropped, so a pin shows exactly what ships. The header says what it is, the
footer says the price on file and the page's promise. compose_pin_images.py is for the eBay listings
(its promise line is the dive gear one), so the gifts get this small layout instead.

The vintage oval watch carries no price: its approved cut to $29.99 is due 2026-11-17, and a pin
keeps its image for good, so a price on it would go stale.

    python compose_gift_pins.py
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw

import brand as B

HERE = Path(__file__).parent
IMG = HERE / "cloudflare" / "pages" / "public" / "gifts" / "img"
W, H = 1000, 1500
V = B.ACTIVE

# slug on the page, the gift's product key, its first page photo, the header line
GIFTS = [
    ("necklace", "daughter-love-knot-necklace-card", "necklace-1.jpg", "To My Daughter necklace, card and box"),
    ("rose", "led-rose-couple-dome", "rose-1.jpg", "Light up rose dome, a gift for her"),
    ("oval-watch", "vintage-oval-watch-gold", "oval-watch-1.jpg", "Small gold tone oval watch"),
    ("roman-watch", "gold-oval-dainty-watch-roman", "roman-watch-1.jpg", "Dainty oval watch, Roman numerals"),
    ("heart-bracelet", "heart-bracelet-braided-red", "heart-bracelet-1.jpg", "Red heart charm bracelet"),
]
NO_PRICE = {"vintage-oval-watch-gold"}
FOOT = "Free US shipping. 30 day full refund."


def price(key):
    rows = json.loads((HERE / "listings.json").read_text(encoding="utf-8"))["listings"]
    return next(r for r in rows if r["key"] == key)["tiers"][0]["price"]


def pin(slug, key, photo, head):
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    white = B.rgba(B.col("on_dark", V), 255)
    d.rectangle([0, 0, W, 200], fill=B.col("deep", V))
    B.draw_text(d, W / 2, 62, head, B.text(46, bold=True), white, 0.0, "center")
    im = Image.open(IMG / photo).convert("RGB").resize((W, W), Image.LANCZOS)
    c.paste(im, (0, 200))
    d.rectangle([0, 1200, W, H], fill=B.col("surface", V))
    ink = B.rgba(B.col("ink", V), 255)
    if key in NO_PRICE:
        B.draw_text(d, W / 2, 1240, "Christmas gift for her", B.display(70), ink, -1.0, "center")
    else:
        B.draw_text(d, W / 2, 1225, f"${price(key)}", B.display(92), ink, -1.8, "center")
    B.draw_text(d, W / 2, 1360, FOOT, B.text(34), B.rgba(B.col("ink_soft", V), 255), 0.3, "center")
    B.draw_text(d, W / 2, 1420, "wavebreak8.pages.dev/gifts", B.text(30, bold=True),
                B.rgba(B.col("deep", V), 255), 0.3, "center")
    out = IMG / f"pin-{slug}.jpg"
    c.save(out, quality=90)
    return out


if __name__ == "__main__":
    for g in GIFTS:
        print(pin(*g))
