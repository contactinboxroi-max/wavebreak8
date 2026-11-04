#!/usr/bin/env python3
"""supplier_check.py - LIVE supplier liveness, price and variant checks.

WHY THIS EXISTS, AND WHY supplier_audit.py COULD NOT DO IT
---------------------------------------------------------
supplier_audit.py is the OFFLINE half: identity, duplicate ids, cost drift between
fulfillment.json and itself, shared-part blast radius. It deliberately does NOT check
liveness, and its docstring says why: a plain fetch against an AliExpress PDP returns an
SPA shell that looks IDENTICAL for a healthy item, a dead item and a redirect. A
fetch-based checker passes exactly the failures that matter.

That is not a theory. Measured 2026-08-04: the known-DEAD neck fan supplier
3256811604169448 returns HTTP 200, the SAME item id, and a near-identical page length.
Content parsing does not separate them either, because the shell carries no title and no
sku data without JS.

So liveness needs a RENDERED page. This module supplies one through a pluggable backend
so the rendering source can change without the logic changing.

THE FAILURE CLASS THIS CATCHES
------------------------------
Supplier link rot, which fails SILENTLY and has bitten this store twice:
  1. The neck fan: recorded 2026-07-29 as "the old URL quietly redirects to a DIFFERENT
     fan". RE-READ 2026-09-21 AND NOT REPRODUCED: both the canonical id and its legacy 1005
     form serve the same live page. See KNOWN_DEAD for what that means for the test.
  2. Beach v3's BOM broke in TWO places in 11 days: the floating pouch went dead under US
     ship-to, and the cash pouch lost the photographed colour and doubled in price.
Both were found by a human eventually. Neither was found by a script.

BACKENDS
--------
  StubBackend        fixtures from disk. Lets the LOGIC be tested and reviewed before any
                     credential exists, and keeps the acceptance test runnable offline.
  BrowserlessBackend a hosted chromium driven over CDP. Chromium in THIS container cannot
                     reach the network at all (ERR_CONNECTION_RESET even on example.com
                     while curl gets 200, re-measured 2026-08-12), so the browser has to
                     live somewhere else.

THREE RULES THE CLASSIFIER OBEYS, EACH PAID FOR BY A REAL INCIDENT
------------------------------------------------------------------
1. UNREADABLE IS NOT DEAD, AND IT IS NOT ALIVE. It is its own verdict. The aspect audit
   printed "0 aspects" for a failed Inventory read and produced a false store-wide alarm;
   a read failure wearing the costume of a real finding is the single most expensive bug
   shape in this repo. A render that yields no title is a FAILED READ, not an absent
   product.
2. A REDIRECT TO A DIFFERENT PRODUCT IS DEATH, not a pass. Recorded on the neck fan in
   2026-07-29, though the 2026-09-21 re-read could not reproduce it there.
   But canonicalise FIRST: AliExpress serves one listing under two ids
   (us_id = global_id + 2**51), so a 1005... link landing on a 3256... page is CORRECT and
   must not raise. supplier_audit.canon() is reused rather than reimplemented.
3. NEVER REPORT A VARIANT AS PRESENT WITHOUT SEEING IT. The registry names an exact variant
   to buy ("Blue = L, ordered size", "variant E, trigger style, no scale"). A kit whose
   product is alive but whose VARIANT vanished is still unfulfillable, and it is what
   happened to Beach v3's pink card pouch.
"""
import argparse
import json
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

from supplier_audit import canon

HERE = Path(__file__).parent
FIXTURES = HERE / "product data" / "supplier_check_fixtures.json"

# Acceptance pair. A backend that cannot separate these two is not fit to ship, because
# every cheap checker already passes the dead one.
#
# THE DEAD CASE CHANGED 2026-09-21, because it went STALE rather than to make a red test go
# green. The neck fan 3256811604169448 was the old case and is now measurably ALIVE: both the
# canonical id and its legacy 1005 form (1005011790484200) serve the SAME id, with a real
# title, 130 reviews and 2,000+ sold. So ALIVE was the CORRECT verdict and the test was
# asserting something false. Re-pointing a false assertion is not the forbidden move; the
# forbidden move is editing product data/supplier_check_fixtures.json until a broken checker
# passes, and that file is UNTOUCHED.
# The replacement is dead in the way this checker can actually SEE: a rendered title, plus
# "Sorry, this item's currently unavailable in your location."
# CAVEAT: that death is SHIP-TO specific, so it could come back. If this case ever flips to
# ALIVE, suspect the CASE before the backend, and re-point it at a fresh dead product.
KNOWN_DEAD = "3256811467458989"   # Beach v3 pouch, unavailable under US ship-to
KNOWN_LIVE = "3256804453967780"   # pro-dive base, confirmed live in the 2026-08-02 audit

