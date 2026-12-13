"""make_card.py: draw the Up Again Story card for the piece show-us-your-dog and check it.

    python brand/stories/up-again/show-us-your-dog/make_card.py            draw show-us-your-dog-2026-12-23.jpg beside this file, then check it
    python brand/stories/up-again/show-us-your-dog/make_card.py --check    check the existing file only

A Story card is 1080 by 1920 (a 9:16 picture; brand_post.py story turns the JPEG into a 5 second film). Words only, no product, no
link, no price, no dog picture. Colours, fonts, the word check and studio.SAFE are the carousel maker's and studio's own.
Nothing here posts."""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "brand" / "reels"))
sys.path.insert(0, str(REPO / "brand" / "carousels" / "up-again"))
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


def render():
    im = Image.new("RGB", (W, H), mc.PAPER)
    d = ImageDraw.Draw(im)
    d.rectangle((W / 2 - 40, 176, W / 2 + 40, 180), fill=mc.WARM)
    for text, f, xy, fill in layout():
        d.text(xy, text, font=f, fill=fill)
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
    print("CHECK:", "ok" if not bad else bad)
    print(f"dash chr(8211) in words: {any(chr(8211) in t for t, *_ in layout())}; chr(8212): {any(chr(8212) in t for t, *_ in layout())}")
    print(f"file: {OUT.stat().st_size} bytes, {Image.open(OUT).size}")
    sys.exit(1 if bad else 0)
