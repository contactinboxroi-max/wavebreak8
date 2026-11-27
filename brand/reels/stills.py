"""Still posts for a brand account: one picture, a held line, a small line under it, the true label in the corner.

Owner, 2026-11-22: "Free posts, for now. Stills made the right way. Put many tests out there and double down on what
works. Follow marks rules and our own research." Mark's rule (docs/mark-gaps-2026-11-12.md, section 9): copy the
structure of a still that has run 7 days or more, change the brand, product and words; most tests are copies, a few
are new. Each still names the proven one it copies (`swipes`) and the candidate it tests (`tests`).

    python brand/reels/stills.py            render every still into brand/reels/<brand>/stills/, and a sheet of them
    python brand/reels/stills.py <name> ... render only those

Nothing here posts. Every word passes the same bans as the films (the product record's honesty block, the store's
copy rules, no dash). A still is cut only once its piece has passed stages 1 to 3 (experts/CONTEXT.md, pieces.py)."""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "reels/ads/balaclava-3pack"))
from studio import font                     # noqa: E402
import pieces                               # noqa: E402  (the stage checks, experts/CONTEXT.md)

W, H = 1080, 1350                           # Instagram's tallest feed picture, 4:5
GEM = REPO / "footage/gemini/stills"
KIT = REPO / "kit images"
PAGE = REPO / "cloudflare/pages/public/masks/img"
AI = "AI-made picture"
REAL = "Real product photo"
KEY = {"old-man-winter": "funny-face-balaclava-3pack"}
DASHES = (chr(8211), chr(8212))

STILLS = {"old-man-winter": [
    # F, the gift he did not ask for (brief experts/brands/old-man-winter/briefs/2026-11-22-wider-focus.md).
    dict(name="f-giftbox", tests="F", photo=GEM / "f-giftbox-01.jpg", label=AI,
         swipes="Mark's 'big benefit' still: one picture, one line; the gift box is F2's own first frame",
         line="He said he wanted\nnothing for Christmas.", under="One for him. Two for whoever laughs first."),
    dict(name="f-stocking", tests="F", photo=GEM / "f-stocking-01.jpg", label=AI, drop=230,
         swipes="the brief's F1: a stocking with an old face looking out of the top",
         line="He said he wanted\nnothing for Christmas.", under="One for him. Two for whoever laughs first."),
    # The proven structure for this mask: the three masks cut out on white, one line (several sellers, Meta Ad Library
    # read 2026-11-22, running since Oct 12 to Nov 20). Theirs carry a "50% OFF" badge; ours carries no price claim.
    dict(name="f-three-white", tests="F", masks=True, label=REAL,
         swipes="the three masks on white, the most run still for this mask (Ad Library 2026-11-22)",
         line="He said he wanted\nnothing for Christmas.", under="One for him. Two for whoever laughs first."),
    # The Black Friday receipt (owner "Yes reciept", 2026-11-23). `made`: a finished picture, drawn as a page
    # (brand/drafts/old-man-winter/black-friday/receipt.html) and saved as it is; `line` and `under` are the words on
    # it, for the same bans. Every number is the mask page's own sale. Delete once the sale is over.
    dict(name="bf-receipt", tests="Black Friday sale", label=REAL,
         made=REPO / "brand/drafts/old-man-winter/black-friday/receipt.png",
         swipes="dusan_here's 'receipt ad': the whole picture is a receipt with the discount (docs/instagram-saves.md)",
         line="OLD MAN WINTER CO.\nCASHIER: OLD MAN MOOD: GRUMPY\n3 PACK, ONE OF EACH FACE $39.99\n"
              "BLACK FRIDAY 20% OFF -$8.00\nUS SHIPPING FREE\nTOTAL $31.99",
         under="5 PACK: $59.99 NOW $47.99\n30 DAY FULL REFUND\nENDS MONDAY, NOVEMBER 30"),
    # The crew giveaway (owner "Yes, all three", 2026-11-27, brief 2026-11-27-mask-push.md move 5): the three masks as
    # they ship, the most run still for this mask, with the giveaway in place of the line. Delete after 2026-12-01.
    dict(name="giveaway", tests="crew giveaway", masks=True, label=REAL,
         swipes="the three masks on white, the most run still for this mask (Ad Library 2026-11-22)",
         line="GIVEAWAY\n3 crews win a 3 pack", under="Tag your ski crew below"),
    # The Black Friday share prompt (owner "yes", 2026-11-23), made and checked the same way. Delete with the receipt.
    dict(name="bf-airdrop", tests="Black Friday sale", label=REAL,
         made=REPO / "brand/drafts/old-man-winter/black-friday/airdrop.png",
         swipes="dusan_here's 'AirDrop ad': the sale arrives as a phone's share prompt (docs/instagram-saves.md)",
         line="AirDrop\n\"Grandpa\" would like to share\na Black Friday deal.\nDecline Accept",
         under="Old man ski masks, 3 pack $39.99 $31.99\nFree US shipping. Ends Monday, November 30."),
    # The brief experts/brands/old-man-winter/briefs/2026-11-23-seven-reels.md, stills T2 and T3 and carousel C2 made as
    # one picture each, for the empty still slots (owner, 2026-11-24: "Fill empty slots"). T1 (the deal) is not made:
    # research/findings/2026-11-24-q-0009.md found our 3 pack $12 above the dearest rival 3 pack, so proof, not price.
    # `board`: a picture on the light ground, words above and under it. `pair`: two cut out product photos side by
    # side, each row of `line` over its own picture.
    dict(name="real-buyers", tests="T3, proof for those who know us", board=PAGE / "buyers.jpg",
         label="Real buyers' own photos. The rating is our supplier's listing's.",
         swipes="psychologyofads, proof for people who know the brand; the mask page's own buyers block",
         line="Real buyers.\nTheir own photos.", under="4.6 stars from 259 buyer ratings."),
    dict(name="vs-plain", tests="T2, us against them",
         pair=(KIT / "balaclava_hood_hero.png", KIT / "balaclava_3pack_moustache.png"), label="Real product photos.",
         swipes="psychologyofads, us against them; the mask page's own table 'The Old Man Against A Plain Ski Mask'",
         line="Your ski mask\nHis ski mask", under="Only one of them gets a second look."),
    dict(name="vs-plain-grin", tests="T2, us against them, the grin's version",
         pair=(KIT / "balaclava_hood_hero.png", KIT / "balaclava_3pack_grin.png"), label="Real product photos.",
         swipes="vs-plain with the grin in place of the moustache (Mark: most tests are copies)",
         line="Your ski mask\nHis ski mask", under="Only one of them gets a second look."),
    dict(name="buddy-pick", tests="C2, which one are you, as one picture", masks=True, label=REAL,
         swipes="Mark's micro commitments (instagram-saves row 144): a picture that asks for an answer and a tag",
         line="Which one is\nyour ski buddy?", under="Tag him."),
]}


