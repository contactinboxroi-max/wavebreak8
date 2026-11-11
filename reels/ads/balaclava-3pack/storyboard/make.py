"""Storyboard stills for the 3 pack film (owner "start storyboard", 2026-11-11), on Higgsfield's
marketing-studio/image, the editor the owner chose ("Marketing Studio Image looks way better").

Each picture is one paid request ($0.170 at high, 1k when read 2026-11-11). The cap is what was left of
the $2.00 storyboard cap that day, $1.56: the script adds up what the folder's spend.json already holds
and stops before a picture that would pass it. The key is read from the environment or .env, never printed.

    python reels/ads/balaclava-3pack/storyboard/make.py price            free: the price of each shot
    python reels/ads/balaclava-3pack/storyboard/make.py shot1 a          one paid picture, saved as shot1_a.png
"""
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO))
os.chdir(REPO)
if not (os.environ.get("HIGGSFIELD_API_KEY") or os.environ.get("HF_KEY")):
    env = REPO / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            if line.startswith("HIGGSFIELD_API_KEY="):
                os.environ["HIGGSFIELD_API_KEY"] = line.split("=", 1)[1].strip().strip('"').strip("'")

import higgsfield_video as hv

MODEL = "marketing-studio/image"
CAP = 1.61        # $1.56, then one more still on the owner's "Yes, both" (the reveal's new first picture)
SPEND = HERE / "spend.json"
P = json.loads((HERE / "prompts.json").read_text(encoding="utf-8"))


def args(shot):
    # A shot may carry its own opening (OPEN_<shot>) and its own reference pictures (REFS_<shot>): the reveal
    # has the mask off, and the smile recreates the reveal's own still.
    return {"prompt": P.get("OPEN_" + shot, P["OPEN"]) + "\n\n" + P[shot] + "\n\n" + P["STYLE"],
            "image_urls": P.get("REFS_" + shot, P["REFS"]),
            "quality": "high", "resolution": "1k", "aspect_ratio": "9:16", "enhance_prompt": False}


def spent():
    return json.loads(SPEND.read_text(encoding="utf-8")) if SPEND.exists() else []


def main():
    if sys.argv[1] == "price":
        for shot in [k for k in P if k.startswith("shot")]:
            print(shot, hv.estimate(MODEL, args(shot)))
        print("spent so far:", round(sum(r["usd"] for r in spent()), 3), "of", CAP)
        return
    shot, take = sys.argv[1], sys.argv[2]
    usd = hv.estimate(MODEL, args(shot))
    rows = spent()
    total = sum(r["usd"] for r in rows)
    if usd is None or total + usd > CAP + 1e-9:
        sys.exit(f"stopped before paying: price {usd}, spent {total:.3f}, cap {CAP}")
    out = HERE / f"{shot}_{take}.png"
    hv.run(MODEL, args(shot), str(out), max_usd=usd + 0.001)
    rows.append({"file": out.name, "usd": usd})
    SPEND.write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")
    print(f"spent {total + usd:.3f} of {CAP}")


if __name__ == "__main__":
    main()
