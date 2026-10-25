#!/usr/bin/env python3
"""etsy_bundle.py - the Hanukkah table bundle: three existing kits in one listing at $14.

    python etsy_bundle.py --build      # make the cover and listing images
    python etsy_bundle.py --publish

No new design work. The value is assembly: the buyer gets the blessings, the eight night cards and
the gift kit together, which is the whole table in one purchase.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

import etsy
import etsy_blessings as B
import etsy_design as D
import etsy_grandparent as G
import etsy_images as I
import etsy_publish as P

OUT = D.OUT / "bundle" / "hanukkah-table"
CARD = (1200, 1600)
FILES = [
    ("Blessings cards", D.OUT / "blessings" / "blessings-navy" / "print.pdf"),
    ("Eight night cards", D.OUT / "grandparent" / "eight-nights-navy" / "print.pdf"),
    ("Gift tags, labels, card", D.OUT / "kits" / "ivory-navy-star" / "print.pdf"),
]
IMAGES = D.OUT / "grandparent" / "eight-nights-navy" / "eight-nights-images.zip"


def three_up(pieces, title, out, size=2000):
    bg = Image.new("RGB", (size, size), (244, 240, 232))
    sh = Image.new("L", (size, size), 0)
    w, h = int(size * 0.25), int(size * 0.43)
    gap = int(size * 0.035)
    total = 3 * w + 2 * gap
    x0 = (size - total) // 2
    y = int(size * 0.26)
    for i, piece in enumerate(pieces[:3]):
        s = min(w / piece.width, h / piece.height)
        pw, ph = int(piece.width * s), int(piece.height * s)
        x = x0 + i * (w + gap) + (w - pw) // 2
        ImageDraw.Draw(sh).rectangle([x + 10, y + 18, x + pw + 10, y + ph + 18], fill=120)
        bg.paste(piece.resize((pw, ph), Image.LANCZOS), (x, y))
    sh = sh.filter(ImageFilter.GaussianBlur(22))
    bg.paste(Image.new("RGB", (size, size), (120, 110, 96)), (0, 0), sh)
    for i, piece in enumerate(pieces[:3]):
        s = min(w / piece.width, h / piece.height)
        pw, ph = int(piece.width * s), int(piece.height * s)
        x = x0 + i * (w + gap) + (w - pw) // 2
        bg.paste(piece.resize((pw, ph), Image.LANCZOS), (x, y))
    d = ImageDraw.Draw(bg)
    D.tracked(d, title, D.serif_bold(int(size * 0.042)), (38, 44, 54), int(size * 0.075),
              cx=size // 2, extra=int(size * 0.0015))
    d.line([size * 0.33, size * 0.155, size * 0.67, size * 0.155], fill=(176, 141, 63), width=3)
    D.tracked(d, "Print at home. Instant download.", D.sans(int(size * 0.026)), (96, 102, 112),
              int(size * 0.80), cx=size // 2, extra=2)
    D.tracked(d, "Three printable sets, one table.", D.sans_light(int(size * 0.022)),
              (132, 136, 144), int(size * 0.855), cx=size // 2, extra=1)
    bg.save(out, quality=93)


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    pal = D.PALETTES["ivory-navy"]
    pieces = [B.card_image(B.BLESSINGS[0], pal),
              G.night_card(1, G.PROMPTS[0], pal),
              D.draw_tag((900, 1200), "star", pal, "hanukkah", line="NIGHT ONE")]
    three_up(pieces, "Hanukkah Table Bundle", OUT / "cover.png")
    I.framed(pieces[0]).save(OUT / "listing-blessings.png", quality=92)
    I.framed(pieces[1]).save(OUT / "listing-nights.png", quality=92)
    print("wrote", OUT / "cover.png")


def description():
    return (
        "The whole table in one purchase.\n\n"
        "Three printable sets that belong together: the candle lighting blessings, the eight night "
        "cards for a grandchild, and the gift kit with tags, labels and a note card. One download, "
        "one print session, one table that looks planned.\n\n"
        "WHAT YOU GET\n"
        "- Blessings cards: Hebrew, transliteration and English, plus how to light\n"
        "- Eight night cards: one card for each night, with a prompt on each, plus images to text\n"
        "- Gift kit: eight numbered tags, eight wrap labels and one note card\n"
        "- US Letter and A4 in every file\n\n"
        "PRINT IT OR SEND IT\n"
        "- Print at home, or from your phone with AirPrint or Google Print.\n"
        "- Open wavebreak8-card.pages.dev, type two names, and send the link.\n\n"
        "GOOD TO KNOW\n"
        "- God's name is written in the short form on the blessings cards, as on most printed cards.\n"
        "- Nothing is editable, and nothing ships. These are digital files you print.\n"
        "- Bought separately the three sets cost more. This is the bundle price.\n\n"
        "If anything will not print, message me and I will fix it or refund it.\n"
    )


def publish():
    build()
    token = etsy.access_token()
    title = ("Hanukkah Table Bundle, Blessings Cards, Eight Night Cards, Gift Tags, "
             "Printable Set, Print at Home")
    desc = description()
    tags = ["hanukkah bundle", "hanukkah printable", "candle lighting", "gift tags",
            "eight nights", "hanukkah cards", "jewish printable", "print at home",
            "digital download", "hanukkah decor", "table setting", "grandparent gift",
            "hanukkah gift"]
    fields = [("quantity", "999"), ("title", title), ("description", desc), ("price", "14.00"),
              ("who_made", "i_did"), ("when_made", "2020_2026"), ("taxonomy_id", 1272),
              ("type", "download"), ("is_supply", "false"), ("is_customizable", "false"),
              ("should_auto_renew", "true"), ("tags", ", ".join(tags))]
    row = P.post_form(f"{etsy.API}/v3/application/shops/{etsy.SHOP_ID}/listings", fields, token)
    lid = row["listing_id"]
    for rank, (_label, path) in enumerate(FILES, start=1):
        P.upload("files", lid, path, token, content_type="application/pdf", rank=rank)
    P.upload("files", lid, IMAGES, token, content_type="application/zip", rank=4)
    P.upload("images", lid, OUT / "cover.png", token, rank=1)
    P.upload("images", lid, OUT / "listing-blessings.png", token, rank=2)
    P.upload("images", lid, OUT / "listing-nights.png", token, rank=3)
    r = P.post_form(f"{etsy.API}/v3/application/shops/{etsy.SHOP_ID}/listings/{lid}",
                    [("state", "active")], token, method="PATCH")
    print(f"{lid} state {r.get('state')}")
    rows = json.loads(P.LEDGER.read_text(encoding="utf-8"))
    rows.append({"slug": "hanukkah-table", "listing_id": lid, "price": "14.00", "title": title,
                 "file": "bundle of three PDFs"})
    P.LEDGER.write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")
    print("recorded")


def replace():
    """Put the rebuilt files and photos on the live bundle, keeping its listing id."""
    build()
    P.replace(P.ledger_id("hanukkah-table"),
              [(path, "application/pdf") for _label, path in FILES] + [(IMAGES, "application/zip")],
              [OUT / "cover.png", OUT / "listing-blessings.png", OUT / "listing-nights.png"],
              [("description", description())])


def main(argv):
    if "--replace" in argv:
        replace()
    elif "--publish" in argv:
        publish()
    else:
        build()


if __name__ == "__main__":
    main(sys.argv)
