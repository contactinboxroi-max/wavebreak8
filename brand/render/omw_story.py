"""omw_story.py: the daily selling Story card for Old Man Winter Co. (owner, 2026-11-23: "Batch plus Story", then
"Yes, go live" and "Reply MASK, auto link"). For people who already follow: a real buyer's own photo, plain words,
the 3 pack price, the sale while it runs, and the ask. Brief: experts/brands/old-man-winter/briefs/2026-11-23-seven-reels.md, S1.

    python brand/render/omw_story.py <out folder>     writes today's card and the after-sale card to look at; posts nothing

brand_post.py renders the day's card at the noon slot and posts it as the Story. The price is never typed here: the
caller passes the page record's own line (brand_post.price_tag), and with no price there is no card.
The three photos are the page's real buyers of the three faces in the 3 pack (masks/index.html: "The 3 pack has one of
each face"), each labelled as a buyer's own photo, as the page labels them.
"""
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import omw_profile as P  # noqa: E402

IMG = P.REPO / "cloudflare" / "pages" / "public" / "masks" / "img"
FACES = ("moustache", "grin", "cigarette")
ASK = "Reply MASK to this Story\nfor the link."


def face_for(day):
    """One face a day in turn, from the day's date."""
    return FACES[day.toordinal() % len(FACES)]


def card(face, tag, sale_line=None):
    """The card as a picture. tag is the page record's "3 pack $31.99, free US shipping"."""
    im, d = P.card()
    y = P.centered(d, 280, "FUNNY OLD MAN\nSKI MASK", P.head(104), P.SNOW, gap=8)
    ph = Image.open(IMG / f"buyer-{face}.jpg").convert("RGB")
    k = min(820 / ph.width, 600 / ph.height)
    ph = ph.resize((round(ph.width * k), round(ph.height * k)), Image.LANCZOS)
    top = y + 24
    im.paste(ph, ((P.W - ph.width) // 2, top))
    y = P.centered(d, top + ph.height + 14, "A real buyer's own photo", P.body(34), P.GREY)
    y = P.centered(d, y + 22, tag.split(",")[0].upper(), P.head(110), P.SNOW, gap=24)
    y = P.centered(d, y + 4, "Free US shipping. 30 day refund.", P.body(46), P.SNOW)
    if sale_line:
        y = P.centered(d, y + 18, sale_line, P.body(46, bold=True), P.RED)
    end = P.centered(d, y + 30, ASK, P.body(44, bold=True), P.SNOW)
    if end > 1680:                                  # the brand line sits at 1700
        raise ValueError(f"the card's words run to {end} px")
    return im


def link_card(face):
    """The Story that carries Instagram's link sticker (owner "Yes 1-8", 2026-11-29): the API cannot add the sticker,
    so it is posted by hand in the BlueStacks Instagram app, and one copy is kept in a "Shop" highlight. No price and
    no sale line: a highlight stays up after the sale ends. The bottom third stays empty for the sticker."""
    im, d = P.card()
    y = P.centered(d, 200, "FUNNY OLD MAN\nSKI MASK", P.head(104), P.SNOW, gap=8)
    ph = Image.open(IMG / f"buyer-{face}.jpg").convert("RGB")
    k = min(820 / ph.width, 600 / ph.height)
    ph = ph.resize((round(ph.width * k), round(ph.height * k)), Image.LANCZOS)
    top = y + 24
    im.paste(ph, ((P.W - ph.width) // 2, top))
    y = P.centered(d, top + ph.height + 14, "A real buyer's own photo", P.body(34), P.GREY)
    y = P.centered(d, y + 30, "One for you, two for your crew.\nFree US shipping. 30 day refund.", P.body(46), P.SNOW)
    end = P.centered(d, y + 40, "Tap the link to get yours", P.body(48, bold=True), P.RED)
    if end > 1380:                                  # the sticker goes about 1450 to 1600
        raise ValueError(f"the card's words run to {end} px")
    return im


if __name__ == "__main__":
    import datetime as dt
    sys.path.insert(0, str(P.REPO))
    import brand_post
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for name, t in (("today", None), ("after-sale", dt.datetime(2026, 12, 2, 17, tzinfo=dt.timezone.utc))):
        path = brand_post.story_card(t, out / f"story-{name}.jpg")
        print(name, path or "no card: no price on record")
