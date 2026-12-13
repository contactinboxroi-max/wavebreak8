"""Round 2: twelve refinements of the arch-with-steps mark (thumbnail 5).

Run: python -I brand/upagain/logo/make_round2.py
Writes round2/NN.svg (mono), round2/sheet.html and round2/sheet.png next to this file.
Each cell shows the mark big in mono and in brand colors, then at 64, 32 and 16 px, plus reversed.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "round2"
NAVY, CREAM, AMBER = "#2F3A4D", "#F6F3EC", "#D9A05B"


def f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def arch_mark(arch, step, bg, w=110, h=120, n=3, m=14, floor=14, soft=4,
              open_right=False, sun=False, line=False, outline=False, frame=False,
              rise_frac=0.55, outline_w=10):
    x0 = (200 - w) / 2
    base = 100 + h / 2
    r = w / 2
    top = base - h
    out = ""
    if frame:
        fw, fh = w + 30, h + 26
        fx = (200 - fw) / 2
        fb = base + 13
        out += (f'<path d="M{f(fx)} {f(fb)}V{f(fb - fh + fw / 2)}A{f(fw / 2)} {f(fw / 2)} 0 0 1 {f(fx + fw)} {f(fb - fh + fw / 2)}V{f(fb)}" '
                f'fill="none" stroke="{arch}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')
    arch_d = f"M{f(x0)} {f(base)}V{f(top + r)}A{f(r)} {f(r)} 0 0 1 {f(x0 + w)} {f(top + r)}V{f(base)}Z"
    if outline:
        out += (f'<path d="{arch_d}" fill="none" stroke="{arch}" stroke-width="{outline_w}" stroke-linejoin="round"/>')
        step_fill = arch
        inset = outline_w / 2 + m
    else:
        out += f'<path d="{arch_d}" fill="{arch}"/>'
        step_fill = step
        inset = m
    s = soft
    xl = x0 + inset + s / 2
    xr = (x0 + w + 40) if open_right else (x0 + w - inset - s / 2)
    fl = base - (outline_w / 2 if outline else 0) - floor - s / 2
    inner_h = (h - 2 * m) * rise_frac if not outline else (h - 2 * m) * rise_frac
    rise = inner_h / n
    inner_w = (x0 + w - inset - s / 2) - xl
    sw = inner_w / n
    pts = [(xl, fl)]
    for k in range(1, n + 1):
        pts.append((xl + (k - 1) * sw, fl - k * rise))
        pts.append((xl + k * sw if k < n else xr, fl - k * rise))
    pts.append((xr, fl))
    d = "M" + "L".join(f"{f(x)} {f(y)}" for x, y in pts) + "Z"
    if open_right:
        out += f'<defs><clipPath id="c{abs(hash((arch, w, h, n))) % 9999}"><path d="{arch_d}"/></clipPath></defs>'
        cid = f"c{abs(hash((arch, w, h, n))) % 9999}"
        out += f'<g clip-path="url(#{cid})"><path d="{d}" fill="{step_fill}" stroke="{step_fill}" stroke-width="{s}" stroke-linejoin="round"/></g>'
    else:
        out += f'<path d="{d}" fill="{step_fill}" stroke="{step_fill}" stroke-width="{s}" stroke-linejoin="round"/>'
    if sun:
        out += f'<circle cx="{f(x0 + inset + 20)}" cy="{f(top + r - 4)}" r="9" fill="{step}"/>'
    if line:
        out += f'<rect x="{f(x0 - 14)}" y="{f(base + 6)}" width="{f(w + 28)}" height="5" rx="2.5" fill="{arch}"/>'
    return out


VARIANTS = [
    ("closed, 3 steps", dict()),
    ("open to the right", dict(open_right=True, floor=0)),
    ("4 steps", dict(n=4)),
    ("2 big steps", dict(n=2)),
    ("outline arch, solid steps", dict(outline=True, m=10, soft=5)),
    ("small sun", dict(sun=True)),
    ("wide arch", dict(w=140, h=115, n=3)),
    ("tall narrow, 4 steps", dict(w=90, h=140, n=4)),
    ("on a ground line", dict(line=True, h=112, floor=12)),
    ("framed", dict(frame=True, w=100, h=110)),
    ("soft corners", dict(soft=10, m=18)),
    ("squat, deep steps", dict(h=100, w=120, n=3, m=18, rise_frac=0.6)),
]

FONTS = ""


def svg(inner, bg=None):
    back = f'<rect width="200" height="200" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">{back}{inner}</svg>'


def main():
    OUT.mkdir(exist_ok=True)
    cells = ""
    for i, (name, kw) in enumerate(VARIANTS, 1):
        mono = svg(arch_mark("#111", "#fff", "#fff", **kw), "#fff")
        (OUT / f"{i:02d}.svg").write_text(mono, encoding="utf-8")
        brand = svg(arch_mark(NAVY, AMBER, CREAM, **kw), CREAM)
        rev = svg(arch_mark(CREAM, NAVY, NAVY, **kw), NAVY)
        cells += (f'<div class="c"><div class="t"><b>{i}</b> {name}</div>'
                  f'<div class="big">{mono}{brand}</div>'
                  f'<div class="sm"><i style="width:64px">{mono}</i><i style="width:32px">{mono}</i>'
                  f'<i style="width:16px">{mono}</i><i style="width:64px">{rev}</i>'
                  f'<i style="width:32px">{rev}</i><i style="width:16px">{rev}</i></div></div>')
    html = ("<!doctype html><meta charset=utf-8><style>"
            "body{margin:0;padding:20px;background:#eee;font-family:Arial,sans-serif;width:1180px}"
            ".g{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}"
            ".c{background:#fff;border:1px solid #ccc;padding:8px}"
            ".t{font-size:14px;margin-bottom:6px}.t b{color:#c00}"
            ".big{display:flex;gap:6px}.big svg{width:50%;display:block;border:1px solid #eee}"
            ".sm{display:flex;gap:10px;align-items:flex-end;margin-top:8px}"
            ".sm i{display:block}.sm svg{width:100%;display:block}"
            f"</style><div class=g>{cells}</div>")
    sheet = OUT / "sheet.html"
    sheet.write_text(html, encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1220, "height": 900})
        pg.goto(sheet.as_uri())
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(OUT / "sheet.png"), full_page=True)
        b.close()
    print("wrote", OUT / "sheet.png")


if __name__ == "__main__":
    main()
