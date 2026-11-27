"""Make a test round from the store's own posted Reels (@oldmanwinterco): every Reel over 24 hours old with its film
on disk, in random sets of 4. Ratio = views / the median of those Reels. Writes rounds/ours.json and adds to key.json.

    python ours.py
"""
import json
import random
import statistics as st
import string
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "footage" / "predictor"
REPO = ROOT.parent.parent
FILMS = REPO / "brand" / "reels" / "old-man-winter" / "films"
posts = json.loads((REPO / "product data" / "brand_posts.json").read_text(encoding="utf-8"))["old-man-winter"]
ts = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
newest = max(ts(p["read_at"]) for p in posts if p.get("read_at"))
reels = [p for p in posts if p.get("kind") != "still" and isinstance(p.get("views"), int)
         and newest - ts(p["at"]) >= timedelta(hours=24) and (FILMS / f"{p['film']}.mp4").exists()]
seen, uniq = set(), []
for p in reels:
    if p["film"] not in seen:
        seen.add(p["film"])
        uniq.append(p)
normal = st.median(p["views"] for p in uniq)
rng = random.Random(7)
rng.shuffle(uniq)
uniq = uniq[: len(uniq) // 4 * 4]
key = json.loads((ROOT / "key.json").read_text(encoding="utf-8"))
rnd = {"round": "ours", "groups": [], "reels": []}
caps = json.loads((FILMS / "captions.json").read_text(encoding="utf-8"))
for i in range(0, len(uniq), 4):
    codes = []
    for p in uniq[i:i + 4]:
        code = "".join(rng.choice(string.ascii_lowercase + string.digits) for _ in range(6))
        codes.append(code)
        rnd["reels"].append({"code": code, "media_id": p["film"], "local": str(FILMS / f"{p['film']}.mp4"),
                             "caption": caps.get(p["film"]) or ""})
        key[code] = {"round": "ours", "handle": "oldmanwinterco", "film": p["film"], "views": p["views"],
                     "normal": normal, "ratio": round(p["views"] / normal, 3), "posted": p["at"]}
    rnd["groups"].append(codes)
(ROOT / "rounds" / "ours.json").write_text(json.dumps(rnd, indent=1, ensure_ascii=False), encoding="utf-8")
(ROOT / "key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
print(len(rnd["groups"]), "sets,", len(rnd["reels"]), "films; normal", normal, "views")
