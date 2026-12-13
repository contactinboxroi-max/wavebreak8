"""Vector rebuilds of the owner's picks: U with steps (U5, U6), seal 1.

U1 navy U, amber slabs     U2 navy U, cream slabs (negative space)     U3 reversed on navy
S1 scalloped seal with paw   S2 same, tiny steps instead of the paw
Run: python -I brand/upagain/logo/make_system.py   Writes system/*.svg and system/sheet.png
"""
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "system"
NAVY, CREAM, AMBER, SAND = "#2F3A4D", "#F6F3EC", "#D9A05B", "#CFC8B8"


def svg(inner, vb="0 0 200 200", bg=None):
    rect = f'<rect width="200" height="200" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">{rect}{inner}</svg>'


SW = 30  # stroke width of the U
CL, CR, CY, RAD = 52, 148, 112, 48  # arm centres, arc centre y, arc radius (centre line)


def u_letter(col, w=SW):
    return (f'<path d="M{CL} 32V{CY}A{RAD} {RAD} 0 0 0 {CR} {CY}V32" fill="none" stroke="{col}" '
            f'stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def stairs(col, n=4, rise=17):
    """Stair silhouette filling the right part of the U cavity, rising to the right, clipped to the cavity."""
    ix0, ix1 = CL + SW / 2, CR - SW / 2          # inner walls
    ir = RAD - SW / 2                            # inner arc radius
    clip = (f'<clipPath id="cav"><path d="M{ix0} 20V{CY}A{ir} {ir} 0 0 0 {ix1} {CY}V20Z"/></clipPath>')
    w = (ix1 - ix0) / n
    pts = [f"{ix0} 200"]
    for k in range(n):
        y = CY + 20 - rise * (k + 1) + 6
        pts += [f"{ix0 + w * k} {y}", f"{ix0 + w * (k + 1)} {y}"]
    pts += [f"{ix1} 200"]
    poly = "".join(f'{"M" if i == 0 else "L"}{pt}' for i, pt in enumerate(pts)) + "Z"
    return clip + f'<g clip-path="url(#cav)"><path d="{poly}" fill="{col}" stroke="{col}" stroke-width="5" stroke-linejoin="round"/></g>'


def mark_u(u, st, bg=None):
    return svg(u_letter(u) + stairs(st), bg=bg)


def scallop(cx, cy, r, amp, n):
    pts = []
    for i in range(361):
        t = math.radians(i)
        rr = r + amp * math.cos(n * t)
        pts.append(f"{cx + rr * math.cos(t):.2f} {cy + rr * math.sin(t):.2f}")
    return "M" + "L".join(pts) + "Z"


def paw(cx, cy, s, col):
    toes = [(-1.05, -0.55, 0.3), (-0.38, -1.0, 0.3), (0.38, -1.0, 0.3), (1.05, -0.55, 0.3)]
    out = f'<ellipse cx="{cx}" cy="{cy + 0.35 * s}" rx="{0.62 * s}" ry="{0.5 * s}" fill="{col}"/>'
    for dx, dy, r in toes:
        out += f'<circle cx="{cx + dx * s:.1f}" cy="{cy + dy * s + 0.1 * s:.1f}" r="{r * s:.1f}" fill="{col}"/>'
    return out


def seal(extra):
    txt = (f'<text x="100" y="92" text-anchor="middle" font-family="InterDisplay" font-weight="700" font-size="33" fill="{NAVY}">Up</text>'
           f'<text x="100" y="125" text-anchor="middle" font-family="InterDisplay" font-weight="700" font-size="33" fill="{NAVY}">Again</text>')
    return svg(f'<path d="{scallop(100, 100, 90, 3.2, 24)}" fill="{NAVY}"/>'
               f'<circle cx="100" cy="100" r="76" fill="{CREAM}"/>'
               f'<circle cx="100" cy="100" r="70" fill="none" stroke="{AMBER}" stroke-width="3"/>' + txt + extra)


def lockups(items):
    word = (f'<span style="font:700 92px InterDisplay,Arial;color:{NAVY};letter-spacing:-2px">Up Again</span>')
    row = lambda bg, u, fg: (f'<div style="display:flex;align-items:center;gap:20px;background:{bg};padding:26px 40px;flex:1">'
                              f'<div style="width:130px">{u}</div><span style="font:700 78px InterDisplay,Arial;color:{fg};letter-spacing:-2px">Up Again</span></div>')
    return ('<div style="display:flex;gap:14px;margin-top:14px">' + row(CREAM, items["U1"], NAVY)
            + row(NAVY, items["U3"], CREAM) + "</div>")


def main():
    OUT.mkdir(exist_ok=True)
    items = {
        "U1": mark_u(NAVY, AMBER, CREAM),
        "U2": mark_u(NAVY, NAVY, CREAM),
        "U3": mark_u(CREAM, AMBER, NAVY),
        "S1": seal(paw(100, 152, 11, AMBER)),
        "S2": seal(f'<g transform="translate(100 151) scale(.22) translate(-100 -100)">{u_letter(NAVY)}{stairs(AMBER)}</g>'),
    }
    dog = OUT / "dog1.svg"
    if dog.exists():
        items["D1"] = dog.read_text(encoding="utf-8")
    for k, v in items.items():
        (OUT / f"{k}.svg").write_text(v, encoding="utf-8")
    font = (HERE.parent.parent / "fonts" / "InterDisplay-Bold.otf").as_uri()
    cells = "".join(f'<div class="c"><span>{k}</span><div class="b">{v}</div><div class="r">'
                    + "".join(f'<div class="a" style="width:{w}px;height:{w}px">{v}</div>' for w in (64, 32, 16))
                    + "</div></div>" for k, v in items.items())
    html = ("<!doctype html><meta charset=utf-8><style>"
            f"@font-face{{font-family:InterDisplay;font-weight:700;src:url('{font}')}}"
            "body{margin:0;padding:20px;background:#e4e4e4;font-family:Arial;width:1260px}"
            ".g{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}"
            ".c{position:relative;background:#fff;padding:12px;border:1px solid #ccc}"
            ".c span{position:absolute;left:8px;top:5px;font:700 20px Arial;color:#c00}"
            ".b{width:260px;margin:0 auto}.b svg,.a svg{display:block;width:100%;height:100%}"
            ".r{display:flex;gap:14px;align-items:flex-end;justify-content:center;margin-top:10px}"
            ".a{box-shadow:0 0 0 1px #ddd}</style>"
            f"<div class=g>{cells}</div>{lockups(items)}<script>document.fonts.ready.then(()=>document.body.dataset.ready=1)</script>")
    (OUT / "sheet.html").write_text(html, encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1300, "height": 700})
        pg.goto((OUT / "sheet.html").as_uri())
        pg.wait_for_selector("body[data-ready='1']")
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(OUT / "sheet.png"), full_page=True)
        b.close()
    print("wrote", OUT / "sheet.png")


if __name__ == "__main__":
    main()
