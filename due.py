#!/usr/bin/env python3
"""due.py - what does this store owe today. The first read of every session.

WHY THIS EXISTS, and it is a measured failure rather than a tidy-up.
On 2026-09-22 three of the seven dated obligations read overdue. TWO OF THEM HAD BEEN
DONE and nobody ticked the box, so the diary was demanding work already finished. A list
that cries wolf stops being read, and sitting in it, looking identical, was one genuinely
overdue item. Worse: the 2026-10-16 stop-or-pivot readout, the single decision the whole
freeze exists to protect, WAS NOT IN THE FILE AT ALL. It lived in CLAUDE.md prose, and
that file's own opening note says "Prose does not fire."

So this DERIVES the answer every run instead of restating a list somebody wrote once.
A pinned list at the top of CLAUDE.md is exactly how the last one rotted.

IT DELIBERATELY NEEDS NO CREDENTIALS. That is the other lesson of the same day: the eBay
refresh token was truncated to 5 characters of 96, so store_status.py could not read a
single line and autopilot.py died in preflight. An agent whose only "what now" tool needs
a working token is blind precisely when something is wrong. This reads two local JSON
files and nothing else, so it answers on a broken environment, offline, or from a phone.

It reports and never acts. Every obligation names its own next step; run that.

    python due.py            # what is overdue or close
    python due.py --all      # every obligation, including the ones already paid
"""
import argparse
import datetime as dt
import json
from pathlib import Path

HERE = Path(__file__).parent
CALENDAR = HERE / "product data" / "autonomy" / "calendar.json"
EXPERIMENTS = HERE / "product data" / "brand_ab.json"
SOON_DAYS = 30          # inside this, an obligation is worth seeing before it lands


def today():
    """The container clock has jumped by up to 11 days inside one session, so this is a
    claim rather than a fact. CLAUDE.md's rule is to confirm against an HTTP Date header
    before STAMPING a date anywhere. Reading one is a smaller risk than writing one, so
    this stays offline and says which clock it used."""
    try:
        import clock
        d, src = clock.today()          # clock.today() already returns (date, source)
        if d:
            return d, src
    except Exception:
        pass
    return dt.date.today(), "container clock, UNVERIFIED"


def obligations():
    if not CALENDAR.exists():
        return []
    return json.loads(CALENDAR.read_text(encoding="utf-8")).get("obligations", [])


def reads_owed(now=None):
    """eBay Browse reads the obligations due by today still need (their `ebay_reads`). scout.py
    and lifecycle.py keep these back, so a must-do check is never starved by the daily search:
    on 2026-10-28 the Expedited re-read and the turtle's twin search both met a spent limit.
    Only for a check made OUTSIDE scout.py: a scout.py run kept short of its own reads would
    starve itself."""
    now = now or today()[0]
    total = 0
    for o in obligations():
        try:
            if not o.get("done") and dt.date.fromisoformat(o["due"]) <= now:
                total += int(o.get("ebay_reads") or 0)
        except (KeyError, ValueError, TypeError):
            continue
    return total


def experiments():
    if not EXPERIMENTS.exists():
        return []
    d = json.loads(EXPERIMENTS.read_text(encoding="utf-8"))
    return d.get("experiments", d if isinstance(d, list) else [])


def main():
    ap = argparse.ArgumentParser(description="What does the store owe today")
    ap.add_argument("--all", action="store_true", help="include obligations already paid")
    a = ap.parse_args()
    now, source = today()

    rows = []
    for o in obligations():
        try:
            due = dt.date.fromisoformat(o["due"])
        except (KeyError, ValueError):
            continue
        rows.append(((due - now).days, o, due))
    rows.sort(key=lambda r: r[0])

    overdue = [r for r in rows if r[0] < 0 and not r[1].get("done")]
    soon = [r for r in rows if 0 <= r[0] <= SOON_DAYS and not r[1].get("done")]
    later = [r for r in rows if r[0] > SOON_DAYS and not r[1].get("done")]
    done = [r for r in rows if r[1].get("done")]

    print(f"DUE  {now} ({source})")
    print()
    if overdue:
        print(f"OVERDUE ({len(overdue)}). These are owed now.")
        for n, o, d in overdue:
            print(f"  [{-n:>3}d late] {o['id']}  ({d})"
                  + (f"  needs {o['ebay_reads']} eBay reads" if o.get("ebay_reads") else ""))
            print(f"              {o.get('what','')}")
            print(f"        NEXT: {o.get('then','(no next step recorded)')}")
        print()
    if soon:
        print(f"WITHIN {SOON_DAYS} DAYS ({len(soon)}).")
        for n, o, d in soon:
            print(f"  [in {n:>3}d] {o['id']}  ({d})  {o.get('what','')}")
        print()
    owed = reads_owed(now)
    if owed:
        print(f"eBay READS KEPT BACK for what is due today or overdue: {owed} (scout.py and "
              f"lifecycle.py stop short of them). Run those first.")
        print()
    # The date key is `readAfter`. An earlier draft guessed `read_on`, matched nothing
    # and printed nothing, which is the silent-empty-read failure this repo keeps paying
    # for. So an experiment that is REGISTERED with no usable date is now NAMED as
    # unreadable rather than skipped.
    live = [e for e in experiments()
            if str(e.get("status", "")).upper() == "REGISTERED"]
    for e in live:
        raw = e.get("readAfter")
        try:
            n = (dt.date.fromisoformat(raw) - now).days
        except (TypeError, ValueError):
            print(f"EXPERIMENT  {e.get('id','?')} is REGISTERED but its readAfter "
                  f"({raw!r}) is not a date this can read. Check it by hand.")
            continue
        when = f"in {n}d" if n >= 0 else f"{-n}d AGO, unread"
        print(f"EXPERIMENT  {e.get('id','?')} reads after {raw} ({when}). "
              f"Run python _read_experiments.py for the kill condition.")
    if live:
        print()
    if later:
        print(f"LATER ({len(later)}): " +
              ", ".join(f"{o['id']} {d}" for _, o, d in later))
    if a.all and done:
        print()
        print(f"PAID ({len(done)}):")
        for _, o, d in done:
            print(f"  {o['id']}  due {d}, read {o.get('last_read','?')}")
    if not overdue and not soon:
        print("Nothing overdue and nothing inside the window.")
    print()
    print("This reads the diary ONLY. It says nothing about whether the store is healthy:")
    print("run `python store_status.py` for that, and read its exit code (1 = could NOT")
    print("be determined, which is NOT a clean bill of health).")
    return 10 if overdue else 0


if __name__ == "__main__":
    raise SystemExit(main())
