"""Still ad candidates for the mask page (wavebreak8.pages.dev/masks), 1080x1350, one idea each. The owner picks
two to run beside the film (owner, 2026-11-12: three Meta ads at $50 each, "so we have to make good ones").

On Mark Builds Brands' method (docs/mark-gaps-2026-11-12.md, section 9): DIRECT stills show the product, one line
and the price bar; INDIRECT stills do not look like an ad and carry no price. The indirect ones are our version of
the one rival still that has run more than 7 days, a selfie of people in the masks on a slope
(docs/owner-decisions.md, 2026-11-12, "Rival stills"). The AI pictures were made for the page
(reels/ads/balaclava-3pack/page/) and say AI-made on the picture; the owner also ticks Meta's AI label.
Every word is on the page or in the product's record. Run from the repo root:
    python reels/ads/balaclava-3pack/stills/make_stills.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

REPO = Path(__file__).resolve().parents[4]
D = Path(__file__).parent
F = REPO / "brand" / "fonts"
KIT = REPO / "kit images"
PAGE = D.parent / "page"
W, H = 1080, 1350
BAR = "3 pack $39.99  |  Free US shipping  |  30 day refund"
INK, PAPER, DEEP = (26, 26, 26), (251, 249, 245), (15, 61, 58)


def font(name, size):
    return ImageFont.truetype(str(F / name), size)


def centred(d, text, f, y, fill):
    x0, y0, x1, y1 = d.textbbox((0, 0), text, font=f)
    d.text(((W - (x1 - x0)) // 2 - x0, y - y0), text, font=f, fill=fill)


def bubbles(im, lines, y, size=60):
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
    d.rectangle((0, H - 96, W, H), fill=INK)
    centred(d, BAR, font("Inter-SemiBold.otf", 38), H - 96 + 30, (255, 255, 255))
    return im


def ai(im, y=None):
    ImageDraw.Draw(im).text((28, (y or H) - 54), "AI-made picture", font=font("Inter-Regular.otf", 28), fill=(255, 255, 255))
    return im


def photo(name, centering=(0.5, 0.5)):
    return ImageOps.fit(Image.open(PAGE / name).convert("RGB"), (W, H), Image.LANCZOS, centering=centering)


def three_faces():
    """DIRECT. Belief 5 (his friends will want one): the real 3 pack, the film's own closing line, the price."""
    im = Image.new("RGB", (W, H), (255, 255, 255))
    side = 960
    im.paste(Image.open(KIT / "balaclava_3pack_hero.png").convert("RGB").resize((side, side), Image.LANCZOS), ((W - side) // 2, 262))
    return bar(bubbles(im, ["Three faces.", "One for you, two for your crew."], 40, size=58))


def gift():
    """DIRECT. The second buyer (a joke gift for him): the Christmas picture, one line, the price."""
    return bar(ai(bubbles(photo("gift_a.png", (0.5, 0.2)), ["The gift nobody sees coming."], 46), H - 96))


def article():
    """INDIRECT. A news style teaser for the page's own article, with its headline and no price."""
    im = Image.new("RGB", (W, H), PAPER)
    top = ImageOps.fit(Image.open(PAGE / "crew_a.png").convert("RGB"), (W, 800), Image.LANCZOS, centering=(0.5, 0.62))
    im.paste(ai(top, 800), (0, 0))
    d = ImageDraw.Draw(im)
    d.text((64, 846), "WAVEBREAK8 GEAR NOTES", font=font("Inter-SemiBold.otf", 28), fill=DEEP)
    f = font("DMSerifDisplay-Regular.ttf", 76)
    y = 902
    for line in ["7 Reasons Skiers Are", "Ditching Boring Ski Masks", "For This Grumpy Old Man"]:
        d.text((64, y), line, font=f, fill=(17, 17, 17))
        y += 92
    d.line((64, y + 22, W - 64, y + 22), fill=(232, 226, 214), width=3)
    d.text((64, y + 50), "Read the 7 reasons  >", font=font("Inter-SemiBold.otf", 40), fill=DEEP)
    return im


def crew():
    """INDIRECT. Our version of the rival's long-running selfie still: the crew, one line, no price."""
    return ai(bubbles(photo("crew_a.png", (0.5, 0.65)), ["Nobody on the slope", "was ready for this crew."], 50))


def chairlift():
    """INDIRECT. The reaction: the film's own line on the chairlift picture, no price."""
    return ai(bubbles(photo("chair_a.png", (0.5, 0.4)), ["Wear it.", "Count the double takes."], 50))


STILLS = {"three-faces": three_faces, "gift": gift, "article": article, "crew": crew, "chairlift": chairlift}

if __name__ == "__main__":
    ims = []
    for name, make in STILLS.items():
        im = make()
        im.save(D / f"masks-{name}.jpg", quality=92)
        ims.append(im.resize((432, 540), Image.LANCZOS))
        print(f"masks-{name}.jpg")
    sheet = Image.new("RGB", (5 * 432 + 4 * 12, 540 + 44), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for i, (im, name) in enumerate(zip(ims, STILLS)):
        sheet.paste(im, (i * 444, 44))
        d.text((i * 444 + 6, 8), f"{i + 1}. {name}", font=font("Inter-SemiBold.otf", 24), fill=(0, 0, 0))
    sheet.save(D / "_candidates.jpg", quality=86)
