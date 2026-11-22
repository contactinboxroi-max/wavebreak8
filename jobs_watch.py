#!/usr/bin/env python3
"""jobs_watch.py - did each scheduled job leave its mark on master on time?

WHY: on 2026-10-16/17 the account's AI usage cap stopped every routine for about 42 hours and
nobody was told, because everything that would have noticed ran inside the same capped account.
This reads only git history, so it also runs on GitHub's own scheduler
(.github/workflows/jobs-watch.yml), outside the Claude account; that job opens an issue that
mentions the owner, which GitHub emails (owner's choice "A", 2026-10-18).

Each job's mark is the file it always changes when it works (read from master 2026-10-01 to
10-18). A session that does the job by hand counts too: the work got done.

    python jobs_watch.py                      # one line per job; exit 10 when one is overdue
    python jobs_watch.py --at 2026-10-17T12:00  # as it would have read then (UTC)
    python jobs_watch.py --selftest

THE WAVEBREAK8 DAILY POST AND ITS CAROUSEL JOB ARE NOT WATCHED SINCE 2026-11-18: the owner stopped
that post ("no" to keeping it, docs/owner-decisions.md) and both routines are switched off. The brand
account's Reels are brand_post.py's and are not watched here.
"""
import datetime as dt
import subprocess
import sys
import time

# (job, the file it changes when it works, hours it may go without changing)
JOBS = [
    ("supplier check (daily, 06:24 UTC)", "product data/supplier_status.json", 26),
    ("daily operator's product search (daily, 08:49 UTC)", "product data/batch_log.md", 30),
    ("research machine (every 3 hours)", "research/findings", 9),
]

def last_change(path, before=None):
    """Unix time of the newest commit touching path (at or before `before`), or None."""
    cmd = ["git", "log", "-1", "--format=%ct"] + ([f"--until={int(before)}"] if before else [])
    out = subprocess.run(cmd + ["--", path], capture_output=True, text=True, check=True).stdout
    return int(out) if out.strip() else None


def readings(now=None, change=None):
    """[(job, hours since its mark or None, allowed hours)] for every job."""
    now = now or time.time()
    change = change or last_change
    out = []
    for job, path, hours in JOBS:
        t = change(path, now)
        out.append((job, None if t is None else (now - t) / 3600, hours))
    return out


def overdue(rows):
    return [(job, age) for job, age, hours in rows if age is None or age > hours]


def say(age):
    return "no mark found" if age is None else f"last ran {age:.0f} hours ago"


def selftest():
    now = dt.datetime(2026, 11, 11, 12, 0, tzinfo=dt.timezone.utc).timestamp()
    h = 3600
    a = {j.split(" (")[0]: age for j, age, _ in readings(now, lambda path, t: now - 40 * h)}
    cases = [
        ("a job goes by its own file", round(a["supplier check"]), 40),
        ("40 hours is overdue, 5 is not",
         (len(overdue(readings(now, lambda path, t: now - 40 * h))), overdue(readings(now, lambda path, t: now - 5 * h))),
         (len(JOBS), [])),
        ("a file with no commit is overdue", len(overdue(readings(now, lambda path, t: None))), len(JOBS)),
        ("the stopped Wavebreak8 post and its carousels are not watched",
         any("post" in j or "carousel" in j for j, _, _ in JOBS), False),
        ("every job names a file and a limit", all(p and hrs > 0 for _, p, hrs in JOBS), True),
    ]
    for n, got, want in cases:
        print(f"  {n} {'OK' if got == want else f'FAIL got {got!r} want {want!r}'}")
    return all(got == want for _, got, want in cases)


def summary(now=None):
    """One line for the daily message."""
    late = overdue(readings(now))
    if not late:
        return f"all {len(JOBS)} scheduled jobs ran on time"
    return "OVERDUE: " + "; ".join(f"{job}, {say(age)}" for job, age in late)


def main():
    if "--selftest" in sys.argv:
        return 0 if selftest() else 1
    now = None
    if "--at" in sys.argv:
        at = dt.datetime.fromisoformat(sys.argv[sys.argv.index("--at") + 1])
        now = at.replace(tzinfo=dt.timezone.utc).timestamp()
    rows = readings(now)
    for job, age, hours in rows:
        late = age is None or age > hours
        print(f"{'OVERDUE' if late else 'ok':<8} {job}: {say(age)} (allowed {hours})")
    return 10 if overdue(rows) else 0


if __name__ == "__main__":
    sys.exit(main())
