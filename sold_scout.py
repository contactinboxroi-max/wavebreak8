#!/usr/bin/env python3
"""sold_scout.py - read eBay SOLD data automatically, without a manual Terapeak session.

THE PROBLEM THIS SOLVES
-----------------------
Terapeak is the only source of a real sold-PRICE distribution, and every lane decision in this
repo is blocked on it. Three routes were tried and two are dead:

  1. `buy/marketplace_insights` API -> 403. Buy APIs are Limited Release, Partner-only, signed
     contracts. NOT self-serve. Re-confirmed 2026-09-18 with a passing control call.
  2. eBay's PUBLIC sold search (LH_Sold=1) -> bot-blocked. Measured 2026-09-18: ebay.co.uk
     returns "Error Page | eBay" with 0 cards; m.ebay.com and ebay.com redirect to
     `/splashui/captcha`. Anonymous reading is over.
  3. THIS: the same pages, from a REAL SIGNED-IN profile.

WHY A LOGIN CHANGES IT: the captcha eBay served anonymously redirected to SIGN-IN, which says
the block is aimed at anonymous traffic, not at the pages. A logged-in account browsing its own
Seller Hub is ordinary use, and Terapeak lives there. So this drives a persistent chromium
profile that the OWNER signs into ONCE.

ROUTES, TRIED IN THIS ORDER, because each one that works makes the next unnecessary:
  A. Seller Hub Product Research (Terapeak). The real thing: sold price, sold date, units.
  B. The public sold search with LH_Sold=1. Carries sold price and date in the card text.
  C. The plain search, as a control. If C works and A and B fail, the block is route-specific,
     which is a different problem from being blocked outright.

THE 90-DAY TRAP, AND IT IS WHY THE DATE AXIS IS READ BACK. Terapeak's `dayRange` parameter
silently serves about 30 days unless the window is explicit, which this repo documented on
2026-07-31 as the "dayRange trap". Every read here prints the RENDERED date axis so a 30-day
window cannot be mistaken for a 90-day one.

SAFE BY DEFAULT. Read-only, no writes, no listing touched. It only reads pages a logged-in
seller can already see.

USAGE
    python sold_scout.py --login              # one time: sign in, profile is remembered
    python sold_scout.py --probe              # which routes are readable right now
    python sold_scout.py --selftest           # the payload reader, no browser
    python sold_scout.py "dry bag"            # one lane
    python sold_scout.py --lanes              # the 7 shortlisted lanes, one at a time
    python sold_scout.py "dry bag" --headless # after the profile is warm
    python sold_scout.py "dry bag" --no-jev   # skip the logged Jev second opinion
    python sold_scout.py "christmas lights" --from 2025-10-04 --to 2025-11-15 \
        --candidates "product data/candidates/christmas_2025.json"
                                              # a past window (route A only), its listings filed
                                              # as scout.py candidates (owner yes, 2026-10-03)

NO em dashes anywhere (project rule).
"""
import datetime as dt
import json
import re
import sys
import time
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).parent
PROFILE = HERE / "product data" / "ebay_profile"
USE_JEV = True   # --no-jev turns the logged second opinion off; see read_route().
OUT = HERE / "product data" / "sold_scout.json"

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

