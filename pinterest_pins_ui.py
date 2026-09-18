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
import urllib.parse
from pathlib import Path

import list as L
from marketing_pins import COPY
from marketing_pins_post import BOARDS, STATE, load_state, primary_image, save_state

ROOT = Path(__file__).parent
LISTINGS = ROOT / "listings.json"
PROFILE = ROOT / "product data" / "pinterest_profile"
PIN_BUILDER = "https://www.pinterest.com/pin-builder/"
# Tall (2:3) pin images built by compose_pin_images.py. Preferred when present: Pinterest's feed
# is 2:3 while the eBay listing hero is 1:1, and these are UPLOADED so Pinterest hosts them.
PIN_IMG_DIR = ROOT / "kit images" / "pins"
# Go STRAIGHT to the login form. The homepage works too, but it puts a "Log in" button between
# the owner and the thing they were asked to do, and a step that can be missed is a step that
# gets missed.
LOGIN_URL = "https://www.pinterest.com/login/"
# The account's own handle. Used as a POSITIVE signed-in marker by is_signed_out: it cannot
# render on an anonymous page, so its presence proves a live session. Set from the account, not
# guessed.
ACCOUNT_HANDLE = "@hugiliron"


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


def robust_click(el, label, page):
    """Click an element, escalating through three strategies, and SAY which one worked.

    WHY THIS EXISTS: the first attempt to save a pin failed with
      `ElementHandle.click: Timeout 10000ms exceeded` and the log explained why:
      "subtree intercepts pointer events". Pinterest renders an overlay (a tooltip or the
      picker's own scrim) across the row, so a normal click is refused as un-clickable even
      though the element is visible, enabled and stable. That is a pointer-events problem, not
      a selector problem, and it is invisible in a DOM dump because the element LOOKS fine.

    So the strategies escalate, and the last one bypasses hit-testing entirely. Each attempt is
    printed, because "clicked it somehow" is not evidence that the intended control was clicked.
    """
    for name, attempt in (
        ("normal", lambda: el.click(timeout=8000)),
        # JS CLICK BEFORE FORCE, deliberately. force=True bypasses hit-testing and therefore
        # reports success while clicking whatever overlay is on top: measured 2026-09-19, a
        # force click on the board row printed "clicked ... via force" and saved NOTHING. A
        # false success is worse than a failure, so the strategy that dispatches the event at
        # the element comes first.
        ("js", lambda: el.evaluate("e => e.click()")),
        ("force", lambda: el.click(timeout=8000, force=True)),
    ):
        try:
            attempt()
            page.wait_for_timeout(1200)
            print(f"  clicked {label} via {name}")
            return True
        except Exception as exc:  # noqa: BLE001
            print(f"  click {label} via {name} failed ({type(exc).__name__})")
    return False


