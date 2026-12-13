"""make_cards.py: turn a piece's spec.json into 1080 by 1350 carousel cards in the Up Again look, and check them.

    python brand/carousels/up-again/make_cards.py <piece>   card-1.jpg.. and sheet.jpg beside spec.json; writes the piece's 4-cut.md
    python brand/carousels/up-again/make_cards.py --selftest

brand/carousels/up-again/<piece>/spec.json is a list of cards. A card is one of two shapes.
  Words only (the first look): {"text": ["one row", "another row"], "source": "where the tip comes from"}.
  A designed card: any of
    "title"   the big serif words (a string, wrapped to fit, or a list of rows)
    "line"    one plain Inter line (or a few) under the title
    "note"    a small Inter line under that: the vet line goes here
    "kicker"  a small warm label above the title ("1. The bed")
    "art"     a picture from art.py ("steps_look": the ink dog, drawn once and kept in art/), or
              {"scene": "steps_look", "dy": 0, "zoom": 1.0} (dy moves it down, zoom shrinks or grows it) or {"photo": "buyer-bed-dogs", "focus": 0.5}: only the repo's real
              photos named in PHOTOS, each with its own plain label drawn on it
    "kind"    "cover" (a bigger picture and title; "badge": "4" puts the count in a warm disc), "number" (the title is a
              big figure on sand), "keep" (a checklist: "items": [...], and "send": the line saying who to send it to),
              "dark" (white words on the deep blue, no picture), or leave it out for the picture card
    "source"  where the tip comes from (every card but the last)
  The last card carries "club": true (it then names Up Again Dog Club) and needs no source.
Colours are the Up Again page's (paper, deep, warm, ink); the headline is DM Serif Display, the small words Inter.

The check, run after making and again by carousel_post.py: 2 to 10 cards, each 1080 by 1350, every word drawn inside
studio.SAFE and at least 30 px, no dash, no banned word, "ask your vet" on any card that says back, joint, arthritis,
vet or pain, every card but the last has a source, every picture is a known scene or photo, and the last card names Up
Again Dog Club. Nothing here posts."""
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
sys.path.insert(0, str(HERE))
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
SAND = (239, 229, 212)
LIGHT, LIGHT_SOFT = (236, 238, 241), (176, 183, 193)
MIN_PX = 30                                      # nothing drawn smaller: it has to read on a phone
KINDS = ("cover", "number", "keep", "dark")
DESIGNED = ("title", "line", "note", "kicker", "art", "kind", "items", "send", "badge")
PHOTOS = {                                       # the repo's real photos, each with its own plain label drawn on it
    "buyer-bed-dogs": ("cloudflare/upagain/public/img/buyer-bed-dogs.jpg", "A real home photo of these steps"),
    "buyer-chihuahua": ("cloudflare/upagain/public/img/buyer-chihuahua.jpg", "A buyer's own photo, from another store"),
    "steps-grey": ("cloudflare/upagain/public/img/steps-grey.jpg", None),
    "steps-beige": ("cloudflare/upagain/public/img/steps-beige.jpg", None),
    "steps-brown": ("cloudflare/upagain/public/img/steps-brown.jpg", None),
}
ART_TOP = 196                                    # a picture starts just under the rule


def words_bad(text):
    """Why these words may not go out, as a list (empty: they may)."""
    bad = [f"banned word {m.group(0)!r}" for m in BANNED.finditer(text)]
    if any(c in text for c in DASHES):
        bad.append("a dash")
    if HEALTH.search(text) and "ask your vet" not in " ".join(text.lower().split()):
        bad.append("health words (back, joint, arthritis, vet, pain) without 'ask your vet'")
    return bad


def wrap(d, text, f, width):
    rows, cur = [], ""
    for word in text.split():
        if cur and d.textlength(cur + " " + word, font=f) > width:
            rows.append(cur)
            cur = word
        else:
            cur = (cur + " " + word).strip()
    return rows + [cur] if cur else rows