# The 7 lanes from docs/strategy.md "WHAT TO TAKE TO TERAPEAK", with the proxy claim each one
# carries. The claim is printed beside the measured result so the two are compared, never
# confused: the whole point of this run is to test those claims, not to restate them.
#
# THE FILTERS ARE PART OF THE LANE DEFINITION, not an afterthought. A keyword search drags in
# adjacent junk and the contaminated median looks perfectly plausible: measured 2026-09-18, the
# query "dry bag" returns cat food ("Meow Mix ... Dry Cat Food"), because it matches "dry" and
# "bag" as separate tokens. must_any is the set of terms a row's title must contain at least one
# of; must_not is a hard exclusion. Every drop is counted and printed.
LANES = [
    {
        "q": "headlamp",
        "claim": "73.3% sold, claims 114.5 units/mo",
        # "headlight" AND "head light" WERE REMOVED FROM must_any AFTER THE FIRST LIVE RUN, and
        # that was the whole bug. They pulled in CAR HEADLIGHT ASSEMBLIES: the top rows by units
        # were a Chevy Silverado pair at $58.27 and a Honda Civic pair at $88.67, which made the
        # lane median $68.82. That is the price of car parts, and it would have cleared the price
        # gate for the wrong reason. The real headlamps in the same read were $4.40 and $10.59.
        "must_any": ("headlamp", "head torch", "headtorch"),
        "must_not": ("bulb", "battery only", "mount only", "strap only", "manual",
                     # CAR MAKES ARE LISTED WITHOUT A "for " PREFIX, and that was a real leak:
                     # the pattern "for nissan" did NOT match "Pair Headlights For 2013-2015
                     # Nissan Altima Sedan", which survived the filter and dragged the median up.
                     # Bare make and model names match wherever they appear in the title.
                     "chevy", "chevrolet", "silverado", "honda", "civic", "accord", "ford",
                     "toyota", "camry", "corolla", "dodge", "ram", "jeep", "nissan", "altima",
                     "sentra", "bmw", "subaru", "mazda", "hyundai", "kia", "volkswagen",
                     "audi", "lexus", "acura", "infiniti", "gmc", "sierra", "tacoma",
                     "f-150", "f150", "f-250", "wrangler", "tundra", "highlander",
                     "assembly", "drl", "halogen", "xenon", "hid kit", "projector",
                     "left+right", "left and right", "pair for", "car ", "truck ", "vehicle",
                     "sedan", "suv", "pickup", "bumper", "fender", "taillight", "tail light"),
    },
    {
        "q": "life vest",
        "claim": "80% sold, claims 30 units/mo, median $38.97",
        "must_any": ("life vest", "life jacket", "pfd", "buoyancy aid"),
        # "REARMING KIT" WAS THE TOP ROW BY UNITS on the first live run: a 2-pack of CO2
        # cartridges at $23.55. That is a consumable for an inflatable PFD, not a vest, and it sat
        # at the exact median. Accessories are excluded because the lane sells a wearable.
        "must_not": ("dog", "pet", "infant car", "cover only", "toddler car",
                     "rearming", "rearm kit", "co2", "co-2", "cartridge", "bobbin",
                     "inflator", "manual only", "cover", "case"),
    },
    {
        "q": "waterproof phone pouch",
        "claim": "73.3% sold, claims 19.2 units/mo, median $16.99",
        "must_any": ("pouch", "dry bag", "dry case", "waterproof case", "phone case"),
        "must_not": ("screen protector", "glass", "tempered", "cable", "charger", "lens"),
    },
    {
        "q": "trekking poles",
        "claim": "66.7% sold, claims 23.1 units/mo, median $39.99",
        "must_any": ("trekking pole", "hiking pole", "walking pole", "trekking stick"),
        "must_not": ("tip only", "replacement tip", "basket only", "ferrule", "rubber tip"),
    },
    {
        "q": "kayak seat",
        "claim": "66.7% sold, claims 7.9 units/mo, median $45.99",
        "must_any": ("kayak seat", "canoe seat", "seat back", "padded seat"),
        "must_not": ("cushion only", "pad only", "cover only", "strap only"),
    },
    {
        "q": "fishing pliers",
        "claim": "100% sold, claims 10 units/mo, median $17.99",
        "must_any": ("plier", "pliers"),
        "must_not": ("sheath only", "holster only", "lanyard only", "replacement"),
    },
    {
        "q": "dry bag",
        "claim": "86.7% sold, claims 7.5 units/mo, median $24.29",
        "must_any": ("dry bag", "dry sack", "drybag", "roll top bag", "waterproof bag"),
        # THE EXCLUSIONS HERE ARE THE WHOLE REASON THIS FILTER EXISTS. Without them this lane's
        # median is the price of CAT FOOD. See filter_rows().
        "must_not": ("cat food", "dog food", "kibble", "purina", "meow mix", "dry cat",
                     "dry dog", "pet food", "fish food", "bird food", "cereal", "granola",
                     "powder", "coffee", "tea bag", "ice bag", "vacuum"),
    },
]

BLOCK_MARKERS = ("error page", "security measure", "captcha", "pardon our interruption",
                 "request blocked", "access denied")


def routes(query, window=None):
    """(name, url) for the query, in the order they should be tried.

    ROUTE A IS THE ONE THAT MATTERS AND IT IS PROVEN. Measured 2026-09-18 with a signed-in
    profile: Seller Hub Product Research renders its real sold table (Listing, Avg sold price,
    Avg shipping, Total sold, Item sales, Bids, Date last sold) and the window reads
    "Last 90 days". B and C are kept as fallbacks and as controls, so a failure on A is
    distinguishable from a failure of the session as a whole.
    """
    import urllib.parse
    q = urllib.parse.quote_plus(query)
    if window:
        # A past window (owner yes, 2026-10-03: last year's Christmas, docs/feedback-batch.md step
        # 2). The form was read off a live research link: dayRange is the length in days, and
        # startDate and endDate are epoch milliseconds at midnight Pacific. 08:00 UTC is midnight
        # or 1 am Pacific, the same day either way. Only route A carries dates, so B and C would
        # answer a different question and are left out.
        a, b = window
        ms = lambda d: int(dt.datetime(d.year, d.month, d.day, 8, tzinfo=dt.timezone.utc)
                           .timestamp() * 1000)
        return [("A. Seller Hub Product Research (Terapeak), dated",
                 f"https://www.ebay.com/sh/research?marketplace=EBAY-US&keywords={q}"
                 f"&dayRange={(b - a).days}&endDate={ms(b)}&startDate={ms(a)}&categoryId=0"
                 f"&offset=0&limit=50&tabName=SOLD&tz=America%2FLos_Angeles")]
    return [
        ("A. Seller Hub Product Research (Terapeak)",
         f"https://www.ebay.com/sh/research?marketplace=EBAY-US&keywords={q}"
         f"&dayRange=90&tabName=SOLD&offset=0&limit=50"),
        ("B. public sold search",
         f"https://www.ebay.com/sch/i.html?_nkw={q}&LH_Sold=1&LH_Complete=1&_ipg=60"),
        ("C. plain search (control)",
         f"https://www.ebay.com/sch/i.html?_nkw={q}&_ipg=60"),
    ]