def choose_board(page, board):
    """Select the board and SAVE the pin. Returns True when a save was clicked.

    READ OFF THE REAL DOM, NOT GUESSED. `_probe_pin_builder.py` dumped the live builder on
    2026-09-19 and it contradicts three things this script originally assumed:

      1. THERE IS NO "Publish" BUTTON. The builder renders `Save` (one per draft stage, plus one
         per board row) and a `Next`. The original code looked for a button named "Publish" and
         timed out on a button that does not exist on this page.
      2. `board_id` IN THE URL DOES NOT SELECT THE BOARD. The picker flyout was still open and
         still reading "Choose a board" with all 7 boards listed. The old code printed "board_id
         was accepted from the URL" because its selectors matched nothing, which is an
         ABSENCE-based conclusion: "I could not find the picker" was reported as "there is no
         picker". Same costume as the login check that called a live session signed out.
      3. THE BOARD ROWS ARE ADDRESSABLE BY NAME: `[data-test-id='board-row-<Board Name>']`, each
         containing a `board-row-save-button-container`. So the board can be chosen EXACTLY, with
         no text-matching heuristics at all.

    So the flow is: open the picker if it is closed, click the named board row, which saves the
    pin to that board.
    """
    # The flyout may already be open (it was on the measured run). Only click to open if closed.
    if not page.query_selector("[data-test-id='board-picker-flyout']"):
        opened = False
        for sel in ("[data-test-id='board-dropdown-select-button']",
                    "[data-test-id='choose-board-button']"):
            el = page.query_selector(sel)
            if el:
                el.click(timeout=8000)
                page.wait_for_timeout(2500)
                opened = True
                break
        if not opened:
            # Last resort: the control that currently reads "Choose a board".
            for el in page.query_selector_all("div[role='button'], button, [role='combobox']"):
                try:
                    if "choose a board" in (el.inner_text() or "").lower():
                        el.click(timeout=6000)
                        page.wait_for_timeout(2500)
                        opened = True
                        break
                except Exception:
                    continue
        if not opened:
            print("  could not OPEN the board picker (no flyout and no control found)")
            return False

    # The board row, addressed EXACTLY by its data-test-id. No fuzzy text matching needed.
    row = page.query_selector(f"[data-test-id='board-row-{board}']")
    if not row:
        # Fall back to matching a row's text, for the case where the id carries different
        # punctuation from the board name.
        want = "".join(ch for ch in board.lower() if ch.isalnum())
        for el in page.query_selector_all("[data-test-id^='board-row-']"):
            tid = (el.get_attribute("data-test-id") or "").lower()
            if want in "".join(ch for ch in tid if ch.isalnum()):
                row = el
                break
    if not row:
        print(f"  BOARD ROW NOT FOUND for {board!r}. Boards visible:")
        for el in page.query_selector_all("[data-test-id^='board-row-']")[:12]:
            print(f"    {(el.get_attribute('data-test-id') or '')}")
        return False

    # THE ROW ITSELF IS THE SAVE CONTROL, AND IT MUST BE A JS CLICK.
    #
    # Measured 2026-09-19 by _probe_save.py, which tried strategies in order and reported after
    # EACH one whether the picker closed. Three findings, all of which contradict a reasonable
    # guess:
    #   - Clicking `board-row-save-button-container` did nothing, even though its label says Save.
    #   - `force=True` REPORTED SUCCESS AND SAVED NOTHING. That is the dangerous one: force
    #     bypasses hit-testing, so it "clicks" coordinates where an overlay actually sits, and
    #     Playwright reports no error. A false positive that looks exactly like a real click.
    #   - Clicking the ROW via JS closed the picker with no errors, and the pin was then found on
    #     the board with the correct eBay destination. That is the strategy.
    # JS click is right here because it dispatches the event straight at the element, which is
    # what you need when an overlay intercepts the pointer.
    if not robust_click(row, f"board row {board!r}", page):
        print("  could not click the board row")
        return False
    page.wait_for_timeout(6000)
    print(f"  save clicked for board: {board}")
    return True