ALIVE, DEAD, UNREADABLE = "ALIVE", "DEAD", "UNREADABLE"

# Rendered-page markers. Deliberately checked against RENDERED text, never raw HTML: the
# shell contains none of these either way, which is the whole reason a fetch cannot decide.
#
# "can not be found" / "cannot be found" were ADDED 2026-09-21 after a MISS. AliExpress
# renders "Sorry, the page you requested can not be found:(" for a dead item page, and the
# list held only "page not found", which does NOT match it (different words, and the site
# spells it with a space). The result was a DEAD product reported as UNREADABLE, i.e. a
# false negative that reads as "try again" instead of "this kit cannot ship". Found on
# 3256809762426441, a component of the Adventure Dry Bag Kit.
# Keep these as SUBSTRINGS of what the site actually writes, and re-read the live page before
# adding one: a marker invented from memory is how a checker passes the wrong things.
DEAD_MARKERS = (
    "item unavailable", "no longer available", "product not found",
    "this item is no longer", "sold out", "item removed",
    "currently unavailable", "page not found",
    "can not be found", "cannot be found",
)


@dataclass
class PageRead:
    """What a backend returns. `error` set means the READ failed, not that the item died.

    `signed_in` is part of what a page returned, not decoration: SIGNED OUT, no price on
    the page is the price we pay. See the note in LocalBackend.fetch.
    """
    requested_id: str
    final_id: str | None = None
    title: str | None = None
    price: float | None = None
    variants: list = field(default_factory=list)
    text: str = ""
    error: str | None = None
    signed_in: bool | None = None


@dataclass
class Verdict:
    product_id: str
    status: str
    reason: str
    read: PageRead
    missing_variant: str | None = None

    @property
    def ok(self):
        return self.status == ALIVE


class Backend:
    name = "base"

    def fetch(self, product_id: str) -> PageRead:
        raise NotImplementedError

    def close(self):
        pass


class StubBackend(Backend):
    """Fixtures from disk, so the classifier can be exercised with no credential.

    This is NOT a substitute for a live run and must never be used to claim a supplier is
    healthy. `--selftest` uses it to prove the LOGIC; only a real backend proves a PRODUCT.
    """
    name = "stub"

    def __init__(self, path=FIXTURES):
        self.data = json.loads(Path(path).read_text(encoding="utf-8"))

    def fetch(self, product_id):
        f = self.data.get(canon(product_id))
        if f is None:
            return PageRead(product_id, error="no fixture for this id")
        return PageRead(
            requested_id=product_id,
            final_id=f.get("finalId"),
            title=f.get("title"),
            price=f.get("price"),
            variants=f.get("variants") or [],
            text=f.get("text", ""),
            error=f.get("error"),
        )


def _proxy_ca_spki(path="/root/.ccr/agent-proxy-ca.crt"):
    """SPKI pin for the agent proxy's CA, or None when there is no such proxy.

    WHY THIS EXISTS, and it reverses a standing claim in CLAUDE.md. That file said
    AliExpress was unreachable from a cloud session by every route and told you not to
    re-attempt, on the strength of an `ERR_CONNECTION_RESET` measured 2026-08-04 that
    hit example.com too. Re-measured 2026-09-16 and the error is now
    **ERR_CERT_AUTHORITY_INVALID**, which is a completely different failure: the
    connection IS made and chromium simply does not trust the agent proxy's CA. The
    proxy re-terminates TLS, the system trust store and the NSS store are both set up
    for it, and Playwright's bundled chromium reads NEITHER because it ships without
    NSS cert integration.
    **THIS PINS ONE KNOWN CERTIFICATE. IT IS NOT `--ignore-certificate-errors`.** That
    flag would disable verification for every host, which the environment forbids and
    which would be the wrong trade anyway. `--ignore-certificate-errors-spki-list`
    accepts exactly the one key we can name, so every other certificate is still
    verified normally.
    Returns None off this environment, so the desktop path is untouched.
    """
    p = Path(path)
    if not p.exists():
        return None
    try:
        import base64 as _b64
        import hashlib
        import subprocess
        der = subprocess.run(
            ["openssl", "x509", "-in", str(p), "-pubkey", "-noout"],
            capture_output=True, check=True).stdout
        der = subprocess.run(["openssl", "pkey", "-pubin", "-outform", "der"],
                             input=der, capture_output=True, check=True).stdout
        return _b64.b64encode(hashlib.sha256(der).digest()).decode()
    except Exception:
        return None


