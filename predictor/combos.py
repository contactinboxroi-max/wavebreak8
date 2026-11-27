"""Try simple rules built from a version's scores on finished rounds (ties count half, all same-account 2x pairs).

    python combos.py --ver=v0 r1 r2
"""
import json
import sys
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "footage" / "predictor"
ver = next(a.split("=")[1] for a in sys.argv if a.startswith("--ver="))
rounds = [a for a in sys.argv[1:] if not a.startswith("--")]
key = json.loads((ROOT / "key.json").read_text(encoding="utf-8"))
P, G = {}, []
for r in rounds:
    P.update(json.loads((ROOT / "predictions" / r / f"{ver}.json").read_text(encoding="utf-8")))
    G += json.loads((ROOT / "rounds" / f"{r}.json").read_text(encoding="utf-8"))["groups"]
L = {c: json.loads((ROOT / "blind" / c / "info.json").read_text(encoding="utf-8"))["length_s"] for g in G for c in g}

RULES = {
    "holistic times_normal": lambda c: P[c].get("times_normal", 0),
    "send only": lambda c: P[c].get("send", 0),
    "send, then length": lambda c: P[c].get("send", 0) + L[c] / 10000,
    "send + hold": lambda c: P[c].get("send", 0) + P[c].get("hold", 0),
    "send x2 + hold": lambda c: 2 * P[c].get("send", 0) + P[c].get("hold", 0),
    "length only": lambda c: L[c],
    "send, then holistic": lambda c: P[c].get("send", 0) + P[c].get("times_normal", 0) / 1000,
    "judge's rank (1 best)": lambda c: -P[c].get("rank", 0),
}
if ver != "v0":
    RULES.pop("holistic times_normal", None)
    RULES.pop("send, then holistic", None)
for name, f in RULES.items():
    good = n = 0
    for g in G:
        for a, b in combinations(g, 2):
            ra, rb = key[a]["ratio"], key[b]["ratio"]
            if max(ra, rb) < 2 * min(ra, rb):
                continue
            x, y = f(a), f(b)
            good += 0.5 if x == y else (1.0 if (x - y) * (ra - rb) > 0 else 0.0)
            n += 1
    print(f"  {name:24} {good / n:.0%} of {n} pairs")
