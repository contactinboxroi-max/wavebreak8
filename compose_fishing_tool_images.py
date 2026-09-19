#!/usr/bin/env python3
"""compose_fishing_tool_images.py - 4 Piece Angler Tool Kit marketing images.

The MOAT is AN HONEST PIECE COUNT. This lane pads counts: the top comp is a
"7-Piece Fishing Tool Kit" whose extra pieces are a lanyard and two sheaths. We
ship FOUR REAL TOOLS and we say the count out loud on the hero:

  LIP GRIPPER  - controls the fish so the hook can be worked out by hand-free jaw
  PLIERS       - long nose + split ring tip + built-in line cutter
  SCISSORS     - dedicated braid / PE cutter, the job normal scissors fail at
  ZINGER       - retractor that tethers the scissors so they cannot go overboard

DO NOT add a fifth piece to this artwork. DO NOT write the words sheath or
lanyard anywhere: the supplier TITLE claims both, the supplier GALLERY shows
neither, and shipping 4 against a claimed 6 is a textbook not-as-described case
on an 85.7% rehab account.

SOURCE FILES ARE NOT INTERCHANGEABLE. Three of the fifteen downloaded supplier
frames are poisoned and are excluded here on purpose:
  _fish_gripper_1/_2.jpg  branded "Fish Grip" 15KG-scale model = variant A, NOT
                          the variant E we ship. Wrong product AND a VeRO mark.
  _fish_scissors_0.jpg    "PROBEROS" burned into the top-left corner.
  _fish_zinger_0.jpg      4PCS multi-pack hero. Only a SINGLE-unit crop is safe.
See _variantWarning / _imageWarning in product data/kits/fishing_tool_kit.json.

Outputs:
  fishing_tool_hero.png   - white-bg 4-up flat lay, numbered 1-4, teal header,
                            honesty sub-line, red CTA band
  fishing_tool_value.png  - benefit infographic (one job per tool + honest count)

    python compose_fishing_tool_images.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

import brand as B

# The active palette. ONE constant in brand.py re-skins every script that uses
# these roles, which is why they are lookups rather than tuples now.
V = B.ACTIVE

OUT_DIR = Path(__file__).with_name("kit images")
OUT_DIR.mkdir(exist_ok=True)

W = H = 1600
# Teal/navy. Same water-sports family as the kayak and dive kits, since a shore
# and kayak angler is the nearest neighbour to the Kayak Deck Bag Kit buyer.
TEAL = B.col("deep", V)
NAVY = B.col("deep", V)
INK = B.col("ink", V)
YELLOW = B.col("gold", V)
GREY = B.col("ink_soft", V)
RED = B.col("deep", V)
GREEN = B.col("good", V)

SRC = {
    "pliers":   OUT_DIR / "_fish_pliers_1.jpg",     # 5 colourways, BLACK is 4th
    "gripper":  OUT_DIR / "_fish_grip_sw_E.jpg",    # variant E swatch, unbranded
    "scissors": OUT_DIR / "_fish_scissors_2.jpg",   # clean blue single + cap
    "zinger":   OUT_DIR / "_fish_zinger_0.jpg",     # SINGLE unit cropped out
}
# NOT USED, and the reason is worth keeping: _fish_gripper_0.jpg is the 4-up
# lineup and variant E is 2nd from left, but units 1 and 2 are close enough that
# any crop tight on E still drags in unit 1's jaw as a pale crescent and a black
# speck. The E swatch above is the same tool, isolated, so it wins.

# Fractional crops. NOT eyeballed: measured off the actual files 2026-07-31 by
# running a non-white ink profile down the columns and rows. The first pass was
# eyeballed and the pliers crop bled the neighbouring orange and red units into
# frame, which the whitening pass then smeared into a pink halo.
CROP = {
    # ink profile across _fish_pliers_1.jpg returns 4 column runs, because the
    # yellow and orange units touch and merge: blue .014-.185, yellow+orange
    # .212-.581, BLACK .606-.771, red .805-.981. Black rows run .309-.713.
    "pliers":   (0.598, 0.298, 0.780, 0.725),
    # ink starts at y .121 but that is the "3.5cm/1.38in" callout, not the tool.
    # Start below it. x0 is .408 not .380 because the dashed leader line of the
    # "23.5cm/9.25in" callout runs down the frame at x .385 and reads as a stray
    # scratch once the tool is isolated on white.
    "gripper":  (0.408, 0.185, 0.640, 1.000),
    # ink only occupies y .424-.614 of this frame, the rest is dead white
    "scissors": (0.020, 0.405, 0.980, 0.632),
    # leftmost of the four units. y0 MUST stay below .25 or the red "4PCS" type
    # creeps into frame and the crop starts advertising a multi-pack.
    "zinger":   (0.050, 0.275, 0.262, 0.862),
}
# The braid scissors photograph horizontally, every other tool photographs
# vertically. Rotating them upright is what lets the hero be a clean 4-across
# flat lay where all four tools read at the same scale.
ROTATE = {"scissors": 90}


def font(name, size):
    """Brand faces, resolved by the brand loader.

    MIGRATED 2026-09-19. The old version asked for `C:/Windows/Fonts/<name>`, which on Linux
    does not exist, so Pillow silently fell back to a bitmap face and every title rendered at
    roughly a fifth of the intended width with no error. brand.load() fails loud instead, and
    the display face ships in the repo so both machines render the same width.
    """
    low = name.lower()
    if "impact" in low or "ariblk" in low or "black" in low:
        return B.display(size)
    return B.text(size, bold=("bd" in low or "bold" in low))

def load(key, rotate=True):
    """Load, crop to the measured box, force the near-white studio background to
    pure white so the paste does not leave a grey rectangle, and stand the tool
    upright if it was shot lying down."""
    im = Image.open(SRC[key]).convert("RGB")
    x0, y0, x1, y1 = CROP[key]
    im = im.crop((int(im.width * x0), int(im.height * y0),
                  int(im.width * x1), int(im.height * y1)))
    im = im.point(lambda v: 255 if v > 230 else v)
    if rotate and key in ROTATE:
        im = im.rotate(ROTATE[key], expand=True, fillcolor="white")
    return im


def fit(img, box_w, box_h, max_scale=None):
    """Scale to fit the box. Unlike the other kits this one UPSCALES some crops:
    the only frame where the black plier stands alone is the 5-colourway strip,
    so its usable crop is 146x342 native. Upscaling that goes mushy, which reads
    as a fake or stolen photo at thumbnail size, so anything stretched past 1.2x
    gets an unsharp pass to put the edges back."""
    im = img.copy()
    scale = min(box_w / im.width, box_h / im.height)
    if max_scale is not None:
        scale = min(scale, max_scale)
    im = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))),
                   Image.LANCZOS)
    if scale > 1.2:
        im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=115, threshold=3))
    return im


def paste_center(canvas, img, cx, cy):
    x0, y0 = int(cx - img.width / 2), int(cy - img.height / 2)
    canvas.paste(img, (x0, y0))
    return (x0, y0, img.width, img.height)


def ctext(d, cx, y, text, fnt, fill):
    w = d.textbbox((0, 0), text, font=fnt)[2]
    d.text((cx - w / 2, y), text, font=fnt, fill=fill)


def check(d, x, y, s, color=GREEN):
    # Arial ships no checkmark glyph, so draw it with two lines.
    d.line([(x, y + s * 0.55), (x + s * 0.35, y + s * 0.9)], fill=color, width=max(3, s // 8))
    d.line([(x + s * 0.35, y + s * 0.9), (x + s, y)], fill=color, width=max(3, s // 8))


def badge(d, cx, cy, n, r=38, fill=TEAL):
    """Numbered disc. The whole point of the hero is that a buyer can COUNT the
    tools at thumbnail size, so every tool carries its own number."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
    ctext(d, cx, cy - r + 4, str(n), font("arialbd.ttf", int(r * 1.35)), "white")


