#!/usr/bin/env python3
"""etsy_games.py - publish the game printables (bingo first) and keep the same ledger.

    python etsy_games.py --slug hanukkah-bingo-navy
"""
import json
import random
import sys
import time
from pathlib import Path

import etsy
import etsy_bingo as B
import etsy_design as D
import etsy_images as I
import etsy_publish as P

GAMES = {
    "hanukkah-bingo-navy": {
        "title": "Hanukkah Bingo, 30 Printable Cards and Call List, Navy, Print at Home",
        "palette": "ivory-navy",
        "blurb": "navy",
    },
    "hanukkah-bingo-gold": {
        "title": "Hanukkah Bingo, 30 Printable Cards and Call List, Gold, Print at Home",
        "palette": "ivory-gold",
        "blurb": "gold",
    },
    "hanukkah-bingo-sage": {
        "title": "Hanukkah Bingo, 30 Printable Cards and Call List, Sage, Print at Home",
        "palette": "white-sage",
        "blurb": "sage",
    },
}
PRICE = "7.00"
TAXONOMY_PARTY_GAMES = 1350
TAGS = ["hanukkah bingo", "bingo game", "printable bingo", "hanukkah game", "family game night",
        "holiday party game", "hanukkah printable", "kids activity", "party game",
        "digital download", "print at home", "jewish games", "class party"]


def description(blurb):
    return (
        "Thirty different bingo cards, one call list, and no two winners the same.\n\n"
        f"A printable Hanukkah bingo set in {blurb}: 30 unique 5 by 5 cards, a call list, and a "
        "free space in the middle. Print as many as the table needs, or print one per guest and "
        "keep the rest for next year.\n\n"
        "WHAT YOU GET\n"
        "- One PDF, 31 pages: 30 bingo cards and 1 call list\n"
        "- US Letter and A4, both in the same file\n"
        "- Each card is different, so nobody shares a board\n"
        "- Text squares, not pictures, so nothing prints blurry or wrong\n\n"
        "HOW IT WORKS\n"
        "- Print the cards on plain paper, one per player.\n"
        "- Cut out the call list and tick each square as you call it.\n"
        "- First to five in a row wins.\n\n"
        "SEND A LINK INSTEAD\n"
        "- Open wavebreak8-card.pages.dev, type two names, and send the link.\n"
        "- The card opens with confetti. Nothing is stored on a server.\n\n"
        "GOOD TO KNOW\n"
        "- Not editable. The cards are ready to print.\n"
        "- Nothing ships. This is a digital file.\n\n"
        "If it will not print, message me and I will fix it or refund it.\n"
    )


def listing_images(slug, palette):
    pal = D.PALETTES[palette]
    rng = random.Random(7)
    items = rng.sample(B.POOL, 24)
    card = B.board(items, pal, 1)
    call = B.call_list(pal)
    folder = B.OUT / slug
    I.framed(card).save(folder / "listing-card.png", quality=92)
    I.framed(call).save(folder / "listing-call.png", quality=92)
    return folder


def publish(slug):
    meta = GAMES[slug]
    folder = listing_images(slug, meta["palette"])
    pdf = folder / "print.pdf"
    token = etsy.access_token()
    fields = [("quantity", "999"), ("title", meta["title"]), ("description", description(meta["blurb"])),
              ("price", PRICE), ("who_made", "i_did"), ("when_made", "2020_2026"),
              ("taxonomy_id", TAXONOMY_PARTY_GAMES), ("type", "download"),
              ("is_supply", "false"), ("is_customizable", "false"), ("should_auto_renew", "true"),
              ("tags", ", ".join(TAGS))]
    row = P.post_form(f"{etsy.API}/v3/application/shops/{etsy.SHOP_ID}/listings", fields, token)
    lid = row["listing_id"]
    print(f"draft {lid}")
    P.upload("files", lid, pdf, token, content_type="application/pdf")
    P.upload("images", lid, folder / "cover.png", token, rank=1)
    P.upload("images", lid, folder / "listing-card.png", token, rank=2)
    P.upload("images", lid, folder / "listing-call.png", token, rank=3)
    r = P.post_form(f"{etsy.API}/v3/application/shops/{etsy.SHOP_ID}/listings/{lid}",
                    [("state", "active")], token, method="PATCH")
    print(f"{lid} state {r.get('state')}")
    rows = json.loads(P.LEDGER.read_text(encoding="utf-8"))
    rows.append({"slug": slug, "listing_id": lid, "price": PRICE, "title": meta["title"],
                 "file": str(pdf.relative_to(P.HERE))})
    P.LEDGER.write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")
    print("recorded")


def main(argv):
    slugs = [argv[argv.index("--slug") + 1]] if "--slug" in argv else list(GAMES)
    for s in slugs:
        print("==", s)
        publish(s)
        time.sleep(0.5)


if __name__ == "__main__":
    main(sys.argv)
