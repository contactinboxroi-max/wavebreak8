"""Split the creators found in the feed into test rounds, and pick each creator's Reels.

The measure: a Reel's views divided by its own account's normal (the median of that account's Reels posted 7 to 120
days before the read). So a big account and a small one are judged on the same scale, and what is left is the film.
Rounds already written are kept; new creators fill the next round. The final round is only made with --final, from
creators no earlier round has used.

    python rounds.py [--final]      reads feed*.txt and numbers.json; writes rounds/<name>.json (no counts)
                                    and adds to key.json (the counts; never shown to a predictor)
"""
import json
import random
import statistics as st
import string
import sys
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "footage" / "predictor"
PER_ACCOUNT, MIN_SETTLED = 4, 10
PLAN = [("r1", 15), ("r2", 15), ("r3", 15), ("r4", 15), ("final", 30)]


def ts(s):
    return datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S")


def settled(d):
    now = ts(d["read_at"])
    return [m for m in d.get("media", []) if m.get("media_product_type") == "REELS"
            and isinstance(m.get("view_count"), int) and timedelta(days=7) <= now - ts(m["timestamp"]) <= timedelta(days=120)]


def main():
    feed_codes = {}
    for f in sorted(ROOT.glob("feed*.txt")):
        for line in f.read_text(encoding="utf-8").splitlines():
            parts = line.split()
            if len(parts) >= 2 and parts[1] != "-" and "AD" not in parts[2:]:
                feed_codes.setdefault(parts[1], set()).add(parts[0])
    nums = json.loads((ROOT / "numbers.json").read_text(encoding="utf-8"))
    (ROOT / "rounds").mkdir(exist_ok=True)
    keyf = ROOT / "key.json"
    key = json.loads(keyf.read_text(encoding="utf-8")) if keyf.exists() else {}
    used = {v["handle"] for v in key.values()}
    rng = random.Random(20261127 + len(used))
    pool = []
    for h, d in sorted(nums.items()):
        if "error" in d or h in used or h not in feed_codes:
            continue
        reels = settled(d)
        if len(reels) < MIN_SETTLED:
            continue
        normal = st.median(m["view_count"] for m in reels)
        if normal <= 0:
            continue
        usable = [m for m in reels if m.get("media_url")]
        if len(usable) < PER_ACCOUNT:
            continue
        for m in reels:
            m["ratio"] = m["view_count"] / normal
        in_feed = [m for m in usable if any(c in (m.get("permalink") or "") for c in feed_codes[h])]
        rest = [m for m in usable if m not in in_feed]
        rng.shuffle(rest)
        pick = (in_feed + rest)[:PER_ACCOUNT]
        rng.shuffle(pick)
        pool.append((h, d, normal, pick, len(reels)))
    rng.shuffle(pool)
    for name, size in PLAN:
        if (ROOT / "rounds" / f"{name}.json").exists():
            continue
        if name == "final" and "--final" not in sys.argv:
            break
        if name != "final" and "--final" in sys.argv:
            continue
        if len(pool) < size and name != "final":
            print(f"{name} waits: {len(pool)} new usable creators, needs {size}")
            break
        part, pool = pool[:size], pool[size:]
        rnd = {"round": name, "groups": [], "reels": []}
        for h, d, normal, pick, n_settled in part:
            codes = []
            for m in pick:
                code = "".join(rng.choice(string.ascii_lowercase + string.digits) for _ in range(6))
                codes.append(code)
                rnd["reels"].append({"code": code, "media_id": m["id"], "media_url": m["media_url"],
                                     "caption": m.get("caption") or ""})
                key[code] = {"round": name, "handle": h, "followers": d.get("followers"), "media_id": m["id"],
                             "permalink": m.get("permalink"), "views": m["view_count"], "normal": normal,
                             "ratio": round(m["ratio"], 3), "posted": m["timestamp"], "settled_reels": n_settled,
                             "in_feed": any(c in (m.get("permalink") or "") for c in feed_codes[h])}
            rnd["groups"].append(codes)
        (ROOT / "rounds" / f"{name}.json").write_text(json.dumps(rnd, indent=1, ensure_ascii=False), encoding="utf-8")
        keyf.write_text(json.dumps(key, indent=1), encoding="utf-8")
        print(name, len(part), "accounts,", len(rnd["reels"]), "reels")
    print(len(pool), "usable creators left unassigned")


def bias():
    """Do the Reels Meta gives no video for (probably licensed music) do better or worse than the rest?"""
    nums = json.loads((ROOT / "numbers.json").read_text(encoding="utf-8"))
    w, wo = [], []
    for d in nums.values():
        if "error" in d:
            continue
        reels = settled(d)
        if len(reels) < MIN_SETTLED:
            continue
        normal = st.median(m["view_count"] for m in reels) or 1
        for m in reels:
            (w if m.get("media_url") else wo).append(m["view_count"] / normal)
    print(f"with video {len(w)}, median {st.median(w):.2f}x, 2x or more {sum(r >= 2 for r in w) / len(w):.0%}; "
          f"without {len(wo)}, median {st.median(wo):.2f}x, 2x or more {sum(r >= 2 for r in wo) / max(1, len(wo)):.0%}")


if __name__ == "__main__":
    bias() if "--bias" in sys.argv else main()
