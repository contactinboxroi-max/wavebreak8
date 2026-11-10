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
    python due.py --selftest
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


RUNNING = ("REGISTERED", "OPEN")


def _test_keys(e):
    """Every listing key a test names, whatever shape its listing_set has (arms or rows)."""
    ls = e.get("listing_set") or []
    rows = [x for arm in ls.values() for x in arm] if isinstance(ls, dict) else ls
    return {x["key"] if isinstance(x, dict) else x for x in rows}


def test_hold(key, cls=None, now=None, tests=None):
    """The running test that holds this listing today, else None: {"id", "until", "classes", "plain"}.

    WHY: on 2026-11-10 lifecycle.py printed 13 fixes as due and card 3 ordered them, while 11 of
    the 13 sat in test t5, which is judged on showings: a title, price or ad change would have
    changed the number the test reads. Nothing in code said so. A test now carries its own hold
    (`holds` in product data/brand_ab.json: until, classes, plain), tickets.py refuses a card of a
    held class, and lifecycle.py prints the hold beside a due fix. With cls None any held class
    counts. With no readable date a hold is assumed to still stand (fails closed, as a freeze)."""
    now = now or today()[0]
    for e in (experiments() if tests is None else tests):
        h = e.get("holds")
        if not h or str(e.get("status", "")).upper() not in RUNNING or key not in _test_keys(e):
            continue
        if cls is not None and cls not in h["classes"]:
            continue
        try:
            over = now > dt.date.fromisoformat(h["until"])
        except (TypeError, ValueError):
            over = False
        if not over:
            return {"id": e.get("id", "?"), "until": h["until"], "classes": h["classes"], "plain": h["plain"]}
    return None


def selftest():
    t = [{"id": "t", "status": "REGISTERED", "listing_set": {"A": ["a"], "B": ["b"]},
          "holds": {"until": "2026-11-30", "classes": ["COPY", "PRICING"], "plain": "p"}},
         {"id": "rows", "status": "OPEN", "listing_set": [{"key": "r"}],
          "holds": {"until": "not a date", "classes": ["COPY"], "plain": "p"}},
         {"id": "closed", "status": "CLOSED", "listing_set": ["c"],
          "holds": {"until": "2026-11-30", "classes": ["COPY"], "plain": "p"}},
         {"id": "nohold", "status": "REGISTERED", "listing_set": ["n"]}]
    d = dt.date(2026, 11, 10)
    cases = [
        ("a listing in a running test is held", (test_hold("a", "COPY", d, t) or {}).get("id"), "t"),
        ("both arms are held", (test_hold("b", "PRICING", d, t) or {}).get("id"), "t"),
        ("a class the test does not name is free", test_hold("a", "MEDIA", d, t), None),
        ("with no class, any hold counts", (test_hold("a", None, d, t) or {}).get("id"), "t"),
        ("the hold ends after its date", test_hold("a", "COPY", dt.date(2026, 12, 1), t), None),
        ("it still holds on its last day", (test_hold("a", "COPY", dt.date(2026, 11, 30), t) or {}).get("id"), "t"),
        ("a listing outside the test is free", test_hold("z", "COPY", d, t), None),
        ("an unreadable end date still holds", (test_hold("r", "COPY", d, t) or {}).get("id"), "rows"),
        ("a closed test holds nothing", test_hold("c", "COPY", d, t), None),
        ("a test with no hold holds nothing", test_hold("n", "COPY", d, t), None),
        ("every hold in the real file is well formed", all(
            isinstance(e["holds"].get("classes"), list) and bool(e["holds"].get("until"))
            and bool(e["holds"].get("plain")) and bool(_test_keys(e))
            for e in experiments() if e.get("holds")), True),
    ]
    for n, got, want in cases:
        print(f"  {n} {'OK' if got == want else f'FAIL got {got!r} want {want!r}'}")
    return all(got == want for _, got, want in cases)


def main():
    ap = argparse.ArgumentParser(description="What does the store owe today")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--all", action="store_true", help="include obligations already paid")
    a = ap.parse_args()
    if a.selftest:
        return 0 if selftest() else 1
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
