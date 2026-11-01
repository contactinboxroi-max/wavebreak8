#!/usr/bin/env python3
"""compose_listing_pins.py - tall (2:3) Pinterest pins for eBay listings that already sell or draw
visits from outside eBay (owner "Yes 1 to 3", 2026-11-01: spend the month's Metricool pins on them).

Each pin is one of the listing's OWN eBay photos (read live through GetItem, never a supplier or
stock photo), full width and never cropped, a header saying what it is, and a footer without a
price (prices move; a pin keeps its image for good). Explainer cards with text are not used:
growth_sop.md wants the photo, not the square card. The batch and its copy: product data/pins_listings_2026-11.json.

    python compose_listing_pins.py
"""
import io
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import requests
from PIL import Image, ImageDraw

import active_listings as A
import brand as B
import list as L

HERE = Path(__file__).parent
OUT = HERE / "cloudflare" / "pages" / "public" / "c" / "pins-2026-11"
PLAN = HERE / "product data" / "pins_listings_2026-11.json"
W, H = 1000, 1500
V = B.ACTIVE
FOOT = "Free US shipping. Sold on eBay."
NS = {"e": "urn:ebay:apis:eBLBaseComponents"}


def photos(token, item_id):
    root = ET.fromstring(A.trading("GetItem", token, f"<ItemID>{item_id}</ItemID><DetailLevel>ReturnAll</DetailLevel>"))
    # GetItem hands back a small copy ($_12, about 300 px); $_57 is the same photo at full size.
    return [re.sub(r"\$_\d+\.\w+(\?.*)?$", "$_57.JPG", u.text)
            for u in root.findall(".//e:PictureDetails/e:PictureURL", NS)]


def pin(slug, url, head):
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 200], fill=B.col("deep", V))
    B.draw_text(d, W / 2, 62, head, B.text(46, bold=True), B.rgba(B.col("on_dark", V), 255), 0.0, "center")
    im = Image.open(io.BytesIO(requests.get(url, timeout=60).content)).convert("RGB")
    im.thumbnail((W, W), Image.LANCZOS)
    if im.width < W * 0.9 and im.height < W * 0.9:
        raise SystemExit(f"{slug}: photo only {im.size}, too small for a pin")
    c.paste(im, ((W - im.width) // 2, 200 + (W - im.height) // 2))
    B.draw_text(d, W / 2, 1290, FOOT, B.text(40, bold=True), B.rgba(B.col("ink", V), 255), 0.3, "center")
    B.draw_text(d, W / 2, 1380, "wavebreak8", B.text(32, bold=True), B.rgba(B.col("deep", V), 255), 0.3, "center")
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"{slug}.jpg"
    c.save(out, quality=90)
    return out


if __name__ == "__main__":
    token = L.mint_access_token()
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    cache = {}
    for p in plan["pins"]:
        iid = p["link"].rsplit("/", 1)[1]
        cache.setdefault(iid, photos(token, iid))
        print(pin(p["slug"], cache[iid][p["photo"] - 1], p["head"]))
