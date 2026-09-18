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
# Go STRAIGHT to the login form. The homepage works too, but it puts a "Log in" button between
# the owner and the thing they were asked to do, and a step that can be missed is a step that
# gets missed.
LOGIN_URL = "https://www.pinterest.com/login/"


def build_pin_builder_url(image_url, desc, link, board_id=None):
    """Pre-fill the pin builder from query params.

    This is the robust path: it lands on a form that is already filled, so the script only has
    to confirm the board and click Publish. Clicking through an empty builder is far more
    brittle because Pinterest changes that markup often.

    `board_id` is passed when known. Pinterest's builder has historically honoured it, and when
    it does the board-picker step disappears entirely, which removes the single most fragile
    part of this flow. It is NOT trusted: post_one still checks whether the picker is present,
    because a param that is silently ignored would otherwise publish to whatever board Pinterest
    defaults to, and a pin on the wrong board is worse than a pin that failed loudly.
    """
    import urllib.parse
    params = {
        "url": link,
        "media": image_url,
        "description": desc,
    }
    if board_id:
        params["board_id"] = board_id
    return PIN_BUILDER + "?" + urllib.parse.urlencode(params)


def dump_controls(page, key, tag):
    """Write every visible button/link/input to a file, so a selector is FIXED FROM EVIDENCE.

    THIS IS THE WHOLE POINT OF THE FUNCTION. The first real run of this script failed with
    `BOARD PICK FAILED (TimeoutError)` and the only useful thing to do with that is find out what
    the DOM actually contains, because guessing a selector is how this repo has burned time
    before (the sold_scout table parser silently discarded 100 rows on a guess about line 0).

    Never edit a selector from a screenshot or from memory. Read this file.
    """
    out = ROOT / "product data" / f"pinterest_dom_{key}_{tag}.txt"
    lines = [f"url: {page.url}", f"title: {page.title()}", ""]
    try:
        for sel, label in (("button", "BUTTON"), ("a[role='button']", "A-ROLE-BUTTON"),
                           ("[role='combobox']", "COMBOBOX"), ("input", "INPUT"),
                           ("[data-test-id]", "DATA-TEST-ID")):
            els = page.query_selector_all(sel)
            lines.append(f"--- {label} ({len(els)})")
            for e in els[:60]:
                try:
                    txt = (e.inner_text() or "").strip().replace("\n", " ")[:70]
                    tid = e.get_attribute("data-test-id") or ""
                    ph = e.get_attribute("placeholder") or ""
                    if txt or tid or ph:
                        lines.append(f"    text={txt!r} data-test-id={tid!r} placeholder={ph!r}")
                except Exception:
                    continue
    except Exception as exc:
        lines.append(f"dump failed: {type(exc).__name__}: {exc}")
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"  DOM dumped to {out}")


def find_board_option(page, board):
    """Click the board by NORMALISED text, not an exact string.

    `get_by_text(board, exact=True)` was the first version and it is brittle in two ways that
    both look like "the board does not exist": Pinterest may render the name with different
    spacing or capitalisation, and the option may sit inside a larger element whose text is not
    an exact match. Normalising (casefold, collapse whitespace, strip punctuation) removes the
    first class of failure entirely.
    """
    want = "".join(ch for ch in board.lower() if ch.isalnum() or ch == " ").split()

    def norm(s):
        return "".join(ch for ch in (s or "").lower() if ch.isalnum() or ch == " ").split()

    for sel in ("[role='option']", "[role='menuitem']", "div[role='button']", "button", "a"):
        for el in page.query_selector_all(sel):
            try:
                if norm(el.inner_text()) == want:
                    el.click(timeout=5000)
                    return True
            except Exception:
                continue
    return False


def is_signed_out(page):
    """True when Pinterest is showing an ANONYMOUS page, however clean it looks.

    THIS FUNCTION EXISTS BECAUSE THE FIRST VERSION OF THE CHECK WAS WRONG, and it was wrong in
    exactly the way this repo keeps paying for. It tested `"/login" in page.url`, and the actual
    signed-out state measured 2026-09-19 is a redirect to the bare homepage
    `https://www.pinterest.com/` with NO /login in the path at all. So the check passed a login
    wall as a good session, the script went on to look for a board picker that could not exist,
    and the failure surfaced as a misleading TimeoutError on a button click.

    The reliable signal is the ANONYMOUS MARKUP, read off a real dump (see
    product data/pinterest_dom_pro-dive-kit_publishfail.txt): `unauth-header`,
    `simple-login-button`, `simple-signup-button`, `fullPageSignupModal`, and a header offering
    "Join Pinterest for free". A signed-in page has none of those.

    NEVER infer a session from the URL alone, and never from the absence of an error.
    """
    url = (page.url or "").lower()
    if "/login" in url or "signup" in url:
        return True
    try:
        if page.query_selector("[data-test-id='unauth-header']"):
            return True
        if page.query_selector("[data-test-id='simple-login-button']"):
            return True
        if page.query_selector("[data-test-id='fullPageSignupModal']"):
            return True
    except Exception:
        return False
    return False


