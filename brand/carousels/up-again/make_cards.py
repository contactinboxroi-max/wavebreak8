"""make_cards.py: turn a piece's spec.json into 1080 by 1350 carousel cards in the Up Again look, and check them.

    python brand/carousels/up-again/make_cards.py <piece>   card-1.jpg.. and sheet.jpg beside spec.json; writes the piece's 4-cut.md
    python brand/carousels/up-again/make_cards.py --selftest

brand/carousels/up-again/<piece>/spec.json is a list of cards: {"text": ["one row", "another row"], "source": "where
the tip comes from"}; the last card carries "club": true (it then names Up Again Dog Club) and needs no source.
Colours are the Up Again page's (paper, deep, warm, ink); the headline is DM Serif Display, the small words Inter.

The check, run after making and again by carousel_post.py: 2 to 10 cards, each 1080 by 1350, every word drawn inside
studio.SAFE, no dash, no banned word, "ask your vet" on any card that says back, joint, arthritis, vet or pain, every
card but the last has a source, and the last card names Up Again Dog Club. Nothing here posts."""
import datetime as dt
import json
import re
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "brand" / "reels"))
sys.path.insert(0, str(REPO))
from studio import SAFE, font          # noqa: E402
import pieces                          # noqa: E402

BRAND = "up-again"
W, H = 1080, 1350
PAPER, DEEP, WARM, INK, SOFT = (247, 244, 238), (46, 58, 74), (164, 85, 31), (35, 42, 51), (102, 107, 115)
CLUB = "Up Again Dog Club"
DASHES = (chr(8211), chr(8212))
BANNED = re.compile(r"\b(cure[sd]?|curing|treat(?:s|ed|ing|ment)?|prevent(?:s|ed|ing)?|heal(?:s|ed|ing)?|medicine"
                    r"|arthritis|spine|hips?|back\s+injur(?:y|ies))\b", re.I)
HEALTH = re.compile(r"\b(back|joints?|arthritis|vet|pain)\b", re.I)
SERIF, SANS, SANS_BOLD = "DMSerifDisplay-Regular.ttf", "Inter-Regular.otf", "Inter-SemiBold.otf"


def words_bad(text):
    """Why these words may not go out, as a list (empty: they may)."""
    bad = [f"banned word {m.group(0)!r}" for m in BANNED.finditer(text)]
    if any(c in text for c in DASHES):
        bad.append("a dash")
    if HEALTH.search(text) and "ask your vet" not in " ".join(text.lower().split()):
        bad.append("health words (back, joint, arthritis, vet, pain) without 'ask your vet'")
    return bad


def centred(d, top, text, f, fill, shadow):
    y = top
    for row in text.split("\n"):
        w = d.textlength(row, font=f)
        if shadow:
            d.text((W / 2 - w / 2 + 3, y + 3), row, font=f, fill=(0, 0, 0, 170))
        d.text((W / 2 - w / 2, y), row, font=f, fill=fill)
        y += f.size + 10


def fit(im, w, h):
    k = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    return im.crop(((im.width - w) // 2, (im.height - h) // 2, (im.width - w) // 2 + w, (im.height - h) // 2 + h))


def shade(im, top, bottom):
    """Darken a soft band at the top (`top` px) and the bottom (`bottom` px), so white words read on any picture."""
    mask = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(mask)
    for y in range(top):
        d.line([(0, y), (W, y)], fill=round(150 * (1 - y / top)))
    for y in range(H - bottom, H):
        d.line([(0, y), (W, y)], fill=round(170 * (y - (H - bottom)) / bottom))
    return Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), im, mask)


def wrap(d, text, f, width):
    rows, cur = [], ""
    for word in text.split():
        if cur and d.textlength(cur + " " + word, font=f) > width:
            rows.append(cur)
            cur = word
        else:
            cur = (cur + " " + word).strip()
    return rows + [cur] if cur else rows