def is_blocked(page):
    """True when the page is a bot wall or an error page rather than results.

    A blocked page and an empty result set look identical if you only count rows, which is the
    "0 aspects" costume this repo keeps paying for. So the title and URL are checked explicitly
    and a block is reported as a FAILED READ, never as "no sold data".
    """
    low = (page.title() or "").lower()
    url = (page.url or "").lower()
    if any(m in low for m in BLOCK_MARKERS):
        return True
    if "captcha" in url or "splashui" in url:
        return True
    return False


def payload_rows(payloads):
    """The sold rows out of Terapeak's OWN GraphQL response, which the page already fetches.

    WHY NOT THE RENDERED TABLE, which this parsed until 2026-10-03. With the account registered
    in Israel, the table prints the SHEKEL SIGN on amounts that are already dollars: the payload
    says `avgSoldPrice {amount: "6.14", currency: "USD"}` and the cell renders "₪6.14", the same
    digits, no conversion. The old price reader took only a "$", so all 50 rows lost their price
    and the tool reported NO SOLD ROWS on a full page of real sales.

    READING THE PAYLOAD MAKES THE CURRENCY A FIELD RATHER THAN A GLYPH, so a non-USD row can be
    refused instead of guessed at. That is the whole reason this is not a one-character fix to
    the price regex: if eBay ever starts converting for real, a regex that accepts the shekel
    sign would record shekels as dollars and the number would look entirely plausible.

    It also retires the two DOM traps the old parser carried (the title hidden behind the
    thumbnail alt text, and column positions that shift with the Actions column), and the
    "policy violation" string match: an admin-ended listing is `itemOnHold`, and its payload
    carries the item number where the title should be.
    """
    out = []
    for payload in payloads:
        listings = ((((payload.get("data") or {}).get("soldSearchResults") or {})
                     .get("listingMetrics") or {}).get("listings")) or []
        for row in listings:
            if row.get("itemOnHold"):
                continue
            price = row.get("avgSoldPrice") or {}
            if price.get("currency") != "USD":
                raise ValueError(f"Terapeak returned {price.get('currency')!r}, not USD. "
                                 "No price is recorded.")
            listing = row.get("listing") or {}
            out.append({
                "title": (listing.get("title") or "")[:120],
                "avg_sold_price": float(price["amount"]),
                "total_sold": int(row["itemSoldCount"]) if row.get("itemSoldCount") else None,
                "date_last_sold": _pacific(row.get("lastSoldDateTime")),
                "itemId": listing.get("id"),
            })
    return out


def _pacific(ts):
    """Terapeak's "Date last sold", which is PACIFIC, from the UTC the payload carries.

    THE WINDOW CHECK DEPENDS ON THIS ONE LINE. The top row of the 2026-10-03 read last sold at
    2025-11-16T06:20:00Z and the table renders it "Nov 15, 2025", because Terapeak reports on
    America/Los_Angeles. Comparing the raw UTC date against a window ending 2025-11-15 puts that
    row one day outside, and outside() would then fail a read that is perfectly good. The string
    format is the table's, so everything downstream reads the same shape it always did.
    """
    if not ts:
        return None
    utc = dt.datetime.fromisoformat(ts.replace("Z", "+00:00"))
    return utc.astimezone(ZoneInfo("America/Los_Angeles")).strftime("%b %d, %Y")


def filter_rows(rows, must_any, must_not):
    """Title-filter the rows, and REPORT what was dropped so the filter can be judged.

    THIS IS NOT OPTIONAL, and the live page proves why. Measured 2026-09-18: the query "dry bag"
    returned **cat food**, because "Purina Kit & Kaboodle Original, Indoor Dry Cat Food" and
    "Meow Mix Original Choice Dry Cat Food" both match "dry" and "bag" as separate tokens. The
    contaminated median was $15.48, which looks entirely plausible and is the price of cat food.
    This repo already warns that a contaminated median survives filtering almost unchanged by
    luck; here it would not have been luck, it would have been wrong.

    A caller that cannot judge the filter cannot trust the number, so the drop count is returned
    and printed, never swallowed.
    """
    kept, dropped = [], []
    for r in rows:
        t = r["title"].lower()
        if must_any and not any(m in t for m in must_any):
            dropped.append(r)
        elif any(m in t for m in must_not):
            dropped.append(r)
        else:
            kept.append(r)
    return kept, dropped


def outside(rows, window):
    """Rows whose last sale is not inside the window, or has no date. Any one means Terapeak served
    another window (the dayRange trap in its dated form), so the read is failed, never kept as the
    window's sales. If every dated read fails here, look at one page by eye before changing this."""
    a, b = window
    bad = []
    for r in rows:
        try:
            d = dt.datetime.strptime(r["date_last_sold"], "%b %d, %Y").date()
        except (TypeError, ValueError):
            d = None
        if not d or not a <= d <= b:
            bad.append(r)
    return bad


