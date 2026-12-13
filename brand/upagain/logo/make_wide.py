"""Wide round: 36 concepts in six families, all tied to what the buyer feels. No stairs, no arch.

Run: python -I brand/upagain/logo/make_wide.py
Writes wide/NN.svg, wide/sheet.html and wide/sheet.png next to this file.
Family F uses Windows system fonts for tone only. A final mark needs an open-license font.
"""
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "wide"
K = "#111"
SERIF = "'DM Serif Display', serif"


def st(d, w=12, cap="round", join="round", extra=""):
    return (f'<path d="{d}" fill="none" stroke="{K}" stroke-width="{w}" '
            f'stroke-linecap="{cap}" stroke-linejoin="{join}" {extra}/>')


def fl(d, extra=""):
    return f'<path d="{d}" fill="{K}" {extra}/>'


def circ(cx, cy, r, fill=K, stroke="none", sw=0):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def rect(x, y, w, h, rx=0, fill=K, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" {extra}/>'


def txt(s, x, y, size, family=SERIF, anchor="middle", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
            f'text-anchor="{anchor}" fill="{K}" {extra}>{s}</text>')


# ---- A: the bed ----
A = [
    rect(28, 100, 144, 34, 14) + rect(40, 80, 46, 26, 12) + rect(40, 132, 12, 18, 4) + rect(148, 132, 12, 18, 4),
    fl("M50 60Q100 44 150 60Q162 100 150 140Q100 156 50 140Q38 100 50 60Z")
    + '<path d="M66 76Q100 66 134 76Q142 100 134 124Q100 134 66 124Q58 100 66 76Z" fill="none" stroke="#fff" stroke-width="3" stroke-dasharray="2 7" stroke-linecap="round"/>',
    rect(70, 96, 106, 38, 14) + rect(20, 112, 42, 34, 10) + rect(80, 134, 12, 16, 4) + rect(154, 134, 12, 16, 4),
    st("M28 134V108A14 14 0 0 1 42 94H158A14 14 0 0 1 172 108V134Z", 8) + f'<rect x="40" y="74" width="46" height="26" rx="12" fill="none" stroke="{K}" stroke-width="8"/>',
    f'<circle cx="100" cy="100" r="62" fill="none" stroke="{K}" stroke-width="24" stroke-dasharray="330 60" transform="rotate(-70 100 100)"/>' + circ(104, 112, 22),
    st("M45 55V120A55 55 0 0 0 155 120V55", 28) + circ(100, 118, 18, fill="#fff"),
]

# ---- B: the jump, up again ----
B = [
    st("M22 152H62", 10) + st("M138 100H178", 10)
    + '<path d="M52 140Q95 36 150 88" fill="none" stroke="#111" stroke-width="7" stroke-linecap="round" stroke-dasharray="0.1 13"/>'
    + circ(150, 88, 9),
    st("M20 150A14 14 0 0 1 48 150", 9) + st("M58 150A22 22 0 0 1 102 150", 9) + st("M112 150A32 32 0 0 1 176 150", 9),
    st("M42 112Q100 176 158 112", 12) + circ(100, 84, 19),
    st("M30 150C85 150 85 72 135 72H172", 12),
    st("M135 140A52 52 0 1 1 152 98", 12) + circ(152, 126, 11),
    circ(100, 152, 5) + circ(100, 124, 8) + circ(100, 90, 12) + circ(100, 46, 17),
]

# ---- C: together ----
C = [
    st("M45 50V115A55 55 0 0 0 155 115V50", 10) + st("M88 96V118A22 22 0 0 0 132 118V96", 10),
    circ(80, 104, 52) + circ(138, 132, 26, stroke="#fff", sw=8),
    st("M132 62A50 50 0 1 0 132 138", 16) + circ(106, 100, 17),
    rect(72, 44, 28, 116, 14) + rect(108, 100, 28, 60, 14),
    rect(66, 40, 36, 120, 18) + rect(112, 98, 30, 64, 15, extra='transform="rotate(-12 127 162)"'),
    st("M70 55Q36 100 70 145", 12) + st("M130 55Q164 100 130 145", 12) + circ(100, 100, 15),
]


# ---- D: morning ----
def rays():
    out = ""
    for a in (-160, -125, -90, -55, -20):
        r1, r2 = 48, 66
        x1, y1 = 100 + r1 * math.cos(math.radians(a)), 130 + r1 * math.sin(math.radians(a))
        x2, y2 = 100 + r2 * math.cos(math.radians(a)), 130 + r2 * math.sin(math.radians(a))
        out += st(f"M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}", 7)
    return out


def ticks():
    out = ""
    for k in range(10):
        a = k * 36
        x1, y1 = 100 + 52 * math.cos(math.radians(a)), 100 + 52 * math.sin(math.radians(a))
        x2, y2 = 100 + 68 * math.cos(math.radians(a)), 100 + 68 * math.sin(math.radians(a))
        out += st(f"M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}", 7)
    return out


D = [
    st("M25 130H175", 8) + fl("M65 124A35 35 0 0 1 135 124Z"),
    st("M40 130H160", 7) + fl("M68 124A32 32 0 0 1 132 124Z") + rays(),
    fl("M40 130A60 60 0 0 1 160 130Z") + st("M60 130A40 40 0 0 1 140 130", 6).replace(K, "#fff")
    + st("M80 130A20 20 0 0 1 120 130", 6).replace(K, "#fff") + rect(30, 138, 140, 7, 3),
    circ(100, 100, 62) + rect(30, 108, 140, 8, 0, "#fff") + rect(30, 128, 140, 8, 0, "#fff"),
    '<mask id="moon"><rect width="200" height="200" fill="#fff"/><circle cx="128" cy="84" r="48" fill="#000"/></mask>'
    + '<circle cx="100" cy="104" r="60" fill="#111" mask="url(#moon)"/>' + circ(152, 60, 7),
    f'<circle cx="100" cy="100" r="34" fill="none" stroke="{K}" stroke-width="12"/>' + ticks(),
]

# ---- E: letters ----
E = [
    st("M28 52V118A30 30 0 0 0 88 118V52", 16) + st("M104 150L134 56L164 150M114 120H154", 16),
    st("M35 55V112A28 28 0 0 0 91 112V55", 14) + st("M118 150V55H138A27 27 0 0 1 138 109H118", 14),
    st("M28 82V112A24 24 0 0 0 76 112V82", 12) + st("M76 82V138", 12) + f'<circle cx="124" cy="110" r="26" fill="none" stroke="{K}" stroke-width="12"/>' + st("M150 82V138", 12),
    st("M62 50V112A38 38 0 0 0 138 112V50", 34, cap="butt") + rect(112, 40, 60, 38, 0, "#fff"),
    st("M45 150L100 50L155 150", 14) + st("M72 122H94V105H114", 12),
    f'<circle cx="100" cy="100" r="82" fill="none" stroke="{K}" stroke-width="6"/>' + st("M70 68V105A30 30 0 0 0 130 105V68", 14) + circ(100, 128, 0.1),
]

# ---- F: voice, handwritten ----
F = [
    txt("Up Again", 100, 110, 40, "'Segoe Script', cursive"),
    txt("Up Again", 100, 110, 48, "'Ink Free', cursive"),
    txt("Up Again", 100, 108, 38, "'Segoe Print', cursive"),
    txt("Up Again", 100, 110, 46, "'Palatino Linotype', serif", extra='font-style="italic"'),
    txt("Up Again", 100, 108, 44, "Georgia, serif", extra='font-style="italic"'),
    rect(56, 28, 88, 144, 18) + circ(100, 46, 6, "#fff")
    + '<text transform="translate(110 156) rotate(-90)" font-family="DM Serif Display" font-size="21" fill="#fff">Up Again</text>',
]

FAMILIES = [
    ("A. The bed: where they want to be again", A),
    ("B. The jump: up again", B),
    ("C. Together: held, not helped", C),
    ("D. Morning: a good day again", D),
    ("E. Letters: U, A, UP", E),
    ("F. Voice: a handwritten note", F),
]

FONTS = ("@font-face{font-family:'DM Serif Display';src:url('../../../fonts/DMSerifDisplay-Regular.ttf')}")


def svg(inner):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200"><rect width="200" height="200" fill="#fff"/>{inner}</svg>'


def main():
    OUT.mkdir(exist_ok=True)
    body, n = "", 0
    for title, items in FAMILIES:
        assert len(items) == 6, title
        cells = ""
        for inner in items:
            n += 1
            (OUT / f"{n:02d}.svg").write_text(svg(inner), encoding="utf-8")
            cells += f'<div class="c"><span>{n}</span>{svg(inner)}</div>'
        body += f'<h2>{title}</h2><div class="g">{cells}</div>'
    html = (f"<!doctype html><meta charset=utf-8><style>{FONTS}"
            "body{margin:0;padding:24px;background:#f4f4f4;font-family:Arial,sans-serif;width:1400px}"
            "h2{font-size:16px;margin:16px 0 8px}"
            ".g{display:grid;grid-template-columns:repeat(6,1fr);gap:10px}"
            ".c{position:relative;background:#fff;border:1px solid #ddd}"
            ".c span{position:absolute;left:6px;top:4px;font-size:13px;font-weight:700;color:#c00}"
            ".c svg{width:100%;display:block}</style>" + body)
    sheet = OUT / "sheet.html"
    sheet.write_text(html, encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1448, "height": 900})
        pg.goto(sheet.as_uri())
        pg.wait_for_timeout(600)
        pg.screenshot(path=str(OUT / "sheet.png"), full_page=True)
        b.close()
    print("wrote", OUT / "sheet.png")


if __name__ == "__main__":
    main()
