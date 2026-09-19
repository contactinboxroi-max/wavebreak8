#!/usr/bin/env python3
"""brand_directions.py - WIDE exploration boards. Round 1 of the design process.

The render-off in brand_render_sheet.py answered four narrow questions (font, palette,
treatment, promise). The owner looked at it and did not like the images. So this goes
BACK TO WIDE on purpose: many genuinely different DIRECTIONS, one variable per board, so
a direction can be chosen and then narrowed.

FOUR BOARDS, each isolating one variable:

  H_directions.png   12 HERO compositions, palette and product held constant
  P_directions.png    8 PIN compositions, palette and product held constant
  W_wordmark.png      6 wordmark treatments, colour held constant
  C_colour.png        6 colour directions, composition held constant

Everything is drawn from brand.py, so a winner is implemented by moving its numbers into
brand.py rather than by rewriting a compose script.

HOLDING THE OTHER VARIABLES CONSTANT IS THE POINT. If the hero board also changed colour,
a preference for H7 could be a preference for its palette and there would be no way to tell.
Colour is tested on its own board, on one fixed composition.

Product is the kayak seat, the newest listing. One product throughout, for the same reason.

NO em dashes anywhere (project rule).

    python brand_directions.py
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

import brand as B

OUT = B.HERE / "brand" / "render"
OUT.mkdir(parents=True, exist_ok=True)
IMG = B.HERE / "kit images"
PRODUCT = IMG / "_seat_0_crop.png"

V = B.ACTIVE                      # palette held constant on every board except C
KIT = "KAYAK SEAT"
PRICE = "$39.99"
PROMISE = B.PROMISE

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass


# ---------------------------------------------------------------- product cutout
def product_cutout(path):
    """The product with a TRANSPARENT background, so it can sit on a dark field.

    Flood fills the outer white from the four corners rather than thresholding every white
    pixel, because a threshold also punches holes in white detail INSIDE the product. The
    corners are what make it a background rather than a colour.
    """
    im = Image.open(path).convert("RGB").point(lambda v: 255 if v > 240 else v)
    ff = im.copy()
    corners = [(0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1)]
    for c in corners:
        if ff.getpixel(c) != (255, 0, 255):
            ImageDraw.floodfill(ff, c, (255, 0, 255), thresh=32)
    try:
        import numpy as np
        arr = np.array(im)
        farr = np.array(ff)
        solid = ~((farr[:, :, 0] == 255) & (farr[:, :, 1] == 0) & (farr[:, :, 2] == 255))
        out = Image.fromarray(np.dstack([arr, (solid * 255).astype("uint8")])).convert("RGBA")
    except ImportError:
        # Slower, and it can nick internal whites, but it never crashes.
        mask = Image.new("L", im.size, 255)
        px, mp = ff.load(), mask.load()
        for y in range(im.height):
            for x in range(im.width):
                if px[x, y] == (255, 0, 255):
                    mp[x, y] = 0
        out = im.convert("RGBA")
        out.putalpha(mask)
    box = out.getchannel("A").getbbox()
    return out.crop(box) if box else out


_PRODUCT_CACHE = {}


def cut():
    if "cut" not in _PRODUCT_CACHE:
        _PRODUCT_CACHE["cut"] = product_cutout(PRODUCT)
    return _PRODUCT_CACHE["cut"]


def placed(img, box_w, box_h, cx, cy, alpha=True):
    """Scale the product to FIT inside a box and paste it centred."""
    src = cut() if alpha else B.load_product(PRODUCT)
    p = B.fit_inside(src, box_w, box_h)
    img.paste(p, (int(cx - p.width / 2), int(cy - p.height / 2)), p if alpha else None)
    return img


def lab(d, x, y, s, size=26, fill=None):
    B.draw_text(d, x, y, s, B.text(size, bold=True),
                fill or B.rgba("#FFFFFF", 255), 0.01 * size)


def sheet(path, title, note, cells, cols, cell_w, cell_h, lab_h=38, pad=20, bg="#181E26"):
    """Contact sheet. cells = [(id, label, image), ...]."""
    rows = (len(cells) + cols - 1) // cols
    W = cols * cell_w + (cols + 1) * pad
    H = 96 + rows * (cell_h + lab_h) + (rows + 1) * pad
    out = Image.new("RGB", (W, H), bg).convert("RGBA")
    d = ImageDraw.Draw(out)
    B.draw_text(d, pad, 18, title, B.display(44), B.rgba("#FFFFFF", 255), -0.9)
    B.draw_text(d, pad, 68, note, B.text(22), B.rgba("#93A6B8", 255))

    for i, (cid, label, img) in enumerate(cells):
        r, c = divmod(i, cols)
        x = pad + c * (cell_w + pad)
        y = 96 + pad + r * (cell_h + lab_h + pad)
        B.draw_text(d, x, y, f"{cid}", B.display(30), B.rgba(B.col("gold"), 255), -0.6)
        B.draw_text(d, x + 52, y + 4, label, B.text(24), B.rgba("#C7D9E6", 255))
        out.paste(img.convert("RGB"), (x, y + lab_h))

    out.convert("RGB").save(path)
    return path


# ================================================================ HERO DIRECTIONS
def h_canvas():
    w, h = B.SURFACES["ebay_image"]
    return Image.new("RGB", (w, h), B.col("surface", V)).convert("RGBA")


def h1_studio():
    """Product alone on white. The baseline, and eBay's own preferred shape."""
    img = h_canvas()
    return placed(img, 1180, 1180, 800, 800, alpha=False)


