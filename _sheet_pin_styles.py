#!/usr/bin/env python3
"""_sheet_pin_styles.py - contact sheet of the eight PRODUCTION pin styles.

Reads what compose_pin_images.py actually wrote, so the sheet shows the real output rather
than a re-render. If a style is broken, this shows it rather than hiding it.

    python _sheet_pin_styles.py [key]
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import brand as B
from brand_pin_styles import STYLES

KEY = sys.argv[1] if len(sys.argv) > 1 else "kayak-seat-kit"
OUT = B.HERE / "brand" / "render" / "P_production.png"
PINS = B.HERE / "kit images" / "pins"


def main():
    files = sorted(PINS.glob(f"{KEY}__P*.png"))
    if not files:
        sys.exit(f"no pins for {KEY}. Run compose_pin_images.py {KEY} --style ... first.")

    cell_w, cell_h, cols = 300, 450, 4
    rows = (len(files) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell_w + (cols + 1) * 20, 76 + rows * (cell_h + 34)),
                      "#181E26")
    d = ImageDraw.Draw(sheet)
    B.draw_text(d, 20, 14, f"PRODUCTION PIN STYLES  ({KEY}, {B.PALETTES[B.ACTIVE]['label']})",
                B.display(38), (255, 255, 255, 255), -0.8)

    for i, f in enumerate(files):
        style = f.stem.split("__")[1]
        r, c = divmod(i, cols)
        x = 20 + c * (cell_w + 20)
        y = 76 + r * (cell_h + 34)
        B.draw_text(d, x, y, style, B.display(26), B.rgb(B.col("gold")) + (255,), -0.5)
        B.draw_text(d, x + 62, y + 5, STYLES[style][0][:36], B.text(17), (199, 217, 230, 255))
        sheet.paste(Image.open(f).resize((cell_w, cell_h), Image.LANCZOS).convert("RGB"),
                    (x, y + 30))

    sheet.save(OUT)
    print(f"wrote {OUT}  {sheet.size}\n")

    # Report the band colours so a style that silently used the wrong palette is visible
    # here rather than only in the image.
    print(f"{'style':6} {'header px':<18} {'foot px':<18} promise")
    from brand_pin_styles import NO_PROMISE
    for f in files:
        style = f.stem.split("__")[1]
        im = Image.open(f).convert("RGB")
        head = im.getpixel((10, 10))
        foot = im.getpixel((10, 1490))
        print(f"{style:6} {str(head):<18} {str(foot):<18} "
              f"{'NO (by design)' if style in NO_PROMISE else 'yes'}")
    print(f"\nexpect header {B.col('deep')} or {B.col('gold')}, "
          f"foot {B.col('deep')} or {B.col('gold')} or white")


if __name__ == "__main__":
    main()
