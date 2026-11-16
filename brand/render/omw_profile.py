"""omw_profile.py: the Instagram profile kit for Old Man Winter Co.: Highlight covers and the Story cards behind them.

    python brand/render/omw_profile.py          writes brand/drafts/old-man-winter/instagram/*.jpg and sheet.jpg

Every word on a card is the live mask page's own (cloudflare/pages/public/masks/index.html) or the product
record's (product data/products/funny-face-balaclava-3pack.json). Change the page first, then the card.
The look is the brand kit's (docs/brands-2026-11-14.md): snow white, ski patrol red C8102E, charcoal 22262B.
Nothing here posts anything.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "reels" / "ads" / "balaclava-3pack"))   # animatic.py: the cut-out of the studio photo
OUT = REPO / "brand" / "drafts" / "old-man-winter" / "instagram"
W, H = 1080, 1920
RED, COAL, SNOW, GREY = (200, 16, 46), (34, 38, 43), (250, 250, 250), (170, 176, 184)
FONTS = REPO / "brand" / "fonts"


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


def head(size):
    return font("Anton-Regular.ttf", size)


def body(size, bold=False):
    return font("Inter-SemiBold.otf" if bold else "Inter-Regular.otf", size)


def centered(d, y, text, f, fill=SNOW, gap=14):
    """Lines of text centered at y (top). Returns the y under the last line."""
    for line in text.split("\n"):
        w = d.textlength(line, font=f)
        d.text(((W - w) / 2, y), line, font=f, fill=fill)
        y += f.size + gap
    return y


def faces():
    """The three real masks, each cut out of the real studio photo (the same cut the films end on)."""
    import cv2
    from animatic import KIT, cut_out
    masks = cut_out(KIT / "balaclava_3pack_hero.png")
    n, lab, stats, _ = cv2.connectedComponentsWithStats((np.asarray(masks)[..., 3] > 60).astype(np.uint8))
    three = sorted(sorted(range(1, n), key=lambda k: -stats[k][4])[:3], key=lambda k: (stats[k][1] > 150 * masks.height / 1000, stats[k][0]))
    out = []
    for k in three:                       # each mask alone: a neighbour's edge inside the box is made clear
        x, y, w, h, _ = stats[k]
        own = np.asarray(masks).copy()
        own[lab != k, 3] = 0
        out.append(Image.fromarray(own).crop((x, y, x + w, y + h)))
    return masks, out


def card():
    im = Image.new("RGB", (W, H), COAL)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 18), fill=RED)
    centered(d, 1700, "OLD MAN WINTER CO.", head(40), GREY)
    return im, d


def cover(word):
    """A Highlight cover: Instagram shows only the middle circle, so the word sits small in the center."""
    im = Image.new("RGB", (W, H), COAL)
    d = ImageDraw.Draw(im)
    d.ellipse((W / 2 - 330, H / 2 - 330, W / 2 + 330, H / 2 + 330), fill=RED)
    f = head(150 if len(word) <= 5 else 120)
    w = d.textlength(word, font=f)
    box = d.textbbox((0, 0), word, font=f)
    d.text(((W - w) / 2, H / 2 - (box[1] + box[3]) / 2), word, font=f, fill=SNOW)
    return im


def face_card(piece, name, n):
    im, d = card()
    centered(d, 270, "MEET THE CREW", head(64), RED)
    k = min(820 / piece.width, 900 / piece.height)
    p = piece.resize((round(piece.width * k), round(piece.height * k)), Image.LANCZOS)
    im.paste(p, ((W - p.width) // 2, 420 + (900 - p.height) // 2), p)
    y = centered(d, 1380, name.upper(), head(96))
    centered(d, y + 10, f"Face {n} of 3 in the pack", body(44), GREY)
    return im


def text_card(kicker, title, lines, small=None):
    im, d = card()
    centered(d, 330, kicker, head(64), RED)
    y = centered(d, 470, title, head(128), SNOW, gap=22)
    y += 60
    for line in lines:
        y = centered(d, y, line, body(60), SNOW, gap=20) + 40
    if small:
        centered(d, 1520, small, body(40), GREY, gap=10)
    return im


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    trio, pieces = faces()
    cards = {}
    for word in ("FACES", "FAQ", "BUYERS", "ORDER", "SALE"):
        cards[f"cover-{word.lower()}"] = cover(word)
    for i, (piece, name) in enumerate(zip(pieces, ("Big white moustache", "Toothless grin", "Cigarette")), 1):
        cards[f"faces-{i}"] = face_card(piece, name, i)
    cards["faq-1-what"] = text_card("WHAT IS IT?", "IT'S A\nSKI MASK.", [
        "A polyester balaclava with a face\nprinted on the fabric.",
        "One size, fits most adults.",
        "One wide opening for the eyes."])
    cards["faq-2-shipping"] = text_card("SHIPPING", "FREE US\nSHIPPING", [
        "Please allow up to 19 days.",
        "Fastest delivery so far: 7 days."],
        small="For Christmas 2026, order by December 2.")
    cards["faq-3-refund"] = text_card("NOT HAPPY?", "30 DAY\nFULL REFUND", [
        "And we cover return shipping."])
    cards["buyers-1"] = text_card("WHAT BUYERS SAY", "183 OF 200", [
        "of this mask's newest buyer ratings\nare 5 stars.",
        "17 of the 200 were under 5 stars.\nWe show those on the page too."],
        small="Ratings from buyers of this same mask at our supplier,\nin all its faces, October 19 to November 10, 2026.")
    im = text_card("HOW TO GET ONE", "ONE FOR YOU,\nTWO FOR\nYOUR CREW", [
        "One mask, the 3 pack or the 5 pack.", "Link in bio."])
    cards["order-1"] = im
    cards["sale-1"] = text_card("EARLY BLACK FRIDAY", "20% OFF", [
        "the 3 pack and the 5 pack.", "Link in bio."], small="Ends December 1, 2026.")
    for name, im in cards.items():
        im.save(OUT / f"{name}.jpg", quality=92)
    names = list(cards)
    cols = 7
    tw, th = 270, 480
    rows = -(-len(names) // cols)
    sheet = Image.new("RGB", (cols * (tw + 10) + 10, rows * (th + 44) + 10), "white")
    d = ImageDraw.Draw(sheet)
    for i, name in enumerate(names):
        x, y = 10 + (i % cols) * (tw + 10), 10 + (i // cols) * (th + 44)
        sheet.paste(cards[name].resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x, y + th + 6), name, font=body(22), fill=(0, 0, 0))
    sheet.save(OUT / "sheet.jpg", quality=88)
    print(f"{len(cards)} pictures and sheet.jpg in {OUT.relative_to(REPO)}")


if __name__ == "__main__":
    build()
