"""Refine pick 6: "up" with u and p sharing one stem, then "again". Six variants plus avatar tests.

Run: python -I brand/upagain/logo/make_up6.py   Writes up6/sheet.png
Letter engine comes from make_custom.py.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_custom import glyph, word, sp, dot, LW, XH, NAVY, CREAM, AMBER  # noqa: E402

OUT = HERE / "up6"


def up6(col, accent, w=16, gap=14, space=44, lift=0, stem_accent=False, cradle=False, idot=True, cradle_r=10):
    u, _ = glyph("u", col, w)
    p, _ = glyph("p", col, w)
    up = f'<g transform="translate(0 {-lift})">{u}<g transform="translate({LW} 0)">{p}</g>'
    if stem_accent:
        up += sp(f"M{LW} {-XH}V0", accent, w)
    if cradle:
        up += dot(LW / 2, -XH / 2 + 4, cradle_r, accent)
    up += "</g>"
    x0 = LW * 2 + w + gap + space
    again, end = word("again", x0, 0, w, gap, col, accent if idot else col)
    return up + again, end - gap


def view(end, pad=18):
    return f"{-pad} {-118} {end + 2 * pad} {176}"


VARS = [
    ("A. base, word gap fixed", dict()),
    ("B. shared stem in amber", dict(stem_accent=True)),
    ("C. up lifted one step", dict(lift=12)),
    ("D. heavier", dict(w=21, gap=9)),
    ("E. lighter", dict(w=12, gap=17)),
    ("F. dot cradled in the u", dict(cradle=True, idot=False)),
]


def svg_of(kw, col, accent, bg):
    inner, end = up6(col, accent, **kw)
    vb = view(end)
    x, y, w, h = map(float, vb.split())
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{bg}"/>'
            f'{inner}</svg>')


def mono(kw):
    return svg_of(kw, "#111", "#111", "#fff")


def avatar(kind):
    col, bg, acc, shape = CREAM, NAVY, AMBER, "circle"
    if kind == 3:
        col, bg, acc, shape = NAVY, AMBER, CREAM, "square"
    u, _ = glyph("u", col, 16)
    p, _ = glyph("p", col, 16)
    s = 1.25 if kind == 1 else 1.05
    tx, ty = 100 - s * 52, 100 + s * (8 if kind == 1 else 23)
    lig = f'<g transform="translate({tx} {ty}) scale({s})">{u}<g transform="translate({LW} 0)">{p}</g>'
    if kind == 1:
        lig += dot(LW / 2, -XH / 2 + 4, 10, acc)
    elif kind == 2:
        lig += dot(LW, -XH - 28, 10, acc)
    elif kind == 3:
        lig += dot(LW, -XH - 28, 10, acc)
    lig += "</g>"
    back = (f'<circle cx="100" cy="100" r="96" fill="{bg}"/>' if shape == "circle"
            else f'<rect x="6" y="6" width="188" height="188" rx="42" fill="{bg}"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">{back}{lig}</svg>'


def main():
    OUT.mkdir(exist_ok=True)
    cells = ""
    for i, (name, kw) in enumerate(VARS):
        big = svg_of(kw, NAVY, AMBER, CREAM)
        (OUT / f"{chr(65 + i)}.svg").write_text(mono(kw), encoding="utf-8")
        small = svg_of(kw, NAVY, AMBER, CREAM)
        rev = svg_of(kw, CREAM, AMBER, NAVY)
        cells += (f'<div class="c"><div class="t"><b>{name}</b></div><div class="big">{big}</div>'
                  f'<div class="sm"><i style="width:180px">{small}</i><i style="width:110px">{small}</i>'
                  f'<i style="width:70px">{mono(kw)}</i><i style="width:180px">{rev}</i></div></div>')
    av = "".join(f'<div class="av">{avatar(k)}<em>{n}</em></div>' for k, n in
                 [(1, "M1 cradled dot"), (2, "M2 dot on shared stem"), (3, "M3 app icon")])
    sizes = "".join(f'<i style="width:{s}px">{avatar(1)}</i>' for s in (96, 48, 32, 16))
    html = ("<!doctype html><meta charset=utf-8><style>"
            "body{margin:0;padding:20px;background:#e8e8e8;font-family:Arial,sans-serif;width:1240px}"
            ".g{display:grid;grid-template-columns:repeat(2,1fr);gap:12px}"
            ".c{background:#fff;border:1px solid #ccc;padding:10px}.t{font-size:14px;margin-bottom:6px}"
            ".big svg{width:100%;display:block}"
            ".sm{display:flex;gap:14px;align-items:center;margin-top:10px}.sm i{display:block}.sm svg{width:100%;display:block}"
            "h2{font-size:15px;margin:16px 0 6px}.row{display:flex;gap:16px;align-items:flex-end}"
            ".av{width:200px;text-align:center;font-size:12px}.av svg{width:200px;display:block}"
            ".row i{display:block}.row svg{width:100%;display:block}</style>"
            f"<div class=g>{cells}</div><h2>Avatar and favicon tests</h2><div class=row>{av}"
            f"<div style='display:flex;gap:12px;align-items:flex-end'>{sizes}</div></div>")
    sheet = OUT / "sheet.html"
    sheet.write_text(html, encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={"width": 1280, "height": 900})
        pg.goto(sheet.as_uri())
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(OUT / "sheet.png"), full_page=True)
        b.close()
    print("wrote", OUT / "sheet.png")


if __name__ == "__main__":
    main()
