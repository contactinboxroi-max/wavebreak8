"""Four still ads for the necklace's own page (wavebreak8.pages.dev/daughter), 1080x1350, one idea each.

Real photos only: the listing's own pictures, nothing drawn by AI. Every word is on the page or in the
product's record. Run from the repo root:   python reels/ads/own-page/make_stills.py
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
INK, PAPER, DEEP, GOLD = (26, 26, 26), (250, 246, 239), (15, 61, 58), (201, 162, 39)


def font(name, size):
    return ImageFont.truetype(str(F / name), size)


def bubbles(im, lines, y, size=62, dark=False):
    """One rounded bubble a line, centred, as on the store's earlier stills."""
    d = ImageDraw.Draw(im)
    f = font("Inter-SemiBold.otf", size)
    for line in lines:
        x0, y0, x1, y1 = d.textbbox((0, 0), line, font=f)
        w, h = x1 - x0, y1 - y0
        px, py = 30, 20
        left = (W - w) // 2 - px
        d.rounded_rectangle((left, y, left + w + 2 * px, y + h + 2 * py), radius=22,
                            fill=INK if dark else (255, 255, 255))
        d.text(((W - w) // 2 - x0, y + py - y0), line, font=f, fill=(255, 255, 255) if dark else INK)
        y += h + 2 * py + 12
    return im


def bar(im):
    d = ImageDraw.Draw(im)
    f = font("Inter-SemiBold.otf", 38)
    d.rectangle((0, H - 96, W, H), fill=INK)
    x0, y0, x1, y1 = d.textbbox((0, 0), BAR, font=f)
    d.text(((W - (x1 - x0)) // 2 - x0, H - 96 + (96 - (y1 - y0)) // 2 - y0), BAR, font=f, fill=(255, 255, 255))
    return im


def hand():
    return Image.open(REPO / "reels/ads/black-card-v2/start_4x5.png").convert("RGB").resize((W, H), Image.LANCZOS)


def square(name, side, y, ground):
    im = Image.new("RGB", (W, H), ground)
    pic = Image.open(KIT / name).convert("RGB").resize((side, side), Image.LANCZOS)
    im.paste(pic, ((W - side) // 2, y))
    return im


def reviews():
    """Beliefs 5 to 7 (what arrives matches the photo, it arrives, the seller can be trusted): the page's own
    headline, in the page's own look, so the ad and the page are one story."""
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    d.text((70, 62), "wavebreak8 Gift Notes", font=font("DMSerifDisplay-Regular.ttf", 40), fill=DEEP)
    d.line((70, 128, W - 70, 128), fill=(231, 223, 210), width=3)
    f = font("DMSerifDisplay-Regular.ttf", 84)
    y = 168
    for line in ["We Read 100 Reviews", "Of Daughter Necklaces.", "4 Things Went Wrong."]:
        x0, y0, x1, y1 = d.textbbox((0, 0), line, font=f)
        d.text(((W - (x1 - x0)) // 2 - x0, y - y0), line, font=f, fill=(17, 17, 17))
        y += 104
    sub = "Read them before you buy her one."
    f2 = font("Inter-Regular.otf", 40)
    x0, y0, x1, y1 = d.textbbox((0, 0), sub, font=f2)
    d.text(((W - (x1 - x0)) // 2 - x0, y + 14 - y0), sub, font=f2, fill=(91, 100, 112))
    photo = Image.open(KIT / "black_card_neck_hand.png").convert("RGB")
    side = 660
    photo = photo.resize((side, side), Image.LANCZOS)
    mask = Image.new("L", (side, side), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, side, side), radius=28, fill=255)
    im.paste(photo, ((W - side) // 2, y + 92), mask)
    return bar(im)


def words():
    """Belief 1: my words are what she wants, and they matter more than the jewelry."""
    im = square("black_card_neck_hero.png", 980, 268, (0, 0, 0))
    return bar(bubbles(im, ["The necklace is what she wears.", "The card is what she reads again."], 34, size=56))


def write():
    """Belief 2: printed words can still come from me."""
    return bar(bubbles(hand(), ["Can't find the words?", "They are already on the card."], 50))


def simple():
    """Belief 3: I do not need to know jewelry."""
    im = square("black_card_neck_size.png", 1040, 196, (255, 255, 255))
    return bar(bubbles(im, ["One necklace. One card.", "Nothing to choose."], 40, dark=True))


STILLS = {"reviews": reviews, "words": words, "write": write, "simple": simple}

if __name__ == "__main__":
    sheet = Image.new("RGB", (W * 4 + 30 * 3, H), (120, 120, 120))
    for i, (name, make) in enumerate(STILLS.items()):
        im = make()
        im.save(D / f"own-page-{name}.jpg", quality=92)
        sheet.paste(im, (i * (W + 30), 0))
        print(f"own-page-{name}.jpg")
    sheet.resize((sheet.width // 3, sheet.height // 3), Image.LANCZOS).save(D / "_stills_sheet.jpg", quality=88)
