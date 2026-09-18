#!/usr/bin/env python3
"""pinterest_audit.py - read every board and report what pins ACTUALLY exist. READ-ONLY.

WHY THIS EXISTS. The posted-state file (docs/marketing/pinterest_posted.json) is a CLAIM about
what has been published, and this session proved twice that a claim and the truth can diverge:
a computer crash truncated the file so a live pin read as `pinId: null`, and two pins were
published to the WRONG BOARD while the log said the right one. Neither was visible from the
state file, because the state file was written by the thing that was wrong.

**A pin is only known to exist by looking at the board.** That is the same rule as verify.py,
which diffs listings.json against live eBay rather than trusting the last write, and the same
rule as video_audit.py, where the registry and the media API both described the ASSET while only
GetItem spoke to the LISTING.

WHAT IT REPORTS PER PIN: the board it is on, the eBay listing it links to (or NONE, which means
an orphan that can never convert), and whether that listing is one of ours. Orphans and
wrong-board pins are the two failure modes this session produced, so both are called out.

    python pinterest_audit.py              # every board
    python pinterest_audit.py --json       # also write product data/pinterest_audit.json
NO em dashes anywhere (project rule).
"""
import json
import sys
from pathlib import Path

import pinterest_pins_ui as U

ROOT = Path(__file__).parent
OUT = ROOT / "product data" / "pinterest_audit.json"


def our_item_ids():
    d = json.loads((ROOT / "listings.json").read_text(encoding="utf-8"))
    return {x["itemId"]: x["key"] for x in d["listings"]}


def read_pins(page, board, attempts=3):
    """Every pin on one board, with its outbound destination. Returns a list of dicts.

    RETRIES, because Pinterest times out intermittently and a timed-out board is NOT an empty
    one. Measured 2026-09-19: a first pass read 4 pins across 5 boards and reported two boards as
    unreadable, and the unreadable ones were exactly the boards carrying the pins under
    investigation. Reporting "0 pins" for a board that failed to load is the "0 aspects" costume
    again, so a failure is raised rather than smoothed into a zero.
    """
    last = None
    for _ in range(attempts):
        try:
            page.goto(
                f"https://www.pinterest.com/{U.ACCOUNT_HANDLE.strip('@')}/{U.board_slug(board)}/",
                wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(7000)
            break
        except Exception as exc:  # noqa: BLE001
            last = exc
            page.wait_for_timeout(4000)
    else:
        raise last

    ids = []
    for a in page.query_selector_all("a[href*='/pin/']"):
        h = a.get_attribute("href") or ""
        if "/pin/" in h and "analytics" not in h:
            pid = h.split("/pin/")[-1].strip("/")
            if pid.isdigit() and pid not in ids:
                ids.append(pid)

    rows = []
    for pid in ids:
        out = None
        for _ in range(attempts):
            try:
                page.goto(f"https://www.pinterest.com/pin/{pid}/",
                          wait_until="domcontentloaded", timeout=60000)
                page.wait_for_timeout(4000)
                break
            except Exception:  # noqa: BLE001
                page.wait_for_timeout(3000)
        for a in page.query_selector_all("a[href]"):
            h = a.get_attribute("href") or ""
            if "ebay.com/itm" in h:
                out = h.split("?")[0].rstrip("/")
                break
        rows.append({"pinId": pid, "board": board, "outbound": out})
    return rows


def main():
    boards = list(U.BOARDS)
    want_json = "--json" in sys.argv[1:]
    ours = our_item_ids()

    from playwright.sync_api import sync_playwright
    all_rows = []
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(str(U.PROFILE), headless=True)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        if U.is_signed_out(page):
            sys.exit("SIGNED OUT. Run:  python pinterest_pins_ui.py --signin")
        for board in boards:
            try:
                rows = read_pins(page, board)
            except Exception as exc:  # noqa: BLE001
                print(f"{board}: READ FAILED ({type(exc).__name__})")
                continue
            all_rows += rows
            print(f"\n{board}  ({len(rows)} pin(s))")
            for r in rows:
                iid = (r["outbound"] or "").rsplit("/", 1)[-1] if r["outbound"] else None
                key = ours.get(iid) if iid else None
                if not r["outbound"]:
                    flag = "*** ORPHAN: NO DESTINATION, can never convert ***"
                elif key:
                    flag = f"-> {key} ({iid})"
                else:
                    flag = f"-> NOT OURS: {r['outbound']}"
                print(f"   {r['pinId']}  {flag}")
        ctx.close()

    orphans = [r for r in all_rows if not r["outbound"]]
    foreign = [r for r in all_rows
               if r["outbound"] and r["outbound"].rsplit("/", 1)[-1] not in ours]
    print(f"\nTOTAL {len(all_rows)} pin(s) across {len(boards)} board(s).")
    print(f"  {len(all_rows) - len(orphans) - len(foreign)} link to a live wavebreak8 listing")
    if orphans:
        print(f"  {len(orphans)} ORPHAN(s), no destination: {[r['pinId'] for r in orphans]}")
    if foreign:
        print(f"  {len(foreign)} pointing somewhere else: {[r['pinId'] for r in foreign]}")
    print("\nA pin's board and destination are only known by READING THE PIN. The posted-state")
    print("file is a claim; this is the check.")

    if want_json:
        OUT.write_text(json.dumps(all_rows, indent=2) + "\n", encoding="utf-8")
        print(f"\nwrote {OUT}")


if __name__ == "__main__":
    main()
