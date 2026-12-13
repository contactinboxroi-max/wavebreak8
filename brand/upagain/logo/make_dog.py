"""Pictorial mark: a small senior dog sitting at the top of three stacked foam steps.

Run: python -I brand/upagain/logo/make_dog.py   Writes dog/sheet.png and dog/*.svg
The dog is overlapping shapes in one fill, with a thin gap line to separate the ear.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_up6 import svg_of  # noqa: E402

OUT = HERE / "dog"
NAVY, CREAM, AMBER = "#2F3A4D", "#F6F3EC", "#D9A05B"


def dog(ink, gap, B, x=0):
    """Small senior dog sitting in profile, facing right. B is the y of the surface it sits on."""
    f = f'fill="{ink}"'
    return "".join([
        f'<path d="M{x+94} {B-12}C{x+76} {B-14} {x+74} {B-36} {x+88} {B-42}" fill="none" stroke="{ink}" stroke-width="9" stroke-linecap="round"/>',
        f'<ellipse cx="{x+112}" cy="{B-17}" rx="25" ry="18" {f}/>',
        f'<ellipse cx="{x+129}" cy="{B-34}" rx="18" ry="23" transform="rotate(6 {x+129} {B-34})" {f}/>',
        f'<rect x="{x+136}" y="{B-24}" width="11" height="24" rx="5.5" {f}/>',
        f'<circle cx="{x+137}" cy="{B-62}" r="21" {f}/>',
        f'<circle cx="{x+156}" cy="{B-54}" r="10.5" {f}/>',
        f'<ellipse cx="{x+127}" cy="{B-55}" rx="7" ry="13.5" transform="rotate(-8 {x+127} {B-55})" fill="{ink}" stroke="{gap}" stroke-width="2.8"/>',
        f'<path d="M{x+141} {B-66}q4.5 4.5 9 0" fill="none" stroke="{gap}" stroke-width="2.6" stroke-linecap="round"/>',
    ])


def steps(ink, B, rise=20, gap=3):
    """Three stacked foam slabs, each shorter than the one below, thin gap between."""
    floor = B + rise * 3
    out = ""
    for k, x0 in enumerate((14, 58, 102)):
        top = floor - rise * (k + 1)
        h = rise if k == 0 else rise - gap
        out += f'<rect x="{x0}" y="{top}" width="{172 - x0}" height="{h}" rx="6" fill="{ink}"/>'
    return out


def square(dog_col, step_col, bg, B=112):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200"><rect width="200" height="200" fill="{bg}"/>'
            f'<g transform="translate(0 -2)">{steps(step_col, B)}{dog(dog_col, bg, B)}</g></svg>')


def circle(dog_col, step_col, ring):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200"><circle cx="100" cy="100" r="96" fill="{ring}"/>'
            f'<g transform="translate(100 100) scale(.82) translate(-93 -98)">{steps(step_col, 112)}{dog(dog_col, ring, 112)}</g></svg>')


def main():
    OUT.mkdir(exist_ok=True)
    mono = square("#111", "#111", "#fff")
    brand = square(NAVY, AMBER, CREAM)
    rev = square(CREAM, AMBER, NAVY)
    (OUT / "mono.svg").write_text(mono, encoding="utf-8")
    av1 = circle(CREAM, AMBER, NAVY)
    av2 = circle(NAVY, AMBER, CREAM)
    word_f = svg_of(dict(cradle=True, idot=False), NAVY, AMBER, CREAM)
    lock = (f'<div style="display:flex;align-items:center;gap:26px;background:{CREAM};padding:24px 34px;width:fit-content">'
            f'<div style="width:150px">{brand}</div><div style="width:420px">{word_f}</div></div>')
    html = ("<!doctype html><meta charset=utf-8><style>body{margin:0;padding:20px;background:#ddd;font-family:Arial;width:1240px}"
            ".r{display:flex;gap:16px;align-items:flex-end;margin-bottom:18px}.r svg{display:block;width:100%}"
            "em{font:12px Arial;display:block;margin-top:4px}</style>"
            f"<div class=r><div style='width:340px'>{mono}</div><div style='width:340px'>{brand}</div><div style='width:340px'>{rev}</div></div>"
            f"<div class=r><div style='width:200px'>{av1}<em>avatar, navy</em></div><div style='width:200px'>{av2}<em>avatar, cream</em></div>"
            f"<div style='width:96px'>{av1}</div><div style='width:48px'>{av1}</div><div style='width:32px'>{av1}</div><div style='width:16px'>{av1}</div>"
            f"<div style='width:64px'>{mono}</div><div style='width:32px'>{mono}</div></div>"
            f"<div class=r>{lock}</div>")
    (OUT / "sheet.html").write_text(html, encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1280, "height": 800})
        pg.goto((OUT / "sheet.html").as_uri())
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(OUT / "sheet.png"), full_page=True)
        b.close()
    print("wrote", OUT / "sheet.png")


if __name__ == "__main__":
    main()
