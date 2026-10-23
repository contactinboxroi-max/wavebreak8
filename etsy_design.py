#!/usr/bin/env python3
"""etsy_design.py - build one Etsy printable: the print sheets (PDF) and the listing cover.

    python etsy_design.py tags --motif menorah --palette navy --out "product data/etsy/hanukkah-tags-01"

Everything is drawn here, so the origin of every shape is this file. No stock art, no AI images.
The PDF holds the US Letter sheet and the A4 sheet; the cover is a photo-style composition of the
sheet itself, never a mock-up of something the buyer does not receive.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).parent
FONTS = Path("C:/Windows/Fonts")
DPI = 300
LETTER = (2550, 3300)
A4 = (2480, 3508)

PALETTES = {
    "navy": {"ink": (27, 58, 107), "accent": (46, 94, 170), "gold": (201, 162, 39), "paper": (255, 255, 255)},
    "gold": {"ink": (92, 71, 27), "accent": (176, 141, 63), "gold": (176, 141, 63), "paper": (255, 255, 255)},
    "silver": {"ink": (58, 66, 78), "accent": (140, 153, 168), "gold": (140, 153, 168), "paper": (255, 255, 255)},
}


def font(names, size):
    for n in names:
        p = FONTS / n
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def serif(size):
    return font(["georgia.ttf", "times.ttf", "arial.ttf"], size)


def serif_bold(size):
    return font(["georgiab.ttf", "timesbd.ttf", "arialbd.ttf"], size)


def sans(size):
    return font(["segoeui.ttf", "arial.ttf"], size)


def sans_bold(size):
    return font(["segoeuib.ttf", "arialbd.ttf"], size)


# ------------------------------------------------------------------ motifs
def motif(draw, cx, cy, w, h, kind, color, weight=7):
    """A line motif drawn with shapes. Origin is this function.

    The menorah has NINE lights: eight nights plus the shamash, the centre candle raised above the
    others. Five branches would be a factual error a buyer would see at once.
    """
    gold = (201, 162, 39)
    if kind == "menorah":
        base_w = w * 0.92
        foot_y = cy + h / 2
        draw.rounded_rectangle([cx - base_w / 2, foot_y - weight * 2.2, cx + base_w / 2, foot_y],
                               radius=weight, fill=color)
        stem_top = cy - h / 2
        draw.line([cx, stem_top + h * 0.10, cx, foot_y - weight * 2], fill=color, width=weight)
        dx = base_w / 8.0
        for i in range(-4, 5):
            x = cx + i * dx
            top = stem_top if i == 0 else stem_top + h * 0.12
            bottom = stem_top + h * 0.46
            draw.line([x, top, x, bottom], fill=color, width=weight)
            draw.ellipse([x - weight * 1.1, top - weight * 2.6, x + weight * 1.1, top - weight * 0.4], fill=gold)
        draw.line([cx - base_w / 2 + dx, stem_top + h * 0.46, cx + base_w / 2 - dx, stem_top + h * 0.46],
                  fill=color, width=weight)
    elif kind == "dreidel":
        body = [(cx - w * 0.22, cy - h * 0.30), (cx + w * 0.22, cy - h * 0.30), (cx, cy + h * 0.12)]
        draw.polygon(body, outline=color, width=weight)
        draw.rectangle([cx - w * 0.22, cy - h * 0.44, cx + w * 0.22, cy - h * 0.30], outline=color, width=weight)
        draw.line([cx, cy - h * 0.62, cx, cy - h * 0.44], fill=color, width=weight)
        draw.line([cx - w * 0.10, cy - h * 0.02, cx + w * 0.10, cy - h * 0.02], fill=color, width=weight)
        draw.line([cx, cy - h * 0.12, cx, cy + h * 0.08], fill=color, width=weight)
    elif kind == "star":
        r = min(w, h) * 0.42
        up = [(cx, cy - r), (cx + r * 0.87, cy + r * 0.5), (cx - r * 0.87, cy + r * 0.5)]
        dn = [(cx, cy + r), (cx + r * 0.87, cy - r * 0.5), (cx - r * 0.87, cy - r * 0.5)]
        draw.polygon(up, outline=color, width=weight)
        draw.polygon(dn, outline=color, width=weight)
    elif kind == "candles":
        n = 9
        gap = w / (n + 1)
        for i in range(n):
            x = cx - w / 2 + gap * (i + 1)
            tall = 1.0 if i == 4 else 0.72
            hh = h * tall
            draw.line([x, cy + h / 2, x, cy + h / 2 - hh], fill=color, width=weight * 2)
            draw.ellipse([x - weight, cy + h / 2 - hh - weight * 3, x + weight, cy + h / 2 - hh - weight],
                         fill=gold)
        draw.line([cx - w / 2, cy + h / 2, cx + w / 2, cy + h / 2], fill=color, width=weight)


# ------------------------------------------------------------------ one tag
def draw_tag(size, kind, pal, line1="Happy Hanukkah", line2="To:", line3="From:"):
    w, h = size
    img = Image.new("RGB", (w, h), pal["paper"])
    d = ImageDraw.Draw(img)
    pad = int(w * 0.06)
    d.rounded_rectangle([pad, pad, w - pad, h - pad], radius=int(w * 0.05),
                        outline=pal["accent"], width=max(3, int(w * 0.006)))
    d.rounded_rectangle([pad * 1.6, pad * 1.6, w - pad * 1.6, h - pad * 1.6], radius=int(w * 0.04),
                        outline=pal["gold"], width=max(2, int(w * 0.003)))
    # hole
    r = int(w * 0.035)
    cy_hole = int(h * 0.10)
    d.ellipse([w // 2 - r, cy_hole - r, w // 2 + r, cy_hole + r], outline=pal["accent"], width=max(3, r // 5))
    mw, mh = int(w * 0.42), int(h * 0.26)
    motif(d, w // 2, int(h * 0.36), mw, mh, kind, pal["ink"], weight=max(4, int(w * 0.011)))
    f1 = serif(int(w * 0.085))
    f2 = sans(int(w * 0.058))
    tw = d.textlength(line1, font=f1)
    d.text(((w - tw) / 2, int(h * 0.55)), line1, font=f1, fill=pal["ink"])
    y = int(h * 0.68)
    for label in (line2, line3):
        d.text((int(w * 0.18), y), label, font=f2, fill=pal["ink"])
        lx = int(w * 0.18) + d.textlength(label, font=f2) + int(w * 0.02)
        d.line([lx, y + int(w * 0.07), w - int(w * 0.18), y + int(w * 0.07)], fill=pal["accent"], width=2)
        y += int(h * 0.12)
    return img


def sheet(page, cols, rows, tag, kind, pal, margin_ratio=0.075, gap_ratio=0.05):
    img = Image.new("RGB", page, pal["paper"])
    d = ImageDraw.Draw(img)
    mx, my = int(page[0] * margin_ratio), int(page[1] * margin_ratio)
    tw, th = tag
    gapx = int(tw * gap_ratio)
    gapy = int(th * gap_ratio)
    block_w = cols * tw + (cols - 1) * gapx
    block_h = rows * th + (rows - 1) * gapy
    x0 = (page[0] - block_w) // 2
    y0 = (page[1] - block_h) // 2
    for r in range(rows):
        for c in range(cols):
            t = draw_tag(tag, kind, pal)
            img.paste(t, (x0 + c * (tw + gapx), y0 + r * (th + gapy)))
    # crop marks on the outer corners of the block
    for x, y in ((x0, y0), (x0 + block_w, y0), (x0, y0 + block_h), (x0 + block_w, y0 + block_h)):
        d.line([x - 40, y, x - 10, y], fill=(180, 180, 180), width=3)
        d.line([x, y - 40, x, y - 10], fill=(180, 180, 180), width=3)
    return img


def cover(hero, title, subtitle, out, size=2000, note=""):
    """A listing cover: one large tag, its shadow, and the words. The tag shown is the tag sold."""
    bg = Image.new("RGB", (size, size), (243, 239, 231))
    box_w, box_h = int(size * 0.52), int(size * 0.60)
    scale = min(box_w / hero.width, box_h / hero.height)
    w, hh = int(hero.width * scale), int(hero.height * scale)
    x = (size - w) // 2
    y = int(size * 0.22)
    sh = Image.new("L", (size, size), 0)
    ImageDraw.Draw(sh).rounded_rectangle([x + 16, y + 26, x + w + 16, y + hh + 26], radius=18, fill=125)
    sh = sh.filter(ImageFilter.GaussianBlur(24))
    bg.paste(Image.new("RGB", (size, size), (120, 110, 96)), (0, 0), sh)
    s = hero.resize((w, hh), Image.LANCZOS)
    mask = Image.new("L", (w, hh), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, hh - 1], radius=14, fill=255)
    bg.paste(s, (x, y), mask)
    d = ImageDraw.Draw(bg)
    f1 = serif_bold(int(size * 0.050))
    f2 = sans(int(size * 0.027))
    f3 = sans(int(size * 0.022))
    tw = d.textlength(title, font=f1)
    d.text(((size - tw) / 2, int(size * 0.075)), title, font=f1, fill=(38, 44, 54))
    tw2 = d.textlength(subtitle, font=f2)
    d.text(((size - tw2) / 2, int(size * 0.845)), subtitle, font=f2, fill=(96, 102, 112))
    if note:
        tw3 = d.textlength(note, font=f3)
        d.text(((size - tw3) / 2, int(size * 0.895)), note, font=f3, fill=(128, 132, 140))
    bg.save(out, quality=92)


def main(argv):
    out = HERE / "product data" / "etsy" / "hanukkah-tags-01"
    kind, palname = "menorah", "navy"
    args = argv[1:]
    for i, a in enumerate(args):
        if a == "--out":
            out = Path(args[i + 1])
        if a == "--motif":
            kind = args[i + 1]
        if a == "--palette":
            palname = args[i + 1]
    pal = PALETTES[palname]
    tag = (600, 825)
    letter = sheet(LETTER, 2, 3, tag, kind, pal)
    a4 = sheet(A4, 2, 3, tag, kind, pal)
    out.mkdir(parents=True, exist_ok=True)
    letter.save(out / "print.pdf", save_all=True, append_images=[a4], resolution=DPI)
    hero = draw_tag((760, 1045), kind, pal)
    cover(hero, "Printable Hanukkah Gift Tags", "Print at home. Instant download.",
          out / "cover.png", note="Six tags. US Letter and A4.")
    print(f"wrote {out / 'print.pdf'} and {out / 'cover.png'}")


if __name__ == "__main__":
    main(sys.argv)