def h2_gradient():
    """Soft sky gradient field, no band. Colour without a hard edge."""
    img = B.gradient(1600, 1600, [(0.0, "#FFFFFF"), (0.55, B.col("surface_alt", V)),
                                  (1.0, B.col("sky2", V))], V)
    return placed(img, 1140, 1140, 800, 790)


def h3_horizon():
    """The signature horizon behind the product. The store's own landscape."""
    img = B.horizon(1600, 1600, V, sun_at=(0.78, 0.24), sun_r=130)
    return placed(img, 1040, 1040, 800, 880)


def h4_band_bottom():
    """White field, deep band at the foot carrying the wordmark and the promise."""
    img = h_canvas()
    placed(img, 1150, 1130, 800, 740, alpha=False)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 1420, 1600, 1600], fill=B.col("deep", V))
    img = B.wordmark(img, 70, 1452, size=62, variant=V)
    B.draw_text(ImageDraw.Draw(img), 1530, 1470, PROMISE, B.text(36, bold=True),
                B.rgba(B.col("on_dark", V), 255), align="right")
    return img


def h5_band_top():
    """Deep band at the head carrying the kit name. Product below."""
    img = h_canvas()
    placed(img, 1150, 1100, 800, 900, alpha=False)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 1600, 190], fill=B.col("deep", V))
    B.draw_text(d, 800, 62, KIT, B.display(96), B.rgba(B.col("on_dark", V), 255),
                -1.4, "center")
    return img


def h6_corner():
    """White, product large, one small wordmark in the corner. Quietest option."""
    img = h_canvas()
    placed(img, 1240, 1240, 800, 780, alpha=False)
    img = B.wordmark(img, 70, 1440, size=52, variant=V)
    return img


def h7_rule_frame():
    """A thin inset rule. Structure without weight."""
    img = h_canvas()
    placed(img, 1080, 1080, 800, 790, alpha=False)
    d = ImageDraw.Draw(img)
    d.rectangle([64, 64, 1536, 1536], outline=B.col("deep", V), width=5)
    B.draw_text(d, 800, 1400, KIT, B.text(40, bold=True), B.rgba(B.col("ink", V), 255),
                0.4, "center")
    return img


def h8_deep_card():
    """Dark field, product on a white card. High contrast, still clean."""
    img = Image.new("RGB", (1600, 1600), B.col("deep", V)).convert("RGBA")
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([190, 190, 1410, 1410], radius=48, fill=B.col("surface", V))
    placed(img, 1040, 1040, 800, 800, alpha=False)
    img = B.wordmark(img, 800, 1470, size=54, align="center", variant=V)
    return img


