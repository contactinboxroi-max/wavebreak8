#!/usr/bin/env python3
"""learn.py - close the loop. Measure what the agent did, and change what it does next.

THIS IS THE PIECE THAT MAKES THE STORE IMPROVE RATHER THAN JUST CHANGE. Without it,
autopilot is a machine for making confident edits forever at a fixed rate, with no
mechanism by which a bad theory ever stops being acted on. The journal records the
bet; this reads the result and prices the next one.

THE LOOP, END TO END:
    autopilot   picks a play, snapshots the metric, acts, journals the bet
    (wait)      the outcome window passes
    learn       re-measures the SAME metric with the SAME function, scores it
    lessons     the play's weight moves, and autopilot ranks differently tomorrow
    autonomy    three losses in a row and the circuit breaker halts everything

WHAT IT IS HONESTLY LEARNING ABOUT, AND WHAT IT IS NOT. Measured on the day this was
written: 16 kits, 1424 impressions, 26 views and ZERO transactions over 30 days. So
every verdict below is about TRAFFIC. Calling a traffic win a profit win would be the
same error this repo already names twice (reading Browse ACTIVE listings as demand,
and quoting a margin from prose). The lesson file says so in its own text, in the
file, where the next agent will read it.

FOUR RULES THAT KEEP IT HONEST:

  1. THE BASELINE IS CAPTURED BEFORE THE ACTION, NEVER RECONSTRUCTED AFTER. A baseline
     chosen once the result is known is not a baseline, it is a rationalisation. An
     action with no stored baseline is scored `unmeasurable`, not scored generously.

  2. A FAILED MEASUREMENT IS NOT A RESULT. If the analytics call fails, the action
     stays in the queue and is retried. It is never booked as a loss, because a loss
     trips the circuit breaker and halting the store over an API outage is absurd.
     Same distinction as everywhere else here: could-not-check is not a clean bill of
     health, and it is not a bad one either.

  3. SMALL SAMPLES DO NOT MOVE BEHAVIOUR. Under MIN_N observations a play's weight is
     pinned at 1.0 and its confidence reads `none`. This store generates a handful of
     data points a month; a loop that swung hard on n=1 would be learning noise, and
     it would do so with total confidence.

  4. CONFIDENCE NEVER EXCEEDS `moderate`. There is no sample size reachable by this
     store in the near term that justifies more, and a label of `high` would invite
     exactly the over-reading rule 3 exists to prevent.

    python learn.py               # measure what has matured, update the lessons
    python learn.py --dry-run     # show what it would conclude, write nothing
    python learn.py --show        # just print the current lessons
    python learn.py --selftest
"""
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import clock
import journal
import metrics

HERE = Path(__file__).parent
LESSONS = HERE / "product data" / "autonomy" / "lessons.json"

# How much a metric must move before it counts as anything. Traffic on a store this
# small is noisy: a listing going 2 views -> 3 views is not a 50% improvement, it is
# one person. Percentage AND absolute floors both have to clear.
WIN_PCT, LOSS_PCT = 0.15, -0.15
MIN_ABS = {"impressions": 10, "views": 3, "ctr": 0.02, "cvr": 0.5, "sales": 1}

MIN_N = 3           # observations before a play may move its own weight at all
MAX_N_CONF = 6      # observations for the top confidence tier this store can earn
WEIGHT_FLOOR, WEIGHT_CEIL = 0.5, 1.5


def load_lessons():
    try:
        return json.loads(LESSONS.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"plays": {}, "listing_notes": {}}


def weight_for(play, lessons=None):
    """The multiplier autopilot applies to a candidate using this play. 1.0 = no opinion."""
    l = lessons if lessons is not None else load_lessons()
    return float((l.get("plays", {}).get(play) or {}).get("weight", 1.0))


def _verdict(metric, before, after):
    """win / loss / flat, or None when it cannot be told."""
    if not before or not after:
        return None, "no baseline stored"
    b, a = before.get(metric), after.get(metric)
    if b is None or a is None:
        return None, f"metric {metric!r} absent from one side"
    change = a - b
    floor = MIN_ABS.get(metric, 0)
    if abs(change) < floor:
        return "flat", f"{metric} {b:g} -> {a:g} (moved less than the {floor:g} noise floor)"
    pct = (change / b) if b else (1.0 if a else 0.0)
    if pct >= WIN_PCT:
        return "win", f"{metric} {b:g} -> {a:g} ({pct:+.0%})"
    if pct <= LOSS_PCT:
        return "loss", f"{metric} {b:g} -> {a:g} ({pct:+.0%})"
    return "flat", f"{metric} {b:g} -> {a:g} ({pct:+.0%})"


