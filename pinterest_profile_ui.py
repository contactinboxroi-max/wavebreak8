#!/usr/bin/env python3
"""pinterest_profile_ui.py - upload the AVATAR and COVER to the Pinterest profile.

WHY A BROWSER. The Pinterest API cannot do this. Measured 2026-09-19:
`PATCH /v5/user_account/businesses` returns **405 Method Not Allowed**, so nothing on the
profile is writable by the API, and there is no endpoint for profile images at all. The web UI
is the only route.

THE CONTROLS, and they were FOUND rather than guessed (probe 2026-09-19):
  * avatar: the profile page's "Edit profile" button opens a modal with a "Change" control
  * cover:  the profile page's "Edit profile cover" button
Both live on the PROFILE page, NOT on /settings/edit-profile/, which carries only the text
fields (name, about, website) and has ZERO file inputs. That is why a probe of the settings
page found nothing useful: it was looking on the wrong page. Recorded because the next person
will look there too.

NOTHING IS SAVED WITHOUT AN EXPLICIT CLICK, and the script stops before that click by default.
A profile image is a live public change on a surface with no undo, so the last step stays
deliberate.

    python pinterest_profile_ui.py --avatar            # upload, stop before Save
    python pinterest_profile_ui.py --cover
    python pinterest_profile_ui.py --avatar --save     # include the Save click
    python pinterest_profile_ui.py --headless          # after the login is warm

NO em dashes anywhere (project rule).
"""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).parent
PROFILE = HERE / "product data" / "pinterest_profile"
SHOTS = HERE / "brand" / "render"
AVATAR = HERE / "brand" / "avatar.png"
COVER = HERE / "brand" / "cover.png"
PROFILE_URL = "https://www.pinterest.com/hugiliron/"


def click_text(page, *labels, timeout=8000):
    """Click the first ACTIONABLE element matching one of labels. Returns the label, or None.

    THREE FAILURES ARE BAKED INTO THIS FUNCTION, all measured on 2026-09-19, and all three
    produced the same symptom: a control that exists but cannot be clicked.

    1. THE LABEL LIVES IN aria-label, NOT innerText. The cover control's innerText is EMPTY, so
       Playwright's `:has-text()` matches nothing and the selector finds zero elements on a page
       where the button is plainly there. That is why the same probe found it once and found
       nothing the next time: `text=` matches aria-label, `:has-text()` does not.
    2. THERE ARE TWO ELEMENTS WITH THE SAME LABEL, and the FIRST has pointer-events: none. So a
       click on the first match waits forever and times out. Only the second is real.
    3. A FIXED SLEEP IS A RACE. The page is a loading skeleton for a variable number of seconds.

    So: match by text OR aria-label, then FILTER to pointer-events != none, then click.
    """
    import json
    spec = json.dumps(list(labels))
    handle = page.evaluate_handle("""(labels) => {
        const wanted = labels.map(l => l.toLowerCase());
        const all = [...document.querySelectorAll('button, [role=button], a')];
        const hits = all.filter(el => {
            const t = (el.innerText || '').trim().toLowerCase();
            const a = (el.getAttribute('aria-label') || '').trim().toLowerCase();
            return wanted.some(w => t === w || a === w);
        });
        // Only the actionable ones. A duplicate with pointer-events:none is inert.
        const live = hits.filter(el => getComputedStyle(el).pointerEvents !== 'none'
                                       && el.getBoundingClientRect().width > 0);
        return live[0] || null;
    }""", labels)
    el = handle.as_element()
    if el:
        try:
            el.scroll_into_view_if_needed()
            el.click()
            page.wait_for_timeout(2000)
            for label in labels:
                return label
        except Exception:
            pass
    return None


def wait_ready(page, timeout=45000):
    """Wait until the profile page has rendered its controls rather than a skeleton.

    Waits for the "Edit profile" button, which is ALWAYS present on the owner's own profile.
    The first version waited for the handle text "@hugiliron", which this page does not render,
    so it timed out on a page that was fine and reported a missing control.
    """
    try:
        page.wait_for_selector("button:has-text('Edit profile')", timeout=timeout,
                               state="visible")
        return True
    except Exception:
        return False