def layout(card, i, n):
    """Every word a card draws as (text, font, (x, y), fill), top left of each row."""
    d = ImageDraw.Draw(Image.new("RGB", (W, H)))
    left, _, right, _ = SAFE
    items = []

    def put(text, f, y, fill, x=None):
        items.append((text, f, ((W - d.textlength(text, font=f)) / 2 if x is None else x, y), fill))

    put("Up Again", font(SANS_BOLD, 30), 112, DEEP)
    num = f"{i}/{n}"
    put(num, font(SANS, 28), 114, SOFT, x=right - d.textlength(num, font=font(SANS, 28)))
    rows, club = card["text"], bool(card.get("club"))
    top, bottom = 240, 1000 if club else 1080
    for size in range(96, 47, -4):
        f = font(SERIF, size)
        step = round(size * 1.22)
        if max(d.textlength(r, font=f) for r in rows) <= right - left and step * len(rows) <= bottom - top:
            break
    y = top + (bottom - top - step * len(rows)) / 2
    for r in rows:
        put(r, f, y, INK)
        y += step
    if club:
        put(CLUB, font(SERIF, 66), 1040, WARM)
    src = str(card.get("source") or "").strip()
    if src:
        f = font(SANS, 30)
        lines = wrap(d, "Source: " + src, f, right - left)
        y = 1280 - 40 * len(lines)
        for r in lines:
            put(r, f, y, SOFT, x=left)
            y += 40
    return items


def render(card, i, n):
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    d.rectangle((W / 2 - 40, 176, W / 2 + 40, 180), fill=WARM)
    for text, f, xy, fill in layout(card, i, n):
        d.text(xy, text, font=f, fill=fill)
    return im


def check(cards, folder=None):
    """Every reason these cards may not go out, as a list (empty: they may). With a folder, the pictures there too."""
    bad = []
    n = len(cards)
    if not 2 <= n <= 10:
        bad.append(f"{n} cards: a carousel takes 2 to 10")
    d = ImageDraw.Draw(Image.new("RGB", (W, H)))
    for i, c in enumerate(cards, 1):
        if not (isinstance(c, dict) and isinstance(c.get("text"), list) and c["text"]
                and all(isinstance(x, str) and x.strip() for x in c["text"])):
            bad.append(f"card {i}: 'text' must be a list of rows")
            continue
        if not c.get("club") and not str(c.get("source") or "").strip():
            bad.append(f"card {i}: no source line")
        if c.get("club") and i != n:
            bad.append(f"card {i}: only the last card may carry the club")
        items = layout(c, i, n)
        said = " ".join(t for t, *_ in items)
        bad += [f"card {i}: {w}" for w in words_bad(said)]
        for t, f, xy, _ in items:
            x0, y0, x1, y1 = d.textbbox(xy, t, font=f)
            if x0 < SAFE[0] or y0 < SAFE[1] or x1 > SAFE[2] or y1 > SAFE[3]:
                bad.append(f"card {i}: {t[:30]!r} is outside studio.SAFE")
        if i == n and CLUB not in said:
            bad.append(f"card {i}: the last card must name {CLUB}")
        if len(wrap(d, "Source: " + str(c.get("source") or ""), font(SANS, 30), SAFE[2] - SAFE[0])) > 3:
            bad.append(f"card {i}: the source line is over 3 rows")
    if folder is not None:
        folder = Path(folder)
        spec = folder / "spec.json"
        for i in range(1, n + 1):
            f = folder / f"card-{i}.jpg"
            if not f.exists():
                bad.append(f"card-{i}.jpg is missing")
                continue
            with Image.open(f) as im:
                if im.size != (W, H):
                    bad.append(f"card-{i}.jpg is {im.size[0]} by {im.size[1]}, not {W} by {H}")
            if spec.exists() and f.stat().st_mtime < spec.stat().st_mtime - 1:
                bad.append(f"card-{i}.jpg is older than spec.json: make the cards again")
        bad += [f"{x.name} is left over from a longer spec" for x in folder.glob("card-*.jpg")
                if x.stem.split("-")[1].isdigit() and int(x.stem.split("-")[1]) > n]
    return bad


