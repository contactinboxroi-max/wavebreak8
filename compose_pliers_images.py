#!/usr/bin/env python3
"""compose_pliers_images.py - gallery for the single fishing pliers listing, ON THE BRAND SYSTEM.

REWRITTEN 2026-09-19 to draw from brand.py. Same four frames, same claims, new system:

  * NAVY AND TEAL BANDS BECAME DEEP BANDS. White on the old teal was 3.79:1, which fails for
    small text. Deep is 12.01:1. The old file used teal as a text background in two frames.
  * IMPACT BECAME ANTON, which ships in the repo and renders identically on Windows and Linux.
    Impact does not exist on Linux, so the session hook mapped it to Liberation Sans and every
    title was a different width per machine.
  * GREEN BECAME THE BRAND `good` ROLE. It was already the same hex, just hardcoded, so this
    is about it being swappable with the palette rather than about the colour changing.

THE FRAMES, and the sourcing reasoning is unchanged because it was sound:
  _hero     the BLACK plier, single product on white, NO text
  _value    the four jobs it does, as labelled callouts
  _detail   the jaw end, zoomed from the SAME photo as the hero
  _colors   the three colourways, labelled as options

COLOUR: the listing pins BLACK, which is what the hero shows and what the store buys for its
kit. The other two colourways appear ONLY on the options frame, labelled as options rather
than as what ships. If the cart shows the black variant missing, STOP.

WHY THIS SUPPLIER, kept because it is a sourcing decision rather than a design one:
  3256809319525846  $4.10 VERIFIED, but its only clean frame is a 5-across COLOURWAY STRIP.
                    The black unit inside it is 132x323 px native, so a hero would be a
                    3x-plus upscale. Rejected.
  3256812556642215  chosen on the frames: THREE clean single-product studio shots on white.

    python compose_pliers_images.py
NO em dashes anywhere (project rule).
"""
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

import brand as B

OUT_DIR = Path(__file__).with_name("kit images")
OUT_DIR.mkdir(exist_ok=True)

W = H = B.SURFACES["ebay_image"][0]
V = B.ACTIVE

SRC = {
    "black": OUT_DIR / "_palt1_1.jpg",
    "red": OUT_DIR / "_palt1_2.jpg",
    "blue": OUT_DIR / "_palt1_0.jpg",
}
SRC_URLS = {
    SRC["black"]: "https://ae-pic-a1.aliexpress-media.com/kf/Sdd66d9a303744402b77f2fbb8f753bfbi.jpg",
    SRC["red"]: "https://ae-pic-a1.aliexpress-media.com/kf/S4be76bb9d6ca413499b7fcdb4a77358bF.jpg",
    SRC["blue"]: "https://ae-pic-a1.aliexpress-media.com/kf/S862f02c18e9c4b46ad42af81423991f30.jpg",
}


def ensure(path):
    if not path.exists():
        import requests
        print(f"fetching {path.name}")
        path.write_bytes(requests.get(SRC_URLS[path], timeout=30).content)


def load_clean(path):
    """Whiten the studio background, then trim to the product."""
    im = Image.open(path).convert("RGB").point(lambda v: 255 if v > 232 else v)
    box = ImageChops.difference(im, Image.new("RGB", im.size, "white")).convert("L") \
        .point(lambda v: 255 if v > 14 else 0).getbbox()
    return im.crop(box) if box else im


def fit(img, box_w, box_h):
    scale = min(box_w / img.width, box_h / img.height)
    im = img.resize((max(1, round(img.width * scale)), max(1, round(img.height * scale))),
                    Image.LANCZOS)
    if scale > 1.15:
        im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=110, threshold=3))
    return im


def paste_center(canvas, img, cx, cy):
    canvas.paste(img, (int(cx - img.width / 2), int(cy - img.height / 2)))


def ctext(d, cx, y, text, fnt, fill, tracking=0.0):
    B.draw_text(d, cx, y, text, fnt, fill, tracking, "center")


