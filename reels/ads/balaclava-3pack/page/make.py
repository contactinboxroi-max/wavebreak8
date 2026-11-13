"""Pictures for the mask page (cloudflare/pages/public/masks/), on Higgsfield's marketing-studio/image, the
editor that made the film's stills. Owner, 2026-11-12: "I think we should generate new images", then "yes" to the
first four for about $0.60.

Each picture is one paid request from the owner's prepaid balance. CAP is the owner's yes: the script adds up what
this folder's spend.json already holds and stops before a picture that would pass it. Raise CAP only on a new yes.
The key is read from the environment or .env, never printed.

    python reels/ads/balaclava-3pack/page/make.py price          free: the price of each picture
    python reels/ads/balaclava-3pack/page/make.py crew a         one paid picture, saved as crew_a.png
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
CAP = 0.88        # "about $0.60" for four pictures (2026-11-12, $0.529 spent), plus up to $0.35 for two tries at the
                  # without-and-with picture (owner "Yes, make it", 2026-11-13)
SPEND = HERE / "spend.json"
P = json.loads((HERE / "prompts.json").read_text(encoding="utf-8"))
SHOTS = [k for k, v in P.items() if isinstance(v, dict)]


def args(shot):
    s = P[shot]
    return {"prompt": s["open"] + "\n\n" + s["scene"] + "\n\n" + P["RULE"] + "\n\n" + P["STYLE"],
            "image_urls": [P[r] for r in s["refs"]],
            "quality": "high", "resolution": "1k", "aspect_ratio": "3:4", "enhance_prompt": False}


def spent():
    return json.loads(SPEND.read_text(encoding="utf-8")) if SPEND.exists() else []


def main():
    if sys.argv[1] == "price":
        for shot in SHOTS:
            print(shot, hv.estimate(MODEL, args(shot), "3:4"))
        print("spent so far:", round(sum(r["usd"] for r in spent()), 3), "of", CAP)
        return
    shot, take = sys.argv[1], sys.argv[2]
    usd = hv.estimate(MODEL, args(shot), "3:4")
    rows = spent()
    total = sum(r["usd"] for r in rows)
    if usd is None or total + usd > CAP + 1e-9:
        sys.exit(f"stopped before paying: price {usd}, spent {total:.3f}, cap {CAP}")
    out = HERE / f"{shot}_{take}.png"
    hv.run(MODEL, args(shot), str(out), max_usd=usd + 0.001, aspect="3:4")
    rows.append({"file": out.name, "usd": usd})
    SPEND.write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")
    print("saved", out.name, "for", usd, "| spent so far:", round(total + usd, 3), "of", CAP)


if __name__ == "__main__":
    main()
