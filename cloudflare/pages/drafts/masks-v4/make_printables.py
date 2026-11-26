"""The two free printables of the Crew Pack offer (owner "Yes", 2026-11-26, Hormozi's offer): a gift card to wrap
and three name cards for the faces. Letter paper, 150 dots an inch. Run from the repo root; writes beside itself.
On publish the two PDFs go to cloudflare/pages/public/masks/print/."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
IMG = REPO / "cloudflare/pages/public/masks/img"
F = REPO / "brand/fonts"
PAPER, CARD, DEEP, RED, SOFT, LINE = "#F3E9D2", "#FFFDF6", "#24352B", "#C4551F", "#6A6455", "#DCCFAE"
W, H = 1275, 1650
head = lambda s: ImageFont.truetype(str(F / "ArchivoBlack-Regular.ttf"), s)
body = lambda s: ImageFont.truetype(str(F / "Inter-Regular.otf"), s)
semi = lambda s: ImageFont.truetype(str(F / "Inter-SemiBold.otf"), s)


def center(d, y, text, f, fill=DEEP, x0=0, x1=W):
    w = d.textlength(text, font=f)
    d.text((x0 + (x1 - x0 - w) / 2, y), text, font=f, fill=fill)


def face(name, size):
    im = Image.open(IMG / f"big-{name}.jpg").convert("RGB")
    return ImageOps.fit(im, (size, size))


def cut_line(d, y):
    for x in range(40, W - 40, 30):
        d.line((x, y, x + 15, y), fill=SOFT, width=2)
    d.text((44, y - 26), "cut here", font=body(18), fill=SOFT)


def gift_card():
    page = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(page)
    for top in (0, H // 2):
        d.rectangle((60, top + 60, W - 60, top + H // 2 - 60), fill=CARD, outline=LINE, width=4)
        center(d, top + 110, "OLD MAN WINTER CO.", semi(26), RED)
        center(d, top + 160, "Your old man", head(78))
        center(d, top + 255, "is on his way.", head(78))
        s = 230
        xs = [(W - 3 * s - 2 * 30) // 2 + k * (s + 30) for k in range(3)]
        for x, n in zip(xs, ("grin", "moustache", "cigarette")):
            page.paste(face(n, s), (x, top + 380))
        center(d, top + 640, "Old Man Winter is coming to you. Grumpy, and in no hurry.", body(28), SOFT)
        d.text((160, top + 705), "To:", font=semi(30), fill=DEEP)
        d.line((220, top + 735, 600, top + 735), fill=SOFT, width=2)
        d.text((680, top + 705), "From:", font=semi(30), fill=DEEP)
        d.line((770, top + 735, 1115, top + 735), fill=SOFT, width=2)
    cut_line(d, H // 2)
    return page


CARDS = (("grin", "EARL", "The toothless grin.", "Smiles at everybody. Everybody is worried."),
         ("moustache", "WALT", "The big white moustache.", "Has an opinion about your turns."),
         ("cigarette", "HANK", "The one with the cigarette.", "It is printed on. He still looks guilty."))


def name_cards():
    page = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(page)
    ch = (H - 120) // 3
    for k, (n, name, what, line) in enumerate(CARDS):
        top = 60 + k * ch
        d.rectangle((60, top + 20, W - 60, top + ch - 20), fill=CARD, outline=LINE, width=4)
        s = ch - 100
        page.paste(face(n, s), (100, top + 50))
        x0 = 100 + s + 50
        d.text((x0, top + 80), "THIS IS", font=semi(28), fill=RED)
        d.text((x0, top + 115), name, font=head(110), fill=DEEP)
        d.text((x0, top + 270), what, font=semi(34), fill=DEEP)
        d.text((x0, top + 320), line, font=body(30), fill=SOFT)
        d.text((x0, top + 400), "Wear him. Say nothing.", font=body(26), fill=SOFT)
        if k:
            cut_line(d, top)
    return page


for name, make in (("gift-card", gift_card), ("name-cards", name_cards)):
    im = make()
    im.save(HERE / f"{name}.pdf", resolution=150)
    im.resize((W // 2, H // 2)).save(HERE / f"{name}-preview.png")
    print("wrote", name)
