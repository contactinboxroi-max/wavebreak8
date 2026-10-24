#!/usr/bin/env python3
"""etsy_grandparent.py - Eight Nights, Eight Messages, for the grandparent who is far away.

    python etsy_grandparent.py --slug eight-nights-navy

Eight small cards, one per night, each with a prompt so the grandparent never faces a blank card,
and eight matching images they can text instead. Built on the same paper, borders and fonts.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import etsy_design as D
import etsy_images as I

OUT = D.OUT / "grandparent"
CARD = (1200, 1800)
PHONE = (1080, 1350)

PROMPTS = [
    "Tell them about your first Hanukkah.",
    "Name one thing you love about them.",
    "Describe the best gift you ever received.",
    "Tell them a wish you have for this year.",
    "What do you want them to remember about you?",
    "Describe a Hanukkah food you can still taste.",
    "Tell them something they do not know about you.",
    "Say the thing you would say if you were there.",
]
NUMBERS = ["ONE", "TWO", "THREE", "FOUR", "FIVE", "SIX", "SEVEN", "EIGHT"]


def border(d, w, h, pal, inset=0.05):
    ink, gold = pal["ink"], pal["accent"]
    d.rectangle([w * inset, h * inset, w * (1 - inset), h * (1 - inset)], outline=ink, width=4)
    d.rectangle([w * (inset + 0.015), h * (inset + 0.012), w * (1 - inset - 0.015), h * (1 - inset - 0.012)],
                outline=gold, width=2)


def wrapped(d, text, font, width, cx, y, fill, line_gap=1.35):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    for line in lines:
        tw = d.textlength(line, font=font)
        d.text((cx - tw / 2, y), line, font=font, fill=fill)
        y += font.size * line_gap
    return y


def night_card(n, prompt, pal):
    w, h = CARD
    img = Image.new("RGB", (w, h), pal["paper"])
    d = ImageDraw.Draw(img)
    ink, gold = pal["ink"], pal["accent"]
    border(d, w, h, pal)
    D.tracked(d, "NIGHT " + NUMBERS[n - 1], D.sans(int(w * 0.052)), ink, int(h * 0.10), cx=w // 2,
              extra=int(w * 0.010))
    D.motif(d, w // 2, int(h * 0.22), int(w * 0.16), int(w * 0.14), "star", ink, gold, 5)
    y = wrapped(d, prompt, D.serif_italic(int(w * 0.055)), w * 0.78, w // 2, int(h * 0.32),
                (96, 92, 84))
    for i in range(4):
        ly = y + int(h * 0.055) + i * int(h * 0.105)
        d.line([w * 0.16, ly, w * 0.84, ly], fill=gold, width=2)
    D.tracked(d, "A NOTE FOR YOU", D.sans(int(w * 0.030)), gold, int(h * 0.90), cx=w // 2,
              extra=int(w * 0.008))
    return img


def phone_card(n, prompt, pal):
    w, h = PHONE
    img = Image.new("RGB", (w, h), pal["paper"])
    d = ImageDraw.Draw(img)
    ink, gold = pal["ink"], pal["accent"]
    border(d, w, h, pal)
    D.tracked(d, "NIGHT " + NUMBERS[n - 1], D.sans(int(w * 0.058)), ink, int(h * 0.10), cx=w // 2,
              extra=int(w * 0.010))
    D.motif(d, w // 2, int(h * 0.30), int(w * 0.26), int(w * 0.22), "star", ink, gold, 6)
    wrapped(d, prompt, D.serif_italic(int(w * 0.052)), w * 0.78, w // 2, int(h * 0.50),
            (96, 92, 84))
    D.tracked(d, "A NOTE FOR YOU", D.sans(int(w * 0.028)), gold, int(h * 0.86), cx=w // 2,
              extra=int(w * 0.008))
    return img


def guide(page, pal):
    w, h = page
    img = Image.new("RGB", (w, h), pal["paper"])
    d = ImageDraw.Draw(img)
    ink, gold = pal["ink"], pal["accent"]
    border(d, w, h, pal, inset=0.07)
    D.tracked(d, "EIGHT NIGHTS, EIGHT MESSAGES", D.sans(int(w * 0.026)), ink, int(h * 0.12),
              cx=w // 2, extra=int(w * 0.008))
    d.line([w * 0.30, int(h * 0.165), w * 0.70, int(h * 0.165)], fill=gold, width=2)
    steps = [
        ("1", "Print the eight cards, one for each night."),
        ("2", "Write a message on each, using the prompt if you need a start."),
        ("3", "Hide one card for each night, or post the stack so the last one waits."),
        ("4", "Far away? Text the matching image, then send your message under it."),
    ]
    y = int(h * 0.24)
    for num, text in steps:
        d.text((w * 0.14, y), num, font=D.serif_bold(int(w * 0.026)), fill=gold)
        wrapped(d, text, D.serif(int(w * 0.026)), w * 0.66, w * 0.52, y, ink, line_gap=1.3)
        y += int(h * 0.075)
    note = ("There is no wrong way. A line in your own hand is worth more than any printed "
            "sentiment, and the prompt is only there so the card is never blank.")
    wrapped(d, note, D.serif_italic(int(w * 0.023)), w * 0.72, w * 0.5, int(h * 0.62),
            (96, 92, 84))
    for dx in (-int(w * 0.012), 0, int(w * 0.012)):
        d.ellipse([w / 2 + dx - 2, int(h * 0.88), w / 2 + dx + 2, int(h * 0.88) + 4], fill=gold)
    return img


def build(slug, palette, title):
    pal = D.PALETTES[palette]
    out = OUT / slug
    out.mkdir(parents=True, exist_ok=True)
    cards = [night_card(i + 1, PROMPTS[i], pal) for i in range(8)]
    pages = []
    for size in (D.LETTER, D.A4):
        pages.append(guide(size, pal))
        for card in cards:
            pages.append(D.compose(size, [card], 1, 1, CARD, pal["paper"]))
    pages[0].save(out / "print.pdf", save_all=True, append_images=pages[1:], resolution=D.DPI)
    for i in range(8):
        phone_card(i + 1, PROMPTS[i], pal).save(out / f"night-{i + 1}.png", quality=92)
    D.cover_pair([cards[0], cards[7]], title, "Print at home. Or send it by text.",
                 "Eight cards, eight prompts, eight images to send.", out / "cover.png")
    I.framed(cards[3]).save(out / "listing-card.png", quality=92)
    return out


META = {
    "eight-nights-navy": {
        "palette": "ivory-navy",
        "title": "Eight Nights, Eight Messages, Hanukkah Cards from Grandma, Print or Text",
        "cover": "Eight Nights, Eight Messages, Navy",
        "who": "Grandma",
    },
    "eight-nights-gold": {
        "palette": "ivory-gold",
        "title": "Eight Nights, Eight Messages, Hanukkah Cards from Grandpa, Print or Text",
        "cover": "Eight Nights, Eight Messages, Gold",
        "who": "Grandpa",
    },
}
PRICE = "10.00"
TAXONOMY_CARDS = 1272      # Paper & Party Supplies > Paper > Greeting Cards > Holiday & Seasonal
TAGS = ["gift from grandma", "long distance gift", "hanukkah cards", "gift for grandchild",
        "eight nights", "grandparent gift", "hanukkah printable", "long distance family",
        "printable cards", "digital download", "hanukkah gift", "kids hanukkah", "nightly gift"]


def description(who):
    return (
        "Eight cards. One for each night. So being far away does not feel like nothing.\n\n"
        f"A set of eight printable Hanukkah cards for a {who.lower()} to give a grandchild, one "
        "card for each night. Every card carries a short prompt, so you never sit down to a blank "
        "page and give up.\n\n"
        "WHAT YOU GET\n"
        "- One PDF: 8 cards, each on its own page, in US Letter and A4\n"
        "- Eight matching images, one per night, to send by text instead\n"
        "- A how to use page with the four ways to play it\n"
        "- Four writing lines on every card\n\n"
        "HOW IT WORKS\n"
        "- Print the eight cards. Write one message on each, using the prompt as a start.\n"
        "- Hide one for each night, or post the stack so the last one waits.\n"
        "- Far away: text the matching image, then send your message under it.\n"
        "- There is no wrong way. A line in your own hand beats any printed sentiment.\n\n"
        "WHO IT IS FOR\n"
        "- A grandparent whose grandchildren live too far for a parcel to arrive on time.\n"
        "- A grandparent who sends money and wants it to feel like something.\n"
        "- Anyone who means to write and never knows where to begin.\n\n"
        "GOOD TO KNOW\n"
        "- Not editable. Cards are ready to print, with room to write by hand.\n"
        "- Nothing ships. This is a digital file.\n\n"
        "If it will not print, message me and I will fix it or refund it.\n"
    )


def zipped_images(folder):
    import zipfile
    path = folder / "eight-nights-images.zip"
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for i in range(1, 9):
            z.write(folder / f"night-{i}.png", f"night-{i}.png")
    return path


def publish(slug):
    import etsy
    import etsy_publish as P
    meta = META[slug]
    folder = build(slug, meta["palette"], meta["cover"])
    token = etsy.access_token()
    fields = [("quantity", "999"), ("title", meta["title"]), ("description", description(meta["who"])),
              ("price", PRICE), ("who_made", "i_did"), ("when_made", "2020_2026"),
              ("taxonomy_id", TAXONOMY_CARDS), ("type", "download"), ("is_supply", "false"),
              ("is_customizable", "false"), ("should_auto_renew", "true"),
              ("tags", ", ".join(TAGS))]
    row = P.post_form(f"{etsy.API}/v3/application/shops/{etsy.SHOP_ID}/listings", fields, token)
    lid = row["listing_id"]
    print(f"draft {lid}")
    P.upload("files", lid, folder / "print.pdf", token, content_type="application/pdf", rank=1)
    P.upload("files", lid, zipped_images(folder), token, content_type="application/zip", rank=2)
    P.upload("images", lid, folder / "cover.png", token, rank=1)
    P.upload("images", lid, folder / "listing-card.png", token, rank=2)
    I.framed(phone_card(3, PROMPTS[2], D.PALETTES[meta["palette"]])).save(folder / "listing-phone.png", quality=92)
    P.upload("images", lid, folder / "listing-phone.png", token, rank=3)
    r = P.post_form(f"{etsy.API}/v3/application/shops/{etsy.SHOP_ID}/listings/{lid}",
                    [("state", "active")], token, method="PATCH")
    print(f"{lid} state {r.get('state')}")
    rows = json.loads(P.LEDGER.read_text(encoding="utf-8"))
    rows.append({"slug": slug, "listing_id": lid, "price": PRICE, "title": meta["title"],
                 "file": str((folder / "print.pdf").relative_to(P.HERE))})
    P.LEDGER.write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")
    print("recorded")


def main(argv):
    slug = "eight-nights-navy"
    if "--slug" in argv:
        slug = argv[argv.index("--slug") + 1]
    if "--publish" in argv:
        publish(slug)
        return
    palette, title = META.get(slug, ("ivory-navy", "Eight Nights, Eight Messages"))["palette"], \
        META.get(slug, {}).get("title", "Eight Nights, Eight Messages")
    print("wrote", build(slug, palette, title))


if __name__ == "__main__":
    main(sys.argv)
