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


LINUX_FONTS = Path("/usr/share/fonts/truetype/freefont")   # the cloud session has these, not the Windows set


def font(names, size):
    for n in names:
        p = FONTS / n if "/" not in n else Path(n)
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def _free(name):
    return str(LINUX_FONTS / name)


def serif(size):
    return font(["georgia.ttf", "times.ttf", _free("FreeSerif.ttf")], size)


def serif_italic(size):
    return font(["georgiai.ttf", "timesi.ttf", _free("FreeSerifItalic.ttf")], size)


def serif_bold(size):
    return font(["georgiab.ttf", "timesbd.ttf", _free("FreeSerifBold.ttf")], size)


def sans(size):
    return font(["segoeui.ttf", "arial.ttf", _free("FreeSans.ttf")], size)


def sans_light(size):
    return font(["segoeuil.ttf", "segoeui.ttf", _free("FreeSans.ttf")], size)


def hebrew(size):
    return font(["david.ttf", "gisha.ttf", "frank.ttf", _free("FreeSerif.ttf")], size)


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
        # a spinning top: short handle, capped head, tapered body, a letter on the face
        top, point = cy - h * 0.18, cy + h * 0.44
        d.polygon([(cx - w * 0.26, top), (cx + w * 0.26, top), (cx + w * 0.15, cy + h * 0.26),
                   (cx, point), (cx - w * 0.15, cy + h * 0.26)], outline=ink, width=weight)
        d.rectangle([cx - w * 0.26, top - h * 0.16, cx + w * 0.26, top], outline=ink, width=weight)
        d.line([cx, top - h * 0.34, cx, top - h * 0.16], fill=ink, width=weight)
        fn = hebrew(int(w * 0.20))
        letter = "\u05e0"
        tw = d.textlength(letter, font=fn)
        d.text((cx - tw / 2, cy - h * 0.10), letter, font=fn, fill=gold)
    elif kind == "gift":
        bw, bh = w * 0.60, h * 0.48
        x0, x1 = cx - bw / 2, cx + bw / 2
        y0, y1 = cy - bh / 2 + h * 0.10, cy + bh / 2 + h * 0.10
        d.rectangle([x0, y0, x1, y1], outline=ink, width=weight)
        d.rectangle([x0 - weight * 2, y0 - h * 0.13, x1 + weight * 2, y0], outline=ink, width=weight)
        d.line([cx, y0 - h * 0.13, cx, y1], fill=gold, width=max(2, weight))
        bow = y0 - h * 0.13
        d.ellipse([cx - w * 0.20, bow - h * 0.11, cx - w * 0.03, bow + h * 0.05], outline=gold, width=max(2, weight))
        d.ellipse([cx + w * 0.03, bow - h * 0.11, cx + w * 0.20, bow + h * 0.05], outline=gold, width=max(2, weight))
        d.ellipse([cx - w * 0.035, bow - h * 0.045, cx + w * 0.035, bow + h * 0.045], fill=gold)
    elif kind == "coin":
        r = min(w, h) * 0.42
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=ink, width=weight)
        r2 = r * 0.58
        up = [(cx, cy - r2), (cx + r2 * 0.866, cy + r2 * 0.5), (cx - r2 * 0.866, cy + r2 * 0.5)]
        dn = [(cx, cy + r2), (cx + r2 * 0.866, cy - r2 * 0.5), (cx - r2 * 0.866, cy - r2 * 0.5)]
        d.polygon(up, outline=gold, width=weight)
        d.polygon(dn, outline=gold, width=weight)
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
def draw_tag(size, kind, pal, key="hanukkah", with_hebrew=True, line=None):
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
    if line:
        line1 = line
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


# ------------------------------------------------------------------ the kit
LABEL = (750, 450)
CARD = (1500, 2100)
NUM = ["ONE", "TWO", "THREE", "FOUR", "FIVE", "SIX", "SEVEN", "EIGHT"]


