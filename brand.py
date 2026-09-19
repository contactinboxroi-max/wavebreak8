#!/usr/bin/env python3
"""brand.py - the SINGLE SOURCE OF BRAND TOKENS for every wavebreak8 surface.

WHY THIS EXISTS. The palette was already split across about 26 scripts: TEAL was
#0EA5E9 on the older kits and #0D9488 on the newest ones, NAVY was three different
values, and the red CTA band (#DC2626) is not in any brand palette at all. Band
heights ranged 210 to 300 for no reason. That is not a brand system, it is 26
separate taste calls, and nothing could tell you which was the brand one.

Everything here is a ROLE, never a raw colour, so a palette swap is ONE constant
and no compose script changes. That is what makes the Pinterest palette split in
the plan a one-line switch instead of a second codebase.

TWO MEASURED RULES, both computed rather than felt:

1. WHITE TEXT GOES ON DEEP, SEA OR NAVY. NEVER ON TEAL.
   White on the brand teal #0EA5E9 is 2.77:1, which FAILS. That is what the
   current hero images do. White on DEEP #073354 is 13.0:1 and on SEA #0369A1 is
   5.87:1. Bands use those. TEAL stays an accent and a gradient stop only.

2. TRACKING IS SIZE-SPECIFIC. Large display text gets NEGATIVE tracking, small
   text gets slightly positive. One value for all sizes is wrong somewhere by
   construction, which is the rule borrowed from Apple's typography guidance via
   the design skills the owner asked for.

NO em dashes anywhere (project rule).
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).parent
FONT_DIR = HERE / "brand" / "fonts"

# ---------------------------------------------------------------- palettes
# Role names, so no compose script ever names a colour.
#   sky / sky2   gradient top stops (light)
#   teal         BRAND ACCENT. Gradient stop only, never a text background.
#   sea          mid tone, safe for white text (5.87:1)
#   deep         dark tone, safe for white text (13.0:1). Bands and footers.
#   gold         the accent. Underlines, highlights, CTA bands (12.8:1 with ink).
#   surface      product background
#   ink/ink_soft text on light
#   on_dark      text on deep/sea/navy
PALETTES = {
    "A": {
        "label": "Golden hour",
        "note": "The existing avatar and billboard art. Warm, outdoor, sunset.",
        "sky": "#FFE0B2",
        "sky2": "#7DD3FC",
        "teal": "#0EA5E9",
        "sea": "#0369A1",
        "deep": "#073354",
        "gold": "#FFD678",
        "sun": "#FFF7D6",
        "surface": "#FFFFFF",
        "surface_alt": "#F8FAFC",
        "ink": "#111827",
        "ink_soft": "#6B7280",
        "on_dark": "#FFFFFF",
        "good": "#10B981",
    },
    "B": {
        "label": "Navy and teal",
        "note": "The newest kits and the current pins. Cooler, more clinical.",
        "sky": "#E0F2FE",
        "sky2": "#7DD3FC",
        "teal": "#0D9488",
        "sea": "#0F766E",
        "deep": "#0C4A6E",
        "gold": "#FACC15",
        "sun": "#ECFEFF",
        "surface": "#FFFFFF",
        "surface_alt": "#F8FAFC",
        "ink": "#111827",
        "ink_soft": "#6B7280",
        "on_dark": "#FFFFFF",
        "good": "#10B981",
    },
    "C": {
        "label": "Sea glass",
        "note": "CHOSEN 2026-09-19 from six colour directions. Pale sea glass with an amber "
                "accent. The quietest of the six, which is what the picks kept asking for.",
        "sky": "#E0F2F1",
        "sky2": "#99F6E4",
        "teal": "#14B8A6",
        "sea": "#115E59",
        "deep": "#0F3D3A",
        "gold": "#F59E0B",
        "sun": "#F0FDFA",
        "surface": "#FFFFFF",
        "surface_alt": "#F8FAFC",
        "ink": "#111827",
        "ink_soft": "#6B7280",
        "on_dark": "#FFFFFF",
        "good": "#10B981",
    },
}

# ONE CONSTANT flips the whole store. Set by the render-off, then by the Pinterest
# palette split, which is the only place the two are meant to differ.
#
# CHOSEN "C" (Sea glass), 2026-09-19, from six colour directions. The owner's picks across
# all four boards pointed the same way: every one was the QUIETEST option on its board. C
# is the palest of the six, so it is the one that matches that read.
# A and B are NOT deleted. They are the historical options and the other arms if a palette
# test ever runs; they cost nothing to keep and the swap is this one line.
ACTIVE = "C"

# The store-level promise, carried FIRST on every surface. The per-listing guarantee
# brand (Clear-View, Stay-Dry, ...) becomes the SUB-LINE. docs/identity.md measured 11
# guarantees across 16 listings and called that noise rather than a system; this is the
# one-line replacement, and the 11 decay naturally instead of being renamed in a batch.
#
# CHOSEN 2026-09-19. The deciding argument is the job this line has to do: it must make a
# dry bag, a compass and a pair of fishing pliers read as ONE store. "The layer around your
# gear" is the only one of the three that does that, and it is a direct compression of the
# position docs/identity.md already measured. The other two are true but generic enough
# that any competitor could use them, which is exactly the problem being fixed.
# IT IS THE MOST ABSTRACT OF THE THREE, so the sub-line must always carry something
# concrete, and the listing copy must keep explaining what the kits actually are.
PROMISE = "The layer around your gear"
PROMISE_OPTIONS = [
    "The layer around your gear",
    "Ready-to-go gear for the water",
    "Beach, water, outdoor. Sorted.",
]

WORDMARK = "wavebreak8"

# ---------------------------------------------------------------- surfaces
# Sizes per surface. eBay gallery and pin are the two that carry real volume.
SURFACES = {
    "ebay_image": (1600, 1600),   # eBay gallery frame, square
    "pin":        (1000, 1500),   # Pinterest pin, 2:3 vertical
    "avatar":     (800, 800),     # eBay profile photo. Square, safely above any minimum.
    "billboard":  (1600, 400),    # LEGACY. No eBay destination (account has no Store).
    "pin_cover":  (800, 450),     # Pinterest profile cover. UNVERIFIED, confirm in the UI.
}

# ---------------------------------------------------------------- typography
# role -> (size, tracking in em, line height as a multiple of size)
# Tracking is NEGATIVE as size grows and positive as it shrinks. See rule 2 above.
TYPE = {
    "wordmark": (132, -0.02, 1.0),
    "display":  (150, -0.02, 1.05),
    "title":    (96, -0.015, 1.1),
    "subtitle": (42, -0.005, 1.25),
    "label":    (38, 0.0, 1.2),
    "caption":  (30, 0.01, 1.3),
}

# The display face ships IN THE REPO and is loaded by PATH, so it renders identically on
# Windows and Linux. Every other compose script asks Pillow for a Windows font by name,
# which on Linux resolves to Liberation Sans, so "Impact" is not condensed there and every
# title is a different width per machine.
#
# CHOSEN Anton, 2026-09-19, out of the three fetched candidates. It fills the SAME visual
# role as the Impact it replaces, so existing layouts survive almost unchanged, and it is
# genuinely condensed rather than a face that merely looks heavy. The other two stay in
# brand/fonts because the owner has not seen the render-off yet and a swap is this one line:
#   Archivo Black  is much wider and would re-flow every title
#   Barlow Condensed ExtraBold  is rounder and more technical
DISPLAY_FONT = "Anton-Regular.ttf"
DISPLAY_CANDIDATES = [
    "Anton-Regular.ttf",
    "ArchivoBlack-Regular.ttf",
    "BarlowCondensed-ExtraBold.ttf",
]

# Body face. Arial and Liberation Sans are metric-compatible, so these two ARE identical
# across the two machines, which is why the body stays on them.
TEXT_BOLD = "arialbd.ttf"
TEXT_REGULAR = "arial.ttf"


# ---------------------------------------------------------------- colour
def rgb(hexstr):
    h = hexstr.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgba(hexstr, alpha):
    return rgb(hexstr) + (alpha,)


def palette(variant=None):
    """The active palette as a dict of RGB tuples keyed by role."""
    return {k: v for k, v in PALETTES[variant or ACTIVE].items()
            if isinstance(v, str) and v.startswith("#")}


def col(role, variant=None):
    """One role as a HEX STRING, for passing to rgba() or PIL directly.

    Raises on an unknown role rather than returning black, because a typo'd role that
    silently renders black is a brand asset that looks deliberate and is not.
    """
    p = palette(variant)
    if role not in p:
        raise KeyError(f"unknown brand role {role!r}; known: {sorted(p)}")
    return p[role]


# ---------------------------------------------------------------- fonts
def load(name, size):
    """Resolve a font by filename and LOAD IT, or raise.

    Order: the repo's own brand/fonts, then the Windows font directory, then the bare
    name (which lets fontconfig resolve it, the route the Linux session hook relies on).

    FAILS LOUD ON PURPOSE. Pillow falls back to a bitmap face when a name does not
    resolve, rendering text at roughly a fifth of the intended width and raising nothing
    at all. A silent fallback here is a wrecked brand asset that reports success, which is
    the same failure shape as the "0 aspects" alarm and the captcha page that returns 200.
    """
    for candidate in (FONT_DIR / name, Path("C:/Windows/Fonts") / name):
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size)
    try:
        return ImageFont.truetype(name, size)
    except OSError as e:
        raise OSError(
            f"brand font {name!r} did not resolve to a real file and Pillow would have "
            f"silently used a bitmap face. Looked in {FONT_DIR} and C:/Windows/Fonts. "
            f"Run _fetch_brand_fonts.py for the display face. ({e})"
        ) from e


def display(size):
    """The shipped display face. Used for every headline and the wordmark."""
    return load(DISPLAY_FONT, size)


def text(size, bold=False):
    """The body face. Metric-compatible across Windows and Linux."""
    return load(TEXT_BOLD if bold else TEXT_REGULAR, size)


def role(name):
    """(font, size, tracking_px) for a TYPE role. Display face for the big roles."""
    if name not in TYPE:
        raise KeyError(f"unknown type role {name!r}; known: {sorted(TYPE)}")
    size, tracking_em, _ = TYPE[name]
    fnt = display(size) if name in ("wordmark", "display", "title") else text(size, bold=True)
    return fnt, size, size * tracking_em


# ---------------------------------------------------------------- text drawing
def text_width(draw, s, fnt, tracking=0.0):
    """Width of s including tracking. Per-character when tracking is set, which drops
    kerning, so the plain path is kept for tracking of exactly zero."""
    if not tracking:
        return draw.textlength(s, font=fnt)
    return (sum(draw.textlength(c, font=fnt) for c in s)
            + tracking * (len(s) - 1))


def draw_text(draw, x, y, s, fnt, fill, tracking=0.0, align="left"):
    """Draw s with optional tracking, aligned left/center/right about x. Returns width."""
    w = text_width(draw, s, fnt, tracking)
    if align == "center":
        x -= w / 2
    elif align == "right":
        x -= w
    if not tracking:
        draw.text((x, y), s, font=fnt, fill=fill)
        return w
    cx = x
    for ch in s:
        draw.text((cx, y), ch, font=fnt, fill=fill)
        cx += draw.textlength(ch, font=fnt) + tracking
    return w


def wrap(draw, s, fnt, max_w, tracking=0.0, max_lines=None):
    """Greedy word wrap against max_w. Returns the lines that fit."""
    words, lines, cur = s.split(), [], ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if text_width(draw, trial, fnt, tracking) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
            if max_lines and len(lines) >= max_lines:
                return lines
    if cur:
        lines.append(cur)
    return lines[:max_lines] if max_lines else lines


def fit_size(s, fname, max_w, start, floor=10, step=2):
    """Largest font SIZE at which s fits max_w. Returns an int, not a font.

    Measured on a scratch draw, so it does not need a real canvas. The first version of
    this returned a loaded font while its name and docstring both said size, and the
    mismatch surfaced as a TypeError deep inside Pillow rather than here.
    """
    scratch = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    size = start
    while size > floor:
        if scratch.textlength(s, font=load(fname, size)) <= max_w:
            break
        size -= step
    return max(size, floor)


def fit_wrap(draw, s, fname, max_w, max_lines, start, tracking_em=0.0, floor=40, step=4):
    """Largest size at which s wraps into at most max_lines. Returns (font, size, tracking, lines).

    IT NEVER TRUNCATES, AND THAT IS THE WHOLE POINT. The pin header used to cap at three
    lines and simply drop the rest, which turned kayak-deck-bag-kit's hook from a
    two-product description into a one-product one with no error anywhere. A pin image
    that shows a deck bag and omits the pouch it ships with is the not-as-described
    failure class, and it would have looked like a slightly shorter title.
    """
    size = start
    while size > floor:
        fnt = load(fname, size)
        tracking = size * tracking_em
        lines = wrap(draw, s, fnt, max_w, tracking)
        if len(lines) <= max_lines:
            return fnt, size, tracking, lines
        size -= step
    fnt = load(fname, floor)
    tracking = floor * tracking_em
    return fnt, floor, tracking, wrap(draw, s, fnt, max_w, tracking)


def text_shadow(img, x, y, s, fnt, fill=(255, 255, 255, 255), offset=(0, 7),
                blur=10, alpha=150, tracking=0.0, align="left"):
    """Composite a blurred shadow under s, then draw s on top. Returns the image."""
    w, h = img.size
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw_text(ImageDraw.Draw(layer), x + offset[0], y + offset[1], s, fnt,
              rgba("#042236", alpha), tracking, align)
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    out = Image.alpha_composite(img, layer)
    draw_text(ImageDraw.Draw(out), x, y, s, fnt, fill, tracking, align)
    return out


# ---------------------------------------------------------------- art helpers
def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient(w, h, stops, variant=None):
    """Vertical gradient. stops = [(position 0..1, hex or role name), ...]."""
    p = palette(variant)
    resolved = [(pos, rgb(p.get(c, c)) if isinstance(c, str) else c) for pos, c in stops]
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(h - 1, 1)
        c = resolved[-1][1]
        for i in range(len(resolved) - 1):
            p0, c0 = resolved[i]
            p1, c1 = resolved[i + 1]
            if p0 <= t <= p1:
                c = lerp(c0, c1, (t - p0) / (p1 - p0) if p1 > p0 else 0)
                break
        d.line([(0, y), (w, y)], fill=c)
    return img.convert("RGBA")


def horizon(w, h, variant=None, sun_at=(0.5, 0.30), sun_r=None):
    """The signature surface: sky to sea gradient with a soft sun. No waves, no text."""
    p = palette(variant)
    img = gradient(w, h, [(0.0, p["sky"]), (0.22, p["sky2"]), (0.5, p["teal"]),
                          (0.75, p["sea"]), (1.0, p["deep"])], variant)
    r = sun_r or min(w, h) * 0.10
    cx, cy = w * sun_at[0], h * sun_at[1]
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([cx - r * 3, cy - r * 3, cx + r * 3, cy + r * 3],
                                 fill=rgba(p["gold"], 170))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(r * 1.15)))
    disc = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(disc).ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgba(p["sun"], 255))
    return Image.alpha_composite(img, disc.filter(ImageFilter.GaussianBlur(3)))


def add_waves(img, bands, variant=None):
    """Layered translucent sine bands for depth. bands = [(base_y, amp, freq, phase, role/hex, alpha)]."""
    p = palette(variant)
    w, h = img.size
    for base_y, amp, freq, phase, colour, alpha in bands:
        import math
        layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        pts = [(x, base_y + math.sin(x / w * math.pi * 2 * freq + phase) * amp)
               for x in range(0, w + 1, 3)]
        pts += [(w, h), (0, h)]
        ImageDraw.Draw(layer).polygon(pts, fill=rgba(p.get(colour, colour), alpha))
        img = Image.alpha_composite(img, layer)
    return img


def wordmark(img, x, y, size=None, align="left", underline=False, fill=None, variant=None):
    """The store name in the display face. Returns the image.

    One function for every surface, so the mark is literally the same mark on the
    avatar, the billboard, a pin and a video end card.
    """
    p = palette(variant)
    size = size or TYPE["wordmark"][0]
    fnt = display(size)
    tracking = size * TYPE["wordmark"][1]
    img = text_shadow(img, x, y, WORDMARK, fnt, fill or rgba(p["on_dark"], 255),
                      tracking=tracking, align=align)
    if underline:
        d = ImageDraw.Draw(img)
        w = text_width(d, WORDMARK, fnt, tracking)
        left = x - w / 2 if align == "center" else (x - w if align == "right" else x)
        _, top, _, _ = fnt.getbbox(WORDMARK)
        uy = int(y + top + size * 1.05)
        d.line([(left + size * 0.05, uy), (left + w - size * 0.05, uy)],
               fill=rgba(p["gold"], 255), width=max(4, size // 16))
    return img


# ---------------------------------------------------------------- product images
def load_product(path, white=232, trim=14):
    """Whiten a studio background and trim to the product.

    Moved here because compose_pin_images.py and the kit composes each carried their own
    copy of this, and a product framed differently per surface is the opposite of a system.
    """
    from PIL import ImageChops
    im = Image.open(path).convert("RGB").point(lambda v: 255 if v > white else v)
    box = (ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255)))
           .convert("L").point(lambda v: 255 if v > trim else 0).getbbox())
    return im.crop(box) if box else im


def fit_inside(img, box_w, box_h):
    """Scale to FIT, never to fill. A crop can cut a product's edges off, and these
    products are shown at a deliberate scale."""
    scale = min(box_w / img.width, box_h / img.height)
    return img.resize((max(1, round(img.width * scale)), max(1, round(img.height * scale))),
                      Image.LANCZOS)


def product_cutout(path):
    """The product with a TRANSPARENT background, so it can sit on a tinted field.

    Flood fills the outer white from the four corners rather than thresholding every white
    pixel. A threshold also punches holes in white detail INSIDE the product; the corners
    are what identify the background as a background rather than a colour.

    Lives here rather than in a compose script because two surfaces need it (the hero
    templates and the pin styles) and a second copy would drift.
    """
    im = Image.open(path).convert("RGB").point(lambda v: 255 if v > 240 else v)
    ff = im.copy()
    for c in ((0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1)):
        if ff.getpixel(c) != (255, 0, 255):
            ImageDraw.floodfill(ff, c, (255, 0, 255), thresh=32)
    try:
        import numpy as np
        arr, farr = np.array(im), np.array(ff)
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


def paste_centered(canvas, img, cx, cy):
    """Paste img centred on (cx, cy). Returns the canvas."""
    canvas.paste(img, (int(cx - img.width / 2), int(cy - img.height / 2)))
    return canvas


# ---------------------------------------------------------------- templates
# THE TWO CHOSEN LISTING TEMPLATES. Promoted here from the exploration boards so every kit
# compose calls the same function instead of re-implementing the layout, which is how the
# old scripts drifted into three palettes and five band heights.
#
# POSITION 0 AND POSITIONS 1+ ARE DIFFERENT JOBS, so they are different templates and the
# choice is not a contradiction:
#   hero_clean   the PRIMARY image. Product alone, no text. eBay's picture standards
#                discourage text and borders on a primary image, and the store's
#                best-clicking listing is a raw product shot.
#   hero_branded a branded frame for the rest of the gallery, where a buyer who has already
#                clicked gets the promise.
# The owner picked BOTH (H1 and H10), which is correct rather than indecisive.

def hero_clean(product_path, size=None, margin=0.89):
    """Position 0: the product alone on white. Nothing else in the frame.

    margin is the fraction of the frame the product's longest side may occupy. 0.89 is
    deliberately below the maximum: a product that touches the edge reads as a crop.
    """
    w, h = size or SURFACES["ebay_image"]
    img = Image.new("RGB", (w, h), col("surface")).convert("RGBA")
    product = load_product(product_path)
    box = fit_inside(product, int(w * margin), int(h * margin))
    return paste_centered(img, box, w / 2, h / 2)


def hero_branded(product_path, size=None, promise=None):
    """Positions 1+: the chosen frame. Soft tinted field, white card, promise beneath.

    This is H10a's geometry with H10c's UNIFORM tint. H10a faded sky into sky2; H10c used
    one flat colour. The owner picked H10a's structure and H10c's softer, non-gradient
    tint, so the field here is flat sky. Keeping the two apart matters: a gradient behind a
    card competes with the card's edge, and a flat field lets the card read as one object.
    """
    w, h = size or SURFACES["ebay_image"]
    img = Image.new("RGB", (w, h), col("sky")).convert("RGBA")
    d = ImageDraw.Draw(img)

    # Card inset is a fraction of the frame, so this scales to any surface size.
    inset = int(w * 0.106)
    card = (inset, int(h * 0.131), w - inset, h - int(h * 0.169))
    d.rounded_rectangle(card, radius=int(w * 0.025), fill=col("surface"))

    product = load_product(product_path)
    box = fit_inside(product, int((card[2] - card[0]) * 0.78), int((card[3] - card[1]) * 0.70))
    paste_centered(img, box, (card[0] + card[2]) / 2, (card[1] + card[3]) / 2 - h * 0.025)

    draw_text(d, w / 2, card[3] + h * 0.044, promise or PROMISE,
              text(int(w * 0.025), bold=True), rgba(col("deep"), 255), w * 0.00025, "center")
    return img


# ---------------------------------------------------------------- self-report
def describe(variant=None):
    """Human-readable summary. Every compose script can print this so a render says
    which system produced it."""
    v = variant or ACTIVE
    p = PALETTES[v]
    return (f"brand {v} ({p['label']})  display={DISPLAY_FONT}  "
            f"promise={PROMISE!r}\n" + "\n".join(f"  {k:12} {p[k]}" for k in sorted(palette(v))))


if __name__ == "__main__":
    print(describe())
    print("\ncandidates:")
    for c in DISPLAY_CANDIDATES:
        try:
            load(c, 40)
            print(f"  OK    {c}")
        except OSError as e:
            print(f"  MISS  {c}  {e}")
