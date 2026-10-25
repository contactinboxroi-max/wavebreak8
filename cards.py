#!/usr/bin/env python3
"""cards.py - the one eBay photo card every new listing and every photo fix uses.

WHY (audit 2026-10-25, owner "Yes all"). The live cards were drawn by one-off scripts, each in its
own layout: the product a small thumbnail in a corner, four or five ticks in 29 px type that reads
as 7 px on a phone, and back office lines under them ("the fabric the supplier's record
describes"). eBay shows a gallery photo about 380 px wide on a phone, so this card is built for
that size: the photo fills most of the frame, at most 3 ticks, every word at least 60 px of the
1600 px canvas (about 14 px on the phone), and every word through the shared copy check.

    import cards
    cards.value("kit images/x_hero.png", "9 HEAT LEVELS", ["4 timers", "60 x 30 cm", "US plug"],
                "In the pack: 1 pad, 1 controller", "kit images/x_value.png")

    python cards.py sample      # draws a sample beside the heating pad's live value card
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import autonomy
import brand as B

W = H = B.SURFACES["ebay_image"][0]
V = B.ACTIVE
HEAD_MAX, TICK_MAX, TICKS_MAX, FOOT_MAX = 22, 26, 3, 44


class CardError(ValueError):
    pass


def words_problems(head, ticks, foot):
    out = []
    if len(head) > HEAD_MAX:
        out.append(f"headline over {HEAD_MAX} characters: {head!r}")
    if len(ticks) > TICKS_MAX:
        out.append(f"{len(ticks)} ticks, at most {TICKS_MAX}: a phone cannot read more")
    out += [f"tick over {TICK_MAX} characters: {t!r}" for t in ticks if len(t) > TICK_MAX]
    if foot and len(foot) > FOOT_MAX:
        out.append(f"footer over {FOOT_MAX} characters: {foot!r}")
    text = "\n".join([head, *ticks, foot or ""])
    out += [why for _p, why in autonomy.copy_violations(text)]
    out += ["an en or em dash" for d in ("\u2013", "\u2014") if d in text]
    return out


def _photo(path, box_w, box_h):
    """The photo scaled to fill its box, on its own corner colour, never cropped."""
    src = Image.open(path).convert("RGB")
    s = min(box_w / src.width, box_h / src.height)
    im = src.resize((round(src.width * s), round(src.height * s)), Image.LANCZOS)
    panel = Image.new("RGB", (box_w, box_h), src.getpixel((4, 4)))
    panel.paste(im, ((box_w - im.width) // 2, (box_h - im.height) // 2))
    return panel


def value(photo, head, ticks, foot, out):
    """Headline band, the photo across the card, up to 3 short ticks, an in the pack band."""
    bad = words_problems(head, ticks, foot)
    if bad:
        raise CardError("; ".join(bad))
    deep, gold, white = B.col("deep", V), B.col("gold", V), B.col("on_dark", V)
    c = Image.new("RGB", (W, H), B.col("surface", V))
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 190], fill=deep)
    B.draw_text(d, W / 2, 34, head.upper(), B.display(120), white, -1.0, "center")
    photo_h = 1000 if ticks else 1230
    c.paste(_photo(photo, W - 80, photo_h), (40, 220))
    y = 220 + photo_h + 30
    if ticks:
        f = B.text(64, bold=True)
        widths = [B.text_width(d, t, f) + 90 for t in ticks]
        gap = 60
        x = (W - (sum(widths) + gap * (len(ticks) - 1))) / 2
        if x < 40:                                    # too wide for one row: one tick per row
            for i, t in enumerate(ticks):
                _tick(d, 120, y + i * 84, t, f, gold, deep)
        else:
            for t, w in zip(ticks, widths):
                _tick(d, x, y, t, f, gold, deep)
                x += w + gap
    if foot:
        d.rectangle([0, H - 130, W, H], fill=deep)
        B.draw_text(d, W / 2, H - 108, foot, B.text(62, bold=True), white, 0, "center")
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    c.save(out)
    return out


def _tick(d, x, y, t, f, gold, ink):
    s = 50
    d.line([(x, y + s * 0.55), (x + s * 0.35, y + s * 0.9)], fill=gold, width=9)
    d.line([(x + s * 0.35, y + s * 0.9), (x + s, y + 4)], fill=gold, width=9)
    d.text((x + 76, y - 8), t, font=f, fill=ink)


def sample():
    here = Path(__file__).parent
    out = value(here / "kit images" / "heating_pad_9lvl_hero.png", "9 heat levels",
                ["4 timers", "60 x 30 cm", "US plug"], "In the pack: 1 pad, 1 controller",
                here / "kit images" / "_cards_sample.png")
    old = Image.open(here / "kit images" / "heating_pad_9lvl_value.png").convert("RGB")
    new = Image.open(out).convert("RGB")
    both = Image.new("RGB", (W * 2 + 40, H), "white")
    both.paste(old.resize((W, H)), (0, 0))
    both.paste(new, (W + 40, 0))
    both.save(here / "kit images" / "_cards_before_after.png")
    print("wrote kit images/_cards_before_after.png (left: live card, right: this card)")


if __name__ == "__main__":
    if sys.argv[1:] == ["sample"]:
        sample()
    else:
        print(__doc__)
