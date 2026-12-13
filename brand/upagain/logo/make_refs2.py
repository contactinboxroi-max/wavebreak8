"""Reference sheet 2: abstract animal and dog marks, for the owner to say what level of abstraction they mean.

Run: python -I brand/upagain/logo/make_refs2.py   Writes refs2/sheet.png
Screenshots the logo from each brand's Wikipedia infobox. Private taste reference only, never ship.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "refs2"

PAGES = [
    ("Rover", "Rover.com"), ("Wag!", "Wag!"), ("Greyhound", "Greyhound_Lines"), ("Hush Puppies", "Hush_Puppies"),
    ("HMV", "HMV"), ("Chewy", "Chewy,_Inc."), ("Petco", "Petco"), ("PetSmart", "PetSmart"),
    ("WWF", "World_Wide_Fund_for_Nature"), ("Duolingo", "Duolingo"), ("Evernote", "Evernote"), ("Lacoste", "Lacoste"),
    ("Puma", "Puma_(brand)"), ("Firefox", "Firefox"), ("Hootsuite", "Hootsuite"), ("Peugeot", "Peugeot"),
]

FIND = """
() => {
  for (const img of document.querySelectorAll('table.infobox img, .infobox-image img')) {
    const r = img.getBoundingClientRect();
    if (img.naturalWidth > 40 && r.width > 40 && r.height > 30) return true;
  }
  return false;
}
"""


def main():
    OUT.mkdir(exist_ok=True)
    from playwright.sync_api import sync_playwright
    done, failed = [], []
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 1280, "height": 900}, device_scale_factor=2)
        for i, (name, title) in enumerate(PAGES, 1):
            pg = ctx.new_page()
            path = OUT / f"{i:02d}.png"
            try:
                pg.goto(f"https://en.wikipedia.org/wiki/{title}", wait_until="domcontentloaded", timeout=25000)
                pg.wait_for_timeout(1200)
                el = None
                for img in pg.query_selector_all("table.infobox img, .infobox-image img"):
                    bb = img.bounding_box()
                    if bb and bb["width"] > 40 and bb["height"] > 30:
                        el = img
                        break
                if el:
                    el.screenshot(path=str(path))
                    done.append((i, name))
                else:
                    failed.append(name)
            except Exception as e:
                failed.append(f"{name} ({type(e).__name__})")
            finally:
                pg.close()
        cells = "".join(
            f'<div class="c"><span>{i}</span><div class="im"><img src="{i:02d}.png"></div><em>{n}</em></div>' for i, n in done)
        html = ("<!doctype html><meta charset=utf-8><style>body{margin:0;padding:20px;background:#eee;font-family:Arial;width:1200px}"
                ".g{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}.c{position:relative;background:#fff;border:1px solid #ccc;height:210px}"
                ".c span{position:absolute;left:6px;top:4px;font-size:14px;font-weight:700;color:#c00}"
                ".c em{position:absolute;left:8px;bottom:5px;font-size:11px;color:#666;font-style:normal}"
                ".im{height:180px;display:flex;align-items:center;justify-content:center;padding:14px 10px 0}"
                ".im img{max-width:90%;max-height:150px;object-fit:contain}</style>"
                f"<div class=g>{cells}</div>")
        (OUT / "sheet.html").write_text(html, encoding="utf-8")
        pg = ctx.new_page()
        pg.set_viewport_size({"width": 1240, "height": 800})
        pg.goto((OUT / "sheet.html").as_uri())
        pg.wait_for_timeout(600)
        pg.screenshot(path=str(OUT / "sheet.png"), full_page=True)
        b.close()
    print("ok:", len(done), "failed:", failed)


if __name__ == "__main__":
    main()
