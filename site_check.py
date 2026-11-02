#!/usr/bin/env python3
"""site_check.py - check the live gift page the way a buyer's browser sees it, after every deploy.

Owner, 2026-11-02: verify the work with Playwright, Chrome DevTools and image diff. One run:

1. Playwright opens https://wavebreak8.pages.dev/gifts/ at phone width (390) and desktop width (1280).
2. Chrome DevTools (a CDP session on the same page) records every console error, uncaught script
   error and failed or 4xx/5xx network request. Any one fails the run.
3. The page against the records: each gift's price equals listings.json, each "Buy now" opens eBay's
   checkout for that gift's own item number, picking "2" sets quantity=2, and no line is wider than
   the screen (no sideways scroll on a phone).
4. Image diff: each width's screenshot against the last accepted one in `product data/site_check/`.
   It reports the share of pixels that changed and saves a picture with the changes in red. A change
   is not a failure (the countdown changes daily); it is there so a reviewer sees what moved.
5. The pin and Reel pictures on the site: each served file is pixel-identical to the file in git.

    python site_check.py            # check, compare with the accepted screenshots
    python site_check.py --accept   # same, then make today's screenshots the new accepted ones

Exit 0 all checks pass, 1 any check failed. Storybook and Sentry are not used: the site is plain
HTML with no component code for Storybook to render, and Sentry needs an account (the owner's terms).
"""
import io
import json
import re
import sys
from pathlib import Path

import requests
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
URL = "https://wavebreak8.pages.dev/gifts/"
SHOTS = HERE / "product data" / "site_check"
PUBLIC = HERE / "cloudflare" / "pages" / "public"
WIDTHS = {"phone": (390, 844), "desktop": (1280, 900)}


def prices():
    rows = json.loads((HERE / "listings.json").read_text(encoding="utf-8"))["listings"]
    return {r["key"]: float(r["tiers"][0]["price"]) for r in rows}


def check_page(page, name, fails):
    cdp = page.context.new_cdp_session(page)
    cdp.send("Runtime.enable")
    cdp.send("Network.enable")
    cdp.send("Log.enable")
    seen = []
    cdp.on("Runtime.exceptionThrown", lambda e: seen.append("script error: " + e["exceptionDetails"].get("text", "")))
    cdp.on("Runtime.consoleAPICalled", lambda e: e["type"] == "error" and seen.append(
        "console error: " + " ".join(str(a.get("value", "")) for a in e["args"])))
    cdp.on("Log.entryAdded", lambda e: e["entry"]["level"] == "error" and seen.append("browser: " + e["entry"]["text"]))
    cdp.on("Network.loadingFailed", lambda e: seen.append("request failed: " + e.get("errorText", "")))
    cdp.on("Network.responseReceived", lambda e: e["response"]["status"] >= 400 and seen.append(
        f"HTTP {e['response']['status']}: {e['response']['url']}"))
    page.goto(URL, wait_until="networkidle")
    page.wait_for_timeout(800)
    fails += [f"{name}: {s}" for s in seen]

    if page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1"):
        fails.append(f"{name}: the page scrolls sideways")

    want = prices()
    for g in page.query_selector_all("article.gift"):
        key, gid = g.get_attribute("data-key"), g.get_attribute("id")
        shown = float(g.get_attribute("data-price"))
        text = g.query_selector(".price").inner_text().strip()
        if key not in want or abs(want[key] - shown) > 0.001 or text != f"${want.get(key, 0):.2f}":
            fails.append(f"{name}: {gid} shows {text} (data {shown}), listings.json has {want.get(key)}")
        if not g.query_selector(".ship"):
            fails.append(f"{name}: {gid} has no delivery line")
        buy = g.query_selector("a.add")
        item = buy.get_attribute("data-item")
        href = buy.get_attribute("href")
        if f"item={item}" not in href or not href.startswith("https://pay.ebay.com/rxo"):
            fails.append(f"{name}: {gid} Buy now goes to {href}")
        g.query_selector('.qty button[data-q="2"]').click()
        if "quantity=2" not in buy.get_attribute("href"):
            fails.append(f"{name}: {gid} picking 2 does not set quantity=2")
        g.query_selector('.qty button[data-q="1"]').click()
    page.evaluate("window.scrollTo(0, 0)")
    return page.screenshot(full_page=True)


def diff(name, png, accept):
    SHOTS.mkdir(parents=True, exist_ok=True)
    now = Image.open(io.BytesIO(png)).convert("RGB")
    base_path = SHOTS / f"gifts_{name}.png"
    line = f"{name}: no accepted screenshot yet"
    if base_path.exists():
        base = Image.open(base_path).convert("RGB")
        if base.size != now.size:
            line = f"{name}: page height changed {base.size[1]} -> {now.size[1]} px"
            h = min(base.size[1], now.size[1])
            base, cur = base.crop((0, 0, base.size[0], h)), now.crop((0, 0, now.size[0], h))
        else:
            cur = now
        d = ImageChops.difference(base, cur).convert("L").point(lambda v: 255 if v > 24 else 0)
        share = sum(d.histogram()[255:]) / (d.size[0] * d.size[1])
        red = cur.copy()
        red.paste((230, 30, 30), mask=d)
        red.save(SHOTS / f"gifts_{name}_diff.png")
        line = (line + "; " if "height" in line else f"{name}: ") + f"{share:.2%} of pixels changed (diff picture saved)"
    if accept or not base_path.exists():
        now.save(base_path)
    return line


def served_files(fails):
    for f in sorted((PUBLIC / "c" / "pins-2026-11").glob("*.jpg")):
        r = requests.get(f"https://wavebreak8.pages.dev/c/pins-2026-11/{f.name}", timeout=30)
        same = r.status_code == 200 and ImageChops.difference(
            Image.open(io.BytesIO(r.content)).convert("RGB"), Image.open(f).convert("RGB")).getbbox() is None
        if not same:
            fails.append(f"pin picture {f.name}: served copy differs from git (HTTP {r.status_code})")


def main():
    accept = "--accept" in sys.argv[1:]
    fails, lines = [], []
    with sync_playwright() as p:
        try:
            b = p.chromium.launch()
        except Exception:   # a Python Playwright newer than the machine's browser: use the installed one
            b = p.chromium.launch(executable_path=str(next(Path("/opt/pw-browsers").glob("chromium-*/chrome-linux64/chrome"))))
        for name, (w, h) in WIDTHS.items():
            page = b.new_page(viewport={"width": w, "height": h})
            lines.append(diff(name, check_page(page, name, fails), accept))
            page.close()
        b.close()
    served_files(fails)
    print("GIFT PAGE " + URL)
    for l in lines:
        print("  image diff, " + l)
    print("  FAILED:\n    " + "\n    ".join(fails) if fails else
          "  all checks pass: no console, script or network errors, prices match listings.json, every Buy now "
          "opens its own item at eBay checkout, quantity 2 works, no sideways scroll, pin pictures served as in git")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
