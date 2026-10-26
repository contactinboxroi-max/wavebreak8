#!/usr/bin/env python3
"""etsy_publish.py - put an Etsy kit live: draft, digital file, then active.

    python etsy_publish.py --list            # kits found on disk
    python etsy_publish.py --slug ivory-navy-star --dry   # show the listing text only
    python etsy_publish.py --slug ivory-navy-star         # create, upload, activate
    python etsy_publish.py --slug ivory-gold-nights --retitle   # put the title above on the live one

One listing per kit. The digital file is the PDF already in the kit folder. Every listing id is
appended to product data/etsy/listings.json, the file the weekly read will use.
"""
import json
import sys
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

import etsy

HERE = Path(__file__).parent
KITS_DIR = HERE / "product data" / "etsy" / "kits"
LEDGER = HERE / "product data" / "etsy" / "listings.json"
SHOP_ID = etsy.SHOP_ID
TAXONOMY_TAGS = 1327          # Paper & Party Supplies > Paper > Stickers, Labels & Tags > Tags
PRICE = "8.00"
QUANTITY = 999
TAGS = ["hanukkah gift tags", "eight nights gift", "printable gift tags", "hanukkah printable",
        "gift wrap kit", "print at home", "digital download", "jewish gift tags",
        "holiday gift tags", "gift card holder", "text a gift tag", "print from phone",
        "last minute gift"]

TITLES = {
    "ivory-navy-star": "Hanukkah Gift Tags, Navy Star, Printable Eight Nights Wrap Kit",
    "ivory-gold-star": "Hanukkah Gift Tags, Gold Star, Printable Eight Nights Wrap Kit",
    "white-slate-dreidel": "Hanukkah Gift Tags, Slate Dreidel, Printable Eight Nights Wrap Kit",
    "white-sage-dreidel": "Hanukkah Gift Tags, Sage Dreidel, Printable Eight Nights Wrap Kit",
    "ivory-navy-gift": "Hanukkah Gift Tags, Navy Gift Box, Printable Eight Nights Wrap Kit",
    "ivory-gold-gift": "Hanukkah Gift Tags, Gold Gift Box, Printable Eight Nights Wrap Kit",
    "white-slate-coin": "Hanukkah Gift Tags, Slate Gelt Coin, Printable Eight Nights Set",
    "white-sage-coin": "Hanukkah Gift Tags, Sage Gelt Coin, Printable Eight Nights Set",
    "ivory-navy-dreidel": "Hanukkah Gift Tags, Navy Dreidel, Printable Eight Nights Wrap Kit",
    "ivory-gold-nights": "Hanukkah Gift Tags, Gold Star, Eight Nights Wording, Printable Set",
}


def description(slug):
    colour = "navy and gold" if "gold" in slug else ("slate" if "slate" in slug else "sage" if "sage" in slug else "navy")
    return (
        "Turn eight nights of gifts into a set that looks planned.\n\n"
        "This is a digital kit: eight numbered gift tags, eight matching wrap labels, and one note "
        f"card, in {colour}, designed to print at home.\n\n"
        "WHAT YOU GET\n"
        "- One PDF, 8 pages: 8 tags (Night One to Night Eight), 8 labels, 1 card\n"
        "- Two phone images: a square card and a story size, to text or post\n"
        "- US Letter and A4, both in the same file\n"
        "- Cut lines on every tag and label\n"
        "- Prints on plain paper or light card, no special settings\n\n"
        "PRINT IT OR SEND IT\n"
        "- Print at home on any printer, or from your phone with AirPrint or Google Print.\n"
        "- Or send the card image by text, WhatsApp or email. No app, no shipping, no wait.\n"
        "- The image has no name lines, so it works as the greeting on its own.\n\n"
        "SEND A LINK INSTEAD\n"
        "- Open wavebreak8-card.pages.dev, type the two names, and send the link.\n"
        "- The card opens for them with confetti. No app, no account.\n"
        "- The names travel inside the link only. Nothing is stored on a server.\n\n"
        "HOW IT WORKS\n"
        "- Pay, then download the PDF right away.\n"
        "- Print, cut on the lines, and thread string through the hole.\n"
        "- Write the names by hand.\n\n"
        "GOOD TO KNOW\n"
        "- Not editable. The names are written by hand.\n"
        "- Nothing ships. This is a digital file.\n"
        "- Gift cards, gifts and string are not included.\n\n"
        "If it will not print, message me and I will fix it or refund it.\n"
    )


def post_form(url, fields, token, method="POST"):
    import autonomy
    bad = [w for k, v in fields if k in ("title", "description") for _p, w in autonomy.copy_violations(v)]
    if bad:
        sys.exit("Refused, the text fails the copy check: " + "; ".join(sorted(set(bad))))
    data = urllib.parse.urlencode(fields, doseq=True).encode()
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Content-Type": "application/x-www-form-urlencoded",
        "x-api-key": f"{etsy.cfg('ETSY_API_KEY')}:{etsy.cfg('ETSY_SHARED_SECRET')}",
        "Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def upload(kind, listing_id, path, token, content_type=None, rank=1):
    """Upload a file part to a listing: kind is 'files' (the digital download) or 'images'."""
    boundary = "----wb" + uuid.uuid4().hex
    if content_type is None:
        content_type = "application/pdf" if kind == "files" else "image/png"
    field = "file" if kind == "files" else "image"
    parts = []
    for name, value in (("name", path.name), ("rank", str(rank))):
        if kind == "images" and name == "name":
            continue
        parts.append((f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n"
                      f"{value}\r\n").encode())
    parts.append((f"--{boundary}\r\nContent-Disposition: form-data; name=\"{field}\"; "
                  f"filename=\"{path.name}\"\r\nContent-Type: {content_type}\r\n\r\n").encode()
                 + path.read_bytes() + b"\r\n")
    parts.append(f"--{boundary}--\r\n".encode())
    req = urllib.request.Request(
        f"{etsy.API}/v3/application/shops/{SHOP_ID}/listings/{listing_id}/{kind}",
        data=b"".join(parts), method="POST",
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}",
                 "x-api-key": f"{etsy.cfg('ETSY_API_KEY')}:{etsy.cfg('ETSY_SHARED_SECRET')}",
                 "Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