def is_signed_out(page, settle_ms=8000):
    """True when Pinterest is showing an ANONYMOUS page, however clean it looks.

    *** THIS FUNCTION HAS BEEN WRONG TWICE, AND BOTH TIMES THE SAME WAY. ***
    v1 tested `"/login" in page.url`, and the real signed-out state is a redirect to the BARE
    homepage, so it passed a login wall as a healthy session and the failure surfaced later as a
    misleading TimeoutError on a button that was not there.
    v2 (this one's first form) tested for the ABSENCE of anonymous markers. Measured 2026-09-19:
    that returned SIGNED OUT on a profile that was demonstrably SIGNED IN, whose header read
    "Business Hub | Wavebreak8 | @hugiliron". The owner was told to sign in again for a session
    that already worked.

    THE LESSON IS THE ONE THIS REPO KEEPS RELEARNING: an ABSENCE-based check cannot tell "this is
    not here" from "this has not loaded yet", which is the same costume as the "0 aspects" alarm
    and the captcha page that returns 200. So the check is now POSITIVE-FIRST: it looks for
    evidence the owner IS signed in, and only calls it signed out when that evidence is missing
    AND the anonymous markers are actually present.

    It also WAITS for the page to settle. Pinterest renders an anonymous shell first and swaps in
    the real session client-side, so a check that fires on first paint reads the shell.
    """
    url = (page.url or "").lower()
    if "/login" in url or "signup" in url:
        return True

    # Positive markers, in order of reliability. The username text is the strongest: it only
    # renders for an authenticated account.
    for _ in range(max(1, settle_ms // 2000)):
        try:
            if page.query_selector("[data-test-id='header-avatar']"):
                return False
            body = (page.inner_text("body") or "")
            low = body.lower()
            if "business hub" in low or "homefeed" in low:
                return False
            # The account's own handle. Cheap, and it cannot appear on an anonymous page.
            if (ACCOUNT_HANDLE and ACCOUNT_HANDLE in low):
                return False
        except Exception:
            pass
        page.wait_for_timeout(2000)

    try:
        anon = bool(page.query_selector("[data-test-id='unauth-header']")
                    or page.query_selector("[data-test-id='simple-login-button']"))
    except Exception:
        anon = False
    # Only NOW is an anonymous marker meaningful: the page had time to hydrate and no positive
    # marker ever appeared.
    return anon


def board_slug(name):
    """'Snorkel and Dive Gear' -> 'snorkel-and-dive-gear', for the board URL.

    THE PROFILE HANDLE IS `hugiliron`, NOT `wavebreak8`. Measured 2026-09-19: /wavebreak8/<id>/
    redirects to ?show_error=true ("We can't find that idea"), because Wavebreak8 is the DISPLAY
    name while hugiliron is the account handle. A verification step that reads the wrong profile
    reports "no pin found" for a pin that exists, which is the false-negative shape this repo
    keeps hitting.
    """
    import re
    s = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return s


def find_pin_on_board(page, board, item_id):
    """Open the board and return (pinId, outbound_url) for the pin pointing at item_id.

    THIS IS THE HONEST VERIFICATION STEP, and it exists because the save click is NOT proof.
    Measured 2026-09-19: `force=True` on the board row printed "clicked ... via force" and saved
    NOTHING, and an earlier version recorded a pin as posted on the strength of a click alone.
    The only evidence that counts is the pin existing on the board with the right destination, so
    the script now goes and looks, the same way verify.py diffs listings.json against live eBay
    rather than trusting the last write.

    Returns (None, None) when the pin is not there, so the caller can record the FAILURE rather
    than a hopeful success.
    """
    page.goto(f"https://www.pinterest.com/{ACCOUNT_HANDLE.strip('@')}/{board_slug(board)}/",
              wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(7000)
    for a in page.query_selector_all("a[href*='/pin/']"):
        href = a.get_attribute("href") or ""
        if "/pin/" not in href or "analytics" in href:
            continue
        pid = href.split("/pin/")[-1].strip("/")
        if not pid.isdigit():
            continue
        # Open the pin and read its outbound link.
        page.goto(f"https://www.pinterest.com/pin/{pid}/",
                  wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(5000)
        for out in page.query_selector_all("a[href]"):
            h = out.get_attribute("href") or ""
            if item_id in h:
                return pid, h
        page.go_back(wait_until="domcontentloaded")
        page.wait_for_timeout(3000)
    return None, None


def fill_field(page, selector, value, label):
    """Fill a form field, escalating, and VERIFY the value stuck. Returns True on success.

    WHY VERIFIED AND NOT JUST FILLED: this whole path exists because a click reported success
    and did nothing, and a pin published with no destination link. A fill that silently no-ops
    looks exactly like one that worked, so the value is read back and compared.

    WHY IT ESCALATES: the normal fill timed out on ALL THREE fields with `TimeoutError`, which is
    the same pointer-events problem the Publish button had. Pinterest renders overlays across the
    form, so Playwright refuses to interact with elements that are visible and enabled but cannot
    receive a pointer. Measured 2026-09-19, so the strategy is: focus and TYPE, then force-fill,
    then set the value through the native setter and fire the events React listens for.

    The JS fallback uses the NATIVE value setter deliberately. Assigning `el.value = x` directly
    does NOT notify React, so the field looks filled in the DOM and the app still submits an empty
    string, which is exactly the orphan-pin failure again in a new costume.
    """
    el = page.query_selector(selector)
    if not el:
        print(f"  NO FIELD for {label} ({selector})")
        return False

    tag = el.evaluate("e => e.tagName")
    attempts = [
        ("type", lambda: (el.click(timeout=6000), el.fill(value, timeout=6000))),
        ("force", lambda: el.fill(value, timeout=6000, force=True)),
        ("js-native-setter", lambda: el.evaluate(
            """(e, v) => {
                const proto = e.tagName === 'TEXTAREA'
                    ? window.HTMLTextAreaElement.prototype
                    : (e.tagName === 'INPUT' ? window.HTMLInputElement.prototype
                                             : window.HTMLElement.prototype);
                const setter = Object.getOwnPropertyDescriptor(proto, 'value')?.set;
                if (setter) { setter.call(e, v); }
                else { e.textContent = v; }
                e.dispatchEvent(new Event('input',  { bubbles: true }));
                e.dispatchEvent(new Event('change', { bubbles: true }));
            }""", value)),
    ]
    for name, attempt in attempts:
        try:
            attempt()
        except Exception as exc:  # noqa: BLE001
            print(f"  fill {label} via {name} failed ({type(exc).__name__})")
            continue
        page.wait_for_timeout(900)
        try:
            got = (el.input_value() if tag in ("INPUT", "TEXTAREA") else el.inner_text()) or ""
        except Exception:
            got = ""
        if value.strip()[:40].lower() in got.lower():
            print(f"  {label} set via {name}")
            return True
        print(f"  {label} did not stick via {name} (field reads {got[:40]!r})")
    print(f"  *** {label} COULD NOT BE FILLED ***")
    return False


def publish_to_board(page, board, key):
    """Open the board picker and click the TARGET board row, which PUBLISHES the pin.

    *** IN THE UPLOAD BUILDER STATE, CHOOSING THE BOARD IS THE PUBLISH. *** Measured 2026-09-19
    by _probe_board_select.py: the picker rows render `board-row-<Board Name>` with buttons
    labelled **"Publish"**, not "Save" as they are in the URL-fetch state. So there is no
    separate publish step here, and the `board-dropdown-save-button` that the URL path uses is a
    different control that does not do the job in this state.

    AND `board_id` IN THE QUERY STRING DOES NOT SELECT THE BOARD HERE. An earlier version of this
    file claimed it did, on the evidence that the header showed the expected board with no picker
    open. That was a COINCIDENCE: the board shown was the LAST ONE USED. Measured by passing the
    Cruise board id and watching the builder open on "Dry Bags and Water Carry". So the board is
    chosen EXPLICITLY, every time, and the caller verifies where the pin actually landed.

    Returns True when the row was clicked, which is evidence the publish was ATTEMPTED, not proof
    it landed. The caller still goes and looks at the board.
    """
    opener = page.query_selector("[data-test-id='board-dropdown-select-button']")
    if not opener:
        print("  NO board selector ([data-test-id='board-dropdown-select-button'])")
        return False
    if not robust_click(opener, "board selector", page):
        print("  could not open the board picker")
        return False
    page.wait_for_timeout(4000)

    row = page.query_selector(f"[data-test-id='board-row-{board}']")
    if not row:
        print(f"  BOARD ROW NOT FOUND for {board!r}. Rows visible:")
        for el in page.query_selector_all("[data-test-id^='board-row-']"):
            tid = el.get_attribute("data-test-id") or ""
            if "save-button" not in tid:
                print(f"    {tid}")
        dump_controls(page, key, "boardrowmissing")
        return False

    # TWO STEPS, BECAUSE ONE IS NOT ENOUGH IN THIS STATE. Measured 2026-09-19:
    #   - clicking `board-row-save-button-container` PUBLISHED, but to the LAST USED board, ignoring
    #     the row it belonged to (the pin landed on "Dry Bags and Water Carry" while the log said
    #     "Cruise and Travel");
    #   - clicking the ROW alone did NOT publish at all.
    # So the row click is treated as a SELECTION and the publish button as the PUBLISH. Each step
    # is checked, and the caller verifies which board the pin actually landed on, because the whole
    # lesson of this session is that a reported click proves nothing.
    if not robust_click(row, f"select board {board!r}", page):
        print(f"  could not click the row for {board!r}")
        return False
    page.wait_for_timeout(3000)

    picked = page.query_selector("[data-test-id='board-dropdown-item-selected']")
    shown = (picked.inner_text() if picked else "").strip()
    print(f"  after row click the builder shows: {shown!r}")
    if board.lower() not in shown.lower():
        print(f"  THE BOARD DID NOT CHANGE (wanted {board!r}). Not publishing to the wrong board.")
        return False

    save = page.query_selector("[data-test-id='board-dropdown-save-button']")
    if save:
        if not robust_click(save, "'Publish'", page):
            print("  could not click Publish")
            return False
        page.wait_for_timeout(8000)
        print(f"  publish clicked for board: {board}")
        return True
    print("  no Publish button after selecting the board")
    return False


def post_one_uploaded(page, key, c, lst, image_path, board_id=""):
    """Post a pin by UPLOADING a local image, which is the TALL (2:3) path.

    WHY UPLOAD RATHER THAN A URL, and it is two problems solved at once:
      1. RATIO. Passing `media=<url>` means using the eBay listing's primary image, which is
         SQUARE. Measured 2026-09-19: Pinterest stored our first pins at **500x500, ratio 1.00**,
         while its feed is built for 2:3 (0.67). A square pin gives up about a third of the
         vertical space in the same feed, and that space is what decides whether someone stops.
         `compose_pin_images.py` builds a proper 1000x1500 frame per listing from the hero PNG the
         listing already publishes.
      2. HOSTING. A dedicated tall image needs a public URL. The only host this repo has is
         eBay's EPS, which is off-label for marketing artwork and could be purged because no
         listing references it. Uploading the file means PINTEREST hosts it: no third party, no
         off-label use, and no URL that can rot.

    *** THE LINK AND DESCRIPTION MUST BE TYPED IN AFTER THE UPLOAD. THE QUERY PARAMS DO NOT
    SURVIVE IT. *** Measured 2026-09-19, and this is the bug that produced an ORPHAN PIN
    (1124774075719156653: image, no destination, no title, no description, useless for traffic).
    On Pinterest's builder `url` IS THE MEDIA SOURCE PARAMETER, so supplying a file overrides it
    and takes `description` with it, because the description belonged to a link that is no longer
    being fetched. The fields are then empty and the pin publishes empty. So this path fills
    `Add your title`, `Add a destination link` and the description box EXPLICITLY, and each fill
    is read back, because a silent no-op fill looks exactly like a working one.

    THE PUBLISH CONTROL IS NOT A <button>. It is
    `[data-test-id='board-dropdown-save-button']`, a DIV whose text reads "Publish". Every earlier
    attempt searched `button` elements, which is why the flow appeared to have no publish step at
    all. Read off a live dump (product data/pinterest_dom_kayak-seat-kit_flow.txt), not guessed.

    Passing `board_id` DOES select the board in this builder state: the header renders
    `[data-test-id='board-dropdown-item-selected']` reading "Dry Bags and Water Carry" with no
    picker to open. An earlier version concluded the opposite from a failed selector match.
    """
    desc = c["desc"] + "\n\n" + " ".join(c["tags"])
    link = f"https://www.ebay.com/itm/{lst['itemId']}"
    board = c["board"]
    # ONLY board_id is passed: see the docstring, url/description are media-source params here.
    url = PIN_BUILDER + "?" + urllib.parse.urlencode({"board_id": board_id})
    print(f"  opening pin builder (upload path)")
    page.goto(url, wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(8000)

    if is_signed_out(page):
        print("  NOT SIGNED IN. Fix once:  python pinterest_pins_ui.py --signin")
        dump_controls(page, key, "loginwall")
        return False

    inputs = page.query_selector_all("input[type='file']")
    if not inputs:
        print("  NO FILE INPUT on this builder state, so the upload path is unavailable.")
        dump_controls(page, key, "nofileinput")
        return False
    inputs[0].set_input_files(str(image_path))
    print(f"  uploaded {image_path.name}")
    page.wait_for_timeout(12000)

    if not page.query_selector("[data-test-id='media-image-view']"):
        print("  the image did NOT attach (no media-image-view). Not publishing.")
        dump_controls(page, key, "noupload")
        return False
    print("  image attached")

    # THE THREE FIELDS THE QUERY PARAMS USED TO CARRY. Selectors read off a live dump from
    # _probe_pin_link_field.py, which printed every input on this builder state.
    ok_title = fill_field(page, "textarea[placeholder='Add your title']", c["hook"], "title")
    ok_link = fill_field(page, "textarea[placeholder='Add a destination link']", link, "link")
    ok_desc = fill_field(page, "div[contenteditable='true'][aria-label*='Tell everyone']",
                         desc, "description")
    if not (ok_title and ok_link and ok_desc):
        print("  A REQUIRED FIELD DID NOT FILL. Not publishing: an orphan pin is worse than")
        print("  no pin, because it takes up board space and can never convert.")
        dump_controls(page, key, "fillfail")
        return False

    sel = page.query_selector("[data-test-id='board-dropdown-item-selected']")
    print(f"  builder opened on board: {(sel.inner_text() if sel else '?')!r}")

    # CHOOSING THE BOARD IS THE PUBLISH in this state, so this replaces the separate save click.
    if not publish_to_board(page, board, key):
        dump_controls(page, key, "publishclickfail")
        return False

    try:
        body = (page.inner_text("body") or "").lower()
    except Exception:
        body = ""
    if any(p in body for p in ("something went wrong", "couldn't", "try again")):
        print("  PUBLISH REPORTED AN ERROR on the page. Not recording this as posted.")
        dump_controls(page, key, "publisherror")
        return False

    # A CLICK IS NOT PROOF, and it matters MORE here than anywhere else in this repo: the pin
    # must be on the INTENDED board with the INTENDED link. Go and look.
    pid, outbound = find_pin_on_board(page, board, lst["itemId"])
    if pid:
        print(f"  VERIFIED ON BOARD: pin {pid} on {board!r}")
        print(f"    outbound -> {outbound[:88]}")
        return True
    print(f"  *** COULD NOT FIND THE PIN ON {board!r}. Recording as NOT posted. ***")
    print("  Check whether it landed on a DIFFERENT board: Pinterest defaults to the last one")
    print("  used, and a pin on the wrong board cannot be found where it was expected.")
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

    # Board selection SAVES the pin. There is no separate Publish step on this page.
    if not choose_board(page, board):
        dump_controls(page, key, "boardfail")
        print("  The builder is open and pre-filled, so the pin can also be finished by hand")
        print("  from this window. Read the dump before changing a selector.")
        return False

    # CONFIRM THE SAVE ACTUALLY LANDED. Clicking Save and seeing no error is NOT proof: this
    # repo has already been burned by a 200 that stored nothing (volume pricing dropped a newly
    # published id on three consecutive 200s). So check that the picker closed and no error
    # banner is showing.
    page.wait_for_timeout(2000)
    still_open = bool(page.query_selector("[data-test-id='board-picker-flyout']"))
    try:
        body = (page.inner_text("body") or "").lower()
    except Exception:
        body = ""
    err = any(p in body for p in ("something went wrong", "couldn't save", "try again",
                                  "error saving"))
    if err:
        print("  SAVE REPORTED AN ERROR on the page. Not recording this as posted.")
        dump_controls(page, key, "saveerror")
        return False
    if still_open:
        print("  board picker is STILL OPEN after the save click, so the pin may not have")
        print("  saved. Not recording this as posted. Dumping the DOM.")
        dump_controls(page, key, "stillopen")
        return False
    print("  save confirmed: picker closed, no error banner")

    # AND NOW THE PART THAT ACTUALLY COUNTS. The picker closing is good evidence the click
    # landed, but it is still the page's UI agreeing with us. Go and look at the board.
    pid, outbound = find_pin_on_board(page, board, lst["itemId"])
    if pid:
        print(f"  VERIFIED ON BOARD: pin {pid}")
        print(f"    outbound -> {outbound[:88]}")
        return True
    print("  *** COULD NOT FIND THE PIN ON THE BOARD. Recording this as NOT posted. ***")
    print("  The save click landed and the picker closed, and the pin is still not there, so")
    print("  the click was not the save. Check the board by hand before retrying.")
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
        # PREFER THE TALL PIN IMAGE when one exists. It is 2:3 (Pinterest's feed ratio) against
        # the listing hero's 1:1, and it is uploaded rather than linked so Pinterest hosts it.
        tall = PIN_IMG_DIR / f"{key}.png"
        if tall.exists():
            print(f"[{key}] board={c['board']!r}  TALL {tall.name}")
            plan.append((key, c, lst, None, link, tall))
            continue
        sku = lst["tiers"][0]["skus"][0]
        img = primary_image(sku, ebay_token, lst.get("groupKey", ""))
        print(f"[{key}] board={c['board']!r}  square (no tall image composed)")
        if not board_id:
            print("  NOTE: board id not filled in BOARDS. The UI path does not need the id, but")
            print("  the board must EXIST on Pinterest or the picker will not find it.")
        if not img:
            print("  SKIP: no primary image found for the listing.")
            continue
        print(f"  image: {img}")
        print(f"  link : {link}")
        plan.append((key, c, lst, img, link, None))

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
        for key, c, lst, img, link, tall in plan:
            print(f"[{key}]")
            # ONE PIN MUST NEVER KILL THE RUN. The first real attempt raised a Playwright
            # TimeoutError straight out of choose_board and the script died with a traceback
            # instead of reporting which pin failed and why, which is the opposite of what a
            # batch poster should do.
            try:
                if tall:
                    ok = post_one_uploaded(page, key, c, lst, tall, BOARDS.get(c["board"], ""))
                else:
                    ok = post_one(page, key, c, lst, img, link, BOARDS.get(c["board"], ""))
            except Exception as exc:  # noqa: BLE001
                print(f"  UNEXPECTED FAILURE ({type(exc).__name__}: {str(exc)[:120]})")
                try:
                    dump_controls(page, key, "unexpected")
                except Exception:
                    pass
                ok = False
            if ok:
                posted[key] = {"pinId": None, "ts": int(time.time()), "via": "ui",
                               "image": "tall" if tall else "square"}
                save_state(state)
                done += 1
            time.sleep(3)
        ctx.close()

    print(f"\nPosted {done} pin(s) via the UI. State: {STATE}")
    print("VERIFY BY HAND: open the board and confirm the pin is there and links to the listing.")
    print("A UI flow that reports success is not proof a pin exists.")


if __name__ == "__main__":
    main()
