#!/usr/bin/env python3
"""compose_curtain_lights_images.py - gallery for the 100-LED curtain lights, WARM WHITE (2026-09-25).

SOURCE FRAMES are the supplier's own photos (AliExpress 1005009559134196, VZLTXN YJW Store), read
2026-09-25: the Warm White option photo and its "Feature" frame (remote, USB plug). No watermark,
no other seller's branding.

THE HONESTY PROBLEM THIS GALLERY EXISTS TO SOLVE. Every supplier photo shows a floor-length
curtain, the larger sizes. This listing is the SMALLEST size: 3 m wide with a 1 m drop (the
supplier's size table: 3M x 1M, 10 strings, 100 LEDs). So the size is ON THE HERO, and frame 2 is
a drawn diagram of what arrives, not a photo of something bigger.

THREE FRAMES, every claim on them documented by the supplier's own record:
  _hero     the Warm White option photo, with the size in a band: 100 LEDs, 9.8 ft wide x 3.3 ft
            drop. The photo shows the light colour; the band says the size.
  _size     a drawn diagram: 3 m top wire, 10 strands of 1 m, 100 LEDs, a USB cable of about
            2 m (the supplier's 200 cm / 78.74 in), plus the facts. Honesty line: shorter than a
            full-length curtain.
  _modes    the supplier's remote diagram and USB plug, cropped, with our caption: 8 modes from the
            remote or the plug's button. Honesty lines ON THE IMAGE: remote battery not included,
            USB power adapter not included.

NOT CLAIMED, though the supplier's spec or frames list them: UL (in its certification list with
nothing behind it), waterproof, any brightness figure, a timer (its own frame labels the TIMER
button "Non-timing function").

    python compose_curtain_lights_images.py
"""
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

import brand as B

OUT_DIR = Path(__file__).with_name("kit images")
OUT_DIR.mkdir(exist_ok=True)

W = H = B.SURFACES["ebay_image"][0]
V = B.ACTIVE
WARM = (255, 199, 102)

# (local cache name, supplier URL, crop box on the 800x800 source)
SOURCES = {
    "hero": ("_curtain_warm_white.jpg",
             "https://ae01.alicdn.com/kf/S3238299c64f142fcb4e36b8c2578c290i.jpg", (0, 0, 800, 800)),
    "remote": ("_curtain_feature.jpg",
               "https://ae01.alicdn.com/kf/Scdb2f3b683b446c1a60ce1b08b6f32bcl.jpg", (0, 190, 452, 545)),
    "plug": ("_curtain_feature.jpg",
             "https://ae01.alicdn.com/kf/Scdb2f3b683b446c1a60ce1b08b6f32bcl.jpg", (570, 515, 800, 705)),
}
# White-outs on the Feature frame BEFORE cropping: the edges of the supplier's power-option circles
# (x 432-452, beside the remote's right-hand labels, measured 2026-09-25), the pointer line down to
# the TIMER button, and the tail of its "No battery" caption beside the plug. Its "Non-timing
# function" label sits above the crop.
WHITE_OUT = {"_curtain_feature.jpg": [(432, 95, 452, 240), (432, 280, 452, 425), (196, 150, 248, 206),
                                      (540, 630, 580, 700)]}


def source(key):
    """The cropped source frame. Fetched with curl: the supplier CDN refuses python-requests."""
    name, url, box = SOURCES[key]
    path = OUT_DIR / name
    if not path.exists():
        subprocess.run(["curl", "-sS", "--retry", "2", "-o", str(path), url], check=True)
    try:
        img = Image.open(path).convert("RGB")
        d = ImageDraw.Draw(img)
        for rect in WHITE_OUT.get(name, []):
            d.rectangle(rect, fill=(255, 255, 255))
        return img.crop(box)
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


def arrow(d, x0, y0, x1, y1, colour, width=4):
    """A double-headed dimension line."""
    d.line([(x0, y0), (x1, y1)], fill=colour, width=width)
    if y0 == y1:
        for x, s in ((x0, 1), (x1, -1)):
            d.polygon([(x, y0), (x + 22 * s, y0 - 12), (x + 22 * s, y0 + 12)], fill=colour)
    else:
        for y, s in ((y0, 1), (y1, -1)):
            d.polygon([(x0, y), (x0 - 12, y + 22 * s), (x0 + 12, y + 22 * s)], fill=colour)