def _chromium_exe():
    """Playwright's chromium, when its own resolver cannot find it.

    The cloud image presets PLAYWRIGHT_BROWSERS_PATH and ships the browser, but
    `p.chromium.launch()` still reports it missing and tells you to run
    `playwright install`, which this environment explicitly says not to do. Point at
    the binary instead. Returns None when the default resolver is fine.
    """
    for pat in ("chromium-*/chrome-linux*/chrome", "chromium/chrome-linux*/chrome"):
        hits = sorted(Path("/opt/pw-browsers").glob(pat))
        if hits:
            return str(hits[-1])
    return None


def _price_from_text(s):
    """First $ amount in a string, or None.

    ONLY ever applied to the price NODE's own text, never to the whole page body. Applied to
    a body it cannot tell a new-shopper promo from a real price, or a product's price from a
    recommendation carousel's, which is how a dead page once reported $4.99.
    """
    m = re.search(r"\$\s?([0-9][0-9,]*(?:\.[0-9]{2})?)", s or "")
    return float(m.group(1).replace(",", "")) if m else None


# Header text that means the page is rendering to a signed-out visitor. Kept narrow and
# checked against the PRODUCT header, never the login form, because a previous guess of
# this shape matched "Sign in with Google" and closed a window mid-login.
SIGNED_OUT_MARKERS = ("sign in / register", "sign in/register")


# The cookie that carries sign-in state, and why it is the marker rather than page text.
# Measured 2026-09-21: a PRODUCT page's rendered body is only ~2100 chars and contains
# NEITHER the account name NOR a "Sign in" link, so text matching there returned None every
# time and the signed-out price warning never fired where it mattered. The HOMEPAGE does
# expose it ("Hi, liron" at char 227 of 30128), but loading the homepage to read one word on
# every check is waste, and a backend that cannot reach one would silently lose the signal.
# The cookie is the state: `xman_us_f` carries `x_user=<region>|<name>|...` signed in, and an
# EMPTY x_user signed out. Do not "fix" this by looking harder at product-page text.
SIGNIN_COOKIE = "xman_us_f"
SIGNIN_FIELD = re.compile(r"x_user=([^&]*)")


def _looks_signed_in(text):
    """True/False, or None when the sign-in state cannot be read. TEXT FALLBACK ONLY.

    Unreliable on a product page by construction, which is why LocalBackend reads the cookie
    jar first and only falls back here. Used to LABEL a price, never to decide whether a
    product is alive: a signed-out read still proves liveness, it just cannot be quoted as
    our cost.
    """
    head = (text or "")[:1200].lower()
    if not head.strip():
        return None
    if any(mk in head for mk in SIGNED_OUT_MARKERS):
        return False
    if "hi," in head[:400] or "account" in head[:400]:
        return True
    return None


