#!/usr/bin/env python3
"""brand_locked.py - the CHOSEN system, rendered for final confirmation.

This is not an exploration board. Every decision here is already made and implemented in
brand.py. This sheet exists so the owner can see the whole system in one place and catch
anything that reads wrong before it goes live on 18 listings.

THE LOCKED DECISIONS (owner, 2026-09-19):
  palette    C  Sea glass          #E0F2F1 / #99F6E4 / #14B8A6 / #115E59 / #0F3D3A / #F59E0B
  hero       H1 for position 0, H10a+H10c hybrid for positions 1+
  pin        all eight under test, none chosen yet
  wordmark   W3a, lowercase with the gold rule
  promise    "The layer around your gear"

WHAT TO LOOK FOR, and it is a specific list rather than "does it look nice":
  1. Does the promise line fit under the card without crowding it?
  2. Does the product sit at a comfortable size, not touching the card edge?
  3. Does the gold read as an accent rather than as a warning colour?
  4. Does the avatar still work when it is CROPPED TO A CIRCLE? (eBay renders it as one.)
  5. Do the two hero templates read as the same store, or as two different ones?

    python brand_locked.py
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import brand as B
import brand_directions as R1

OUT = B.HERE / "brand" / "render"
IMG = B.HERE / "kit images"
PRODUCT = IMG / "_seat_0_crop.png"

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass


def row(y, h=40):
    return y


def main():
    if not PRODUCT.exists():
        sys.exit(f"missing product frame {PRODUCT}")

    V = B.ACTIVE
    print(B.describe(V))
    print(f"hero: brand.hero_clean + brand.hero_branded   pin: brand_pin_styles (8 under test)")
    print()

    cell = 520
    pad = 24
    W = pad * 3 + cell * 2
    H = 150 + cell + 190 + 130
    sheet = Image.new("RGB", (W, H), "#141A21").convert("RGBA")
    d = ImageDraw.Draw(sheet)

    B.draw_text(d, pad, 18, "THE LOCKED SYSTEM", B.display(46), (255, 255, 255, 255), -1.0)
    B.draw_text(d, pad, 74, f"palette C {B.PALETTES[V]['label']}   display {B.DISPLAY_FONT}   "
                            f"promise {B.PROMISE!r}", B.text(24), (147, 166, 184, 255))

    # ---- row 1: the two hero templates ----
    y = 130
    B.draw_text(d, pad, y, "1. hero_clean  (position 0)", B.text(26, bold=True),
                B.rgb(B.col("gold")) + (255,), 0.6)
    B.draw_text(d, pad + cell + pad, y, "2. hero_branded  (positions 1+)",
                B.text(26, bold=True), B.rgb(B.col("gold")) + (255,), 0.6)

    clean = B.hero_clean(PRODUCT).resize((cell, cell), Image.LANCZOS).convert("RGB")
    branded = B.hero_branded(PRODUCT).resize((cell, cell), Image.LANCZOS).convert("RGB")
    sheet.paste(clean, (pad, y + 36))
    sheet.paste(branded, (pad * 2 + cell, y + 36))

    # ---- row 2: profile art, including the CIRCLE CROP ----
    y2 = y + 36 + cell + 34
    B.draw_text(d, pad, y2, "3. avatar, square", B.text(26, bold=True),
                B.rgb(B.col("gold")) + (255,), 0.6)
    B.draw_text(d, pad + 190, y2, "4. avatar, CIRCLE CROP (how eBay shows it)",
                B.text(26, bold=True), B.rgb(B.col("gold")) + (255,), 0.6)
    B.draw_text(d, pad + 430, y2, "5. cover (Pinterest)", B.text(26, bold=True),
                B.rgb(B.col("gold")) + (255,), 0.6)

    import compose_brand_images as CBI
    av = CBI.avatar(V).convert("RGB").resize((170, 170), Image.LANCZOS)
    sheet.paste(av, (pad, y2 + 36))

    mask = Image.new("L", (170, 170), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 169, 169], fill=255)
    circ = Image.new("RGB", (170, 170), "#141A21")
    circ.paste(av, (0, 0), mask)
    sheet.paste(circ, (pad + 190, y2 + 36))

    cov = CBI.cover(V).convert("RGB").resize((300, 169), Image.LANCZOS)
    sheet.paste(cov, (pad + 430, y2 + 36))

    # ---- row 3: the wordmark and the palette, stated ----
    y3 = y2 + 36 + 170 + 26
    B.draw_text(d, pad, y3, "6. wordmark W3a", B.text(24, bold=True),
                B.rgb(B.col("gold")) + (255,), 0.6)
    wm = Image.new("RGB", (300, 90), B.col("deep", V))
    B.draw_text(ImageDraw.Draw(wm), 150, 18, B.WORDMARK, B.display(48),
                (255, 255, 255, 255), -1.0, "center")
    ImageDraw.Draw(wm).line([(100, 78), (200, 78)], fill=B.col("gold", V), width=4)
    sheet.paste(wm, (pad, y3 + 32))

    B.draw_text(d, pad + 330, y3, "7. palette", B.text(24, bold=True),
                B.rgb(B.col("gold")) + (255,), 0.6)
    sw = R1.swatch_row({k: B.col(k, V) for k in ("sky", "sky2", "teal", "sea", "deep", "gold")},
                       W - pad * 2 - 330, 40)
    sheet.paste(sw, (pad + 330, y3 + 40))

    sheet.convert("RGB").save(OUT / "LOCKED.png")
    print(f"wrote {OUT / 'LOCKED.png'}  {sheet.size}")

    # State the contrast figures rather than asserting them, since the whole palette choice
    # rests on them.
    print("\ncontrast on the chosen palette:")
    for fg, bg, label in (("on_dark", "deep", "white on deep (bands, footers)"),
                          ("ink", "gold", "ink on gold (price bands)"),
                          ("on_dark", "sea", "white on sea"),
                          ("ink", "surface", "ink on white (body copy)"),
                          ("on_dark", "teal", "white on teal (MUST FAIL, do not use)")):
        print(f"  {label:38} {contrast(B.col(fg, V), B.col(bg, V)):5.2f}:1")


def contrast(a, b):
    """WCAG relative-luminance contrast ratio between two hex colours."""
    def lum(h):
        def ch(v):
            v /= 255
            return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
        r, g, bl = B.rgb(h)
        return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(bl)
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


if __name__ == "__main__":
    main()