def main():
    white = B.rgba(B.col("on_dark", V), 255)
    deep = B.col("deep", V)

    # ---------- HERO: the Warm White option photo, size in the band ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    paste_center(c, fit(source("hero"), W, H - 190), W / 2, (H - 190) / 2)
    d = ImageDraw.Draw(c)
    band(c, H - 190, H)
    ctext(d, W / 2, H - 172, "100 LEDs  -  9.8 ft WIDE x 3.3 ft DROP", B.display(78), white, -1.0)
    c.save(OUT_DIR / "curtain_lights_hero.png")

    # ---------- SIZE: a drawn diagram of what arrives ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    band(c, 0, 250)
    ctext(d, W / 2, 30, "WHAT ARRIVES", B.display(100), white, -2.0)
    ctext(d, W / 2, 168, "the smallest size: 3 m x 1 m, 100 warm white LEDs", B.text(44, bold=True), white)
    panel = (90, 330, 1510, 1060)
    d.rounded_rectangle(panel, 30, fill=(28, 32, 40))
    top_y, drop = 430, 470
    xs = [260 + i * 120 for i in range(10)]
    d.line([(xs[0] - 40, top_y), (xs[-1] + 40, top_y)], fill=(210, 210, 210), width=6)
    for x in xs:
        d.line([(x, top_y), (x, top_y + drop)], fill=(150, 150, 150), width=2)
        for k in range(10):
            y = top_y + 30 + k * (drop - 40) / 9
            d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=WARM)
    arrow(d, xs[0] - 40, 385, xs[-1] + 40, 385, WARM)
    ctext(d, W / 2, 338, "3 m  /  9.8 ft  (10 strands)", B.text(34, bold=True), white)
    arrow(d, 175, top_y, 175, top_y + drop, WARM)
    d.text((110, top_y + drop + 20), "1 m / 3.3 ft drop", font=B.text(34, bold=True), fill=white)
    d.line([(xs[-1] + 40, top_y), (1420, top_y + 120), (1420, 1000)], fill=(210, 210, 210), width=5)
    d.text((1060, 960), "USB cable, about 2 m / 6.5 ft", font=B.text(30), fill=white, anchor="ra")
    d.rounded_rectangle([1395, 1000, 1445, 1045], 8, fill=(200, 200, 200))
    rows = [
        ("100 WARM WHITE LEDs", "on 10 strands"),
        ("USB, 5 V", "wall adapter, power bank or computer"),
        ("8 MODES", "remote or the button on the plug"),
        ("INDOOR", "window, wall or backdrop"),
    ]
    for i, (title, use) in enumerate(rows):
        x = 120 + (i % 2) * 720
        y = 1110 + (i // 2) * 150
        check(d, x, y, 50, B.col("gold", V))
        d.text((x + 76, y - 14), title, font=B.display(44), fill=deep)
        d.text((x + 76, y + 44), use, font=B.text(28), fill=B.col("ink_soft", V))
    band(c, H - 140, H)
    # Honesty line, ON THE IMAGE. Do NOT remove: every supplier photo shows a longer curtain.
    ctext(d, W / 2, H - 112, "Shorter than a full-length curtain: the drop is 1 m (3.3 ft)",
          B.text(40, bold=True), white)
    c.save(OUT_DIR / "curtain_lights_size.png")

    # ---------- MODES: the remote and the USB plug, with the honesty lines ----------
    c = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(c)
    ctext(d, W / 2, 46, "8 LIGHT MODES", B.display(100), deep, -2.0)
    ctext(d, W / 2, 190, "from the remote, or the button on the USB plug", B.text(46, bold=True), B.col("ink", V))
    paste_center(c, fit(source("remote"), 900, 1000), 560, 800)
    paste_center(c, fit(source("plug"), 480, 360), 1260, 900)
    # Honesty lines, ON THE IMAGE. Do NOT remove: the supplier ships the remote without its battery.
    ctext(d, W / 2, 1380, "Remote battery not included.", B.text(46, bold=True), B.col("ink", V))
    ctext(d, W / 2, 1450, "USB power adapter not included.", B.text(40), B.col("ink_soft", V))
    c.save(OUT_DIR / "curtain_lights_modes.png")

    print(B.describe(V).splitlines()[0])
    for name in ("curtain_lights_hero.png", "curtain_lights_size.png", "curtain_lights_modes.png"):
        p = OUT_DIR / name
        print(f"  {name:30} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
