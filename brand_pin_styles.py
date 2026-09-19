#!/usr/bin/env python3
"""brand_pin_styles.py - the eight pin layouts under test, as PRODUCTION code.

WHY THIS IS A SEPARATE MODULE FROM compose_pin_images.py. The eight layouts started life in
`brand_directions2.py` as exploration cells. The owner looked at them and asked to A/B test
all eight rather than pick one by eye. Promoting them here rather than copying them means
the pins that get POSTED are produced by the same code the test describes, so there is no
drift between what was chosen and what is live.

Each style is a function (canvas, hook, price, variant) -> image. All colour comes from
brand.col(), so every style follows the active palette automatically.

THE EIGHT, and what each one actually varies:
  P3 family  NO BANDS AT ALL. White throughout, hierarchy from type and rules only.
    P3a  label, product, price, rule, promise      (the round-1 P3, the control)
    P3b  rule ABOVE the price                       (changes what the line groups)
    P3c  promise in letterspaced caps                (more editorial, slightly colder)
    P3d  price only, no promise                      (the most minimal cell)
  P8 family  COLOURED HEAD AND FOOT BANDS.
    P8a  gold head + deep foot                       (the round-1 P8, the control)
    P8b  head only, no foot band                     (price and promise on white)
    P8c  gold head + a thin 100px foot                (less band, more product)
    P8d  head and foot SWAPPED                        (deep head, gold foot)

TWO CONTROLS, P3a AND P8a, are in the set on purpose. A test with no control can say which
variant won but not whether the family was worth having at all.

NO em dashes anywhere (project rule).
"""
from PIL import Image, ImageDraw

import brand as B

W, H = B.SURFACES["pin"]

# The product used on the EXPLORATION boards. Real pins use the listing's own hero PNG via
# compose_pin_images.py; this is only the default so a style can be rendered standalone.
PRODUCT = B.HERE / "kit images" / "_seat_0_crop.png"

# Header/footer geometry. One place, so a style cannot invent its own band height.
HEAD_PAD = 42
FOOT_H = 200
THIN_FOOT_H = 100


def blank(variant):
    return Image.new("RGB", (W, H), B.col("surface", variant)).convert("RGBA")


def _product(cy, box_w, box_h, cx=None, path=None):
    """Scale the product cutout into a box centred at (cx, cy). Returns (image, xy).

    path is the listing's own hero PNG, passed in by the caller so a pin can never show a
    different product from the listing it points at. The module-level PRODUCT is only the
    fallback for rendering a style standalone.
    """
    p = B.fit_inside(B.product_cutout(path or PRODUCT), box_w, box_h)
    return p, (int((cx or W / 2) - p.width / 2), int(cy - p.height / 2))


def _head(img, hook, fill_role, text_role, variant, pad=None):
    """Wrapped title in a band. Returns the band height. Shrinks rather than truncating."""
    d = ImageDraw.Draw(img)
    pad = pad or HEAD_PAD
    start, tracking_em, _ = B.TYPE["title"]
    fnt, size, tracking, lines = B.fit_wrap(d, hook.upper(), B.DISPLAY_FONT,
                                            W - 120, 3, start, tracking_em)
    head_h = pad + len(lines) * int(size * 1.1)
    d.rectangle([0, 0, W, head_h], fill=B.rgba(B.col(fill_role, variant), 255))
    y = pad - 8
    for ln in lines:
        B.draw_text(d, W / 2, y, ln, fnt, B.rgba(B.col(text_role, variant), 255),
                    tracking, "center")
        y += int(size * 1.1)
    return head_h


def _foot(img, price, variant, fill_role, text_role, promise=False, h=None):
    """Price band at the foot. Returns its top edge."""
    d = ImageDraw.Draw(img)
    h = h or FOOT_H
    top = H - h
    d.rectangle([0, top, W, H], fill=B.rgba(B.col(fill_role, variant), 255))
    pf, _, pt = B.role("display")
    B.draw_text(d, W / 2, top + 26, price, pf, B.rgba(B.col(text_role, variant), 255),
                pt, "center")
    B.draw_text(d, W / 2, top + 150, "FREE SHIPPING  -  30 DAY RETURNS",
                B.text(32, bold=True), B.rgba(B.col(text_role, variant), 255), align="center")
    if promise:
        B.draw_text(d, W / 2, top + 196, B.PROMISE, B.text(26),
                    B.rgba(B.col(text_role, variant), 255), align="center")
    return top


# ---------------------------------------------------------------- P3 family: no bands
def p3a(canvas, hook, price, variant, path=None):
    """Control. Label, product, price, rule, promise. No bands anywhere."""
    d = ImageDraw.Draw(canvas)
    B.draw_text(d, W / 2, 70, hook, B.text(30, bold=True), B.rgba(B.col("ink_soft", variant), 255),
                7.0, "center")
    p, xy = _product(700, 800, 900, path=path)
    canvas.paste(p, xy, p)
    B.draw_text(d, W / 2, 1250, price, B.display(92), B.rgba(B.col("ink", variant), 255),
                -1.8, "center")
    d.line([(340, 1380), (660, 1380)], fill=B.col("deep", variant), width=4)
    B.draw_text(d, W / 2, 1410, B.PROMISE, B.text(28), B.rgba(B.col("ink_soft", variant), 255),
                0.3, "center")
    return canvas


