"""The learn-from-results predictor (rules: preregistered.md, "Learn-from-results"). Ridge regression from measured
features, caption, posting time, the creator's run and Jev's answers to log(views / the creator's normal).

    python learn_model.py            cross-validation on TRAIN creators only, and the weights
    python learn_model.py --test     the one test on the held-out creators (run once)
"""
import json
import math
import random
import statistics as st
import sys
from datetime import datetime
from itertools import combinations
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1] / "footage" / "predictor"
key = json.loads((ROOT / "key.json").read_text(encoding="utf-8"))
nums = json.loads((ROOT / "numbers.json").read_text(encoding="utf-8"))
jev = json.loads((ROOT / "jev.json").read_text(encoding="utf-8")) if (ROOT / "jev.json").exists() else {}
ts = lambda s: datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S")
MEDIA = {m["id"]: (h, m) for h, d in nums.items() if "error" not in d for m in d.get("media", [])}


def run_of(h, when):
    """The creator's previous 5 Reels against their normal, and hours since their previous post."""
    d = nums[h]
    reels = [m for m in d["media"] if m.get("media_product_type") == "REELS" and isinstance(m.get("view_count"), int)]
    normal = st.median(m["view_count"] for m in reels) or 1
    before = sorted((m for m in reels if ts(m["timestamp"]) < when), key=lambda m: m["timestamp"])[-5:]
    prev_any = sorted((m for m in d["media"] if ts(m["timestamp"]) < when), key=lambda m: m["timestamp"])
    gap = (when - ts(prev_any[-1]["timestamp"])).total_seconds() / 3600 if prev_any else 168
    run = st.median(math.log(max(m["view_count"], 1) / normal) for m in before) if before else 0.0
    return run, math.log1p(min(gap, 24 * 30))


def p(answer, yes):
    if not answer:
        return 0.5
    c, conf = answer
    return conf if c == yes else 1 - conf


def features(code):
    f = json.loads((ROOT / "feat" / f"{code}.json").read_text(encoding="utf-8"))
    h, m = MEDIA[key[code]["media_id"]]
    cap = m.get("caption") or ""
    when = ts(m["timestamp"])
    run, gap = run_of(h, when)
    j = jev.get(code, {})
    music = ("music" in f["sound_0_4"] or "song" in f["sound_0_4"])
    talk = any(w in f["sound_0_4"] for w in ("talking", "voiceover", "arguing"))
    return {
        "log_length": math.log(max(f["length_s"], 1)), "cuts_per_s": f["cuts_per_s"],
        "motion_first_s": f["motion_first_s"], "face_first": float(f["face_frac"] > 0), "face_size": f["face_frac"],
        "brightness": f["brightness"], "saturation": f["saturation"], "words_per_s": f["words_per_s"],
        "speaks_first_3s": float(f["words_first_3s"] > 0), "no_speech": float(f["words_30s"] == 0),
        "music_0_4": float(music), "talk_0_4": float(talk), "loud_first_3s": f["loud_first_3s"],
        "log_caption": math.log1p(len(cap)), "hashtags": cap.count("#"), "question": float("?" in cap),
        "emoji": sum(1 for ch in cap if ord(ch) > 0x2600), "posted_12_20utc": float(12 <= when.hour < 20),
        "weekend": float(when.weekday() >= 5), "creator_run": run, "log_gap_h": gap,
        "jev_send": p(j.get("send"), "yes"), "jev_anyone": p(j.get("broad"), "anyone"),
        "jev_payoff": p(j.get("payoff"), "yes"),
        "jev_funny": float((j.get("feeling") or [""])[0] == "funny"),
        "jev_useful": float((j.get("feeling") or [""])[0] == "useful"),
        "jev_moved": float((j.get("feeling") or [""])[0] == "moved"),
    }


def table(split):
    rows = []
    for c, v in key.items():
        if v.get("split") == split and (ROOT / "feat" / f"{c}.json").exists() and v["media_id"] in MEDIA:
            rows.append((c, v["handle"], features(c), math.log(max(v["ratio"], 1e-3))))
    return rows


def fit(rows, alpha):
    names = list(rows[0][2])
    X = np.array([[r[2][n] for n in names] for r in rows], float)
    y = np.array([r[3] for r in rows])
    mu, sd = X.mean(0), X.std(0) + 1e-9
    Z = (X - mu) / sd
    w = np.linalg.solve(Z.T @ Z + alpha * np.eye(len(names)), Z.T @ (y - y.mean()))
    return names, mu, sd, w


def predict(model, rows):
    names, mu, sd, w = model
    X = np.array([[r[2][n] for n in names] for r in rows], float)
    return dict(zip((r[0] for r in rows), ((X - mu) / sd) @ w))


def pairs_right(rows, pred, only=None):
    good = n = 0
    by = {}
    for r in rows:
        by.setdefault(r[1], []).append(r)
    for h, rs in by.items():
        for a, b in combinations(rs, 2):
            if only is not None and frozenset((a[0], b[0])) not in only:
                continue
            ya, yb = a[3], b[3]
            if abs(ya - yb) < math.log(2):
                continue
            pa, pb = pred[a[0]], pred[b[0]]
            good += 0.5 if pa == pb else (1.0 if (pa - pb) * (ya - yb) > 0 else 0.0)
            n += 1
    return good / n if n else float("nan"), n


def main():
    train = table("train")
    print(f"train: {len(train)} Reels from {len({r[1] for r in train})} creators")
    creators = sorted({r[1] for r in train})
    random.Random(5).shuffle(creators)
    folds = [set(creators[k::5]) for k in range(5)]
    best = None
    for alpha in (1, 10, 100, 1000, 10000):
        got = []
        for fold in folds:
            m = fit([r for r in train if r[1] not in fold], alpha)
            held = [r for r in train if r[1] in fold]
            acc, n = pairs_right(held, predict(m, held))
            got.append((acc, n))
        acc = sum(a * n for a, n in got) / sum(n for _, n in got)
        print(f"  penalty {alpha:6}: cross-validated {acc:.1%} of {sum(n for _, n in got)} pairs")
        if best is None or acc > best[0]:
            best = (acc, alpha)
    model = fit(train, best[1])
    names, mu, sd, w = model
    print(f"chosen penalty {best[1]}; weights (per standard deviation, + means more views):")
    for n, x in sorted(zip(names, w), key=lambda t: -abs(t[1])):
        print(f"  {n:16} {x:+.3f}")
    if "--test" not in sys.argv:
        return
    test = table("test")
    pred = predict(model, test)
    acc, n = pairs_right(test, pred)
    print(f"\nTEST, {len(test)} Reels from {len({r[1] for r in test})} held-out creators")
    print(f"  (a) all same-creator 2x pairs: {acc:.1%} of {n}")
    judged = set()
    for rnd in ("r3", "final"):
        for g in json.loads((ROOT / "rounds" / f"{rnd}.json").read_text(encoding="utf-8"))["groups"]:
            judged |= {frozenset(x) for x in combinations(g, 2)}
    acc_b, n_b = pairs_right(test, pred, only=judged)
    print(f"  (b) the Send judge's own pairs: {acc_b:.1%} of {n_b} (the judge: 65% of 80)")


if __name__ == "__main__":
    main()