def post_one(page, key, c, lst, image_url, link, board_id=""):
    """Drive the pin builder for one listing. Returns True on a published pin.

    Every step prints, because a UI flow that fails silently is indistinguishable from one that
    worked, which is the exact failure shape this repo keeps paying for.
    """
    desc = c["desc"] + "\n\n" + " ".join(c["tags"])
    url = build_pin_builder_url(image_url, desc, link, board_id)
    print(f"  opening pin builder")
    page.goto(url, wait_until="domcontentloaded")
    page.wait_for_timeout(4000)

    board = c["board"]
    if is_signed_out(page):
        print("  NOT SIGNED IN. Pinterest served an ANONYMOUS page, so the builder is a login")
        print("  wall. The profile at product data/pinterest_profile has no session.")
        print("  Fix, once:   python pinterest_pins_ui.py --signin")
        dump_controls(page, key, "loginwall")
        return False

    # The board picker. A miss is reported WITH EVIDENCE rather than swallowed.
    try:
        # If the URL carried a board_id and Pinterest honoured it, the picker is already gone.
        already = page.locator("[data-test-id='board-dropdown-select-button']").first
        if already.count() == 0:
            already = page.get_by_role("button", name="Choose a board").first
        has_picker = already.count() > 0
        if not has_picker and board_id:
            print(f"  board_id was accepted from the URL, no picker to click")
        else:
            already.click(timeout=8000)
            page.wait_for_timeout(1500)
            if not find_board_option(page, board):
                raise RuntimeError(f"no option matched {board!r}")
            page.wait_for_timeout(1000)
            print(f"  board selected: {board}")
    except Exception as e:  # noqa: BLE001
        print(f"  BOARD PICK FAILED ({type(e).__name__}: {e}). Not publishing this pin.")
        dump_controls(page, key, "boardfail")
        print("  Read that file before changing a selector. The builder is open and pre-filled,")
        print("  so the pin can also be finished by hand from this window.")
        return False

    try:
        page.get_by_role("button", name="Publish").first.click(timeout=8000)
        page.wait_for_timeout(5000)
        print("  clicked Publish")
        return True
    except Exception as e:  # noqa: BLE001
        print(f"  PUBLISH CLICK FAILED ({type(e).__name__}). Check the browser window.")
        dump_controls(page, key, "publishfail")
        return False


