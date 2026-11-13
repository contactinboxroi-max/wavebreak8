"""Lifestyle pictures for the necklace page's new look (cloudflare/pages/public/daughter/index.html, live since 2026-11-13), on Higgsfield's
marketing-studio/image. Owner, 2026-11-13: "new lifestyle pictures (AI-made) for each section".

Five scenes show people and moments only: no necklace and no readable card, so they cannot misdescribe what
ships. "wears" is the owner's test with the necklace in it, made from the listing's own pendant picture: check it
by eye against that picture before it goes on the page. Each picture is one paid request from the owner's prepaid
balance. CAP is the owner's yes: the script adds up what this folder's spend.json already holds and stops before a
picture that would pass it. Raise it only to the amount of a new yes. The key is read from the environment or .env,
never printed.

    python reels/ads/own-page/page/make.py price          free: the price of each picture
    python reels/ads/own-page/page/make.py reads a        one paid picture, saved as reads_a.png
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
CAP = 0.760       # owner, 2026-11-13: "yes images" ($0.731), the test wears_a ($0.161), then "Yes, make the other 4" ($0.599 more, $0.760 in all)
SPEND = HERE / "spend.json"
P = json.loads((HERE / "prompts.json").read_text(encoding="utf-8"))
SHOTS = [k for k, v in P.items() if isinstance(v, dict)]


def args(shot):
    s = P[shot]
    base = {"quality": "high", "resolution": "1k", "aspect_ratio": "3:4", "enhance_prompt": False}
    if s.get("refs"):   # a picture with the necklace in it: made from the listing's own pendant picture
        return {"prompt": s["open"] + "\n\n" + s["scene"] + "\n\n" + P["STYLE_PRODUCT"], "image_urls": [P[r] for r in s["refs"]], **base}
    return {"prompt": s["scene"] + "\n\n" + P["STYLE"], **base}


def spent():
    return json.loads(SPEND.read_text(encoding="utf-8")) if SPEND.exists() else []


def main():
    if sys.argv[1] == "price":
        total = 0
        for shot in SHOTS:
            usd = hv.estimate(MODEL, args(shot), "3:4")
            total += usd or 0
            print(shot, usd)
        print("all", len(SHOTS), "pictures:", round(total, 3), "| spent so far:", round(sum(r["usd"] for r in spent()), 3), "of cap", CAP)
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
