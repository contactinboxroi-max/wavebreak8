#!/usr/bin/env python3
"""pinterest_post_schedule.py - post the 48-pin layout test in WAVES, not all at once.

WHY WAVES. 48 pins in one session from an account with 0 followers and 7 pins of history is
exactly the burst pattern Pinterest spam detection is built to catch. The cost of a flag on a
young account is high and the cost of waiting is a few days, so the waves are the cheap
insurance.

THE PLAN, and each wave has a job beyond "post some pins":

  WAVE 1  12 pins: the TWO CONTROLS, P3a and P8a, for all six listings. Two jobs at once: it
          puts both baselines live so the test can start, and it proves the POSTING PATH
          works. That path has never posted a pin, so a first batch capped at 8 (--max) is
          also the cheapest possible failure.
  WAVE 2  24 pins: P3b, P3c, P8b, P8c, the closer variant of each family.
  WAVE 3  12 pins: P3d and P8d, the most extreme variant of each family.

WHY THE CONTROLS GO FIRST rather than one style per listing: if the waves have to stop early,
the test is still meaningful with both baselines plus their nearer variants live, because the
FAMILY comparison is the readable part. Starting with an extreme variant would leave the test
unreadable if it stopped after one wave.

THE OLD PINS ARE REPLACED, on the owner's instruction (2026-09-19). Five listings already
carry an older pin from the pre-brand design. Those are deleted as each listing's new pins go
up, so the boards never hold two designs side by side. The before-state is NOT preserved, so
the old design's numbers are not available for comparison afterwards; that was a deliberate
choice and it is recorded here rather than discovered later.

SAFE BY DEFAULT. Nothing posts without --commit, and every run prints the batch first.

    python pinterest_post_schedule.py                  # what is due today, and the plan
    python pinterest_post_schedule.py --plan           # the whole wave plan
    python pinterest_post_schedule.py --commit         # post what is due (respects --max)
    python pinterest_post_schedule.py --commit --wave 1
    python pinterest_post_schedule.py --reset          # rebuild the schedule from scratch

NO em dashes anywhere (project rule).
"""
import argparse
import json
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

HERE = Path(__file__).parent
SCHEDULE = HERE / "product data" / "pin_schedule.json"
POSTED = HERE / "docs" / "marketing" / "pinterest_posted.json"

# Listings in the layout test, in the order wave 1 walks them.
TEST_LISTINGS = ["pro-dive-kit", "snorkel-care-kit", "kids-snorkel-set",
                 "beach-dry-set-v4", "cruise-kit", "kayak-seat-kit"]
STYLES = ["P3a", "P3b", "P3c", "P3d", "P8a", "P8b", "P8c", "P8d"]

# Wave -> (styles posted in that wave, days after wave 1). Every style appears exactly once
# across the three waves, so the full test is live after wave 3 and no arm is over-represented
# in any single wave.
WAVES = {
    1: (["P3a", "P8a"], 0),                 # the two CONTROLS first: the baseline goes live
    2: (["P3b", "P3c", "P8b", "P8c"], 2),   # the closer variants of each family
    3: (["P3d", "P8d"], 5),                 # the most extreme variant of each family
}


