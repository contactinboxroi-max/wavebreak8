"""Four pictorial marks: a small old dog on stacked foam steps, one idea each.

A negative space (dog and steps are one cream shape cut out of a navy tile)
B one bold silhouette (dog stepping up onto the next step)
C dog curled round a sun, asleep on the steps
D sunrise badge in a circle

Run: python -I brand/upagain/logo/make_marks.py   Writes marks/*.svg and marks/sheet.png
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_custom import word  # noqa: E402
from make_dog import dog, steps  # noqa: E402

OUT = HERE / "marks"
NAVY, CREAM, AMBER, SAND = "#2F3A4D", "#F6F3EC", "#D9A05B", "#CFC8B8"


def svg(inner, bg=None, rx=0):
    rect = f'<rect width="200" height="200" rx="{rx}" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">{rect}{inner}</svg>'


def stroke(d, col, w):
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def slabs(col, gapcol, x0s, right, top, rise, gap=3, rx=7):
    """Stacked slabs. x0s: left edges bottom to top. top: y of the top surface."""
    n = len(x0s)
    out = ""
    for k, x0 in enumerate(x0s):
        y = top + rise * (n - 1 - k)
        h = rise if k == 0 else rise - gap
        out += f'<rect x="{x0}" y="{y}" width="{right - x0}" height="{h}" rx="{rx}" fill="{col}"/>'
    return out


def mark_a():
    """Cream dog merged into cream slabs, navy tile."""
    s = 1.04
    inner = (f'<g transform="translate(100 98) scale({s}) translate(-93 -96)">'
             f'{steps(CREAM, 112, rise=22, gap=4)}{dog(CREAM, NAVY, 112 + 2)}</g>')
    inner = f'<circle cx="46" cy="50" r="17" fill="{AMBER}"/>' + inner
    return svg(inner, NAVY, 44)


def mark_b():
    """Navy silhouette stepping up. Surfaces: low y=150, mid y=124, top y=98."""
    ink = NAVY
    st = slabs(AMBER, CREAM, (12, 56, 100), 176, 98, 26, gap=4)
    d = [
        stroke("M70 104C58 98 52 88 56 78", ink, 9),                       # tail, low
        f'<ellipse cx="80" cy="104" rx="27" ry="17" transform="rotate(-16 80 104)" fill="{ink}"/>',
        f'<circle cx="107" cy="88" r="17" fill="{ink}"/>',                   # head
        f'<circle cx="124" cy="94" r="9.5" fill="{ink}"/>',                  # snout
        stroke("M66 112L64 124", ink, 10),                                 # hind legs on mid
        stroke("M80 116L82 124", ink, 10),
        stroke("M94 108L98 124", ink, 10),                                 # front leg planted
        stroke("M99 104L108 96", ink, 10),                                 # front leg reaching up
        f'<ellipse cx="99" cy="92" rx="6" ry="11" transform="rotate(10 99 92)" fill="{ink}" stroke="{CREAM}" stroke-width="2.8"/>',
        stroke("M110 86q4 4 8 0", CREAM, 2.6),
    ]
    return svg(st + "".join(d), CREAM)


def mark_c():
    """Old dog asleep as a loaf on the top step, amber sun behind."""
    ink = NAVY
    st = slabs(AMBER, CREAM, (14, 54, 94), 178, 112, 22, gap=4)
    d = [
        f'<circle cx="138" cy="40" r="22" fill="{AMBER}"/>',
        f'<ellipse cx="104" cy="104" rx="50" ry="26" fill="{ink}"/>',
        stroke("M150 112C166 112 168 94 158 90", ink, 10),
        f'<circle cx="64" cy="106" r="21" fill="{ink}"/>',
        f'<circle cx="50" cy="116" r="11" fill="{ink}"/>',
        f'<ellipse cx="77" cy="109" rx="7" ry="12" transform="rotate(-18 77 109)" fill="{ink}" stroke="{CREAM}" stroke-width="2.8"/>',
        stroke("M54 100q5 5 10 0", CREAM, 2.8),
        f'<rect x="42" y="118" width="36" height="12" rx="6" fill="{ink}"/>',
    ]
    return svg(st + d[0] + '<g transform="translate(0 -16)">' + "".join(d[1:]) + "</g>", CREAM)


def mark_d():
    """Sunrise badge: navy circle, amber arch, cream dog on cream steps."""
    clip = '<clipPath id="cd"><circle cx="100" cy="100" r="96"/></clipPath>'
    arch = f'<path d="M30 130A70 70 0 0 1 170 130Z" fill="{AMBER}"/>'
    inner = (f'<g transform="translate(100 112) scale(.84) translate(-93 -98)">'
             f'{steps(CREAM, 112)}{dog(CREAM, NAVY, 112)}</g>')
    return svg(clip + f'<circle cx="100" cy="100" r="96" fill="{NAVY}"/><g clip-path="url(#cd)">{arch}{inner}</g>')


MARKS = [("A", mark_a), ("B", mark_b), ("C", mark_c), ("D", mark_d)]


def wordmark(col=NAVY):
    inner, _ = word("up again", 0, 0, 26, 6, col, AMBER, space=40)
    return f'<svg class="wm" xmlns="http://www.w3.org/2000/svg" viewBox="-14 -110 570 170"><g class="fit">{inner}</g></svg>'


FIT = """
document.querySelectorAll('svg.wm').forEach(s=>{const g=s.querySelector('g.fit');const b=g.getBBox();
 s.setAttribute('viewBox',(b.x-22)+' '+(b.y-22)+' '+(b.width+44)+' '+(b.height+44));});
