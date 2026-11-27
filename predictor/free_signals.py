"""Signals that need no film: the caption and the posting time, tested on every settled Reel of every creator read.
For each signal: how often, between two Reels of the same creator where one got 2x the other's views, the one with
the higher signal got more views (50% = no signal). Read-only.

    python free_signals.py
"""
import json
import re
import statistics as st
import sys
from datetime import datetime
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rounds import settled, MIN_SETTLED  # noqa: E402

ROOT = Path(__file__).resolve().parents[1] / "footage" / "predictor"
nums = json.loads((ROOT / "numbers.json").read_text(encoding="utf-8"))
SIG = {
    "caption length": lambda c, t: len(c),
    "hashtags": lambda c, t: c.count("#"),
    "question mark": lambda c, t: int("?" in c),
    "asks a comment": lambda c, t: int(bool(re.search(r"\bcomment\b", c, re.I))),
    "says follow": lambda c, t: int(bool(re.search(r"\bfollow\b", c, re.I))),
    "link in bio": lambda c, t: int("link in bio" in c.lower()),
    "emoji count": lambda c, t: sum(1 for ch in c if ord(ch) > 0x2600),
    "posted weekend": lambda c, t: int(t.weekday() >= 5),
    "posted 12 to 20 UTC": lambda c, t: int(12 <= t.hour < 20),
}
res = {k: [0.0, 0] for k in SIG}
n_reels = n_acc = 0
for d in nums.values():
    if "error" in d:
        continue
    reels = settled(d)
    if len(reels) < MIN_SETTLED:
        continue
    n_acc += 1
    n_reels += len(reels)
    rows = [(m["view_count"], m.get("caption") or "", datetime.strptime(m["timestamp"][:19], "%Y-%m-%dT%H:%M:%S")) for m in reels]
    for (v1, c1, t1), (v2, c2, t2) in combinations(rows, 2):
        if max(v1, v2) < 2 * max(1, min(v1, v2)):
            continue
        for k, f in SIG.items():
            a, b = f(c1, t1), f(c2, t2)
            if a == b:
                continue
            res[k][0] += 1.0 if (a - b) * (v1 - v2) > 0 else 0.0
            res[k][1] += 1
print(f"{n_acc} creators, {n_reels} settled Reels")
for k, (good, n) in res.items():
    print(f"  {k:22} higher one won {good / n:.0%} of {n} pairs" if n else f"  {k:22} no pairs")
