"""Wordmark round 1: 24 treatments of "Up Again" built from the owner's reference picks.

Picks (2026-12-13): Wild One (clean, wide, airy), Native Pet (soft heavy serif, tight lowercase),
Bark (ultra heavy), handwriting. Local fonts only; row 4 uses Windows system fonts for tone.
Run: python -I brand/upagain/logo/make_words.py   Writes words/sheet.png
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "words"
K = "#111"
DM = "'DM Serif Display', serif"
INTER = "Inter, sans-serif"
IDB = "'Inter Display', Inter, sans-serif"
ARCH = "'Archivo Black', sans-serif"
ANTON = "Anton, sans-serif"
BARLOW = "'Barlow Condensed', sans-serif"


def T(s, size=60, fam=DM, sp=0, w="", x=0, y=0, stroke=0, italic=False, extra=""):
    st = f' stroke="{K}" stroke-width="{stroke}" stroke-linejoin="round"' if stroke else ""
    wt = f' font-weight="{w}"' if w else ""
    it = ' font-style="italic"' if italic else ""
    return (f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" letter-spacing="{sp}" '
            f'fill="{K}"{wt}{it}{st} {extra}>{s}</text>')


def raised(a, b, size, fam, sp=0, w="", lift=10, stroke=0):
    st = f' stroke="{K}" stroke-width="{stroke}" stroke-linejoin="round"' if stroke else ""
    wt = f' font-weight="{w}"' if w else ""
    return (f'<text x="0" y="0" font-family="{fam}" font-size="{size}" letter-spacing="{sp}" fill="{K}"{wt}{st}>'
            f'<tspan dy="{-lift}">{a}</tspan><tspan dy="{lift}" xml:space="preserve"> {b}</tspan></text>')


def step_line(w=150, y=14):
    d = f"M0 {y}H{w*0.35}V{y-6}H{w*0.7}V{y-12}H{w}"
    return f'<path d="{d}" fill="none" stroke="{K}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'


TILES = [
    # Row 1: Wild One, clean and airy
    T("Up Again", 60, INTER, 1, 600),
    T("Up Again", 60, INTER, 6, 400),
    T("up again", 60, INTER, -1, 600),
    T("UP AGAIN", 40, INTER, 10, 600),
    raised("Up", "Again", 60, INTER, 1, 600, lift=9),
    T("up again", 60, IDB, -3, 700),
    # Row 2: Native Pet, soft heavy serif, tight
    T("up again", 60, DM, -3),
    T("up again", 60, DM, -3, stroke=2.2),
    T("Up Again", 60, DM, -3, stroke=2.2),
    T("up", 70, DM, -3, stroke=2.2) + T("again", 70, DM, -3, stroke=2.2, y=62),
    raised("up", "again", 60, DM, -3, lift=9, stroke=1.6),
    T("up again.", 60, DM, -3, stroke=1.6),
    # Row 3: Bark, ultra heavy
    T("UP AGAIN", 60, ARCH, -2),
    T("up again", 60, ARCH, -3),
    T("Up Again", 60, ARCH, -3, stroke=2),
    T("UP AGAIN", 60, ANTON, 0),
    T("UP AGAIN", 70, BARLOW, 0, 800),
    T("UP", 60, ARCH, -2) + T("AGAIN", 60, ARCH, -2, y=54),
    # Row 4: handwriting (system fonts, tone only)
    T("Up Again", 60, "'Ink Free', cursive"),
    T("up again", 60, "'Segoe Print', cursive"),
    T("up again", 60, "'Ink Free', cursive") + f'<g transform="translate(10 14)">{step_line(180, 10)}</g>',
    T("Up Again", 60, "'Segoe Script', cursive"),
    T("Up Again", 60, "'Ink Free', cursive", stroke=1.2),
    T("up", 80, DM, -2, stroke=2) + T("AGAIN", 30, INTER, 8, 600, x=88, y=0),
]
assert len(TILES) == 24

FONTS = """
@font-face{font-family:'DM Serif Display';src:url('../../../fonts/DMSerifDisplay-Regular.ttf')}
@font-face{font-family:'Archivo Black';src:url('../../../fonts/ArchivoBlack-Regular.ttf')}
@font-face{font-family:'Barlow Condensed';font-weight:800;src:url('../../../fonts/BarlowCondensed-ExtraBold.ttf')}
@font-face{font-family:Anton;src:url('../../../fonts/Anton-Regular.ttf')}
@font-face{font-family:Inter;font-weight:400;src:url('../../../fonts/Inter-Regular.otf')}
@font-face{font-family:Inter;font-weight:600;src:url('../../../fonts/Inter-SemiBold.otf')}
@font-face{font-family:'Inter Display';font-weight:700;src:url('../../../fonts/InterDisplay-Bold.otf')}
"""

FIT = """
document.fonts.ready.then(()=>{document.querySelectorAll('g.fit').forEach(g=>{
 const b=g.getBBox(); const s=Math.min(170/b.width,100/b.height);
 g.setAttribute('transform','translate('+(150-s*(b.x+b.width/2))+' '+(95-s*(b.y+b.height/2))+') scale('+s+')');});
 document.body.dataset.ready=1;});
"""


def main():
    OUT.mkdir(exist_ok=True)
    cells = ""
    for i, inner in enumerate(TILES, 1):
        cells += (f'<div class="c"><span>{i}</span><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 190">'
                  f'<g class="fit">{inner}</g></svg></div>')
    heads = ["Row 1: Wild One, clean and airy", "Row 2: Native Pet, soft heavy serif",
             "Row 3: Bark, ultra heavy", "Row 4: handwriting (system fonts, tone only)"]
    body = ""
    for r in range(4):
        body += f'<h2>{heads[r]}</h2><div class="g">{cells.split("</div>")[0] if False else ""}</div>'
    # build rows by slicing tile cells
    cell_list = [c + "</div>" for c in cells.split("</div>") if c.strip()]
    body = ""
    for r in range(4):
        body += f'<h2>{heads[r]}</h2><div class="g">{"".join(cell_list[r*6:(r+1)*6])}</div>'
    html = (f"<!doctype html><meta charset=utf-8><style>{FONTS}"
            "body{margin:0;padding:22px;background:#f4f4f4;font-family:Arial,sans-serif;width:1500px}"
            "h2{font-size:15px;margin:14px 0 6px}"
            ".g{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}"
            ".c{position:relative;background:#fff;border:1px solid #ddd}"
            ".c span{position:absolute;left:6px;top:4px;font-size:13px;font-weight:700;color:#c00}"
            ".c svg{width:100%;display:block}</style>" + body + f"<script>{FIT}</script>")
    sheet = OUT / "sheet.html"
    sheet.write_text(html, encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1544, "height": 900})
        pg.goto(sheet.as_uri())
        pg.wait_for_selector("body[data-ready='1']")
        pg.wait_for_timeout(400)
        pg.screenshot(path=str(OUT / "sheet.png"), full_page=True)
        b.close()
    print("wrote", OUT / "sheet.png")


if __name__ == "__main__":
    main()