document.body.dataset.ready=1;
"""


def main():
    OUT.mkdir(exist_ok=True)
    cards = ""
    for name, fn in MARKS:
        m = fn()
        (OUT / f"{name}.svg").write_text(m, encoding="utf-8")
        av = f'<div class="av" style="width:{{w}}px;height:{{w}}px">{m}</div>'
        sizes = "".join(av.replace("{w}", str(w)) for w in (140, 64, 32, 16))
        cards += (f'<div class="card"><span class="n">{name}</span>'
                  f'<div class="big">{m}</div><div class="row">{sizes}</div>'
                  f'<div class="lock"><div class="lm">{m}</div><div class="lw">{wordmark()}</div></div></div>')
    html = ("<!doctype html><meta charset=utf-8><style>"
            "body{margin:0;padding:22px;background:#e4e4e4;font-family:Arial,sans-serif;width:1460px}"
            ".g{display:grid;grid-template-columns:1fr 1fr;gap:16px}"
            ".card{position:relative;background:#F6F3EC;padding:16px;border:1px solid #ccc}"
            ".n{position:absolute;left:10px;top:6px;font:700 22px Arial;color:#c00;z-index:2}"
            ".big{width:300px;margin:0 auto}.big svg,.av svg,.lm svg{display:block;width:100%;height:100%}"
            ".row{display:flex;gap:16px;align-items:flex-end;justify-content:center;margin:12px 0}"
            ".av{border-radius:50%;overflow:hidden;box-shadow:0 0 0 1px #bbb}"
            ".lock{display:flex;align-items:center;gap:22px;justify-content:center;margin-top:8px}"
            ".lm{width:130px}.lw{width:420px}.lw svg{width:100%;display:block}</style>"
            f"<div class=g>{cards}</div><script>{FIT}</script>")
    sheet = OUT / "sheet.html"
    sheet.write_text(html, encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1504, "height": 900})
        pg.goto(sheet.as_uri())
        pg.wait_for_selector("body[data-ready='1']")
        pg.screenshot(path=str(OUT / "sheet.png"), full_page=True)
        b.close()
    print("wrote", OUT / "sheet.png")


if __name__ == "__main__":
    main()
