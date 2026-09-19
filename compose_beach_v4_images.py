#!/usr/bin/env python3
"""compose_beach_v4_images.py - Beach Dry Set v4 marketing images.

v4 keeps the v3 3-LAYER "keep every valuable dry" SYSTEM story but CANNOT reuse the
v3 gallery, for two reasons:
  1. layer 3 physically changed. v3 shipped a small PINK card/cash pouch
     (3256811824788746, now unbuyable: Pink gone, price doubled to $7.12). v4 ships a
     BLACK PVC waist pack (3256808830355571). Every v3 image showing the pink pouch is
     now a "not as described" liability.
  2. v4 is multi-variation on SIZE (6L / 12L / 24L), so the gallery has to sell the
     size ladder, which v3's fixed-12L "what fits" panel does not.

Outputs (1600x1600, EPS-upload all three):
  beach4_hero.png   - all 3 items on white, teal header, red "3 LAYERS" band (thumbnail)
  beach4_workflow.png - beach scene split into 3 numbered zones (shore / water / on-body)
  beach4_sizes.png  - the 6L / 12L / 24L ladder side by side with what each one holds

    python compose_beach_v4_images.py
"""
import io
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFont

import brand as B

# The active palette. ONE constant in brand.py re-skins every script that uses
# these roles, which is why they are lookups rather than tuples now.
V = B.ACTIVE

OUT_DIR = Path(__file__).with_name("kit images")
OUT_DIR.mkdir(exist_ok=True)
SRC_DIR = OUT_DIR / "_src_beach4"

W = H = 1600
TEAL = B.col("deep", V)
DEEP = B.col("deep", V)
INK = B.col("ink", V)
YELLOW = B.col("gold", V)
GREY = B.col("ink_soft", V)
RED = B.col("deep", V)
SAND = (250, 240, 214)
SEA = (186, 230, 253)

# real component photos. Remote where a proven URL already exists, local where the part
# was newly sourced 2026-08-02 and the full-size photo was downloaded + visually checked.
SRC_URL = {
    # Blue roll-top dry bag (code L), same supplier as v1/v2/v3: 3256805854917781.
    "bag":   "https://ae-pic-a1.aliexpress-media.com/kf/S6cfe03f3bc2441139d0ac85f20fb9cf9Y.jpg",
    # Black floating phone pouch, US item 3256806677515929 (.com 1005006863830681).
    # SAME photo already live in the Cruise and Swim Buoy galleries -> proven to fetch.
    "pouch": "https://ae-pic-a1.aliexpress-media.com/kf/Scc40d36ff3e4469fa0e3c097d568e162y.jpg",
}
SRC_LOCAL = {
    # Black PVC waterproof waist pack, item 3256808830355571. 800x800 supplier gallery
    # photo, downloaded and ACTUALLY OPENED 2026-08-02: PVC waist pack, webbing belt,
    # two side-release buckles, fold-over clamp closure, clear front window.
    "waist": SRC_DIR / "waistpack_black.jpg",
}


def font(name, size):
    """Brand faces, resolved by the brand loader.

    MIGRATED 2026-09-19. The old version asked for `C:/Windows/Fonts/<name>`, which on Linux
    does not exist, so Pillow silently fell back to a bitmap face and every title rendered at
    roughly a fifth of the intended width with no error. brand.load() fails loud instead, and
    the display face ships in the repo so both machines render the same width.
    """
    low = name.lower()
    if "impact" in low or "ariblk" in low or "black" in low:
        return B.display(size)
    return B.text(size, bold=("bd" in low or "bold" in low))