def wrap_even(d, text, f, width):
    """The same rows as wrap, but as even as they can be made (no lonely last word)."""
    rows = wrap(d, text, f, width)
    if len(rows) < 2:
        return rows
    lo, hi = max(d.textlength(w, font=f) for w in text.split()), width
    while hi - lo > 4:
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if len(wrap(d, text, f, mid)) <= len(rows) else (mid, hi)
    return wrap(d, text, f, hi)


def blank():
    return ImageDraw.Draw(Image.new("RGB", (W, H)))


def pick(d, text, name, sizes, width, max_rows, pitch_k, fill):
    """Words as rows in the largest of `sizes` that fits `width` in at most `max_rows` rows: a block of
    (rows, font, fill, pitch). A list is taken as the rows themselves. None when no size fits."""
    for size in sizes:
        f = font(name, size)
        rows = list(text) if isinstance(text, list) else wrap_even(d, text, f, width)
        if len(rows) <= max_rows and max(d.textlength(r, font=f) for r in rows) <= width:
            return rows, f, fill, round(size * pitch_k)
    return None


def height(block):
    return len(block[0]) * block[3] if block else 0


def place(items, block, y, x=None):
    """Lay a block's rows from y, centred (or from x); returns the y below it."""
    d = blank()
    rows, f, fill, pitch = block
    for r in rows:
        items.append((r, f, ((W - d.textlength(r, font=f)) / 2 if x is None else x, y), fill))
        y += pitch
    return y


def source_rows(card, d, dark=False):
    src = str(card.get("source") or "").strip()
    return wrap(d, "Source: " + src, font(SANS, 30), SAFE[2] - SAFE[0]) if src else []


class Plan:
    """Everything a card draws: its background, its picture (spec, top, height), its decor (discs, bands, boxes) and
    every word as (text, font, (x, y), fill)."""

    def __init__(self, bg=PAPER, dark=False):
        self.bg, self.dark, self.items, self.art, self.decor = bg, dark, [], None, []


def header(plan, i, n):
    d = blank()
    ink, soft = (LIGHT, LIGHT_SOFT) if plan.dark else (DEEP, SOFT)
    plan.items.append(("Up Again", font(SANS_BOLD, 30), ((W - d.textlength("Up Again", font=font(SANS_BOLD, 30))) / 2, 112), ink))
    num = f"{i}/{n}"
    plan.items.append((num, font(SANS, 30), (SAFE[2] - d.textlength(num, font=font(SANS, 30)), 112), soft))


def footer(plan, rows):
    y = 1280 - 40 * len(rows)
    for r in rows:
        plan.items.append((r, font(SANS, 30), (SAFE[0], y), LIGHT_SOFT if plan.dark else SOFT))
        y += 40


def art_spec(card):
    a = card.get("art")
    if a is None:
        return None
    return {"scene": a} if isinstance(a, str) else dict(a)


def plan_text(card, i, n):
    """The first look: 1 to 11 rows of one size, centred, the source at the foot."""
    d = blank()
    plan = Plan()
    header(plan, i, n)
    left, _, right, _ = SAFE
    rows, club = card["text"], bool(card.get("club"))
    top, bottom = 240, 1000 if club else 1080
    for size in range(96, 47, -4):
        f = font(SERIF, size)
        step = round(size * 1.22)
        if max(d.textlength(r, font=f) for r in rows) <= right - left and step * len(rows) <= bottom - top:
            break
    y = top + (bottom - top - step * len(rows)) / 2
    for r in rows:
        plan.items.append((r, f, ((W - d.textlength(r, font=f)) / 2, y), INK))
        y += step
    if club:
        plan.items.append((CLUB, font(SERIF, 66), ((W - d.textlength(CLUB, font=font(SERIF, 66))) / 2, 1040), WARM))
    footer(plan, source_rows(card, d))
    return plan