def draw_label(size, kind, pal, key):
    """A wrap label: motif, greeting, one line for a name."""
    w, h = size
    img = Image.new("RGB", (w, h), pal["paper"])
    d = ImageDraw.Draw(img)
    ink, gold = pal["ink"], pal["accent"]
    d.rectangle([int(w * 0.03), int(h * 0.06), w - int(w * 0.03), h - int(h * 0.06)],
                outline=ink, width=max(2, int(w * 0.004)))
    d.rectangle([int(w * 0.045), int(h * 0.10), w - int(w * 0.045), h - int(h * 0.10)],
                outline=gold, width=1)
    motif(d, int(w * 0.20), h // 2, int(w * 0.20), int(h * 0.44), kind, ink, gold, max(3, int(w * 0.006)))
    tracked(d, WORDING[key][0], sans(int(h * 0.075)), ink, int(h * 0.26), x=int(w * 0.36),
            extra=int(w * 0.005))
    f = serif_italic(int(h * 0.11))
    d.text((int(w * 0.36), int(h * 0.50)), "To", font=f, fill=ink)
    lx = int(w * 0.36) + d.textlength("To", font=f) + int(w * 0.02)
    d.line([lx, int(h * 0.62), w - int(w * 0.10), int(h * 0.62)], fill=gold, width=1)
    return img


def draw_card(size, kind, pal, key):
    """A flat 5x7 note card: the front design, the back blank for writing."""
    w, h = size
    img = Image.new("RGB", (w, h), pal["paper"])
    d = ImageDraw.Draw(img)
    ink, gold = pal["ink"], pal["accent"]
    d.rectangle([int(w * 0.06), int(w * 0.045), w - int(w * 0.06), h - int(h * 0.032)],
                outline=ink, width=4)
    d.rectangle([int(w * 0.085), int(h * 0.065), w - int(w * 0.085), h - int(h * 0.047)],
                outline=gold, width=2)
    fh = hebrew(int(w * 0.05))
    shown = HEBREW[::-1]
    tw = d.textlength(shown, font=fh)
    d.text(((w - tw) / 2, int(h * 0.10)), shown, font=fh, fill=gold)
    motif(d, w // 2, int(h * 0.30), int(w * 0.30), int(h * 0.24), kind, ink, gold, 5)
    y = int(h * 0.46)
    half = int(w * 0.10)
    d.line([w // 2 - half, y, w // 2 + half, y], fill=gold, width=2)
    dd = int(w * 0.008)
    d.polygon([(w // 2, y - dd), (w // 2 + dd, y), (w // 2, y + dd), (w // 2 - dd, y)], fill=gold)
    tracked(d, WORDING[key][0], sans(int(w * 0.038)), ink, int(h * 0.495), cx=w // 2, extra=int(w * 0.010))
    f = serif_italic(int(w * 0.034))
    line = "Eight nights of light"
    tw = d.textlength(line, font=f)
    d.text(((w - tw) / 2, int(h * 0.545)), line, font=f, fill=ink)
    for dx in (-int(w * 0.015), 0, int(w * 0.015)):
        d.ellipse([w / 2 + dx - 2, int(h * 0.90), w / 2 + dx + 2, int(h * 0.90) + 4], fill=gold)
    return img


def compose(page, images, cols, rows, cell, paper):
    img = Image.new("RGB", page, paper)
    tw, th = cell
    gapx, gapy = int(tw * 0.10), int(th * 0.10)
    bw, bh = cols * tw + (cols - 1) * gapx, rows * th + (rows - 1) * gapy
    x0, y0 = (page[0] - bw) // 2, (page[1] - bh) // 2
    for i, im in enumerate(images):
        r, c = divmod(i, cols)
        img.paste(im, (x0 + c * (tw + gapx), y0 + r * (th + gapy)))
    return img


def draw_phone_page(page, pal, url="wavebreak8-card.pages.dev"):
    """The last page of every kit: how to send it as a link instead of printing it."""
    w, h = page
    img = Image.new("RGB", page, pal["paper"])
    d = ImageDraw.Draw(img)
    ink, gold = pal["ink"], pal["accent"]
    d.rectangle([int(w * 0.07), int(h * 0.05), w - int(w * 0.07), h - int(h * 0.05)],
                outline=ink, width=3)
    d.rectangle([int(w * 0.085), int(h * 0.062), w - int(w * 0.085), h - int(h * 0.062)],
                outline=gold, width=1)
    tracked(d, "SEND IT BY PHONE", sans(int(w * 0.028)), ink, int(h * 0.16), cx=w // 2,
            extra=int(w * 0.008))
    d.line([w * 0.32, int(h * 0.20), w * 0.68, int(h * 0.20)], fill=gold, width=2)
    steps = [("1", "Open this address in any browser", url),
             ("2", "Type the two names", "To and From"),
             ("3", "Copy the link and send it", "The card opens with confetti")]
    y = int(h * 0.30)
    for num, big, small in steps:
        d.ellipse([w * 0.16, y - 6, w * 0.16 + int(w * 0.05), y - 6 + int(w * 0.05)],
                  outline=gold, width=2)
        nf = sans(int(w * 0.024))
        nw = d.textlength(num, font=nf)
        d.text((w * 0.16 + int(w * 0.025) - nw / 2, y + int(w * 0.004)), num, font=nf, fill=gold)
        d.text((w * 0.24, y), big, font=serif_bold(int(w * 0.030)), fill=ink)
        d.text((w * 0.24, y + int(w * 0.042)), small, font=sans(int(w * 0.020)), fill=(104, 100, 92))
        y += int(h * 0.115)
    d.text((w * 0.16, int(h * 0.70)), "Or print the tags and write the names by hand.",
           font=serif_italic(int(w * 0.022)), fill=(104, 100, 92))
    for dx in (-int(w * 0.012), 0, int(w * 0.012)):
        d.ellipse([w / 2 + dx - 2, int(h * 0.90), w / 2 + dx + 2, int(h * 0.90) + 4], fill=gold)
    return img


def build_kit(slug, palette, key, kind, title):
    """One kit: eight numbered tags, eight labels and a card, each in US Letter and A4."""
    pal = PALETTES[palette]
    out = OUT / "kits" / slug
    out.mkdir(parents=True, exist_ok=True)
    pages = []
    for page in (LETTER, A4):
        first = [draw_tag(TAG, kind, pal, key, line=f"NIGHT {n}") for n in NUM[:4]]
        second = [draw_tag(TAG, kind, pal, key, line=f"NIGHT {n}") for n in NUM[4:]]
        labels = [draw_label(LABEL, kind, pal, key) for _ in range(8)]
        pages.append(compose(page, first, 2, 2, TAG, pal["paper"]))
        pages.append(compose(page, second, 2, 2, TAG, pal["paper"]))
        pages.append(compose(page, labels, 2, 4, LABEL, pal["paper"]))
        pages.append(compose(page, [draw_card(CARD, kind, pal, key)], 1, 1, CARD, pal["paper"]))
        pages.append(draw_phone_page(page, pal))
    pages[0].save(out / "print.pdf", save_all=True, append_images=pages[1:], resolution=DPI)
    heroes = [draw_tag((820, 1435), kind, pal, key, line="NIGHT ONE"),
              draw_tag((820, 1435), kind, pal, key, line="NIGHT EIGHT")]
    cover_pair(heroes, title, "Print at home. Instant download.",
               "Eight tags, eight labels, one card. US Letter and A4.", out / "cover.png")
    return out


KITS = [
    ("ivory-navy-star", "ivory-navy", "hanukkah", "star", "Hanukkah Wrap Kit, Navy"),
    ("ivory-gold-star", "ivory-gold", "hanukkah", "star", "Hanukkah Wrap Kit, Gold"),
    ("white-slate-dreidel", "white-slate", "nights", "dreidel", "Eight Nights Kit, Slate"),
    ("white-sage-dreidel", "white-sage", "hanukkah", "dreidel", "Hanukkah Kit, Sage"),
    ("ivory-navy-gift", "ivory-navy", "nights", "gift", "Eight Nights Kit, Navy"),
    ("ivory-gold-gift", "ivory-gold", "hanukkah", "gift", "Hanukkah Kit, Gold"),
    ("white-slate-coin", "white-slate", "hanukkah", "coin", "Hanukkah Kit, Gelt"),
    ("white-sage-coin", "white-sage", "nights", "coin", "Eight Nights Kit, Gelt"),
    ("ivory-navy-dreidel", "ivory-navy", "hanukkah", "dreidel", "Hanukkah Kit, Dreidel"),
    ("ivory-gold-nights", "ivory-gold", "nights", "star", "Eight Nights Kit, Gold"),
]


def main(argv):
    only = None
    for i, a in enumerate(argv):
        if a == "--only":
            only = argv[i + 1]
    for slug, palette, key, kind, title in KITS:
        if only and only != slug:
            continue
        print(f"wrote {build_kit(slug, palette, key, kind, title)}")


if __name__ == "__main__":
    main(sys.argv)