def fetch(url):
    r = requests.get(url, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
    r.raise_for_status()
    return Image.open(io.BytesIO(r.content)).convert("RGB")


def load_all():
    imgs = {k: fetch(v) for k, v in SRC_URL.items()}
    for k, p in SRC_LOCAL.items():
        if not p.exists():
            raise SystemExit(f"Missing local source photo {p}. Re-download before composing.")
        imgs[k] = Image.open(p).convert("RGB")
    return imgs


def fit(img, box_w, box_h):
    im = img.copy()
    im.thumbnail((box_w, box_h), Image.LANCZOS)
    return im


def paste_center(canvas, img, cx, cy):
    x0, y0 = int(cx - img.width / 2), int(cy - img.height / 2)
    canvas.paste(img, (x0, y0))
    return (x0, y0, img.width, img.height)


def stamp_size(d, box, label):
    """Cover the size number printed on the bag photo with a teal badge.

    The supplier's blue photo is printed '6L'. v4 sells 6L, 12L and 24L off that one
    photo, so every appearance of the bag gets stamped with the size it is actually
    standing in for.

    GEOMETRY IS MEASURED, NOT EYEBALLED (fixed 2026-08-02). The badge used to sit at
    cy 0.605 with height 0.20, which covered only the BOTTOM of the printed shield and
    left the top of the '6L' digits legible above it. Sampling the raw 800x800 photo for
    low-saturation silver print puts the shield at x 0.400-0.647, y 0.441-0.671 of the
    RAW image; after crop_top(0.12) that is y 0.365-0.626, centre 0.496, height 0.261.
    So the badge is centred at 0.496 and given height 0.29 to clear it with margin.
    A partly-covered '6L' is worse than no badge on the 24L variation, and the zoom in
    the listing video draws the eye straight to it.

    THE FONT IS FITTED TO THE BADGE, not derived from its height. Deriving it from
    height alone silently overflows on long labels: raising the badge to 0.29 to fix
    the coverage bug above made '6 / 12 / 24L' spill past both edges and render as
    '/ 12 / 24', so the thumbnail advertised a size ladder that did not read. Height
    sets the ceiling, width sets the real limit, and the label is measured against both.
    """
    x0, y0, w, h = box
    cx = x0 + w * 0.50
    cy = y0 + h * 0.496
    bw, bh = w * 0.46, h * 0.29
    d.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2],
                        radius=int(bh * 0.28), fill=DEEP)
    size = int(bh * 0.72)
    while size > 8:
        f = font("impact.ttf", size)
        tb = d.textbbox((0, 0), label, font=f)
        if (tb[2] - tb[0]) <= bw * 0.86 and (tb[3] - tb[1]) <= bh * 0.78:
            break
        size -= 2
    tb = d.textbbox((0, 0), label, font=f)
    d.text((cx - (tb[2] - tb[0]) / 2 - tb[0], cy - (tb[3] - tb[1]) / 2 - tb[1]),
           label, font=f, fill="white")


def ctext(d, cx, y, text, fnt, fill):
    w = d.textbbox((0, 0), text, font=fnt)[2]
    d.text((cx - w / 2, y), text, font=fnt, fill=fill)


def check(d, x, y, s, color=(16, 185, 129)):
    d.line([(x, y + s * 0.55), (x + s * 0.35, y + s * 0.9)], fill=color, width=max(3, s // 8))
    d.line([(x + s * 0.35, y + s * 0.9), (x + s, y)], fill=color, width=max(3, s // 8))


def crop_top(img, frac=0.12):
    return img.crop((0, int(img.height * frac), img.width, img.height))


def badge(d, cx, cy, n, r=46, fill=RED):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
    ctext(d, cx, cy - r + 6, str(n), font("arialbd.ttf", int(r * 1.4)), "white")


def hero(imgs):
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 300], fill=TEAL)
    ctext(d, W / 2, 42, "BEACH DRY SET", font("impact.ttf", 150), "white")
    ctext(d, W / 2, 228, "Dry Bag  +  Floating Phone Pouch  +  Waist Pack",
          font("arialbd.ttf", 40), "white")
    bag = fit(crop_top(imgs["bag"]), 780, 640)
    # the thumbnail advertises the CHOICE, so the badge carries all three sizes
    stamp_size(d, paste_center(c, bag, 470, 700), "6 / 12 / 24L")
    paste_center(c, fit(imgs["pouch"], 520, 520), 1080, 620)
    paste_center(c, fit(imgs["waist"], 500, 500), 1150, 1060)
    d.rectangle([0, H - 150, W, H], fill=RED)
    check(d, 285, H - 118, 70)
    ctext(d, W / 2 + 55, H - 122, "3 LAYERS - EVERYTHING STAYS DRY",
          font("arialbd.ttf", 58), "white")
    c.save(OUT_DIR / "beach4_hero.png")


def workflow(imgs):
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 210], fill=DEEP)
    ctext(d, W / 2, 30, "SHORE  ->  SWIM  ->  ON YOU", font("impact.ttf", 120), "white")
    ctext(d, W / 2, 165, "one system keeps every valuable dry", font("arialbd.ttf", 34), "white")
    zones = [
        (SAND, "SHORE / BOAT", "roll-top dry bag", "pick 6L, 12L or 24L", "bag", 1),
        (SEA,  "IN THE WATER", "floating phone pouch", "floats - won't sink", "pouch", 2),
        (SEA,  "ON YOUR BODY", "waterproof waist pack", "keys, cash & cards on you", "waist", 3),
    ]
    zh = (H - 210) // 3
    for i, (bg, head, item, sub, key, n) in enumerate(zones):
        y0 = 210 + i * zh
        d.rectangle([0, y0, W, y0 + zh], fill=bg)
        d.line([(0, y0), (W, y0)], fill="white", width=6)
        photo = fit(crop_top(imgs[key]) if key == "bag" else imgs[key], 360, zh - 60)
        pbox = paste_center(c, photo, 250, y0 + zh / 2)
        if key == "bag":
            stamp_size(d, pbox, "6 / 12 / 24L")
        badge(d, 560, y0 + 70, n)
        d.text((630, y0 + 34), head, font=font("impact.ttf", 78), fill=INK)
        d.text((632, y0 + 150), item, font=font("arialbd.ttf", 52), fill=DEEP)
        d.text((632, y0 + 220), sub, font=font("arial.ttf", 40), fill=GREY)
    c.save(OUT_DIR / "beach4_workflow.png")


