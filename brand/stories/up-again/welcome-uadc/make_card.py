"""make_card.py: the Up Again welcome Story card (piece welcome-uadc), 1080 by 1920, in the carousel look.

    python brand/stories/up-again/welcome-uadc/make_card.py     writes welcome-uadc-2026-12-21.jpg beside this file and checks it

The check: size 1080 by 1920, every drawn word inside studio.SAFE, no dash, no banned word, no digit, no product
or link words. Nothing here posts."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "brand" / "reels"))
sys.path.insert(0, str(REPO / "brand" / "carousels" / "up-again"))
sys.path.insert(0, str(REPO))
from studio import SAFE, font                                                       # noqa: E402
from make_cards import PAPER, DEEP, WARM, INK, SOFT, SERIF, SANS, SANS_BOLD, words_bad   # noqa: E402

W, H = 1080, 1920
OUT = HERE / "welcome-uadc-2026-12-21.jpg"
PRODUCT_WORDS = ("steps", "link", "bio", "price", "shop", "buy now", "$", "ebay", "sale")

# (text, font file, max size, fill, gap before)
ROWS = [
    ("Welcome to the", SERIF, 72, INK, 0),
    ("Up Again Dog Club", SERIF, 112, WARM, 8),
    ("UADC for short.", SERIF, 64, INK, 18),
    ("For people with an old dog.", SANS_BOLD, 44, DEEP, 120),
    ("Nothing to buy.", SANS, 44, SOFT, 26),
    ("Reply with your dog's name and age.", SERIF, 60, INK, 150),
]
ASK_WRAP = ["Reply with your dog's", "name and age."]


def layout():
    d = ImageDraw.Draw(Image.new("RGB", (W, H)))
    left, _, right, _ = SAFE
    avail = right - left
    items = []
    rows = []
    for text, fname, size, fill, gap in ROWS:
        for part in (ASK_WRAP if text.startswith("Reply") else [text]):
            f = font(fname, size)
            while d.textlength(part, font=f) > avail and size > 30:
                size -= 2
                f = font(fname, size)
            rows.append((part, f, fill, gap if part == text or part == ASK_WRAP[0] else 6))
    y = 340
    head = font(SANS_BOLD, 34)
    items.append(("Up Again", head, ((W - d.textlength("Up Again", font=head)) / 2, 120), DEEP))
    for part, f, fill, gap in rows:
        y += gap
        items.append((part, f, ((W - d.textlength(part, font=f)) / 2, y), fill))
        y += round(f.size * 1.2)
    return items, y


def render():
    items, _ = layout()
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    d.rectangle((W / 2 - 40, 190, W / 2 + 40, 194), fill=WARM)
    for text, f, xy, fill in items:
        d.text(xy, text, font=f, fill=fill)
    return im


def check(path):
    bad = []
    im = Image.open(path)
    if im.size != (W, H):
        bad.append(f"size {im.size}")
    items, bottom = layout()
    d = ImageDraw.Draw(Image.new("RGB", (W, H)))
    for text, f, (x, y), _ in items:
        x0, y0, x1, y1 = d.textbbox((x, y), text, font=f)
        if x0 < SAFE[0] or y0 < SAFE[1] or x1 > SAFE[2] or y1 > SAFE[3]:
            bad.append(f"outside SAFE: {text!r} {(x0, y0, x1, y1)}")
    words = " ".join(t for t, *_ in items)
    bad += words_bad(words)
    bad += [f"product word {w!r}" for w in PRODUCT_WORDS if w in words.lower()]
    if any(c.isdigit() for c in words):
        bad.append("a digit (no figure on this card)")
    return bad, words, bottom


if __name__ == "__main__":
    render().save(OUT, quality=92)
    bad, words, bottom = check(OUT)
    print("size", Image.open(OUT).size, "safe", SAFE, "last row ends at y", bottom)
    print("words:", words)
    print("dash:", any(c in words for c in (chr(8211), chr(8212))))
    print("PROBLEMS:", bad if bad else "none")
    sys.exit(1 if bad else 0)
