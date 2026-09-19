#!/usr/bin/env python3
"""_plan_frames.py - does each compose script write the SAME number of frames the live gallery
has composed positions?

WHY THIS IS THE QUESTION THAT MATTERS. reskin_apply REPLACES positions 0..n-1 and keeps the rest.
So if a script writes 2 frames and the gallery has 3 composed positions, the OLD third frame stays
in the listing and a buyer sees one old banner among new ones. If it writes 4 and the gallery has
2 composed positions, it OVERWRITES a raw supplier photo that is not ours to replace.

Both are silent. Neither raises. So the count is compared here, per listing, BEFORE anything is
scheduled.

HOW IT FINDS THE FRAMES: it RUNS the compose script and diffs the directory. The first version
parsed the script for `save(OUT_DIR / ...)` calls, which reported fishing-tool-kit as writing 2
frames when it writes 6, because four of them are saved through a loop over a list. Running it is
the only way to know what a script actually writes, which is the same reason
_render_all_compose.py exists.

It touches no live listing. It DOES re-render local frames, which is harmless and idempotent.

    python _plan_frames.py
    python _plan_frames.py --no-run     # skip composing, use what is already on disk
"""
import subprocess
import sys
from pathlib import Path

import list as L
import reskin_apply as R

HERE = Path(__file__).parent
IMG = HERE / "kit images"

# listing key -> the compose script that builds its frames
SCRIPT = {
    "snorkel-care-kit": "compose_care_images.py",
    "beach-dry-set-v4": "compose_beach_v4_images.py",
    "dive-light-kit": "compose_dive_light_images.py",
    "fishing-tool-kit": "compose_fishing_tool_images.py",
    "kayak-deck-bag-kit": "compose_kayak_deck_bag_images.py",
    "scuba-mesh-gear-bag-kit": "compose_scuba_gear_bag_images.py",
    "ski-snowboard-travel-kit": "compose_ski_travel_images.py",
    "surf-changing-mat-kit": "compose_surf_changing_mat_images.py",
    "cruise-kit": "compose_cruise_images.py",
    "pool-swim-kit": "compose_pool_swim_images.py",
    "swim-buoy-kit": "compose_swim_buoy_images.py",
    "dive-nav-kit": "compose_dive_nav_images.py",
    "kids-snorkel-set": "compose_kids_images.py",
    "family-bundle": "compose_family_images.py",
    "adventure-drybag-kit": "compose_adventure_drybag_images.py",
    "pro-dive-kit": "compose_kit_images.py",
}

# THE ORDER reskin_apply WRITES IN. Position 0 is the search thumbnail, so this is not cosmetic:
# handing it [value, hero] would put the benefit card where the product should be. The order is
# read off each script's own save sequence, and for these the hero is written first.
ORDER = {
    "beach-dry-set-v4": ["beach4_hero.png", "beach4_workflow.png", "beach4_sizes.png"],
}


def frames_written(script):
    """Run the script and return the GALLERY PNGs it (re)wrote.

    UNDERSCORE-PREFIXED FILES ARE EXCLUDED, and that is the difference between a correct plan and
    a destructive one. `kit images/_*` is the scratch convention (gitignored, see .gitignore), and
    several scripts write intermediates there: compose_beach_v4 writes `_b4v_sizes.png` and
    compose_fishing_tool writes four `_fishv_*.png` crops. Counting those made both listings look
    like they would overwrite raw supplier photos, when in fact both match exactly.
    """
    before = {f.name: f.stat().st_mtime for f in IMG.glob("*.png")}
    r = subprocess.run([sys.executable, script], capture_output=True, text=True,
                       cwd=str(HERE), timeout=300)
    if r.returncode != 0:
        return None, (r.stderr or "").strip().splitlines()[-1][:70]
    after = {f.name: f.stat().st_mtime for f in IMG.glob("*.png")}
    return [n for n, m in after.items() if before.get(n) != m and not n.startswith("_")], None


def composed_positions(live):
    """Leading 1600x1600 PNG entries: our composed frames. Everything after is raw."""
    n = 0
    for u in live:
        if "MTYwMFgxNjAw" in u and ".PNG" in u:
            n += 1
        else:
            break
    return n


def main():
    run = "--no-run" not in sys.argv
    token = L.mint_access_token()
    print(f"{'listing':26} {'writes':>7} {'live':>5}  verdict")
    print("-" * 86)
    match, mismatch = [], []
    for key, script in SCRIPT.items():
        frames, err = (frames_written(script) if run else ([], None))
        if frames is None:
            print(f"{key:26} {'ERR':>7} {'':>5}  {script}: {err}")
            continue
        try:
            g, s, i = R.target(key)
            grp, items, live, mir, sw = R.live_gallery(g, s, token)
        except SystemExit as e:
            print(f"{key:26} {len(frames):>7} {'REF':>5}  {str(e)[:42]}")
            continue
        n_live = composed_positions(live)
        if len(frames) == n_live:
            verdict = "MATCH"
            match.append((key, frames))
        elif len(frames) < n_live:
            verdict = f"SHORT: {n_live - len(frames)} old frame(s) would SURVIVE"
            mismatch.append((key, frames, verdict))
        else:
            verdict = f"LONG: would overwrite {len(frames) - n_live} raw photo(s)"
            mismatch.append((key, frames, verdict))
        print(f"{key:26} {len(frames):>7} {n_live:>5}  {verdict}")
        if frames:
            print(f"{'':26}   {', '.join(frames)}")

    print(f"\n{len(match)} match, {len(mismatch)} need attention")
    for k, f, v in mismatch:
        print(f"  {k}: {v}")
        print(f"     writes: {', '.join(f)}")
    print("\nA MATCH means the batch can run it as-is. A SHORT needs either the extra frames adding")
    print("to reskin_batch.BATCH or a decision to LEAVE those positions alone, which is the right")
    print("answer when the extra frames are not ours to replace.")


if __name__ == "__main__":
    main()
