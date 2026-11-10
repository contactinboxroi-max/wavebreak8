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

A MARK MUST BE SOMETHING THE JOB CHANGES EVERY TIME IT WORKS (2026-11-10). The carousel job read
"32 hours overdue" on a day it had run twice: with 1 post a day (owner, 2026-11-10) and Reels queued
ahead, its right answer is often to change nothing, and on other days it changes only the post queue,
never the carousels folder. So that job is judged by what it is for: it is on time while the queue
(product data/meta_batch.json) holds a post for the coming day, or it left either file changed. The
posts job went from 3 a day to 1 the same day, so its 20 hours became 26.
"""
import datetime as dt
import json
import subprocess
import sys
import time

# (job, the file it changes when it works, hours it may go without changing)
JOBS = [
    ("supplier check (daily, 06:24 UTC)", "product data/supplier_status.json", 26),
    ("daily operator's product search (daily, 08:49 UTC)", "product data/batch_log.md", 30),
    ("carousels (daily, 10:41 UTC)", "product data/carousels", 26),
    ("Facebook and Instagram post (daily, 15:05 UTC)", "product data/meta_posted.json", 26),
]
QUEUE = "product data/meta_batch.json"
FED_BY_QUEUE = "carousels"     # the job whose purpose is a filled queue, not a changed folder


def last_change(path, before=None):
    """Unix time of the newest commit touching path (at or before `before`), or None."""
    cmd = ["git", "log", "-1", "--format=%ct"] + ([f"--until={int(before)}"] if before else [])
    out = subprocess.run(cmd + ["--", path], capture_output=True, text=True, check=True).stdout
    return int(out) if out.strip() else None


def queue_at(now):
    """The post queue as master held it at `now` (the newest commit at or before it), or None."""
    rev = subprocess.run(["git", "rev-list", "-1", f"--until={int(now)}", "HEAD"],
                         capture_output=True, text=True, check=True).stdout.strip()
    got = subprocess.run(["git", "show", f"{rev}:{QUEUE}"], capture_output=True, text=True, encoding="utf-8")
    try:
        return json.loads(got.stdout) if rev and got.returncode == 0 else None
    except ValueError:
        return None


def queue_covers(batch, now, hours):
    """True when the queue holds a post, not dropped, due within `hours` after `now`."""
    for x in (batch or {}).get("posts", []):
        try:
            t = dt.datetime.fromisoformat(x["when"].replace("Z", "+00:00")).timestamp()
        except (KeyError, ValueError, AttributeError):
            continue
        if not x.get("dropped") and now < t <= now + hours * 3600:
            return True
    return False


def readings(now=None, change=None, queue=None):
    """[(job, hours since its mark or None, allowed hours)] for every job. The queue-fed job reads
    0 hours while the queue covers the coming day; otherwise the newer of its two files counts."""
    now = now or time.time()
    change, queue = change or last_change, queue or queue_at
    out = []
    for job, path, hours in JOBS:
        t = change(path, now)
        if job.startswith(FED_BY_QUEUE):
            if queue_covers(queue(now), now, hours):
                out.append((job, 0.0, hours))
                continue
            t = max([x for x in (t, change(QUEUE, now)) if x is not None], default=None)
        out.append((job, None if t is None else (now - t) / 3600, hours))
    return out


def overdue(rows):
    return [(job, age) for job, age, hours in rows if age is None or age > hours]


def say(age):
    if age == 0:
        return "the queue holds the coming day's post"
    return "no mark found" if age is None else f"last ran {age:.0f} hours ago"


def selftest():
    now = dt.datetime(2026, 11, 11, 12, 0, tzinfo=dt.timezone.utc).timestamp()
    h = 3600
    post = lambda when, **k: dict(when=when, **k)
    full = {"posts": [post("2026-11-11T15:00:00Z")]}
    empty = {"posts": [post("2026-11-11T15:00:00Z", dropped="x"), post("2026-11-10T15:00:00Z"),
                       post("2026-11-13T15:00:00Z"), {"when": "bad"}]}
    old = lambda path, t: now - 40 * h
    by = lambda rows: {j.split(" (")[0]: (age, hrs) for j, age, hrs in rows}
    a = by(readings(now, old, lambda t: full))
    b = by(readings(now, old, lambda t: empty))
    c = by(readings(now, lambda path, t: now - (5 if path == QUEUE else 40) * h, lambda t: empty))
    d = by(readings(now, old, lambda t: None))
    cases = [
        ("a filled queue means the carousel job is on time, whatever its folder says", a["carousels"][0], 0.0),
        ("a dropped, past, far or unreadable post does not fill the queue", round(b["carousels"][0]), 40),
        ("an empty queue with nothing changed is overdue", "carousels" in str(overdue(readings(now, old, lambda t: empty))), True),
        ("a run that changed only the queue still counts", round(c["carousels"][0]), 5),
        ("an unreadable queue falls back to the files", round(d["carousels"][0]), 40),
        ("the other jobs still go by their own file", round(a["supplier check"][0]), 40),
        ("one post a day is given 26 hours", a["Facebook and Instagram post"][1], 26),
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