def measure(entry, token=None):
    """(verdict, note, after) for one matured action. verdict None means retry later."""
    base = entry.get("baseline") or {}
    item_id = base.get("itemId")
    if not item_id:
        return "unmeasurable", "no itemId recorded with the baseline", None

    days = int(entry.get("window_days") or base.get("window_days") or 30)
    after, err = metrics.snapshot(item_id, days=days, token=token)
    if err:
        # Transient. Leave it in the queue rather than inventing a result.
        return None, f"could not measure ({err})", None

    v, note = _verdict(entry.get("metric"), base, after)
    if v is None:
        return "unmeasurable", note, after
    return v, note, after


def rebuild_lessons(existing=None):
    """Aggregate every measured outcome into per-play weights."""
    outs = journal.outcomes_by_action()
    acts = {e["id"]: e for e in journal.actions()}

    tally = defaultdict(lambda: {"win": 0, "loss": 0, "flat": 0, "unmeasurable": 0,
                                 "keys": [], "metric": None})
    for aid, o in outs.items():
        a = acts.get(aid)
        if not a:
            continue
        play = a.get("play") or f"{a.get('class')}/unnamed"
        t = tally[play]
        v = o.get("verdict")
        if v in t:
            t[v] += 1
        t["metric"] = t["metric"] or a.get("metric")
        if a.get("key"):
            t["keys"].append(a["key"])

    plays = {}
    for play, t in tally.items():
        scored = t["win"] + t["loss"] + t["flat"]
        if scored < MIN_N:
            conf, weight = "none", 1.0
        else:
            rate = (t["win"] - t["loss"]) / scored
            span = 0.15 if scored < MAX_N_CONF else 0.30
            conf = "low" if scored < MAX_N_CONF else "moderate"
            weight = round(min(WEIGHT_CEIL, max(WEIGHT_FLOOR, 1.0 + rate * span)), 3)
        plays[play] = {
            "n_scored": scored, "win": t["win"], "loss": t["loss"], "flat": t["flat"],
            "unmeasurable": t["unmeasurable"], "metric": t["metric"],
            "confidence": conf, "weight": weight,
            "listings": sorted(set(t["keys"]))[:12],
        }

    day, src = clock.today_str()
    return {
        "_note": (
            "GENERATED BY learn.py. Do not hand-edit: the next run overwrites it. "
            "WHAT THESE WEIGHTS ARE: a multiplier autopilot applies when ranking "
            "candidate actions, so a play that keeps losing gets proposed less often. "
            "WHAT THEY ARE NOT: evidence about profit. This store had zero kit "
            "transactions when the loop was built, so every verdict here is a TRAFFIC "
            "verdict (impressions, views, CTR). A traffic win is a real but partial "
            "proxy and must not be quoted as a sales result. Confidence is capped at "
            "'moderate' on purpose; no sample this store can reach soon justifies more. "
            "Under n=" + str(MIN_N) + " a play's weight is pinned at 1.0 so noise "
            "cannot steer behaviour."),
        "generated": day,
        "generated_clock_source": src,
        "thresholds": {"win_pct": WIN_PCT, "loss_pct": LOSS_PCT,
                       "noise_floors": MIN_ABS, "min_n": MIN_N},
        "plays": plays,
        "listing_notes": (existing or {}).get("listing_notes", {}),
    }


def run(commit=True, token=None):
    day, src = clock.today_str()
    print(f"LEARN  {day} ({src})")

    due = journal.matured()
    print(f"  {len(due)} action(s) with a closed outcome window")

    measured, retry = 0, 0
    for e in due:
        v, note, after = measure(e, token=token)
        label = f"{e.get('play') or e.get('class')} on {e.get('key')}"
        if v is None:
            retry += 1
            print(f"    RETRY LATER  {label}: {note}")
            continue
        measured += 1
        print(f"    {v.upper():<13}{label}: {note}")
        if commit:
            journal.record_outcome(e["id"], v, before=e.get("baseline"),
                                   after=after, note=note)

    existing = load_lessons()
    lessons = rebuild_lessons(existing)
    if commit:
        LESSONS.parent.mkdir(parents=True, exist_ok=True)
        LESSONS.write_text(json.dumps(lessons, indent=1), encoding="utf-8")
        print(f"  lessons written to {LESSONS.relative_to(HERE)}")
    else:
        print("  DRY RUN, nothing written")

    show(lessons)

    streak = 0
    try:
        import autonomy
        streak = autonomy.loss_streak()
        if streak >= autonomy.LOSS_STREAK_HALT:
            print(f"\n  CIRCUIT BREAKER: {streak} losses in a row. Autopilot is HALTED "
                  f"until `python autonomy.py --resume`.")
    except Exception:
        pass

    print(f"\n  measured {measured}, retry later {retry}")
    return 0 if not retry else 0


