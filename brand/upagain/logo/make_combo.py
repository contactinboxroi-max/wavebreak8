"""Faithful rebuilds of the owner's U 5 and U 6, and combinations with seal 1 and dog 1.

M1 U5: hollow outline U, amber steps, the sleeping dog in the bowl
M2 U6: solid navy U with cream steps cut into it
M3 seal 1 around M1 with the name     M4 seal 1 around M2 with the name
M5 M1 beside the wordmark
Run: python -I brand/upagain/logo/make_combo.py   Writes combo/*.svg and combo/sheet.png
"""
import math
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "combo"
NAVY, CREAM, AMBER = "#2F3A4D", "#F6F3EC", "#D9A05B"


def svg(inner, bg=None):
    rect = f'<rect width="200" height="200" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">{rect}{inner}</svg>'


def dog_nested(x, y, size):
    src = (HERE / "system" / "dog1.svg").read_text(encoding="utf-8")
    vb = re.search(r'viewBox="([^"]+)"', src).group(1)
    inner = src[src.index(">") + 1: src.rindex("</svg>")]
    return f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="{vb}">{inner}</svg>'


def m1(dog=True):
    """U5: hollow U (navy outline, cream inside), amber stair silhouette leaning on the right wall, sleeping dog in the bowl."""
    path = "M46 36V108A54 54 0 0 0 154 108V36"
    u = (f'<path d="{path}" fill="none" stroke="{NAVY}" stroke-width="36" stroke-linecap="round"/>'
         f'<path d="{path}" fill="none" stroke="{CREAM}" stroke-width="22" stroke-linecap="round"/>')
    clip = '<clipPath id="c1"><path d="M64 20V108A36 36 0 0 0 136 108V20Z"/></clipPath>'
    pts = ["64 200"]
    for k in range(4):
        y = 136 - 21 * (k + 1)
        pts += [f"{64 + 18 * k} {y}", f"{64 + 18 * (k + 1)} {y}"]
    pts += ["136 200"]
    poly = "".join(f'{"M" if i == 0 else "L"}{p}' for i, p in enumerate(pts)) + "Z"
    st = f'<g clip-path="url(#c1)"><path d="{poly}" fill="{AMBER}" stroke="{AMBER}" stroke-width="5" stroke-linejoin="round"/></g>'
    return u + clip + st + (dog_nested(76, 98, 46) if dog else "")


def m2():
    """U6: solid navy U, cream stair slabs cut into the navy cavity, open gap above the top slab."""
    u = (f'<path d="M50 24V104A50 50 0 0 0 150 104V24" fill="none" stroke="{NAVY}" stroke-width="40"/>'
         f'<rect x="64" y="52" width="72" height="88" fill="{NAVY}"/>')
    sl = ""
    for k in range(4):
        w = 56 - 11 * k
        sl += f'<rect x="{128 - w}" y="{106 - 17 * k}" width="{w}" height="14" rx="5" fill="{CREAM}"/>'
    return u + sl


def scallop(cx, cy, r, amp, n):
    pts = [f"{cx + (r + amp * math.cos(n * math.radians(i))) * math.cos(math.radians(i)):.2f} "
           f"{cy + (r + amp * math.cos(n * math.radians(i))) * math.sin(math.radians(i)):.2f}" for i in range(361)]
    return "M" + "L".join(pts) + "Z"


def seal(mark_inner):
    txt = (f'<text x="100" y="147" text-anchor="middle" font-family="InterDisplay" font-weight="700" '
           f'font-size="19" fill="{NAVY}">Up Again</text>')
    return svg(f'<path d="{scallop(100, 100, 90, 3.2, 24)}" fill="{NAVY}"/>'
               f'<circle cx="100" cy="100" r="76" fill="{CREAM}"/>'
               f'<circle cx="100" cy="100" r="70" fill="none" stroke="{AMBER}" stroke-width="3"/>'
               f'<g transform="translate(100 78) scale(.44) translate(-100 -100)">{mark_inner}</g>' + txt)


def main():
    OUT.mkdir(exist_ok=True)
    items = {
        "M1": svg(m1(), CREAM),
        "M2": svg(m2(), CREAM),
        "M3": seal(m1()),
        "M4": seal(m2()),
    }
    for k, v in items.items():
        (OUT / f"{k}.svg").write_text(v, encoding="utf-8")
    font = (HERE.parent.parent / "fonts" / "InterDisplay-Bold.otf").as_uri()
    cells = "".join(f'<div class="c"><span>{k}</span><div class="b">{v}</div><div class="r">'
                    + "".join(f'<div class="a" style="width:{w}px;height:{w}px">{v}</div>' for w in (64, 32, 16))
                    + "</div></div>" for k, v in items.items())
    lock = (f'<div style="display:flex;align-items:center;gap:22px;background:{CREAM};padding:26px 40px;margin-top:14px">'
            f'<div style="width:150px">{items["M1"]}</div>'
            f'<span style="font:700 84px InterDisplay,Arial;color:{NAVY};letter-spacing:-2px">Up Again</span>'
            f'<div style="width:150px;margin-left:auto">{items["M2"]}</div></div>')
    html = ("<!doctype html><meta charset=utf-8><style>"
            f"@font-face{{font-family:InterDisplay;font-weight:700;src:url('{font}')}}"
            "body{margin:0;padding:20px;background:#e4e4e4;font-family:Arial;width:1200px}"
            ".g{display:grid;grid-template-columns:repeat(2,1fr);gap:14px}"
            ".c{position:relative;background:#fff;padding:12px;border:1px solid #ccc}"
            ".c span{position:absolute;left:8px;top:5px;font:700 20px Arial;color:#c00}"
            ".b{width:300px;margin:0 auto}.b svg,.a svg{display:block;width:100%;height:100%}"
            ".r{display:flex;gap:14px;align-items:flex-end;justify-content:center;margin-top:10px}"
            ".a{box-shadow:0 0 0 1px #ddd}</style>"
            f"<div class=g>{cells}</div>{lock}<script>document.fonts.ready.then(()=>document.body.dataset.ready=1)</script>")
    (OUT / "sheet.html").write_text(html, encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width":1250, "height":700})
        pg.goto((OUT / "sheet.html").as_uri())
        pg.wait_for_selector("body[data-ready='1']")
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(OUT / "sheet.png"), full_page=True)
        b.close()
    print("wrote", OUT / "sheet.png")


if __name__ == "__main__":
    main()