def plan_picture(card, i, n, kind):
    """A picture on top, then a small warm label, the title, one plain line and a small note. cover: a bigger title
    and picture, and a count in a disc. A last (club) card puts the club's name between the picture and its words."""
    d = blank()
    plan = Plan()
    header(plan, i, n)
    width = SAFE[2] - SAFE[0]
    cover, club = kind == "cover", bool(card.get("club"))
    src = source_rows(card, d)
    limit = (1280 - 40 * len(src) - 28) if src else 1300
    art = art_spec(card)
    want = 700 if cover else 640
    least = 400 if cover else 340
    if art and art.get("photo"):
        least = 460                              # a real photo needs room to be seen: the words shrink first
    kick = card.get("kicker")
    tsizes = (108, 100, 92, 84, 76, 68, 60) if cover else (60, 56, 52, 48) if club else (84, 76, 70, 64, 58)
    found = None
    for tsize in tsizes:
        for lsize in ((46, 40, 36, 32) if cover else (42, 40, 36, 32)):
            tb = pick(d, card["title"], SERIF, [tsize], width, 3, 1.16, INK)
            lb = pick(d, card["line"], SANS, [lsize], width, 4, 1.36, (62, 70, 82)) if card.get("line") else None
            nb = pick(d, card["note"], SANS, [32], width, 3, 1.3, DEEP) if card.get("note") else None
            kb = ([kick], font(SANS_BOLD, 34), WARM, 46) if kick else None
            cb = ([CLUB], font(SERIF, 76), WARM, 86) if club else None
            if not tb or (card.get("line") and not lb) or (card.get("note") and not nb):
                continue
            text_h = sum(height(b) for b in (kb, cb, tb, lb, nb)) + 18 * bool(lb) + 12 * bool(nb) + 14 * bool(kb)
            ah = min(want, limit - ART_TOP - 26 - text_h) if art else 0
            if art and ah < least:
                continue
            found = (tb, lb, nb, kb, cb, text_h, ah)
            break
        if found:
            break
    if not found:
        raise ValueError("the words do not fit the card")
    tb, lb, nb, kb, cb, text_h, ah = found
    if art:
        plan.art = (art, ART_TOP, ah)
        y = ART_TOP + ah + 26
        if art.get("photo") and PHOTOS[art["photo"]][1]:
            plan.decor.append(("band", (0, ART_TOP + ah - 104, W, ART_TOP + ah), (20, 24, 30), 150))
            plan.items.append((PHOTOS[art["photo"]][1], font(SANS_BOLD, 32), (SAFE[0], ART_TOP + ah - 70), (255, 255, 255)))
    else:
        y = 230 + max(0, (limit - 230 - text_h)) / 2
    if kb:
        y = place(plan.items, kb, y) + 14
    if cb:
        y = place(plan.items, cb, y)
    y = place(plan.items, tb, y)
    if lb:
        y = place(plan.items, lb, y + 18)
    if nb:
        place(plan.items, nb, y + 12)
    if cover and card.get("badge"):
        r = 74
        cx, cy = SAFE[2] - r - 10, ART_TOP + r + 6
        plan.decor.append(("disc", (cx, cy), r, WARM))
        f = font(SERIF, 92)
        plan.items.append((str(card["badge"]), f, (cx - d.textlength(str(card["badge"]), font=f) / 2, cy - 58), (255, 255, 255)))
    footer(plan, src)
    return plan