class LocalBackend(Backend):
    """Local persistent-profile chromium. THE CHEAPEST WAY TO CLOSE THE LIVENESS GAP.

    Runs on a machine whose chromium can actually reach the network (the Windows box),
    which browserless was only ever a workaround for. It needs NO signup, NO token, NO
    third party seeing our pages, and it runs from a residential IP with a warm,
    logged-in profile, so it trips far less anti-bot than a datacenter browser would.

    EVERYTHING HARD HERE WAS ALREADY SOLVED BY scrape.py AND IS IMPORTED, NOT REWRITTEN:
    the persistent profile that stays captcha-warm between runs, the US ship-to cookies
    (AliExpress defaults to IL for this account and prices differ), the
    AutomationControlled and navigator.webdriver masking, and crucially `has_captcha`
    and `product_ready`.

    `has_captcha` closes a real hole in this module's first draft. A captcha wall renders
    a page with no product title, which the classifier would otherwise read as "no title
    -> UNREADABLE" by luck rather than by knowing. Now it is explicit: a captcha is a
    FAILED READ, never a dead product. That is rule 1, and getting it right by accident
    is not getting it right.

    Run HEADED the first time so the captcha can be solved by hand once; the profile is
    trusted afterwards and `--headless` works. Same discipline scrape.py documents.
    """
    name = "local"

    def __init__(self, ship_to="US", headless=False, timeout_ms=45000):
        import scrape
        from playwright.sync_api import sync_playwright
        self._scrape = scrape
        self.ship_to = ship_to
        self.timeout_ms = timeout_ms
        self._pw = sync_playwright().start()
        args = ["--disable-blink-features=AutomationControlled"]
        spki = _proxy_ca_spki()
        if spki:
            # Behind the agent proxy. Pin its CA only; see _proxy_ca_spki.
            args += [f"--ignore-certificate-errors-spki-list={spki}",
                     "--no-sandbox", "--disable-dev-shm-usage"]
        kw = {}
        exe = _chromium_exe()
        if exe:
            kw["executable_path"] = exe
        self._ctx = self._pw.chromium.launch_persistent_context(
            scrape.PROFILE_DIR, headless=headless, user_agent=scrape.UA,
            locale="en-US", viewport={"width": 1366, "height": 900},
            args=args, **kw,
        )
        self._ctx.add_cookies(scrape.US_COOKIES)
        self._ctx.add_init_script(
            "Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")

    def close(self):
        try:
            self._ctx.close()
        finally:
            self._pw.stop()

    def signed_in(self):
        """True/False/None from the cookie jar. See SIGNIN_COOKIE for why not page text.

        Read per check rather than cached once, so a session that expires mid-run is caught
        instead of being stamped onto every later price. It is a local cookie read, no
        network, so the cost is nil.
        """
        try:
            jar = {c["name"]: c["value"]
                   for c in self._ctx.cookies("https://www.aliexpress.us/")}
        except Exception:
            return None
        raw = jar.get(SIGNIN_COOKIE)
        if raw is None:
            return None
        m = SIGNIN_FIELD.search(raw)
        if m is None:
            return None
        return bool(m.group(1).strip())

    def fetch(self, product_id):
        cid = canon(product_id)
        url = f"https://www.aliexpress.us/item/{cid}.html?shipTo={self.ship_to}"
        page = self._ctx.new_page()
        try:
            page.goto(url, timeout=self.timeout_ms, wait_until="domcontentloaded")
            # Wait for the product body, not a fixed sleep: a slow hydrate and a dead
            # page look identical at DOMContentLoaded.
            for _ in range(30):
                if self._scrape.product_ready(page) or self._scrape.has_captcha(page):
                    break
                page.wait_for_timeout(500)
            if self._scrape.has_captcha(page):
                return PageRead(product_id, error="CAPTCHA wall. Re-run headed and solve "
                                                 "it once; the profile stays warm.")
            final = page.url
            m = re.search(r"/item/(\d+)", final)
            text = page.inner_text("body")[:20000]
            title = None
            for sel in ("meta[property='og:title']", "[data-pl='product-title']",
                        "[class*='title--wrap'] h1", "h1"):
                try:
                    el = page.query_selector(sel)
                    if el:
                        cand = (el.get_attribute("content") if sel.startswith("meta")
                                else el.inner_text())
                        cand = (cand or "").strip()
                        # scrape.py notes the site logo occupies <h1>, so a bare "AliExpress"
                        # is the logo, not a product, and must not count as a title.
                        if cand and cand.lower() not in ("aliexpress", "aliexpress.com"):
                            title = cand
                            break
                except Exception:
                    continue
            # AliExpress floats a big new-shopper promo over the real price. Measured
            # 2026-09-21: signed OUT the neck fan page showed $1.09, with "New shoppers save
            # $17.94". Do not quote $19.03 as that page's real price: it is the `--original`
            # node, i.e. the STRUCK-THROUGH "was" price, and the paragraph below explains why
            # that distinction cost a false alarm. Signed in, the same page reads $7.13.
            # THE PRICE WE PAY IS `--current`. Evidence is the DOM, not the class names:
            # signed in, `current` renders at 36px and `original` at 16px STRUCK THROUGH,
            # on the pouch, the neck fan and the kayak seat alike. So `original` is the
            # inflated "was" price. scrape.py prefers `original` and calls that "the real
            # price"; that is a CONSERVATIVE OVER-ESTIMATE, not what we pay, and reading it
            # here overstated the pouch at $4.96 against a real $2.38, which nearly became a
            # false six-kit alarm. Both nodes are still tried, current first.
            # SIGNED OUT, NEITHER NODE IS OUR PRICE: `current` collapses to the $1.09
            # new-shopper bait and `original` to a different inflated reference. Hence
            # `signed_in`, which is reported rather than silently trusted.
            # NO BODY-TEXT FALLBACK HERE, ON PURPOSE. There used to be one, and on a DEAD
            # page it returned the price of a RECOMMENDATION, not the product: the "can not
            # be found" page rendered "FONKEN Full View Waterproof Case ... $4.99" from the
            # "More to love" carousel, and the fallback reported 4.99 as OUR item's price.
            # A number scraped from a carousel is worse than no number, because it looks
            # exactly like a reading. The DOM selectors are the authority; if they are
            # absent, the read is degraded and price stays None.
            price = None
            for sel in ("[class*='price-default--current' i]",
                        "[class*='price-default--original' i]"):
                try:
                    el = page.query_selector(sel)
                    if el:
                        price = _price_from_text(el.inner_text())
                except Exception:
                    pass
                if price is not None:
                    break
            # Cookie first: authoritative, and the only thing that works on a PDP. The text
            # fallback stays for backends that can only hand back a string.
            signed_in = self.signed_in()
            if signed_in is None:
                signed_in = _looks_signed_in(text)
            variants = []
            for el in page.query_selector_all("[class*='sku-item--title'] span, "
                                              "[class*='sku-item--image'] img, "
                                              "[data-sku-col], .sku-property-text"):
                try:
                    t = (el.get_attribute("alt") or el.inner_text() or "").strip()
                    if t and t not in variants:
                        variants.append(t)
                except Exception:
                    continue
            return PageRead(product_id, m.group(1) if m else None, title, price,
                            variants, text, signed_in=signed_in)
        except Exception as e:
            return PageRead(product_id, error=f"{type(e).__name__}: {str(e)[:160]}")
        finally:
            try:
                page.close()
            except Exception:
                pass