def h9_rail():
    """Deep rail down one side with the mark turned on its side."""
    img = h_canvas()
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 300, 1600], fill=B.col("deep", V))
    placed(img, 1050, 1050, 950, 780, alpha=False)
    # Vertical wordmark: drawn flat, rotated, pasted.
    tmp = Image.new("RGBA", (900, 160), (0, 0, 0, 0))
    B.draw_text(ImageDraw.Draw(tmp), 0, 0, B.WORDMARK, B.display(76),
                B.rgba(B.col("on_dark", V), 255), -1.5)
    tmp = tmp.crop(tmp.getbbox()).rotate(90, expand=True)
    img.paste(tmp, (int(150 - tmp.width / 2), int(800 - tmp.height / 2)), tmp)
    return img


def h10_card_tint():
    """Tinted field, white rounded card. Softer than H8, same structure."""
    img = B.gradient(1600, 1600, [(0.0, B.col("sky", V)), (1.0, B.col("sky2", V))], V)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([170, 210, 1430, 1390], radius=40, fill=B.col("surface", V))
    placed(img, 1020, 1000, 800, 790, alpha=False)
    B.draw_text(d, 800, 1440, PROMISE, B.text(40, bold=True), B.rgba(B.col("deep", V), 255),
                0.4, "center")
    return img


def h11_spotlight():
    """Radial light behind the product on a tinted field."""
    img = Image.new("RGB", (1600, 1600), B.col("deep", V)).convert("RGBA")
    glow = Image.new("RGBA", (1600, 1600), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([180, 180, 1420, 1420], fill=B.rgba("#FFFFFF", 150))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(190)))
    placed(img, 1080, 1080, 800, 790)
    img = B.wordmark(img, 800, 1450, size=52, align="center", variant=V)
    return img


def h12_waterline():
    """Product above a wave silhouette. Graphic, and reads as the water niche."""
    img = h_canvas()
    placed(img, 1120, 1120, 800, 720, alpha=False)
    img = B.add_waves(img, [(1290, 26, 1.6, 0.4, "sky2", 255),
                            (1360, 22, 2.1, 2.2, "teal", 220),
                            (1430, 20, 1.4, 1.2, "sea", 235),
                            (1500, 18, 2.6, 3.1, "deep", 255)], V)
    B.draw_text(ImageDraw.Draw(img), 800, 1400, PROMISE, B.text(38, bold=True),
                B.rgba(B.col("on_dark", V), 255), 0.4, "center")
    return img


HEROES = [
    ("H1", "studio: product alone on white", h1_studio),
    ("H2", "gradient field, no band", h2_gradient),
    ("H3", "horizon behind product", h3_horizon),
    ("H4", "deep band at foot", h4_band_bottom),
    ("H5", "deep band at head", h5_band_top),
    ("H6", "corner mark only", h6_corner),
    ("H7", "thin inset rule", h7_rule_frame),
    ("H8", "dark field, white card", h8_deep_card),
    ("H9", "side rail, vertical mark", h9_rail),
    ("H10", "tinted field, white card", h10_card_tint),
    ("H11", "spotlight on dark", h11_spotlight),
    ("H12", "wave silhouette", h12_waterline),
]


# ================================================================ PIN DIRECTIONS
def pin_shell():
    return Image.new("RGB", B.SURFACES["pin"], B.col("surface", V)).convert("RGBA")