def check(d, x, y, s, colour):
    """A checkmark drawn with two lines. Arial ships no glyph for it, so drawing it is the
    only way it renders identically on both machines."""
    d.line([(x, y + s * 0.55), (x + s * 0.35, y + s * 0.9)], fill=colour,
           width=max(3, s // 8))
    d.line([(x + s * 0.35, y + s * 0.9), (x + s, y)], fill=colour, width=max(3, s // 8))


def band(img, top, bottom, role):
    """A full-width band in a brand role. Bands are deep or gold, NEVER teal."""
    ImageDraw.Draw(img).rectangle([0, top, W, bottom], fill=B.col(role, V))
    return img


def main():
    for p in SRC.values():
        ensure(p)
    black, red, blue = (load_clean(SRC["black"]), load_clean(SRC["red"]),
                        load_clean(SRC["blue"]))

    # ---------- HERO (search thumbnail): clean product, NO text ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    paste_center(c, fit(black, 1180, 1420), W / 2, H / 2 + 10)
    c.save(OUT_DIR / "pliers_hero.png")

    # ---------- VALUE ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    band(c, 0, 250, "deep")
    ctext(d, W / 2, 28, "FISHING PLIERS", B.display(100),
          B.rgba(B.col("on_dark", V), 255), -2.0)
    ctext(d, W / 2, 168, "one tool that does the four jobs your hands should not",
          B.text(42, bold=True), B.rgba(B.col("on_dark", V), 255))

    paste_center(c, fit(black, 620, 900), 430, 800)
    rows = [
        ("SPLIT RING TIP", "change trebles without your fingernails"),
        ("LINE CUTTER", "cut braid and mono at the jaw"),
        ("HOOK REMOVER", "back a hook out of a jaw"),
        ("STAINLESS STEEL", "rinse it after saltwater and it keeps going"),
    ]
    fx, fy = 810, 400
    for i, (title, use) in enumerate(rows):
        y = fy + i * 210
        check(d, fx, y, 54, B.col("gold", V))
        d.text((fx + 84, y - 16), title, font=B.display(46), fill=B.col("deep", V))
        d.text((fx + 84, y + 46), use, font=B.text(29), fill=B.col("ink_soft", V))

    band(c, H - 140, H, "deep")
    ctext(d, W / 2, H - 116, "CLIPS TO A VEST, BELT OR LANYARD LOOP",
          B.text(46, bold=True), B.rgba(B.col("on_dark", V), 255))
    c.save(OUT_DIR / "pliers_value.png")

    # ---------- DETAIL: the jaw end, zoomed from the same photo ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    ctext(d, W / 2, 44, "THE BUSINESS END", B.display(96), B.col("deep", V), -1.9)
    head = black.crop((0, 0, black.width, int(black.height * 0.42)))
    paste_center(c, fit(head, 1240, 900), W / 2, 780)
    ctext(d, W / 2, 1300, "Split ring tip, cutting jaw, hook remover",
          B.text(50, bold=True), B.col("ink", V))
    # The provenance line stays. It is a small honesty claim: this frame is a CROP of the same
    # photo, not a different product or a stock shot.
    ctext(d, W / 2, 1380, "Zoomed from the same photo as the first image.",
          B.text(38), B.col("ink_soft", V))
    c.save(OUT_DIR / "pliers_detail.png")

    # ---------- COLOUR OPTIONS ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    band(c, 0, 236, "deep")
    ctext(d, W / 2, 24, "COLOUR OPTIONS", B.display(90),
          B.rgba(B.col("on_dark", V), 255), -1.8)
    ctext(d, W / 2, 150, "Same tool in every colour. This listing ships BLACK.",
          B.text(38, bold=True), B.rgba(B.col("on_dark", V), 255))
    for i, (im, label) in enumerate([(black, "BLACK"), (red, "RED"), (blue, "BLUE")]):
        cx = 300 + i * 500
        paste_center(c, fit(im, 400, 700), cx, 800)
        # The shipped colourway is emphasised with the brand `good` role; the others are
        # muted. That distinction is the point of the frame and must survive any restyle.
        ctext(d, cx, 1210, label, B.text(52, bold=True),
              B.col("ink", V) if i == 0 else B.col("ink_soft", V))
        ctext(d, cx, 1282, "ships" if i == 0 else "also made", B.text(32),
              B.col("good", V) if i == 0 else B.col("ink_soft", V))
    ctext(d, W / 2, 1420, "The colour is the handle only. The tool is identical either way.",
          B.text(40), B.col("ink_soft", V))
    c.save(OUT_DIR / "pliers_colors.png")

    print(B.describe(V))
    print()
    for name in ("pliers_hero.png", "pliers_value.png", "pliers_detail.png",
                 "pliers_colors.png"):
        p = OUT_DIR / name
        print(f"  {name:26} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


# --colors (owner 2026-10-01): ONE listing, black or blue, PLIERS ONLY. The single listing above
# showed the N01 option (pliers on a coiled lanyard with a carabiner) while its text said "no
# lanyard". These frames use the supplier's pliers-only options, N05 black and N06 blue, and its
# close-up collage, so no frame shows a lanyard, carabiner or split ring set that does not ship.
# Left out: the yellow in-hand frame (a colour not sold) and the collage panel with the
# supplier's red "lock" text.
COLOR_SRC = {
    "black": (OUT_DIR / "_pliers_n05.jpg", "https://ae01.alicdn.com/kf/Sef0689582f3a4a9c87528bf566a7ec294.jpg"),
    "blue": (OUT_DIR / "_pliers_n06.jpg", "https://ae01.alicdn.com/kf/Sf76cfd1fec9b414c9acb903ecad9895bw.jpg"),
    "closeups": (OUT_DIR / "_pliers_closeups.jpg", "https://ae01.alicdn.com/kf/S9b2f63f906f44a5da82f42471f57c057T.jpg"),
}


def color_src(key):
    """Fetched with curl and a browser agent: the supplier CDN refuses python-requests."""
    import subprocess
    path, url = COLOR_SRC[key]
    if not path.exists():
        subprocess.run(["curl", "-sS", "-A", "Mozilla/5.0", "--retry", "2", "-o", str(path), url],
                       check=True)
    return path


def colors():
    on_dark = B.rgba(B.col("on_dark", V), 255)
    black, blue = load_clean(color_src("black")), load_clean(color_src("blue"))
    shots = Image.open(color_src("closeups")).convert("RGB")
    q = shots.width // 2
    cut, ring, ring_open = (shots.crop((q, 0, 2 * q, q)), shots.crop((0, q, q, 2 * q)),
                            shots.crop((q, q, 2 * q, 2 * q)))

    # ---------- per option: the option's own photo, NO text, then its jaw close-up ----------
    for name, im in (("black", black), ("blue", blue)):
        c = Image.new("RGB", (W, H), B.col("surface", V))
        paste_center(c, fit(im, 1180, 1420), W / 2, H / 2 + 10)
        c.save(OUT_DIR / f"pliers_{name}_hero.png")
        c = Image.new("RGB", (W, H), B.col("surface", V))
        d = ImageDraw.Draw(c)
        ctext(d, W / 2, 44, "THE BUSINESS END", B.display(96), B.col("deep", V), -1.9)
        paste_center(c, fit(im.crop((0, 0, im.width, int(im.height * 0.45))), 1240, 900), W / 2, 780)
        ctext(d, W / 2, 1300, "Split ring tip, cutting jaw, hook remover", B.text(50, bold=True),
              B.col("ink", V))
        ctext(d, W / 2, 1380, f"Zoomed from the {name} option's own photo.", B.text(38),
              B.col("ink_soft", V))
        c.save(OUT_DIR / f"pliers_{name}_detail.png")

    # ---------- shared HERO: both colours, an OR between them ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    paste_center(c, fit(black, 640, 1300), W / 4 + 10, H / 2)
    paste_center(c, fit(blue, 640, 1300), 3 * W / 4 - 10, H / 2)
    d.ellipse([W / 2 - 90, H / 2 - 90, W / 2 + 90, H / 2 + 90], fill=B.col("deep", V))
    ctext(d, W / 2, H / 2 - 62, "OR", B.display(90), on_dark, -1.0)
    c.save(OUT_DIR / "pliers_colors_hero.png")

    # ---------- shared VALUE: the four jobs ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    band(c, 0, 250, "deep")
    ctext(d, W / 2, 28, "FISHING PLIERS", B.display(100), on_dark, -2.0)
    ctext(d, W / 2, 168, "black or blue  -  one tool, four jobs", B.text(42, bold=True), on_dark)
    paste_center(c, fit(blue, 620, 900), 430, 800)
    rows = [
        ("SPLIT RING TIP", "change trebles without your fingernails"),
        ("LINE CUTTER", "cut braid and mono at the jaw"),
        ("HOOK REMOVER", "back a hook out of a jaw"),
        ("STAINLESS STEEL", "rinse it after saltwater and it keeps going"),
    ]
    fx, fy = 810, 400
    for i, (title, use) in enumerate(rows):
        y = fy + i * 210
        check(d, fx, y, 54, B.col("gold", V))
        d.text((fx + 84, y - 16), title, font=B.display(46), fill=B.col("deep", V))
        d.text((fx + 84, y + 46), use, font=B.text(29), fill=B.col("ink_soft", V))
    band(c, H - 140, H, "deep")
    ctext(d, W / 2, H - 116, "PICK BLACK OR BLUE. THE TOOL IS THE SAME.", B.text(44, bold=True), on_dark)
    c.save(OUT_DIR / "pliers_colors_value.png")

    # ---------- shared CLOSE-UPS: the supplier's own detail frames ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    ctext(d, W / 2, 44, "AT WORK", B.display(96), B.col("deep", V), -1.9)
    for i, (im, label) in enumerate(((cut, "Cuts line at the jaw"), (ring, "Split ring tip"),
                                     (ring_open, "Opens a split ring"))):
        cx = 280 + i * 520
        paste_center(c, fit(im, 470, 470), cx, 700)
        ctext(d, cx, 980, label, B.text(36, bold=True), B.col("ink", V))
    ctext(d, W / 2, 1200, "Line and split rings are shown for scale and are not included.",
          B.text(38), B.col("ink_soft", V))
    c.save(OUT_DIR / "pliers_colors_closeups.png")

    # ---------- shared IN THE BOX: what ships, and what does not ----------
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    band(c, 0, 236, "deep")
    ctext(d, W / 2, 24, "IN THE BOX", B.display(90), on_dark, -1.8)
    ctext(d, W / 2, 150, "1 pair of fishing pliers, in the colour you pick", B.text(40, bold=True), on_dark)
    paste_center(c, fit(black, 520, 820), W / 2 - 300, 760)
    paste_center(c, fit(blue, 520, 820), W / 2 + 300, 760)
    ctext(d, W / 2 - 300, 1200, "BLACK", B.text(52, bold=True), B.col("ink", V))
    ctext(d, W / 2 + 300, 1200, "BLUE", B.text(52, bold=True), B.col("ink", V))
    ctext(d, W / 2, 1330, "Pliers only. No lanyard, no carabiner, no sheath.", B.text(44, bold=True),
          B.col("ink", V))
    c.save(OUT_DIR / "pliers_colors_box.png")

    for name in ("pliers_colors_hero.png", "pliers_colors_value.png", "pliers_colors_closeups.png",
                 "pliers_colors_box.png", "pliers_black_hero.png", "pliers_black_detail.png",
                 "pliers_blue_hero.png", "pliers_blue_detail.png"):
        p = OUT_DIR / name
        print(f"  {name:30} {Image.open(p).size}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    import sys
    colors() if "--colors" in sys.argv else main()
