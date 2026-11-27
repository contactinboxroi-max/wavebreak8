"""Score a round's blind predictions against the real numbers.

    python score.py <round> <predictions.json> [--detail]

Main measure: two Reels from the same account where one had at least twice the other's views; how often the
predictor ranked the bigger one higher (a coin flip gets 50%). Also: all same-account pairs, the top pick per account,
and the hit calls (2 times the account's normal or more).
"""
import json
import math
import statistics as st
import sys
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "footage" / "predictor"


def spearman(a, b):
    def rank(x):
        s = sorted(range(len(x)), key=lambda i: x[i])
        r = [0.0] * len(x)
        i = 0
        while i < len(s):
            j = i
            while j + 1 < len(s) and x[s[j + 1]] == x[s[i]]:
                j += 1
            for k in range(i, j + 1):
                r[s[k]] = (i + j) / 2
            i = j + 1
        return r
    return st.correlation(rank(a), rank(b)) if len(a) > 2 else float("nan")


def score(round_name, preds, field="times_normal"):
    key = json.loads((ROOT / "key.json").read_text(encoding="utf-8"))
    rnd = json.loads((ROOT / "rounds" / f"{round_name}.json").read_text(encoding="utf-8"))
    big = [0, 0]
    allp = [0, 0]
    top = [0, 0]
    xs, ys, hits = [], [], []
    for g in rnd["groups"]:
        rows = [(c, preds[c][field], key[c]["ratio"]) for c in g if c in preds and preds[c].get(field) is not None]
        if len(rows) < 2:
            continue
        for (c1, p1, a1), (c2, p2, a2) in combinations(rows, 2):
            if a1 == a2:
                continue
            good = 1.0 if (p1 - p2) * (a1 - a2) > 0 else 0.5 if p1 == p2 else 0.0
            allp[0] += good
            allp[1] += 1
            if max(a1, a2) >= 2 * min(a1, a2):
                big[0] += good
                big[1] += 1
        best_pred = max(rows, key=lambda r: r[1])
        top[0] += best_pred[2] == max(r[2] for r in rows)
        top[1] += 1
        for c, p, a in rows:
            xs.append(math.log(max(p, 1e-3)))
            ys.append(math.log(max(a, 1e-3)))
            hits.append((p >= 2, a >= 2))
    called = [a for p, a in hits if p]
    out = {
        "accounts": top[1], "reels": len(xs),
        "pick_bigger_2x": f"{big[0] / big[1]:.0%} of {big[1]} pairs" if big[1] else "no pairs",
        "pick_bigger_all": f"{allp[0] / allp[1]:.0%} of {allp[1]} pairs" if allp[1] else "no pairs",
        "top_pick_right": f"{top[0]} of {top[1]} accounts (chance about 1 in 4)",
        "rank_corr": round(spearman(xs, ys), 2),
        "hit_base_rate": f"{sum(a for _, a in hits)} of {len(hits)} Reels reached 2x normal",
        "hit_calls": f"{sum(called)} of {len(called)} called 2x or more were right" if called else "no 2x calls",
    }
    return out, (big[0] / big[1] if big[1] else None)


if __name__ == "__main__":
    preds = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    out, _ = score(sys.argv[1], preds)
    for k, v in out.items():
        print(f"{k:16} {v}")
    if "--detail" in sys.argv:
        key = json.loads((ROOT / "key.json").read_text(encoding="utf-8"))
        rnd = json.loads((ROOT / "rounds" / f"{sys.argv[1]}.json").read_text(encoding="utf-8"))
        for g in rnd["groups"]:
            print("--", key[g[0]]["handle"], "normal", key[g[0]]["normal"])
            for c in sorted(g, key=lambda c: -key[c]["ratio"]):
                p = preds.get(c, {})
                print(f"   {c} real {key[c]['ratio']:5.2f}x  said {p.get('times_normal', '?')}x  {p.get('why', '')[:110]}")
