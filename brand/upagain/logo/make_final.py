"""Final Up Again logo files from the chosen mark (U 6 with a sleeping amber dog and an amber top step).

Input: restart/u8_big.jpg (Gemini single-logo redraw). Output: final/ (SVG, PNG, ICO) and final/stress.png.
Run: python -I brand/upagain/logo/make_final.py
"""
import sys
from pathlib import Path

import numpy as np
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from PIL import Image
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_trace import trace_layer  # noqa: E402

OUT = HERE / "final"
NAVY, CREAM, AMBER = "#2F3A4D", "#F6F3EC", "#D9A05B"
FONT = HERE.parent.parent / "fonts" / "InterDisplay-Bold.otf"


def masks():
    im = Image.open(HERE / "restart" / "u8_big.jpg").convert("RGB")
    w, h = im.size
    side = min(w, h)
    im = im.crop(((w - side) // 2, 0, (w - side) // 2 + side, side)).resize((1200, 1200), Image.LANCZOS)
    a = np.asarray(im).astype(int)
    pal = np.array([(47, 58, 77), (217, 160, 91), (246, 243, 236)])
    idx = np.argmin(((a[:, :, None, :] - pal[None, None]) ** 2).sum(-1), axis=2)
    navy = ndi.binary_opening(idx == 0, iterations=1)
    amber = ndi.binary_opening(idx == 1, iterations=1)
    lab, n = ndi.label(amber)
    cy = ndi.center_of_mass(amber, lab, range(1, n + 1))
    sizes = ndi.sum(amber, lab, range(1, n + 1))
    comps = [i + 1 for i in range(n) if sizes[i] > 400]
    step = min(comps, key=lambda i: cy[i - 1][0])
    return navy, amber, lab == step, amber & ~(lab == step)


def rect(mask, m):
    """Filled bounding box of a mask, grown by m pixels."""
    ys, xs = np.where(mask)
    r = np.zeros_like(mask)
    r[ys.min() - m: ys.max() + m, xs.min() - m: xs.max() + m] = True
    return r


def build():
    navy, amber, step, dog = masks()
    ys, xs = np.where(navy | amber)
    pad = 10
    vb = (xs.min() - pad, ys.min() - pad, xs.max() - xs.min() + 2 * pad, ys.max() - ys.min() + 2 * pad)
    grow = lambda m: ndi.binary_dilation(m, iterations=3)
    paths = {
        "navy": trace_layer(navy, 40),
        "amber": trace_layer(grow(amber), 40),
        "step": trace_layer(grow(step), 40),
        "navy_nodog": trace_layer(navy | rect(dog, 14), 40),
    }
    return vb, paths


def svg(vb, body, bg=None):
    x, y, w, h = vb
    rect = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}">{rect}{body}</svg>'


def p(d, fill):
    return f'<path d="{d}" fill="{fill}" fill-rule="evenodd"/>'


def word_paths(text, size):
    f = TTFont(str(FONT))
    gs, cmap, upm = f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm
    x, out = 0.0, ""
    for ch in text:
        g = gs[cmap[ord(ch)]]
        pen = SVGPathPen(gs)
        g.draw(pen)
        out += f'<path transform="translate({x:.1f} 0) scale(1 -1)" d="{pen.getCommands()}"/>'
        x += g.width
    return out, x, upm


def lockup(vb, body_fn, fg, bg=None):
    """Mark on the left, outlined 'Up Again' on the right. Coordinates in the mark's 1200 space."""
    mx, my, mw, mh = vb
    wp, wx, upm = word_paths("Up Again", 1)
    s = mh * 0.46 / (upm * 0.72)  # cap height about 0.72 em
    gap = mw * 0.14
    width = mw + gap + wx * s
    body = body_fn() + f'<g transform="translate({mx + mw + gap} {my + mh * 0.66}) scale({s:.4f})" fill="{fg}">{wp}</g>'
    return svg((mx, my, width, mh), body, bg)


def main():
    OUT.mkdir(exist_ok=True)
    vb, d = build()
    colour = lambda: p(d["amber"], AMBER) + p(d["navy"], NAVY)
    rev = lambda: p(d["amber"], AMBER) + p(d["navy"], CREAM)
    mono = lambda: p(d["navy"], NAVY)
    fav = lambda: p(d["step"], AMBER) + p(d["navy_nodog"], NAVY)
    files = {
        "up-again-mark.svg": svg(vb, colour()),
        "up-again-mark-on-cream.svg": svg(vb, colour(), CREAM),
        "up-again-mark-reversed.svg": svg(vb, rev(), NAVY),
        "up-again-mark-one-colour.svg": svg(vb, mono()),
        "up-again-favicon.svg": svg(vb, fav()),
        "up-again-lockup.svg": lockup(vb, colour, NAVY),
        "up-again-lockup-reversed.svg": lockup(vb, rev, CREAM, NAVY),
        "up-again-lockup-one-colour.svg": lockup(vb, mono, NAVY),
    }
    for k, v in files.items():
        (OUT / k).write_text(v, encoding="utf-8")

    from playwright.sync_api import sync_playwright
    def shot(page, svg_text, path, w, h, bg=None, omit=False):
        page.set_viewport_size({"width": w, "height": h})
        page.set_content(f'<body style="margin:0;background:{bg or "transparent"};display:flex;align-items:center;justify-content:center;width:{w}px;height:{h}px">'
                         f'<div style="width:{w}px;height:{h}px;display:flex;align-items:center;justify-content:center">{svg_text}</div>'
                         f'<style>svg{{max-width:100%;max-height:100%;width:100%;height:100%}}</style>')
        page.screenshot(path=str(path), omit_background=omit)

    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page()
        # avatar: mark centred on a square, generous margin so a circle crop never cuts it
        def avatar(inner_svg, bg, w):
            pg.set_viewport_size({"width": w, "height": w})
            pg.set_content(f'<body style="margin:0;background:{bg};width:{w}px;height:{w}px;display:flex;align-items:center;justify-content:center">'
                           f'<div style="width:{int(w*0.62)}px;height:{int(w*0.62)}px">{inner_svg}</div><style>svg{{width:100%;height:100%}}</style>')
        avatar(files["up-again-mark.svg"], CREAM, 1080); pg.screenshot(path=str(OUT / "avatar-1080-cream.png"))
        avatar(files["up-again-mark-reversed.svg"].replace(f'fill="{NAVY}"/>', 'fill="none"/>', 1), NAVY, 1080); pg.screenshot(path=str(OUT / "avatar-1080-navy.png"))
        shot(pg, files["up-again-mark.svg"], OUT / "mark-1024-transparent.png", 1024, 1024, omit=True)
        shot(pg, files["up-again-mark-on-cream.svg"], OUT / "mark-1024-on-cream.png", 1024, 1024)
        shot(pg, files["up-again-lockup.svg"], OUT / "lockup-2000x700-transparent.png", 2000, 700, omit=True)
        for n in (16, 32, 48, 180):
            shot(pg, files["up-again-favicon.svg"], OUT / f"favicon-{n}.png", n, n, bg=CREAM)
        ims = [Image.open(OUT / f"favicon-{n}.png").convert("RGBA") for n in (16, 32, 48)]
        ims[2].save(OUT / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])

        # stress sheet
        cover = (HERE.parent / "cover.jpg").as_uri()
        def row(label, svg_text, bg, sizes=(128, 64, 32, 16)):
            cells = "".join(f'<div style="width:{s}px;height:{s}px;flex:none">{svg_text}</div>' for s in sizes)
            return (f'<div style="display:flex;align-items:center;gap:22px;background:{bg};padding:14px 20px;margin-bottom:8px">'
                    f'<span style="width:150px;font:14px Arial;color:#888">{label}</span>{cells}</div>')
        rows = (row("colour on cream", files["up-again-mark-on-cream.svg"], CREAM)
                + row("colour, no bg on white", files["up-again-mark.svg"], "#fff")
                + row("reversed on navy", files["up-again-mark-reversed.svg"], NAVY)
                + row("one colour", files["up-again-mark-one-colour.svg"], "#fff")
                + row("favicon version", files["up-again-favicon.svg"], CREAM)
                + row("favicon on dark tab", files["up-again-favicon.svg"].replace('<svg ', '<svg style="background:#CFC8B8" ', 1), "#35363a")
                + f'<div style="height:140px;background:url({cover}) center/cover;display:flex;align-items:center;padding:20px;gap:24px;margin-bottom:8px">'
                  f'<div style="width:110px;height:110px;border-radius:50%;overflow:hidden;background:{CREAM};display:flex;align-items:center;justify-content:center">'
                  f'<div style="width:68px;height:68px">{files["up-again-mark.svg"]}</div></div>'
                  f'<div style="width:380px">{files["up-again-lockup-reversed.svg"]}</div></div>'
                + f'<div class="auto" style="background:{CREAM};padding:16px 20px;margin-bottom:8px"><div style="width:520px">{files["up-again-lockup.svg"]}</div></div>')
        pg.set_viewport_size({"width": 760, "height": 900})
        (OUT / "stress.html").write_text(f'<!doctype html><meta charset=utf-8><body style="margin:0;padding:14px;background:#ddd;width:732px">{rows}<style>svg{{width:100%;height:100%;display:block}}.auto svg{{height:auto}}</style>', encoding="utf-8")
        pg.goto((OUT / "stress.html").as_uri())
        pg.wait_for_timeout(400)
        pg.screenshot(path=str(OUT / "stress.png"), full_page=True)
        (OUT / "stress.html").unlink()
        b.close()
    print("wrote", len(files), "svg and pngs to", OUT)


if __name__ == "__main__":
    main()
