#!/usr/bin/env python3
"""scrape.py - Wavebreak8 AliExpress product scraper.

Paste an AliExpress product URL (or a Windows .url shortcut) -> product.json
ready for list.py.

HOW IT WORKS (and why)
----------------------
AliExpress serves a reCAPTCHA ("We need to check if you are a robot") to fresh
automated browsers (spec bug #6). Behind that captcha, the product body is a
client-side React render, so title/price/variations don't exist in the initial
HTML. Two facts make this tractable:

  1. The image gallery IS in the server HTML, in `window._d_c_.DCData` - full-res
     and region-independent. So "no manual image download" always works, even
     if the captcha is up.
  2. A *persistent* browser profile that has solved the captcha once stays
     trusted for a while. The spec keeps a human approving each product anyway,
     so: run headed, solve the captcha by hand the first time, and the profile
     is reused on later runs.

So this script: launches a persistent, headed Chromium; if a captcha is shown it
waits for you to solve it; then reads the product API JSON the page fetches. The
gallery is always taken from DCData.

Usage:
    python scrape.py "https://www.aliexpress.us/item/3256809366609092.html"
    python scrape.py "Aliexpress suppliers/Snorkel keeper clip.url" -o keeper.json
    python scrape.py <url> --headless        # only once the profile is warm
    python scrape.py <url> --gallery-only     # skip captcha, just get images

Spec bugs handled:
  #1 .jpeg gallery      -> IMG_EXT includes jpeg; source is DCData, not a regex
  #2 recommendation carousels -> gallery comes from DCData.imagePathList, not DOM
  #3 lazy-load          -> wait + scroll before reading
  #4 swatch CDN differs -> variations pulled from product API, mapped by color
  #5 size suffixes      -> clean_image_url() strips _220x220q75.jpg_.avif
  #6 bot / captcha      -> persistent profile + headed captcha-wait
  #7 region redirect    -> US region cookie; non-US flagged, not fatal
"""

import argparse
import json
import re
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

IMG_EXT = r"(?:jpg|jpeg|png|webp)"
CLEAN_RE = re.compile(r"^(.*?\." + IMG_EXT + r")", re.I)

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")

PROFILE_DIR = str(Path(__file__).parent / ".ae_profile")

US_COOKIES = [
    {"name": "aep_usuc_f",
     "value": "site=usa&c_tld=us&region=US&b_locale=en_US&x_alimid=",
     "domain": ".aliexpress.us", "path": "/"},
    {"name": "aep_usuc_f",
     "value": "site=glo&c_tld=com&region=US&b_locale=en_US&x_alimid=",
     "domain": ".aliexpress.com", "path": "/"},
]


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def read_url(arg: str) -> str:
    p = Path(arg)
    if p.suffix.lower() == ".url" and p.exists():
        for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.upper().startswith("URL="):
                return line[4:].strip()
        sys.exit(f"No URL= line in {arg}")
    if arg.lower().startswith("http"):
        return arg
    sys.exit(f"Not a URL or .url file: {arg}")


def clean_image_url(u: str) -> str:
    """ae01.alicdn.com/kf/Sxxx.jpg_220x220q75.jpg_.avif -> .../Sxxx.jpg"""
    if not u:
        return u
    if u.startswith("//"):
        u = "https:" + u
    m = CLEAN_RE.match(u)
    return m.group(1) if m else u


def deep_find(obj, key):
    """First value for `key` anywhere in a nested dict/list, else None."""
    stack = [obj]
    while stack:
        cur = stack.pop()
        if isinstance(cur, dict):
            if key in cur:
                return cur[key]
            stack.extend(cur.values())
        elif isinstance(cur, list):
            stack.extend(cur)
    return None


def deep_find_all(obj, key):
    """All values for `key` anywhere in a nested structure."""
    out, stack = [], [obj]
    while stack:
        cur = stack.pop()
        if isinstance(cur, dict):
            if key in cur:
                out.append(cur[key])
            stack.extend(cur.values())
        elif isinstance(cur, list):
            stack.extend(cur)
    return out


def extract_dcdata(html):
    """Pull window._d_c_.DCData = {...} (holds the gallery) from server HTML."""
    key = "window._d_c_.DCData = "
    i = html.find(key)
    if i < 0:
        return None
    start = html.find("{", i)
    depth = j = 0
    j = start
    instr = esc = False
    while j < len(html):
        c = html[j]
        if instr:
            esc = (c == "\\" and not esc)
            if c == '"' and not esc:
                instr = False
        elif c == '"':
            instr = True
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                try:
                    return json.loads(html[start:j + 1])
                except json.JSONDecodeError:
                    return None
        j += 1
    return None