class BrowserlessBackend(Backend):
    """Hosted chromium over CDP.

    Reads BROWSERLESS_WS_URL and BROWSERLESS_TOKEN from the environment and HARD-EXITS if
    either is missing, rather than silently falling back to the stub. A checker that
    quietly degrades to fixtures would report a dead supplier as healthy, which is the
    exact failure it exists to prevent (same reasoning as list.fees_model() refusing to
    default a fee rate).
    """
    name = "browserless"

    def __init__(self, ship_to="US", timeout_ms=45000):
        ws = os.environ.get("BROWSERLESS_WS_URL", "").strip()
        token = os.environ.get("BROWSERLESS_TOKEN", "").strip()
        if not ws or not token:
            sys.exit("Missing BROWSERLESS_WS_URL / BROWSERLESS_TOKEN. Set both in the "
                     "environment and start a NEW session (env is copied at start).")
        sep = "&" if "?" in ws else "?"
        self.endpoint = f"{ws}{sep}token={token}"
        self.ship_to = ship_to
        self.timeout_ms = timeout_ms
        from playwright.sync_api import sync_playwright
        self._pw = sync_playwright().start()
        self._browser = self._pw.chromium.connect_over_cdp(self.endpoint)

    def close(self):
        try:
            self._browser.close()
        finally:
            self._pw.stop()

    def fetch(self, product_id):
        cid = canon(product_id)
        url = f"https://www.aliexpress.us/item/{cid}.html?shipTo={self.ship_to}"
        page = self._browser.new_page()
        try:
            resp = page.goto(url, timeout=self.timeout_ms, wait_until="domcontentloaded")
            # The PDP hydrates after DOMContentLoaded. Without this wait the render is
            # indistinguishable from the SPA shell, which would defeat the entire point.
            try:
                page.wait_for_load_state("networkidle", timeout=15000)
            except Exception:
                pass
            final = page.url
            m = re.search(r"/item/(\d+)", final)
            text = page.inner_text("body")[:20000]
            title = None
            for sel in ("h1", "[data-pl='product-title']", "meta[property='og:title']"):
                try:
                    el = page.query_selector(sel)
                    if el:
                        title = (el.get_attribute("content") if sel.startswith("meta")
                                 else el.inner_text()).strip()
                        if title:
                            break
                except Exception:
                    continue
            price = None
            pm = re.search(r"\$\s?([0-9]+(?:\.[0-9]{2})?)", text)
            if pm:
                price = float(pm.group(1))
            variants = []
            for el in page.query_selector_all("[data-sku-col], .sku-property-text, "
                                              "[class*='sku-property'] span"):
                try:
                    t = (el.inner_text() or "").strip()
                    if t and t not in variants:
                        variants.append(t)
                except Exception:
                    continue
            return PageRead(product_id, m.group(1) if m else None, title, price,
                            variants, text,
                            None if (resp is None or resp.status < 400)
                            else f"HTTP {resp.status}")
        except Exception as e:
            return PageRead(product_id, error=f"{type(e).__name__}: {str(e)[:160]}")
        finally:
            try:
                page.close()
            except Exception:
                pass


