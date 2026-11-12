"""Moving clips for the 3 pack film, one paid request each, from the storyboard stills.

Each run prices the request first with Higgsfield's free estimate and stops if the total in spend.json would
pass APPROVED, the money the owner has said yes to for clips so far. Raise APPROVED only on the owner's yes, and
write whose words they were beside it. The key is read from the environment or .env, never printed.

    python reels/ads/balaclava-3pack/clips/make.py price                      free: every job's price
    python reels/ads/balaclava-3pack/clips/make.py shot1 kling30 t1           one paid clip: shot1_kling30_t1.mp4
"""
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).parent
REPO = HERE.parents[3]
SB = HERE.parent / "storyboard"
sys.path.insert(0, str(REPO))
os.chdir(REPO)
if not (os.environ.get("HIGGSFIELD_API_KEY") or os.environ.get("HF_KEY")):
    env = REPO / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            if line.startswith("HIGGSFIELD_API_KEY="):
                os.environ["HIGGSFIELD_API_KEY"] = line.split("=", 1)[1].strip().strip('"').strip("'")

import higgsfield_video as hv

APPROVED = 4.79          # owner "Yes, both tests" ($0.888), then "Yes, make them" ($2.14: the red light, the
                         # party, the reveal and the smile on Kling 4.0 at 720p), then "Yes, both" ($1.13: the
                         # reveal and the smile again), all 2026-11-11; then "actually, retake the reveal"
                         # ($0.63), 2026-11-12
SPEND = HERE / "spend.json"
P = json.loads((HERE / "prompts.json").read_text(encoding="utf-8"))
# tool -> (model id, the field that carries the last picture, fixed settings)
TOOLS = {
    "kling30": ("kling-video/v3.0/pro/image-to-video", "last_image_url", {"sound": "off"}),
    "kling40": ("kling-video/v4.0/image-to-video", "end_image_url", {"resolution": "720p"}),
}


def job(shot, tool):
    model, last_field, fixed = TOOLS[tool]
    s = P[shot]
    args = dict(fixed, prompt=s["prompt"] + " " + P["STYLE"], duration=s["seconds"])
    return model, last_field, args, SB / s["first"], (SB / s["last"]) if s.get("last") else None


def spent():
    return json.loads(SPEND.read_text(encoding="utf-8")) if SPEND.exists() else []


def main():
    if sys.argv[1] == "price":
        for shot in [k for k in P if k.startswith("shot") and "_v" not in k]:
            for tool in TOOLS:
                model, _, args, _, _ = job(shot, tool)
                print(shot, tool, args["duration"], "s", hv.estimate(model, dict(args, image_url="https://example.com/a.png")))
        print("spent so far:", round(sum(r["usd"] for r in spent()), 3), "of", APPROVED)
        return
    shot, tool, take = sys.argv[1:4]
    model, last_field, args, first, last = job(shot, tool)
    hv._key()
    import higgsfield_client as hf
    if last:
        args[last_field] = hf.upload_file(str(last))
    usd = hv.estimate(model, dict(args, image_url="https://example.com/a.png"))
    rows = spent()
    total = sum(r["usd"] for r in rows)
    if usd is None or total + usd > APPROVED + 1e-9:
        sys.exit(f"stopped before paying: price {usd}, spent {total:.3f}, approved {APPROVED}")
    out = HERE / f"{shot}_{tool}_{take}.mp4"
    hv.run(model, args, str(out), image=str(first), max_usd=usd + 0.001)
    rows.append({"file": out.name, "usd": round(usd, 4), "model": model, "seconds": args["duration"]})
    SPEND.write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")
    print(f"spent {total + usd:.3f} of {APPROVED}")


if __name__ == "__main__":
    main()