def p1_header_footer():
    """The current design. Kept as the baseline to compare against."""
    img = pin_shell()
    d = ImageDraw.Draw(img)
    fnt, size, track, lines = B.fit_wrap(d, KIT, B.DISPLAY_FONT, 880, 3, 96, -0.015)
    head = 50 + len(lines) * int(size * 1.1)
    d.rectangle([0, 0, 1000, head], fill=B.col("deep", V))
    y = 34
    for ln in lines:
        B.draw_text(d, 500, y, ln, fnt, B.rgba("#FFFFFF", 255), track, "center")
        y += int(size * 1.1)
    d.rectangle([0, 1250, 1000, 1500], fill=B.col("gold", V))
    B.draw_text(d, 500, 1276, PRICE, B.display(84), B.rgba(B.col("ink", V), 255), -1.7, "center")
    B.draw_text(d, 500, 1400, "FREE SHIPPING  -  30 DAY RETURNS", B.text(32, bold=True),
                B.rgba(B.col("ink", V), 255), align="center")
    B.draw_text(d, 500, 1450, PROMISE, B.text(28), B.rgba("#4A3A10", 255), align="center")
    placed(img, 870, 840, 500, 760)
    return img


def p2_full_bleed():
    """Horizon full bleed, hook at the top, product low. Scenic."""
    img = B.horizon(1000, 1500, V, sun_at=(0.74, 0.18), sun_r=110)
    d = ImageDraw.Draw(img)
    fnt, size, track, lines = B.fit_wrap(d, KIT, B.DISPLAY_FONT, 840, 2, 92, -0.015)
    y = 90
    for ln in lines:
        B.draw_text(d, 500, y, ln, fnt, B.rgba("#FFFFFF", 255), track, "center")
        y += int(size * 1.1)
    placed(img, 700, 640, 500, 1080)
    d.rectangle([0, 1400, 1000, 1500], fill=B.rgba(B.col("deep", V), 235))
    B.draw_text(d, 500, 1424, PRICE, B.display(58), B.rgba(B.col("gold", V), 255), -1.2, "center")
    return img


def p3_minimal():
    """White, small caps label, product large, price with no band at all."""
    img = pin_shell()
    d = ImageDraw.Draw(img)
    B.draw_text(d, 500, 70, KIT, B.text(30, bold=True), B.rgba(B.col("ink_soft", V), 255),
                7.0, "center")
    placed(img, 800, 900, 500, 700, alpha=False)
    B.draw_text(d, 500, 1250, PRICE, B.display(92), B.rgba(B.col("ink", V), 255), -1.8, "center")
    d.line([(340, 1380), (660, 1380)], fill=B.col("deep", V), width=4)
    B.draw_text(d, 500, 1410, PROMISE, B.text(28), B.rgba(B.col("ink_soft", V), 255),
                0.3, "center")
    return img


def p4_split_block():
    """Deep head block, white middle, gold price strip. Three clean bands."""
    img = pin_shell()
    d = ImageDraw.Draw(img)
    fnt, size, track, lines = B.fit_wrap(d, KIT, B.DISPLAY_FONT, 840, 2, 90, -0.015)
    head = 60 + len(lines) * int(size * 1.15)
    d.rectangle([0, 0, 1000, head], fill=B.col("deep", V))
    y = 46
    for ln in lines:
        B.draw_text(d, 500, y, ln, fnt, B.rgba("#FFFFFF", 255), track, "center")
        y += int(size * 1.15)
    d.rectangle([0, 1330, 1000, 1500], fill=B.col("gold", V))
    B.draw_text(d, 500, 1360, PRICE, B.display(76), B.rgba(B.col("ink", V), 255), -1.5, "center")
    B.draw_text(d, 500, 1452, "FREE SHIPPING  -  30 DAY RETURNS", B.text(28, bold=True),
                B.rgba(B.col("ink", V), 255), align="center")
    placed(img, 820, 820, 500, 880)
    return img


def p5_poster():
    """Dark poster: huge type, product floating in the middle."""
    img = Image.new("RGB", (1000, 1500), B.col("deep", V)).convert("RGBA")
    d = ImageDraw.Draw(img)
    fnt, size, track, lines = B.fit_wrap(d, KIT, B.DISPLAY_FONT, 880, 2, 132, -0.02)
    y = 110
    for ln in lines:
        B.draw_text(d, 500, y, ln, fnt, B.rgba("#FFFFFF", 255), track, "center")
        y += int(size * 1.02)
    placed(img, 780, 700, 500, 950)
    B.draw_text(d, 500, 1350, PRICE, B.display(96), B.rgba(B.col("gold", V), 255), -1.9, "center")
    B.draw_text(d, 500, 1450, PROMISE, B.text(30), B.rgba("#9FB6C8", 255), 0.3, "center")
    return img


