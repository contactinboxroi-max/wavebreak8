"""Merge one round's blind answers for one version into a single predictions file, then score it.

    python collect.py <round> <version> [--detail]     reads predictions/<round>/<version>/*.json
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import score  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[1] / "footage" / "predictor"

rnd, ver = sys.argv[1], sys.argv[2]
folder = ROOT / "predictions" / rnd / ver
preds = {}
for f in sorted(folder.glob("set*.json")):
    text = f.read_text(encoding="utf-8")
    text = text[text.find("{"): text.rfind("}") + 1]
    for r in json.loads(text)["reels"]:
        preds[r["code"]] = r
(folder.parent / f"{ver}.json").write_text(json.dumps(preds, indent=1), encoding="utf-8")
out, _ = score(rnd, preds)
print(f"{rnd} {ver}: {len(preds)} Reels answered")
for k, v in out.items():
    print(f"  {k:16} {v}")
if "--detail" in sys.argv:
    import subprocess
    subprocess.run([sys.executable, str(HERE / "score.py"), rnd, str(folder.parent / f"{ver}.json"), "--detail"])