def main():
    # ---------- HERO (search thumbnail) ----------
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)

    d.rectangle([0, 0, W, 272], fill=NAVY)
    ctext(d, W / 2, 26, "4 PIECE ANGLER TOOL KIT", font("impact.ttf", 110), "white")
    ctext(d, W / 2, 190, "Pliers  +  Lip Gripper  +  Braid Scissors  +  Zinger",
          font("arialbd.ttf", 42), "white")

    # Four columns, all four tools stood upright at a comparable scale, badges
    # and captions on one aligned baseline. A buyer must be able to COUNT to 4
    # in the search thumbnail without reading a word.
    lay = [
        ("pliers",   250,  (300, 560), 1, "PLIERS"),
        ("gripper",  600,  (270, 620), 2, "LIP GRIPPER"),
        ("scissors", 1000, (250, 620), 3, "BRAID SCISSORS"),
        ("zinger",   1360, (260, 470), 4, "ZINGER"),
    ]
    cap = font("arialbd.ttf", 30)
    for key, cx, box, n, label in lay:
        paste_center(c, fit(load(key), *box), cx, 690)
        badge(d, cx, 1075, n)
        ctext(d, cx, 1125, label, cap, INK)

    # Honesty ON THE HERO, not buried in the description. This is the moat.
    ctext(d, W / 2, H - 336, "4 real tools. No padded piece count.",
          font("arialbd.ttf", 50), GREY)
    ctext(d, W / 2, H - 272, "Stainless steel, corrosion resistant. No sheath, no lanyard.",
          font("arial.ttf", 32), GREY)

    d.rectangle([0, H - 150, W, H], fill=RED)
    check(d, 232, H - 118, 70)
    ctext(d, W / 2 + 50, H - 122, "GRIP IT.  UNHOOK IT.  CUT IT.",
          font("arialbd.ttf", 58), "white")
    c.save(OUT_DIR / "fishing_tool_hero.png")

    # ---------- VALUE (benefit infographic) ----------
    c = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(c)

    d.rectangle([0, 0, W, 226], fill=TEAL)
    ctext(d, W / 2, 22, "ONE JOB EACH", font("impact.ttf", 100), "white")
    ctext(d, W / 2, 162, "The hand-tool layer every trip needs and everyone loses.",
          font("arialbd.ttf", 38), "white")

    # 2x2 photo grid down the left, one cell per tool, so the copy on the right
    # maps to a real picture instead of an icon.
    GX0, GY0, GX1, GY1 = 110, 296, 780, 1330
    MX, MY = (GX0 + GX1) // 2, (GY0 + GY1) // 2
    cells = [("gripper", (GX0 + MX) // 2, (GY0 + MY) // 2),
             ("pliers", (MX + GX1) // 2, (GY0 + MY) // 2),
             ("scissors", (GX0 + MX) // 2, (MY + GY1) // 2),
             ("zinger", (MX + GX1) // 2, (MY + GY1) // 2)]
    for key, cx, cy in cells:
        paste_center(c, fit(load(key), 270, 420), cx, cy)
    d.rectangle([GX0, GY0, GX1, GY1], outline=(226, 232, 240), width=4)
    d.line([(MX, GY0), (MX, GY1)], fill=(226, 232, 240), width=4)
    d.line([(GX0, MY), (GX1, MY)], fill=(226, 232, 240), width=4)

    rows = [
        ("LIP GRIPPER", "controls the fish, hook comes out hands-free"),
        ("PLIERS", "long nose, split ring tip, built-in cutter"),
        ("BRAID SCISSORS", "cuts PE braid, not just mono"),
        ("ZINGER RETRACTOR", "tethers them, nothing goes overboard"),
        ("4 REAL TOOLS", "honest count. no sheath or lanyard padding"),
    ]
    fx, fy = 850, 350
    for i, (cap_t, use) in enumerate(rows):
        y = fy + i * 196
        last = i == len(rows) - 1
        check(d, fx, y, 56, GREY if last else GREEN)
        d.text((fx + 90, y - 18), cap_t, font=font("impact.ttf", 48),
               fill=GREY if last else NAVY)
        d.text((fx + 90, y + 46), use, font=font("arial.ttf", 30), fill=GREY)

    d.rectangle([0, H - 130, W, H], fill=YELLOW)
    ctext(d, W / 2, H - 106, "SHORE  -  BANK  -  PIER  -  KAYAK  -  BOAT",
          font("arialbd.ttf", 46), INK)
    c.save(OUT_DIR / "fishing_tool_value.png")

    # ---------- CLEAN COMPONENT SQUARES ----------
    # Every raw supplier frame for this kit is unusable as a gallery image for
    # one reason or another: the pliers only appear alongside four colourways we
    # do not ship, the gripper detail shots are a branded variant, the scissors
    # hero is watermarked, the zinger hero is a 4PCS pack. So the cleaned single
    # tool crops are exported here as proper 1600x1600 white-bg squares. These
    # are what goes in the eBay gallery and what the Ken-Burns video pans over,
    # NOT the raws.
    squares = [
        ("pliers",   "fishing_tool_c1_pliers.png",   "STAINLESS PLIERS"),
        ("gripper",  "fishing_tool_c2_gripper.png",  "LIP GRIPPER"),
        ("scissors", "fishing_tool_c3_scissors.png", "BRAID SCISSORS"),
        ("zinger",   "fishing_tool_c4_zinger.png",   "ZINGER RETRACTOR"),
    ]
    for key, fname, label in squares:
        sq = Image.new("RGB", (W, H), "white")
        sd = ImageDraw.Draw(sq)
        # max_scale caps the upscale. Without it the 146x342 pliers crop gets
        # blown to 1000px wide (6.8x) and turns to mush, which looks like a
        # stolen low-res photo rather than a product shot.
        paste_center(sq, fit(load(key, rotate=False), 1000, 1130, max_scale=2.2),
                     W / 2, 700)
        ctext(sd, W / 2, 1330, label, font("impact.ttf", 86), NAVY)
        sd.rectangle([0, H - 96, W, H], fill=TEAL)
        ctext(sd, W / 2, H - 82, "1 of the 4 pieces in this kit",
              font("arialbd.ttf", 40), "white")
        sq.save(OUT_DIR / fname)

        # Same crop, no baked-in text. compose_video.py burns its own lower-third
        # caption over every Ken-Burns beat, so panning across the labelled square
        # would stack two captions on top of each other.
        vq = Image.new("RGB", (W, H), "white")
        paste_center(vq, fit(load(key, rotate=False), 1180, 1330, max_scale=2.6),
                     W / 2, H / 2)
        vq.save(OUT_DIR / ("_fishv" + fname[len("fishing_tool_c1"):]))

    print("wrote:", *(str(OUT_DIR / f) for f in
                      ["fishing_tool_hero.png", "fishing_tool_value.png"]
                      + [s[1] for s in squares]))


if __name__ == "__main__":
    main()