def p6_editorial():
    """Thin rules, wide tracking, lots of white. Magazine, not marketplace."""
    img = pin_shell()
    d = ImageDraw.Draw(img)
    d.rectangle([70, 90, 930, 94], fill=B.col("deep", V))
    B.draw_text(d, 500, 130, KIT, B.text(28, bold=True), B.rgba(B.col("ink", V), 255),
                9.0, "center")
    d.rectangle([70, 200, 930, 202], fill=B.col("ink_soft", V))
    placed(img, 660, 700, 500, 660, alpha=False)
    d.rectangle([70, 1060, 930, 1062], fill=B.col("ink_soft", V))
    B.draw_text(d, 500, 1120, PRICE, B.text(64, bold=True), B.rgba(B.col("ink", V), 255),
                3.0, "center")
    B.draw_text(d, 500, 1250, "FREE SHIPPING", B.text(26, bold=True),
                B.rgba(B.col("ink_soft", V), 255), 5.0, "center")
    B.draw_text(d, 500, 1310, "30 DAY RETURNS", B.text(26, bold=True),
                B.rgba(B.col("ink_soft", V), 255), 5.0, "center")
    d.rectangle([70, 1400, 930, 1404], fill=B.col("deep", V))
    B.draw_text(d, 500, 1430, B.WORDMARK, B.display(40), B.rgba(B.col("deep", V), 255),
                -0.8, "center")
    return img


def p7_photo_first():
    """Product fills the frame, one thin bar at the foot. Maximum product."""
    img = pin_shell()
    placed(img, 940, 1180, 500, 660, alpha=False)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 1300, 1000, 1500], fill=B.col("deep", V))
    B.draw_text(d, 70, 1330, KIT, B.text(38, bold=True), B.rgba("#FFFFFF", 255), 0.4)
    B.draw_text(d, 70, 1400, PROMISE, B.text(26), B.rgba("#9FB6C8", 255))
    B.draw_text(d, 930, 1330, PRICE, B.display(68), B.rgba(B.col("gold", V), 255), -1.3, "right")
    return img


def p8_stacked():
    """Gold head, white middle, deep foot. Inverted band order."""
    img = pin_shell()
    d = ImageDraw.Draw(img)
    fnt, size, track, lines = B.fit_wrap(d, KIT, B.DISPLAY_FONT, 840, 2, 88, -0.015)
    head = 56 + len(lines) * int(size * 1.15)
    d.rectangle([0, 0, 1000, head], fill=B.col("gold", V))
    y = 42
    for ln in lines:
        B.draw_text(d, 500, y, ln, fnt, B.rgba(B.col("ink", V), 255), track, "center")
        y += int(size * 1.15)
    d.rectangle([0, 1300, 1000, 1500], fill=B.col("deep", V))
    B.draw_text(d, 500, 1330, PRICE, B.display(76), B.rgba("#FFFFFF", 255), -1.5, "center")
    B.draw_text(d, 500, 1430, "FREE SHIPPING  -  30 DAY RETURNS", B.text(28, bold=True),
                B.rgba(B.col("gold", V), 255), align="center")
    placed(img, 800, 800, 500, 850)
    return img


PINS = [
    ("P1", "header + body + footer (current)", p1_header_footer),
    ("P2", "full bleed horizon", p2_full_bleed),
    ("P3", "minimal, no bands", p3_minimal),
    ("P4", "split blocks", p4_split_block),
    ("P5", "dark poster", p5_poster),
    ("P6", "editorial rules", p6_editorial),
    ("P7", "product first, thin bar", p7_photo_first),
    ("P8", "inverted bands", p8_stacked),
]


# ================================================================ WORDMARK
def w_field():
    return Image.new("RGB", (1100, 320), B.col("deep", V)).convert("RGBA")


