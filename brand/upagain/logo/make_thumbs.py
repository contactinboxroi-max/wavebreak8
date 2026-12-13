"""Round 1 logo thumbnails for Up Again: 36 black and white ideas on one contact sheet.

Run: python brand/upagain/logo/make_thumbs.py
Writes thumbs/NN.svg, thumbs/sheet.html and thumbs/sheet.png next to this file.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "thumbs"
K = "#111"
SERIF = "'DM Serif Display', serif"
SANS = "Inter, sans-serif"


def stroke(d, w=14, extra=""):
    return (f'<path d="{d}" fill="none" stroke="{K}" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round" {extra}/>')


def solid(d, w=10):
    return (f'<path d="{d}" fill="{K}" stroke="{K}" stroke-width="{w}" '
            f'stroke-linejoin="round"/>')


def text(s, x, y, size, family=SERIF, anchor="middle", fill=K, spacing=0, weight=""):
    w = f' font-weight="{weight}"' if weight else ""
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
            f'text-anchor="{anchor}" fill="{fill}" letter-spacing="{spacing}"{w}>{s}</text>')


def place(inner, x, y, s):
    return f'<g transform="translate({x} {y}) scale({s})">{inner}</g>'


# ---- symbols (200 x 200 box) ----
S1 = stroke("M35 150H78V115H118V80H160", 16)
S2 = f'<circle cx="100" cy="100" r="82" fill="none" stroke="{K}" stroke-width="6"/>' + stroke("M58 135H88V110H118V85H146", 12)
S3 = stroke("M55 45V120A45 45 0 0 0 145 120V85", 16)
S4 = stroke("M50 40V115A50 50 0 0 0 150 115V40", 12) + stroke("M75 138H100V114H125", 10)
S5 = (f'<path d="M45 160V95A55 55 0 0 1 155 95V160Z" fill="{K}"/>'
      '<path d="M65 160V140H92V118H119V96H146V160Z" fill="#fff"/>')
S6 = (solid("M35 165V145H75V122H115V100H165V165Z", 8)
      + f'<path d="M118 92A22 22 0 0 1 162 92Z" fill="{K}"/>')
S7 = (f'<rect x="75" y="95" width="100" height="40" rx="14" fill="none" stroke="{K}" stroke-width="10"/>'
      + stroke("M25 165H50V147H72", 10))
S8 = solid("M30 165V140H70V115H110V90H150V165Z", 14)
S9 = (f'<rect x="35" y="35" width="130" height="130" rx="34" fill="{K}"/>'
      '<path d="M65 135H95V112H122V89H145" fill="none" stroke="#fff" stroke-width="12" '
      'stroke-linecap="round" stroke-linejoin="round"/>')
S10 = (f'<circle cx="100" cy="100" r="80" fill="{K}"/>'
       '<path d="M62 132H90V110H118V88H142" fill="none" stroke="#fff" stroke-width="12" '
       'stroke-linecap="round" stroke-linejoin="round"/>')
S11 = solid("M30 165V140H55V115H80V90H100L170 165Z", 6)
S12 = "".join(
    f'<rect x="{x}" y="{y}" width="{w}" height="28" rx="14" fill="{K}"/>'
    for x, y, w in [(30, 140, 140), (50, 108, 100), (70, 76, 60), (88, 44, 24)]
)

symbols = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12]


# ---- wordmarks ----
def ascending():
    letters = list("Up Again")
    spans = "".join(
        f'<tspan dy="{0 if i == 0 else -4}" xml:space="preserve">{c}</tspan>'
        for i, c in enumerate(letters)
    )
    return (f'<text x="24" y="130" font-family="{SERIF}" font-size="42" fill="{K}">{spans}</text>')


W = [
    text("Up Again", 100, 108, 44),
    text("Up", 30, 95, 48, anchor="start") + text("Again", 62, 150, 48, anchor="start"),
    text("Up Again", 100, 98, 42) + stroke("M40 135H80V127H120V119H160", 4),
    text("up again", 100, 108, 44),
    text("UP AGAIN", 100, 108, 22, SANS, spacing=7, weight=600),
    text("UP", 100, 95, 46, "'Archivo Black', sans-serif") + text("AGAIN", 100, 145, 46, "'Archivo Black', sans-serif"),
    ascending(),
    text("UP AGAIN", 100, 118, 46, "'Barlow Condensed', sans-serif", spacing=2, weight=800),
    text("UP AGAIN", 100, 120, 38, "Anton, sans-serif", spacing=2),
    text("Up Again", 164, 108, 40, anchor="end") + f'<rect x="168" y="99" width="9" height="9" fill="{K}"/>',
    text("Up Again", 100, 108, 38)
    + f'<line x1="30" y1="68" x2="170" y2="68" stroke="{K}" stroke-width="2"/>'
    + f'<line x1="30" y1="132" x2="170" y2="132" stroke="{K}" stroke-width="2"/>',
    text("UA", 100, 135, 100, spacing=-6),
]

# ---- lockups, seals ----
L = [
    (f'<circle cx="100" cy="100" r="92" fill="none" stroke="{K}" stroke-width="4"/>'
     '<path id="ring1" d="M100 100m-68 0a68 68 0 1 1 136 0a68 68 0 1 1 -136 0" fill="none"/>'
     f'<text font-family="{SANS}" font-size="13" font-weight="600" fill="{K}" letter-spacing="3">'
     '<textPath href="#ring1" textLength="420" lengthAdjust="spacing">UP AGAIN  GENTLE STEPS  UP AGAIN  GENTLE STEPS  </textPath></text>'
     + text("UA", 100, 118, 52)),
    (f'<rect x="30" y="45" width="140" height="110" rx="22" fill="none" stroke="{K}" stroke-width="6"/>'
     + text("UA", 100, 108, 62) + text("GENTLE STEPS", 100, 136, 10, SANS, spacing=3, weight=600)),
    place(S8, 40, 4, 0.6) + text("Up Again", 100, 172, 36),
    place(S1, 8, 70, 0.3) + text("Up Again", 72, 112, 30, anchor="start"),
    place(S5, 40, 0, 0.6) + text("Up Again", 100, 160, 34),
    (f'<ellipse cx="100" cy="100" rx="90" ry="60" fill="none" stroke="{K}" stroke-width="5"/>'
     f'<ellipse cx="100" cy="100" rx="82" ry="52" fill="none" stroke="{K}" stroke-width="1.5"/>'
     + text("Up Again", 100, 104, 34) + text("GENTLE STEPS", 100, 126, 8.5, SANS, spacing=3, weight=600)),
    place(S6, 40, 4, 0.6) + text("Up Again", 100, 172, 36),
    place(S12, 6, 66, 0.38) + text("Up Again", 82, 112, 30, anchor="start"),
    place(S3, 8, 66, 0.34) + text("Up Again", 72, 112, 30, anchor="start"),
    (f'<rect x="22" y="70" width="156" height="60" rx="30" fill="none" stroke="{K}" stroke-width="4"/>'
     + text("Up Again", 100, 109, 32)),
    (f'<circle cx="100" cy="100" r="88" fill="{K}"/>'
     + text("UA", 100, 125, 70, fill="#fff")
     + '<path d="M72 148H100V140H128" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'),
    text("Up Again", 100, 100, 44) + text("GENTLE STEPS FOR SMALL DOGS", 100, 128, 8, SANS, spacing=1.6, weight=600),
]

items = symbols + W + L
assert len(items) == 36, len(items)

FONTS = """
@font-face{font-family:'DM Serif Display';src:url('../../../fonts/DMSerifDisplay-Regular.ttf')}
@font-face{font-family:'Archivo Black';src:url('../../../fonts/ArchivoBlack-Regular.ttf')}
@font-face{font-family:'Barlow Condensed';font-weight:800;src:url('../../../fonts/BarlowCondensed-ExtraBold.ttf')}
@font-face{font-family:Anton;src:url('../../../fonts/Anton-Regular.ttf')}
@font-face{font-family:Inter;font-weight:600;src:url('../../../fonts/Inter-SemiBold.otf')}
@font-face{font-family:Inter;font-weight:400;src:url('../../../fonts/Inter-Regular.otf')}
"""


def svg(inner, bg=True):
    back = '<rect width="200" height="200" fill="#fff"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">{back}{inner}</svg>'


def main():
    OUT.mkdir(exist_ok=True)
    cells = []
    for i, inner in enumerate(items, 1):
        (OUT / f"{i:02d}.svg").write_text(svg(inner), encoding="utf-8")
        cells.append(f'<div class="c"><span>{i}</span>{svg(inner)}</div>')
    heads = {0: "Symbols", 12: "Wordmarks", 24: "Lockups and seals"}
    body = ""
    for start in (0, 12, 24):
        body += f'<h2>{heads[start]}</h2><div class="g">{"".join(cells[start:start + 12])}</div>'
    html = (f"<!doctype html><meta charset=utf-8><style>{FONTS}"
            "body{margin:0;padding:24px;background:#f4f4f4;font-family:Inter,sans-serif;width:1500px}"
            "h2{font-size:16px;margin:18px 0 8px}"
            ".g{display:grid;grid-template-columns:repeat(6,1fr);gap:12px}"
            ".c{position:relative;background:#fff;border:1px solid #ddd}"
            ".c span{position:absolute;left:6px;top:4px;font-size:13px;font-weight:600;color:#c00}"
            ".c svg{width:100%;display:block}</style>" + body)
    sheet = OUT / "sheet.html"
    sheet.write_text(html, encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1548, "height": 900})
        pg.goto(sheet.as_uri())
        pg.wait_for_timeout(800)
        pg.screenshot(path=str(OUT / "sheet.png"), full_page=True)
        b.close()
    print("wrote", OUT / "sheet.png")


if __name__ == "__main__":
    main()
