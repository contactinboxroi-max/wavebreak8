#!/usr/bin/env python3
"""brand_directions2.py - ROUND 2. Narrowing inside the directions the owner picked.

PICKS: H1, H10 (heroes), P3, P8 (pins), W3 (wordmark), C6 (colour).

WHAT THAT SET SAYS, and it is worth stating because it shapes this round: every pick is
CLEAN. H1 is the product alone on white. H10 is a tinted field with a white card. P3 drops
the bands entirely. W3 is the current wordmark, which is the quietest of the six. C6 is the
palest palette on the board. The owner is not asking for louder, they are asking for
quieter and more considered, so this round pushes in that direction rather than away from it.

H1 AND H10 ARE COMPATIBLE RATHER THAN RIVALS, and both are carried forward. H1 is what
eBay's picture standards ask for on a PRIMARY image; H10 is a branded frame for positions
1 and up. They are different jobs, so the board tests them separately instead of forcing a
choice between them.

ONE VARIABLE PER BOARD AGAIN, so each pick is attributable. Every cell says what changed.

Still drawn from brand.py, so a winner is implemented by moving numbers into brand.py.

NO em dashes anywhere (project rule).

    python brand_directions2.py
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

import brand as B
import brand_directions as R1        # reuse the cutout, the product and the sheet builder

OUT = B.HERE / "brand" / "render"
IMG = B.HERE / "kit images"
PRODUCT = IMG / "_seat_0_crop.png"

KIT = "KAYAK SEAT"
PRICE = "$39.99"
PROMISE = B.PROMISE

# C6 "Sea glass", the owner's colour pick. Held locally rather than added to brand.py until
# it is final, so brand.py does not fill up with options nobody chose.
C6 = {"sky": "#E0F2F1", "sky2": "#99F6E4", "teal": "#14B8A6", "sea": "#115E59",
      "deep": "#0F3D3A", "gold": "#F59E0B", "sun": "#F0FDFA",
      "surface": "#FFFFFF", "surface_alt": "#F8FAFC", "ink": "#111827",
      "ink_soft": "#6B7280", "on_dark": "#FFFFFF", "good": "#10B981"}


def cut():
    return R1.cut()


def fit(src, w, h):
    return B.fit_inside(src, w, h)


def place(img, src, box_w, box_h, cx, cy, alpha=False):
    p = fit(src, box_w, box_h)
    img.paste(p, (int(cx - p.width / 2), int(cy - p.height / 2)), p if alpha else None)
    return img


# ================================================================ HERO ROUND 2
# The H1 space: product alone. The variable is how the product SITS, since there is nothing
# else in the frame to vary.
def h1a_baseline():
    """Product alone, current H1. The control for this block."""
    img = Image.new("RGB", (1600, 1600), "#FFFFFF").convert("RGBA")
    return place(img, B.load_product(PRODUCT), 1180, 1180, 800, 800)


def h1b_soft_shadow():
    """A soft contact shadow, so the product sits ON something instead of floating."""
    img = Image.new("RGB", (1600, 1600), "#FFFFFF").convert("RGBA")
    sh = Image.new("RGBA", (1600, 1600), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([380, 1230, 1220, 1345], fill=(15, 61, 58, 70))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(34)))
    return place(img, B.load_product(PRODUCT), 1120, 1120, 800, 760)


def h1c_larger():
    """Product as large as the frame allows. eBay crops square, so this is the max."""
    img = Image.new("RGB", (1600, 1600), "#FFFFFF").convert("RGBA")
    return place(img, B.load_product(PRODUCT), 1420, 1420, 800, 800)


def h1d_breathing():
    """Deliberately SMALLER, with more air. The opposite bet to H1c."""
    img = Image.new("RGB", (1600, 1600), "#FFFFFF").convert("RGBA")
    return place(img, B.load_product(PRODUCT), 900, 900, 800, 800)


# The H10 space: tinted field with a white card. The variables are tint strength, card
# geometry and what (if anything) sits on the card.
def card_img(tint_a, tint_b, radius, card_box, product_box, label=None):
    img = B.gradient(1600, 1600, [(0.0, tint_a), (1.0, tint_b)], None) \
        if False else None
    # gradient() reads brand's palette, so the C6 tint is applied by hand here.
    img = Image.new("RGB", (1600, 1600)).convert("RGBA")
    d = ImageDraw.Draw(img)
    for y in range(1600):
        t = y / 1599
        d.line([(0, y), (1600, y)], fill=B.lerp(B.rgb(tint_a), B.rgb(tint_b), t))
    d.rounded_rectangle(card_box, radius=radius, fill="#FFFFFF")
    place(img, B.load_product(PRODUCT), product_box[0], product_box[1],
          (card_box[0] + card_box[2]) / 2, (card_box[1] + card_box[3]) / 2 - 40)
    if label:
        B.draw_text(d, 800, card_box[3] - 150, label, B.text(40, bold=True),
                    B.rgba(C6["deep"], 255), 0.4, "center")
    return img


def h10a_current():
    """Current H10: pale tint, generous card, promise below the card."""
    img = card_img(C6["sky"], C6["sky2"], 40, (170, 210, 1430, 1330), (1020, 900))
    B.draw_text(ImageDraw.Draw(img), 800, 1400, PROMISE, B.text(40, bold=True),
                B.rgba(C6["deep"], 255), 0.4, "center")
    return img


def h10b_strong_tint():
    """Deeper tint, so the card reads as a panel on a coloured field."""
    img = card_img(C6["sky2"], C6["teal"], 40, (170, 210, 1430, 1330), (1020, 900))
    B.draw_text(ImageDraw.Draw(img), 800, 1400, PROMISE, B.text(40, bold=True),
                B.rgba(C6["deep"], 255), 0.4, "center")
    return img


def h10c_soft_square():
    """Square card, softer tint, tighter inset. Calmer geometry."""
    img = card_img(C6["sky"], C6["sky"], 0, (240, 240, 1360, 1360), (1000, 1000))
    B.draw_text(ImageDraw.Draw(img), 800, 1420, PROMISE, B.text(38, bold=True),
                B.rgba(C6["deep"], 255), 0.4, "center")
    return img


def h10d_no_card():
    """No card at all: the product sits directly on the tinted field."""
    img = Image.new("RGB", (1600, 1600)).convert("RGBA")
    d = ImageDraw.Draw(img)
    for y in range(1600):
        t = y / 1599
        d.line([(0, y), (1600, y)], fill=B.lerp(B.rgb(C6["sky"]), B.rgb(C6["sky2"]), t))
    place(img, cut(), 1060, 1060, 800, 780, alpha=True)
    B.draw_text(d, 800, 1420, PROMISE, B.text(38, bold=True), B.rgba(C6["deep"], 255),
                0.4, "center")
    return img


def h10e_promise_inside():
    """Promise INSIDE the card, so the card is one self-contained object."""
    img = card_img(C6["sky"], C6["sky2"], 40, (170, 190, 1430, 1410), (1040, 900))
    B.draw_text(ImageDraw.Draw(img), 800, 1240, PROMISE, B.text(40, bold=True),
                B.rgba(C6["deep"], 255), 0.4, "center")
    return img


def h10f_gold_edge():
    """Card with a gold hairline. One accent, used once."""
    img = card_img(C6["sky"], C6["sky2"], 40, (170, 210, 1430, 1330), (1020, 900))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([170, 210, 1430, 1330], radius=40, outline=C6["gold"], width=5)
    B.draw_text(d, 800, 1400, PROMISE, B.text(40, bold=True), B.rgba(C6["deep"], 255),
                0.4, "center")
    return img


def h10g_wordmark_card():
    """Card carrying the wordmark, promise below. The branded frame for position 1 and up."""
    img = card_img(C6["sky"], C6["sky2"], 40, (170, 190, 1430, 1410), (1040, 860))
    d = ImageDraw.Draw(img)
    B.draw_text(d, 800, 1230, B.WORDMARK, B.display(58), B.rgba(C6["deep"], 255),
                -1.1, "center")
    B.draw_text(d, 800, 1320, PROMISE, B.text(36), B.rgba(C6["ink_soft"], 255),
                0.4, "center")
    return img


HEROES2 = [
    ("H1a", "product alone (current H1)", h1a_baseline),
    ("H1b", "+ soft contact shadow", h1b_soft_shadow),
    ("H1c", "+ product as large as fits", h1c_larger),
    ("H1d", "+ more air, product smaller", h1d_breathing),
    ("H10a", "tinted field + white card (current)", h10a_current),
    ("H10b", "+ stronger tint", h10b_strong_tint),
    ("H10c", "+ square card, softest tint", h10c_soft_square),
    ("H10d", "+ no card, product on tint", h10d_no_card),
    ("H10e", "+ promise inside the card", h10e_promise_inside),
    ("H10f", "+ gold hairline on the card", h10f_gold_edge),
    ("H10g", "+ wordmark on the card", h10g_wordmark_card),
]


# ================================================================ PIN ROUND 2
def pin_base(colour=None):
    return Image.new("RGB", (1000, 1500), "#FFFFFF").convert("RGBA")


def p3a_baseline():
    """P3 current: label, product, price, rule, promise. No bands at all."""
    img = pin_base()
    d = ImageDraw.Draw(img)
    B.draw_text(d, 500, 70, KIT, B.text(30, bold=True), B.rgba(C6["ink_soft"], 255),
                7.0, "center")
    place(img, B.load_product(PRODUCT), 800, 900, 500, 700)
    B.draw_text(d, 500, 1250, PRICE, B.display(92), B.rgba(C6["ink"], 255), -1.8, "center")
    d.line([(340, 1380), (660, 1380)], fill=C6["deep"], width=4)
    B.draw_text(d, 500, 1410, PROMISE, B.text(28), B.rgba(C6["ink_soft"], 255),
                0.3, "center")
    return img


def p3b_rule_above_price():
    """Rule ABOVE the price instead of below. Changes what the line groups."""
    img = pin_base()
    d = ImageDraw.Draw(img)
    B.draw_text(d, 500, 70, KIT, B.text(30, bold=True), B.rgba(C6["ink_soft"], 255),
                7.0, "center")
    place(img, B.load_product(PRODUCT), 800, 900, 500, 700)
    d.line([(340, 1200), (660, 1200)], fill=C6["deep"], width=4)
    B.draw_text(d, 500, 1250, PRICE, B.display(92), B.rgba(C6["ink"], 255), -1.8, "center")
    B.draw_text(d, 500, 1410, PROMISE, B.text(28), B.rgba(C6["ink_soft"], 255),
                0.3, "center")
    return img


def p3c_caps_label():
    """Everything letterspaced caps. More editorial, slightly colder."""
    img = pin_base()
    d = ImageDraw.Draw(img)
    B.draw_text(d, 500, 70, KIT, B.text(30, bold=True), B.rgba(C6["ink_soft"], 255),
                7.0, "center")
    place(img, B.load_product(PRODUCT), 800, 900, 500, 700)
    B.draw_text(d, 500, 1250, PRICE, B.display(92), B.rgba(C6["ink"], 255), -1.8, "center")
    d.line([(340, 1380), (660, 1380)], fill=C6["deep"], width=4)
    B.draw_text(d, 500, 1410, PROMISE.upper(), B.text(24, bold=True),
                B.rgba(C6["ink_soft"], 255), 3.4, "center")
    return img


def p3d_price_only():
    """Strip the promise. The most minimal cell on the board."""
    img = pin_base()
    d = ImageDraw.Draw(img)
    B.draw_text(d, 500, 80, KIT, B.text(30, bold=True), B.rgba(C6["ink_soft"], 255),
                7.0, "center")
    place(img, B.load_product(PRODUCT), 820, 940, 500, 720)
    B.draw_text(d, 500, 1290, PRICE, B.display(96), B.rgba(C6["ink"], 255), -1.9, "center")
    return img


def p8a_baseline():
    """P8 current: gold head, deep foot, product between."""
    img = pin_base()
    d = ImageDraw.Draw(img)
    fnt, size, track, lines = B.fit_wrap(d, KIT, B.DISPLAY_FONT, 840, 2, 88, -0.015)
    head = 56 + len(lines) * int(size * 1.15)
    d.rectangle([0, 0, 1000, head], fill=C6["gold"])
    y = 42
    for ln in lines:
        B.draw_text(d, 500, y, ln, fnt, B.rgba(C6["ink"], 255), track, "center")
        y += int(size * 1.15)
    d.rectangle([0, 1300, 1000, 1500], fill=C6["deep"])
    B.draw_text(d, 500, 1330, PRICE, B.display(76), B.rgba("#FFFFFF", 255), -1.5, "center")
    B.draw_text(d, 500, 1430, "FREE SHIPPING  -  30 DAY RETURNS", B.text(28, bold=True),
                B.rgba(C6["gold"], 255), align="center")
    place(img, B.load_product(PRODUCT), 800, 800, 500, 850)
    return img


def p8b_head_only():
    """Gold head, NO foot band. Product and price sit on white."""
    img = pin_base()
    d = ImageDraw.Draw(img)
    fnt, size, track, lines = B.fit_wrap(d, KIT, B.DISPLAY_FONT, 840, 2, 88, -0.015)
    head = 56 + len(lines) * int(size * 1.15)
    d.rectangle([0, 0, 1000, head], fill=C6["gold"])
    y = 42
    for ln in lines:
        B.draw_text(d, 500, y, ln, fnt, B.rgba(C6["ink"], 255), track, "center")
        y += int(size * 1.15)
    place(img, B.load_product(PRODUCT), 820, 850, 500, 780)
    B.draw_text(d, 500, 1300, PRICE, B.display(84), B.rgba(C6["ink"], 255), -1.7, "center")
    B.draw_text(d, 500, 1420, PROMISE, B.text(28), B.rgba(C6["ink_soft"], 255),
                0.3, "center")
    return img


def p8c_thin_foot():
    """Gold head, and a THIN deep foot instead of a 200px one."""
    img = pin_base()
    d = ImageDraw.Draw(img)
    fnt, size, track, lines = B.fit_wrap(d, KIT, B.DISPLAY_FONT, 840, 2, 88, -0.015)
    head = 56 + len(lines) * int(size * 1.15)
    d.rectangle([0, 0, 1000, head], fill=C6["gold"])
    y = 42
    for ln in lines:
        B.draw_text(d, 500, y, ln, fnt, B.rgba(C6["ink"], 255), track, "center")
        y += int(size * 1.15)
    d.rectangle([0, 1400, 1000, 1500], fill=C6["deep"])
    B.draw_text(d, 500, 1416, PRICE, B.display(58), B.rgba(C6["gold"], 255), -1.2, "center")
    place(img, B.load_product(PRODUCT), 830, 900, 500, 810)
    return img


def p8d_swapped():
    """Head and foot SWAPPED: deep head, gold foot. The other way round."""
    img = pin_base()
    d = ImageDraw.Draw(img)
    fnt, size, track, lines = B.fit_wrap(d, KIT, B.DISPLAY_FONT, 840, 2, 88, -0.015)
    head = 56 + len(lines) * int(size * 1.15)
    d.rectangle([0, 0, 1000, head], fill=C6["deep"])
    y = 42
    for ln in lines:
        B.draw_text(d, 500, y, ln, fnt, B.rgba("#FFFFFF", 255), track, "center")
        y += int(size * 1.15)
    d.rectangle([0, 1300, 1000, 1500], fill=C6["gold"])
    B.draw_text(d, 500, 1330, PRICE, B.display(76), B.rgba(C6["ink"], 255), -1.5, "center")
    B.draw_text(d, 500, 1430, PROMISE, B.text(28), B.rgba(C6["ink"], 255), 0.3, "center")
    place(img, B.load_product(PRODUCT), 800, 800, 500, 850)
    return img


PINS2 = [
    ("P3a", "minimal, current P3", p3a_baseline),
    ("P3b", "+ rule above the price", p3b_rule_above_price),
    ("P3c", "+ promise in caps", p3c_caps_label),
    ("P3d", "+ price only, no promise", p3d_price_only),
    ("P8a", "gold head + deep foot (current)", p8a_baseline),
    ("P8b", "+ head only, no foot band", p8b_head_only),
    ("P8c", "+ thin 100px foot", p8c_thin_foot),
    ("P8d", "+ head and foot swapped", p8d_swapped),
]


# ================================================================ WORDMARK ROUND 2
# W3 is the current mark: lowercase with a gold rule. Every cell changes ONE thing about
# that rule, because the rule is the only element that is not just the word.
def w3_base():
    img = Image.new("RGB", (1100, 320), C6["deep"]).convert("RGBA")
    return img


def w3_text(img, size=96, y=96):
    B.draw_text(ImageDraw.Draw(img), 550, y, B.WORDMARK, B.display(size),
                B.rgba("#FFFFFF", 255), -1.9, "center")
    return img


def w3a_baseline():
    """Current: gold rule below, full word width, 4px."""
    img = w3_base()
    w3_text(img)
    d = ImageDraw.Draw(img)
    d.line([(350, 250), (750, 250)], fill=C6["gold"], width=6)
    return img


def w3b_thicker():
    """Thicker rule, 10px. More presence."""
    img = w3_base()
    w3_text(img)
    d = ImageDraw.Draw(img)
    d.line([(350, 250), (750, 250)], fill=C6["gold"], width=10)
    return img


def w3c_shorter():
    """Rule at HALF the word width, centred. Lighter, more deliberate."""
    img = w3_base()
    w3_text(img)
    d = ImageDraw.Draw(img)
    d.line([(450, 250), (650, 250)], fill=C6["gold"], width=8)
    return img


def w3d_closer():
    """Rule moved UP, tight under the word. Groups the two as one object."""
    img = w3_base()
    w3_text(img)
    d = ImageDraw.Draw(img)
    d.line([(350, 228), (750, 228)], fill=C6["gold"], width=6)
    return img


def w3e_above():
    """Rule ABOVE the word instead of below. Unusual, and it reads as a masthead."""
    img = w3_base()
    w3_text(img, y=110)
    d = ImageDraw.Draw(img)
    d.line([(350, 86), (750, 86)], fill=C6["gold"], width=6)
    return img


def w3f_no_rule():
    """No rule at all. The control: does the rule earn its place?"""
    img = w3_base()
    return w3_text(img)


WORDMARKS2 = [
    ("W3a", "gold rule, 6px (current)", w3a_baseline),
    ("W3b", "+ thicker rule, 10px", w3b_thicker),
    ("W3c", "+ rule at half width", w3c_shorter),
    ("W3d", "+ rule tighter under the word", w3d_closer),
    ("W3e", "+ rule ABOVE the word", w3e_above),
    ("W3f", "+ no rule at all", w3f_no_rule),
]


# ================================================================ COLOUR ROUND 2
# C6 sea glass, refined. One fixed composition so only COLOUR varies.
C6_VARIANTS = {
    "C6a": ("Sea glass (current pick)", C6),
    "C6b": ("+ deeper, darker base", {**C6, "deep": "#0A2E2C", "sea": "#0C4A44",
                                      "sky": "#D6ECEA", "sky2": "#7DE0CE"}),
    "C6c": ("+ warmer amber accent", {**C6, "gold": "#D97706", "sky": "#EDE6D8",
                                      "sky2": "#A8DED2"}),
    "C6d": ("+ more saturated teal", {**C6, "teal": "#0D9488", "sky2": "#5EEAD4",
                                      "sea": "#134E4A"}),
    "C6e": ("+ paler, more airy", {**C6, "sky": "#F0FDFA", "sky2": "#CCFBF1",
                                   "teal": "#5EEAD4", "sea": "#2DD4BF",
                                   "deep": "#134E4A"}),
    "C6f": ("+ high contrast, near black", {**C6, "deep": "#08201F", "sky": "#FFFFFF",
                                            "sky2": "#A7F3D0", "gold": "#F59E0B"}),
}


def colour_hero(pal):
    """Same fixed composition as round 1, so the two colour boards are comparable."""
    img = Image.new("RGB", (600, 600)).convert("RGBA")
    d = ImageDraw.Draw(img)
    stops = [(0.0, pal["sky"]), (0.22, pal["sky2"]), (0.5, pal["teal"]),
             (0.75, pal["sea"]), (1.0, pal["deep"])]
    for y in range(600):
        t = y / 599
        c = B.rgb(stops[-1][1])
        for i in range(len(stops) - 1):
            p0, c0 = stops[i]
            p1, c1 = stops[i + 1]
            if p0 <= t <= p1:
                c = B.lerp(B.rgb(c0), B.rgb(c1), (t - p0) / (p1 - p0) if p1 > p0 else 0)
                break
        d.line([(0, y), (600, y)], fill=c)
    glow = Image.new("RGBA", (600, 600), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([312, 144, 624, 456], fill=B.rgba(pal["gold"], 170))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(60)))
    disc = Image.new("RGBA", (600, 600), (0, 0, 0, 0))
    ImageDraw.Draw(disc).ellipse([416, 92, 520, 196], fill=B.rgba(pal["sun"], 255))
    img = Image.alpha_composite(img, disc.filter(ImageFilter.GaussianBlur(3)))
    p = fit(cut(), 400, 400)
    img.paste(p, (int(300 - p.width / 2), int(330 - p.height / 2)), p)
    ImageDraw.Draw(img).rectangle([0, 540, 600, 600], fill=pal["gold"])
    B.draw_text(ImageDraw.Draw(img), 300, 552, PRICE, B.display(40),
                B.rgb(pal["deep"]) + (255,), -0.8, "center")
    return img


# ================================================================ RUN
def main():
    if not PRODUCT.exists():
        sys.exit(f"missing product frame {PRODUCT}")
    print(f"ROUND 2. Narrowing on H1/H10, P3/P8, W3, C6.\n")

    R1.sheet(OUT / "H2_hero.png",
             "HERO, ROUND 2",
             "Two families: H1 = product alone (the eBay primary image), H10 = tinted field "
             "with a white card (a branded frame). Each cell says what changed.",
             [(cid, lbl, fn()) for cid, lbl, fn in HEROES2],
             cols=4, cell_w=380, cell_h=380)
    print("  H2_hero.png")

    R1.sheet(OUT / "P2_pin.png",
             "PIN, ROUND 2",
             "P3 = no bands at all. P8 = coloured head and foot. Each cell says what changed.",
             [(cid, lbl, fn()) for cid, lbl, fn in PINS2],
             cols=4, cell_w=280, cell_h=420)
    print("  P2_pin.png")

    R1.sheet(OUT / "W2_wordmark.png",
             "WORDMARK, ROUND 2",
             "Only the gold rule changes. W3f has no rule, so you can judge whether it "
             "earns its place at all.",
             [(cid, lbl, fn()) for cid, lbl, fn in WORDMARKS2],
             cols=2, cell_w=540, cell_h=157, lab_h=40)
    print("  W2_wordmark.png")

    cells = []
    for cid, (label, pal) in C6_VARIANTS.items():
        hero = colour_hero(pal)
        strip = R1.swatch_row(pal, 430, 44)
        combo = Image.new("RGB", (430, 344), "#111827")
        combo.paste(hero.resize((300, 300), Image.LANCZOS).convert("RGB"), (0, 0))
        combo.paste(strip, (0, 300))
        cells.append((cid, label, combo))
    R1.sheet(OUT / "C2_colour.png",
             "COLOUR, ROUND 2",
             "Sea glass, refined. One fixed composition, so only COLOUR varies.",
             cells, cols=3, cell_w=430, cell_h=344, lab_h=38)
    print("  C2_colour.png")

    for p in sorted(OUT.glob("*2_*.png")):
        print(f"  {p.name:20} {Image.open(p).size}")
    print(f"\n{OUT}")


if __name__ == "__main__":
    main()