def classify(read: PageRead, want_variant: str | None = None) -> Verdict:
    """PageRead -> Verdict. See the three rules in the module docstring.

    KNOWN LIMIT, structural rather than a bug: this only sees a death the PAGE ADMITS. It
    cannot see a SUBSTITUTION, where the seller keeps the id, keeps the category and keeps a
    title rendering, and swaps the product underneath. Measured 2026-09-21 on the dead pouch:
    a dead page renders BOTH a title and a price ("PVC Transparent Waterproof Phone Pouch",
    $1.33), so a title is not evidence of life and the absence of a marker is not proof of it
    either. Catching a substitution needs the page's photos compared against ours, which
    nothing here does.
    """
    pid = read.requested_id
    if read.error:
        return Verdict(pid, UNREADABLE, f"read failed: {read.error}", read)

    # Rule 2: canonicalise BEFORE comparing, or every legacy 1005 link is a false alarm.
    want = canon(pid)
    if read.final_id and read.final_id != want:
        return Verdict(pid, DEAD,
                       f"redirected to a DIFFERENT product {read.final_id} "
                       f"(requested {want}). This is the neck fan failure.", read)

    low = (read.text or "").lower()
    for marker in DEAD_MARKERS:
        if marker in low:
            return Verdict(pid, DEAD, f"page says {marker!r}", read)

    # Rule 1: a render with no title is a FAILED READ. Do not let it print as absent.
    if not read.title:
        return Verdict(pid, UNREADABLE,
                       "rendered page carried no title. Treat as a failed read, NOT as a "
                       "dead product: the un-rendered SPA shell looks exactly like this.",
                       read)

    if want_variant:
        hay = [v.lower() for v in read.variants]
        if not any(want_variant.lower() in v for v in hay):
            return Verdict(pid, DEAD,
                           f"product alive but required variant {want_variant!r} is gone "
                           f"(saw {read.variants[:8]})", read, missing_variant=want_variant)

    if read.signed_in is False:
        return Verdict(pid, ALIVE,
                       f"title + price present ({read.price}). WARNING: the page rendered "
                       f"SIGNED OUT, so that price is the new-shopper promo and NOT what "
                       f"we pay. Sign in and re-read before quoting it.", read)
    return Verdict(pid, ALIVE, f"title + price present ({read.price})", read)


def check(backend: Backend, product_id: str, want_variant=None, retries=1) -> Verdict:
    """Check one product, retrying an UNREADABLE once.

    The retry mirrors audit_specifics.py, which retries the transient 25001 the Inventory
    API throws on random SKUs. A hosted browser has the same class of flake (a cold page,
    a slow hydrate). Retrying a DEAD verdict would be wrong, so only UNREADABLE retries.
    """
    v = classify(backend.fetch(product_id), want_variant)
    attempts = 0
    while v.status == UNREADABLE and attempts < retries:
        attempts += 1
        v = classify(backend.fetch(product_id), want_variant)
        if v.status != UNREADABLE:
            v.reason += f" (recovered on retry {attempts}; first read failed)"
    return v


def components():
    """(kit, tier, component name, canonical id, cost, note) from fulfillment.json."""
    d = json.loads((HERE / "fulfillment.json").read_text(encoding="utf-8"))
    for p in d["products"]:
        kit = p.get("key") or str(p.get("itemId"))
        for t in (p.get("tiers") or []):
            for c in (t.get("components") or []):
                m = re.search(r"/item/(\d+)", c.get("supplierUrl", "") or "")
                if m:
                    yield (kit, t.get("tier") or "-", c.get("name"), canon(m.group(1)),
                           c.get("cost"), c.get("note") or "")


def by_blast_radius():
    """Distinct products, MOST-SHARED FIRST, with the kits each one would take down.

    36 components are not 36 equal risks and checking them in registry order buries the
    dangerous ones. The floating pouch alone sits in SIX kits: one death there breaks six
    listings, while a single-use part breaks one. If a run has to be cut short, or a
    captcha burns the budget, the first rows are the ones worth having.
    """
    agg = {}
    for kit, tier, name, cid, cost, note in components():
        e = agg.setdefault(cid, {"kits": set(), "name": name, "costs": set()})
        e["kits"].add(kit)
        e["costs"].add(cost)
    return sorted(agg.items(), key=lambda kv: (-len(kv[1]["kits"]), kv[0]))


