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

A plain run reports and never acts. Every obligation names its own next step; run that.

THE DIARY IS ALSO THE ONE SHARED PLAN (owner "Let's do this", 2026-12-06, to kem_glitch's reel
on one lead agent: align, plan, implement, verify; the form below is Claude's). Several sessions
work in this folder at once and had no way to see what another had taken, and an item was
"done" when someone edited a flag. So, two writes and nothing more:
  claim  marks an item taken by one session; another session sees it and picks something else.
         A claim lapses after CLAIM_HOURS, because a session can die without letting go.
  done   closes an item only when its `check` (a command) exits 0. With no check, the closer
         must say how it was checked (--note). A repeating item moves on by repeat_days.

    python due.py            # what is overdue or close
    python due.py --all      # every obligation, including the ones already paid
    python due.py claim <id> --by <task>     # take an item before starting it
    python due.py free <id>                  # give it back unfinished
    python due.py done <id> [--note "how it was checked"] [--result "Above Standard"]
    python due.py --selftest
"""
import argparse
import datetime as dt
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).parent
CALENDAR = HERE / "product data" / "autonomy" / "calendar.json"
EXPERIMENTS = HERE / "product data" / "brand_ab.json"
SOON_DAYS = 30          # inside this, an obligation is worth seeing before it lands
CLAIM_HOURS = 12        # a claim older than this is free again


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


def _load():
    return json.loads(CALENDAR.read_text(encoding="utf-8"))


def _save(cal):
    CALENDAR.write_text(json.dumps(cal, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def _item(cal, oid):
    for o in cal.get("obligations", []):
        if o.get("id") == oid:
            return o
    raise SystemExit(f"no diary item {oid!r} (python due.py --all lists them)")


def _utcnow():
    return dt.datetime.now(dt.timezone.utc)


def taken(o, now=None):
    """'by NAME, Nh ago' while another session holds the item, else None. The time is the
    container's: a claim only has to outlive one working session, it is not a dated record."""
    c = o.get("claimed") or {}
    try:
        hours = ((now or _utcnow()) - dt.datetime.fromisoformat(c["at"])).total_seconds() / 3600
    except (KeyError, TypeError, ValueError):
        return None
    return f"by {c.get('by', '?')}, {hours:.0f}h ago" if hours < CLAIM_HOURS else None


def claim(oid, by, now=None):
    cal = _load()
    o = _item(cal, oid)
    if o.get("done"):
        print(f"{oid} is already done.")
        return 1
    held = taken(o, now)
    if held and o["claimed"].get("by") != by:
        print(f"{oid} is taken {held}. Pick another item; it frees itself after {CLAIM_HOURS}h.")
        return 1
    o["claimed"] = {"by": by, "at": (now or _utcnow()).isoformat(timespec="seconds")}
    _save(cal)
    print(f"{oid} taken by {by}. Close it with: python due.py done {oid}")
    return 0


def free(oid):
    cal = _load()
    _item(cal, oid).pop("claimed", None)
    _save(cal)
    print(f"{oid} is free.")
    return 0


def finish(oid, note=None, result=None, day=None, run=subprocess.run):
    """Close an item, or move a repeating one on. Its `check` must exit 0 first; with no check
    the closer says how it was checked. The date stamped is an outside clock's (CLAUDE.md)."""
    cal = _load()
    o = _item(cal, oid)
    if o.get("done"):
        print(f"{oid} is already done.")
        return 0
    if day is None:
        day, source = today()
        if source != "external":
            print(f"NOT DONE: the date is from the {source}; a date is stamped only from an outside "
                  f"clock. Run it again when online.")
            return 1
    proof = []
    if o.get("check"):
        r = run(o["check"], shell=True, cwd=HERE, capture_output=True, text=True,
                encoding="utf-8", errors="replace", timeout=900)
        tail = ((r.stdout or "") + (r.stderr or "")).strip().splitlines()[-8:]
        if tail:
            print("\n".join(tail))
        if r.returncode != 0:
            print(f"NOT DONE: its check exited {r.returncode}: {o['check']}")
            return 1
        proof.append("check passed" + (f" ({tail[-1].strip()[:160]})" if tail else ""))
    elif not note:
        print(f'NOT DONE: {oid} has no check a computer can run, so say how it was checked: '
              f'--note "..."')
        return 1
    if note:
        proof.append(note)
    o.pop("claimed", None)
    o["last_read"] = day.isoformat()
    if result:
        o["last_result"] = result
    if o.get("repeat_days"):
        o["due"] = (day + dt.timedelta(days=int(o["repeat_days"]))).isoformat()
        o["outcome"] = f"{day}: " + "; ".join(proof)
        print(f"{oid} paid for {day}; next due {o['due']}.")
    else:
        o["done"] = True
        o["done_note"] = f"Closed {day}: " + "; ".join(proof)
        print(f"{oid} done.")
    _save(cal)
    return 0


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
    cases += _plan_cases()
    for n, got, want in cases:
        print(f"  {n} {'OK' if got == want else f'FAIL got {got!r} want {want!r}'}")
    return all(got == want for _, got, want in cases)


def _plan_cases():
    """claim and done against a scratch copy of the diary, never the real one."""
    import contextlib
    import io
    import tempfile
    from types import SimpleNamespace as NS
    global CALENDAR
    real = CALENDAR
    checks_ok = all(isinstance(o.get("check", ""), str) for o in obligations())
    ran = lambda code: (lambda *a, **k: NS(returncode=code, stdout="4 of 4 posted\n", stderr=""))
    day, t0 = dt.date(2026, 12, 6), dt.datetime(2026, 12, 6, 9, tzinfo=dt.timezone.utc)
    with tempfile.TemporaryDirectory() as tmp:
        CALENDAR = Path(tmp) / "calendar.json"
        _save({"obligations": [{"id": "one", "due": "2026-12-06", "check": "x"},
                               {"id": "plain", "due": "2026-12-06"},
                               {"id": "weekly", "due": "2026-12-06", "repeat_days": 7}]})
        get = lambda oid: _item(_load(), oid)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                c = [("a free item can be taken", claim("one", "a", t0), 0),
                     ("a second session is refused while the claim is live",
                      claim("one", "b", t0 + dt.timedelta(hours=3)), 1),
                     ("the same session may take it again", claim("one", "a", t0), 0),
                     ("a claim lapses after CLAIM_HOURS",
                      claim("one", "b", t0 + dt.timedelta(hours=CLAIM_HOURS + 1)), 0),
                     ("a failing check does not close it", finish("one", day=day, run=ran(1)), 1),
                     ("so it stays open", bool(get("one").get("done")), False),
                     ("a passing check closes it", finish("one", day=day, run=ran(0)), 0),
                     ("closed, with the check's words", get("one").get("done_note"),
                      "Closed 2026-12-06: check passed (4 of 4 posted)"),
                     ("closing lets go of the claim", "claimed" in get("one"), False),
                     ("no check and no note is refused", finish("plain", day=day), 1),
                     ("no check, with a note, closes", finish("plain", note="read by eye", day=day), 0),
                     ("a repeating item moves on", (finish("weekly", note="ok", day=day),
                                                    get("weekly")["due"], bool(get("weekly").get("done"))),
                      (0, "2026-12-13", False))]
        finally:
            CALENDAR = real
    return c + [("every check in the real diary is a command string", checks_ok, True)]


def main():
    ap = argparse.ArgumentParser(description="What does the store owe today")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--all", action="store_true", help="include obligations already paid")
    ap.add_argument("action", nargs="?", choices=["claim", "free", "done"])
    ap.add_argument("id", nargs="?")
    ap.add_argument("--by", help="claim: who takes it (the session's task, in a few words)")
    ap.add_argument("--note", help="done: how it was checked")
    ap.add_argument("--result", help="done: the reading a goal compares, e.g. 'Above Standard'")
    a = ap.parse_args()
    if a.selftest:
        return 0 if selftest() else 1
    if a.action:
        if not a.id:
            ap.error(f"{a.action} needs an item id")
        if a.action == "claim":
            if not a.by:
                ap.error("claim needs --by")
            return claim(a.id, a.by)
        return free(a.id) if a.action == "free" else finish(a.id, a.note, a.result)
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
                  + (f"  needs {o['ebay_reads']} eBay reads" if o.get("ebay_reads") else "")
                  + (f"  TAKEN {taken(o)}" if taken(o) else ""))
            print(f"              {o.get('what','')}")
            print(f"        NEXT: {o.get('then','(no next step recorded)')}")
        print()
    if soon:
        print(f"WITHIN {SOON_DAYS} DAYS ({len(soon)}).")
        for n, o, d in soon:
            print(f"  [in {n:>3}d] {o['id']}  ({d})" + (f"  TAKEN {taken(o)}" if taken(o) else "")
                  + f"  {o.get('what','')}")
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
