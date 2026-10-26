#!/usr/bin/env python3
"""etsy_blessings.py - Hanukkah candle lighting cards: Hebrew, transliteration and English.

    python etsy_blessings.py --slug blessings-navy            # build
    python etsy_blessings.py --slug blessings-navy --publish  # build and put it live
    python etsy_blessings.py --slug blessings-navy --replace  # rebuild, swap onto the live listing

The avatar is the adult who lights the candles in front of family and cannot read Hebrew
comfortably. So the card has to be readable at arm's length: the Hebrew for the record, the
transliteration in the largest line, the English underneath.

The Hebrew here is UNPOINTED. Pillow on this machine has no libraqm, so vowel marks would be
placed as separate spacing glyphs and look broken. The listing says so plainly.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, features

import etsy_design as D
import etsy_images as I

# With libraqm Pillow lays Hebrew out right to left itself; reversing as well would print it backwards.
RAQM = features.check("raqm")
OUT = D.OUT / "blessings"
# God's names in the short forms printed cards use, ha-shem and elokeinu, never in full: many
# buyers will not throw away paper that carries the full names (owner yes, 2026-10-25).
NAME = "\u05d4\u05f3 \u05d0\u05dc\u05e7\u05d9\u05e0\u05d5"
CARD = (1500, 2100)

BLESSINGS = [
    {
        "title": "BLESSING OVER THE CANDLES",
        "hebrew": f"\u05d1\u05e8\u05d5\u05da \u05d0\u05ea\u05d4 {NAME} "
                  "\u05de\u05dc\u05da \u05d4\u05e2\u05d5\u05dc\u05dd \u05d0\u05e9\u05e8 \u05e7\u05d3\u05e9\u05e0\u05d5 "
                  "\u05d1\u05de\u05e6\u05d5\u05d5\u05ea\u05d9\u05d5 \u05d5\u05e6\u05d5\u05d5\u05e0\u05d5 "
                  "\u05dc\u05d4\u05d3\u05dc\u05d9\u05e7 \u05e0\u05e8 \u05e9\u05dc \u05d7\u05e0\u05d5\u05db\u05d4",
        "translit": "Baruch atah Adonai, Eloheinu Melech ha'olam, asher kid'shanu b'mitzvotav "
                    "v'tzivanu l'hadlik ner shel Hanukkah.",
        "english": "Blessed are You, Lord our God, King of the universe, who has made us holy "
                   "with His commandments and commanded us to light the Hanukkah candle.",
        "note": "",
    },
    {
        "title": "BLESSING FOR THE MIRACLE",
        "hebrew": f"\u05d1\u05e8\u05d5\u05da \u05d0\u05ea\u05d4 {NAME} "
                  "\u05de\u05dc\u05da \u05d4\u05e2\u05d5\u05dc\u05dd \u05e9\u05e2\u05e9\u05d4 \u05e0\u05e1\u05d9\u05dd "
                  "\u05dc\u05d0\u05d1\u05d5\u05ea\u05d9\u05e0\u05d5 \u05d1\u05d9\u05de\u05d9\u05dd \u05d4\u05d4\u05dd "
                  "\u05d1\u05d6\u05de\u05df \u05d4\u05d6\u05d4",
        "translit": "Baruch atah Adonai, Eloheinu Melech ha'olam, she'asah nissim la'avoteinu "
                    "bayamim hahem bazman hazeh.",
        "english": "Blessed are You, Lord our God, King of the universe, who performed miracles "
                   "for our ancestors in those days, at this time.",
        "note": "",
    },
    {
        "title": "SHEHECHEYANU",
        "hebrew": f"\u05d1\u05e8\u05d5\u05da \u05d0\u05ea\u05d4 {NAME} "
                  "\u05de\u05dc\u05da \u05d4\u05e2\u05d5\u05dc\u05dd \u05e9\u05d4\u05d7\u05d9\u05d9\u05e0\u05d5 "
                  "\u05d5\u05e7\u05d9\u05de\u05e0\u05d5 \u05d5\u05d4\u05d2\u05d9\u05e2\u05e0\u05d5 \u05dc\u05d6\u05de\u05df "
                  "\u05d4\u05d6\u05d4",
        "translit": "Baruch atah Adonai, Eloheinu Melech ha'olam, shehecheyanu v'kiy'manu "
                    "v'higiyanu lazman hazeh.",
        "english": "Blessed are You, Lord our God, King of the universe, who has kept us alive, "
                   "sustained us, and brought us to this season.",
        "note": "First night only.",
    },
]

HOW_TO = [
    "Light the shamash and hold it.",
    "Say the first two blessings before lighting any candle.",
    "Light the candles from left to right, newest first.",
    "On the first night only, say Shehecheyanu.",
    "Place the shamash in its own holder.",
]


def border(d, w, h, pal, inset=0.045):
    ink, gold = pal["ink"], pal["accent"]
    d.rectangle([w * inset, h * inset, w * (1 - inset), h * (1 - inset)], outline=ink, width=4)
    d.rectangle([w * (inset + 0.012), h * (inset + 0.010), w * (1 - inset - 0.012), h * (1 - inset - 0.010)],
                outline=gold, width=2)


def wrapped(d, text, font, width, cx, y, fill, gap=1.35):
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
        y += font.size * gap
    return y


def card_image(b, pal):
    w, h = CARD
    img = Image.new("RGB", (w, h), pal["paper"])
    d = ImageDraw.Draw(img)
    ink, gold = pal["ink"], pal["accent"]
    border(d, w, h, pal)
    D.tracked(d, b["title"], D.sans(int(w * 0.028)), ink, int(h * 0.10), cx=w // 2,
              extra=int(w * 0.008))
    d.line([w * 0.30, int(h * 0.15), w * 0.70, int(h * 0.15)], fill=gold, width=2)
    D.motif(d, w // 2, int(h * 0.235), int(w * 0.12), int(w * 0.11), "star", ink, gold, 5)

    fh = D.hebrew(int(w * 0.048))
    y = int(h * 0.33)
    for line in wrap_hebrew(d, b["hebrew"], fh, w * 0.86):
        tw = d.textlength(line, font=fh)
        d.text((w // 2 - tw / 2, y), line, font=fh, fill=ink)
        y += fh.size * 1.85

    y += int(h * 0.03)
    y = wrapped(d, b["translit"], D.serif_italic(int(w * 0.040)), w * 0.82, w // 2, y, (40, 44, 54))
    y += int(h * 0.035)
    wrapped(d, b["english"], D.serif(int(w * 0.027)), w * 0.78, w // 2, y, (104, 100, 92))
    if b["note"]:
        D.tracked(d, b["note"].upper(), D.sans(int(w * 0.018)), gold, int(h * 0.86), cx=w // 2,
                  extra=int(w * 0.004))
    for dx in (-int(w * 0.014), 0, int(w * 0.014)):
        d.ellipse([w / 2 + dx - 2, int(h * 0.915), w / 2 + dx + 2, int(h * 0.915) + 4], fill=gold)
    return img


def wrap_hebrew(d, text, font, width):
    """Wrap in logical order, then reverse each line for display.

    Reversing the whole passage first would reverse the LINE order too, which put the end of the
    blessing at the top. Each line is reversed on its own, and the first line stays first.
    """
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if d.textlength(trial if RAQM else trial[::-1], font=font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines if RAQM else [line[::-1] for line in lines]


def how_to_image(pal):
    w, h = CARD
    img = Image.new("RGB", (w, h), pal["paper"])
    d = ImageDraw.Draw(img)
    ink, gold = pal["ink"], pal["accent"]
    border(d, w, h, pal)
    D.tracked(d, "HOW TO LIGHT", D.sans(int(w * 0.030)), ink, int(h * 0.09), cx=w // 2,
              extra=int(w * 0.008))
    d.line([w * 0.32, int(h * 0.135), w * 0.68, int(h * 0.135)], fill=gold, width=2)
    y = int(h * 0.22)
    for i, step in enumerate(HOW_TO, start=1):
        d.text((w * 0.12, y), str(i), font=D.serif_bold(int(w * 0.032)), fill=gold)
        wrapped(d, step, D.serif(int(w * 0.028)), w * 0.68, w * 0.54, y, ink)
        y += int(h * 0.105)
    bottom = ("The Hebrew on these cards is printed without vowel marks. The transliteration is the "
              "line to read aloud.")
    wrapped(d, bottom, D.serif_italic(int(w * 0.021)), w * 0.74, w // 2, int(h * 0.80),
            (104, 100, 92))
    return img


def build(slug, palette, title):
    pal = D.PALETTES[palette]
    out = OUT / slug
    out.mkdir(parents=True, exist_ok=True)
    cards = [card_image(b, pal) for b in BLESSINGS] + [how_to_image(pal)]
    pages = []
    for size in (D.LETTER, D.A4):
        for c in cards:
            pages.append(D.compose(size, [c], 1, 1, CARD, pal["paper"]))
    pages[0].save(out / "print.pdf", save_all=True, append_images=pages[1:], resolution=D.DPI)
    D.cover_pair([cards[0], cards[2]], title, "Print at home. Instant download.",
                 "Four cards. Hebrew, transliteration, English. US Letter and A4.", out / "cover.png")
    I.framed(cards[1]).save(out / "listing-card.png", quality=92)
    I.framed(cards[3]).save(out / "listing-howto.png", quality=92)
    return out


def description():
    return (
        "Stand at the candles without guessing.\n\n"
        "Four printable cards for the Hanukkah candle lighting: the blessing over the candles, the "
        "blessing for the miracle, Shehecheyanu for the first night, and a card with the order of "
        "the lighting. Each blessing shows the Hebrew, the transliteration in the largest line, "
        "and the English underneath.\n\n"
        "WHAT YOU GET\n"
        "- One PDF, four cards, each on its own page, in US Letter and A4\n"
        "- Hebrew, transliteration and English on every blessing card\n"
        "- A how to light card with the five steps\n"
        "- Large type, readable at arm's length by candlelight\n\n"
        "WHO IT IS FOR\n"
        "- Anyone who lights the candles in front of family and does not read Hebrew comfortably.\n"
        "- A partner or friend hosting their first Hanukkah.\n"
        "- A household that wants the words on the table, not on a phone screen.\n\n"
        "GOOD TO KNOW\n"
        "- The Hebrew is printed without vowel marks, the way it appears on many cards. The "
        "transliteration is the line to read aloud, and it is set larger for that reason.\n"
        "- God's name is written in the short form, as on most printed cards.\n"
        "- Not editable, and nothing ships. This is a digital file you print.\n\n"
        "If it will not print, message me and I will fix it or refund it.\n"
    )


META = {
    "blessings-navy": ("ivory-navy", "Hanukkah Blessings Cards, Navy",
                       "Hanukkah Blessings Cards, Hebrew, Transliteration, English, Navy, Printable"),
    "blessings-gold": ("ivory-gold", "Hanukkah Blessings Cards, Gold",
                       "Hanukkah Blessings Cards, Hebrew, Transliteration, English, Gold, Printable"),
}
PRICE = "5.00"
TAXONOMY_CARDS = 1272
TAGS = ["hanukkah blessings", "candle lighting card", "hebrew blessings", "hanukkah printable",
        "chanukah prayer", "transliteration", "jewish printable", "hanukkah card",
        "print at home", "digital download", "shehecheyanu", "table card", "hanukkah decor"]


def publish(slug):
    import etsy
    import etsy_publish as P
    palette, cover_title, title = META[slug]
    folder = build(slug, palette, cover_title)
    token = etsy.access_token()
    fields = [("quantity", "999"), ("title", title), ("description", description()),
              ("price", PRICE), ("who_made", "i_did"), ("when_made", "2020_2026"),
              ("taxonomy_id", TAXONOMY_CARDS), ("type", "download"), ("is_supply", "false"),
              ("is_customizable", "false"), ("should_auto_renew", "true"),
              ("tags", ", ".join(TAGS))]
    row = P.post_form(f"{etsy.API}/v3/application/shops/{etsy.SHOP_ID}/listings", fields, token)
    lid = row["listing_id"]
    P.upload("files", lid, folder / "print.pdf", token, content_type="application/pdf")
    P.upload("images", lid, folder / "cover.png", token, rank=1)
    P.upload("images", lid, folder / "listing-card.png", token, rank=2)
    P.upload("images", lid, folder / "listing-howto.png", token, rank=3)
    r = P.post_form(f"{etsy.API}/v3/application/shops/{etsy.SHOP_ID}/listings/{lid}",
                    [("state", "active")], token, method="PATCH")
    print(f"{lid} state {r.get('state')}")
    rows = json.loads(P.LEDGER.read_text(encoding="utf-8"))
    rows.append({"slug": slug, "listing_id": lid, "price": PRICE, "title": title,
                 "file": str((folder / "print.pdf").relative_to(P.HERE))})
    P.LEDGER.write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")
    print("recorded")


def main(argv):
    slug = "blessings-navy"
    if "--slug" in argv:
        slug = argv[argv.index("--slug") + 1]
    if "--publish" in argv:
        publish(slug)
        return
    if "--replace" in argv:
        import etsy_publish as P
        palette, cover_title, _ = META[slug]
        folder = build(slug, palette, cover_title)
        P.replace(P.ledger_id(slug), [(folder / "print.pdf", "application/pdf")],
                  [folder / "cover.png", folder / "listing-card.png", folder / "listing-howto.png"],
                  [("description", description())])
        return
    palette, title, _ = META[slug]
    print("wrote", build(slug, palette, title))


if __name__ == "__main__":
    main(sys.argv)
