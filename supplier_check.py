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
  1. The neck fan: the old URL quietly redirects to a DIFFERENT fan, so the page loads
     fine and nothing flags it. The listing is now unfulfillable.
  2. Beach v3's BOM broke in TWO places in 11 days: the floating pouch went dead under US
     ship-to, and the cash pouch lost the photographed colour and doubled in price.
Both were found by a human eventually. Neither was found by a script.

BACKENDS
--------
  StubBackend        fixtures from disk. Lets the LOGIC be tested and reviewed before any
                     credential exists, and keeps the acceptance test runnable offline.
  BrowserlessBackend a hosted chromium driven over CDP. Chromium in THIS container cannot
                     reach the network at all (ERR_CONNECTION_RESET even on example.com
                     while curl gets 200, re-measured 2026-08-06), so the browser has to
                     live somewhere else.

THREE RULES THE CLASSIFIER OBEYS, EACH PAID FOR BY A REAL INCIDENT
------------------------------------------------------------------
1. UNREADABLE IS NOT DEAD, AND IT IS NOT ALIVE. It is its own verdict. The aspect audit
   printed "0 aspects" for a failed Inventory read and produced a false store-wide alarm;
   a read failure wearing the costume of a real finding is the single most expensive bug
   shape in this repo. A render that yields no title is a FAILED READ, not an absent
   product.
2. A REDIRECT TO A DIFFERENT PRODUCT IS DEATH, not a pass. That is literally the neck fan.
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
KNOWN_DEAD = "3256811604169448"   # neck fan supplier, confirmed dead 2026-07-29
KNOWN_LIVE = "3256804453967780"   # pro-dive base, confirmed live in the 2026-08-02 audit

ALIVE, DEAD, UNREADABLE = "ALIVE", "DEAD", "UNREADABLE"

# Rendered-page markers. Deliberately checked against RENDERED text, never raw HTML: the
# shell contains none of these either way, which is the whole reason a fetch cannot decide.
DEAD_MARKERS = (
    "item unavailable", "no longer available", "product not found",
    "this item is no longer", "sold out", "item removed",
    "currently unavailable", "page not found",
)


@dataclass
class PageRead:
    """What a backend returns. `error` set means the READ failed, not that the item died."""
    requested_id: str
    final_id: str | None = None
    title: str | None = None
    price: float | None = None
    variants: list = field(default_factory=list)
    text: str = ""
    error: str | None = None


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
    """PageRead -> Verdict. See the three rules in the module docstring."""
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


def selftest(backend):
    """Acceptance test: the backend MUST separate the known-dead from the known-live.

    Deliberately not a unit test of internals. It asserts the one property that makes this
    module worth running, and it is the property every cheap checker fails: an HTTP fetch
    calls the dead neck fan a healthy 200.
    """
    print(f"ACCEPTANCE TEST (backend={backend.name})")
    cases = [(KNOWN_DEAD, DEAD, "neck fan, confirmed dead 2026-07-29"),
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
    ap.add_argument("--backend", choices=["stub", "browserless"], default="stub")
    ap.add_argument("--selftest", action="store_true",
                    help="run the dead-vs-live acceptance test and exit")
    ap.add_argument("--id", help="check a single product id")
    ap.add_argument("--variant", help="require this variant label to still exist")
    ap.add_argument("--all", action="store_true",
                    help="check every component in fulfillment.json")
    args = ap.parse_args()

    backend = StubBackend() if args.backend == "stub" else BrowserlessBackend()
    if args.backend == "stub" and not args.selftest:
        print("NOTE: stub backend. Proves the LOGIC, never the PRODUCT. Use "
              "--backend browserless for a real answer.\n")
    try:
        if args.selftest:
            return selftest(backend)
        if args.id:
            v = check(backend, args.id, args.variant)
            print(f"{v.product_id}  {v.status}\n  {v.reason}")
            return 0 if v.ok else 10
        if args.all:
            rows = list(components())
            print(f"Checking {len(rows)} components from fulfillment.json\n")
            bad = []
            for kit, tier, name, cid, cost, note in rows:
                v = check(backend, cid)
                if not v.ok:
                    bad.append((kit, name, cid, v))
                print(f"  {v.status:<10} {cid:<20} {kit}/{tier}  {(name or '')[:40]}")
                if not v.ok:
                    print(f"      {v.reason}")
            print(f"\n{len(bad)} of {len(rows)} need attention.")
            for kit, name, cid, v in bad:
                print(f"  {v.status:<10} {kit}  {name}  {cid}")
            return 10 if bad else 0
        ap.print_help()
        return 0
    finally:
        backend.close()


if __name__ == "__main__":
    sys.exit(main())