def plan_number(card, i, n):
    """A big figure on sand: the title is the number, the line says what it is, a small picture below."""
    d = blank()
    plan = Plan(SAND)
    header(plan, i, n)
    width = SAFE[2] - SAFE[0]
    src = source_rows(card, d)
    limit = (1280 - 40 * len(src) - 28) if src else 1300
    art = art_spec(card)
    kick = card.get("kicker")
    tb = pick(d, card["title"], SERIF, range(210, 89, -6), width, 1, 1.16, DEEP) \
        or pick(d, card["title"], SERIF, range(150, 89, -6), width, 2, 1.16, DEEP)
    lb = pick(d, card["line"], SANS, [44, 40, 36], width, 4, 1.36, INK) if card.get("line") else None
    nb = pick(d, card["note"], SANS, [32], width, 3, 1.3, DEEP) if card.get("note") else None
    kb = ([kick], font(SANS_BOLD, 38), WARM, 52) if kick else None
    if not tb or (card.get("line") and not lb):
        raise ValueError("the words do not fit the card")
    text_h = sum(height(b) for b in (kb, tb, lb, nb)) + 24 * bool(lb) + 12 * bool(nb) + 16 * bool(kb)
    y = 240 if art else 230 + max(0, limit - 230 - text_h) / 2
    if kb:
        y = place(plan.items, kb, y) + 16
    y = place(plan.items, tb, y)
    if lb:
        y = place(plan.items, lb, y + 24)
    if nb:
        y = place(plan.items, nb, y + 12)
    if art:
        ah = min(520, limit - (y + 20))
        if ah < 260:
            raise ValueError("the words do not fit the card")
        plan.art = (art, y + 20, ah)
    footer(plan, src)
    return plan


