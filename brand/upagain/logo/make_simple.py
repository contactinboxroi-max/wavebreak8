"""Simple marks: very few shapes. A calm old dog (front view head, sand muzzle, closed eyes) and stacked foam steps.

S1 head peeking over the steps   S2 sitting dog, front view, on the steps   S3 face resting on the steps, circle badge
S4 one profile silhouette on one step   S5 the dog head is the dot of the i   S6 head on one step
Run: python -I brand/upagain/logo/make_simple.py   Writes simple/*.svg and simple/sheet.png
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_custom import word  # noqa: E402
from make_dog import dog  # noqa: E402

OUT = HERE / "simple"
NAVY, CREAM, AMBER, SAND = "#2F3A4D", "#F6F3EC", "#D9A05B", "#CFC8B8"


def svg(inner, bg=None, rx=0):
    rect = f'<rect width="200" height="200" rx="{rx}" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">{rect}{inner}</svg>'


def head(cx, cy, r, face, ear, muzzle, feat, bg):
    """Front-view dog head: floppy ears, muzzle patch, nose, closed eyes. feat = eye and nose colour."""
    e = []
    for sgn in (-1, 1):
        e.append(f'<ellipse cx="{cx + sgn * r * 0.98:.1f}" cy="{cy + r * 0.2:.1f}" rx="{r * 0.36:.1f}" ry="{r * 0.74:.1f}" '
                 f'transform="rotate({-sgn * 14} {cx + sgn * r * 0.98:.1f} {cy + r * 0.2:.1f})" fill="{ear}" stroke="{bg}" stroke-width="{r * 0.07:.1f}"/>')
    e.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{face}"/>')
    e.append(f'<ellipse cx="{cx}" cy="{cy + r * 0.4:.1f}" rx="{r * 0.44:.1f}" ry="{r * 0.31:.1f}" fill="{muzzle}"/>')
    e.append(f'<ellipse cx="{cx}" cy="{cy + r * 0.26:.1f}" rx="{r * 0.17:.1f}" ry="{r * 0.11:.1f}" fill="{feat}"/>')
    for sgn in (-1, 1):
        x = cx + sgn * r * 0.38
        w = r * 0.16
        e.append(f'<path d="M{x - w:.1f} {cy - r * 0.12:.1f}q{w:.1f} {w * 1.1:.1f} {2 * w:.1f} 0" fill="none" stroke="{feat}" stroke-width="{r * 0.075:.1f}" stroke-linecap="round"/>')
    return "".join(e)


def bars(col, tops, widths, h, cx=100, rx=9, gap=0):
    return "".join(f'<rect x="{cx - w / 2:.1f}" y="{t}" width="{w}" height="{h - gap}" rx="{rx}" fill="{col}"/>' for t, w in zip(tops, widths))


def s1():
    """Head peeking over the top step: head first, then the steps cover its lower part."""
    h = head(100, 78, 44, NAVY, NAVY, SAND, CREAM, CREAM)
    st = bars(AMBER, (112, 138, 164), (110, 140, 170), 26, gap=4)
    return svg(h + st, CREAM)


def s2():
    """Sitting dog seen from the front, bowling pin body, on the top step."""
    body = f'<path d="M72 150C72 116 82 98 100 98C118 98 128 116 128 150Z" fill="{NAVY}"/>'
    paws = f'<rect x="80" y="130" width="14" height="22" rx="7" fill="{NAVY}" stroke="{CREAM}" stroke-width="2.4"/><rect x="106" y="130" width="14" height="22" rx="7" fill="{NAVY}" stroke="{CREAM}" stroke-width="2.4"/>'
    h = head(100, 70, 30, NAVY, NAVY, SAND, CREAM, CREAM)
    st = bars(AMBER, (150, 168), (96, 130), 18, gap=3)
    return svg(body + h + paws + st, CREAM)


def s3():
    """Circle badge: cream face with amber ears, chin resting on cream steps."""
    clip = '<clipPath id="c3"><circle cx="100" cy="100" r="96"/></clipPath>'
    h = head(100, 86, 46, CREAM, AMBER, SAND, NAVY, NAVY)
    st = bars(CREAM, (128, 150, 172), (92, 128, 164), 22, gap=3)
    return svg(clip + f'<circle cx="100" cy="100" r="96" fill="{NAVY}"/><g clip-path="url(#c3)">{h}{st}</g>')


def s4():
    """One profile silhouette on one step. Big and bold, two colours."""
    inner = (f'<g transform="translate(100 118) scale(1.5) translate(-100 -112)">'
             f'{dog(NAVY, CREAM, 112)}</g>'
             f'<rect x="22" y="158" width="156" height="30" rx="12" fill="{AMBER}"/>')
    return svg(inner, CREAM)


def s5():
    """Wordmark, the dog head is the dot of the i."""
    inner, _ = word("up again", 0, 0, 26, 6, NAVY, AMBER, dot_r=0.01, space=40)
    h = head(420, -90, 22, NAVY, NAVY, SAND, CREAM, CREAM)
    return f'<svg class="wm" xmlns="http://www.w3.org/2000/svg" viewBox="-14 -130 570 190"><g class="fit">{inner}{h}</g></svg>'


def s6():
    """Head on one step. Least possible."""
    h = head(100, 92, 52, NAVY, NAVY, SAND, CREAM, CREAM)
    st = f'<rect x="40" y="132" width="120" height="30" rx="12" fill="{AMBER}"/>'
    return svg(h + st, CREAM)


TILES = [("S1", s1), ("S2", s2), ("S3", s3), ("S4", s4), ("S5", s5), ("S6", s6)]

FIT = """
document.querySelectorAll('svg.wm').forEach(s=>{const g=s.querySelector('g.fit');const b=g.getBBox();
 s.setAttribute('viewBox',(b.x-22)+' '+(b.y-22)+' '+(b.width+44)+' '+(b.height+44));});
