#!/usr/bin/env python3
"""journal.py - the append-only record of what the agent did, why, and how to undo it.

WHAT THIS REPLACES. Until now every risky write was gated by "show the owner the
specifics and wait for an explicit go". That step did three jobs at once and only one
of them was permission:
    1. PERMISSION      the owner said yes.
    2. ACCOUNTABILITY  the owner SAW the before and after.
    3. REVERSIBILITY   the owner knew what had just changed, so could put it back.
Removing the human removes all three. This file is jobs 2 and 3. autonomy.py is job 1.

An unattended agent that cannot be audited is not autonomous, it is unaccountable.
The difference is entirely whether a record like this exists.

APPEND-ONLY, AND THAT IS LOAD-BEARING. Entries are never edited. An outcome is a NEW
line referencing the action's id, not a mutation of the action's line. Two reasons:
a crash mid-rewrite cannot corrupt history, and an agent that can rewrite its own
record of what it did can quietly launder a bad decision. The file is the evidence.

EVERY ACTION CARRIES ITS REVERSAL. Not a description of one, the literal command.
`journal.py --undo <id>` prints it. The rule enforced in autonomy.py is that an
action class with no reversal cannot be autonomous, which is why PURCHASE could never
be autonomous even if the owner asked: money out of a bank has no `--revert` flag.

BUDGETS READ FROM HERE. Velocity caps are counted off the ledger rather than held in
a counter, so a crashed run cannot forget that it already spent its allowance, and so
the count and the audit trail can never disagree.

    python journal.py                     # last 20 entries
    python journal.py --tail 50
    python journal.py --pending           # actions whose outcome window is still open
    python journal.py --matured           # outcome window closed, not yet measured
    python journal.py --undo <id>         # print the reversal command
    python journal.py --selftest
"""
import json
import os
import sys
import uuid
from pathlib import Path

import clock

HERE = Path(__file__).parent
DIR = HERE / "product data" / "autonomy"
LEDGER = DIR / "journal.jsonl"

ACTION = "action"
OUTCOME = "outcome"
REFUSAL = "refusal"
NOTE = "note"

# A refusal is journalled too. An agent that silently declines to act looks identical
# to an agent that had nothing to do, and those are very different stores.


def _path():
    return Path(os.environ.get("WAVEBREAK_JOURNAL", LEDGER))


def _append(obj):
    p = _path()
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(obj, sort_keys=True) + "\n")
    return obj


def read_all():
    """Every entry, oldest first. A malformed line is reported, never skipped silently."""
    p = _path()
    if not p.exists():
        return []
    out = []
    for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except ValueError:
            print(f"  WARN {p.name}:{n} is not valid JSON. Ledger may be truncated.",
                  file=sys.stderr)
    return out


def record(cls, key, action, reason, reversal,
           before=None, after=None, metric=None, window_days=None, dry_run=False,
           play=None, baseline=None):
    """Record one action. Returns the entry.

    reversal  the literal shell command that undoes this, or None. autonomy.py
              refuses to authorize an autonomous action without one.
    metric    the name of the thing this action is betting it will move, so learn.py
              knows what to measure later. None means unmeasurable, which is allowed
              but is itself a signal (see selfcheck.py).
    window_days  how long before that bet can be judged.
    play      a NAME for the kind of bet, finer than the class: "add-size-word",
              "fix-spelling", "bid-up", "price-down". The class says which lever was
              pulled; the play says which theory was being tested. Lessons aggregate
              by play, because "COPY worked" is not a usable finding and "putting a
              size word in the title lifted CTR on 3 of 4 listings" is.
    baseline  the metric snapshot taken IMMEDIATELY BEFORE the action. Captured at
              action time rather than reconstructed later, because a baseline derived
              after the fact is a baseline chosen after seeing the result.
    """
    day, src = clock.today_str()
    e = {
        "id": uuid.uuid4().hex[:12],
        "type": ACTION,
        "date": day,
        "date_source": src,
        "class": cls,
        "key": key,
        "action": action,
        "reason": reason,
        "reversal": reversal,
        "before": before,
        "after": after,
        "metric": metric,
        "window_days": window_days,
        "dry_run": bool(dry_run),
        "play": play,
        "baseline": baseline,
    }
    return _append(e)


def record_refusal(cls, key, action, reason):
    day, src = clock.today_str()
    return _append({"id": uuid.uuid4().hex[:12], "type": REFUSAL, "date": day,
                    "date_source": src, "class": cls, "key": key,
                    "action": action, "reason": reason})


def record_outcome(action_id, verdict, before=None, after=None, note=None):
    """Attach a measured result to an earlier action. verdict: win / loss / flat / unmeasurable."""
    day, src = clock.today_str()
    return _append({"id": uuid.uuid4().hex[:12], "type": OUTCOME, "date": day,
                    "date_source": src, "action_id": action_id, "verdict": verdict,
                    "before": before, "after": after, "note": note})


def record_note(text, tag=None):
    day, src = clock.today_str()
    return _append({"id": uuid.uuid4().hex[:12], "type": NOTE, "date": day,
                    "date_source": src, "tag": tag, "text": text})


