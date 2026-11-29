"""The two free printables of the Crew Pack offer (owner "Yes", 2026-11-26, Hormozi's offer): a gift card to wrap
and three name cards for the faces. Letter paper, 150 dots an inch. Run from the repo root:
    python cloudflare/pages/masks_printables.py     writes public/masks/print/gift-card.pdf and name-cards.pdf"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
OUT = HERE / "public/masks/print"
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




# The Party Game Pack and the gift swap guide (owner "Yes 2, 3, 4", 2026-11-29: more value in the Crew Pack, not a
# lower price). DRAFTS until the owner has looked: they are written to brand/drafts/old-man-winter/kit/, never to
# public/ (which deploys whole). Every dare is for a room of friends: none sends a masked face at strangers.
DRAFT = REPO / "brand/drafts/old-man-winter/kit"
DARES = ("Complain about the price of a lift ticket in 1974.", "Tell the youngest person here how you met their grandmother.",
         "Order a drink in your old man voice. Do not laugh.", "Group photo. Nobody smiles except the mask.",
         "Give a toast that goes nowhere.", "Explain the internet. Get it wrong.",
         "Fall asleep in the middle of a sentence. Wake up angry.", "Ask someone to speak up. Three times.",
         "Thirty seconds of \"back in my day\". Go.", "Answer the next phone call as the old man.",
         "Dance to the next song. Old man knees only.", "Read a text message out loud, slowly, like a telegram.",
         "Give ski advice nobody asked for.", "Take a selfie with the tallest person in the room.",
         "Tell a joke. Forget the ending. Blame the mask.", "Stare out the window and predict the weather.",
         "Call everyone \"champ\" until your next turn.", "Swap masks with the person on your left.",
         "Give the person across from you a nickname. It sticks all night.", "Pose for a wanted poster. Front, then side.",
         "Ask what year it is. Be disappointed.", "Compliment the host like it is 1962.",
         "Staring contest. The old man never blinks.", "Describe your skiing in one word. Then use forty more.",
         "Tell the story behind your face.", "Walk to the kitchen and back as slowly as you can.",
         "Record a ten second hello for someone who is not here. Send it.", "Shake every hand and thank them for coming.",
         "Guess everyone's age. Guess too high.", "Next group photo: stand in the middle. Say nothing.")
SIGNS = ("GRUMPY SINCE THIS MORNING", "GET OFF MY SLOPE", "BACK IN MY DAY WE WALKED UP", "I'M NOT OLD. I'M VINTAGE.")
STEPS = (("Wrap it boring.", "Plain paper, a small box. Nobody fights over a small box. They will wish they had."),
         ("Say nothing.", "Do not sell it. Do not smile. Put it on the pile and sit down."),
         ("Three words.", "When it is opened, say: \"Put it on.\" Then stop talking."),
         ("Phone ready.", "The photo is the prize. Take it before they stop laughing."),
         ("Let it be stolen.", "If your swap allows steals, watch the old man change hands. Stolen twice means you won."))


def wrap(d, text, f, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + [cur]


def dare_page(dares, first):
    page = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(page)
    center(d, 50, "OLD MAN DARES", head(54))
    center(d, 118, "Cut the cards. Mask on. Draw one. Do it as the old man.", body(24), SOFT)
    cw, ch = (W - 120) // 3, (H - 230) // 5
    for k, text in enumerate(dares):
        x, y = 60 + (k % 3) * cw, 170 + (k // 3) * ch
        d.rectangle((x + 8, y + 8, x + cw - 8, y + ch - 8), fill=CARD, outline=LINE, width=3)
        d.text((x + 30, y + 28), f"DARE {first + k}", font=semi(22), fill=RED)
        for j, line in enumerate(wrap(d, text, semi(30), cw - 60)):
            d.text((x + 30, y + 72 + j * 40), line, font=semi(30), fill=DEEP)
    return page


def certificate():
    page = Image.new("RGB", (H, W), "white")          # sideways
    d = ImageDraw.Draw(page)
    d.rectangle((50, 50, H - 50, W - 50), fill=CARD, outline=DEEP, width=8)
    d.rectangle((75, 75, H - 75, W - 75), outline=LINE, width=3)
    c = lambda y, t, f, fill=DEEP: center(d, y, t, f, fill, 0, H)
    c(120, "OLD MAN WINTER CO.", semi(28), RED)
    c(180, "CERTIFICATE OF GRUMPINESS", head(84))
    c(320, "This certifies that", body(34), SOFT)
    d.line((H // 2 - 420, 470, H // 2 + 420, 470), fill=DEEP, width=3)
    c(500, "is officially an Old Man of Winter, with the right to", body(34), SOFT)
    for j, t in enumerate(("complain about the lift line,", "nap anywhere, at any time,", "and tell the same story twice.")):
        c(570 + j * 56, t, semi(38))
    s = 190
    xs = [H // 2 - 430 + k * 335 for k in range(3)]
    for x, n, name in zip(xs, ("grin", "moustache", "cigarette"), ("Earl", "Walt", "Hank")):
        page.paste(face(n, s), (x, 800))
        d.text((x + s + 16, 860), "Signed,", font=body(24), fill=SOFT)
        d.text((x + s + 16, 892), name, font=head(40), fill=DEEP)
    c(1040, "Grumpy since this morning.", body(26), SOFT)
    return page


def signs():
    page = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(page)
    center(d, 40, "Photo signs: cut out, hold up, do not smile.", body(24), SOFT)
    cw, ch = (W - 120) // 2, (H - 160) // 2
    for k, text in enumerate(SIGNS):
        x, y = 60 + (k % 2) * cw, 100 + (k // 2) * ch
        d.rectangle((x + 10, y + 10, x + cw - 10, y + ch - 10), fill=DEEP)
        lines = wrap(d, text, head(88), cw - 100)
        y0 = y + (ch - len(lines) * 104) // 2
        for j, line in enumerate(lines):
            center(d, y0 + j * 104, line, head(88), PAPER, x, x + cw)
        center(d, y + ch - 70, "OLD MAN WINTER CO.", semi(20), RED, x, x + cw)
    return page


def swap_guide():
    page = Image.new("RGB", (W, H), CARD)
    d = ImageDraw.Draw(page)
    center(d, 80, "OLD MAN WINTER CO.", semi(26), RED)
    center(d, 130, "HOW TO WIN", head(96))
    center(d, 240, "THE GIFT SWAP", head(96))
    center(d, 370, "Five steps for white elephant night. Works at the office party too.", body(30), SOFT)
    y = 470
    for k, (h, t) in enumerate(STEPS, 1):
        d.text((110, y - 14), str(k), font=head(96), fill=RED)
        d.text((220, y), h, font=head(46), fill=DEEP)
        for j, line in enumerate(wrap(d, t, body(30), W - 330)):
            d.text((220, y + 66 + j * 42), line, font=body(30), fill=DEEP)
        y += 190
    d.line((110, y, W - 110, y), fill=LINE, width=3)
    for j, line in enumerate(wrap(d, "Giving it to one person? Wrap the \"Your old man is on his way\" card and hand that over first.",
                                  semi(28), W - 220)):
        d.text((110, y + 26 + j * 40), line, font=semi(28), fill=DEEP)
    center(d, H - 70, "No promises. Earl has never lost a gift swap. Earl has also never been to one.", body(24), SOFT)
    return page


if __name__ == "__main__":
    for name, make in (("gift-card", gift_card), ("name-cards", name_cards)):
        make().save(OUT / f"{name}.pdf", resolution=150)
        print("wrote", name)
    DRAFT.mkdir(parents=True, exist_ok=True)
    pack = [dare_page(DARES[:15], 1), dare_page(DARES[15:], 16), signs(), certificate()]
    pack[0].save(DRAFT / "party-game-pack.pdf", resolution=150, save_all=True, append_images=pack[1:])
    swap_guide().save(DRAFT / "gift-swap-guide.pdf", resolution=150)
    for k, im in enumerate(pack + [swap_guide()], 1):
        im.save(DRAFT / f"preview-{k}.png")
    print("wrote drafts to", DRAFT)
