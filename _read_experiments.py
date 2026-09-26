#!/usr/bin/env python3
"""_read_experiments.py - what has been tested, what is live, and what is due for a read.

READ-ONLY. Reads product data/brand_ab.json and reports each experiment's state against
today's date, so a registered test cannot quietly expire unread the way the promoted-bid A/B
did (read 24 days late, verdict INCONCLUSIVE, nothing learned).

WHY THIS IS A SCRIPT AND NOT A NOTE: an experiment with no read date is a change nobody
measured. The repo has already paid for that once.

    python _read_experiments.py
    python _read_experiments.py --results pin-layout-2026-09     # pull live pin metrics
"""
import argparse
import json
import sys
from datetime import date, datetime
from pathlib import Path

HERE = Path(__file__).parent
LEDGER = HERE / "product data" / "brand_ab.json"


def load():
    return json.loads(LEDGER.read_text(encoding="utf-8"))


def parse(d):
    try:
        return datetime.strptime(d, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


def show(ledger):
    today = date.today()
    print(f"EXPERIMENTS  (today {today})\n")
    for e in ledger.get("experiments", []):
        status = e.get("status", "?")
        print(f"  {e['id']}")
        print(f"    status   {status}")
        if e.get("question"):
            print(f"    question {e['question']}")
        if e.get("one_variable"):
            print(f"    variable {e['one_variable']}")
        if e.get("primary_metric"):
            print(f"    metric   {e['primary_metric']}")
        due = parse(e.get("readAfter"))
        if due:
            delta = (due - today).days
            when = (f"in {delta} days" if delta > 0 else
                    f"DUE TODAY" if delta == 0 else f"OVERDUE by {-delta} days")
            print(f"    read on  {due}  ({when})")
        if e.get("outcome"):
            print(f"    outcome  {e['outcome']}")
        if e.get("kill_condition"):
            print(f"    kill     {e['kill_condition']}")
        if e.get("read_note"):
            print(f"    note     {e['read_note']}")
        print()

    nt = ledger.get("not_testable", {})
    if nt:
        print("NOT TESTABLE (do not propose these as tests):")
        for k, v in nt.items():
            if not k.startswith("_"):
                print(f"  {k}: {str(v)[:110]}")
        print()


def pull_results(exp_id):
    """Pull live Pinterest pin metrics for a pin-layout experiment.

    COMPACT ON PURPOSE (rewritten 2026-09-26): the first version printed the whole daily
    structure and produced 81KB of rows. This prints one line per pin and the account totals.
    It does NOT compute a winner: the sample is far too small for that and naming one would
    be the mistake this file exists to prevent.
    """
    import pinterest_metrics as PM

    ledger = load()
    exp = next((e for e in ledger["experiments"] if e["id"] == exp_id), None)
    if not exp:
        sys.exit(f"no experiment {exp_id!r}")
    if exp.get("surface") != "pinterest":
        sys.exit(f"{exp_id} is not a Pinterest experiment")

    start, end = date(2026, 9, 1), date.today()
    rows = PM.pin_rows(start, end)
    print(f"{len(rows)} pin(s), metrics {start} to {end}.\n")
    if not rows:
        print("Nothing to read yet. Post the test set first.")
        return
    for r in rows:
        if r["error"]:
            print(f"  {r['board'][:26]:26} {r['pin']}  {r['error']}")
        else:
            print(f"  {r['board'][:26]:26} {r['pin']}  imp {r['imp']:>5}  save {r['save']:>3}  "
                  f"click {r['click']:>3}  {(r['title'] or '')[:40]}")
    t = PM.totals(start, end)
    print(f"\nACCOUNT TOTALS: {t['views']} impressions, {t['saves']} saves, "
          f"{t['clicks']} outbound clicks.")
    print(f"Kill condition on file: {exp['kill_condition']}")


def main():
    ap = argparse.ArgumentParser(description="Report registered experiments")
    ap.add_argument("--results", metavar="EXPERIMENT_ID",
                    help="pull live metrics for a Pinterest experiment")
    args = ap.parse_args()

    if args.results:
        pull_results(args.results)
    else:
        show(load())


if __name__ == "__main__":
    main()