def checklist(top=0):
    """Print a MANUAL check sheet. No backend, no credential, no desktop required.

    WHY THIS EXISTS: the owner of this store works from an iPad and a phone. Every
    "render the page in Chrome" instruction in this repo, and the LocalBackend above,
    silently assume a desktop OS that playwright can drive. Neither is reachable from
    iOS. Without this, an iPad-only owner has NO route to the one check that catches
    the failure class that has broken this store twice.

    A phone browser renders AliExpress perfectly well. The bottleneck was never the
    rendering, it was doing 36 of them by hand. Blast-radius ordering fixes that: the
    top 4 products cover 13 of the kit-slots, so ten minutes of tapping retires most of
    the risk. That is a far better answer than a perfect automated check nobody can run.
    """
    rows = by_blast_radius()
    if top:
        rows = rows[:top]
    covered = sorted({k for _, e in rows for k in e["kits"]})
    print("MANUAL SUPPLIER CHECK SHEET")
    print("Open each link on any phone/tablet browser. Three things to confirm:\n")
    print("  1. DID THE URL CHANGE? If the address bar ends in a DIFFERENT item number")
    print("     than the one shown here, the product is DEAD. That is the neck-fan")
    print("     failure: the page loads fine, it is simply a different product now.")
    print("  2. IS THE NAMED VARIANT STILL THERE? A live product whose variant vanished")
    print("     is still unfulfillable. That is what broke Beach v3's pink pouch.")
    print("  3. DOES THE PRICE STILL MATCH? Note it if it moved; margins are computed")
    print("     off these.")
    print("\nAnything unavailable, sold out, or refusing to load = report it, do NOT")
    print("assume it is fine. An unread page is an unknown, never a pass.\n")
    print(f"{len(rows)} product(s), highest blast radius first. "
          f"Covers {len(covered)} kit(s).\n")
    for i, (cid, e) in enumerate(rows, 1):
        n = len(e["kits"])
        costs = sorted(c for c in e["costs"] if c is not None)
        print(f"{i}. {e['name'][:60]}")
        print(f"   AT RISK: {n} kit{'s' if n > 1 else ''} -> {sorted(e['kits'])}")
        print(f"   RECORDED COST: {costs}")
        print(f"   EXPECT ITEM ID: {cid}")
        print(f"   https://www.aliexpress.us/item/{cid}.html?shipTo=US")
        print()
    print("SHIP-TO MUST READ US, AND THE LINK ALONE DOES NOT GUARANTEE IT.")
    print("Measured 2026-08-16: these exact aliexpress.us links redirected a phone to")
    print("ja.aliexpress.com with gatewayAdapt=usa2jpn4itemAdapt, the JAPANESE storefront,")
    print("quoting JPY with Japanese shipping. The item IDs were UNAFFECTED, so the")
    print("identity check still held, but every PRICE read there was meaningless for our")
    print("margins. Set region=United States and currency=USD in AliExpress's own settings,")
    print("then confirm the domain stays aliexpress.us and prices read in dollars.")
    print("A price checked on the wrong storefront is worse than no price, because it")
    print("looks exactly like a real reading.")


def check_pasted(urls):
    """Verify links COPIED FROM A PHONE against what the registry expects.

    WHY: the manual sheet's first check is "did the item id in the address bar change",
    and iPhone Safari collapses the URL to the bare domain, so the one check that catches
    the neck-fan failure is the one the device hides. Share -> Copy Link always yields the
    real final URL, so the owner pastes links back and the comparison happens HERE instead
    of in their head. Mechanical beats squinting at a truncated address bar.

    Canonicalises both sides, so a legacy 1005 link that legitimately lands on its 3256
    form is NOT reported as a redirect.
    """
    expected = {cid: e for cid, e in by_blast_radius()}
    print("PASTED-LINK CHECK\n")
    bad = 0
    for u in urls:
        m = re.search(r"/item/(\d+)", u)
        if not m:
            print(f"  ?  could not find an item id in: {u[:70]}")
            bad += 1
            continue
        got = canon(m.group(1))
        e = expected.get(got)
        if e:
            n = len(e["kits"])
            print(f"  OK    {got}  matches registry  ({n} kit{'s' if n > 1 else ''}: "
                  f"{e['name'][:38]})")
        else:
            # The id is real but is not one we track. On a link copied FROM one of our
            # own checklist pages that means the page redirected, i.e. the neck-fan death.
            print(f"  DEAD  {got}  is NOT a product this registry tracks.")
            print(f"        If you copied this from a checklist link, the page redirected "
                  f"and that product is gone.")
            bad += 1
    print(f"\n{bad} problem(s).")
    return 10 if bad else 0


