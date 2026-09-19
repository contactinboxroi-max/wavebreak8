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

    Prints what Pinterest reports per pin. It does NOT compute a winner: the sample is far
    too small for that and naming one would be the mistake this file exists to prevent.
    """
    import requests
    from pinterest_auth import access_token

    ledger = load()
    exp = next((e for e in ledger["experiments"] if e["id"] == exp_id), None)
    if not exp:
        sys.exit(f"no experiment {exp_id!r}")
    if exp.get("surface") != "pinterest":
        sys.exit(f"{exp_id} is not a Pinterest experiment")

    h = {"Authorization": f"Bearer {access_token()}"}
    # Pinterest reports per-pin analytics under the pin's own analytics endpoint.
    boards = requests.get("https://api.pinterest.com/v5/boards", headers=h,
                          params={"page_size": 100}, timeout=30).json().get("items", [])
    print(f"{len(boards)} board(s). Pulling pins and per-pin metrics.\n")

    rows = []
    for b in boards:
        pins = requests.get(f"https://api.pinterest.com/v5/boards/{b['id']}/pins",
                            headers=h, params={"page_size": 100}, timeout=30)
        if pins.status_code != 200:
            continue
        for p in pins.json().get("items", []):
            style = ""
            title = p.get("title") or ""
            if "__" in title:
                style = title.split("__")[-1]
            rows.append({"board": b["name"], "pin": p["id"], "title": title,
                         "link": p.get("link"), "style": style})

    print(f"{len(rows)} pin(s) found.")
    if not rows:
        print("Nothing to read yet. Post the test set first.")
        return

    # The per-pin analytics endpoint is separate and its availability depends on the app
    # tier. Report what comes back rather than assuming the shape.
    print("\nPer-pin metrics (from /pins/{id}/analytics):")
    for r in rows[:40]:
        a = requests.get(f"https://api.pinterest.com/v5/pins/{r['pin']}/analytics",
                         headers=h,
                         params={"start_date": "2026-09-01", "end_date": "2026-12-31",
                                 "metric_types": "IMPRESSION,SAVE,OUTBOUND_CLICK"},
                         timeout=30)
        if a.status_code == 200:
            print(f"  {r['pin']}  {r['style'] or '-':6} {a.json().get('all', {})}")
        else:
            print(f"  {r['pin']}  analytics HTTP {a.status_code}: {a.text[:120]}")
            break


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