def w1_lower():
    img = w_field()
    B.draw_text(ImageDraw.Draw(img), 550, 110, B.WORDMARK, B.display(96),
                B.rgba("#FFFFFF", 255), -1.9, "center")
    return img


def w2_caps():
    img = w_field()
    B.draw_text(ImageDraw.Draw(img), 550, 118, B.WORDMARK.upper(), B.display(72),
                B.rgba("#FFFFFF", 255), 7.2, "center")
    return img


def w3_underline():
    img = w_field()
    img = B.wordmark(img, 550, 96, size=96, align="center", underline=True, variant=V)
    return img


def w4_glyph():
    """A small wave mark above the name. Gives the store a recognisable sign."""
    import math
    img = w_field()
    d = ImageDraw.Draw(img)
    pts = [(x, 92 + math.sin(x / 90.0) * 12) for x in range(430, 671, 3)]
    d.line(pts, fill=B.col("gold", V), width=7, joint="curve")
    B.draw_text(d, 550, 150, B.WORDMARK, B.display(88), B.rgba("#FFFFFF", 255), -1.7, "center")
    return img


def w5_stacked():
    img = w_field()
    d = ImageDraw.Draw(img)
    B.draw_text(d, 550, 80, "wave", B.display(72), B.rgba("#FFFFFF", 255), -1.4, "center")
    B.draw_text(d, 550, 168, "break8", B.display(72), B.rgba(B.col("gold", V), 255), -1.4, "center")
    return img


def w6_boxed():
    img = w_field()
    d = ImageDraw.Draw(img)
    d.rectangle([250, 78, 850, 242], outline=B.col("gold", V), width=4)
    B.draw_text(d, 550, 116, B.WORDMARK, B.display(80), B.rgba("#FFFFFF", 255), -1.6, "center")
    return img


WORDMARKS = [
    ("W1", "lowercase, plain", w1_lower),
    ("W2", "letterspaced caps", w2_caps),
    ("W3", "lowercase + gold rule (current)", w3_underline),
    ("W4", "wave glyph above", w4_glyph),
    ("W5", "stacked two lines", w5_stacked),
    ("W6", "boxed in hairline", w6_boxed),
]


# ================================================================ COLOUR DIRECTIONS
# Candidate palettes. NOT added to brand.py yet: a direction is promoted only once it is
# chosen, so brand.py cannot fill up with options nobody picked.
COLOURS = {
    "C1": ("Golden hour (current A)", {
        "sky": "#FFE0B2", "sky2": "#7DD3FC", "teal": "#0EA5E9", "sea": "#0369A1",
        "deep": "#073354", "gold": "#FFD678", "sun": "#FFF7D6"}),
    "C2": ("Navy and teal (current B)", {
        "sky": "#E0F2FE", "sky2": "#7DD3FC", "teal": "#0D9488", "sea": "#0F766E",
        "deep": "#0C4A6E", "gold": "#FACC15", "sun": "#ECFEFF"}),
    "C3": ("Deep ocean: near black + cyan", {
        "sky": "#CFFAFE", "sky2": "#67E8F9", "teal": "#22D3EE", "sea": "#0E7490",
        "deep": "#0B1220", "gold": "#FDE68A", "sun": "#ECFEFF"}),
    "C4": ("Sand and terracotta", {
        "sky": "#FDF3E3", "sky2": "#F5D0A9", "teal": "#EA8C55", "sea": "#C2410C",
        "deep": "#5A1F0B", "gold": "#FBBF24", "sun": "#FFF7ED"}),
    "C5": ("Mono: ink + one blue", {
        "sky": "#FFFFFF", "sky2": "#E2E8F0", "teal": "#2563EB", "sea": "#1E40AF",
        "deep": "#0F172A", "gold": "#93C5FD", "sun": "#F8FAFC"}),
    "C6": ("Sea glass: pale + amber", {
        "sky": "#E0F2F1", "sky2": "#99F6E4", "teal": "#14B8A6", "sea": "#115E59",
        "deep": "#0F3D3A", "gold": "#F59E0B", "sun": "#F0FDFA"}),
}