def selftest(backend):
    """Acceptance test: the backend MUST separate the known-dead from the known-live.

    Deliberately not a unit test of internals. It asserts the one property that makes this
    module worth running, and it is the property every cheap checker fails: a plain HTTP
    fetch returns 200 for a dead product and a live one alike.
    """
    print(f"ACCEPTANCE TEST (backend={backend.name})")
    cases = [(KNOWN_DEAD, DEAD, "Beach v3 pouch, unavailable under US ship-to"),
             (KNOWN_LIVE, ALIVE, "pro-dive base, confirmed live 2026-08-02")]
    bad = 0
    for pid, want, why in cases:
        v = check(backend, pid)
        good = v.status == want
        bad += not good
        print(f"  {pid}  expect {want:<10} got {v.status:<10} "
              f"{'PASS' if good else 'FAIL'}   {why}")
        print(f"      {v.reason}")
    if bad:
        print(f"\nFAILED. {bad} case(s) wrong. This backend must NOT be used to clear a "
              f"supplier: it cannot tell a dead product from a live one.")
        return 1
    print("\nPASSED. Backend separates dead from live.")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Live AliExpress supplier checks")
    ap.add_argument("--backend", choices=["stub", "local", "browserless"], default="stub")
    ap.add_argument("--headless", action="store_true",
                    help="local backend only. Use ONLY after the profile is captcha-warm; "
                         "run headed once first.")
    ap.add_argument("--top", type=int, default=0,
                    help="with --all, check only the N highest blast-radius products")
    ap.add_argument("--selftest", action="store_true",
                    help="run the dead-vs-live acceptance test and exit")
    ap.add_argument("--id", help="check a single product id")
    ap.add_argument("--variant", help="require this variant label to still exist")
    ap.add_argument("--all", action="store_true",
                    help="check every component in fulfillment.json")
    ap.add_argument("--checklist", action="store_true",
                    help="print a MANUAL check sheet (no backend, works from a phone)")
    ap.add_argument("--pasted", nargs="+", metavar="URL",
                    help="verify links copied from a phone against the registry")
    args = ap.parse_args()

    # Needs no backend at all, so it runs before any credential or browser is touched.
    if args.checklist:
        checklist(args.top)
        return 0

    if args.pasted:
        return check_pasted(args.pasted)

    if args.backend == "stub":
        backend = StubBackend()
    elif args.backend == "local":
        backend = LocalBackend(headless=args.headless)
    else:
        backend = BrowserlessBackend()
    if args.backend == "stub" and not args.selftest:
        print("NOTE: stub backend. Proves the LOGIC, never the PRODUCT. For a real answer "
              "use --backend local, which is the PROVEN path (a 38-product live audit ran "
              "on it 2026-09-21). browserless is DECLINED by the owner, so this note used "
              "to point at the one backend that must not be used. See "
              "docs/map/processes/CONTEXT.md.\n")
    try:
        if args.selftest:
            return selftest(backend)
        if args.id:
            v = check(backend, args.id, args.variant)
            print(f"{v.product_id}  {v.status}\n  {v.reason}")
            return 0 if v.ok else 10
        if args.all:
            rows = by_blast_radius()
            if args.top:
                rows = rows[:args.top]
            print(f"Checking {len(rows)} DISTINCT products, highest blast radius first "
                  f"(backend={backend.name})\n")
            bad, unreadable = [], []
            for cid, e in rows:
                v = check(backend, cid)
                n = len(e["kits"])
                print(f"  {v.status:<10} {cid:<20} {n} kit{'s' if n > 1 else ''}  "
                      f"{(e['name'] or '')[:44]}")
                if v.status == DEAD:
                    bad.append((cid, e, v))
                    print(f"      {v.reason}")
                    print(f"      BREAKS: {sorted(e['kits'])}")
                elif v.status == UNREADABLE:
                    unreadable.append((cid, e, v))
                    print(f"      {v.reason}")

            print(f"\n{'='*74}")
            if bad:
                print(f"DEAD: {len(bad)} product(s). Every kit listed is unfulfillable as "
                      f"documented until its BOM is repaired.")
                for cid, e, v in bad:
                    print(f"  {cid}  {e['name'][:40]}  -> {sorted(e['kits'])}")
            else:
                print("No DEAD products.")
            if unreadable:
                # Loudly NOT a clean bill of health. This is the whole point of the third
                # verdict: an unread product is an unknown, and silence would make it look
                # checked.
                print(f"\nUNREADABLE: {len(unreadable)} product(s) were NOT checked. This is "
                      f"NOT a pass.\n  Re-run these before treating the audit as complete.")
                for cid, e, v in unreadable:
                    print(f"  {cid}  {e['name'][:40]}")
            return 10 if (bad or unreadable) else 0
        ap.print_help()
        return 0
    finally:
        backend.close()


if __name__ == "__main__":
    sys.exit(main())