document.body.dataset.ready=1;
"""


def main():
    OUT.mkdir(exist_ok=True)
    cards = ""
    for name, fn in TILES:
        m = fn()
        (OUT / f"{name}.svg").write_text(m, encoding="utf-8")
        if name == "S5":
            cards += f'<div class="card wide"><span class="n">{name}</span><div class="wmbig">{m}</div></div>'
            continue
        sizes = "".join(f'<div class="av" style="width:{w}px;height:{w}px">{m}</div>' for w in (96, 48, 32, 16))
        cards += (f'<div class="card"><span class="n">{name}</span><div class="big">{m}</div><div class="row">{sizes}</div></div>')
    html = ("<!doctype html><meta charset=utf-8><style>"
            "body{margin:0;padding:22px;background:#e4e4e4;font-family:Arial,sans-serif;width:1300px}"
            ".g{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}"
            ".card{position:relative;background:#F6F3EC;padding:14px;border:1px solid #ccc}"
            ".n{position:absolute;left:10px;top:6px;font:700 22px Arial;color:#c00;z-index:2}"
            ".big{width:250px;margin:0 auto}.big svg,.av svg{display:block;width:100%;height:100%}"
            ".row{display:flex;gap:14px;align-items:flex-end;justify-content:center;margin-top:10px}"
            ".av{border-radius:50%;overflow:hidden;box-shadow:0 0 0 1px #bbb}"
            ".wmbig{width:100%;margin-top:30px}.wmbig svg{width:100%;display:block}</style>"
            f"<div class=g>{cards}</div><script>{FIT}</script>")
    sheet = OUT / "sheet.html"
    sheet.write_text(html, encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1344, "height": 800})
        pg.goto(sheet.as_uri())
        pg.wait_for_selector("body[data-ready='1']")
        pg.screenshot(path=str(OUT / "sheet.png"), full_page=True)
        b.close()
    print("wrote", OUT / "sheet.png")


if __name__ == "__main__":
    main()