def fit(im, w, h):
    k = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    return im.crop(((im.width - w) // 2, (im.height - h) // 2, (im.width - w) // 2 + w, (im.height - h) // 2 + h))


def shade(im, top, bottom):
    """Darken a soft band at the top (`top` px) and the bottom (`bottom` px), so white words read on any picture."""
    mask = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(mask)
    for y in range(top):
        d.line([(0, y), (W, y)], fill=round(150 * (1 - y / top)))
    for y in range(H - bottom, H):
        d.line([(0, y), (W, y)], fill=round(170 * (y - (H - bottom)) / bottom))
    return Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), im, mask)


def centred(d, top, text, f, fill, shadow):
    y = top
    for row in text.split("\n"):
        w = d.textlength(row, font=f)
        if shadow:
            d.text((W / 2 - w / 2 + 3, y + 3), row, font=f, fill=(0, 0, 0, 170))
        d.text((W / 2 - w / 2, y), row, font=f, fill=fill)
        y += f.size + 10


def render(s):
    if s.get("made"):
        return fit(Image.open(s["made"]).convert("RGB"), W, H)
    if s.get("pair"):
        from animatic import cut_out
        im = Image.new("RGB", (W, H), (250, 248, 244))
        d = ImageDraw.Draw(im, "RGBA")
        for i, (path, word) in enumerate(zip(s["pair"], s["line"].split("\n"))):
            m = cut_out(path)
            m = m.crop(m.getbbox())
            k = min(460 / m.width, 760 / m.height)
            m = m.resize((round(m.width * k), round(m.height * k)), Image.LANCZOS)
            cx = W // 4 + i * W // 2
            im.paste(m, (cx - m.width // 2, 300 + (760 - m.height) // 2), m)
            f = font("Inter-SemiBold.otf", 60)
            d.text((cx - d.textlength(word, font=f) / 2, 170), word, font=f, fill=(25, 25, 25))
        centred(d, H - 140, s["under"], font("Inter-SemiBold.otf", 46), (25, 25, 25), False)
        d.text((28, H - 44), s["label"], font=font("Inter-Regular.otf", 24), fill=(90, 90, 90))
        return im
    if s.get("board"):
        im = Image.new("RGB", (W, H), (250, 248, 244))
        p = Image.open(s["board"]).convert("RGB")
        p = p.resize((860, round(860 * p.height / p.width)), Image.LANCZOS)
        im.paste(p, ((W - 860) // 2, 300))
        ink, sh, small = (25, 25, 25), False, (90, 90, 90)
    elif s.get("masks"):
        from animatic import cut_out
        im = Image.new("RGB", (W, H), (250, 248, 244))
        m = cut_out(KIT / "balaclava_3pack_hero.png")
        m = m.resize((900, round(900 * m.height / m.width)), Image.LANCZOS)
        im.paste(m, ((W - 900) // 2, 330), m)
        ink, sh, small = (25, 25, 25), False, (90, 90, 90)
    else:
        im = fit(Image.open(s["photo"]).convert("RGB"), W, H)
        if s.get("drop"):           # push the picture down so the words clear the face; the gap above is the
            from PIL import ImageFilter     # picture's own top row of pixels, stretched and blurred
            top = im.crop((0, 0, W, 40)).resize((W, s["drop"] + 40)).filter(ImageFilter.GaussianBlur(30))
            low = im.crop((0, 0, W, H - s["drop"]))
            im = Image.new("RGB", (W, H))
            im.paste(top, (0, 0))
            im.paste(low, (0, s["drop"]))
        im = shade(im, 380, 260)
        ink, sh, small = (255, 255, 255), True, (255, 255, 255, 200)
    d = ImageDraw.Draw(im, "RGBA")
    centred(d, 70, s["line"], font("Inter-SemiBold.otf", 74), ink, sh)
    centred(d, H - 140, s["under"], font("Inter-SemiBold.otf", 46), ink, sh)
    d.text((28, H - 44), s["label"], font=font("Inter-Regular.otf", 24), fill=small)
    return im


def words_bad(brand, s):
    import autonomy
    record = json.loads((REPO / "product data/products" / f"{KEY[brand]}.json").read_text(encoding="utf-8"))
    bad = []
    for text in (s["line"], s["under"]):
        low = text.lower()
        bad += [f"{w!r} is banned for this product" for w in record["honesty"]["banned"] if w.lower() in low]
        bad += [f"{pat!r} ({why})" for pat, why in autonomy.copy_violations(text, KEY[brand]) if pat != "repeated line"]
        bad += [f"a dash in {text!r}" for c in DASHES if c in text]
        bad += [f"a row over 30 letters: {row!r}" for row in text.split("\n") if len(row) > 44]
    return bad


def main(names):
    for brand, items in STILLS.items():
        out = HERE / brand / "stills"
        out.mkdir(exist_ok=True)
        done = []
        for s in items:
            if names and s["name"] not in names:
                continue
            bad = words_bad(brand, s)
            if bad:
                raise SystemExit(f"{s['name']}: " + "; ".join(bad))
            # A still made after 2026-11-22 is cut only once its piece has passed stages 1 to 3 (experts/CONTEXT.md)
            # and its picture is listed in its 3-shots.md; stills made before are in before-stages.txt.
            used = [s[k] for k in ("photo", "made", "board") if s.get(k)] + list(s.get("pair", ()))
            staged = pieces.gate(brand, s["name"], 3) + pieces.unlisted(brand, s["name"], used)
            if staged:
                print(f"{s['name']}: NOT CUT, its stages 1 to 3 are not done (experts/CONTEXT.md): " + "; ".join(staged))
                continue
            im = render(s)
            im.save(out / f"{s['name']}.jpg", quality=92)
            pieces.write_cut(brand, s["name"], "brand/reels/stills.py", out / f"{s['name']}.jpg", [],
                             f"{W} by {H}, the words passed the product's bans")
            done.append(im)
            print(out / f"{s['name']}.jpg")
        if done:
            sheet = Image.new("RGB", (360 * len(done), 450), "white")
            for i, im in enumerate(done):
                sheet.paste(im.resize((360, 450), Image.LANCZOS), (360 * i, 0))
            sheet.save(out / "sheet.jpg", quality=85)
            print(out / "sheet.jpg")


if __name__ == "__main__":
    main(sys.argv[1:])