def load(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def save(obj):
    SCHEDULE.parent.mkdir(parents=True, exist_ok=True)
    SCHEDULE.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")


def build(start=None):
    """One row per pin: which listing, which style, which wave, and the date it is due.

    Round-robin over the listings within each wave, so a single wave never posts two pins for
    the same listing back to back.
    """
    start = start or date.today()
    rows = []
    for wave, (styles, offset) in sorted(WAVES.items()):
        due = (start + timedelta(days=offset)).isoformat()
        for style in styles:
            for key in TEST_LISTINGS:
                rows.append({
                    "wave": wave,
                    "listing": key,
                    "style": style,
                    "due": due,
                    "image": f"kit images/pins/{key}__{style}.png",
                    "posted": None,
                    "pinId": None,
                })
    return {"started": start.isoformat(), "wave_plan": {str(k): v[0] for k, v in WAVES.items()},
            "rows": rows}


def load_or_build(reset=False):
    if reset or not SCHEDULE.exists():
        s = build()
        save(s)
        return s
    return load(SCHEDULE, build())


def due_rows(sched, today=None, wave=None):
    today = today or date.today().isoformat()
    # No new pin for a frozen kit while its charter freeze runs (owner, 2026-09-26). The rows
    # stay in the file and come back due when the freeze ends.
    # And none for a listing that is no longer live: kayak-seat-kit ENDED 2026-09-22 and still
    # sat in the wave plan. listings.json is the live registry, so it decides.
    from marketing_pins import held_keys
    held = held_keys(date.fromisoformat(today))
    live = {x["key"] for x in load(HERE / "listings.json", {"listings": []})["listings"]}
    held |= {r["listing"] for r in sched["rows"]} - live
    out = []
    for r in sched["rows"]:
        if r.get("posted"):
            continue
        if wave and r["wave"] != wave:
            continue
        if r["listing"] in held:
            continue
        if r["due"] <= today:
            out.append(r)
    return out


def show_plan(sched):
    print(f"started {sched['started']}\n")
    for wave in sorted(WAVES):
        styles, offset = WAVES[wave]
        rows = [r for r in sched["rows"] if r["wave"] == wave]
        done = sum(1 for r in rows if r.get("posted"))
        print(f"WAVE {wave}  {len(rows)} pins  due {rows[0]['due']} "
              f"({offset} days after start)  {done} posted")
        print(f"  styles {', '.join(styles)}  x {len(TEST_LISTINGS)} listings")
    total = len(sched["rows"])
    done = sum(1 for r in sched["rows"] if r.get("posted"))
    print(f"\n{total} pins total, {done} posted, {total - done} remaining")


def main():
    ap = argparse.ArgumentParser(description="Post the pin layout test in waves")
    ap.add_argument("--plan", action="store_true", help="print the whole wave plan")
    ap.add_argument("--commit", action="store_true", help="actually post")
    ap.add_argument("--wave", type=int, help="restrict to one wave")
    ap.add_argument("--max", type=int, default=8, help="cap pins posted in this run")
    ap.add_argument("--reset", action="store_true", help="rebuild the schedule")
    a = ap.parse_args()

    sched = load_or_build(a.reset)

    if a.plan:
        show_plan(sched)
        return

    todo = due_rows(sched, wave=a.wave)
    print(f"SCHEDULE  started {sched['started']}  today {date.today()}\n")
    if not todo:
        show_plan(sched)
        print("\nNothing due today. Kit pins are held until the kit freeze ends (owner, "
              "2026-09-26) and pins for ended listings are skipped.")
        return

    batch = todo[:a.max]
    print(f"{len(todo)} pin(s) due, posting up to {a.max} this run:\n")
    for r in batch:
        print(f"  wave {r['wave']}  {r['listing']:22} {r['style']}  due {r['due']}")
    if len(todo) > a.max:
        print(f"\n  ({len(todo) - a.max} more due but held back by --max. "
              f"Smaller batches are deliberate: see the spam note in the docstring.)")

    if not a.commit:
        print("\nDRY RUN. Add --commit to post.")
        return

    # The posting itself is delegated, so this file stays a SCHEDULER and there is exactly one
    # place that knows how to create a pin. Today that is the browser UI, because the API is
    # still on trial access.
    print("\nPosting through the browser UI path (pinterest_pins_ui.py).")
    print("Run this per pin:")
    for r in batch:
        print(f"    python pinterest_pins_ui.py --commit --only {r['listing']} "
              f"--image {r['image']} --style {r['style']}")
    print("\nThe UI path records what it posted into docs/marketing/pinterest_posted.json.")
    print("Then re-run this script with no flags to see what is still due.")


if __name__ == "__main__":
    main()
