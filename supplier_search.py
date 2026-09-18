#!/usr/bin/env python3
"""supplier_search.py - find real AliExpress suppliers for a lane, with landed prices.

WHY THIS EXISTS: the price gate prices a LANE. It says nothing about whether a supplier fits
inside the budget, and CLAUDE.md is explicit that live landed authority is "a rendered PDP plus a
cart". This does the rendered half: it searches AliExpress with US ship-to, reads real prices and
shipping, and reports which listings actually clear a goods budget.

IT REUSES scrape.py RATHER THAN REIMPLEMENTING IT, for the same reason supplier_check.py does:
the persistent profile that stays captcha-warm, the US ship-to cookies, and the webdriver
masking are already solved there. `has_captcha` matters most: a captcha wall renders a page with
no products, and reporting that as "no suppliers found" is the "0 aspects" costume this repo
keeps paying for. A captcha is a FAILED READ and says so.

SORTED BY ORDERS, not by relevance. Relevance surfaces promoted junk; order count surfaces what
people actually buy, which is the same question the Terapeak read answers on eBay.

**THE CARD PRICE IS NOT THE LANDED COST, AND THE GAP CAN BE 4x. MEASURED 2026-09-18, DO NOT
TRUST THIS TOOL'S PRICE COLUMN WITHOUT A PDP READ.** Two trekking-pole listings were checked
against their product pages on the same run:
  - BISINNA 3256808875304084: card said **$9.28**, product page said **$37.10**.
  - Naturehike 3256807506806248: card said **$9.55**, product page said **$14.03**, and its
    variants show the price is for 1PCS, with the 2PCS options priced above it.
**AND THE MECHANISM IS NOW KNOWN, which is what makes the trap predictable instead of just
repeated.** On 2026-09-18 the fishing pliers card read **$3.44** against a page price of
**$6.66**, and the page's own promo figure was **$3.33**. So the card was quoting a
**NEW-USER DISCOUNT**, not the price anyone will pay. Any card row that looks too cheap is a
discount or a variant, and the page will say which. **Assume a card price is the promotional
floor until a page read says otherwise.**
So a card price can be a first-order discount, a different variant, or a single unit of a pair.
The lane it was measured against had a goods budget of $11.66, and on the CARD price both looked
buildable while on the PAGE neither was. **Use this tool to find CANDIDATES and to rank them.
Then read the product page, and confirm at a cart.** It is a shortlist generator, never a cost.
  - The one case where the card WAS accurate: kayak seat 3256806944049999 read $17.98 on the card
    and $17.98 on the page. So the column is not always wrong, which is exactly why it cannot be
    trusted without checking: a wrong number and a right one look identical in the table.

SAFE BY DEFAULT. Read-only, no account, no cart, no purchase.

**THE PAGE READ IS NOW ONE COMMAND AND IT IS CHEAP.** `_probe_supplier_raw.py <id>` prints the
rendered title, price and variant list, and `_probe_shipping.py <id>` prints the shipping line
(which this tool does NOT report: it emits `free_ship: false, ship_cost: null` for items whose
page says FREE SHIPPING, so "not mentioned" and "not charged" look identical here). Both need
the profile captcha-warm, which is one HEADED run of `scrape.py`. Measured 2026-09-18: after
that one solve, every later read came back clean and headless.

USAGE
    python supplier_search.py "kayak seat" --budget 20.58
    python supplier_search.py "kayak seat" --budget 20.58 --headless

NO em dashes anywhere (project rule).
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent

# AliExpress titles carry non-breaking hyphens and other Unicode punctuation that cp1252 (the
# default Windows console encoding) cannot encode. Without this the script CRASHES partway through
# printing a table, which means it prints real results and then dies: worse than useless, because
# the partial table looks complete. errors="replace" keeps the run alive and shows a marker
# instead of silently dropping the character.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# A kayak seat, a life vest or a pair of trekking poles cannot cost this little. Prices below it
# are the CHEAPEST VARIANT of a multi-variant listing (a single clip, a strap, a sample), not the
# product the lane is about. They are marked rather than dropped, so the reading is visible.
SUSPECT_LOW = 5.00


def search_url(q, ship_to="US", sort="total_tranpro_desc", page=1):
    """AliExpress search URL, US storefront, sorted by orders."""
    import urllib.parse
    slug = urllib.parse.quote_plus(q).replace("+", "-")
    return (f"https://www.aliexpress.us/w/wholesale-{slug}.html"
            f"?shipTo={ship_to}&SortType={sort}&page={page}")


def open_ctx(headless):
    import scrape
    from playwright.sync_api import sync_playwright
    pw = sync_playwright().start()
    ctx = pw.chromium.launch_persistent_context(
        scrape.PROFILE_DIR, headless=headless, user_agent=scrape.UA,
        locale="en-US", viewport={"width": 1400, "height": 950},
        args=["--disable-blink-features=AutomationControlled"],
    )
    ctx.add_cookies(scrape.US_COOKIES)
    ctx.add_init_script(
        "Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    return pw, ctx


def parse_cards(page):
    """Pull (title, price, orders, shipping) from the search result cards.

    CARD MARKUP IS UNSTABLE, so several selectors are tried and the count is reported. What is
    NOT guessed is the money: a card with no parseable price is dropped rather than defaulted,
    because a defaulted price is a wrong number wearing a real one's clothes.
    """
    cards = page.query_selector_all(
        "a[href*='/item/'], div[class*='search-item-card-wrapper'], "
        "div[class*='product-card'], .card--out-wrapper")
    out, seen = [], set()
    for c in cards:
        try:
            txt = c.inner_text() or ""
        except Exception:
            continue
        if not txt.strip():
            continue
        href = c.get_attribute("href") or ""
        m = re.search(r"/item/(\d+)", href)
        if not m:
            continue
        pid = m.group(1)
        if pid in seen:
            continue
        seen.add(pid)

        # Price: the first "$N.NN" in the card. AliExpress prints a range for multi-variant
        # listings, so the LOW end is taken and that is stated, not silently assumed.
        prices = [float(x.replace(",", ""))
                  for x in re.findall(r"\$\s?([\d,]+\.\d{2})", txt)]
        if not prices:
            continue

        orders = None
        om = re.search(r"([\d,]+)\+?\s*sold", txt, re.I)
        if om:
            orders = int(om.group(1).replace(",", ""))

        ship_free = bool(re.search(r"free shipping", txt, re.I))
        ship_cost = None
        sm = re.search(r"shipping[^\d$]*\$\s?([\d,]+\.\d{2})", txt, re.I)
        if sm:
            ship_cost = float(sm.group(1).replace(",", ""))

        title = txt.strip().split("\n")[0][:110]
        out.append({
            "id": pid,
            "title": title,
            "price_low": min(prices),
            "price_high": max(prices),
            "orders": orders,
            "free_ship": ship_free,
            "ship_cost": ship_cost,
            "url": f"https://www.aliexpress.us/item/{pid}.html?shipTo=US",
        })
    return out


def main():
    import scrape
    args = sys.argv[1:]
    if not args or args[0].startswith("--"):
        print(__doc__)
        return
    query = args[0]
    headless = "--headless" in args
    budget = float(args[args.index("--budget") + 1]) if "--budget" in args else None

    pw, ctx = open_ctx(headless)
    try:
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        url = search_url(query)
        print(f"SEARCH: {query}")
        print(f"  {url}\n")
        page.goto(url, timeout=60000, wait_until="domcontentloaded")
        for _ in range(20):
            if scrape.has_captcha(page) or page.query_selector("a[href*='/item/']"):
                break
            page.wait_for_timeout(1000)
        page.wait_for_timeout(3000)
        for _ in range(3):
            page.mouse.wheel(0, 1600)
            page.wait_for_timeout(900)

        if scrape.has_captcha(page):
            print("  CAPTCHA WALL. This is a FAILED READ, not 'no suppliers found'.")
            print("  Re-run HEADED and solve it once; the profile stays warm.")
            return

        cards = parse_cards(page)
        print(f"  parsed {len(cards)} cards\n")
        if not cards:
            print("  No cards parsed. Check the selectors against the live page before")
            print("  concluding anything about supply.")
            return

        # Persist, so the ids can be pushed through a PDP or cart check without re-scraping.
        # A search that is not saved forces a second run to ask the same question, and the second
        # run can return a different page.
        out = HERE / "product data" / "supplier_search.json"
        prior = []
        if out.exists():
            try:
                import json as _json
                prior = _json.loads(out.read_text(encoding="utf-8"))
            except Exception:
                prior = []
        prior = [x for x in prior if x.get("query") != query]
        prior.append({"query": query, "budget": budget, "ts": __import__("time").time(),
                      "cards": cards})
        import json as _json
        out.write_text(_json.dumps(prior, indent=2) + "\n", encoding="utf-8")
        print(f"  saved to {out}\n")

        if budget is not None:
            print(f"  BUDGET ${budget:.2f} for goods (from the lane gate, landed cost must fit)")
            print(f"  {'price':>9} {'+ship':>7} {'total':>8} {'orders':>8}  verdict  title")
            print("  " + "-" * 96)
        else:
            print(f"  {'price':>9} {'orders':>8}  title")
            print("  " + "-" * 96)

        for c in sorted(cards, key=lambda x: -(x["orders"] or 0)):
            ship = 0.0 if c["free_ship"] else (c["ship_cost"] or 0.0)
            total = c["price_low"] + ship
            if budget is not None:
                if c["price_low"] < SUSPECT_LOW:
                    ok = "SUSPECT"  # cheapest variant, not the product
                else:
                    ok = "FITS   " if total <= budget else "over   "
                ship_s = "free" if c["free_ship"] else f"${ship:.2f}"
                print(f"  ${c['price_low']:>8.2f} {ship_s:>7} ${total:>7.2f} "
                      f"{c['orders'] or 0:>8}  {ok}  {c['title'][:52]}")
            else:
                print(f"  ${c['price_low']:>8.2f} {c['orders'] or 0:>8}  {c['title'][:60]}")

        print(f"\n  SUSPECT = under ${SUSPECT_LOW:.2f}, which is the cheapest VARIANT of a")
        print("  multi-variant listing rather than the product the lane is about.")
        print("  NOTE: price_low is the CHEAPEST VARIANT, often the smallest size or a single")
        print("  unit rather than the one worth buying. The cart is still authority.")
        print("  WARNING: a card price can be 4x BELOW the product page. BISINNA trekking poles")
        print("  read $9.28 here and $37.10 on the page, same run. READ THE PDP before")
        print("  treating any row as buildable.")
    finally:
        ctx.close()
        pw.stop()


if __name__ == "__main__":
    main()
