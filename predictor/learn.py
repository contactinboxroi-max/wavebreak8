"""After a round is scored: which single signal tracked the real numbers, judged the same way as the main measure
(same account, one Reel at least 2x the other). Signals: each judged score, and things measured from the file.

    python learn.py <round> [<round> ...] --ver v0
"""
import json
import math
import sys
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "footage" / "predictor"
args = [a for a in sys.argv[1:] if not a.startswith("--")]
ver = next((a.split("=")[1] for a in sys.argv if a.startswith("--ver=")), "v0")
key = json.loads((ROOT / "key.json").read_text(encoding="utf-8"))


def info(c):
    return json.loads((ROOT / "blind" / c / "info.json").read_text(encoding="utf-8"))


def feats(c, p):
    i = info(c)
    words = " ".join(w.split("s ", 1)[-1] for w in i["words_said"])
    first = [w for w in i["words_said"] if float(w.split("-")[0]) < 3]
    snd = " ".join(i["kind_of_sound"][:1]).lower()
    f = {k: p.get(k) for k in ("stop", "hold", "send", "replay", "speak", "times_normal")}
    f.update({
        "length_s": i["length_s"], "short_under_20s": int(i["length_s"] < 20),
        "words_per_s": len(words.split()) / max(1.0, min(i["length_s"], 60)),
        "speaks_in_first_3s": int(bool(first)),
        "no_speech": int(not i["words_said"]),
        "caption_len": len(i["caption"]),
        "music_first_4s": int("music" in snd or "song" in snd),
        "talking_first_4s": int("talking" in snd or "voiceover" in snd or "narrat" in snd),
    })
    return f


preds = {}
for r in args:
    preds.update(json.loads((ROOT / "predictions" / f"{ver}.json" if False else ROOT / "predictions" / r / f"{ver}.json").read_text(encoding="utf-8")))
groups = []
for r in args:
    groups += json.loads((ROOT / "rounds" / f"{r}.json").read_text(encoding="utf-8"))["groups"]
F = {c: feats(c, preds.get(c, {})) for g in groups for c in g}
names = list(next(iter(F.values())).keys())
res = {n: [0.0, 0] for n in names}
for g in groups:
    for a, b in combinations(g, 2):
        ra, rb = key[a]["ratio"], key[b]["ratio"]
        if max(ra, rb) < 2 * min(ra, rb):
            continue
        for n in names:
            x, y = F[a][n], F[b][n]
            if x is None or y is None or x == y:
                continue
            res[n][0] += 1.0 if (x - y) * (ra - rb) > 0 else 0.0
            res[n][1] += 1
print(f"{len(groups)} accounts; how often the Reel with the higher signal was the bigger one (2x pairs, ties left out)")
for n, (g, t) in sorted(res.items(), key=lambda kv: -(kv[1][0] / kv[1][1] if kv[1][1] else 0)):
    print(f"  {n:20} {g / t:.0%} of {t}" if t else f"  {n:20} no pairs")