def p3b(canvas, hook, price, variant, path=None):
    """Rule ABOVE the price instead of below it."""
    d = ImageDraw.Draw(canvas)
    B.draw_text(d, W / 2, 70, hook, B.text(30, bold=True), B.rgba(B.col("ink_soft", variant), 255),
                7.0, "center")
    p, xy = _product(700, 800, 900, path=path)
    canvas.paste(p, xy, p)
    d.line([(340, 1200), (660, 1200)], fill=B.col("deep", variant), width=4)
    B.draw_text(d, W / 2, 1250, price, B.display(92), B.rgba(B.col("ink", variant), 255),
                -1.8, "center")
    B.draw_text(d, W / 2, 1410, B.PROMISE, B.text(28), B.rgba(B.col("ink_soft", variant), 255),
                0.3, "center")
    return canvas


def p3c(canvas, hook, price, variant, path=None):
    """Promise set in letterspaced caps. More editorial, slightly colder."""
    d = ImageDraw.Draw(canvas)
    B.draw_text(d, W / 2, 70, hook, B.text(30, bold=True), B.rgba(B.col("ink_soft", variant), 255),
                7.0, "center")
    p, xy = _product(700, 800, 900, path=path)
    canvas.paste(p, xy, p)
    B.draw_text(d, W / 2, 1250, price, B.display(92), B.rgba(B.col("ink", variant), 255),
                -1.8, "center")
    d.line([(340, 1380), (660, 1380)], fill=B.col("deep", variant), width=4)
    B.draw_text(d, W / 2, 1410, B.PROMISE.upper(), B.text(24, bold=True),
                B.rgba(B.col("ink_soft", variant), 255), 3.4, "center")
    return canvas


def p3d(canvas, hook, price, variant, path=None):
    """The most minimal cell: price only, no promise, no rule."""
    d = ImageDraw.Draw(canvas)
    B.draw_text(d, W / 2, 80, hook, B.text(30, bold=True), B.rgba(B.col("ink_soft", variant), 255),
                7.0, "center")
    p, xy = _product(720, 820, 940, path=path)
    canvas.paste(p, xy, p)
    B.draw_text(d, W / 2, 1290, price, B.display(96), B.rgba(B.col("ink", variant), 255),
                -1.9, "center")
    return canvas


# ---------------------------------------------------------------- P8 family: bands
def p8a(canvas, hook, price, variant, path=None):
    """Control. Gold head, deep foot, product between."""
    head = _head(canvas, hook, "gold", "ink", variant)
    top = _foot(canvas, price, variant, "deep", "gold")
    p, xy = _product((head + top) / 2, 800, 800, path=path)
    canvas.paste(p, xy, p)
    return canvas


def p8b(canvas, hook, price, variant, path=None):
    """Gold head only. Price and promise sit on white, no foot band."""
    head = _head(canvas, hook, "gold", "ink", variant)
    d = ImageDraw.Draw(canvas)
    p, xy = _product(780, 820, 850, path=path)
    canvas.paste(p, xy, p)
    B.draw_text(d, W / 2, 1300, price, B.display(84), B.rgba(B.col("ink", variant), 255),
                -1.7, "center")
    B.draw_text(d, W / 2, 1420, B.PROMISE, B.text(28), B.rgba(B.col("ink_soft", variant), 255),
                0.3, "center")
    return canvas


def p8c(canvas, hook, price, variant, path=None):
    """Gold head and a THIN deep foot. Less band, more product."""
    head = _head(canvas, hook, "gold", "ink", variant)
    d = ImageDraw.Draw(canvas)
    top = H - THIN_FOOT_H
    d.rectangle([0, top, W, H], fill=B.rgba(B.col("deep", variant), 255))
    B.draw_text(d, W / 2, top + 16, price, B.display(58), B.rgba(B.col("gold", variant), 255),
                -1.2, "center")
    p, xy = _product((head + top) / 2, 830, 900, path=path)
    canvas.paste(p, xy, p)
    return canvas


def p8d(canvas, hook, price, variant, path=None):
    """Head and foot SWAPPED: deep head, gold foot."""
    head = _head(canvas, hook, "deep", "on_dark", variant)
    top = _foot(canvas, price, variant, "gold", "ink", promise=True)
    p, xy = _product((head + top) / 2, 800, 800, path=path)
    canvas.paste(p, xy, p)
    return canvas


STYLES = {
    "P3a": ("no bands: label, price, rule, promise (control)", p3a),
    "P3b": ("no bands: rule above the price", p3b),
    "P3c": ("no bands: promise in caps", p3c),
    "P3d": ("no bands: price only", p3d),
    "P8a": ("bands: gold head, deep foot (control)", p8a),
    "P8b": ("bands: gold head only", p8b),
    "P8c": ("bands: gold head, thin foot", p8c),
    "P8d": ("bands: deep head, gold foot", p8d),
}

# The family split, used by the test to check that both families are represented.
FAMILIES = {"P3": ["P3a", "P3b", "P3c", "P3d"], "P8": ["P8a", "P8b", "P8c", "P8d"]}

# Styles whose promise line is DROPPED. P3d and P8c have no room for it by design, and that
# is the variable being tested, so it must not be quietly added back.
NO_PROMISE = {"P3d", "P8c"}
