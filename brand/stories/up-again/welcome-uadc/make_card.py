"""make_card.py: the Up Again welcome Story card (piece welcome-uadc), 1080 by 1920, in the carousel look.

    python brand/stories/up-again/welcome-uadc/make_card.py     writes welcome-uadc-2026-12-21.jpg beside this file and checks it

Under the words sits the carousel's hand drawn ink dog, smiling, sitting (scene sit_front_smile of
brand/carousels/up-again/art.py, read only). The check: size 1080 by 1920, every drawn word inside studio.SAFE, no dash,
no banned word, no digit, no product or link words, and the picture clear of every word and above the bottom 250 px.
Nothing here posts."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "brand" / "reels"))
sys.path.insert(0, str(REPO / "brand" / "carousels" / "up-again"))
sys.path.insert(0, str(REPO))
import art                                                                          # noqa: E402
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
    ("For people with an old dog.", SANS_BOLD, 44, DEEP, 80),
    ("Nothing to buy.", SANS, 44, SOFT, 26),
    ("Reply with your dog's name and age.", SERIF, 60, INK, 80),
]
ASK_WRAP = ["Reply with your dog's", "name and age."]


# ---- the ink dog under the words: the carousel's own scene (brand/carousels/up-again/art.py), cut to a box ----
ART_SCENE = "sit_front_smile"
ART_CROP = (60, 630, 1020, 1250)   # the part of the 1080 by 1920 scene kept: the dog and the floor line he sits on
ART_WIDTH = 750                  # the kept part drawn this wide on the card
ART_FADE = 70                     # the floor line fades out over this many px at each end
ART_GAP = 50                    # clear paper between the last word and the picture
ART_BOTTOM = 1640                  # the picture ends above Instagram's reply bar (the bottom 250 px)


def art_box(text_bottom):
    """Where the picture sits: (x0, y0, x1, y1), centred, ART_GAP under the last word."""
    cx0, cy0, cx1, cy1 = ART_CROP
    h = round((cy1 - cy0) * ART_WIDTH / (cx1 - cx0))
    x0 = (W - ART_WIDTH) // 2
    y0 = round(text_bottom + ART_GAP)
    return x0, y0, x0 + ART_WIDTH, y0 + h


def put_art(im, text_bottom):
    """The ink dog laid on the paper by multiply, the floor line faded at both ends."""
    x0, y0, x1, y1 = art_box(text_bottom)
    pic = art.get(ART_SCENE).crop(ART_CROP).resize((x1 - x0, y1 - y0), Image.LANCZOS)
    p = np.asarray(pic, np.float32)
    a = np.clip((np.abs(p - np.array(art.PAPER, np.float32)).max(2) - 6) / 24, 0, 1)   # only the drawn marks, not the rig's paper grain
    m = np.ones(pic.width, np.float32)
    k = min(ART_FADE, pic.width // 2)
    m[:k] = np.linspace(0, 1, k)
    m[-k:] = np.linspace(1, 0, k)
    a = a * m[None, :]
    base = np.asarray(im.crop((x0, y0, x1, y1)), np.float32)
    lay = base * (p / np.array(art.PAPER, np.float32))
    out = base + (lay - base) * a[..., None]
    im.paste(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)), (x0, y0))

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


def text_bottom():
    """The lowest pixel any word reaches."""
    items, _ = layout()
    d = ImageDraw.Draw(Image.new("RGB", (W, H)))
    return max(d.textbbox(xy, t, font=f)[3] for t, f, xy, _ in items)


def render():
    items, _ = layout()
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    d.rectangle((W / 2 - 40, 190, W / 2 + 40, 194), fill=WARM)
    for text, f, xy, fill in items:
        d.text(xy, text, font=f, fill=fill)
    put_art(im, text_bottom())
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
    ax0, ay0, ax1, ay1 = art_box(text_bottom())
    if ay1 > ART_BOTTOM or ay0 < text_bottom() + 30 or ax0 < 0 or ax1 > W:
        bad.append(f"picture {(ax0, ay0, ax1, ay1)} touches a word or the bottom {H - ART_BOTTOM} px")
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
    print("picture box", art_box(text_bottom()), "words end at y", text_bottom())
    print("dash:", any(c in words for c in (chr(8211), chr(8212))))
    print("PROBLEMS:", bad if bad else "none")
    sys.exit(1 if bad else 0)