def signin_mode():
    """Open a HEADED window AT THE PINTEREST LOGIN PAGE, wait for the owner to sign in, prove it.

    WHY A DEDICATED MODE: the script uses its OWN persistent profile
    (`product data/pinterest_profile`), so signing into Pinterest in a normal browser does
    NOTHING for it. Measured 2026-09-19: the owner signed in on their own browser and this
    profile still read SIGNED OUT, which is a genuinely confusing failure because everything
    LOOKS done. One headed run here fixes it permanently, because the profile is reused.

    *** THE FIRST VERSION OF THIS FUNCTION OPENED A BLANK PAGE AND THE OWNER SAT LOOKING AT IT. ***
    It created the context, printed "sign in in that window", and then polled for a URL
    containing pinterest.com WITHOUT EVER NAVIGATING. A fresh persistent context sits on
    `about:blank`, so the poll skipped every iteration for the full 5 minutes and the window
    stayed blank. The lesson is the same one this repo keeps relearning: an empty page and a
    page that has not loaded look identical, and a script that opens a window and does nothing
    is indistinguishable from one that is waiting. So the navigation is now EXPLICIT and the
    URL is PRINTED every few seconds, which is what makes a stall visible instead of silent.

    It then dumps the pin-builder DOM, so the selectors can be fixed from evidence in the same
    sitting rather than in a second round trip.

    The password is typed by the owner INTO THE BROWSER, never through this script and never
    into a file. Nothing here reads or stores a credential.
    """
    PROFILE.mkdir(parents=True, exist_ok=True)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(str(PROFILE), headless=False)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()

        # NAVIGATE FIRST. Without this the window is about:blank and every check below is
        # meaningless. Straight to the login URL so the form is in front of the owner rather
        # than a homepage whose "Log in" button has to be found.
        print("Opening Pinterest...")
        try:
            page.goto(LOGIN_URL, wait_until="domcontentloaded", timeout=60000)
        except Exception as exc:  # noqa: BLE001
            print(f"Could not load {LOGIN_URL} ({type(exc).__name__}). Check the network,")
            print("then re-run. Nothing was changed.")
            ctx.close()
            return
        page.wait_for_timeout(3000)
        print(f"  loaded: {page.url}")
        print("\nSIGN IN TO PINTEREST IN THE WINDOW THAT JUST OPENED.")
        print("  *** READ THIS BEFORE CLICKING ANYTHING. ***")
        print("  - DO NOT use 'Continue with Google'. Google refuses OAuth from any automated")
        print("    browser with 'This browser or app may not be secure'. That is Google-side")
        print("    detection, it is not fixable by masking the user agent, and this script will")
        print("    not attempt to defeat it.")
        print("  - IF PINTEREST SAYS 'Your account is connected to Google', the email and")
        print("    password fields will NOT work either, because Pinterest is demanding the")
        print("    Google button. Measured 2026-09-19 on the owner's account.")
        print("    *** THE FIX IS ONE CHECKBOX, FOUND 2026-09-19: ***")
        print("    In YOUR OWN browser, signed in as you already are:")
        print("      Pinterest -> Settings -> Security -> Login options")
        print("      UNCHECK 'Use your Google account to log in'")
        print("    That checkbox is what makes Pinterest demand the Google button. Unchecking it")
        print("    restores the email + password fields, and Pinterest will ask you to set a")
        print("    password if the account never had one. It is a normal account setting, it")
        print("    defeats nothing, and it is reversible.")
        print("    Then re-run this script and log in with email + password.")
        print("  - If you would rather not change that setting, post pins BY HAND from")
        print("    docs/marketing/pinterest_pins.md: the copy is written and ready to paste.")
        print("This script does not ask for or store your password.")
        print("Waiting up to 5 minutes. The URL prints as it changes.\n")

        signed_in = False
        for i in range(60):
            page.wait_for_timeout(5000)
            url = page.url or ""
            if i % 3 == 0:
                print(f"  [{i * 5:>3}s] {url[:80]}")
            # FAIL FAST on the two dead ends, because waiting five minutes for a page that can
            # never succeed is the silent-stall shape this function was already fixed for once.
            try:
                body = (page.inner_text("body") or "")[:600].lower()
            except Exception:
                body = ""
            if "may not be secure" in body or "couldn't sign you in" in body:
                print("\nGOOGLE REFUSED THE SIGN-IN ('browser may not be secure').")
                print("Nothing was changed. Do NOT retry the Google button. Set a Pinterest")
                print("password in your own browser (Settings -> Security), then re-run this.")
                dump_controls(page, "signin", "googleblock")
                ctx.close()
                return
            if "connected to google" in body:
                print("\nPINTEREST REQUIRES THE GOOGLE BUTTON FOR THIS ACCOUNT, so the email and")
                print("password fields cannot work. Nothing was changed.")
                print("FIX, one checkbox, in your own browser where you are already signed in:")
                print("  Pinterest -> Settings -> Security -> Login options")
                print("  UNCHECK 'Use your Google account to log in'")
                print("Then re-run this script and log in with email + password.")
                dump_controls(page, "signin", "googleconnected")
                ctx.close()
                return
            if "pinterest.com" not in url:
                continue
            if not is_signed_out(page):
                signed_in = True
                break

        if not signed_in:
            print("\nSTILL SIGNED OUT after 5 minutes. Nothing was changed.")
            print(f"  last url: {page.url}")
            print("If the window shows a signed-in Pinterest, the detection is wrong and the DOM")
            print("dump below is how to fix it:")
            dump_controls(page, "signin", "timeout")
            ctx.close()
            return

        print("\nSIGNED IN. The profile is now warm and later runs can be --headless.\n")
        # Dump the builder DOM now, while a session exists, so the board selector can be fixed
        # from evidence rather than guessed at.
        print("Dumping the pin-builder DOM so selectors can be fixed from evidence...")
        try:
            page.goto(PIN_BUILDER, wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(6000)
            dump_controls(page, "signin", "pinbuilder")
        except Exception as exc:  # noqa: BLE001
            print(f"  builder dump skipped ({type(exc).__name__})")
        print("\nNext:  python pinterest_pins_ui.py --commit --max 1")
        print("Then VERIFY BY HAND that the pin exists on the board. A UI flow reporting")
        print("success is not proof a pin exists.")
        input("Press Enter to close the browser...")
        ctx.close()


def main():
    args = sys.argv[1:]
    commit = "--commit" in args
    headless = "--headless" in args
    force = "--force" in args
    only = args[args.index("--only") + 1] if "--only" in args else None
    max_n = int(args[args.index("--max") + 1]) if "--max" in args else 3

    if "--signin" in args:
        signin_mode()
        return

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
            if post_one(page, key, c, lst, img, link, BOARDS.get(c["board"], "")):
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
