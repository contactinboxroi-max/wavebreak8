#!/usr/bin/env python3
"""etsy_design.py - build one Etsy printable: the print sheets (PDF) and the listing cover.

    python etsy_design.py --set hanukkah-gift-tags

One design system, several versions that differ only in palette and wording, so a batch looks like
a family instead of ten unrelated files. Every shape is drawn here: no stock art, no AI images.
The cover shows the tag that ships, never a mock-up of something the buyer does not receive.
"""
import sys
from itertools import product
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).parent
FONTS = Path("C:/Windows/Fonts")
OUT = HERE / "product data" / "etsy"
DPI = 300
LETTER = (2550, 3300)
A4 = (2480, 3508)
TAG = (600, 1050)

PALETTES = {
    "ivory-navy": {"paper": (252, 250, 244), "ink": (27, 58, 107), "accent": (176, 141, 63)},
    "ivory-gold": {"paper": (252, 250, 244), "ink": (86, 67, 32), "accent": (176, 141, 63)},
    "white-sage": {"paper": (255, 255, 255), "ink": (54, 70, 58), "accent": (139, 155, 128)},
    "white-slate": {"paper": (255, 255, 255), "ink": (44, 52, 64), "accent": (150, 158, 168)},
}

WORDING = {
    "hanukkah": ("HAPPY HANUKKAH", "To", "From"),
    "nights": ("EIGHT NIGHTS", "To", "From"),
    "gift": ("A LITTLE GIFT", "To", "From"),
}
HEBREW = "\u05d7\u05e0\u05d5\u05db\u05d4"   # chanukah, in Hebrew


def font(names, size):
    for n in names:
        p = FONTS / n
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def serif(size):
    return font(["georgia.ttf", "times.ttf"], size)


def serif_italic(size):
    return font(["georgiai.ttf", "timesi.ttf"], size)


def serif_bold(size):
    return font(["georgiab.ttf", "timesbd.ttf"], size)


def sans(size):
    return font(["segoeui.ttf", "arial.ttf"], size)


def sans_light(size):
    return font(["segoeuil.ttf", "segoeui.ttf"], size)


def hebrew(size):
    return font(["david.ttf", "gisha.ttf", "frank.ttf"], size)


def tracked(d, text, ft, fill, y, cx=None, x=None, extra=6):
    """Text drawn with letter spacing, because Pillow has none."""
    widths = [d.textlength(ch, font=ft) for ch in text]
    total = sum(widths) + extra * max(len(text) - 1, 0)
    x0 = cx - total / 2 if cx is not None else x
    for ch, w in zip(text, widths):
        d.text((x0, y), ch, font=ft, fill=fill)
        x0 += w + extra
    return total


# ------------------------------------------------------------------ motifs
def motif(d, cx, cy, w, h, kind, ink, gold, weight):
    if kind == "star":
        r = min(w, h) * 0.44
        up = [(cx, cy - r), (cx + r * 0.866, cy + r * 0.5), (cx - r * 0.866, cy + r * 0.5)]
        dn = [(cx, cy + r), (cx + r * 0.866, cy - r * 0.5), (cx - r * 0.866, cy - r * 0.5)]
        d.polygon(up, outline=ink, width=weight)
        d.polygon(dn, outline=ink, width=weight)
        d.ellipse([cx - weight, cy - weight, cx + weight, cy + weight], fill=gold)
    elif kind == "dreidel":
        top, mid, low = cy - h * 0.34, cy + h * 0.02, cy + h * 0.16
        d.polygon([(cx - w * 0.20, top), (cx + w * 0.20, top), (cx, low)], outline=ink, width=weight)
        d.rectangle([cx - w * 0.20, top - h * 0.12, cx + w * 0.20, top], outline=ink, width=weight)
        d.line([cx, top - h * 0.60, cx, top - h * 0.12], fill=ink, width=weight)
        d.line([cx - w * 0.08, mid, cx + w * 0.08, mid], fill=ink, width=weight)
        d.line([cx, mid - h * 0.06, cx, mid + h * 0.06], fill=ink, width=weight)
    elif kind == "menorah":
        base_w, foot = w * 0.86, cy + h * 0.46
        d.line([cx - base_w / 2, foot, cx + base_w / 2, foot], fill=ink, width=weight * 2)
        d.line([cx, cy - h * 0.30, cx, foot], fill=ink, width=weight)
        dx = base_w / 8.0
        for i in range(-4, 5):
            x = cx + i * dx
            top = cy - h * 0.44 if i == 0 else cy - h * 0.24
            d.line([x, top, x, foot - weight], fill=ink, width=weight)
            d.ellipse([x - weight, top - weight * 2.6, x + weight, top - weight * 0.6], fill=gold)
    elif kind == "candles":
        for i in range(9):
            x = cx - w * 0.40 + i * (w * 0.10)
            top = cy - h * 0.34 if i == 4 else cy - h * 0.16
            d.line([x, cy + h * 0.30, x, top], fill=ink, width=weight * 2)
            d.ellipse([x - weight, top - weight * 2.4, x + weight, top - weight * 0.4], fill=gold)
        d.line([cx - w * 0.44, cy + h * 0.30, cx + w * 0.44, cy + h * 0.30], fill=ink, width=weight * 2)


