"""More abstract dog on steps: six reductions, steps as round-ended strokes to match the wordmark.

Run: python -I brand/upagain/logo/make_dog2.py   Writes dog2/sheet.png and dog2/D*.svg
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "dog2"
NAVY, CREAM, AMBER = "#2F3A4D", "#F6F3EC", "#D9A05B"


def steps(ink, B, w=14):
    d = ""
    for k, x1 in enumerate((116, 76, 36)):
        y = B + 7 + 20 * k
        d += f'M{x1} {y}H172'
    return f'<path d="{d}" fill="none" stroke="{ink}" stroke-width="{w}" stroke-linecap="round"/>'


def ear(cx, cy, rx, ry, rot, ink, bg):
    return (f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" transform="rotate({rot} {cx} {cy})" '
            f'fill="{ink}" stroke="{bg}" stroke-width="2.6"/>')


def eye(x, y, bg, w=9):
    return f'<path d="M{x} {y}q{w/2} {w/2} {w} 0" fill="none" stroke="{bg}" stroke-width="2.6" stroke-linecap="round"/>'


def d1(ink, bg, B):  # dome body, round head
    return (f'<path d="M104 {B}A22 22 0 0 1 148 {B}Z" fill="{ink}"/>'
            f'<path d="M104 {B-8}q-13 -1 -10 -16" fill="none" stroke="{ink}" stroke-width="8" stroke-linecap="round"/>'
            f'<circle cx="142" cy="{B-38}" r="15" fill="{ink}"/><circle cx="156" cy="{B-33}" r="7.5" fill="{ink}"/>'
            + ear(131, B - 34, 6.5, 13, -10, ink, bg) + eye(138, B - 40, bg, 8))


def d2(ink, bg, B):  # two circles and a neck
    return (f'<circle cx="118" cy="{B-19}" r="20" fill="{ink}"/>'
            f'<ellipse cx="134" cy="{B-34}" rx="11" ry="20" transform="rotate(8 134 {B-34})" fill="{ink}"/>'
            f'<circle cx="140" cy="{B-56}" r="16" fill="{ink}"/><circle cx="156" cy="{B-51}" r="8" fill="{ink}"/>'
            + ear(129, B - 52, 7, 14, -8, ink, bg) + eye(138, B - 58, bg, 8))


def d3(ink, bg, B):  # line dog: dome outline, outlined head
    return (f'<path d="M102 {B}A24 24 0 0 1 150 {B}" fill="none" stroke="{ink}" stroke-width="8" stroke-linecap="round"/>'
            f'<circle cx="142" cy="{B-42}" r="16" fill="{bg}" stroke="{ink}" stroke-width="8"/>'
            + ear(129, B - 36, 6, 13, -8, ink, bg) + f'<circle cx="149" cy="{B-44}" r="2.6" fill="{ink}"/>')


def d4(ink, bg, B):  # loaf: resting dog, rounded body and head
    return (f'<rect x="102" y="{B-28}" width="48" height="28" rx="14" fill="{ink}"/>'
            f'<circle cx="150" cy="{B-30}" r="16" fill="{ink}"/><circle cx="165" cy="{B-25}" r="7.5" fill="{ink}"/>'
            + ear(140, B - 26, 7, 13, -6, ink, bg) + eye(147, B - 33, bg, 8))


def d5(ink, bg, B):  # head and ear only, arrived at the top step
    return (f'<circle cx="138" cy="{B-24}" r="24" fill="{ink}"/><circle cx="158" cy="{B-16}" r="11" fill="{ink}"/>'
            + ear(122, B - 14, 8, 17, 4, ink, bg) + eye(139, B - 28, bg, 10))


def d6(ink, bg, B):  # one shape: seated dog as a single teardrop body with head bump
    return (f'<path d="M100 {B}C100 {B-24} 116 {B-38} 128 {B-52}A18 18 0 1 1 152 {B-36}C160 {B-24} 150 {B-8} 150 {B}Z" fill="{ink}"/>'
            + ear(126, B - 44, 7, 14, -10, ink, bg) + eye(140, B - 52, bg, 8))


DOGS = [("1 dome", d1), ("2 two circles", d2), ("3 line", d3), ("4 loaf", d4), ("5 head only", d5), ("6 one shape", d6)]


def tile(fn, ink, step, bg, B=104):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200"><rect width="200" height="200" fill="{bg}"/>'
            f'{steps(step, B)}{fn(ink, bg, B)}</svg>')


def circle(fn, ink, step, ring, B=104):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200"><circle cx="100" cy="100" r="96" fill="{ring}"/>'
            f'<g transform="translate(100 100) scale(.84) translate(-104 -100)">{steps(step, B)}{fn(ink, ring, B)}</g></svg>')


def main():
    OUT.mkdir(exist_ok=True)
    cells = ""
    for i, (name, fn) in enumerate(DOGS, 1):
        mono = tile(fn, "#111", "#111", "#fff")
        (OUT / f"D{i}.svg").write_text(mono, encoding="utf-8")
        brand = tile(fn, NAVY, AMBER, CREAM)
        av = circle(fn, CREAM, AMBER, NAVY)
        cells += (f'<div class="c"><b>{name}</b><div class="big">{brand}</div>'
                  f'<div class="sm"><i style="width:96px">{av}</i><i style="width:48px">{av}</i>'
                  f'<i style="width:32px">{mono}</i><i style="width:16px">{av}</i></div></div>')
    html = ("<!doctype html><meta charset=utf-8><style>body{margin:0;padding:20px;background:#ddd;font-family:Arial;width:1260px}"
            ".g{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.c{background:#fff;padding:10px;border:1px solid #bbb}"
            ".c b{display:block;font-size:14px;margin-bottom:6px;color:#c00}.big svg,.sm svg{display:block;width:100%}"
            ".sm{display:flex;gap:12px;align-items:center;margin-top:8px}</style>"
            f"<div class=g>{cells}</div>")
    (OUT / "sheet.html").write_text(html, encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1300, "height": 900})
        pg.goto((OUT / "sheet.html").as_uri())
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(OUT / "sheet.png"), full_page=True)
        b.close()
    print("wrote", OUT / "sheet.png")


if __name__ == "__main__":
    main()