def show(lessons=None):
    l = lessons if lessons is not None else load_lessons()
    plays = l.get("plays") or {}
    if not plays:
        print("\n  no plays scored yet. The loop has nothing to learn from until "
              "autopilot has acted and a window has closed.")
        return
    print(f"\n  {'PLAY':<34}{'N':>3}{'W':>3}{'L':>3}{'F':>3}{'WEIGHT':>8}  CONFIDENCE")
    for name, p in sorted(plays.items(), key=lambda kv: -kv[1]["weight"]):
        print(f"  {name[:32]:<34}{p['n_scored']:>3}{p['win']:>3}{p['loss']:>3}"
              f"{p['flat']:>3}{p['weight']:>8.2f}  {p['confidence']}")


def selftest():
    import os
    import tempfile
    ok = True
    with tempfile.TemporaryDirectory() as td:
        os.environ["WAVEBREAK_JOURNAL"] = str(Path(td) / "j.jsonl")
        os.environ["WAVEBREAK_FAKE_TODAY"] = "2026-09-20"

        def want(label, cond):
            nonlocal ok
            print(f"  {label} {'OK' if cond else 'FAIL'}")
            ok = ok and bool(cond)

        base = {"itemId": "1", "impressions": 100.0, "views": 10.0, "ctr": 1.0}
        want("clear rise is a win", _verdict("impressions", base, {"impressions": 200.0})[0] == "win")
        want("clear fall is a loss", _verdict("impressions", base, {"impressions": 40.0})[0] == "loss")
        want("small wiggle is flat", _verdict("impressions", base, {"impressions": 104.0})[0] == "flat")
        want("noise floor beats percentage",
             _verdict("views", {"views": 1.0}, {"views": 2.0})[0] == "flat")
        want("missing baseline is not a verdict", _verdict("views", None, {"views": 5.0})[0] is None)

        # A play under MIN_N must not move its own weight.
        for i in range(2):
            a = journal.record("COPY", f"k{i}", "retitle", "r", "u",
                               metric="ctr", window_days=30, play="COPY/add-size-word",
                               baseline=base)
            journal.record_outcome(a["id"], "win")
        l = rebuild_lessons()
        want("under MIN_N the weight stays pinned at 1.0",
             l["plays"]["COPY/add-size-word"]["weight"] == 1.0
             and l["plays"]["COPY/add-size-word"]["confidence"] == "none")

        a = journal.record("COPY", "k3", "retitle", "r", "u", metric="ctr",
                           window_days=30, play="COPY/add-size-word", baseline=base)
        journal.record_outcome(a["id"], "win")
        l = rebuild_lessons()
        p = l["plays"]["COPY/add-size-word"]
        want("at MIN_N a winning play earns weight above 1.0", p["weight"] > 1.0)
        want("confidence is labelled low, never high", p["confidence"] == "low")

        for i in range(3):
            a = journal.record("PROMO", f"z{i}", "bid up", "r", "u", metric="impressions",
                               window_days=21, play="PROMO/bid-up", baseline=base)
            journal.record_outcome(a["id"], "loss")
        l = rebuild_lessons()
        want("a losing play earns weight below 1.0", l["plays"]["PROMO/bid-up"]["weight"] < 1.0)
        want("weights stay inside their bounds",
             all(WEIGHT_FLOOR <= q["weight"] <= WEIGHT_CEIL for q in l["plays"].values()))

        # An unmeasurable outcome must not be booked as a loss.
        a = journal.record("MEDIA", "k9", "attach", "r", "u", metric="views",
                           window_days=21, play="MEDIA/attach-video", baseline=None)
        v, note, _ = measure(a)
        want("no baseline yields unmeasurable, not loss", v == "unmeasurable")

        for k in ("WAVEBREAK_JOURNAL", "WAVEBREAK_FAKE_TODAY"):
            os.environ.pop(k, None)
    return ok


def main():
    ap = argparse.ArgumentParser(description="Measure matured actions, update lessons")
    ap.add_argument("--dry-run", action="store_true", help="conclude but write nothing")
    ap.add_argument("--show", action="store_true", help="print current lessons and exit")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return 0 if selftest() else 1
    if a.show:
        show()
        return 0
    return run(commit=not a.dry_run)


if __name__ == "__main__":
    sys.exit(main())
