"""Custom lettering round: "up again" drawn letter by letter, with an idea inside the type.

Letters are strokes with round ends, so they read soft like foam and need no font. Navy and amber on cream.
Run: python -I brand/upagain/logo/make_custom.py   Writes custom/NN.svg and custom/sheet.png
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "custom"
NAVY, CREAM, AMBER = "#2F3A4D", "#F6F3EC", "#D9A05B"
XH, R = 56, 22  # x-height, bowl radius (letter width = 2R)
LW = 2 * R


def sp(d, col, w):
    return (f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def dot(cx, cy, r, col):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{col}"/>'


def glyph(ch, col, w, accent=None, dot_r=None):
    """Letter drawn at origin, baseline y=0. Returns (svg, ink width without stroke)."""
    c = f'<circle cx="{R}" cy="{-XH / 2}" r="{R}" fill="none" stroke="{col}" stroke-width="{w}"/>'
    if ch == "u":
        return sp(f"M0 {-XH}V{-R}A{R} {R} 0 0 0 {LW} {-R}M{LW} {-XH}V0", col, w), LW
    if ch == "p":
        return sp(f"M0 {-XH}V40", col, w) + c, LW
    if ch == "a":
        return c + sp(f"M{LW} {-XH}V0", col, w), LW
    if ch == "g":
        return c + sp(f"M{LW} {-XH}V8A24 24 0 0 1 20 32H10", col, w), LW
    if ch == "n":
        return sp(f"M0 {-XH}V0M0 {-XH + R + 2}A{R} {R} 0 0 1 {LW} {-XH + R + 2}V0", col, w), LW
    if ch == "i":
        return sp(f"M0 {-XH}V0", col, w) + dot(0, -XH - 28, dot_r or w * 0.62, accent or col), 0
    raise ValueError(ch)


def word(text, x, y, w, gap, col, accent, offs=None, dot_r=None, space=46, overlap_after=()):
    out, cx = "", x
    for k, ch in enumerate(text):
        if ch == " ":
            cx += space
            continue
        dy = (offs[k] if offs else 0)
        g, gw = glyph(ch, col, w, accent, dot_r)
        out += f'<g transform="translate({cx} {y + dy})">{g}</g>'
        cx += gw + w + gap
        if k in overlap_after:
            cx -= (w + gap)
    return out, cx


def tile(inner, bg=CREAM):
    return (bg, inner)


T = []
# 1 plain, soft
s, _ = word("up again", 0, 0, 16, 14, NAVY, AMBER)
T.append(tile(s))
# 2 climbing baseline
s, _ = word("up again", 0, 0, 16, 14, NAVY, AMBER, offs=[-3 * k for k in range(8)])
T.append(tile(s))
# 3 words on two raised blocks (stairs of type)
b1, _ = word("up", 12, 0, 16, 14, CREAM, AMBER)
b2, _ = word("again", 220, -26, 16, 14, CREAM, AMBER)
T.append(tile(
    f'<rect x="-18" y="-96" width="190" height="168" rx="30" fill="{NAVY}"/>' + b1
    + f'<rect x="196" y="-122" width="340" height="194" rx="30" fill="{NAVY}"/>' + b2))
# 4 u cradles the dot
s, _ = word("up again", 0, 0, 16, 14, NAVY, AMBER)
T.append(tile(s + dot(LW / 2, -22, 9, AMBER)))
# 5 hop: letters bounce upward
s, _ = word("up again", 0, 0, 16, 14, NAVY, AMBER, offs=[0, -10, 0, -12, -2, -14, -4, -16])
T.append(tile(s))
# 6 shared stem: u and p join
u, _ = glyph("u", NAVY, 16)
p, _ = glyph("p", NAVY, 16)
rest, _ = word("again", 110, 0, 16, 14, NAVY, AMBER)
T.append(tile(f'<g>{u}</g><g transform="translate({LW} 0)">{p}</g>' + rest))
# 7 heavy foam
s, _ = word("up again", 0, 0, 26, 6, NAVY, AMBER, space=40)
T.append(tile(s))
# 8 heavy up, light again
a, ax = word("up", 0, 0, 26, 10, NAVY, AMBER)
b, _ = word("again", ax + 20, 0, 9, 22, NAVY, AMBER, dot_r=8)
T.append(tile(a + b))
# 9 two lines climbing right
a, _ = word("up", 0, 78, 16, 14, NAVY, AMBER)
b, _ = word("again", 120, 0, 16, 14, NAVY, AMBER)
T.append(tile(a + b))
# 10 offset shadow
sh, _ = word("up again", 6, 6, 16, 14, AMBER, AMBER)
s, _ = word("up again", 0, 0, 16, 14, NAVY, NAVY)
T.append(tile(sh + s))
# 11 tight, touching
s, _ = word("up again", 0, 0, 20, -4, NAVY, AMBER, space=34)
T.append(tile(s))
# 12 reversed
s, _ = word("up again", 0, 0, 16, 14, CREAM, AMBER)
T.append((NAVY, s))
assert len(T) == 12

FIT = """
const fit=()=>{document.querySelectorAll('g.fit').forEach(g=>{
 const b=g.getBBox(); const s=Math.min(240/b.width,120/b.height);
 g.setAttribute('transform','translate('+(150-s*(b.x+b.width/2))+' '+(95-s*(b.y+b.height/2))+') scale('+s+')');});
 document.body.dataset.ready=1;};
fit();
"""


def main():
    OUT.mkdir(exist_ok=True)
    cells = ""
    for i, (bg, inner) in enumerate(T, 1):
        full = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 190"><rect width="300" height="190" fill="{bg}"/>'
                f'<g class="fit">{inner}</g></svg>')
        cells += f'<div class="c"><span>{i}</span>{full}</div>'
    html = ("<!doctype html><meta charset=utf-8><style>"
            "body{margin:0;padding:22px;background:#e9e9e9;font-family:Arial,sans-serif;width:1400px}"
            ".g{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}"
            ".c{position:relative;border:1px solid #ccc}"
            ".c span{position:absolute;left:8px;top:5px;font-size:14px;font-weight:700;color:#c00;z-index:2}"
            ".c svg{width:100%;display:block}</style>"
            f"<div class=g>{cells}</div><script>{FIT}</script>")
    sheet = OUT / "sheet.html"
    sheet.write_text(html, encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1444, "height": 900})
        pg.goto(sheet.as_uri())
        pg.wait_for_selector("body[data-ready='1']")
        pg.screenshot(path=str(OUT / "sheet.png"), full_page=True)
        b.close()
    print("wrote", OUT / "sheet.png")


if __name__ == "__main__":
    main()
