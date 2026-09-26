#!/usr/bin/env python3
"""compose_door_draft_stopper_images.py - gallery for the under door draft stopper (2026-09-26).

SOURCE FRAMES are the supplier's own photos (AliExpress 1005008219029146), read 2026-09-26: the
option C photo (its own shot of the black variant), the door frame and the size chart. None
carries a watermark or another seller's branding.

THREE FRAMES, every claim on them documented by the supplier's own record:
  _hero   the option C photo: the black stopper on white, cropped INSIDE the supplier's own promo
          frame, which carries a pink border, a purple border and "Send Within 24 Hours". That
          banner is a delivery promise by the supplier and must not sit in our gallery.
  _value  a zoom on the same black photo (the two foam tubes and the fabric spine between them)
          beside the facts: one stopper, black, 93 cm (36.6 in) long, 9.6 cm (3.7 in) across the
          two tubes, 2.8 cm (1.1 in) a tube.
  _size   the supplier's own size chart: 93 cm / 36.6 in long, 9.6 cm / 3.7 in across, 2.8 cm /
          1.1 in per tube, with the honesty lines ON THE IMAGE: measure the door and the gap, and
          this is not a pest or insect barrier. The chart draws the stopper in GREY, so the frame
          also says the listing ships black.

THE SUPPLIER'S DOOR PHOTO IS NOT USED: it shows a GREY stopper (we ship black) and it draws
cockroaches on it. NOT CLAIMED, though the supplier's gallery does: pest blocking, cold and heat
insulation (it draws snowflakes), and any noise or sound rating.

    python compose_door_draft_stopper_images.py
"""
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

import brand as B

OUT_DIR = Path(__file__).with_name("kit images")
OUT_DIR.mkdir(exist_ok=True)

W = H = B.SURFACES["ebay_image"][0]
V = B.ACTIVE

# (local cache name, supplier URL)
SOURCES = {
    "hero": ("_draft_stopper_black.jpg", "https://ae01.alicdn.com/kf/S059a55728c754187ae8736f73b4cbd11i.jpg"),
    "sizes": ("_draft_stopper_sizes.jpg", "https://ae01.alicdn.com/kf/Sb48e906ad02b4d8f96e65cc6fb413147x.jpg"),
}

# The option photo is 800 x 800, framed by a thin coloured border and a thick pink "Send Within 24
# Hours" banner along the bottom (the white area runs x 17 to 783, y 16 to 728, measured on the
# file). That banner is a delivery promise by the supplier and must not sit in our gallery.
HERO_CROP = (20, 20, 780, 720)
# A zoom on the fabric spine and the two tubes, for the value frame.
VALUE_CROP = (250, 150, 700, 600)


def source(key):
    """The source frame. Fetched with curl and a browser agent: the supplier CDN refuses
    python-requests and answers a bare curl with 403."""
    name, url = SOURCES[key]
    path = OUT_DIR / name
    if not path.exists():
        subprocess.run(["curl", "-sS", "--retry", "2", "-A", "Mozilla/5.0", "-o", str(path), url], check=True)
    try:
        return Image.open(path).convert("RGB")
    except OSError:
        path.unlink(missing_ok=True)
        raise SystemExit(f"{name}: the supplier CDN did not return an image. Re-run.")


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

    # ---------- HERO: the option's own photo of the black stopper, promo frame cropped off ----------
    c = Image.new("RGB", (W, H), (255, 255, 255))
    shot = source("hero").crop(HERO_CROP)
    paste_center(c, fit(shot, W - 200, H - 200), W / 2, H / 2)
    c.save(OUT_DIR / "draft_stopper_hero.png")

    # ---------- VALUE: what is in the pack, with the numbers off the size chart ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, "UNDER DOOR DRAFT STOPPER", B.display(88), white, -2.0)
    ctext(d, W / 2, 168, "Slides under the door and blocks the draft", B.text(46, bold=True), white)
    panel = fit(source("hero").crop(VALUE_CROP), 760, 760)
    paste_center(c, panel, 430, 800)
    rows = [
        ("ONE STOPPER", "one in the pack, colour black"),
        ("93 CM LONG", "36.6 in, end to end"),
        ("9.6 CM ACROSS", "3.7 in, both tubes together"),
        ("2.8 CM A TUBE", "1.1 in each foam tube"),
    ]
    fx, fy = 860, 430
    for i, (title, use) in enumerate(rows):
        y = fy + i * 200
        check(d, fx, y, 54, B.col("gold", V))
        d.text((fx + 84, y - 16), title, font=B.display(46), fill=B.col("deep", V))
        d.text((fx + 84, y + 46), use, font=B.text(27), fill=B.col("ink_soft", V))
    band(c, H - 140, H)
    ctext(d, W / 2, H - 116, "FABRIC COVER   -   TWO FOAM TUBES   -   BLACK", B.text(42, bold=True), white)
    c.save(OUT_DIR / "draft_stopper_value.png")

    # ---------- SIZE: the supplier's own chart and the honesty lines ----------
    c = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, "CHECK YOUR DOOR", B.display(100), white, -2.0)
    ctext(d, W / 2, 168, "93 cm (36.6 in) long, from the supplier's size chart",
          B.text(44, bold=True), white)
    paste_center(c, fit(source("sizes"), W - 200, 980), W / 2, 780)
    # Honesty lines, ON THE IMAGE. Do NOT remove: the supplier's own gallery draws cockroaches and
    # snowflakes, nothing on its record shows a pest, noise or insulation rating, and its size chart
    # draws the stopper in grey while this listing ships black.
    ctext(d, W / 2, 1310, "Measure your door width and the gap height before you buy.",
          B.text(42, bold=True), B.col("ink", V))
    ctext(d, W / 2, 1378, "This is a draft and light blocker, not a pest or insect barrier.",
          B.text(38), B.col("ink_soft", V))
    ctext(d, W / 2, 1438, "The chart is the supplier's drawing in grey. This listing ships black.",
          B.text(36), B.col("ink_soft", V))
    c.save(OUT_DIR / "draft_stopper_size.png")

    print(B.describe(V).splitlines()[0])
    for name in ("draft_stopper_hero.png", "draft_stopper_value.png", "draft_stopper_size.png"):
        p = OUT_DIR / name
        print(f"  {name:30} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