def make(folder):
    """Read folder/spec.json, check it, draw card-1.jpg.. and sheet.jpg, check the pictures. Returns the card count."""
    folder = Path(folder)
    cards = json.loads((folder / "spec.json").read_text(encoding="utf-8"))
    bad = check(cards)
    if bad:
        raise SystemExit("NOT MADE: " + "; ".join(bad))
    for old in folder.glob("card-*.jpg"):
        old.unlink()
    ims = []
    for i, c in enumerate(cards, 1):
        ims.append(render(c, i, len(cards)))
        ims[-1].save(folder / f"card-{i}.jpg", quality=92)
    sheet = Image.new("RGB", (270 * len(ims), 338), "white")
    for i, im in enumerate(ims):
        sheet.paste(im.resize((270, 338), Image.LANCZOS), (270 * i, 0))
    sheet.save(folder / "sheet.jpg", quality=85)
    bad = check(cards, folder)
    if bad:
        raise SystemExit("CHECK FAILED: " + "; ".join(bad))
    return len(cards)


def cut_text(piece, n):
    rel = f"brand/carousels/{BRAND}/{piece}"
    return (f"# 4. Cut: {piece}\n\nWritten by `brand/carousels/up-again/make_cards.py` on {dt.date.today().isoformat()}: "
            f"`{rel}/card-1.jpg` to `card-{n}.jpg`, {n} cards, contact sheet `{rel}/sheet.jpg`. The check ran on the "
            f"spec and the pictures: each card {W} by {H}, every word inside studio.SAFE, no dash, no banned word, "
            f"'ask your vet' on any card with a health word, a source on every card but the last, the last card names "
            f"{CLUB}. The tool's check passes.\n")


def main(piece):
    folder = HERE / piece
    n = make(folder)
    text = cut_text(piece, n)
    piece_dir = pieces.folder(BRAND, piece)
    if piece_dir.is_dir():
        (piece_dir / "4-cut.md").write_text(text, encoding="utf-8")
        print(f"wrote {piece_dir.relative_to(REPO)}/4-cut.md")
    else:
        print(f"no piece folder {piece_dir.relative_to(REPO)}: 4-cut.md would read:\n{text}")
    print(f"{n} cards in {folder.relative_to(REPO)}")


def selftest():
    ok = True

    def want(label, cond):
        nonlocal ok
        print(f"  {label} {'OK' if cond else 'FAIL'}")
        ok = ok and bool(cond)

    good = [{"text": ["Old dogs sleep best", "when the bed is easy to reach."], "source": "the Up Again page"},
            {"text": ["A low step beats a lift", "every single night."], "source": "owner's own words"},
            {"text": ["Come and meet the others."], "club": True}]
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        (d / "spec.json").write_text(json.dumps(good), encoding="utf-8")
        want("3 cards are made", make(d) == 3)
        sizes = [Image.open(d / f"card-{i}.jpg").size for i in (1, 2, 3)]
        want("each card is 1080 by 1350", sizes == [(W, H)] * 3)
        want("the check passes on the made cards", check(good, d) == [])

        def refused(cards):
            return check(cards) != []
        want("'prevents arthritis' is refused", refused([dict(good[0], text=["It prevents arthritis."])] + good[1:]))
        want("a dash is refused", refused([dict(good[0], text=["Old dogs " + DASHES[1] + " sleep"])] + good[1:]))
        want("'back' without 'ask your vet' is refused", refused([dict(good[0], text=["Lifting hurts your back."])] + good[1:]))
        want("'back' with 'ask your vet' passes", not refused([dict(good[0], text=["Sore back? Ask your vet."])] + good[1:]))
        want("a last card without the club is refused", refused(good[:2] + [{"text": ["Bye."], "source": "x"}]))
        want("a card with no source is refused", refused([{"text": ["No source here."]}] + good[1:]))
        want("one card is refused", refused(good[2:]))
        want("a row too wide for studio.SAFE is refused", refused([dict(good[0], text=["W" * 60])] + good[1:]))
        Image.new("RGB", (1080, 1080)).save(d / "card-2.jpg")
        want("a card of the wrong size is refused", check(good, d) != [])
    print("PASS" if ok else "FAIL")
    return ok


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(0 if selftest() else 1)
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