def swatch_row(pal, w=430, h=54):
    img = Image.new("RGB", (w, h), "#111827")
    d = ImageDraw.Draw(img)
    roles = ["sky", "sky2", "teal", "sea", "deep", "gold"]
    cw = w // len(roles)
    for i, r in enumerate(roles):
        d.rectangle([i * cw, 0, (i + 1) * cw, h], fill=pal[r])
    return img


def colour_hero(pal):
    """One fixed composition (H3 horizon) so only COLOUR varies across this board.

    brand.horizon() reads brand's OWN palette, so a candidate is applied by hand here
    rather than by switching brand.ACTIVE, which would have to be mutated to render six.
    """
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
    ImageDraw.Draw(glow).ellipse([468 - 156, 144 - 156, 468 + 156, 144 + 156],
                                 fill=B.rgba(pal["gold"], 170))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(60)))
    disc = Image.new("RGBA", (600, 600), (0, 0, 0, 0))
    ImageDraw.Draw(disc).ellipse([468 - 52, 144 - 52, 468 + 52, 144 + 52],
                                 fill=B.rgba(pal["sun"], 255))
    img = Image.alpha_composite(img, disc.filter(ImageFilter.GaussianBlur(3)))
    p = B.fit_inside(cut(), 400, 400)
    img.paste(p, (int(300 - p.width / 2), int(330 - p.height / 2)), p)
    # a gold price bar, so the accent is visible in context
    ImageDraw.Draw(img).rectangle([0, 540, 600, 600], fill=pal["gold"])
    B.draw_text(ImageDraw.Draw(img), 300, 552, PRICE, B.display(40),
                B.rgb(pal["deep"]) + (255,), -0.8, "center")
    return img


# ================================================================ RUN
def main():
    if not PRODUCT.exists():
        sys.exit(f"missing product frame {PRODUCT}")

    print(B.describe(V))
    print()

    sheet(OUT / "H_directions.png",
          "HERO DIRECTIONS",
          "12 compositions. Palette, product and promise held constant, so a preference is "
          "about LAYOUT. Say H3 and I narrow on it.",
          [(cid, lbl, fn()) for cid, lbl, fn in HEROES],
          cols=4, cell_w=380, cell_h=380)
    print("  H_directions.png")

    sheet(OUT / "P_directions.png",
          "PIN DIRECTIONS",
          "8 compositions at 1000x1500. Same held-constant rule. Say P4 and I narrow on it.",
          [(cid, lbl, fn()) for cid, lbl, fn in PINS],
          cols=4, cell_w=280, cell_h=420)
    print("  P_directions.png")

    sheet(OUT / "W_wordmark.png",
          "WORDMARK TREATMENTS",
          "6 ways to set the store name. Say W4 and I narrow on it.",
          [(cid, lbl, fn()) for cid, lbl, fn in WORDMARKS],
          cols=2, cell_w=540, cell_h=157, lab_h=40)
    print("  W_wordmark.png")

    # Colour board: swatches + one fixed composition per palette.
    cells = []
    for cid, (label, pal) in COLOURS.items():
        hero = colour_hero(pal)
        strip = swatch_row(pal, 430, 44)
        combo = Image.new("RGB", (430, 300 + 44), "#111827")
        combo.paste(hero.resize((300, 300), Image.LANCZOS).convert("RGB"), (0, 0))
        combo.paste(strip, (0, 300))
        cells.append((cid, label, combo))
    sheet(OUT / "C_colour.png",
          "COLOUR DIRECTIONS",
          "6 palettes on ONE fixed composition, so a preference is about COLOUR only. "
          "C1 and C2 are the current two.",
          cells, cols=3, cell_w=430, cell_h=344, lab_h=38)
    print("  C_colour.png")

    for p in sorted(OUT.glob("[HPCW]_*.png")):
        print(f"  {p.name:20} {Image.open(p).size}")
    print(f"\n{OUT}")


if __name__ == "__main__":
    main()