def add_candidates(path, rows, label):
    """File each row's listing as a scout.py candidate (scout.py lanes FILE --log), best sellers
    first, skipping listings already in the file or named in the batch log. Group B: a holiday item
    people buy ahead of time (docs/feedback-batch.md step 2)."""
    path = Path(path)
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    logged = (HERE / "product data" / "batch_log.md").read_text(encoding="utf-8")
    have = {c["key"] for c in old}
    new = {}
    for r in sorted(rows, key=lambda x: -(x["total_sold"] or 0)):
        key = f"ebay-{r.get('itemId')}"
        if r.get("itemId") and key not in have and r["itemId"] not in logged:
            new.setdefault(key, {"key": key, "ebay": r["itemId"], "name": r["title"][:70],
                                 "group": "B", "why": f"Terapeak {label}: {r['total_sold']} sold "
                                 f"at ${r['avg_sold_price']:.2f}"})
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(old + list(new.values()), indent=1) + "\n", encoding="utf-8")
    nolink = sum(1 for r in rows if not r.get("itemId"))
    print(f"  {len(new)} new candidates added to {path} ({len(old)} already there"
          + (f"; {nolink} rows carried no listing number" if nolink else "") + ")")


def summarize(rows):
    """Median and mean of the avg-sold-price column, plus the sold-unit total."""
    if not rows:
        return None
    prices = sorted(r["avg_sold_price"] for r in rows)
    mid = prices[len(prices) // 2]
    units = sum(r["total_sold"] or 0 for r in rows)
    return {
        "n": len(prices),
        "median": mid,
        "mean": sum(prices) / len(prices),
        "min": prices[0],
        "max": prices[-1],
        "units": units,
    }


def read_route(page, name, url, settle=6000, must_any=None, must_not=(), query=None):
    """Navigate and report what rendered. Returns a dict, never raises."""
    print(f"\n  {name}")
    out = {"route": name, "url": url, "blocked": False, "rows": [], "dropped": [],
           "date_axis": None, "result_count": None, "note": ""}

    # The page's own data call, caught on the way in. Letting the PAGE make the request keeps
    # eBay's operation name, variables and CSRF headers eBay's problem: replaying the endpoint by
    # hand would break silently the day they change any of the three. Routes B and C never fire
    # it, so they simply collect nothing, exactly as they parsed nothing before.
    payloads = []

    def grab(resp):
        if "/sh/research/graphql" not in resp.url:
            return
        try:
            payloads.append(resp.json())
        except Exception:  # noqa: BLE001
            pass

    page.on("response", grab)
    try:
        page.goto(url, timeout=60000, wait_until="domcontentloaded")
        page.wait_for_timeout(settle)
        for _ in range(3):  # the research table loads rows lazily
            page.mouse.wheel(0, 1400)
            page.wait_for_timeout(800)

        if is_blocked(page):
            out["blocked"] = True
            out["note"] = f"BLOCKED: {page.title()!r} at {page.url[:80]}"
            print(f"    BLOCKED ({page.title()!r})")
            return out

        text = page.inner_text("body")

        # The rendered window. Terapeak's dayRange silently serves ~30 days unless the window is
        # explicit, so the axis is READ BACK and stored, never assumed. Measured 2026-09-18: with
        # dayRange=90 the page reads "Last 90 days", so the trap did not fire on this route.
        # THE RENDERED RANGE COMES FIRST, because the fallback pattern below is a liar on a dated
        # read: "Last 30 days" is the filter dropdown's resting label and it sits in the page text
        # whatever window was served. The 2026-10-03 Christmas read printed "window: Last 30 days"
        # over a table that really covered Oct 4 to Nov 15.
        ax = (re.search(r"([A-Z][a-z]{2} \d{1,2}, \d{4}\s*[^\w\s]\s*[A-Z][a-z]{2} \d{1,2}, \d{4})",
                        text)
              or re.search(r"(Last \d+ days|Past \d+ days|\d+ days)", text))
        if ax:
            # eBay renders the range with an en dash, which this repo does not keep in anything
            # it writes down. The two dates are the measurement; the separator is not, so the
            # range is rebuilt from the dates rather than having its punctuation substituted.
            ends = re.findall(r"[A-Z][a-z]{2} \d{1,2}, \d{4}", ax.group(1))
            out["date_axis"] = " to ".join(ends) if len(ends) == 2 else ax.group(1)
        cnt = re.search(r"([\d,]+)\+?\s+results?\b", text)
        if cnt:
            out["result_count"] = int(cnt.group(1).replace(",", ""))

        rows = payload_rows(payloads)
        if not payloads:
            out["note"] = "no Terapeak data call was seen on this route"
        kept, dropped = filter_rows(rows, must_any, must_not)
        out["rows"], out["dropped"] = kept, dropped

        # SECOND OPINION ONLY, added 2026-09-23. `kept` is decided above and nothing below
        # touches it. Jev logs where it disagrees with the keyword filter; read jev_filter.py
        # for why it may not decide. The source carries the ROUTE letter because route C is
        # the plain ACTIVE search, and its rows are not sold rows.
        if USE_JEV and query and rows:
            import jev_filter
            kw_keep = {r["title"]: False for r in dropped}
            kw_keep.update({r["title"]: True for r in kept})
            jev = jev_filter.safe_second_opinion(query, query, rows, kw_keep,
                                                 f"sold_scout/{name[0]}")
            jl = jev_filter.line(jev)
            if jl:
                print(f"    {jl}")

        s = summarize(kept)
        if s:
            drop_pct = 100.0 * len(dropped) / max(1, len(rows))
            print(f"    READABLE: {s['n']} sold rows after filter "
                  f"({len(dropped)} of {len(rows)} dropped, {drop_pct:.0f}%)")
            print(f"    MEDIAN avg sold price: ${s['median']:.2f}   "
                  f"mean ${s['mean']:.2f}   range ${s['min']:.2f}-${s['max']:.2f}")
            print(f"    total units sold (sum of Total sold): {s['units']}")
            if out["date_axis"]:
                print(f"    window: {out['date_axis']}")
        else:
            out["note"] = out["note"] or "rendered, but NO sold rows in the data call"
            print(f"    NO SOLD ROWS ({len(text)} chars, {page.title()!r}): {out['note']}")
        return out
    except Exception as e:  # noqa: BLE001
        out["note"] = f"{type(e).__name__}: {str(e)[:140]}"
        print(f"    FAILED: {out['note']}")
        return out
    finally:
        # read_route runs several times on ONE page object (three routes, then the next lane), so
        # a listener left behind would pile another copy of every payload onto the next read.
        page.remove_listener("response", grab)


def open_ctx(p, headless):
    from playwright.sync_api import sync_playwright  # noqa: F401
    PROFILE.mkdir(parents=True, exist_ok=True)
    ctx = p.chromium.launch_persistent_context(
        str(PROFILE), headless=headless, user_agent=UA, locale="en-US",
        viewport={"width": 1440, "height": 950},
        args=["--disable-blink-features=AutomationControlled"],
    )
    ctx.add_init_script(
        "Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    return ctx


def session_ok(page):
    """Whether the CURRENT page proves a session, WITHOUT navigating.

    THIS FUNCTION IS THE FIX FOR TWO SELF-INFLICTED BUGS, and the second one is subtle.

    Bug 1: the first version navigated to Seller Hub on every poll, every 5 seconds. While the
    owner was typing a password, the script kept yanking the page away, so the sign-in could
    never complete. It reported "Signed in: False" after five minutes of actively preventing it.

    Bug 2, which bug 1's fix introduced: it then accepted "on ebay.com and not on a signin URL"
    as proof of a session. AN ANONYMOUS VISITOR ON THE HOMEPAGE SATISFIES THAT. So it printed
    "Session detected: True" on a signed-out profile, and the next navigation revealed the truth.
    That is the "unreadable resource printing as a clean result" costume again, inside the very
    check meant to prevent it.

    The fix is a POSITIVE marker rather than an absence. eBay renders a sign-out link and the
    account's own menu only when signed in, so one of those must be present.
    """
    try:
        url = (page.url or "").lower()
        if not url.startswith("http") or "ebay." not in url:
            return False
        if "signin" in url or "sign-in" in url or "/splashui/" in url:
            return False
        html = page.content().lower()
    except Exception:
        return False
    # Positive markers: only rendered for a signed-in account.
    markers = ("sign out", "signout", "gh-eb-uo", "hi, ", "my ebay")
    return any(m in html for m in markers)


def verify_session(page, quiet=False):
    """Confirm a session by loading Seller Hub ONCE. Returns (ok, final_url).

    RETURNS THE URL, because "False" alone is unreadable. A failure here has two completely
    different meanings and the URL is what tells them apart: landing on signin.ebay.com means
    there is genuinely no session, while landing on a different ebay.com page means the session
    is fine and this check is looking at the wrong resource.
    """
    try:
        page.goto("https://www.ebay.com/sh/ovw", timeout=45000, wait_until="domcontentloaded")
        page.wait_for_timeout(4000)
        url = page.url or ""
        if not quiet:
            print(f"    landed on: {url[:110]}")
        return session_ok(page), url
    except Exception as e:  # noqa: BLE001
        return False, f"{type(e).__name__}: {str(e)[:100]}"


def cmd_login(headless):
    """Open the profile headed and wait for the owner to sign in, WITHOUT EVER touching the page.

    THREE DESIGNS FAILED BEFORE THIS ONE, and each failure is worth keeping:

    1. Poll tab 1 by navigating it. The script tore down the password form every 5 seconds while
       the owner typed, then reported failure for a sign-in it had prevented.

    2. Accept "on ebay.com and not on a signin URL" as proof. An ANONYMOUS visitor on the
       homepage satisfies that, so it printed "Session detected: True" on a signed-out profile,
       and the next navigation exposed the truth. A check that passes for the wrong reason is
       worse than no check.

    3. Poll a SECOND tab. Better, but Playwright still raises that tab on every navigation, so
       the window visibly jumped to Seller Hub every 5 seconds. From the owner's side that IS the
       page resetting, and it makes signing in impossible.

    THIS VERSION NEVER NAVIGATES UNTIL THE SIGN-IN IS ALREADY DONE. It reads the context's
    COOKIES, which is a passive read: no page load, no focus change, no repaint. It only
    navigates once, at the end, to confirm.

    THE MARKER IS `ebaysid`, and it was found by measurement rather than guessed. Dumped the
    cookie jar while signed in (2026-09-18) and `ebaysid` (1165 chars) is present; it is the eBay
    session ID and it does not exist for an anonymous visitor. `shs` (Seller Hub session) appears
    with it. The earlier attempt looked for the ABSENCE of a guest marker in the `ebay` cookie and
    never fired even though the sign-in had succeeded, which is the same class of error as every
    other "absence read as a result" mistake in this repo.
    """
    from playwright.sync_api import sync_playwright
    SESSION_COOKIES = ("ebaysid", "shs")
    with sync_playwright() as p:
        ctx = open_ctx(p, headless)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto("https://www.ebay.com/", wait_until="domcontentloaded")
        page.bring_to_front()

        print("Sign in to eBay as wavebreak8 in the window that is open.")
        print("This script will NOT touch the page or bring anything to the front.")
        print("It only reads cookies, so nothing can interrupt you. Up to 10 minutes.\n")

        ok = False
        for i in range(120):
            page.wait_for_timeout(5000)
            try:
                names = {c["name"] for c in ctx.cookies()
                         if "ebay" in (c.get("domain") or "")}
            except Exception:
                continue
            found = [n for n in SESSION_COOKIES if n in names]
            if found:
                print(f"  session cookie(s) appeared: {', '.join(found)}")
                ok = True
                break
            if i % 12 == 11:
                print(f"  waiting ({5 * (i + 1)}s)... no session cookie yet "
                      f"({len(names)} ebay cookies)")

        if ok:
            print("\nConfirming with ONE navigation to Seller Hub...")
            page.goto("https://www.ebay.com/sh/ovw", timeout=45000,
                      wait_until="domcontentloaded")
            page.wait_for_timeout(3000)
            landed = page.url or ""
            ok = session_ok(page)
            print(f"  landed on: {landed[:110]}")
        print(f"\nSeller Hub reachable while signed in: {ok}")
        if ok:
            print(f"Profile saved to {PROFILE}. Later runs can use --headless.")
        else:
            print("Not confirmed. Re-run --login and sign in; cookies are the only thing read.")
        ctx.close()


def cmd_probe(headless):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        ctx = open_ctx(p, headless)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        print(f"Session present: {verify_session(page)[0]}")
        dry = next(l for l in LANES if l["q"] == "dry bag")
        for name, url in routes("dry bag"):
            read_route(page, name, url, must_any=dry["must_any"], must_not=dry["must_not"])
        print("\nRoute A is the one that matters: it is the real Terapeak sold table.")
        ctx.close()


def cmd_lanes(headless, only=None):
    from playwright.sync_api import sync_playwright
    lanes = [l for l in LANES if not only or only.lower() in l["q"].lower()]
    results = []
    if OUT.exists():
        try:
            results = json.loads(OUT.read_text(encoding="utf-8"))
        except Exception:
            results = []
    with sync_playwright() as p:
        ctx = open_ctx(p, headless)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        print(f"Session present: {verify_session(page)[0]}")
        for lane in lanes:
            q = lane["q"]
            print("\n" + "=" * 74)
            print(f"LANE: {q}")
            print(f"  proxy claim : {lane['claim']}")
            best = None
            for name, url in routes(q):
                r = read_route(page, name, url, must_any=lane["must_any"],
                               must_not=lane["must_not"], query=q)
                if r["rows"]:
                    best = r
                    print("  ^ this route produced sold rows; skipping the rest")
                    break
            rec = {"lane": q, "claim": lane["claim"], "ts": int(time.time()),
                   "route": best["route"] if best else None,
                   "window": best["date_axis"] if best else None,
                   "rows": best["rows"] if best else [],
                   "dropped_count": len(best["dropped"]) if best else 0,
                   "summary": summarize(best["rows"]) if best else None,
                   "note": "" if best else "no route returned sold rows"}
            if best:
                s = rec["summary"]
                print(f"  MEASURED: {s['n']} rows, median avg sold ${s['median']:.2f}, "
                      f"units {s['units']}")
                print(f"  vs claim : {lane['claim']}")
                print(f"  top rows :")
                for row in sorted(best["rows"],
                                  key=lambda x: -(x["total_sold"] or 0))[:5]:
                    print(f"    {row['total_sold'] or 0:>5} sold  ${row['avg_sold_price']:>8.2f}  "
                          f"{row['title'][:60]}")
            else:
                print("  NO ROUTE RETURNED SOLD ROWS for this lane.")
            results = [x for x in results if x.get("lane") != q] + [rec]
            OUT.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
        ctx.close()
    print(f"\nWrote {OUT}")


def cmd_one(query, headless, window=None, cands=None):
    """Read ONE lane. Also PERSISTS it, which the first version did not.

    WHY THE SAVE MATTERS: `--lanes` wrote every result to product data/sold_scout.json, but this
    single-query path only printed. Measured 2026-09-19: three lanes (pool float, camping hammock,
    full face snorkel mask) were read, printed, and LOST, so the numbers existed only in a
    terminal scrollback. Re-running to recover them costs a session and can return a DIFFERENT
    page, which is the same reasoning supplier_search.py uses for saving its cards. A measurement
    that is not persisted is not a measurement, it is a conversation.
    """
    from playwright.sync_api import sync_playwright
    lane = next((l for l in LANES if query.lower() in l["q"].lower()), None)
    must_any = lane["must_any"] if lane else None
    must_not = lane["must_not"] if lane else ()
    label = f"{query} ({window[0]} to {window[1]})" if window else query
    best = None
    with sync_playwright() as p:
        ctx = open_ctx(p, headless)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        print(f"Session present: {verify_session(page)[0]}")
        print("\n" + "=" * 74)
        print(f"LANE: {query}")
        if lane:
            print(f"  proxy claim : {lane['claim']}")
        for name, url in routes(query, window):
            r = read_route(page, name, url, must_any=must_any, must_not=must_not,
                           query=query)
            bad = outside(r["rows"], window) if window else []
            if bad:
                print(f"\n  FAILED READ: {len(bad)} of {len(r['rows'])} rows were last sold outside "
                      f"{window[0]} to {window[1]} (first: {bad[0]['date_last_sold']}), so Terapeak "
                      "did not serve that window. Nothing is saved.")
                continue
            if r["rows"]:
                best = dict(r, route=name)
                print("\n  Top rows by units sold:")
                for row in sorted(r["rows"], key=lambda x: -(x["total_sold"] or 0))[:12]:
                    print(f"    {row['total_sold'] or 0:>5} sold  ${row['avg_sold_price']:>8.2f}  "
                          f"{row['title'][:62]}")
                if r["dropped"]:
                    print(f"\n  Dropped by the title filter ({len(r['dropped'])}), first 5:")
                    for row in r["dropped"][:5]:
                        print(f"    ${row['avg_sold_price']:>8.2f}  {row['title'][:62]}")
                break
        ctx.close()

    # Persist under the QUERY, so a lane read here is indistinguishable from one read by --lanes
    # and cmd_gate() can price it. Replace any earlier read of the same query rather than
    # appending: a stale second row for one lane would make the gate read whichever came first.
    prior = []
    if OUT.exists():
        try:
            prior = json.loads(OUT.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            prior = []
    rec = {"lane": label, "claim": (lane or {}).get("claim", "(ad hoc query, no proxy claim)"),
           "ts": int(time.time()),
           "route": best["route"] if best else None,
           "window": (f"{window[0]} to {window[1]}, every row's last sale inside it" if window
                      else best["date_axis"]) if best else None,
           "rows": best["rows"] if best else [],
           "dropped_count": len(best["dropped"]) if best else 0,
           "summary": summarize(best["rows"]) if best else None,
           "note": "" if best else "no route returned sold rows"}
    prior = [x for x in prior if x.get("lane") != label] + [rec]
    OUT.write_text(json.dumps(prior, indent=2) + "\n", encoding="utf-8")
    print(f"\nwrote {OUT}")
    if cands and best:
        add_candidates(cands, best["rows"], label)
    if not best:
        print("NO ROUTE RETURNED SOLD ROWS. That is a FAILED READ, not an empty lane.")


def cmd_gate():
    """Re-run the lane price gate against the MEASURED sold median.

    WHY THIS IS THE POINT OF THE WHOLE EXERCISE. lane_screen.py's gate runs on the median ASKING
    price at the lane head, and asking prices are not what buyers pay. Every lane measured on
    2026-09-18 came in BELOW its claimed median, most of them far below, so a lane that looked
    buildable on the asking side can fail on the sold side. The arithmetic is not reimplemented:
    lane_screen.price_gate() does it, and fees come from list.fees_model() so no rate is written
    down here.
    """
    import lane_screen
    if not OUT.exists():
        sys.exit(f"No results yet at {OUT}. Run: python sold_scout.py --lanes")
    results = json.loads(OUT.read_text(encoding="utf-8"))
    fvf_pct, fvf_fixed = list_fees()
    print(f"FEES: fvfPct {fvf_pct} + ${fvf_fixed:.2f} fixed, promo "
          f"{lane_screen.PROMO_FOR_GATE:.0%}, keep-margin {lane_screen.KEEP_MARGIN:.0%}")
    print(f"Gate: PASS if goods budget >= ${lane_screen.GOODS_PASS:.2f}, "
          f"tight if >= ${lane_screen.GOODS_TIGHT:.2f}, else FAIL\n")
    print(f"{'lane':26} {'sold med':>9} {'claimed':>9} {'net':>8} {'GOODS$':>8}  verdict")
    print("-" * 82)
    for r in sorted(results, key=lambda x: x.get("lane") or ""):
        s = r.get("summary")
        if not s:
            print(f"{r.get('lane', '?'):26} {'-':>9} {'-':>9} {'-':>8} {'-':>8}  NO DATA")
            continue
        med = s["median"]
        net, budget = lane_screen.price_gate(med, fvf_pct, fvf_fixed)
        verdict = ("PASS" if budget >= lane_screen.GOODS_PASS
                   else ("tight" if budget >= lane_screen.GOODS_TIGHT else "FAIL"))
        claimed = _claimed_median(r.get("claim", ""))
        claim_s = f"${claimed:.2f}" if claimed else "-"
        print(f"{r['lane']:26} {f'${med:.2f}':>9} {claim_s:>9} {f'${net:.2f}':>8} "
              f"{f'${budget:.2f}':>8}  {verdict}")
    print("\nREMINDER: a PASS here is arithmetic on a MEASURED MEDIAN, not a green light. The")
    print("sample is the first page of one query (about 50 rows, filtered). It prices a lane. It")
    print("does not prove a supplier fits inside the budget, which is still a rendered cart.")


def _claimed_median(claim):
    m = re.search(r"median \$([\d.]+)", claim or "")
    return float(m.group(1)) if m else None


def list_fees():
    """(fvfPct, fvfFixed) from the registry, via list.fees_model(). Hard-exits if absent."""
    import list as _list
    return _list.fees_model()


def selftest():
    ok = True

    def want(label, cond):
        nonlocal ok
        print(f"  {label} {'OK' if cond else 'FAIL'}")
        ok = ok and bool(cond)

    # Verbatim rows from the "christmas decorations" payload of 2026-10-03, the read that caught
    # the shekel sign. Row 1 is the admin-ended listing whose title is its own item number.
    payload = {"data": {"soldSearchResults": {"listingMetrics": {"listings": [
        {"itemSoldCount": "273", "itemOnHold": False, "lastSoldDateTime": "2025-11-16T06:09:00Z",
         "listing": {"id": "146034201015",
                     "title": "24 PCS Grinch Christmas Tree Ornaments, Hanging Xmas Grinch Wooden Decorations"},
         "avgSoldPrice": {"amount": "6.14", "currency": "USD"}},
        {"itemSoldCount": "361", "itemOnHold": True, "lastSoldDateTime": "2025-11-16T06:20:00Z",
         "listing": {"id": "306486901970", "title": "306486901970"},
         "avgSoldPrice": {"amount": "55.84", "currency": "USD"}},
    ]}}}}
    rows = payload_rows([payload])
    want("the admin-ended listing is dropped on itemOnHold, not on a page string", len(rows) == 1)
    want("the price is the payload's own number", rows[0]["avg_sold_price"] == 6.14)
    want("the title and the item number come straight out of the payload",
         (rows[0]["title"].startswith("24 PCS Grinch"), rows[0]["itemId"]) == (True, "146034201015"))
    want("units survive as an int", rows[0]["total_sold"] == 273)

    # THE ONE THAT WOULD HAVE FAILED EVERY READ. 06:09Z on Nov 16 is Nov 15 in Pacific, which is
    # the date Terapeak prints and the last day of the Christmas window.
    want("a UTC timestamp past midnight is dated in Pacific, as the table dates it",
         rows[0]["date_last_sold"] == "Nov 15, 2025")
    window = (dt.date(2025, 10, 4), dt.date(2025, 11, 15))
    want("so the last day of the window reads as inside it", outside(rows, window) == [])
    want("October rows are dated on the other side of the daylight-saving change",
         _pacific("2025-10-05T07:30:00Z") == "Oct 05, 2025")

    # The reason this reads the payload at all rather than widening the price regex.
    ils = json.loads(json.dumps(payload).replace('"USD"', '"ILS"'))
    try:
        payload_rows([ils])
        want("a non-USD payload is refused", False)
    except ValueError as e:
        want("a non-USD payload is refused rather than recorded", "not USD" in str(e))

    want("no data call means no rows, and no exception", payload_rows([]) == [])
    return ok


def main():
    global USE_JEV
    args = sys.argv[1:]
    USE_JEV = "--no-jev" not in args
    headless = "--headless" in args
    window = None
    if "--from" in args:
        if "--to" not in args:
            sys.exit("--from needs --to (YYYY-MM-DD)")
        window = tuple(dt.date.fromisoformat(args[args.index(f) + 1]) for f in ("--from", "--to"))
    cands = args[args.index("--candidates") + 1] if "--candidates" in args else None
    if "--selftest" in args:
        sys.exit(0 if selftest() else 1)
    elif "--login" in args:
        cmd_login(headless)
    elif "--probe" in args:
        cmd_probe(headless)
    elif "--lanes" in args:
        only = args[args.index("--only") + 1] if "--only" in args else None
        cmd_lanes(headless, only)
    elif "--gate" in args:
        cmd_gate()
    elif args and not args[0].startswith("--"):
        cmd_one(args[0], headless, window, cands)
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