# ------------------------------------------------------------------ one tag
def draw_tag(size, kind, pal, key="hanukkah", with_hebrew=True):
    w, h = size
    img = Image.new("RGB", (w, h), pal["paper"])
    d = ImageDraw.Draw(img)
    ink, gold = pal["ink"], pal["accent"]
    outer, inner = int(w * 0.075), int(w * 0.105)
    d.rectangle([outer, outer, w - outer, h - outer], outline=ink, width=max(2, round(w * 0.0035)))
    d.rectangle([inner, inner, w - inner, h - inner], outline=gold, width=max(1, round(w * 0.0018)))

    # hole, ringed
    cy_hole, r = int(h * 0.085), int(w * 0.024)
    d.ellipse([w / 2 - r, cy_hole - r, w / 2 + r, cy_hole + r], outline=ink, width=max(2, r // 3))
    d.ellipse([w / 2 - r * 0.45, cy_hole - r * 0.45, w / 2 + r * 0.45, cy_hole + r * 0.45], fill=pal["paper"])

    if with_hebrew:
        fh = hebrew(int(w * 0.062))
        # Pillow here has no raqm, so it draws left to right and Hebrew comes out mirrored.
        # Reversing the string is the correct fix for unpointed Hebrew; check it on screen.
        shown = HEBREW[::-1]
        tw = d.textlength(shown, font=fh)
        d.text(((w - tw) / 2, int(h * 0.135)), shown, font=fh, fill=gold)

    motif(d, w // 2, int(h * 0.335), int(w * 0.40), int(w * 0.34), kind, ink, gold,
          max(4, round(w * 0.008)))

    # divider: a hairline with a diamond
    y = int(h * 0.545)
    half = int(w * 0.16)
    d.line([w // 2 - half, y, w // 2 + half, y], fill=gold, width=max(1, round(w * 0.0018)))
    dd = int(w * 0.012)
    d.polygon([(w // 2, y - dd), (w // 2 + dd, y), (w // 2, y + dd), (w // 2 - dd, y)], fill=gold)

    line1, to_word, from_word = WORDING[key]
    tracked(d, line1, sans(int(w * 0.050)), ink, int(h * 0.585), cx=w // 2, extra=int(w * 0.012))

    fy = int(h * 0.685)
    for label in (to_word, from_word):
        f = serif_italic(int(w * 0.058))
        d.text((int(w * 0.155), fy), label, font=f, fill=ink)
        lx = int(w * 0.155) + d.textlength(label, font=f) + int(w * 0.028)
        d.line([lx, fy + int(w * 0.062), w - int(w * 0.155), fy + int(w * 0.062)],
               fill=gold, width=max(1, round(w * 0.0018)))
        fy += int(h * 0.098)

    # foot: three small dots, the same rhythm everywhere
    for dx in (-int(w * 0.020), 0, int(w * 0.020)):
        d.ellipse([w / 2 + dx - 2, int(h * 0.925) - 2, w / 2 + dx + 2, int(h * 0.925) + 2], fill=gold)
    return img


def sheet(page, cols, rows, tag, kind, pal, key, margin=0.10):
    img = Image.new("RGB", page, pal["paper"])
    d = ImageDraw.Draw(img)
    tw, th = tag
    gapx, gapy = int(tw * 0.10), int(th * 0.10)
    bw, bh = cols * tw + (cols - 1) * gapx, rows * th + (rows - 1) * gapy
    x0, y0 = (page[0] - bw) // 2, (page[1] - bh) // 2
    grain = (232, 232, 232)
    for r in range(rows):
        for c in range(cols):
            x, y = x0 + c * (tw + gapx), y0 + r * (th + gapy)
            img.paste(draw_tag(tag, kind, pal, key), (x, y))
            for cx, cy, sx, sy in ((x, y, -1, -1), (x + tw, y, 1, -1), (x, y + th, -1, 1), (x + tw, y + th, 1, 1)):
                d.line([cx + sx * 26, cy, cx + sx * 7, cy], fill=grain, width=2)
                d.line([cx, cy + sy * 26, cx, cy + sy * 7], fill=grain, width=2)
    return img


def cover_pair(heroes, title, subtitle, note, out, size=2000):
    """Two tags side by side, so the cover shows a set rather than a single sheet."""
    bg = Image.new("RGB", (size, size), (244, 240, 232))
    bw, bh = int(size * 0.34), int(size * 0.52)
    sh_img = Image.new("L", (size, size), 0)
    placed = []
    for i, hero in enumerate(heroes[:2]):
        s = min(bw / hero.width, bh / hero.height)
        w, hh = int(hero.width * s), int(hero.height * s)
        x = int(size * 0.50 - w * 1.02) + i * int(w * 1.06)
        y = int(size * 0.23)
        ImageDraw.Draw(sh_img).rectangle([x + 12, y + 20, x + w + 12, y + hh + 20], fill=120)
        placed.append((hero.resize((w, hh), Image.LANCZOS), x, y))
    sh_img = sh_img.filter(ImageFilter.GaussianBlur(24))
    bg.paste(Image.new("RGB", (size, size), (120, 110, 96)), (0, 0), sh_img)
    for img, x, y in placed:
        bg.paste(img, (x, y))
    d = ImageDraw.Draw(bg)
    tracked(d, title, serif_bold(int(size * 0.040)), (38, 44, 54), int(size * 0.085),
            cx=size // 2, extra=int(size * 0.0015))
    d.line([size * 0.37, size * 0.155, size * 0.63, size * 0.155], fill=(176, 141, 63), width=3)
    tracked(d, subtitle, sans(int(size * 0.026)), (96, 102, 112), int(size * 0.815),
            cx=size // 2, extra=2)
    if note:
        tracked(d, note, sans_light(int(size * 0.021)), (132, 136, 144), int(size * 0.865),
                cx=size // 2, extra=1)
    bg.save(out, quality=93)


def build(name, palettes, key, kind, title, note):
    """One product: a sheet per palette, each in US Letter and A4, then the cover."""
    out = OUT / name
    out.mkdir(parents=True, exist_ok=True)
    pages = []
    for palette in palettes:
        pal = PALETTES[palette]
        pages.append(sheet(LETTER, 2, 3, TAG, kind, pal, key))
        pages.append(sheet(A4, 2, 3, TAG, kind, pal, key))
    pages[0].save(out / "print.pdf", save_all=True, append_images=pages[1:], resolution=DPI)
    heroes = [draw_tag((820, 1435), kind, PALETTES[p], key) for p in palettes]
    cover_pair(heroes, title, "Print at home. Instant download.", note, out / "cover.png")
    return out


def main(argv):
    sets = {
        "hanukkah-gift-tags": [
            ("hanukkah-navy-gold", ["ivory-navy", "ivory-gold"], "hanukkah", "star",
             "Hanukkah Gift Tags", "Twelve tags, two colourways. US Letter and A4."),
            ("eight-nights-sage", ["white-sage", "white-slate"], "nights", "candles",
             "Eight Nights Gift Tags", "Twelve tags, two colourways. US Letter and A4."),
        ],
    }
    want = "hanukkah-gift-tags"
    for i, a in enumerate(argv):
        if a == "--set":
            want = argv[i + 1]
    for name, palettes, key, kind, title, note in sets[want]:
        print(f"wrote {build(name, palettes, key, kind, title, note)}")


if __name__ == "__main__":
    main(sys.argv)
