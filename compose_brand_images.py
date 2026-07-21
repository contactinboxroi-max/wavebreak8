#!/usr/bin/env python3
"""compose_brand_images.py - wavebreak8 seller-profile brand assets.

Brand voice: beach / water / outdoor, curated & ready-to-go, warm and inviting,
"grab it and get out there". So the mark is a golden-hour ocean horizon: warm sky
-> brand-teal sea gradient, a soft sun, layered translucent wave bands for real
depth, and an auto-fit wordmark with a soft shadow so it reads on any crop.

  brand_avatar.png    - 800x800 profile photo (circle-safe: art kept inside center disc)
  brand_billboard.png  - 1600x400 store banner

    python compose_brand_images.py
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = Path(__file__).with_name("brand")
OUT.mkdir(exist_ok=True)

# palette
SKY = (255, 224, 178)      # warm golden-hour haze (top)
SKY2 = (125, 211, 252)     # light sky blue
TEAL = (14, 165, 233)      # brand teal
SEA = (3, 105, 161)        # mid sea
DEEP = (7, 51, 84)         # deep sea (bottom)
SUN = (255, 247, 214)
SUN_GLOW = (255, 214, 120)
FOAM = (255, 255, 255)
INK_SHADOW = (4, 34, 54)


def font(name, size):
    return ImageFont.truetype(f"C:/Windows/Fonts/{name}", size)


def fit_font(text, fname, maxw, start):
    s = start
    while s > 10:
        f = font(fname, s)
        if ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(text, font=f) <= maxw:
            return f
        s -= 2
    return font(fname, 10)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient(w, h, stops):
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / (h - 1)
        col = stops[-1][1]
        for i in range(len(stops) - 1):
            p0, c0 = stops[i]
            p1, c1 = stops[i + 1]
            if p0 <= t <= p1:
                col = lerp(c0, c1, (t - p0) / (p1 - p0) if p1 > p0 else 0)
                break
        d.line([(0, y), (w, y)], fill=col)
    return img.convert("RGBA")


def add_sun(base, cx, cy, r):
    W, H = base.size
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([cx - r * 3, cy - r * 3, cx + r * 3, cy + r * 3],
                                 fill=SUN_GLOW + (170,))
    glow = glow.filter(ImageFilter.GaussianBlur(r * 1.15))
    base = Image.alpha_composite(base, glow)
    disc = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(disc).ellipse([cx - r, cy - r, cx + r, cy + r], fill=SUN + (255,))
    disc = disc.filter(ImageFilter.GaussianBlur(3))
    return Image.alpha_composite(base, disc)


def wave_band(W, H, base_y, amp, freq, phase, color):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pts = [(x, base_y + math.sin(x / W * math.pi * 2 * freq + phase) * amp)
           for x in range(0, W + 1, 3)]
    pts += [(W, H), (0, H)]
    ImageDraw.Draw(layer).polygon(pts, fill=color)
    return layer


def add_waves(base, bands):
    for base_y, amp, freq, phase, color in bands:
        base = Image.alpha_composite(base, wave_band(*base.size, base_y, amp, freq, phase, color))
    return base


def text_shadow(base, xy, text, fnt, fill=(255, 255, 255, 255), off=(0, 7), blur=10, alpha=150):
    W, H = base.size
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + off[0], xy[1] + off[1]), text, font=fnt,
                            fill=INK_SHADOW + (alpha,))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    base = Image.alpha_composite(base, sh)
    ImageDraw.Draw(base).text(xy, text, font=fnt, fill=fill)
    return base


def avatar():
    S = 800
    c = gradient(S, S, [(0.0, SKY), (0.22, SKY2), (0.5, TEAL), (0.75, SEA), (1.0, DEEP)])
    c = add_sun(c, S * 0.5, S * 0.30, 78)
    c = add_waves(c, [
        (500, 26, 2.0, 0.4, TEAL + (150,)),
        (545, 30, 1.6, 2.1, SEA + (170,)),
        (515, 14, 3.0, 1.0, FOAM + (55,)),      # foam highlight
        (600, 34, 1.3, 3.4, DEEP + (200,)),
        (585, 12, 3.4, 0.2, FOAM + (45,)),
    ])
    # wordmark, auto-fit inside circle-safe width
    d = ImageDraw.Draw(c)
    f = fit_font("wavebreak8", "ariblk.ttf", S * 0.74, 150)
    w = d.textlength("wavebreak8", font=f)
    asc, desc = f.getmetrics()
    y = S * 0.40
    c = text_shadow(c, ((S - w) / 2, y), "wavebreak8", f)
    # thin accent underline in gold
    d = ImageDraw.Draw(c)
    uy = y + asc + 10
    d.line([((S - w) / 2 + 6, uy), ((S + w) / 2 - 6, uy)], fill=SUN_GLOW + (255,), width=8)
    c.convert("RGB").save(OUT / "brand_avatar.png")


def billboard():
    W, H = 1600, 400
    c = gradient(W, H, [(0.0, SKY), (0.28, SKY2), (0.55, TEAL), (0.8, SEA), (1.0, DEEP)])
    c = add_sun(c, W * 0.86, H * 0.34, 66)
    c = add_waves(c, [
        (250, 20, 2.2, 0.3, TEAL + (150,)),
        (285, 24, 1.7, 2.0, SEA + (170,)),
        (262, 10, 3.4, 1.0, FOAM + (55,)),
        (330, 26, 1.4, 3.2, DEEP + (200,)),
    ])
    f = fit_font("wavebreak8", "ariblk.ttf", W * 0.52, 132)
    x = W * 0.05
    y = H * 0.20
    c = text_shadow(c, (x, y), "wavebreak8", f)
    d = ImageDraw.Draw(c)
    asc, desc = f.getmetrics()
    ty = y + asc + 6
    d.text((x + 4, ty), "beach  ·  water  ·  outdoor  —  ready-to-go gear",
           font=font("arialbd.ttf", 40), fill=(233, 246, 255, 255))
    c.convert("RGB").save(OUT / "brand_billboard.png")


if __name__ == "__main__":
    avatar()
    billboard()
    print(f"wrote {OUT/'brand_avatar.png'}, {OUT/'brand_billboard.png'}")
