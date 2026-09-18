#!/usr/bin/env python3
"""pinterest_pins_ui.py - post wavebreak8 pins by driving the Pinterest WEB UI with Playwright.

WHY THIS EXISTS. The API path (marketing_pins_post.py) is blocked on a scope the app does not
have: the token reads fine and cannot write, and a POST to /v5/pins answers 401 with body
`Missing: ['boards:write', 'pins:write']`. Scopes come from Pinterest app review, not from the
client, so no amount of code fixes it. This script goes around the API entirely: it drives the
same web UI a human would use, which needs NO scope at all.

WHAT IT IS AND IS NOT:
  - It IS a real fallback that works with the token we already have (it does not use the token).
  - It is NOT proven. It has never posted a pin. Expect to debug the first run, and read the
    printed step log rather than assuming a silent success.
  - It needs a RENDERED browser on a RESIDENTIAL IP, so it runs on the DESKTOP, not from a
    cloud session. A datacenter IP gets a captcha wall from Pinterest the same way AliExpress
    serves one (see the cloud-session section of CLAUDE.md).
  - It is SLOWER and more fragile than the API. If the API ever gets pins:write, use that.

SHARED STATE, DELIBERATELY. This writes the SAME state file as marketing_pins_post.py
(docs/marketing/pinterest_posted.json) and reads the SAME COPY dict from marketing_pins.py, so
the two paths are interchangeable and a listing posted by one is skipped by the other. That is
what makes this a fallback rather than a second, divergent channel.

LOGIN: uses a PERSISTENT browser profile (product data/pinterest_profile/) so the owner signs in
ONCE and later runs reuse the session. The first run is HEADED on purpose: sign in, then let it
continue. Never put the Pinterest password in this repo or in chat.

SAFE BY DEFAULT:
    python pinterest_pins_ui.py                  # dry-run: prints the batch, opens nothing
    python pinterest_pins_ui.py --commit         # post up to --max pins LIVE
    python pinterest_pins_ui.py --commit --max 1 # one pin, for the first real test
    python pinterest_pins_ui.py --commit --only cruise-kit
    python pinterest_pins_ui.py --headless       # after the profile is warm

NO em dashes anywhere (project rule).
"""
import json
import sys
import time
from pathlib import Path

import list as L
from marketing_pins import COPY
from marketing_pins_post import BOARDS, STATE, load_state, primary_image, save_state

ROOT = Path(__file__).parent
LISTINGS = ROOT / "listings.json"
PROFILE = ROOT / "product data" / "pinterest_profile"
PIN_BUILDER = "https://www.pinterest.com/pin-builder/"


def build_pin_builder_url(image_url, desc, link):
    """Pre-fill the pin builder from query params.

    This is the robust path: it lands on a form that is already filled, so the script only has
    to confirm the board and click Publish. Clicking through an empty builder is far more
    brittle because Pinterest changes that markup often.
    """
    import urllib.parse
    params = {
        "url": link,
        "media": image_url,
        "description": desc,
    }
    return PIN_BUILDER + "?" + urllib.parse.urlencode(params)


def post_one(page, key, c, lst, image_url, link):
    """Drive the pin builder for one listing. Returns True on a published pin.

    Every step prints, because a UI flow that fails silently is indistinguishable from one that
    worked, which is the exact failure shape this repo keeps paying for.
    """
    desc = c["desc"] + "\n\n" + " ".join(c["tags"])
    url = build_pin_builder_url(image_url, desc, link)
    print(f"  opening pin builder")
    page.goto(url, wait_until="domcontentloaded")
    page.wait_for_timeout(4000)

    # The board picker. Pinterest renders it as a dropdown; the exact selector is the fragile
    # part of this script, so a miss is reported rather than swallowed.
    board = c["board"]
    try:
        picker = page.locator("[data-test-id='board-dropdown-select-button']").first
        if picker.count() == 0:
            picker = page.get_by_role("button", name="Choose a board").first
        picker.click(timeout=8000)
        page.wait_for_timeout(1500)
        page.get_by_text(board, exact=True).first.click(timeout=8000)
        page.wait_for_timeout(1000)
        print(f"  board selected: {board}")
    except Exception as e:  # noqa: BLE001
        print(f"  BOARD PICK FAILED ({type(e).__name__}). Not publishing this pin.")
        print("  The pin builder is open and pre-filled. Finish it by hand, or fix the selector.")
        return False

    try:
        page.get_by_role("button", name="Publish").first.click(timeout=8000)
        page.wait_for_timeout(5000)
        print("  clicked Publish")
        return True
    except Exception as e:  # noqa: BLE001
        print(f"  PUBLISH CLICK FAILED ({type(e).__name__}). Check the browser window.")
        return False


def main():
    args = sys.argv[1:]
    commit = "--commit" in args
    headless = "--headless" in args
    force = "--force" in args
    only = args[args.index("--only") + 1] if "--only" in args else None
    max_n = int(args[args.index("--max") + 1]) if "--max" in args else 3

    data = json.loads(LISTINGS.read_text(encoding="utf-8"))
    state = load_state()
    posted = state["posted"]

    candidates = []
    for lst in data["listings"]:
        key = lst["key"]
        if only and key != only:
            continue
        c = COPY.get(key)
        if not c:
            continue
        if key in posted and not force:
            continue
        candidates.append((lst, c))

    if not candidates:
        print("Nothing to post (all done, or --only key not found, or no COPY). Use --force.")
        return

    to_post = candidates[:max_n]
    print(f"mode={'COMMIT (LIVE post)' if commit else 'DRY-RUN'}  "
          f"{len(to_post)} of {len(candidates)} candidate(s), max {max_n}\n")

    ebay_token = L.mint_access_token()  # to resolve each listing's primary image
    plan = []
    for lst, c in to_post:
        key = lst["key"]
        board_id = BOARDS.get(c["board"], "")
        link = f"https://www.ebay.com/itm/{lst['itemId']}"
        sku = lst["tiers"][0]["skus"][0]
        img = primary_image(sku, ebay_token, lst.get("groupKey", ""))
        print(f"[{key}] board={c['board']!r}")
        if not board_id:
            print("  NOTE: board id not filled in BOARDS. The UI path does not need the id, but")
            print("  the board must EXIST on Pinterest or the picker will not find it.")
        if not img:
            print("  SKIP: no primary image found for the listing.")
            continue
        print(f"  image: {img}")
        print(f"  link : {link}")
        plan.append((key, c, lst, img, link))

    if not commit:
        print("\nDRY-RUN done. Nothing opened, nothing posted. Add --commit to post for real.")
        return

    if not plan:
        print("\nNothing postable. Not opening a browser.")
        return

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("Playwright not installed. Run: pip install playwright && playwright install chromium")

    PROFILE.mkdir(parents=True, exist_ok=True)
    print(f"\nOpening browser (profile: {PROFILE}). Sign in if prompted.\n")
    done = 0
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(str(PROFILE), headless=headless)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        for key, c, lst, img, link in plan:
            print(f"[{key}]")
            if post_one(page, key, c, lst, img, link):
                posted[key] = {"pinId": None, "ts": int(time.time()), "via": "ui"}
                save_state(state)
                done += 1
            time.sleep(3)
        ctx.close()

    print(f"\nPosted {done} pin(s) via the UI. State: {STATE}")
    print("VERIFY BY HAND: open the board and confirm the pin is there and links to the listing.")
    print("A UI flow that reports success is not proof a pin exists.")


if __name__ == "__main__":
    main()