def find_file_input(page, timeout=15000):
    """The file input, which may mount a moment after the control is clicked."""
    try:
        page.wait_for_selector("input[type=file]", timeout=timeout, state="attached")
    except Exception:
        return None
    els = page.query_selector_all("input[type=file]")
    return els[0] if els else None


def upload(page, which, save):
    """Walk the flow for one image. Returns True if a file was handed to an input."""
    path = AVATAR if which == "avatar" else COVER
    if not path.exists():
        sys.exit(f"missing {path}. Run: python compose_brand_images.py")

    print(f"\n=== {which} ===")
    page.goto(PROFILE_URL, wait_until="domcontentloaded")
    if not wait_ready(page):
        print("  the profile page never rendered its controls.")
        page.screenshot(path=str(SHOTS / f"pinterest_{which}_step.png"), full_page=True)
        print(f"  Screenshot: brand/render/pinterest_{which}_step.png")
        return False

    if which == "cover":
        hit = click_text(page, "Edit profile cover", "Change cover", "Edit cover")
        print(f"  clicked {hit!r}")
        if not hit:
            print("  the cover control was not found. The probe DID see it, so this is")
            print("  either a slow page or a changed label; the screenshot shows which.")
            page.screenshot(path=str(SHOTS / f"pinterest_{which}_step.png"), full_page=True)
            return False
    else:
        hit = click_text(page, "Edit profile", "Edit")
        print(f"  clicked {hit!r}")
        if hit:
            print(f"  then clicked {click_text(page, 'Change', 'Upload', 'Add photo')!r}")

    page.wait_for_timeout(2000)
    page.screenshot(path=str(SHOTS / f"pinterest_{which}_step.png"), full_page=True)

    inputs = page.query_selector_all("input[type=file]")
    if not inputs:
        fi = find_file_input(page)
        inputs = [fi] if fi else []
    print(f"  {len(inputs)} file input(s) found")
    if not inputs:
        print("  NO FILE INPUT, so the control did not open a picker.")
        print(f"  Screenshot: brand/render/pinterest_{which}_step.png")
        return False

    inputs[0].set_input_files(str(path))
    print(f"  handed {path.name} ({path.stat().st_size // 1024} KB) to the input")
    page.wait_for_timeout(4000)
    page.screenshot(path=str(SHOTS / f"pinterest_{which}_cropped.png"), full_page=True)

    if not save:
        print("  STOPPED before saving. Check the screenshot, then re-run with --save.")
        return True

    saved = click_text(page, "Save", "Done", "Apply", "Confirm")
    print(f"  clicked save: {saved!r}")
    page.wait_for_timeout(4000)
    page.screenshot(path=str(SHOTS / f"pinterest_{which}_saved.png"), full_page=True)
    return bool(saved)


def main():
    ap = argparse.ArgumentParser(description="Upload the Pinterest avatar and cover")
    ap.add_argument("--avatar", action="store_true")
    ap.add_argument("--cover", action="store_true")
    ap.add_argument("--save", action="store_true", help="include the Save click")
    ap.add_argument("--headless", action="store_true")
    a = ap.parse_args()

    if not (a.avatar or a.cover):
        sys.exit("Pass --avatar and/or --cover.")

    from playwright.sync_api import sync_playwright

    PROFILE.mkdir(parents=True, exist_ok=True)
    SHOTS.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as pw:
        ctx = pw.chromium.launch_persistent_context(str(PROFILE), headless=a.headless)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        if a.avatar:
            upload(page, "avatar", a.save)
        if a.cover:
            upload(page, "cover", a.save)
        ctx.close()

    print(f"\nscreenshots in {SHOTS}")
    if not a.save:
        print("Nothing was saved. Re-run with --save to complete the change.")


if __name__ == "__main__":
    main()
