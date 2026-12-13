"""Reference logos for taste, not for use: screenshots of public brand header logos on one sheet.

Run: python -I brand/upagain/logo/make_refs.py
Visits public home pages only, no sign-in. Writes refs/NN-name.png, refs/sheet.png.
These are other brands' marks, kept as a private taste reference. Never publish or ship them.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "refs"

BRANDS = [
    ("Wild One", "https://www.wildone.com"), ("Maev", "https://www.meetmaev.com"),
    ("Sundays for Dogs", "https://www.sundaysfordogs.com"), ("Native Pet", "https://www.nativepet.com"),
    ("The Farmers Dog", "https://www.thefarmersdog.com"), ("Ollie", "https://www.ollie.com"),
    ("Orvis", "https://www.orvis.com"), ("Bark", "https://www.bark.co"),
    ("Parachute", "https://www.parachutehome.com"), ("Brooklinen", "https://www.brooklinen.com"),
    ("Casper", "https://casper.com"), ("Cozy Earth", "https://cozyearth.com"),
    ("Bombas", "https://bombas.com"), ("Allbirds", "https://www.allbirds.com"),
    ("Aesop", "https://www.aesop.com"), ("Headspace", "https://www.headspace.com"),
    ("Calm", "https://www.calm.com"), ("Warby Parker", "https://www.warbyparker.com"),
    ("Everlane", "https://www.everlane.com"), ("Away", "https://www.awaytravel.com"),
    ("Our Place", "https://fromourplace.com"), ("Burrow", "https://burrow.com"),
    ("Floyd", "https://floydhome.com"), ("Public Goods", "https://www.publicgoods.com"),
    ("Mailchimp", "https://mailchimp.com"), ("Oatly", "https://www.oatly.com"),
    ("Kinfolk", "https://kinfolk.com"), ("Glossier", "https://www.glossier.com"),
    ("Le Creuset", "https://www.lecreuset.com"), ("Barbour", "https://www.barbour.com"),
    ("Patagonia", "https://www.patagonia.com"), ("L.L.Bean", "https://www.llbean.com"),
]

SELECTORS = [
    'header a[href="/"] svg', 'header a[href="/"] img', 'a[href="/"] svg', 'a[href="/"] img',
    '[class*="logo" i] svg', '[class*="logo" i] img', 'header svg', 'header img',
]

FIND = """
(sels) => {
  for (const s of sels) {
    for (const el of document.querySelectorAll(s)) {
      const r = el.getBoundingClientRect();
      if (r.width > 50 && r.height > 12 && r.width < 520 && r.height < 160 && r.top >= 0 && r.top < 260) {
        return {x: r.x, y: r.y, w: r.width, h: r.height};
      }
    }
  }
  return null;
}
"""


def grab(pg, name, url, path):
    pg.goto(url, wait_until="domcontentloaded", timeout=20000)
    pg.wait_for_timeout(2500)
    box = pg.evaluate(FIND, SELECTORS)
    if not box:
        return False
    pad = 14
    clip = {"x": max(box["x"] - pad, 0), "y": max(box["y"] - pad, 0),
            "width": box["w"] + 2 * pad, "height": box["h"] + 2 * pad}
    pg.screenshot(path=str(path), clip=clip)
    return True


def main():
    OUT.mkdir(exist_ok=True)
    from playwright.sync_api import sync_playwright
    done, failed = [], []
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 1366, "height": 800}, device_scale_factor=2)
        for i, (name, url) in enumerate(BRANDS, 1):
            path = OUT / f"{i:02d}.png"
            pg = ctx.new_page()
            try:
                if grab(pg, name, url, path):
                    done.append((i, name))
                else:
                    failed.append(name)
            except Exception as e:
                failed.append(f"{name} ({type(e).__name__})")
            finally:
                pg.close()
        cells = "".join(
            f'<div class="c"><span>{i}</span><div class="im"><img src="{i:02d}.png"></div><em>{n}</em></div>'
            for i, n in done)
        html = ("<!doctype html><meta charset=utf-8><style>"
                "body{margin:0;padding:20px;background:#eee;font-family:Arial,sans-serif;width:1260px}"
                ".g{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}"
                ".c{position:relative;background:#fff;border:1px solid #ccc;height:150px}"
                ".c span{position:absolute;left:6px;top:4px;font-size:14px;font-weight:700;color:#c00}"
                ".c em{position:absolute;left:8px;bottom:5px;font-size:11px;color:#666;font-style:normal}"
                ".im{height:120px;display:flex;align-items:center;justify-content:center;padding:14px 10px 0}"
                ".im img{max-width:100%;max-height:100px;object-fit:contain}"
                f"</style><div class=g>{cells}</div>")
        sheet = OUT / "sheet.html"
        sheet.write_text(html, encoding="utf-8")
        pg = ctx.new_page()
        pg.set_viewport_size({"width": 1300, "height": 800})
        pg.goto(sheet.as_uri())
        pg.wait_for_timeout(500)
        pg.screenshot(path=str(OUT / "sheet.png"), full_page=True)
        b.close()
    print("ok:", len(done), "failed:", failed)


if __name__ == "__main__":
    main()
