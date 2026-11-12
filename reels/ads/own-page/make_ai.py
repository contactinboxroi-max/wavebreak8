"""One AI picture for the necklace page's "blank card" still: a dad who cannot find the words.

No product in it, so nothing here can misdescribe what ships. It is an AI picture of a person, allowed in
ads since 2026-11-06 and always labelled. One paid request on Higgsfield; the cap is the owner's yes of
2026-11-12 ("Yes, rework them": one picture, about $0.17). A second picture needs a new yes: raise CAP only then.

    python reels/ads/own-page/make_ai.py price     free: what this exact request costs
    python reels/ads/own-page/make_ai.py make      one paid picture, saved as blank_card_src.png
"""
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
os.chdir(REPO)
if not (os.environ.get("HIGGSFIELD_API_KEY") or os.environ.get("HF_KEY")):
    for line in (REPO / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith("HIGGSFIELD_API_KEY="):
            os.environ["HIGGSFIELD_API_KEY"] = line.split("=", 1)[1].strip().strip('"').strip("'")

import higgsfield_video as hv

MODEL = "marketing-studio/image"
CAP = 0.18
SPEND = HERE / "spend.json"
PROMPT = (
    "A candid photo taken on a phone, not posed. A man in his late fifties sits alone at a wooden kitchen table in "
    "the evening. In front of him lies an open greeting card that is completely blank and white, nothing written "
    "on it. He holds a pen just above the card and has not started writing. He looks down at the card, stuck, his "
    "other hand resting against his forehead. Warm light from a lamp, a coffee mug beside him, an ordinary American "
    "home, the background soft and a little untidy. He wears a plain grey sweater. Natural skin, real textures, "
    "nothing glossy. No text, letters or logos anywhere in the picture. No jewelry and no necklace. The top fifth "
    "of the picture is plain wall, left empty.")
ARGS = {"prompt": PROMPT, "quality": "high", "resolution": "1k", "aspect_ratio": "3:4", "enhance_prompt": False}


def spent():
    return json.loads(SPEND.read_text(encoding="utf-8")) if SPEND.exists() else []


if __name__ == "__main__":
    usd = hv.estimate(MODEL, ARGS)
    total = sum(r["usd"] for r in spent())
    print(f"price of this picture: {usd}; spent so far in this folder: {total:.3f}; cap {CAP}")
    if sys.argv[1] == "make":
        if usd is None or total + usd > CAP + 1e-9:
            sys.exit("stopped before paying")
        out = HERE / "blank_card_src.png"
        hv.run(MODEL, ARGS, str(out), max_usd=usd + 0.001)
        SPEND.write_text(json.dumps(spent() + [{"file": out.name, "usd": usd}], indent=1) + "\n", encoding="utf-8")