def upload_file(listing_id, path, token):
    return upload("files", listing_id, path, token)


def upload_image(listing_id, path, token, rank=1):
    return upload("images", listing_id, path, token, rank=rank)


def replace(listing_id, files, images, fields=()):
    """Swap a live listing's download files and photos for new ones, keeping its id, views and
    favorites. files is [(path, content_type)], images is [path], fields are text to PATCH. The new
    ones go up before the old ones come down, so the listing is never left without a file."""
    token = etsy.access_token()
    base = f"{etsy.API}/v3/application/shops/{SHOP_ID}/listings/{listing_id}"
    old_files = [f["listing_file_id"] for f in
                 etsy.api(f"/v3/application/shops/{SHOP_ID}/listings/{listing_id}/files", token=token)["results"]]
    old_images = [i["listing_image_id"] for i in etsy.api(f"/v3/application/listings/{listing_id}/images")["results"]]
    def delete(kind, ids):
        for i in ids:
            req = urllib.request.Request(f"{base}/{kind}/{i}", method="DELETE", headers={
                "x-api-key": f"{etsy.cfg('ETSY_API_KEY')}:{etsy.cfg('ETSY_SHARED_SECRET')}",
                "Authorization": f"Bearer {token}"})
            urllib.request.urlopen(req, timeout=60).close()

    # Etsy holds at most 5 files a listing: past that, the old files come down first (the bundle's
    # 4 + 4 answered 400 on 2026-10-26). 0 sales then, so no buyer was mid-download.
    if len(old_files) + len(files) > 5:
        delete("files", old_files)
        old_files = []
    for rank, (path, ctype) in enumerate(files, start=1):
        upload("files", listing_id, path, token, content_type=ctype, rank=rank)
    for rank, path in enumerate(images, start=1):
        upload("images", listing_id, path, token, rank=rank)
    delete("files", old_files)
    delete("images", old_images)
    if fields:
        post_form(base, list(fields), token, method="PATCH")
    print(f"{listing_id}: {len(files)} file(s) and {len(images)} photo(s) replaced, "
          f"{len(old_files)} old file(s) and {len(old_images)} old photo(s) removed")


def ledger_id(slug):
    return next(r["listing_id"] for r in json.loads(LEDGER.read_text(encoding="utf-8")) if r["slug"] == slug)


def ledger_append(entry):
    rows = json.loads(LEDGER.read_text(encoding="utf-8")) if LEDGER.exists() else []
    rows.append(entry)
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    LEDGER.write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")


def publish(slug, live=True):
    folder = KITS_DIR / slug
    pdf = folder / "print.pdf"
    if not pdf.exists():
        sys.exit(f"No print.pdf in {folder}")
    token = etsy.access_token()
    fields = [("quantity", QUANTITY), ("title", TITLES[slug] + " or Text It"),
              ("description", description(slug)),
              ("price", PRICE), ("who_made", "i_did"), ("when_made", "2020_2026"),
              ("taxonomy_id", TAXONOMY_TAGS), ("type", "download"), ("is_supply", "false"),
              ("is_customizable", "false"), ("should_auto_renew", "true")]
    fields += [("tags", ", ".join(TAGS))]
    row = post_form(f"{etsy.API}/v3/application/shops/{SHOP_ID}/listings", fields, token)
    listing_id = row["listing_id"]
    print(f"draft created: {listing_id} | state {row.get('state')}")
    upload_file(listing_id, pdf, token)
    print("file uploaded")
    for rank, name in ((2, "share-card.png"), (3, "share-story.png")):
        p = folder / name
        if p.exists():
            upload("files", listing_id, p, token, content_type="image/png", rank=rank)
            print(f"{name} uploaded")
    upload_image(listing_id, folder / "cover.png", token)
    print("cover uploaded")
    if live:
        row = post_form(f"{etsy.API}/v3/application/shops/{SHOP_ID}/listings/{listing_id}",
                        [("state", "active")], token, method="PATCH")
        print(f"state now: {row.get('state')}")
    ledger_append({"slug": slug, "listing_id": listing_id, "price": PRICE,
                   "title": TITLES[slug], "file": str(pdf.relative_to(HERE))})
    print(f"recorded in {LEDGER.relative_to(HERE)}")


def main(argv):
    if "--list" in argv:
        for d in sorted(KITS_DIR.iterdir()):
            print(d.name)
        return
    if "--slug" not in argv:
        sys.exit("Usage: python etsy_publish.py --slug <kit> [--dry]")
    slug = argv[argv.index("--slug") + 1]
    if "--retitle" in argv:      # put TITLES[slug] on the live listing, nothing else
        lid = ledger_id(slug)
        post_form(f"{etsy.API}/v3/application/shops/{SHOP_ID}/listings/{lid}",
                  [("title", TITLES[slug] + " or Text It")], etsy.access_token(), method="PATCH")
        print(f"{lid} retitled: {TITLES[slug]} or Text It")
        return
    if "--dry" in argv:
        print(TITLES[slug])
        print(description(slug))
        print("tags:", ", ".join(TAGS), f"({len(TAGS)})")
        return
    publish(slug)


if __name__ == "__main__":
    main(sys.argv)
