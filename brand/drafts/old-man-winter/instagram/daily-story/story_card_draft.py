"""Draft: the daily selling Story card (brief 2026-11-23-seven-reels.md, S1). Writes drafts, posts nothing."""
import json
import sys
import datetime as dt
from pathlib import Path

REPO = Path(r"C:\Users\Hugil\OneDrive\Desktop\wavebreak8")
sys.path.insert(0, str(REPO / "brand" / "render"))
sys.path.insert(0, str(REPO))
from PIL import Image  # noqa: E402
import omw_profile as P  # noqa: E402
import brand_post  # noqa: E402

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
IMG = REPO / "cloudflare" / "pages" / "public" / "masks" / "img"
FACES = ["moustache", "grin", "cigarette"]   # the 3 pack holds one of each of these three (page line 277)


def card(face, t):
    tag = brand_post.price_tag(t)                       # "3 pack $31.99, free US shipping", from the page record
    if not tag:
        raise SystemExit("no price from the page record: no card")
    price = tag.split(",")[0].upper()
    im, d = P.card()
    y = P.centered(d, 280, "FUNNY OLD MAN\nSKI MASK", P.head(104), P.SNOW, gap=8)
    ph = Image.open(IMG / f"buyer-{face}.jpg").convert("RGB")
    k = min(820 / ph.width, 600 / ph.height)
    ph = ph.resize((round(ph.width * k), round(ph.height * k)), Image.LANCZOS)
    top = y + 24
    im.paste(ph, ((P.W - ph.width) // 2, top))
    y = P.centered(d, top + ph.height + 14, "A real buyer's own photo", P.body(34), P.GREY)
    y = P.centered(d, y + 22, price, P.head(110), P.SNOW, gap=24)
    y = P.centered(d, y + 4, "Free US shipping. 30 day refund.", P.body(46), P.SNOW)
    on_sale = brand_post.price_tag(t) != brand_post.price_tag(dt.datetime(2027, 1, 1, tzinfo=dt.timezone.utc))
    if on_sale:
        y = P.centered(d, y + 18, "20% off until Monday, November 30.", P.body(46, bold=True), P.RED)
    end = P.centered(d, y + 30, "Comment MASK on any Reel\nfor the link.", P.body(44, bold=True), P.SNOW)
    if end > 1680:
        raise SystemExit(f"card runs to {end} px, into the brand line at 1700")
    return im


now = dt.datetime.now(dt.timezone.utc)
after = dt.datetime(2026, 12, 2, 12, tzinfo=dt.timezone.utc)
ims = []
for f in FACES:
    im = card(f, now)
    im.save(OUT / f"story-{f}.jpg", quality=92)
    ims.append(im)
card("moustache", after).save(OUT / "story-moustache-after-sale.jpg", quality=92)
sheet = Image.new("RGB", (P.W * 3 // 2, P.H // 2), P.COAL)
for i, im in enumerate(ims[:3]):
    sheet.paste(im.resize((P.W // 2, P.H // 2)), (i * P.W // 2, 0))
sheet.save(OUT / "sheet.jpg", quality=88)
print("ok", now.isoformat(timespec="minutes"), brand_post.price_tag(now), "| after:", brand_post.price_tag(after))
