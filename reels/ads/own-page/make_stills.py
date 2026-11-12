"""Four still ads for the necklace's own page (wavebreak8.pages.dev/daughter), 1080x1350, one idea each.

Reworked 2026-11-12 on Mark Builds Brands' method (docs/mark-gaps-2026-11-12.md, section 9): two INDIRECT
stills that do not look like an ad (a news style teaser for the page, and a "blank card" scene), and two
DIRECT stills (the product, one line, the price bar). The scene is an AI picture of a person with no product
in it (make_ai.py) and says so on the picture; the other three use the listing's own photos only.
Every word is on the page or in the product's record. Run from the repo root:
    python reels/ads/own-page/make_stills.py
Each still names the belief it speaks to (docs/meta-one-necklace-plan.md, "what he must believe").
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[3]
D = Path(__file__).parent
F = REPO / "brand" / "fonts"
KIT = REPO / "kit images"
W, H = 1080, 1350
BAR = "$29.99  |  Free US shipping  |  30 day full refund"
INK, PAPER, DEEP, RED = (26, 26, 26), (250, 246, 239), (15, 61, 58), (159, 18, 57)


def font(name, size):
    return ImageFont.truetype(str(F / name), size)


def centred(d, text, f, y, fill):
    x0, y0, x1, y1 = d.textbbox((0, 0), text, font=f)
    d.text(((W - (x1 - x0)) // 2 - x0, y - y0), text, font=f, fill=fill)


def bubbles(im, lines, y, size=62):
    """One white rounded bubble a line, centred, as on the store's earlier stills."""
    d = ImageDraw.Draw(im)
    f = font("Inter-SemiBold.otf", size)
    for line in lines:
        x0, y0, x1, y1 = d.textbbox((0, 0), line, font=f)
        w, h = x1 - x0, y1 - y0
        px, py = 30, 20
        left = (W - w) // 2 - px
        d.rounded_rectangle((left, y, left + w + 2 * px, y + h + 2 * py), radius=22, fill=(255, 255, 255))
        d.text(((W - w) // 2 - x0, y + py - y0), line, font=f, fill=INK)
        y += h + 2 * py + 12
    return im


def bar(im):
    d = ImageDraw.Draw(im)
    f = font("Inter-SemiBold.otf", 38)
    d.rectangle((0, H - 96, W, H), fill=INK)
    centred(d, BAR, f, H - 96 + 30, (255, 255, 255))
    return im


def hand():
    return Image.open(REPO / "reels/ads/black-card-v2/start_4x5.png").convert("RGB").resize((W, H), Image.LANCZOS)


def reviews():
    """INDIRECT. Beliefs 5 to 7 (what arrives matches the photo, it arrives, the seller can be trusted).
    A news style teaser for the page's own article: a photo, a headline, "read", and no price."""
    im = Image.new("RGB", (W, H), PAPER)
    im.paste(hand().crop((0, 270, W, 1030)), (0, 0))
    d = ImageDraw.Draw(im)
    d.text((64, 812), "WAVEBREAK8 GIFT NOTES", font=font("Inter-SemiBold.otf", 28), fill=RED)
    f = font("DMSerifDisplay-Regular.ttf", 86)
    y = 874
    for line in ["We Read 100 Reviews", "Of Daughter Necklaces.", "4 Things Went Wrong."]:
        d.text((64, y), line, font=f, fill=(17, 17, 17))
        y += 106
    d.line((64, y + 26, W - 64, y + 26), fill=(231, 223, 210), width=3)
    d.text((64, y + 58), "Read what went wrong  >", font=font("Inter-SemiBold.otf", 40), fill=DEEP)
    return im


def blank_card():
    """INDIRECT. Belief 2 (printed words can still come from me), from its bad side: the dad who cannot
    find the words. An AI picture of a person, no product in it, labelled on the picture."""
    src = Image.open(D / "blank_card_src.png").convert("RGB")          # 3:4 from make_ai.py
    h = round(src.width * H / W)
    im = src.crop((0, 0, src.width, h)).resize((W, H), Image.LANCZOS)   # keep the empty wall on top
    bubbles(im, ["He knows what he feels.", "He can't find the words."], 70)
    ImageDraw.Draw(im).text((28, H - 54), "AI-made picture", font=font("Inter-Regular.otf", 28), fill=(255, 255, 255))
    return im


def words():
    """DIRECT. Belief 1: my words are what she wants, and they matter more than the jewelry."""
    im = Image.new("RGB", (W, H), (0, 0, 0))
    side = 980
    im.paste(Image.open(KIT / "black_card_neck_hero.png").convert("RGB").resize((side, side), Image.LANCZOS),
             ((W - side) // 2, 268))
    return bar(bubbles(im, ["The necklace is what she wears.", "The card is what she reads again."], 34, size=56))


def write():
    """DIRECT. Belief 2: printed words can still come from me."""
    return bar(bubbles(hand(), ["Can't find the words?", "They are already on the card."], 50))


STILLS = {"reviews": reviews, "blank-card": blank_card, "words": words, "write": write}

if __name__ == "__main__":
    ims = []
    for name, make in STILLS.items():
        im = make()
        im.save(D / f"own-page-{name}.jpg", quality=92)
        ims.append(im.resize((720, 900), Image.LANCZOS))
        print(f"own-page-{name}.jpg")
    sheet = Image.new("RGB", (720 * 2 + 20, 900 * 2 + 20), (120, 120, 120))
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % 2) * 740, (i // 2) * 920))
    sheet.save(D / "_stills_2x2.jpg", quality=85)
