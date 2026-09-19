#!/usr/bin/env python3
"""_sheet_reskin.py - BEFORE / AFTER for one re-skinned listing.

WHY: a re-skin is a live change to a listing that is already selling nothing, so the only
honest way to approve it is to SEE it. This puts the old frames beside the new ones, at the
same size, with the changed elements named.

    python _sheet_reskin.py kayak_seat
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import brand as B

HERE = Path(__file__).parent
IMG = HERE / "kit images"
OUT = HERE / "brand" / "render"


def frames_for(stem):
    """Which frames this listing has, discovered from the BACKUPS rather than hardcoded.

    THE FIRST VERSION HARDCODED ["hero", "value", "contents", "fit"], which is the kayak
    seat's set. The pliers have [hero, value, detail, colors], so the sheet reported two
    frames missing and crashed trying to draw the notice as multiline text. A sheet that
    only works for the listing it was written against is not a reusable tool.
    """
    out = []
    for p in sorted(IMG.glob(f"_backup_{stem}_*.png")):
        out.append(p.stem[len(f"_backup_{stem}_"):])
    return out


def main():
    stem = sys.argv[1] if len(sys.argv) > 1 else "kayak_seat"
    frames = frames_for(stem)
    if not frames:
        sys.exit(f"no backups found for {stem}. Nothing to compare against.")

    cell = 340
    pad = 22
    cols = len(frames)
    W = pad * (cols + 1) + cell * cols
    H = 150 + (cell + 52) * 2 + 40
    sheet = Image.new("RGB", (W, H), "#141A21").convert("RGBA")
    d = ImageDraw.Draw(sheet)

    B.draw_text(d, pad, 16, f"RE-SKIN: {stem}", B.display(44), (255, 255, 255, 255), -1.0)
    B.draw_text(d, pad, 70, "Top row: BEFORE (live now).   Bottom row: AFTER (would go live). "
                            "Same product, same claims, new brand system.",
                B.text(23), (147, 166, 184, 255))

    missing = []
    for row, (label, prefix) in enumerate((("BEFORE", "_backup_"), ("AFTER", ""))):
        y = 120 + row * (cell + 52)
        B.draw_text(d, pad, y, label, B.display(28),
                    B.rgb(B.col("gold")) + (255,), -0.6)
        for i, frame in enumerate(frames):
            p = IMG / f"{prefix}{stem}_{frame}.png"
            x = pad + i * (cell + pad)
            if not p.exists():
                missing.append(p.name)
                B.draw_text(d, x, y + 40, "missing", B.text(20), (200, 100, 100, 255))
                B.draw_text(d, x, y + 68, p.name, B.text(15), (200, 100, 100, 255))
                continue
            sheet.paste(Image.open(p).resize((cell, cell), Image.LANCZOS).convert("RGB"),
                        (x, y + 40))
            B.draw_text(d, x, y + cell + 46, frame, B.text(20), (199, 217, 230, 255))

    sheet.convert("RGB").save(OUT / f"RESKIN_{stem}.png")
    print(f"wrote {OUT / f'RESKIN_{stem}.png'}  {sheet.size}")
    if missing:
        print(f"missing frames: {missing}")

    # State the measurable differences rather than only showing them.
    print("\nwhat changed:")
    for frame in frames:
        old = IMG / f"_backup_{stem}_{frame}.png"
        new = IMG / f"{stem}_{frame}.png"
        if not (old.exists() and new.exists()):
            continue
        o = Image.open(old).convert("RGB")
        n = Image.open(new).convert("RGB")
        diff = sum(1 for a, b in zip(o.getdata(), n.getdata()) if a != b) / (o.width * o.height)
        print(f"  {frame:10} {diff * 100:5.1f}% of pixels differ")


if __name__ == "__main__":
    main()