# --------------------------------------------------------------------------- #
# Parse the product API JSON (fetched after the captcha clears) for title /
# price / variations. AliExpress uses a componentised schema; we search by key
# rather than fixed paths so a layout tweak doesn't break us.
# --------------------------------------------------------------------------- #
def parse_product_api(api):
    result = {"title": "", "price": None, "priceText": "", "variations": []}

    subject = deep_find(api, "subject")
    if subject:
        result["title"] = subject

    # price: try common fields, keep the first sane number/string
    for k in ("formatedActivityPrice", "formatedPrice", "salePrice",
              "minActivityAmount", "minAmount"):
        v = deep_find(api, k)
        if isinstance(v, dict):
            if v.get("formatedAmount"):
                result["priceText"] = v["formatedAmount"]
            if v.get("value") is not None and result["price"] is None:
                result["price"] = v["value"]
        elif isinstance(v, str) and not result["priceText"]:
            result["priceText"] = v
        elif isinstance(v, (int, float)) and result["price"] is None:
            result["price"] = v

    # variations: any property list whose name is Color
    for plist in deep_find_all(api, "productSKUPropertyList"):
        if not isinstance(plist, list):
            continue
        for prop in plist:
            name = str(prop.get("skuPropertyName", "")).lower()
            if not re.search(r"colou?r", name):
                continue
            for v in prop.get("skuPropertyValues", []):
                img = v.get("skuPropertyImagePath", "")
                result["variations"].append({
                    "color": v.get("propertyValueDisplayName")
                             or v.get("propertyValueName", ""),
                    "imageUrl": clean_image_url(img),
                })
    return result


def has_captcha(page):
    """True while the anti-bot gate is up. Checks the reCAPTCHA/slider iframe
    and known punish text - no body-length guard (footer text is long)."""
    try:
        return page.evaluate(r"""() => {
          if (document.querySelector(
              'iframe[src*="recaptcha"], iframe[title*="recaptcha" i], '
              + 'iframe[src*="captcha"], #baxia-punish, .nc_wrapper, '
              + '#nc, .baxia-dialog, [class*="captcha" i]'))
            return true;
          const t = (document.body && document.body.innerText || '').toLowerCase();
          return /not a robot|verify to continue|_____tmd_____|滑动验证|机器人|拖动/.test(t);
        }""")
    except Exception:
        return False


def product_ready(page):
    """True once the product body has rendered. The product title is NOT in an
    <h1> (that's the site logo); detect the price node or the SKU block instead."""
    try:
        return page.evaluate(r"""() =>
          !!document.querySelector('[class*="price-default--current" i], [class*="sku--wrap" i], [class*="sku-item" i]')
        """)
    except Exception:
        return False


