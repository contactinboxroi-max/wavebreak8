#!/usr/bin/env python3
"""compose_remote_organizer_images.py - gallery for the 4-slot remote organizer, IVORY (2026-09-24).

SOURCE FRAMES are the supplier's own photos of the ivory option (AliExpress 1005009905982018,
HomelyChef Store), read 2026-09-24. No watermark, no other seller's branding. Every ivory frame
the supplier has sits on a straw mat, and the owner chose (2026-09-24, option "a") to lead with
that photo rather than a cutout: rembg left straw inside the slots and holes in the shaded plastic.

THREE FRAMES, every claim on them documented by the supplier's own record:
  _hero     the ivory rack on the mat. Position 0, no text. UNCROPPED on purpose: the grey
            circles top-left are a printed card behind the mat, and its edge sits exactly where
            the rack's front panel starts, so any crop that removes the card clips the product.
  _value    the four facts: 4 compartments, ivory, about 18 x 7 cm (length x depth, from the
            supplier's studio size chart, where 7 cm runs along the base), PP plastic with no
            assembly. HEIGHT IS NOT DOCUMENTED and is not stated.
  _in_use   the supplier's frame of the rack holding makeup, with the honesty line ON THE IMAGE:
            remotes not included (every supplier lifestyle photo shows remotes in it).

NO store promise: brand.PROMISE ("The layer around your gear") was written for the water-gear kits.

    python compose_remote_organizer_images.py
"""
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFilter

import brand as B

OUT_DIR = Path(__file__).with_name("kit images")
OUT_DIR.mkdir(exist_ok=True)

W = H = B.SURFACES["ebay_image"][0]
V = B.ACTIVE

# (local cache name, supplier URL, crop box on the 800x800 source)
SOURCES = {
    "hero": ("_remote_org_ivory_a.jpg",
             "https://ae01.alicdn.com/kf/Sc627a88872734557ae35446d7ebb7fd3f.jpg", (0, 0, 800, 800)),
    "in_use": ("_remote_org_ivory_makeup.jpg", None, (60, 40, 800, 780)),
}
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36"}


def source(key):
    """The cropped source frame. The makeup frame's URL is read from the saved API reply."""
    name, url, box = SOURCES[key]
    path = OUT_DIR / name
    if not path.exists():
        if url is None:
            import json
            import re
            raw = json.loads((Path(__file__).with_name("product data") / "ae_api" /
                              "1005009905982018.product.json").read_text(encoding="utf-8"))
            detail = raw["aliexpress_ds_product_get_response"]["result"]["ae_item_base_info_dto"]["detail"]
            url = re.findall(r'src="([^"]+)"', detail)[7]      # ivory rack holding makeup
        r = requests.get(url, headers=UA, timeout=30)
        if "image" not in r.headers.get("content-type", ""):
            raise SystemExit(f"{name}: supplier CDN returned {r.status_code} {r.headers.get('content-type')}")
        path.write_bytes(r.content)
    return Image.open(path).convert("RGB").crop(box)


def fit(img, box_w, box_h):
    scale = min(box_w / img.width, box_h / img.height)
    im = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    if scale > 1.15:
        im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=90, threshold=3))
    return im


def paste_center(canvas, img, cx, cy):
    canvas.paste(img, (int(cx - img.width / 2), int(cy - img.height / 2)))


def check(d, x, y, s, colour):
    d.line([(x, y + s * 0.55), (x + s * 0.35, y + s * 0.9)], fill=colour, width=max(3, s // 8))
    d.line([(x + s * 0.35, y + s * 0.9), (x + s, y)], fill=colour, width=max(3, s // 8))


def band(img, top, bottom):
    """Bands are deep, never teal: white on the brand teal is 2.49:1 and fails."""
    ImageDraw.Draw(img).rectangle([0, top, W, bottom], fill=B.col("deep", V))


def ctext(d, cx, y, s, fnt, fill, tracking=0.0):
    B.draw_text(d, cx, y, s, fnt, fill, tracking, "center")


def main():
    white = B.rgba(B.col("on_dark", V), 255)

    # ---------- HERO: the product on its mat, no text ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    paste_center(c, fit(source("hero"), W, H), W / 2, H / 2)
    c.save(OUT_DIR / "remote_organizer_hero.png")

    # ---------- VALUE: the four documented facts ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, "REMOTE CONTROL HOLDER", B.display(100), white, -2.0)
    ctext(d, W / 2, 168, "4 compartments  -  ivory", B.text(46, bold=True), white)
    paste_center(c, fit(source("hero"), 720, 720), 420, 800)
    rows = [
        ("4 COMPARTMENTS", "one remote upright in each slot"),
        ("IVORY", "a soft cream shade"),
        ("ABOUT 18 x 7 CM", "7.1 x 2.8 in, length x depth"),
        ("PP PLASTIC", "no assembly needed"),
    ]
    fx, fy = 830, 420
    for i, (title, use) in enumerate(rows):
        y = fy + i * 200
        check(d, fx, y, 54, B.col("gold", V))
        d.text((fx + 84, y - 16), title, font=B.display(46), fill=B.col("deep", V))
        d.text((fx + 84, y + 46), use, font=B.text(29), fill=B.col("ink_soft", V))
    band(c, H - 140, H)
    ctext(d, W / 2, H - 116, "LIVING ROOM   -   BEDSIDE   -   DESK", B.text(44, bold=True), white)
    c.save(OUT_DIR / "remote_organizer_value.png")

    # ---------- IN USE: also holds small things, with the honesty line ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    ctext(d, W / 2, 46, "NOT JUST REMOTES", B.display(100), B.col("deep", V), -2.0)
    paste_center(c, fit(source("in_use"), 1120, 1120), W / 2, 760)
    ctext(d, W / 2, 1360, "Also holds pens, makeup or small bottles", B.text(52, bold=True), B.col("ink", V))
    # Honesty line, ON THE IMAGE. Do NOT remove: every supplier photo shows remotes in the rack.
    ctext(d, W / 2, 1440, "One holder. Remotes not included.", B.text(40), B.col("ink_soft", V))
    c.save(OUT_DIR / "remote_organizer_in_use.png")

    print(B.describe(V).splitlines()[0])
    for name in ("remote_organizer_hero.png", "remote_organizer_value.png", "remote_organizer_in_use.png"):
        p = OUT_DIR / name
        print(f"  {name:30} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
