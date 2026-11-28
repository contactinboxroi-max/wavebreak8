"""The learning set: every settled Reel (posted 7 to 120 days before the read) that Meta gives a video for, from
every creator read, not just the 4 per creator the blind rounds used. Each gets a code; already extracted Reels keep
theirs. Writes rounds/learn.json and adds to key.json with round "learn" and the creator's split:
test = the creators of rounds r3 and final (held out), train = everyone else.

    python learnset.py
"""
import json
import random
import statistics as st
import string
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rounds import settled, MIN_SETTLED  # noqa: E402

ROOT = Path(__file__).resolve().parents[1] / "footage" / "predictor"
nums = json.loads((ROOT / "numbers.json").read_text(encoding="utf-8"))
key = json.loads((ROOT / "key.json").read_text(encoding="utf-8"))
by_media = {v["media_id"]: c for c, v in key.items() if v.get("media_id")}
test_creators = {v["handle"] for v in key.values() if v["round"] in ("r3", "final")}
rng = random.Random(1128)
CAP = 16                                   # Reels per creator, so a few big accounts do not dominate
learn = {"round": "learn", "reels": []}
n_new = 0
for h, d in sorted(nums.items()):
    if "error" in d:
        continue
    reels = settled(d)
    if len(reels) < MIN_SETTLED:
        continue
    normal = st.median(m["view_count"] for m in reels)
    if normal <= 0:
        continue
    split = "test" if h in test_creators else "train"
    have = [m for m in reels if m.get("media_url")]
    rng.shuffle(have)
    have.sort(key=lambda m: m["id"] not in by_media)          # Reels already extracted first
    for m in have[:CAP]:
        code = by_media.get(m["id"])
        if not code:
            code = "".join(rng.choice(string.ascii_lowercase + string.digits) for _ in range(7))
            key[code] = {"round": "learn", "handle": h, "followers": d.get("followers"), "media_id": m["id"],
                         "permalink": m.get("permalink"), "views": m["view_count"], "normal": normal,
                         "ratio": round(m["view_count"] / normal, 3), "posted": m["timestamp"]}
            n_new += 1
        key[code]["split"] = split
        learn["reels"].append({"code": code, "media_id": m["id"], "media_url": m["media_url"],
                               "caption": m.get("caption") or "", "handle_hidden": True})
(ROOT / "rounds" / "learn.json").write_text(json.dumps(learn, indent=1, ensure_ascii=False), encoding="utf-8")
(ROOT / "key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
tr = sum(1 for r in learn["reels"] if key[r["code"]]["split"] == "train")
print(f"{len(learn['reels'])} Reels with video ({n_new} new to extract); train {tr}, test {len(learn['reels']) - tr}; "
      f"test creators {len(test_creators)}")
