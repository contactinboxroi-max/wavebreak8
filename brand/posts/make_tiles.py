"""Word tiles for the three brand Instagram accounts (drafts for the owner's eye, 2026-11-14).

Three 1080 x 1080 tiles for each account, in the style seen on Hatori's grid: a line of words on a
picture, a number tile, and a no / no / yes tile. Every number is one already on the brand's page.
Run: python brand/posts/make_tiles.py  (writes brand/posts/tiles/ and tiles-sheet.jpg)
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

HERE = Path(__file__).parent
OUT = HERE / "tiles"
S = 1080
F = "C:/Windows/Fonts/"
GEORGIA, GEORGIA_B, GEORGIA_I = F + "georgia.ttf", F + "georgiab.ttf", F + "georgiai.ttf"
IMPACT, ARIAL, ARIAL_B = F + "impact.ttf", F + "arial.ttf", F + "arialbd.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, f, width):
    lines, line = [], ""
    for word in text.split():
        trial = (line + " " + word).strip()
        if d.textlength(trial, font=f) <= width:
            line = trial
        else:
            lines.append(line)
            line = word
    return lines + [line]


def block(d, text, f, x, y, width, fill, gap=1.22, center=False):
    """Draw wrapped text; return the y below it."""
    h = f.size * gap
    for line in wrap(d, text, f, width):
        w = d.textlength(line, font=f)
        d.text((x + (width - w) / 2 if center else x, y), line, font=f, fill=fill)
        y += h
    return y


def fit(d, text, path, size, width):
    """The largest font up to `size` that keeps `text` on one line of `width`."""
    while size > 20 and d.textlength(text, font=font(path, size)) > width:
        size -= 4
    return font(path, size)


def photo(path, dark=1.0):
    im = Image.open(path).convert("RGB").resize((S, S), Image.LANCZOS)
    return ImageEnhance.Brightness(im).enhance(dark) if dark != 1.0 else im


def save(im, account, n):
    p = OUT / account / f"t{n}.jpg"
    p.parent.mkdir(parents=True, exist_ok=True)
    im.save(p, quality=90)
    return p


def no_no_yes(bg, ink, soft, accent, face, rows, upper=False):
    im = Image.new("RGB", (S, S), bg)
    d = ImageDraw.Draw(im)
    y = 270
    for i, (tag, line) in enumerate(rows):
        yes = tag == "YES"
        d.text((90, y), tag, font=font(face[0], 86), fill=accent if yes else soft)
        y2 = block(d, line.upper() if upper else line, font(face[1], 54), 300, y + 14, 690, ink if yes else soft)
        y = max(y + 150, y2) + 60
        if i < 2:
            d.line((90, y - 34, S - 90, y - 34), fill=soft, width=2)
    return im


def evening_stitch():
    deep, glow, cream, soft = "#1F2A44", "#E8A33D", "#FAF6EE", "#8A93A8"
    a = "evening-stitch"
    out = []
    # 1. words on the (AI-made) hands picture
    im = photo(HERE / a / "3.jpg", 0.72)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 640, S, S), fill=deep)
    y = block(d, "If you tilt your knitting toward the lamp,", font(GEORGIA, 62), 80, 690, 920, cream)
    block(d, "this is for you.", font(GEORGIA_B, 70), 80, y + 10, 920, glow)
    d.text((80, S - 70), "AI-made picture", font=font(ARIAL, 28), fill=soft)
    out.append(save(im, a, 1))
    # 2. the number
    im = Image.new("RGB", (S, S), deep)
    d = ImageDraw.Draw(im)
    block(d, "188 of 200", fit(d, "188 of 200", GEORGIA_B, 190, 900), 90, 280, 900, glow, center=True)
    block(d, "of this light's newest buyer ratings are 5 stars.", font(GEORGIA, 60), 120, 520, 840, cream, center=True)
    block(d, "Read November 14, 2026", font(ARIAL, 30), 120, 900, 840, soft, center=True)
    out.append(save(im, a, 2))
    # 3. no, no, yes
    im = no_no_yes(cream, deep, "#9AA0AE", "#C97F17", (GEORGIA_B, GEORGIA), [
        ("NO", "Tilting your work toward the lamp."),
        ("NO", "Lighting up the whole room."),
        ("YES", "A small light on your hands."),
    ])
    out.append(save(im, a, 3))
    return out


def old_man_winter():
    red, coal, white, soft = "#C8102E", "#22262B", "#FFFFFF", "#8C9198"
    a = "old-man-winter"
    out = []
    # 1. words on the real buyers' photos
    im = photo(HERE / a / "1.jpg")
    d = ImageDraw.Draw(im)
    d.rectangle((0, 800, S, S), fill=red)
    block(d, "PULL IT ON. SAY NOTHING.", font(IMPACT, 96), 40, 830, 1000, white, center=True)
    block(d, "Real buyers, their own photos", font(ARIAL_B, 32), 40, 990, 1000, white, center=True)
    out.append(save(im, a, 1))
    # 2. the number
    im = Image.new("RGB", (S, S), white)
    d = ImageDraw.Draw(im)
    block(d, "183 OF 200", fit(d, "183 OF 200", IMPACT, 250, 920), 80, 230, 920, red, center=True)
    block(d, "NEWEST BUYER RATINGS ARE 5 STARS", font(IMPACT, 84), 100, 540, 880, coal, center=True)
    block(d, "October 19 to November 10, 2026", font(ARIAL, 30), 100, 900, 880, soft, center=True)
    out.append(save(im, a, 2))
    # 3. no, no, yes
    im = no_no_yes(coal, white, "#7C828A", red, (IMPACT, IMPACT), [
        ("NO", "Another plain black ski mask."),
        ("NO", "Socks for Christmas."),
        ("YES", "A grumpy old man."),
    ], upper=True)
    out.append(save(im, a, 3))
    return out


def signed_love_dad():
    black, gold, warm, soft = "#141414", "#C9A45C", "#F5F0E6", "#8C8577"
    a = "signed-love-dad"
    out = []
    # 1. the line
    im = Image.new("RGB", (S, S), black)
    d = ImageDraw.Draw(im)
    f = fit(d, "She remembers the words,", GEORGIA_I, 78, 900)
    y = block(d, "She remembers the words,", f, 90, 360, 900, warm, center=True)
    block(d, "not the necklace.", f, 90, y + 6, 900, gold, center=True)
    d.line((440, 640, 640, 640), fill=gold, width=3)
    block(d, "Signed, Love Dad", font(GEORGIA, 36), 90, 690, 900, soft, center=True)
    out.append(save(im, a, 1))
    # 2. the finding
    im = Image.new("RGB", (S, S), black)
    d = ImageDraw.Draw(im)
    y = block(d, "We read 100 reviews of daughter necklaces.", font(GEORGIA, 60), 100, 190, 880, warm)
    y = block(d, "4 buyers got the wrong version of the card.", font(GEORGIA_B, 66), 100, y + 50, 880, gold)
    block(d, "Ours has one version. It says Love, Dad.", font(GEORGIA, 60), 100, y + 50, 880, warm)
    out.append(save(im, a, 2))
    # 3. the card's own words
    im = Image.new("RGB", (S, S), black)
    d = ImageDraw.Draw(im)
    d.rectangle((50, 50, S - 50, S - 50), outline=gold, width=3)
    y = block(d, "\u201cI can't promise to be here for the rest of your life, but I can promise to love you for the rest of mine.\u201d",
              font(GEORGIA_I, 62), 130, 250, 820, gold, center=True)
    block(d, "Printed on the card. Love, Dad", font(GEORGIA, 36), 130, y + 60, 820, warm, center=True)
    out.append(save(im, a, 3))
    return out


def main():
    tiles = evening_stitch() + old_man_winter() + signed_love_dad()
    t = 340
    sheet = Image.new("RGB", (t * 3 + 40, t * 3 + 40), "white")
    d = ImageDraw.Draw(sheet)
    for i, p in enumerate(tiles):
        im = Image.open(p)
        im.thumbnail((t, t))
        x, y = 10 + (i % 3) * (t + 10), 10 + (i // 3) * (t + 10)
        sheet.paste(im, (x, y))
        d.rectangle((x, y, x + 40, y + 34), fill="black")
        d.text((x + 13, y + 9), "ABCDEFGHI"[i], fill="white")
    sheet.save(HERE / "tiles-sheet.jpg", quality=88)
    print(len(tiles), "tiles;", HERE / "tiles-sheet.jpg")


if __name__ == "__main__":
    main()
