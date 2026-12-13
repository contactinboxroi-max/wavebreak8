"""make_card.py: draw the Up Again Story card for the piece show-us-your-dog and check it.

    python brand/stories/up-again/show-us-your-dog/make_card.py            draw show-us-your-dog-2026-12-23.jpg beside this file, then check it
    python brand/stories/up-again/show-us-your-dog/make_card.py --check    check the existing file only

A Story card is 1080 by 1920 (a 9:16 picture; brand_post.py story turns the JPEG into a 5 second film). Under the words sits
Up Again's own hand drawn ink dog beside the steps (scene pair_sit of brand/carousels/up-again/art.py, read only): the brand's
drawn dog, not a follower's. No product, no link, no price. Colours, fonts, the word check and studio.SAFE are the carousel
maker's and studio's own. Nothing here posts."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "brand" / "reels"))
sys.path.insert(0, str(REPO / "brand" / "carousels" / "up-again"))
import art                             # noqa: E402
import make_cards as mc                # noqa: E402
from studio import SAFE, font          # noqa: E402

W, H = 1080, 1920
NAME = "show-us-your-dog-2026-12-23.jpg"
OUT = HERE / NAME
STORIES = REPO / "product data" / "brand_stories.json"

# (rows, font file, size, colour, space after the block)
BLOCKS = [
    (["Show us your dog", "on the steps."], mc.SERIF, 100, mc.INK, 70),
    (["Any steps, any bed."], mc.SERIF, 70, mc.DEEP, 90),
    (["Send a photo by message."], mc.SANS_BOLD, 48, mc.INK, 26),
    (["We ask before we share it."], mc.SANS, 44, mc.DEEP, 0),
]

# ---- the ink dog under the words: the carousel's own scene (brand/carousels/up-again/art.py), cut to a box ----
ART_SCENE = "pair_sit"
ART_CROP = (0, 745, 1080, 1130)   # the part of the 1080 by 1920 scene kept: the dog and the floor line he sits on
ART_WIDTH = 1080                  # the kept part drawn this wide on the card
ART_FADE = 70                     # the floor line fades out over this many px at each end
ART_GAP = 140                   # clear paper between the last word and the picture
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
    """Every word the card draws as (text, font, (x, y), fill), top left of each row."""
    d = ImageDraw.Draw(Image.new("RGB", (W, H)))
    items = []

    def put(text, f, y, fill):
        items.append((text, f, ((W - d.textlength(text, font=f)) / 2, y), fill))

    put("Up Again", font(mc.SANS_BOLD, 30), 112, mc.DEEP)
    y = 360
    for rows, name, size, fill, after in BLOCKS:
        f = font(name, size)
        for r in rows:
            put(r, f, y, fill)
            y += round(size * 1.22)
        y += after
    return items


def text_bottom():
    """The lowest pixel any word reaches."""
    d = ImageDraw.Draw(Image.new("RGB", (W, H)))
    return max(d.textbbox(xy, t, font=f)[3] for t, f, xy, _ in layout())


def render():
    im = Image.new("RGB", (W, H), mc.PAPER)
    d = ImageDraw.Draw(im)
    d.rectangle((W / 2 - 40, 176, W / 2 + 40, 180), fill=mc.WARM)
    for text, f, xy, fill in layout():
        d.text(xy, text, font=f, fill=fill)
    put_art(im, text_bottom())
    return im


def check(path=OUT):
    """Every reason this card may not go out, as a list (empty: it may)."""
    bad = []
    d = ImageDraw.Draw(Image.new("RGB", (W, H)))
    items = layout()
    said = " ".join(t for t, *_ in items)
    bad += mc.words_bad(said)
    for t, f, xy, _ in items:
        x0, y0, x1, y1 = d.textbbox(xy, t, font=f)
        if x0 < SAFE[0] or y0 < SAFE[1] or x1 > SAFE[2] or y1 > SAFE[3]:
            bad.append(f"{t[:30]!r} is outside studio.SAFE {SAFE}: box {(round(x0), round(y0), round(x1), round(y1))}")
    for word in ("http", "www", "link", "$", "price", "review", "rating", "tag", "prize", "win", "free"):
        if word in said.lower().split() or (word in ("$", "http", "www") and word in said.lower()):
            bad.append(f"stage 5 card carries {word!r}")
    ax0, ay0, ax1, ay1 = art_box(text_bottom())
    if ay1 > ART_BOTTOM or ay0 < text_bottom() + 30 or ax0 < 0 or ax1 > W:
        bad.append(f"picture {(ax0, ay0, ax1, ay1)} touches a word or the bottom {H - ART_BOTTOM} px")
    if not Path(path).exists():
        bad.append(f"{Path(path).name} is missing")
    else:
        with Image.open(path) as im:
            if im.size != (W, H):
                bad.append(f"{Path(path).name} is {im.size[0]} by {im.size[1]}, not {W} by {H}")
    if STORIES.exists():
        used = {x["card"] for v in json.loads(STORIES.read_text(encoding="utf-8")).values() for x in v}
        if NAME in used:
            bad.append(f"{NAME} is already in brand_stories.json")
    return bad


if __name__ == "__main__":
    if sys.argv[1:] != ["--check"]:
        render().save(OUT, quality=92)
        print(f"wrote {OUT.relative_to(REPO)}")
    for t, f, xy, _ in layout():
        print(f"  {t!r} at x {round(xy[0])}, y {round(xy[1])}")
    bad = check()
    print("picture box", art_box(text_bottom()), "words end at y", text_bottom())
    print("CHECK:", "ok" if not bad else bad)
    print(f"dash chr(8211) in words: {any(chr(8211) in t for t, *_ in layout())}; chr(8212): {any(chr(8212) in t for t, *_ in layout())}")
    print(f"file: {OUT.stat().st_size} bytes, {Image.open(OUT).size}")
    sys.exit(1 if bad else 0)
