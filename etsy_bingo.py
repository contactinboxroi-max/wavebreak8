#!/usr/bin/env python3
"""etsy_bingo.py - a printable Hanukkah bingo set, 30 boards and a call list.

    python etsy_bingo.py --slug hanukkah-bingo-navy

Same design system as the kits: same paper, borders, fonts and gold rules. Text on the squares,
not pictures, so nothing can print wrong and nothing has to be illustrated.
"""
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import etsy_design as D
import etsy_images as I

OUT = D.OUT / "games"
BOARD = (900, 1100)
LETTER, A4 = D.LETTER, D.A4

POOL = ["menorah", "dreidel", "gelt", "sufganiyah", "latkes", "candles", "shamash", "star",
        "oil jug", "presents", "eight nights", "blessings", "hanukkiah", "wick", "wax", "blue",
        "gold", "family", "songs", "window", "sweetness", "fried", "matches", "spinning",
        "gifts", "light", "miracle", "temple", "Maccabees", "Jerusalem"]


def wrap(d, text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def board(items, pal, number):
    w, h = BOARD
    img = Image.new("RGB", (w, h), pal["paper"])
    d = ImageDraw.Draw(img)
    ink, gold = pal["ink"], pal["accent"]
    d.rectangle([int(w * 0.03), int(h * 0.02), w - int(w * 0.03), h - int(h * 0.02)],
                outline=ink, width=max(2, int(w * 0.004)))
    d.rectangle([int(w * 0.045), int(h * 0.032), w - int(w * 0.045), h - int(h * 0.032)],
                outline=gold, width=2)
    D.tracked(d, "HANUKKAH BINGO", D.sans(int(w * 0.042)), ink, int(h * 0.048), cx=w // 2,
              extra=int(w * 0.008))
    D.tracked(d, "CARD " + str(number), D.sans(int(w * 0.022)), gold, int(h * 0.098), cx=w // 2,
              extra=int(w * 0.005))
    top, bottom = int(h * 0.15), int(h * 0.93)
    left, right = int(w * 0.08), w - int(w * 0.08)
    cw, ch = (right - left) / 5, (bottom - top) / 5
    font = D.serif(int(cw * 0.20))
    for r in range(5):
        for c in range(5):
            x0, y0 = left + c * cw, top + r * ch
            d.rectangle([x0, y0, x0 + cw, y0 + ch], outline=ink, width=2)
            idx = r * 5 + c
            label = "FREE" if idx == 12 else items[idx if idx < 12 else idx - 1]
            lines = wrap(d, label, font, cw * 0.86)
            ty = y0 + ch / 2 - len(lines) * font.size * 0.62
            for line in lines:
                tw = d.textlength(line, font=font)
                d.text((x0 + cw / 2 - tw / 2, ty), line, font=font, fill=(gold if idx == 12 else ink))
                ty += font.size * 1.18
    return img


def call_list(pal, seed=0):
    w, h = LETTER
    img = Image.new("RGB", (w, h), pal["paper"])
    d = ImageDraw.Draw(img)
    ink, gold = pal["ink"], pal["accent"]
    d.rectangle([int(w * 0.07), int(h * 0.05), w - int(w * 0.07), h - int(h * 0.05)], outline=ink, width=3)
    D.tracked(d, "CALL LIST", D.sans(int(w * 0.032)), ink, int(h * 0.10), cx=w // 2, extra=int(w * 0.008))
    d.line([w * 0.35, int(h * 0.155), w * 0.65, int(h * 0.155)], fill=gold, width=2)
    font = D.serif(int(w * 0.022))
    per_col = 10
    for i, item in enumerate(POOL):
        col, row = divmod(i, per_col)
        x = w * 0.12 + col * w * 0.21
        y = h * 0.22 + row * h * 0.065
        d.ellipse([x - 6, y + 14, x, y + 20], fill=gold)
        d.text((x + 14, y), item, font=font, fill=ink)
    d.text((w * 0.12, h * 0.90), "Cut out the call list, or tick each square as you call it.",
           font=D.serif_italic(int(w * 0.019)), fill=(104, 100, 92))
    return img


def build(slug, palette, title, count=30):
    pal = D.PALETTES[palette]
    out = OUT / slug
    out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(7)
    boards = []
    for n in range(1, count + 1):
        items = rng.sample(POOL, 24)
        boards.append(board(items, pal, n))
    pages = [call_list(pal)]
    for size in (LETTER, A4):
        for i in range(0, len(boards), 2):
            pair = boards[i:i + 2]
            cell = (int(size[0] * 0.44), int(size[1] * 0.44))
            pages.append(D.compose(size, pair, len(pair), 1, cell, pal["paper"]))
    pages[0].save(out / "print.pdf", save_all=True, append_images=pages[1:], resolution=D.DPI)
    D.cover_pair([boards[0], boards[5]], title, "Print at home. Instant download.",
                 "30 cards and a call list. US Letter and A4.", out / "cover.png")
    return out


def main(argv):
    slug = "hanukkah-bingo-navy"
    if "--slug" in argv:
        slug = argv[argv.index("--slug") + 1]
    palettes = {"hanukkah-bingo-navy": ("ivory-navy", "Hanukkah Bingo, Navy"),
                "hanukkah-bingo-gold": ("ivory-gold", "Hanukkah Bingo, Gold"),
                "hanukkah-bingo-sage": ("white-sage", "Hanukkah Bingo, Sage")}
    palette, title = palettes.get(slug, ("ivory-navy", "Hanukkah Bingo"))
    print("wrote", build(slug, palette, title))


if __name__ == "__main__":
    main(sys.argv)
