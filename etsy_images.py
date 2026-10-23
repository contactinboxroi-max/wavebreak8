#!/usr/bin/env python3
"""etsy_images.py - build the listing images for a kit from the same files that make the PDF.

    python etsy_images.py --slug ivory-navy-star   # writes listing-2..6.png into the kit folder

Five images beside the cover, each answering one buyer question: the tag sheet, the label sheet,
the card, what you actually get, and how big a tag is.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

import etsy_design as D
import etsy

OUT = D.OUT / "kits"
BG = (244, 240, 232)


def framed(img, size=2000, box=(0.84, 0.80)):
    canvas = Image.new("RGB", (size, size), BG)
    s = min(int(size * box[0]) / img.width, int(size * box[1]) / img.height)
    w, h = int(img.width * s), int(img.height * s)
    x, y = (size - w) // 2, (size - h) // 2
    sh = Image.new("L", (size, size), 0)
    ImageDraw.Draw(sh).rectangle([x + 12, y + 22, x + w + 12, y + h + 22], fill=120)
    sh = sh.filter(ImageFilter.GaussianBlur(26))
    canvas.paste(Image.new("RGB", (size, size), (120, 110, 96)), (0, 0), sh)
    canvas.paste(img.resize((w, h), Image.LANCZOS), (x, y))
    return canvas


def get_card(pal, size=2000):
    img = Image.new("RGB", (size, size), BG)
    d = ImageDraw.Draw(img)
    ink, gold = pal["ink"], pal["accent"]
    D.tracked(d, "WHAT YOU GET", D.sans(size // 28), ink, size // 10, cx=size // 2, extra=8)
    d.line([size * 0.33, int(size * 0.175), size * 0.67, int(size * 0.175)], fill=gold, width=4)
    rows = [("8 numbered tags", "Night One to Night Eight"),
            ("8 wrap labels", "one for each gift"),
            ("1 note card", "5 by 7 inches"),
            ("US Letter and A4", "both sizes in the same file"),
            ("Instant download", "nothing ships")]
    y = int(size * 0.26)
    for big, small in rows:
        d.ellipse([size * 0.12, y + 10, size * 0.12 + 14, y + 24], fill=gold)
        d.text((size * 0.155, y), big, font=D.serif_bold(size // 26), fill=ink)
        d.text((size * 0.155, y + int(size * 0.052)), small, font=D.sans(size // 40), fill=(110, 112, 120))
        y += int(size * 0.125)
    return img


def size_card(tag, pal, size=2000):
    img = Image.new("RGB", (size, size), BG)
    d = ImageDraw.Draw(img)
    ink, gold = pal["ink"], pal["accent"]
    tw, th = int(size * 0.34), int(size * 0.60)
    tag_resized = tag.resize((tw, th), Image.LANCZOS)
    x, y = int(size * 0.16), int(size * 0.12)
    sh = Image.new("L", (size, size), 0)
    ImageDraw.Draw(sh).rectangle([x + 10, y + 16, x + tw + 10, y + th + 16], fill=130)
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    img.paste(Image.new("RGB", (size, size), (120, 110, 96)), (0, 0), sh)
    img.paste(tag_resized, (x, y))
    # width ruler under the tag
    ry = y + th + int(size * 0.035)
    d.line([x, ry, x + tw, ry], fill=ink, width=4)
    for i in range(9):
        px = x + tw * i / 8
        d.line([px, ry - 6, px, ry + (18 if i % 4 == 0 else 10)], fill=ink, width=3)
    D.tracked(d, "2 INCHES", D.sans(size // 40), ink, ry + int(size * 0.022), cx=x + tw // 2, extra=4)
    # height ruler to the right of the tag
    rx = x + tw + int(size * 0.045)
    d.line([rx, y, rx, y + th], fill=ink, width=4)
    for i in range(8):
        py = y + th * i / 7
        d.line([rx - 6, py, rx + (18 if i % 2 == 0 else 10), py], fill=ink, width=3)
    for i, label in enumerate(("3.5 in", "Tag shown at 100 percent at 300 dpi")):
        d.text((int(size * 0.58), int(size * 0.25) + i * int(size * 0.09)),
               label, font=(D.serif_bold(size // 26) if i == 0 else D.sans(size // 40)), fill=ink)
    d.line([size * 0.58, int(size * 0.335), size * 0.88, int(size * 0.335)], fill=gold, width=3)
    d.text((int(size * 0.58), int(size * 0.50)),
           "Print at 100 percent.\nDo not use fit to page.", font=D.sans(size // 38), fill=(90, 92, 100))
    return img


def share_card(pal, kind, key, w=1200, h=1500):
    """A greeting image with no name lines, sized for a text or a chat, sent as a picture."""
    img = Image.new("RGB", (w, h), pal["paper"])
    d = ImageDraw.Draw(img)
    ink, gold = pal["ink"], pal["accent"]
    d.rectangle([int(w * 0.055), int(h * 0.045), w - int(w * 0.055), h - int(h * 0.045)],
                outline=ink, width=max(2, int(w * 0.004)))
    d.rectangle([int(w * 0.075), int(h * 0.062), w - int(w * 0.075), h - int(h * 0.062)],
                outline=gold, width=2)
    fh = D.hebrew(int(w * 0.070))
    shown = D.HEBREW[::-1]
    tw = d.textlength(shown, font=fh)
    d.text(((w - tw) / 2, int(h * 0.10)), shown, font=fh, fill=gold)
    D.motif(d, w // 2, int(h * 0.36), int(w * 0.34), int(w * 0.30), kind, ink, gold, max(4, int(w * 0.007)))
    y = int(h * 0.54)
    half = int(w * 0.13)
    d.line([w // 2 - half, y, w // 2 + half, y], fill=gold, width=2)
    dd = int(w * 0.010)
    d.polygon([(w // 2, y - dd), (w // 2 + dd, y), (w // 2, y + dd), (w // 2 - dd, y)], fill=gold)
    D.tracked(d, D.WORDING[key][0], D.sans(int(w * 0.050)), ink, int(h * 0.585), cx=w // 2,
              extra=int(w * 0.012))
    msg = "Wishing you eight bright nights"
    fm = D.serif_italic(int(w * 0.040))
    twm = d.textlength(msg, font=fm)
    d.text(((w - twm) / 2, int(h * 0.655)), msg, font=fm, fill=(96, 92, 84))
    for dx in (-int(w * 0.016), 0, int(w * 0.016)):
        d.ellipse([w / 2 + dx - 2, int(h * 0.90), w / 2 + dx + 2, int(h * 0.90) + 4], fill=gold)
    return img


def share_story(pal, kind, key, w=1080, h=1920):
    img = Image.new("RGB", (w, h), pal["paper"])
    d = ImageDraw.Draw(img)
    ink, gold = pal["ink"], pal["accent"]
    d.rectangle([int(w * 0.055), int(h * 0.035), w - int(w * 0.055), h - int(h * 0.035)],
                outline=ink, width=max(2, int(w * 0.004)))
    d.rectangle([int(w * 0.075), int(h * 0.050), w - int(w * 0.075), h - int(h * 0.050)],
                outline=gold, width=2)
    fh = D.hebrew(int(w * 0.085))
    shown = D.HEBREW[::-1]
    tw = d.textlength(shown, font=fh)
    d.text(((w - tw) / 2, int(h * 0.09)), shown, font=fh, fill=gold)
    D.motif(d, w // 2, int(h * 0.38), int(w * 0.40), int(w * 0.32), kind, ink, gold, max(4, int(w * 0.008)))
    y = int(h * 0.58)
    half = int(w * 0.16)
    d.line([w // 2 - half, y, w // 2 + half, y], fill=gold, width=2)
    dd = int(w * 0.012)
    d.polygon([(w // 2, y - dd), (w // 2 + dd, y), (w // 2, y + dd), (w // 2 - dd, y)], fill=gold)
    D.tracked(d, D.WORDING[key][0], D.sans(int(w * 0.056)), ink, int(h * 0.615), cx=w // 2,
              extra=int(w * 0.010))
    msg = "Wishing you eight bright nights"
    fm = D.serif_italic(int(w * 0.044))
    twm = d.textlength(msg, font=fm)
    d.text(((w - twm) / 2, int(h * 0.675)), msg, font=fm, fill=(96, 92, 84))
    for dx in (-int(w * 0.018), 0, int(w * 0.018)):
        d.ellipse([w / 2 + dx - 2, int(h * 0.90), w / 2 + dx + 2, int(h * 0.90) + 4], fill=gold)
    return img


def build(slug):
    row = [k for k in D.KITS if k[0] == slug][0]
    _, palette, key, kind, _title = row
    pal = D.PALETTES[palette]
    folder = OUT / slug
    pages = {
        "tags": D.compose(D.LETTER, [D.draw_tag(D.TAG, kind, pal, key, line=f"NIGHT {n}") for n in D.NUM[:4]],
                          2, 2, D.TAG, pal["paper"]),
        "labels": D.compose(D.LETTER, [D.draw_label(D.LABEL, kind, pal, key) for _ in range(8)],
                            2, 4, D.LABEL, pal["paper"]),
        "card": D.compose(D.LETTER, [D.draw_card(D.CARD, kind, pal, key)], 1, 1, D.CARD, pal["paper"]),
    }
    hero = D.draw_tag((820, 1435), kind, pal, key, line="NIGHT ONE")
    written = []
    for name, img in (("tags", pages["tags"]), ("labels", pages["labels"]), ("card", pages["card"])):
        p = folder / f"listing-{name}.png"
        framed(img).save(p, quality=92)
        written.append(p)
    p = folder / "listing-what.png"
    get_card(pal).save(p, quality=92)
    written.append(p)
    p = folder / "listing-size.png"
    size_card(hero, pal).save(p, quality=92)
    written.append(p)
    p = folder / "share-card.png"
    share_card(pal, kind, key).save(p, quality=90)
    written.append(p)
    p = folder / "share-story.png"
    share_story(pal, kind, key).save(p, quality=90)
    written.append(p)
    return written


def main(argv):
    slugs = [a for a in argv if a in [k[0] for k in D.KITS]]
    if "--slug" in argv:
        slugs = [argv[argv.index("--slug") + 1]]
    if not slugs:
        sys.exit("Usage: python etsy_images.py --slug <kit>")
    for slug in slugs:
        for p in build(slug):
            print("wrote", p.relative_to(D.HERE))


if __name__ == "__main__":
    main(sys.argv)
