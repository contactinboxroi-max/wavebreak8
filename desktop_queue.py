#!/usr/bin/env python3
"""desktop_queue.py - supplier checks that only the desktop can do, run when a desktop session opens.

WHY (2026-09-23). A cloud session cannot read a signed-in AliExpress page (CAPTCHA from a
datacenter IP) or even load the gallery images (403), so some checks can only happen on the
owner's desktop. Those used to live in prose ("next time you are on the desktop..."), and
prose does not fire. This file is the queue; `product data/desktop_queue.json` is the list.

  python desktop_queue.py            # list what is pending
  python desktop_queue.py --hook     # same, worded for the SessionStart hook (no browser)
  python desktop_queue.py --run      # read each pending product on the desktop
  python desktop_queue.py --run --headed   # when --run reports a CAPTCHA: solve it once

`--run` is READ-ONLY: no cart, no purchase, no sign-in. It reuses supplier_check's
LocalBackend (warm profile, US ship-to, captcha detection) for the page read, saves a
full-page screenshot and the gallery images under `product data/desktop_checks/<id>/`, and
marks the item "read". It does NOT mark anything "done": the questions in the queue are
answered by LOOKING at what it saved, and a person or a session writes the answer down.

The hook deliberately runs no browser. A hung page must never block a session from starting.
"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
QUEUE = HERE / "product data" / "desktop_queue.json"
OUT = HERE / "product data" / "desktop_checks"


def load():
    try:
        return json.loads(QUEUE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []


def pending(q):
    return [i for i in q if i.get("status") == "pending"]


def show(q, hook=False):
    p = pending(q)
    if not p:
        if not hook:
            print("desktop queue: nothing pending")
        return
    print(f"DESKTOP QUEUE: {len(p)} supplier check(s) waiting for this desktop.")
    for i in p:
        print(f"  - {i['name']} ({i['id']}), queued {i['added']}")
    if hook:
        print("Claude: run `python desktop_queue.py --run` now, before other work, then look at")
        print("the saved screenshots and answer each queued question for the owner in plain words.")


def gallery_urls(pid):
    """Gallery image URLs from the saved API reply, if a cloud session already read it."""
    raw = HERE / "product data" / "ae_api" / f"{pid}.product.json"
    try:
        r = json.loads(raw.read_text(encoding="utf-8"))["aliexpress_ds_product_get_response"]["result"]
        return [u for u in r["ae_multimedia_info_dto"]["image_urls"].split(";") if u]
    except (OSError, ValueError, KeyError):
        return []


def run(q, headed=False):
    import requests
    import supplier_check as SC
    todo = pending(q)
    if not todo:
        print("desktop queue: nothing pending")
        return 0
    be = SC.LocalBackend(headless=not headed)
    rc = 0
    try:
        for item in todo:
            pid = item["id"]
            d = OUT / pid
            d.mkdir(parents=True, exist_ok=True)
            r = be.fetch(pid)
            if r.error:
                print(f"{pid}: READ FAILED: {r.error}")
                if "CAPTCHA" in r.error:
                    print("  Re-run with --headed and solve it once; the profile stays warm.")
                rc = 1
                continue
            # Screenshot a fresh page: fetch() closes its own. Best effort, the read above stands.
            page = be._ctx.new_page()
            try:
                page.goto(f"https://www.aliexpress.us/item/{pid}.html?shipTo=US",
                          timeout=45000, wait_until="domcontentloaded")
                page.wait_for_timeout(5000)
                page.screenshot(path=str(d / "page.png"), full_page=True)
            except Exception as e:
                print(f"  screenshot failed: {type(e).__name__}")
            finally:
                page.close()
            saved = 0
            for n, u in enumerate(gallery_urls(pid)):
                try:
                    g = requests.get(u, timeout=20)
                    if g.status_code == 200 and "image" in g.headers.get("content-type", ""):
                        (d / f"gallery_{n}.jpg").write_bytes(g.content)
                        saved += 1
                except requests.RequestException:
                    pass
            item.update(status="read", read=time.strftime("%Y-%m-%d"), result={
                "title": r.title, "price": r.price, "signed_in": r.signed_in,
                "variants": r.variants[:40], "gallery_saved": saved,
                "folder": str(d.relative_to(HERE))})
            print(f"{pid}: {r.title}")
            print(f"  price ${r.price}  signed in: {r.signed_in}"
                  + ("" if r.signed_in else "  (NOT signed in: this price is the new-shopper bait)"))
            print(f"  saved page.png and {saved} gallery image(s) to {d.relative_to(HERE)}")
            print("  questions to answer from those images:")
            for qn in item["questions"]:
                print(f"   - {qn}")
    finally:
        be.close()
    QUEUE.write_text(json.dumps(q, indent=2) + "\n", encoding="utf-8")
    return rc


if __name__ == "__main__":
    a = sys.argv[1:]
    q = load()
    if "--run" in a:
        sys.exit(run(q, headed="--headed" in a))
    show(q, hook="--hook" in a)
