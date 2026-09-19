#!/usr/bin/env python3
"""brand_render_sheet.py - the RENDER-OFF the owner picks from.

Four contact sheets, each answering ONE question, because a decision made across four
questions at once is not a decision:

  1_type.png      which display font
  2_hero.png      which palette, and whether the hero image carries a signature or none
  3_pin.png       the Pinterest pin in both palettes
  4_identity.png  the profile art in both palettes, plus the promise-line options

Everything is drawn from brand.py, so what you pick here is exactly what the compose
scripts will render afterwards. No mockups.

WHY THE HERO HAS A "CLEAN" OPTION AT ALL: eBay's own picture standards discourage text,
borders and watermarks on a PRIMARY image, and the store is already running a live test on
exactly that question on dive-nav 158112804122. Both treatments are shown so it is a
deliberate pick rather than an accident of the last script someone copied.

    python brand_render_sheet.py
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import brand as B

OUT = B.HERE / "brand" / "render"
OUT.mkdir(parents=True, exist_ok=True)
IMG = B.HERE / "kit images"

PRODUCT = IMG / "_seat_0_crop.png"          # kayak seat, the newest listing
HOOK = "KAYAK SEAT WITH PADDED CUSHION"
PRICE = "$39.99"

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass


def label(d, x, y, s, size=30, fill=None, align="left"):
    B.draw_text(d, x, y, s, B.text(size, bold=True), fill or B.rgba(B.col("ink"), 255),
                0.01 * size, align)


def sheet_type():
    """Three fonts, SAME text at the SAME size, so the width difference is the point."""
    W, H = 1600, 1080
    img = Image.new("RGB", (W, H), B.col("deep")).convert("RGBA")
    d = ImageDraw.Draw(img)

    B.draw_text(d, 40, 34, "1. DISPLAY FONT", B.text(34, bold=True), B.rgba(B.col("gold"), 255), 0.8)
    B.draw_text(d, 40, 80, "Same words, same size, in all three. The winner becomes the "
                           "face of every headline, the wordmark, and the video end card.",
                B.text(26), B.rgba("#C7D9E6", 255))

    # One size for all three, chosen so the WIDEST face still fits its column.
    col_w, gap = 480, 40
    size = 96
    scratch = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    while size > 24:
        if all(scratch.textlength(B.WORDMARK, font=B.load(c, size)) <= col_w
               for c in B.DISPLAY_CANDIDATES):
            break
        size -= 2

    for i, cand in enumerate(B.DISPLAY_CANDIDATES):
        x = 40 + i * (col_w + gap)
        B.draw_text(d, x, 150, cand.replace(".ttf", ""), B.text(26, bold=True),
                    B.rgba(B.col("gold"), 255))
        B.draw_text(d, x, 200, B.WORDMARK, B.load(cand, size), B.rgba("#FFFFFF", 255),
                    size * -0.02)
        B.draw_text(d, x, 330, "KAYAK SEAT", B.load(cand, int(size * 0.62)),
                    B.rgba("#FFFFFF", 255), size * -0.02)
        B.draw_text(d, x, 440, B.PROMISE, B.text(30), B.rgba("#C7D9E6", 255))
        B.draw_text(d, x, 500, PRICE, B.load(cand, int(size * 0.5)),
                    B.rgba(B.col("gold"), 255))
        if i:
            d.line([(x - gap // 2, 150), (x - gap // 2, 560)], fill=B.rgba("#2A4A66", 255), width=2)

    B.draw_text(d, 40, 620, "At 96px the wordmark is the widest it gets. Note how much "
                            "wider the first face sets than the other two:",
                B.text(26), B.rgba("#C7D9E6", 255))
    for i, cand in enumerate(B.DISPLAY_CANDIDATES):
        w = scratch.textlength(B.WORDMARK, font=B.load(cand, 96))
        B.draw_text(d, 40, 670 + i * 44, f"{cand.replace('.ttf',''):30} {w:6.0f}px",
                    B.text(28), B.rgba("#FFFFFF", 255))

    B.draw_text(d, 40, 850, "Body text stays Arial / Liberation Sans, which are "
                            "metric-compatible, so body copy is already identical on both machines.",
                B.text(24), B.rgba("#8FA9BD", 255))
    B.draw_text(d, 40, 890, f"Promise line (also pickable):  " +
                "   /   ".join(B.PROMISE_OPTIONS), B.text(24), B.rgba("#8FA9BD", 255))

    img.convert("RGB").save(OUT / "1_type.png")
    return size


def hero(variant, signed):
    """One 1600x1600 hero frame in the given treatment."""
    W, H = B.SURFACES["ebay_image"]
    img = Image.new("RGB", (W, H), B.col("surface", variant)).convert("RGBA")
    strip = 0
    if signed:
        strip = 150
        d = ImageDraw.Draw(img)
        d.rectangle([0, H - strip, W, H], fill=B.rgba(B.col("deep", variant), 255))
    product = B.load_product(PRODUCT)
    box = B.fit_inside(product, int(W * 0.78), int((H - strip) * 0.78))
    B.paste_centered(img, box, W / 2, (H - strip) / 2)
    if signed:
        img = B.wordmark(img, 60, H - strip + 34, size=64, variant=variant)
        B.draw_text(ImageDraw.Draw(img), W - 60, H - strip + 52, B.PROMISE,
                    B.text(36, bold=True), B.rgba(B.col("on_dark", variant), 255), align="right")
    return img


def sheet_hero():
    """Palette x treatment. 2x2, each cell labelled."""
    cell, lab = 800, 46
    W = cell * 2
    H = (cell + lab) * 2
    img = Image.new("RGB", (W, H), (24, 30, 38)).convert("RGBA")
    d = ImageDraw.Draw(img)

    for row, variant in enumerate(("A", "B")):
        for cx, signed in enumerate((False, True)):
            x = cx * cell
            y = row * (cell + lab)
            name = B.PALETTES[variant]["label"]
            treat = "signed (slim footer)" if signed else "clean (no text at all)"
            label(d, x + 16, y + 10, f"{variant}. {name}   /   {treat}",
                  size=26, fill=B.rgba("#FFFFFF", 255))
            # hero() renders at full 1600x1600. Paste a DOWNSCALED copy, or the cell
            # silently shows only the top-left quadrant of the frame.
            img.paste(hero(variant, signed).resize((cell, cell), Image.LANCZOS).convert("RGB"),
                      (x, y + lab))

    img.convert("RGB").save(OUT / "2_hero.png")


def pin(variant):
    """One 1000x1500 pin. Deep bands, never teal: white on teal is 2.77:1 and fails."""
    W, H = B.SURFACES["pin"]
    img = Image.new("RGB", (W, H), B.col("surface", variant)).convert("RGBA")
    d = ImageDraw.Draw(img)

    fnt, size, tracking = B.role("title")
    lines = B.wrap(d, HOOK.upper(), fnt, W - 120, tracking, max_lines=3)
    head_h = 50 + len(lines) * int(size * 1.1)
    d.rectangle([0, 0, W, head_h], fill=B.rgba(B.col("deep", variant), 255))
    y = 34
    for ln in lines:
        B.draw_text(d, W / 2, y, ln, fnt, B.rgba(B.col("on_dark", variant), 255),
                    tracking, "center")
        y += int(size * 1.1)

    foot_h = 250
    foot_y = H - foot_h
    d.rectangle([0, foot_y, W, H], fill=B.rgba(B.col("gold", variant), 255))
    pf, _, pt = B.role("display")
    B.draw_text(d, W / 2, foot_y + 26, PRICE, pf, B.rgba(B.col("ink", variant), 255), pt, "center")
    B.draw_text(d, W / 2, foot_y + 150, "FREE SHIPPING  -  30 DAY RETURNS",
                B.text(34, bold=True), B.rgba(B.col("ink", variant), 255), align="center")
    B.draw_text(d, W / 2, foot_y + 200, B.PROMISE, B.text(28),
                B.rgba("#4A3A10", 255), align="center")

    top, bottom = head_h + 40, foot_y - 40
    product = B.fit_inside(B.load_product(PRODUCT), W - 130, bottom - top)
    B.paste_centered(img, product, W / 2, (top + bottom) / 2)
    return img


def sheet_pin():
    W = 500 * 2 + 40 * 3
    H = 60 + 44 + 750 + 30
    img = Image.new("RGB", (W, H), (24, 30, 38)).convert("RGBA")
    d = ImageDraw.Draw(img)
    B.draw_text(d, 40, 16, "3. PINTEREST PIN", B.text(30, bold=True),
                B.rgba(B.col("gold"), 255), 0.8)
    for i, variant in enumerate(("A", "B")):
        x = 40 + i * (500 + 40)
        label(d, x, 60, f"{variant}. {B.PALETTES[variant]['label']}", size=26,
              fill=B.rgba("#FFFFFF", 255))
        img.paste(pin(variant).resize((500, 750), Image.LANCZOS).convert("RGB"), (x, 104))
    img.convert("RGB").save(OUT / "3_pin.png")


def sheet_identity():
    """Profile art in both palettes plus the promise options."""
    W, H = 1600, 1010
    img = Image.new("RGB", (W, H), (24, 30, 38)).convert("RGBA")
    d = ImageDraw.Draw(img)
    B.draw_text(d, 40, 16, "4. PROFILE ART", B.text(30, bold=True),
                B.rgba(B.col("gold"), 255), 0.8)
    B.draw_text(d, 40, 62, "The account has NO eBay Store subscription, so there is no "
                           "billboard, no store logo and no storefront page. The profile PHOTO "
                           "is the only eBay profile surface. The banner art is reused as the "
                           "Pinterest cover instead.", B.text(24), B.rgba("#C7D9E6", 255))

    for i, variant in enumerate(("A", "B")):
        x = 40 + i * 360
        label(d, x, 140, f"{variant}. {B.PALETTES[variant]['label']}", size=26,
              fill=B.rgba("#FFFFFF", 255))
        av = B.horizon(800, 800, variant)
        av = B.add_waves(av, [
            (500, 26, 2.0, 0.4, "teal", 150),
            (545, 30, 1.6, 2.1, "sea", 170),
            (515, 14, 3.0, 1.0, "on_dark", 55),
            (600, 34, 1.3, 3.4, "deep", 200),
        ], variant)
        av = B.wordmark(av, 400, 300, size=104, align="center", underline=True, variant=variant)
        img.paste(av.resize((320, 320), Image.LANCZOS).convert("RGB"), (x, 180))

    label(d, 800, 140, "Pinterest cover (legacy billboard art, 1600x400)", size=26,
          fill=B.rgba("#FFFFFF", 255))
    bb = B.horizon(1600, 400, "A", sun_at=(0.86, 0.34), sun_r=66)
    bb = B.add_waves(bb, [
        (250, 20, 2.2, 0.3, "teal", 150),
        (285, 24, 1.7, 2.0, "sea", 170),
        (330, 26, 1.4, 3.2, "deep", 200),
    ], "A")
    bb = B.wordmark(bb, 80, 90, size=104, variant="A")
    B.draw_text(ImageDraw.Draw(bb), 84, 250, "beach / water / outdoor / ready-to-go gear",
                B.text(36, bold=True), B.rgba("#E9F6FF", 255))
    img.paste(bb.resize((760, 190), Image.LANCZOS).convert("RGB"), (800, 180))

    label(d, 40, 560, "PROMISE LINE. This goes FIRST on every surface, above the "
                      "per-listing guarantee.", size=28, fill=B.rgba(B.col("gold"), 255))
    for i, opt in enumerate(B.PROMISE_OPTIONS):
        y = 620 + i * 76
        d.rectangle([40, y, 1560, y + 60], fill=B.rgba("#12324A", 255))
        B.draw_text(d, 60, y + 10, f"{i + 1}.", B.text(32, bold=True), B.rgba(B.col("gold"), 255))
        B.draw_text(d, 110, y + 6, opt, B.display(46), B.rgba("#FFFFFF", 255), -0.9)

    B.draw_text(d, 40, 880, "Per-listing guarantee (Clear-View, Stay-Dry, ...) becomes the "
                            "sub-line under this, and the eleven names decay instead of being "
                            "renamed in a batch.", B.text(24), B.rgba("#8FA9BD", 255))

    img.convert("RGB").save(OUT / "4_identity.png")


if __name__ == "__main__":
    if not PRODUCT.exists():
        sys.exit(f"missing product frame {PRODUCT}")
    s = sheet_type()
    sheet_hero()
    sheet_pin()
    sheet_identity()
    print(f"wordmark comparison size: {s}px")
    for p in sorted(OUT.glob("*.png")):
        print(f"  {p.name:18} {Image.open(p).size}  {p.stat().st_size // 1024} KB")
    print(f"\n{OUT}")
