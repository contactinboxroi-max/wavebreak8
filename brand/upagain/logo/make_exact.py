"""Exact traces of the owner's U 5 and U 6 (from Gemini single-logo redraws), shown alone and in seal 1.

Run: python -I brand/upagain/logo/make_exact.py   Writes exact/sheet.png (reads system/u5.svg, system/u6.svg)
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_combo import scallop, NAVY, CREAM, AMBER  # noqa: E402

OUT = HERE / "exact"


def nested(name, x, y, h):
    src = (HERE / "system" / f"{name}.svg").read_text(encoding="utf-8")
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', src).group(1).split()]
    w = h * vb[2] / vb[3]
    inner = src[src.index(">") + 1: src.rindex("</svg>")]
    return f'<svg x="{x - w / 2:.1f}" y="{y}" width="{w:.1f}" height="{h}" viewBox="{" ".join(map(str, vb))}">{inner}</svg>'


def tile(inner, bg=CREAM):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200"><rect width="200" height="200" fill="{bg}"/>{inner}</svg>'


def seal(mark):
    txt = (f'<text x="100" y="150" text-anchor="middle" font-family="InterDisplay" font-weight="700" '
           f'font-size="19" fill="{NAVY}">Up Again</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200"><path d="{scallop(100, 100, 90, 3.2, 24)}" fill="{NAVY}"/>'
            f'<circle cx="100" cy="100" r="76" fill="{CREAM}"/><circle cx="100" cy="100" r="70" fill="none" stroke="{AMBER}" stroke-width="3"/>'
            f'{mark}{txt}</svg>')


def main():
    OUT.mkdir(exist_ok=True)
    items = {
        "U5 exact": tile(nested("u5", 100, 12, 176)),
        "U6 exact": tile(nested("u6", 100, 12, 176)),
        "U5 in seal 1": seal(nested("u5", 100, 38, 84)),
        "U6 in seal 1": seal(nested("u6", 100, 38, 84)),
    }
    for k, v in items.items():
        (OUT / (k.replace(" ", "_") + ".svg")).write_text(v, encoding="utf-8")
    font = (HERE.parent.parent / "fonts" / "InterDisplay-Bold.otf").as_uri()
    cells = "".join(f'<div class="c"><span>{k}</span><div class="b">{v}</div><div class="r">'
                    + "".join(f'<div class="a" style="width:{w}px;height:{w}px">{v}</div>' for w in (64, 32, 16))
                    + "</div></div>" for k, v in items.items())
    html = ("<!doctype html><meta charset=utf-8><style>"
            f"@font-face{{font-family:InterDisplay;font-weight:700;src:url('{font}')}}"
            "body{margin:0;padding:20px;background:#e4e4e4;font-family:Arial;width:1200px}"
            ".g{display:grid;grid-template-columns:repeat(2,1fr);gap:14px}"
            ".c{position:relative;background:#fff;padding:12px;border:1px solid #ccc}"
            ".c span{position:absolute;left:8px;top:5px;font:700 20px Arial;color:#c00}"
            ".b{width:300px;margin:0 auto}.b svg,.a svg{display:block;width:100%;height:100%}"
            ".r{display:flex;gap:14px;align-items:flex-end;justify-content:center;margin-top:10px}"
            ".a{box-shadow:0 0 0 1px #ddd}</style>"
            f"<div class=g>{cells}</div><script>document.fonts.ready.then(()=>document.body.dataset.ready=1)</script>")
    (OUT / "sheet.html").write_text(html, encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1250, "height": 700})
        pg.goto((OUT / "sheet.html").as_uri())
        pg.wait_for_selector("body[data-ready='1']")
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(OUT / "sheet.png"), full_page=True)
        b.close()
    print("wrote", OUT / "sheet.png")


if __name__ == "__main__":
    main()