def sizes(imgs, footer=True, save_as="beach4_sizes.png"):
    """The panel v4 exists for: the size ladder is the variation axis.

    footer=False drops the yellow "included with every size" band. The listing VIDEO
    draws its own branded lower third across the bottom of every frame, which lands
    exactly on that band and renders the two on top of each other. The lower third
    already carries the same message, so the video build takes the footer-less cut.
    """
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 260], fill=TEAL)
    ctext(d, W / 2, 40, "PICK YOUR SIZE", font("impact.ttf", 130), "white")
    ctext(d, W / 2, 195, "same 3-layer set at every size", font("arialbd.ttf", 40), "white")

    # bag drawn at 3 scales so the ladder reads at a glance. Same photo, honest:
    # one supplier, one bag, three capacities.
    cols = [
        ("6L",  0.62, ["Phone & wallet", "Keys & cards", "Spare shirt"]),
        ("12L", 0.80, ["Beach towel", "Sunscreen", "A day's kit"]),
        ("24L", 1.00, ["Towels for two", "Shoes & clothes", "Family beach day"]),
    ]
    base_w, base_h = 380, 560
    for i, (label, scale, fits) in enumerate(cols):
        cx = 270 + i * 530
        if i:
            d.line([(cx - 265, 300), (cx - 265, H - 210)], fill=(226, 232, 240), width=4)
        bag = fit(crop_top(imgs["bag"]), int(base_w * scale), int(base_h * scale))
        box = paste_center(c, bag, cx, 300 + base_h / 2 + (base_h - bag.height) / 2)
        stamp_size(d, box, label)
        ctext(d, cx, 930, label, font("impact.ttf", 112), DEEP)
        for j, t in enumerate(fits):
            y = 1075 + j * 92
            check(d, cx - 200, y + 4, 44)
            d.text((cx - 130, y), t, font=font("arialbd.ttf", 42), fill=INK)

    if footer:
        d.rectangle([0, H - 130, W, H], fill=YELLOW)
        ctext(d, W / 2, H - 108, "PHONE POUCH + WAIST PACK INCLUDED WITH EVERY SIZE",
              font("arialbd.ttf", 46), INK)
    c.save(OUT_DIR / save_as)


def video_assets(imgs):
    """Square per-item stills for the listing video (compose_video.py showcase beach_v4).

    Written here rather than in compose_video.py for one reason: the bag photo is
    printed '6L' and v4 sells three capacities off it, so EVERY appearance of that
    bag has to carry the same stamp treatment the gallery uses. Keeping the stamp in
    one file means the video can never drift from the gallery and show a buyer a
    '6L' bag on the 24L variation. kb_landscape squares its input anyway, so these
    are written square on white.
    """
    S = 1000

    def square(img, pad=0.90, stamp=None):
        c = Image.new("RGB", (S, S), "white")
        d = ImageDraw.Draw(c)
        box = paste_center(c, fit(img, int(S * pad), int(S * pad)), S / 2, S / 2)
        if stamp:
            stamp_size(d, box, stamp)
        return c

    out = {
        # crop_top matches the gallery treatment of this same photo
        "_b4v_bag.jpg": square(crop_top(imgs["bag"]), stamp="6 / 12 / 24L"),
        # 24L is the fattest tier in the store (36.9%) and the one to push, so it
        # gets its own beat rather than hiding inside the ladder card
        "_b4v_bag_24.jpg": square(crop_top(imgs["bag"]), stamp="24L"),
        "_b4v_waist.jpg": square(imgs["waist"]),
    }
    for name, im in out.items():
        im.save(OUT_DIR / name, quality=94)
    # size ladder without the yellow footer band, see sizes() docstring
    sizes(imgs, footer=False, save_as="_b4v_sizes.png")
    return list(out) + ["_b4v_sizes.png"]


def main():
    imgs = load_all()
    hero(imgs)
    workflow(imgs)
    sizes(imgs)
    vid = video_assets(imgs)
    print("wrote:", *(str(OUT_DIR / f) for f in
          ("beach4_hero.png", "beach4_workflow.png", "beach4_sizes.png", *vid)))


if __name__ == "__main__":
    main()
