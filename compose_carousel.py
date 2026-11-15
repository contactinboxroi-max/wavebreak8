#!/usr/bin/env python3
"""compose_carousel.py - Instagram and Facebook carousels for the store (owner, 2026-10-04: carousels
replace the one-photo posts, the mascot is the face of the brand). The design system is
docs/marketing/carousel.md; this file draws it.

One carousel is one JSON file in product data/carousels/<job>.json: the product key and its slides.
Every picture on a slide is a crop of the listing's own photos (kit images/), so a slide never
shows what the listing does not. Slides render to cloudflare/pages/public/c/<job>/<n>.jpg and are
served from https://wavebreak8.pages.dev/c/<job>/<n>.jpg, which is where Meta fetches them.

    python compose_carousel.py render <job>   # draw the slides and a contact sheet beside the job
    python compose_carousel.py urls <job>     # the public address of each slide
    python compose_carousel.py deploy         # publish cloudflare/pages (the whole site) and check every slide answers
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import brand as B

HERE = Path(__file__).parent
JOBS = HERE / "product data" / "carousels"
SITE = HERE / "cloudflare" / "pages"
OUT = SITE / "public" / "c"
BASE = "https://wavebreak8.pages.dev/c"
W, H, M = 1080, 1350, 60                     # Instagram's 4:5 portrait, and the side margin
V = B.ACTIVE
col = lambda r: B.col(r, V)


def job(name):
    return json.loads((JOBS / f"{name}.json").read_text(encoding="utf-8"))


def urls(name):
    return [f"{BASE}/{name}/{i}.jpg" for i in range(1, len(job(name)["slides"]) + 1)]


def words(j):
    """Every word a carousel shows, for the same checks a caption gets (meta_post.caption_problems)."""
    out = []
    for s in j["slides"]:
        out += [s.get("title", ""), s.get("say", "")] + s.get("lines", []) + s.get("steps", [])
        if s.get("price"):
            out.append(f"${s['price']}")
    return " ".join(x for x in out if x)


# ------------------------------------------------------------------------ drawing

def background():
    y = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array(B.rgb(col("sky")), float), np.array(B.rgb(col("surface")), float)
    return Image.fromarray(((top * (1 - y) + bot * y) * np.ones((1, W, 1))).astype(np.uint8)).convert("RGBA")


def card(img, photo, crop, box, fit="cover"):
    """The listing photo, cropped to `crop` (fractions of the photo), fitted into a white rounded
    card at box, with a soft shadow under it. fit "cover" fills the card (a photo); "contain" shows
    the whole crop on white (a diagram, where cutting an edge would hide a part)."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    src = Image.open(HERE / photo).convert("RGB")
    sw, sh = src.size
    c = [int(crop[0] * sw), int(crop[1] * sh), int(crop[2] * sw), int(crop[3] * sh)]
    src = src.crop(c)
    scale = (max if fit == "cover" else min)(w / src.width, h / src.height)
    src = src.resize((round(src.width * scale), round(src.height * scale)), Image.LANCZOS)
    if fit == "cover":
        src = src.crop(((src.width - w) // 2, (src.height - h) // 2, (src.width - w) // 2 + w, (src.height - h) // 2 + h))
    else:
        bg = Image.new("RGB", (w, h), B.rgb(col("surface")))
        bg.paste(src, ((w - src.width) // 2, (h - src.height) // 2))
        src = bg
    sh_ = Image.new("L", (w + 80, h + 80), 0)
    ImageDraw.Draw(sh_).rounded_rectangle([40, 40, w + 40, h + 40], 44, fill=90)
    sh_ = sh_.filter(ImageFilter.GaussianBlur(18))
    shadow = Image.new("RGBA", sh_.size, B.rgba(col("deep"), 255))
    shadow.putalpha(sh_)
    img.alpha_composite(shadow, (x0 - 40, y0 - 28))
    mask = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w * 2 - 1, h * 2 - 1], 80, fill=255)
    img.paste(src, (x0, y0), mask.resize((w, h), Image.LANCZOS))
    ImageDraw.Draw(img).rounded_rectangle([x0, y0, x1, y1], 40, outline=col("surface"), width=6)


def header(img, n, total, dark=False, mark=True):
    d = ImageDraw.Draw(img)
    ink = col("on_dark") if dark else col("deep")
    if mark:                                 # the end card carries the wordmark at its foot instead
        B.draw_text(d, M, 42, "wavebreak8", B.display(44), ink, 44 * -0.02)
    f = B.text(28, True)
    label = f"{n} / {total}"
    tw = d.textlength(label, font=f)
    d.rounded_rectangle([W - M - tw - 40, 40, W - M, 92], 26, fill=col("gold") if dark else col("deep"))
    d.text((W - M - tw - 20, 51), label, font=f, fill=col("ink") if dark else col("on_dark"))


def swipe(img):
    d = ImageDraw.Draw(img)
    f = B.text(30, True)
    B.draw_text(d, W - M - 70, H - 78, "swipe", f, col("sea"), 0.3, "right")
    for i in range(3):
        x = W - M - 52 + i * 18
        d.line([(x, H - 74), (x + 12, H - 62), (x, H - 50)], fill=col("sea"), width=5)


_MASCOT = {}


def mascot(size, face="open"):
    """The store's mascot (compose_video.py draws it for the Reels), as a still of `size` pixels."""
    if (size, face) not in _MASCOT:
        import compose_video
        m = compose_video._mascot_frame(0, face, (0.2, 0.1))
        _MASCOT[(size, face)] = m.resize((size, size), Image.LANCZOS)
    return _MASCOT[(size, face)]


def bubble(img, text, box, dark=False):
    """A speech bubble with a tail pointing left, words wrapped into it."""
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    fill, ink = (col("surface"), col("ink")) if not dark else (col("gold"), col("ink"))
    fnt, size, tr, lines = B.fit_wrap(d, text, B.TEXT_BOLD, x1 - x0 - 64, 2, 44, floor=30, step=2)
    lh = int(size * 1.25)
    h = lh * len(lines) + 56
    yc = (y0 + y1) // 2
    top = yc - h // 2
    d.rounded_rectangle([x0, top, x1, top + h], 36, fill=fill, outline=col("deep"), width=4)
    d.polygon([(x0 + 4, yc - 18), (x0 - 34, yc + 10), (x0 + 4, yc + 18)], fill=fill)
    d.line([(x0 + 2, yc - 18), (x0 - 34, yc + 10), (x0 + 2, yc + 18)], fill=col("deep"), width=4)
    for i, ln in enumerate(lines):
        B.draw_text(d, x0 + 32, top + 28 + i * lh, ln, fnt, ink, tr)


def title(img, text, y, max_lines, start, color=None, center=False):
    d = ImageDraw.Draw(img)
    fnt, size, tr, lines = B.fit_wrap(d, text.upper(), B.DISPLAY_FONT, W - 2 * M, max_lines, start, -0.015, floor=56)
    lh = int(size * 1.05)
    for i, ln in enumerate(lines):
        B.draw_text(d, W // 2 if center else M, y + i * lh, ln, fnt, color or col("deep"), tr, "center" if center else "left")
    return y + lh * len(lines)


def rows(img, items, y, numbered):
    """Lines under a title: gold numbered discs for steps, gold ticks for facts."""
    d = ImageDraw.Draw(img)
    f = B.text(40, True)
    for i, t in enumerate(items):
        lines = B.wrap(d, t, f, W - 2 * M - 90)
        cy = y + 24
        if numbered:
            d.ellipse([M, cy - 26, M + 52, cy + 26], fill=col("gold"))
            B.draw_text(d, M + 26, cy - 22, str(i + 1), B.text(34, True), col("ink"), 0, "center")
        else:
            d.line([(M + 6, cy), (M + 20, cy + 16), (M + 46, cy - 16)], fill=col("gold"), width=8)
        for k, ln in enumerate(lines):
            d.text((M + 80, y + k * 50), ln, font=f, fill=col("ink"))
        y += 50 * len(lines) + 30
    return y


def slide(s, n, total):
    kind = s["kind"]
    if kind == "end":
        img = Image.new("RGBA", (W, H), B.rgba(col("deep"), 255))
        d = ImageDraw.Draw(img)
        for k, yy in enumerate((1010, 1050, 1090)):        # three soft wave lines, the mascot's own
            pts = [(x, yy + 14 * np.sin(x / 90 + k)) for x in range(0, W + 10, 10)]
            d.line(pts, fill=col(("teal", "sea", "sky2")[k]), width=6)
        header(img, n, total, dark=True, mark=False)
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))     # a pale disc, so the mascot's deep wave reads on deep
        ImageDraw.Draw(glow).ellipse([W // 2 - 230, 120, W // 2 + 230, 580], fill=B.rgba(col("sky"), 255))
        img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(6)))
        img.alpha_composite(mascot(440, "talk"), ((W - 440) // 2, 130))
        y = title(img, s["title"], 620, 2, 110, col("on_dark"), center=True)
        price = f"${s['price']} on eBay"
        f = B.display(84)
        tw = d.textlength(price, font=f)
        d.rounded_rectangle([(W - tw) / 2 - 44, y + 30, (W + tw) / 2 + 44, y + 150], 60, fill=col("gold"))
        B.draw_text(d, W // 2, y + 40, price, f, col("ink"), 0, "center")
        f2 = B.text(40, True)
        B.draw_text(d, W // 2, y + 190, s["say"], f2, col("on_dark"), 0, "center")
        B.draw_text(d, W // 2, H - 110, "wavebreak8", B.display(56), col("sky2"), 56 * -0.02, "center")
        return img
    img = background()
    header(img, n, total)
    if kind == "cover":
        card(img, s["photo"], s["crop"], (M, 120, W - M, 790), s.get("fit", "cover"))
        title(img, s["title"], 818, 2, 108)
        img.alpha_composite(mascot(300), (0, H - 312))
        bubble(img, s["say"], (310, H - 236, W - M, H - 76))
        return img
    if kind == "statement":                  # a problem or a promise in words alone, on the brand's deep
        img = Image.new("RGBA", (W, H), B.rgba(col("deep"), 255))
        header(img, n, total, dark=True)
        y = title(img, s["title"], 380, 3, 150, col("on_dark"))
        d = ImageDraw.Draw(img)
        d.line([(M, y + 50), (M + 160, y + 50)], fill=col("gold"), width=10)
        f = B.text(44, True)
        y += 100
        for t in s.get("lines", []):
            for ln in B.wrap(d, t, f, W - 2 * M):
                d.text((M, y), ln, font=f, fill=col("on_dark"))
                y += 58
            y += 22
        B.draw_text(d, W - M - 70, H - 78, "swipe", B.text(30, True), col("sky2"), 0.3, "right")
        for i in range(3):
            x = W - M - 52 + i * 18
            d.line([(x, H - 74), (x + 12, H - 62), (x, H - 50)], fill=col("sky2"), width=5)
        return img
    card(img, s["photo"], s["crop"], (M, 120, W - M, 770), s.get("fit", "cover"))
    y = title(img, s["title"], 800, 2, 92)
    rows(img, s.get("steps") or s.get("lines", []), y + 26, bool(s.get("steps")))
    swipe(img)
    return img


# ------------------------------------------------------------------------ design styles under test
# The owner asked for designs that look higher quality and carry what the brand stands for (2026-10-25).
# A job's "style" picks one; none means the classic look above. The same slide fields drive all three,
# so a style changes the look and never the words or the photos. Fonts: brand/fonts (OFL licences there).
PAPER = (246, 243, 238)                       # warm paper, the studio style's ground
HAIR = (214, 209, 200)
serif = lambda n: B.load("DMSerifDisplay-Regular.ttf", n)
sans = lambda n, w="Regular": B.load(f"Inter-{w}.otf", n)
sans_d = lambda n, w="Bold": B.load(f"InterDisplay-{w}.otf", n)


def photo_fill(img, photo, crop, box, fit="cover", bg=None):
    """The listing photo cropped to `crop`, filling box edge to edge (no card, no shadow)."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    src = Image.open(HERE / photo).convert("RGB")
    sw, sh = src.size
    src = src.crop((int(crop[0] * sw), int(crop[1] * sh), int(crop[2] * sw), int(crop[3] * sh)))
    scale = (max if fit == "cover" else min)(w / src.width, h / src.height)
    src = src.resize((round(src.width * scale), round(src.height * scale)), Image.LANCZOS)
    if fit == "cover":
        src = src.crop(((src.width - w) // 2, (src.height - h) // 2, (src.width - w) // 2 + w, (src.height - h) // 2 + h))
    else:
        base = Image.new("RGB", (w, h), bg or (255, 255, 255))
        base.paste(src, ((w - src.width) // 2, (h - src.height) // 2))
        src = base
    img.paste(src, (x0, y0))


def lines_at(d, text, fnt, x, y, max_w, lh, fill, max_lines=None):
    for ln in B.wrap(d, text, fnt, max_w, max_lines=max_lines):
        d.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def studio(s, n, total):
    """Calm and premium: warm paper, the photo edge to edge, a serif headline in sentence case,
    small spaced capitals for labels, hairlines instead of boxes, gold only as a short rule."""
    kind = s["kind"]
    dark = kind == "statement"
    img = Image.new("RGBA", (W, H), B.rgba(col("deep"), 255) if dark else PAPER + (255,))
    d = ImageDraw.Draw(img)
    ink, soft = (col("on_dark"), col("sky")) if dark else (col("deep"), col("ink_soft"))

    def foot():
        d.line([(M, H - 104), (W - M, H - 104)], fill=col("sea") if dark else HAIR, width=2)
        B.draw_text(d, M, H - 78, "WAVEBREAK8", sans(24, "SemiBold"), ink, 0.25)
        B.draw_text(d, W - M, H - 78, f"{n:02d} / {total:02d}", sans(24, "SemiBold"), ink, 0.1, "right")

    if kind == "end":
        img.alpha_composite(mascot(400, "talk"), ((W - 400) // 2, 120))
        y = 560
        for ln in B.wrap(d, s["title"], serif(124), W - 2 * M):
            B.draw_text(d, W // 2, y, ln, serif(124), col("deep"), 0, "center")
            y += 136
        d.line([(W // 2 - 60, y + 30), (W // 2 + 60, y + 30)], fill=col("gold"), width=6)
        B.draw_text(d, W // 2, y + 70, f"${s['price']} on eBay", serif(96), col("deep"), 0, "center")
        B.draw_text(d, W // 2, y + 210, s["say"].upper(), sans(32, "SemiBold"), col("sea"), 0.2, "center")
        foot()
        return img
    if kind == "statement":
        y = 330
        for ln in B.wrap(d, s["title"], serif(112), W - 2 * M, max_lines=4):
            d.text((M, y), ln, font=serif(112), fill=ink)
            y += 124
        d.line([(M, y + 36), (M + 120, y + 36)], fill=col("gold"), width=6)
        y += 90
        for t in s.get("lines", []):
            y = lines_at(d, t, sans(46), M, y, W - 2 * M, 62, soft) + 18
        foot()
        return img
    top = 800 if kind == "cover" else 740
    photo_fill(img, s["photo"], s["crop"], (0, 0, W, top), s.get("fit", "cover"), PAPER)
    y = top + 44
    if kind == "cover":
        B.draw_text(d, M, y - 6, (s.get("kicker") or "everyday fixes").upper(), sans(28, "SemiBold"), col("sea"), 0.25)
        y += 46
        for ln in B.wrap(d, s["title"], serif(76), W - 2 * M, max_lines=2):
            d.text((M, y), ln, font=serif(76), fill=ink)
            y += 84
        img.alpha_composite(mascot(120), (M - 16, y + 4))
        lines_at(d, s["say"], sans(34), M + 116, y + 40, W - 2 * M - 120, 44, soft, 2)
        foot()
        return img
    for ln in B.wrap(d, s["title"], serif(72), W - 2 * M, max_lines=1):
        d.text((M, y), ln, font=serif(72), fill=ink)
    y += 108
    items, numbered = (s.get("steps"), True) if s.get("steps") else (s.get("lines", []), False)
    for i, t in enumerate(items):
        d.line([(M, y - 14), (W - M, y - 14)], fill=HAIR, width=2)
        label = f"{i + 1:02d}" if numbered else "·"
        B.draw_text(d, M, y, label, sans(38, "SemiBold"), col("sea"), 0.05)
        y = lines_at(d, t, sans(40), M + 84, y, W - 2 * M - 84, 52, col("ink")) + 26
    foot()
    return img


def label(s, n, total):
    """Honest and fact-forward, like a well-made product label: white, a deep strip with the
    wordmark, a framed photo, a bold sans headline, and the facts in a ruled table."""
    kind = s["kind"]
    img = Image.new("RGBA", (W, H), B.rgba(col("deep") if kind == "end" else col("surface"), 255))
    d = ImageDraw.Draw(img)
    if kind != "end":
        d.rectangle([0, 0, W, 96], fill=col("deep"))
        B.draw_text(d, M, 30, "wavebreak8", sans_d(38, "Bold"), col("on_dark"), -0.01)
        B.draw_text(d, W - M, 36, f"{n} of {total}", sans(28, "SemiBold"), col("sky2"), 0.05, "right")
    if kind == "end":
        img.alpha_composite(mascot(340, "talk"), ((W - 340) // 2, 150))
        B.draw_text(d, W // 2, 540, s["title"], sans_d(110, "Black"), col("on_dark"), -0.02, "center")
        f = sans_d(76, "Bold")
        price = f"${s['price']} on eBay"
        tw = d.textlength(price, font=f)
        d.rounded_rectangle([(W - tw) / 2 - 40, 700, (W + tw) / 2 + 40, 810], 18, fill=col("gold"))
        B.draw_text(d, W // 2, 712, price, f, col("ink"), 0, "center")
        B.draw_text(d, W // 2, 860, s["say"], sans(38, "SemiBold"), col("on_dark"), 0, "center")
        B.draw_text(d, W // 2, H - 120, "wavebreak8", sans_d(52, "Bold"), col("sky2"), -0.01, "center")
        return img
    if kind == "statement":
        d.rectangle([0, 96, W, H], fill=col("sky"))
        y = 330
        for ln in B.wrap(d, s["title"], sans_d(104, "Black"), W - 2 * M, max_lines=4):
            d.text((M, y), ln, font=sans_d(104, "Black"), fill=col("deep"))
            y += 112
        d.rectangle([M, y + 30, M + 140, y + 40], fill=col("gold"))
        y += 90
        for t in s.get("lines", []):
            y = lines_at(d, t, sans(42, "SemiBold"), M, y, W - 2 * M, 58, col("deep")) + 16
        return img
    frame = (M, 140, W - M, 830 if kind == "cover" else 740)
    d.rectangle(frame, fill=col("surface_alt"))
    photo_fill(img, s["photo"], s["crop"], (frame[0] + 2, frame[1] + 2, frame[2] - 1, frame[3] - 1),
               s.get("fit", "cover"), B.rgb(col("surface_alt")))
    d.rectangle(frame, outline=col("deep"), width=3)
    y = frame[3] + 40
    for ln in B.wrap(d, s["title"], sans_d(80 if kind == "cover" else 70, "Bold"), W - 2 * M, max_lines=2):
        d.text((M, y), ln, font=sans_d(80 if kind == "cover" else 70, "Bold"), fill=col("deep"))
        y += 90 if kind == "cover" else 80
    if kind == "cover":
        img.alpha_composite(mascot(170), (M - 22, y + 10))
        lines_at(d, s["say"], sans(38, "SemiBold"), M + 160, y + 62, W - 2 * M - 170, 48, col("sea"), 2)
        return img
    y += 18
    items, numbered = (s.get("steps"), True) if s.get("steps") else (s.get("lines", []), False)
    d.rectangle([M, y, W - M, y + 6], fill=col("deep"))
    y += 26
    for i, t in enumerate(items):
        tag = f"Step {i + 1}" if numbered else "✓"
        B.draw_text(d, M, y, tag, sans(36, "SemiBold"), col("sea"), 0.02)
        y = lines_at(d, t, sans(40), M + (170 if numbered else 64), y, W - 2 * M - 180, 52, col("ink")) + 16
        d.line([(M, y), (W - M, y)], fill=HAIR, width=2)
        y += 16
    return img


STYLES = {"studio": studio, "label": label}


def render(name):
    j = job(name)
    out = OUT / name
    out.mkdir(parents=True, exist_ok=True)
    total = len(j["slides"])
    draw = STYLES.get(j.get("style"), slide)
    thumbs = []
    for i, s in enumerate(j["slides"], 1):
        im = draw(s, i, total).convert("RGB")
        im.save(out / f"{i}.jpg", quality=88, optimize=True)
        thumbs.append(im.resize((W // 3, H // 3)))
    sheet = Image.new("RGB", (len(thumbs) * (W // 3 + 12), H // 3), (255, 255, 255))
    for i, t in enumerate(thumbs):
        sheet.paste(t, (i * (W // 3 + 12), 0))
    sheet.save(JOBS / f"{name}_sheet.jpg", quality=80)
    print(f"rendered {total} slides to {out.relative_to(HERE)}; contact sheet {(JOBS / (name + '_sheet.jpg')).relative_to(HERE)}")


def deploy():
    """Publish the whole cloudflare/pages folder (docs/ebay-api.md: every deployment replaces the
    site, so the brand page, the privacy page and every slide must be in it), then check each slide
    on file answers as a JPEG."""
    import shutil

    import requests
    from dotenv import load_dotenv
    # wrangler needs the site's key in the environment. The Windows box keeps it in .env; real env vars (cloud)
    # win. Without this a deploy from that box stopped at once with "auth missing api token" (2026-11-15).
    load_dotenv(HERE / ".env")
    # On Windows npx is npx.cmd, which subprocess only finds by its full path (2026-11-14: a deploy from
    # the owner's computer died with FileNotFoundError before wrangler ran).
    subprocess.run([shutil.which("npx") or "npx", "--yes", "wrangler", "pages", "deploy", "public", "--project-name", "wavebreak8",
                    "--branch", "main", "--commit-dirty=true"], cwd=SITE, check=True)
    import time
    todo = [u for jf in sorted(JOBS.glob("*.json")) for u in urls(jf.stem)]
    for _ in range(12):                      # a new deployment takes a few seconds to reach the main address
        bad = []
        for u in todo:
            r = requests.get(u, timeout=30)
            if r.status_code != 200 or r.headers.get("content-type") != "image/jpeg":
                bad.append(f"{u} {r.status_code} {r.headers.get('content-type')}")
        if not bad:
            break
        time.sleep(10)
    print("every slide answers" if not bad else "NOT SERVED:\n  " + "\n  ".join(bad))
    return 1 if bad else 0


def main():
    a = sys.argv[1:]
    if a[:1] == ["render"]:
        render(a[1])
    elif a[:1] == ["urls"]:
        print("\n".join(urls(a[1])))
    elif a[:1] == ["deploy"]:
        return deploy()
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