def actions(cls=None, key=None, since=None, include_dry=False):
    out = []
    for e in read_all():
        if e.get("type") != ACTION:
            continue
        if not include_dry and e.get("dry_run"):
            continue
        if cls and e.get("class") != cls:
            continue
        if key and e.get("key") != key:
            continue
        if since and (e.get("date") or "") < since:
            continue
        out.append(e)
    return out


def spent_today(cls=None):
    """Actions committed today, for the velocity budget. Dry runs never count."""
    day, _ = clock.today_str()
    return len([e for e in actions(cls=cls) if e.get("date") == day])


def outcomes_by_action():
    return {e["action_id"]: e for e in read_all()
            if e.get("type") == OUTCOME and e.get("action_id")}


def matured(as_of=None):
    """Committed actions whose outcome window has closed and that carry no outcome yet."""
    if as_of is None:
        as_of, _ = clock.today_str()
    done = outcomes_by_action()
    out = []
    for e in actions():
        if e["id"] in done or not e.get("window_days") or not e.get("metric"):
            continue
        if e.get("date") and _plus(e["date"], e["window_days"]) <= as_of:
            out.append(e)
    return out


def pending(as_of=None):
    """Committed actions still inside their outcome window."""
    if as_of is None:
        as_of, _ = clock.today_str()
    done = outcomes_by_action()
    return [e for e in actions()
            if e["id"] not in done and e.get("window_days") and e.get("date")
            and _plus(e["date"], e["window_days"]) > as_of]


def _plus(iso, days):
    import datetime as dt
    return (dt.date.fromisoformat(iso) + dt.timedelta(days=int(days))).isoformat()


def find(entry_id):
    for e in read_all():
        if e.get("id") == entry_id:
            return e
    return None


def _fmt(e):
    t = e.get("type")
    if t == ACTION:
        dry = " [DRY]" if e.get("dry_run") else ""
        return (f"{e.get('date')}  {e['id']}  {e.get('class'):<9} {e.get('key','')}\n"
                f"    {e.get('action')}{dry}\n"
                f"    why: {e.get('reason')}")
    if t == OUTCOME:
        return (f"{e.get('date')}  {e['id']}  OUTCOME   -> {e.get('action_id')} "
                f"{str(e.get('verdict')).upper()}\n    {e.get('note') or ''}")
    if t == REFUSAL:
        return (f"{e.get('date')}  {e['id']}  REFUSED   {e.get('class')} {e.get('key','')}\n"
                f"    {e.get('action')}\n    because: {e.get('reason')}")
    return f"{e.get('date')}  {e.get('id')}  NOTE      {e.get('text','')}"


def selftest():
    import tempfile
    ok = True
    with tempfile.TemporaryDirectory() as td:
        os.environ["WAVEBREAK_JOURNAL"] = str(Path(td) / "j.jsonl")
        os.environ["WAVEBREAK_FAKE_TODAY"] = "2026-09-20"

        a = record("PRICING", "cruise-kit", "price 29.99 -> 28.99",
                   "views but no sales for 21d", "python reprice_apply.py cruise --price 29.99 --commit",
                   before=29.99, after=28.99, metric="cvr", window_days=21)
        record("PRICING", "x", "dry thing", "r", "cmd", dry_run=True)

        if spent_today("PRICING") != 1:
            print("  FAIL: dry run counted against the budget"); ok = False
        else:
            print("  budget ignores dry runs OK")

        if len(matured()) != 0:
            print("  FAIL: matured inside the window"); ok = False

        os.environ["WAVEBREAK_FAKE_TODAY"] = "2026-10-15"
        m = matured()
        if len(m) != 1 or m[0]["id"] != a["id"]:
            print(f"  FAIL: window did not mature ({len(m)})"); ok = False
        else:
            print("  outcome window matures on time OK")

        record_outcome(a["id"], "win", note="impressions up")
        if matured():
            print("  FAIL: measured action still listed as matured"); ok = False
        else:
            print("  measured action leaves the queue OK")

        if find(a["id"])["reversal"] != "python reprice_apply.py cruise --price 29.99 --commit":
            print("  FAIL: reversal did not round-trip"); ok = False
        else:
            print("  reversal round-trips OK")

        for k in ("WAVEBREAK_JOURNAL", "WAVEBREAK_FAKE_TODAY"):
            os.environ.pop(k, None)
    return ok


def main():
    args = sys.argv[1:]
    if "--selftest" in args:
        return 0 if selftest() else 1
    if "--undo" in args:
        i = args.index("--undo")
        e = find(args[i + 1]) if i + 1 < len(args) else None
        if not e:
            print("No such entry."); return 1
        if not e.get("reversal"):
            print(f"{e['id']} has NO reversal recorded. It cannot be undone by command.")
            return 1
        print(f"# undoes {e['id']}: {e.get('action')}")
        print(e["reversal"])
        return 0
    if "--matured" in args:
        rows = matured()
        print(f"{len(rows)} action(s) ready to measure")
    elif "--pending" in args:
        rows = pending()
        print(f"{len(rows)} action(s) still inside their outcome window")
    else:
        n = 20
        if "--tail" in args:
            i = args.index("--tail")
            n = int(args[i + 1]) if i + 1 < len(args) else 20
        rows = read_all()[-n:]
    if not rows:
        print("  (nothing)")
    for e in rows:
        print(_fmt(e))
    return 0


if __name__ == "__main__":
    sys.exit(main())