# --------------------------------------------------------------------------- #
# Main scrape
# --------------------------------------------------------------------------- #
def scrape(url, headless, gallery_only, captcha_wait_s=180):
    captured = {"api": None}

    def on_response(resp):
        if captured["api"] is not None:
            return
        u = resp.url
        if not any(x in u for x in ("mtop", "acs.", "/pdp", "detail", "queryItem")):
            return
        try:
            body = resp.text()
        except Exception:
            return
        if any(m in body for m in ("productSKUPropertyList", "skuPropertyImagePath",
                                   '"subject"', "priceComponent")):
            try:
                captured["api"] = json.loads(body)
            except json.JSONDecodeError:
                captured["api"] = None

    with sync_playwright() as pw:
        ctx = pw.chromium.launch_persistent_context(
            PROFILE_DIR,
            headless=headless,
            user_agent=UA,
            locale="en-US",
            viewport={"width": 1366, "height": 900},
            args=["--disable-blink-features=AutomationControlled"],
        )
        ctx.add_cookies(US_COOKIES)
        ctx.add_init_script(
            "Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.on("response", on_response)

        try:
            page.goto(url, wait_until="domcontentloaded", timeout=45000)
        except PWTimeout:
            ctx.close()
            sys.exit("Timeout loading page. Network or bot block?")

        region_ok = ("he.aliexpress" not in page.url
                     and "shipto=il" not in page.url.lower())

        # Gallery: from server HTML, captcha or not.
        html = page.content()
        dc = extract_dcdata(html) or {}
        gallery = [clean_image_url(u) for u in (dc.get("imagePathList") or [])]

        title = price = price_text = ""
        price_promo = ""
        variations = []
        is_choice = False
        captcha_hit = has_captcha(page)

        if not gallery_only:
            if captcha_hit and headless:
                ctx.close()
                sys.exit(
                    "reCAPTCHA shown. Re-run headed to solve it once:\n"
                    f'  python scrape.py "{url}" -o {ARGS_OUT}\n'
                    "The profile is then trusted for later runs. "
                    "(Gallery-only works headless: add --gallery-only.)")
            if captcha_hit:
                print("reCAPTCHA detected - solve it in the browser window. "
                      f"Waiting up to {captcha_wait_s}s...")

            # Poll until the product body renders (covers both the captcha-solve
            # wait and normal CSR hydration). Scroll to nudge lazy sections.
            deadline = time.time() + captcha_wait_s
            while time.time() < deadline and not product_ready(page):
                if has_captcha(page):
                    time.sleep(2)
                    continue
                page.mouse.wheel(0, 300)
                time.sleep(1.5)
            if not product_ready(page):
                print("WARNING: product body never rendered "
                      "(captcha unsolved or blocked). Gallery still captured.")

            # Re-read gallery in case DCData was absent pre-solve.
            if not gallery:
                dc = extract_dcdata(page.content()) or {}
                gallery = [clean_image_url(u) for u in (dc.get("imagePathList") or [])]

            # Prefer the product API JSON if we captured it.
            if captured["api"]:
                parsed = parse_product_api(captured["api"])
                title = parsed["title"]
                price = parsed["price"]
                price_text = parsed["priceText"]
                variations = parsed["variations"]

            # DOM extraction - ONLY when the product body actually rendered.
            if product_ready(page):
                dom = page.evaluate(r"""() => {
                  // Title lives in <title>, suffixed ' - AliExpress <id>'.
                  const title = (document.title || '')
                    .replace(/\s*-\s*AliExpress.*$/i, '').trim();

                  // AliExpress shows a big 'new-user' promo (price-default--current,
                  // e.g. $0.99) over the real price (price-default--original).
                  // Use ORIGINAL as the reference price; keep promo separately.
                  const cur = document.querySelector('[class*="price-default--current" i]');
                  const orig = document.querySelector('[class*="price-default--original" i]');
                  const promo = cur ? cur.innerText.trim() : '';
                  const price = (orig ? orig.innerText.trim() : '') || promo;
                  const priceOrig = promo;  // the discounted/new-user price, for reference

                  // Color swatches: imgs inside the SKU block. alt = color name.
                  const seen = {}; const sw = [];
                  for (const el of document.querySelectorAll('[class*="sku" i]')) {
                    for (const img of el.querySelectorAll('img[alt]')) {
                      const color = (img.alt || '').trim();
                      const src = img.src || '';
                      if (!color || !/alicdn|ae-pic/.test(src) || seen[color]) continue;
                      seen[color] = 1;
                      sw.push({color, imageUrl: src});
                    }
                  }
                  // Choice program badge: the 'choiceTag' store badge or the
                  // 'choice-mind' promo box. Choice = free ship on $10+ carts
                  // (cross-seller) + consolidated fulfilment -> matters for kits.
                  const isChoice = !!document.querySelector(
                    '[class*="choiceTag" i], [class*="choice-mind" i]');

                  return {title, price, priceOrig, swatches: sw, isChoice};
                }""")
                if not title:
                    title = dom["title"]
                if not price_text:
                    price_text = dom["price"]
                price_promo = dom.get("priceOrig", "")
                is_choice = bool(dom.get("isChoice"))
                if not variations and dom["swatches"]:
                    for s in dom["swatches"]:
                        variations.append({
                            "color": s["color"],
                            "imageUrl": clean_image_url(s["imageUrl"]),
                        })

        final_url = page.url
        ctx.close()

    return {
        "sourceUrl": url,
        "resolvedUrl": final_url,
        "region": "US" if region_ok else "IL",
        "priceIsUS": region_ok,
        "captchaEncountered": captcha_hit,
        "title": (title or "").strip(),
        "description": "",
        "aspects": {},
        "listingPrice": price,
        "listingPriceText": price_text or price,
        "listingPricePromo": price_promo,
        "isChoice": is_choice,
        "imageUrls": gallery,
        "variesBy": "Color" if variations else None,
        "variations": variations,
    }


ARGS_OUT = "product.json"


def main():
    global ARGS_OUT
    ap = argparse.ArgumentParser(description="AliExpress -> product.json scraper")
    ap.add_argument("url", help="AliExpress product URL or a .url shortcut file")
    ap.add_argument("-o", "--out", default="product.json", help="output JSON path")
    ap.add_argument("--headless", action="store_true",
                    help="run without a window (only after the profile is warm)")
    ap.add_argument("--gallery-only", action="store_true",
                    help="skip captcha/product API; just pull gallery images")
    args = ap.parse_args()
    ARGS_OUT = args.out

    url = read_url(args.url)
    product = scrape(url, headless=args.headless, gallery_only=args.gallery_only)

    # Don't clobber prior work on re-scrape: a scored file keeps its "score"
    # block, and a flaky empty render never overwrites a good saved title.
    outp = Path(args.out)
    if outp.exists():
        try:
            old = json.loads(outp.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            old = {}
        if "score" in old:
            product["score"] = old["score"]
        if not product["title"] and old.get("title"):
            product["title"] = old["title"]
            print("NOTE: render gave no title; kept saved title.")

    outp.write_text(json.dumps(product, indent=2, ensure_ascii=False),
                    encoding="utf-8")

    print(f"Title      {product['title'][:70] or '(none)'}")
    note = "" if product["priceIsUS"] else f"  (NON-US {product['region']}, price unreliable)"
    print(f"Price      {product['listingPriceText'] or product['listingPrice'] or '(none)'}{note}")
    print(f"Gallery    {len(product['imageUrls'])} images")
    print(f"Variations {len(product['variations'])}"
          + (f" (by {product['variesBy']})" if product["variesBy"] else ""))
    print(f"Choice     {'yes' if product['isChoice'] else 'no'}")
    if not product["imageUrls"]:
        print("WARNING: no gallery images - check the page manually.")
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