def plan_keep(card, i, n):
    """A list to keep: a kicker, a title, boxes to tick with one plain line each, and who to send it to."""
    d = blank()
    plan = Plan(SAND)
    header(plan, i, n)
    left, _, right, _ = SAFE
    width = right - left
    src = source_rows(card, d)
    limit = (1280 - 40 * len(src) - 28) if src else 1300
    found = None
    for tsize in (84, 76, 70, 64, 58):
        tb = pick(d, card["title"], SERIF, [tsize], width, 2, 1.14, INK)
        for isize in (48, 46, 44, 42, 40, 38, 36, 34):
            f = font(SANS, isize)
            rows = [wrap_even(d, it, f, width - 84) for it in card["items"]]
            sb = pick(d, card["send"], SERIF, [50, 46, 42, 38], width, 3, 1.2, WARM) if card.get("send") else None
            gap = 30
            body = sum(max(len(r), 1) * round(isize * 1.34) for r in rows) + gap * (len(rows) - 1)
            total = 46 + 52 + height(tb) + 30 + body + (46 + height(sb) if sb else 0)
            if tb and (sb or not card.get("send")) and 236 + total <= limit and all(len(r) <= 2 for r in rows):
                found = (tb, f, isize, rows, sb, gap)
                break
        if found:
            break
    if not found:
        raise ValueError("the words do not fit the card")
    tb, f, isize, rows, sb, gap = found
    used = 46 + 52 + height(tb) + 30 + sum(max(len(r), 1) * round(isize * 1.34) for r in rows) + gap * (len(rows) - 1) \
        + (46 + height(sb) if sb else 0)
    gap += min(40, max(0, limit - 236 - used - 40) // max(len(rows), 1))      # spare room goes between the lines
    y = 236
    y = place(plan.items, ([card.get("kicker") or "Keep this"], font(SANS_BOLD, 34), WARM, 46), y) + 6
    y = place(plan.items, tb, y) + 30
    for r in rows:
        plan.decor.append(("box", (left, y + 2, 46), INK))
        for line in r:
            plan.items.append((line, f, (left + 84, y), INK))
            y += round(isize * 1.34)
        y += gap
    if sb:
        y += 10
        plan.decor.append(("hline", (left, right, y), SOFT, 2))
        y = place(plan.items, sb, y + 34)
    footer(plan, src)
    return plan


def plan_dark(card, i, n):
    """White words on the deep blue, no picture: the beat that breaks the rhythm."""
    d = blank()
    plan = Plan(DEEP, dark=True)
    header(plan, i, n)
    width = SAFE[2] - SAFE[0]
    src = source_rows(card, d)
    limit = (1280 - 40 * len(src) - 28) if src else 1300
    tb = pick(d, card["title"], SERIF, range(112, 59, -4), width, 6, 1.14, (255, 255, 255))
    lb = pick(d, card["line"], SANS, [46, 42, 38, 34], width, 5, 1.36, LIGHT) if card.get("line") else None
    nb = pick(d, card["note"], SANS, [32], width, 3, 1.3, LIGHT_SOFT) if card.get("note") else None
    if not tb or (card.get("line") and not lb):
        raise ValueError("the words do not fit the card")
    total = sum(height(b) for b in (tb, lb, nb)) + 36 * bool(lb) + 16 * bool(nb)
    y = 210 + max(0, limit - 210 - total) / 2
    y = place(plan.items, tb, y)
    if lb:
        y = place(plan.items, lb, y + 36)
    if nb:
        place(plan.items, nb, y + 16)
    footer(plan, src)
    return plan


def is_designed(card):
    return any(k in card for k in DESIGNED)


def plan_card(card, i, n):
    if not is_designed(card):
        return plan_text(card, i, n)
    kind = card.get("kind")
    if kind == "number":
        return plan_number(card, i, n)
    if kind == "keep":
        return plan_keep(card, i, n)
    if kind == "dark":
        return plan_dark(card, i, n)
    return plan_picture(card, i, n, kind)


def layout(card, i, n):
    """Every word a card draws as (text, font, (x, y), fill), top left of each row."""
    return plan_card(card, i, n).items


def art_image(spec, w, h, bg):
    """The card's picture as w by h pixels: a scene of the ink dog cut about its middle, or a real photo fitted to the
    box. On a tinted card the paper of the picture takes the card's colour, its lines keep theirs."""
    if "photo" in spec and spec["photo"].startswith("steps-"):      # the product photo, on white: the whole of it, on the card
        im = Image.open(REPO / PHOTOS[spec["photo"]][0]).convert("RGB").resize((h, h), Image.LANCZOS)
        k = [c / 255 for c in bg]
        im = Image.merge("RGB", [ch.point(lambda v, m=m: round(v * m)) for ch, m in zip(im.split(), k)])
        out = Image.new("RGB", (w, h), bg)
        out.paste(im, ((w - h) // 2, 0))
        return out
    if "photo" in spec:
        im = Image.open(REPO / PHOTOS[spec["photo"]][0]).convert("RGB")
        k = max(w / im.width, h / im.height)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        x0 = (im.width - w) // 2
        y0 = round((im.height - h) * min(max(float(spec.get("focus", 0.5)), 0.0), 1.0))
        return im.crop((x0, y0, x0 + w, y0 + h))
    import art
    im = art.crop(art.get(spec["scene"]), w, h, int(spec.get("dy", 0)), float(spec.get("zoom", 1.0)))
    if bg != PAPER:
        k = [c / p for c, p in zip(bg, PAPER)]
        im = Image.merge("RGB", [ch.point(lambda v, m=m: round(v * m)) for ch, m in zip(im.split(), k)])
    return im


def render(card, i, n):
    plan = plan_card(card, i, n)
    im = Image.new("RGB", (W, H), plan.bg)
    if plan.art:
        spec, top, h = plan.art
        im.paste(art_image(spec, W, h, plan.bg), (0, top))
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(over)
    for kind, *a in plan.decor:
        if kind == "band":
            box, fill, alpha = a
            od.rectangle(box, fill=fill + (alpha,))
        elif kind == "disc":
            (cx, cy), r, fill = a
            od.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill + (255,))
    im = Image.alpha_composite(im.convert("RGBA"), over).convert("RGB")
    d = ImageDraw.Draw(im)
    d.rectangle((W / 2 - 40, 176, W / 2 + 40, 180), fill=WARM)
    for kind, *a in plan.decor:
        if kind == "box":
            (x, y, s), col = a
            d.rounded_rectangle((x, y, x + s, y + s), 8, outline=col, width=4)
        elif kind == "hline":
            (x0, x1, y), col, wd = a
            d.line((x0, y, x1, y), fill=col, width=wd)
    for text, f, xy, fill in plan.items:
        d.text(xy, text, font=f, fill=fill)
    return im


def check_fields(c):
    """What is wrong with a designed card's own fields, as a list."""
    bad = []
    kind = c.get("kind")
    if kind is not None and kind not in KINDS:
        bad.append(f"kind {kind!r} is not one of {', '.join(KINDS)}")
    for k in ("title", "line"):
        v = c.get(k)
        if v is not None and not (isinstance(v, str) and v.strip() or isinstance(v, list) and v and all(isinstance(x, str) and x.strip() for x in v)):
            bad.append(f"'{k}' must be words or a list of rows")
    for k in ("note", "kicker", "send", "badge"):
        if c.get(k) is not None and not (isinstance(c[k], str) and c[k].strip()):
            bad.append(f"'{k}' must be words")
    if not c.get("title"):
        bad.append("a designed card needs a 'title'")
    if kind == "keep" and not (isinstance(c.get("items"), list) and c["items"] and all(isinstance(x, str) and x.strip() for x in c["items"])):
        bad.append("a keep card needs 'items', a list of lines")
    if kind == "dark" and c.get("art"):
        bad.append("a dark card has no picture")
    a = c.get("art")
    if a is not None:
        s = art_spec(c)
        if "photo" in s:
            if s["photo"] not in PHOTOS:
                bad.append(f"photo {s['photo']!r} is not one of the repo's real photos: {', '.join(PHOTOS)}")
            elif not (REPO / PHOTOS[s["photo"]][0]).exists():
                bad.append(f"photo file {PHOTOS[s['photo']][0]} is missing")
        else:
            import art
            if s.get("scene") not in art.SCENES:
                bad.append(f"art {s.get('scene')!r} is not a scene of art.py: {', '.join(art.SCENES)}")
    return bad


def check(cards, folder=None):
    """Every reason these cards may not go out, as a list (empty: they may). With a folder, the pictures there too."""
    bad = []
    n = len(cards)
    if not 2 <= n <= 10:
        bad.append(f"{n} cards: a carousel takes 2 to 10")
    d = blank()
    for i, c in enumerate(cards, 1):
        if not isinstance(c, dict):
            bad.append(f"card {i}: not a card")
            continue
        if is_designed(c):
            problems = check_fields(c)
            if problems:
                bad += [f"card {i}: {p}" for p in problems]
                continue
        elif not (isinstance(c.get("text"), list) and c["text"] and all(isinstance(x, str) and x.strip() for x in c["text"])):
            bad.append(f"card {i}: 'text' must be a list of rows")
            continue
        if not c.get("club") and not str(c.get("source") or "").strip():
            bad.append(f"card {i}: no source line")
        if c.get("club") and i != n:
            bad.append(f"card {i}: only the last card may carry the club")
        try:
            items = layout(c, i, n)
        except ValueError as e:
            bad.append(f"card {i}: {e}")
            continue
        said = " ".join(t for t, *_ in items)
        bad += [f"card {i}: {w}" for w in words_bad(said)]
        for t, f, xy, _ in items:
            x0, y0, x1, y1 = d.textbbox(xy, t, font=f)
            if x0 < SAFE[0] or y0 < SAFE[1] or x1 > SAFE[2] or y1 > SAFE[3]:
                bad.append(f"card {i}: {t[:30]!r} is outside studio.SAFE")
            if f.size < MIN_PX:
                bad.append(f"card {i}: {t[:30]!r} is {f.size} px, under {MIN_PX}")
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


def pictures_used(cards):
    """The pictures a spec uses, as plain words for 4-cut.md."""
    out = []
    for i, c in enumerate(cards, 1):
        s = art_spec(c)
        if s:
            out.append(f"card {i}: " + (f"the real photo {s['photo']} ({PHOTOS[s['photo']][0]})" if "photo" in s
                                          else f"the ink dog scene {s['scene']}"))
    return out


def cut_text(piece, cards):
    n = len(cards)
    rel = f"brand/carousels/{BRAND}/{piece}"
    pics = pictures_used(cards)
    art_line = ("\n\nPictures: the hand drawn ink dog, bed and steps of the films (`brand/reels/up-again/dog.py`, `ink.py`, "
                "`anim.py`, not edited), drawn by `brand/carousels/up-again/art.py` and kept in "
                f"`brand/carousels/{BRAND}/art/`; no AI picture, no stock picture.\n" + "\n".join(f"- {p}" for p in pics)) if pics else ""
    return (f"# 4. Cut: {piece}\n\nWritten by `brand/carousels/up-again/make_cards.py` on {dt.date.today().isoformat()}: "
            f"`{rel}/card-1.jpg` to `card-{n}.jpg`, {n} cards, contact sheet `{rel}/sheet.jpg`. The check ran on the "
            f"spec and the pictures: each card {W} by {H}, every word inside studio.SAFE and at least {MIN_PX} px, no dash, "
            f"no banned word, 'ask your vet' on any card with a health word, a source on every card but the last, every "
            f"picture a known scene or a real photo, the last card names {CLUB}. The tool's check passes.{art_line}\n")


def main(piece):
    folder = HERE / piece
    n = make(folder)
    text = cut_text(piece, json.loads((folder / "spec.json").read_text(encoding="utf-8")))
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
    new = [{"kind": "cover", "title": "4 things to check", "line": "Before you pick steps.", "badge": "4",
            "art": "sit_front", "source": "our own list"},
           {"kind": "number", "kicker": "1. The bed", "title": "about 23 in", "line": "Floor to the top of the mattress.",
            "art": "steps_only", "source": "the Up Again page"},
           {"title": "A plain answer", "line": "One idea on each card.", "art": {"scene": "steps_look", "dy": 20},
            "note": "Not sure what suits your dog? Ask your vet.", "source": "the Up Again page"},
           {"kind": "dark", "title": "We do not know a way that works every time.", "source": "our own words"},
           {"kind": "keep", "title": "Before you pick", "items": ["Measure the bed.", "Measure the room."],
            "send": "Send this to someone with an old dog.", "source": "our own list"},
           {"title": "For people with an old dog.", "line": "Follow @upagaindogs.", "art": "sit_front_smile", "club": True}]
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

        (d / "spec.json").write_text(json.dumps(new), encoding="utf-8")
        want("six designed cards are made", make(d) == 6)
        want("the designed cards pass the check, pictures too", check(new, d) == [])
        want("an unknown scene is refused", refused([dict(new[0], art="a_stock_dog")] + new[1:]))
        want("a photo the repo does not hold is refused", refused([dict(new[0], art={"photo": "stock-dog"})] + new[1:]))
        want("a dash in a title is refused", refused([dict(new[0], title="4 things " + DASHES[0] + " check")] + new[1:]))
        want("a banned word in a line is refused", refused([dict(new[0], line="It can cure a limp.")] + new[1:]))
        want("a health word with no 'ask your vet' is refused", refused([dict(new[0], note="Joint pain?")] + new[1:]))
        want("a title too long for the card is refused", refused([dict(new[0], title="word " * 60)] + new[1:]))
        want("a keep card with no items is refused", refused(new[:4] + [dict(new[4], items=[])] + new[5:]))
        want("a designed card with no title is refused", refused([{"line": "x", "source": "y"}] + new[1:]))
        want("no word is under 30 px", all(f.size >= MIN_PX for c, k in zip(new, range(1, 7)) for _, f, _, _ in layout(c, k, 6)))
        want("the real photos are named with their own labels", PHOTOS["buyer-chihuahua"][1].startswith("A buyer's own photo"))
    print("PASS" if ok else "FAIL")
    return ok


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(0 if selftest() else 1)
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
