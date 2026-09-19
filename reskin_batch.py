#!/usr/bin/env python3
"""reskin_batch.py - run a whole day's re-skin batch end to end, unattended.

WHY: the owner asked for the re-skin to "just run" rather than pausing after every listing. The
scoped MEDIA grant already removes the per-listing confirm, but SOMETHING still has to compose the
frames, check them, and issue the writes. That is this script.

WHAT IT DOES, PER LISTING, IN ORDER:
  1. runs the listing's compose script, which regenerates its frames from brand.py
  2. verifies the frames: every colour is a brand role, and every band is readable
  3. confirms the frame COUNT matches the live gallery's composed positions
  4. writes, through reskin_apply, which declares its autonomy context and records a reversal

IT REFUSES RATHER THAN GUESSES, and the refusals are the interesting part:

  * PRO-DIVE AND DIVE-NAV ARE EXCLUDED ON PURPOSE. pro-dive's 8 variations carry two different
    galleries (Mask tier 6, Complete tier 8) switched by Package Option, so a re-skin has to
    write different frames to different tiers. dive-nav's position 0 is FROZEN until 2026-10-16
    as the live hero test, and its live gallery carries three composed frames against a script
    that writes two, so the frame set is not fully accounted for. Both need a human pass.

  * THE FRAME COUNT IS CHECKED, NOT ASSUMED. A compose script that writes fewer frames than the
    gallery has composed positions would leave an OLD BANNER in the listing, and a script that
    writes more would overwrite a raw supplier photo that is not ours to replace. So the count
    is compared against the live gallery's LEADING 1600x1600 PNGs and a mismatch refuses.

  * A FAILED LISTING DOES NOT STOP THE BATCH. Each is wrapped, and the batch reports at the end.
    One bad listing should not silently cancel the other two.

SAFE BY DEFAULT:
    python reskin_batch.py                 # dry run: what is due, what each would do
    python reskin_batch.py --commit        # do it
    python reskin_batch.py --commit --max 2
    python reskin_batch.py --unattended    # sets WAVEBREAK_UNATTENDED so the gate is armed

NO em dashes anywhere (project rule).
"""
import argparse
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
IMG = HERE / "kit images"

# listing key -> (compose script, frame PREFIX for the palette checker, [frames in GALLERY ORDER])
#
# THE ORDER IS NOT ALPHABETICAL AND THAT MATTERS. reskin_apply replaces positions 0..n-1 in the
# order given, so handing it [value, hero] would put the value card in the search thumbnail.
# Every entry here is read off the compose script's own save() calls, in the order the script
# writes them, which is the order they were first published in.
#
# THE PREFIX IS NOT DERIVED FROM THE KEY. Deriving it gave `adventure` for adventure-drybag-kit,
# whose frames are actually `adv_drybag_*`, so the checker found no files and the batch reported a
# failure with an empty reason. A prefix that has to be right should be written down, not guessed.
BATCH = {
    # --- the six that were ready from the start ---
    "adventure-drybag-kit": ("compose_adventure_drybag_images.py", "adv_drybag",
                             ["adv_drybag_hero.png", "adv_drybag_value.png"]),
    "kids-snorkel-set": ("compose_kids_images.py", "kids",
                         ["kids_hero.png", "kids_value.png"]),
    "family-bundle": ("compose_family_images.py", "family",
                      ["family_hero.png", "family_value.png"]),
    "cruise-kit": ("compose_cruise_images.py", "cruise",
                   ["cruise_hero.png", "cruise_value.png"]),
    "pool-swim-kit": ("compose_pool_swim_images.py", "pool_swim",
                      ["pool_swim_hero.png", "pool_swim_value.png"]),
    "swim-buoy-kit": ("compose_swim_buoy_images.py", "swim_buoy",
                      ["swim_buoy_hero.png", "swim_buoy_value.png"]),
    # --- unblocked 2026-09-19 when the raw supplier frames arrived ---
    # Every one of these had its frame COUNT and ORDER checked against the live gallery by
    # _plan_frames.py, which RUNS each compose script and diffs the directory. That is the only
    # reliable way to know what a script writes: fishing-tool-kit saves six frames but only two
    # through literal save() calls, so reading the source reported it as writing two.
    "snorkel-care-kit": ("compose_care_images.py", "care",
                         ["care_hero.png"]),
    "beach-dry-set-v4": ("compose_beach_v4_images.py", "beach4",
                         ["beach4_hero.png", "beach4_workflow.png", "beach4_sizes.png"]),
    "fishing-tool-kit": ("compose_fishing_tool_images.py", "fishing_tool",
                         ["fishing_tool_hero.png", "fishing_tool_value.png",
                          "fishing_tool_c1_pliers.png", "fishing_tool_c2_gripper.png",
                          "fishing_tool_c3_scissors.png", "fishing_tool_c4_zinger.png"]),
    "kayak-deck-bag-kit": ("compose_kayak_deck_bag_images.py", "kayak_deck_bag",
                           ["kayak_deck_bag_hero.png", "kayak_deck_bag_value.png"]),
    "scuba-mesh-gear-bag-kit": ("compose_scuba_gear_bag_images.py", "scuba_gear_bag",
                                ["scuba_gear_bag_hero.png", "scuba_gear_bag_value.png"]),
    "ski-snowboard-travel-kit": ("compose_ski_travel_images.py", "ski_travel",
                                 ["ski_travel_hero.png", "ski_travel_value.png"]),
    "surf-changing-mat-kit": ("compose_surf_changing_mat_images.py", "surf_changing_mat",
                              ["surf_changing_mat_hero.png", "surf_changing_mat_value.png"]),
    # --- dive-light: EIGHT frames from TWO scripts, and the order is NOT a plain concatenation.
    # Read off dive_light_gallery_apply.py, which is what published them on 2026-08-20.
    # Positions 1 and 7 reuse the two older panels rather than a dl_g* frame, because the
    # widening kept them. Getting this order wrong would put the banner panel back in the
    # SEARCH THUMBNAIL slot, which is the exact regression that widening was meant to fix.
    "dive-light-kit": ("compose_dive_light_frames.py", "dive_light",
                       ["dl_g1_torch_underwater.png",    # 0  lead, real torch underwater
                        "dive_light_hero.png",           # 1  the banner panel, kept
                        "dl_g2_contents.png",            # 2  what is in the box
                        "dl_g3_spec.png",                # 3  honest spec
                        "dl_g6_torch_white.png",         # 4  torch on white
                        "dl_g4_strobe.png",              # 5  strobe clean
                        "dl_g5_strobe_lit.png",          # 6  strobe lit
                        "dive_light_value.png"]),        # 7  the value panel, kept
}

# Excluded with the reason, so a future run does not quietly add them back.
NEEDS_A_HUMAN = {
    "pro-dive-kit": "NO group gallery, and its 8 variations carry TWO DIFFERENT galleries: "
                    "v01-v04 (Mask + Mount tier) share 6 urls, v05-v08 (Complete tier) share 8, "
                    "and the LIVE listing's 14 is the union with the Complete tier first. So "
                    "Package Option selects the gallery, and a re-skin has to write the KIT "
                    "frames to one tier and the MASK frames to the other rather than one "
                    "gallery to everything. It is the store's most important listing, so it "
                    "gets its own pass.",
    "dive-nav-kit": "position 0 is FROZEN until 2026-10-16 as the live hero test, and its "
                    "gallery has THREE composed positions against a 2-frame script. The third "
                    "is dive_nav_hero_clean.png from compose_dive_nav_hero_clean.py, which is "
                    "the test asset itself. Re-skinning it would destroy the measurement.",
}


def composed_positions(live):
    """How many LEADING gallery entries are our composed frames.

    Composed frames are 1600x1600 PNGs; raw supplier photos are JPGs or other sizes. Counting
    the leading run is what makes this checkable rather than assumed.
    """
    n = 0
    for u in live:
        if "MTYwMFgxNjAw" in u and ".PNG" in u:
            n += 1
        else:
            break
    return n


def run_one(key, script, prefix, frames, commit, live_positions):
    """Compose, verify, then write one listing. Returns (ok, note)."""
    print(f"\n=== {key} ===")
    if len(frames) != live_positions:
        return False, (f"{len(frames)} frame(s) in the map but the live gallery has "
                       f"{live_positions} composed position(s). A mismatch would either leave "
                       f"an OLD banner in the listing or overwrite a raw supplier photo. "
                       f"Refusing rather than guessing which.")

    t0 = time.time()
    r = subprocess.run([sys.executable, script], capture_output=True, text=True,
                       cwd=str(HERE), timeout=300)
    if r.returncode != 0:
        return False, f"compose failed: {(r.stderr or '').strip().splitlines()[-1][:90]}"
    print(f"  composed in {time.time() - t0:.0f}s")

    missing = [f for f in frames if not (IMG / f).exists()]
    if missing:
        return False, f"compose did not write {missing}"

    # Palette + contrast check, reusing the same verifier the manual runs use. Its failure text
    # goes to STDOUT sometimes and STDERR other times, so both are searched: reading only one
    # produced an empty reason here once already.
    r = subprocess.run([sys.executable, "_check_reskin_frames.py", prefix],
                       capture_output=True, text=True, cwd=str(HERE), timeout=300)
    if r.returncode != 0:
        blob = (r.stdout or "") + (r.stderr or "")
        bad = [ln.strip() for ln in blob.splitlines() if "!!" in ln or "FAIL" in ln]
        if not bad:
            bad = [ln.strip() for ln in blob.splitlines() if ln.strip()][-2:]
        return False, f"frame check failed: {'; '.join(bad)[:150]}"

    paths = [str(IMG / f) for f in frames]
    cmd = [sys.executable, "reskin_apply.py", key, "--images", *paths]
    if commit:
        cmd.append("--commit")
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=str(HERE), timeout=600)
    out = r.stdout or ""
    if r.returncode != 0:
        last = (out or r.stderr or "").strip().splitlines()[-1:] or ["(no output)"]
        return False, f"write failed: {last[0][:110]}"
    if commit:
        got = [ln for ln in out.splitlines() if "of ours are on the LISTING" in ln]
        return True, (got[0].strip() if got else "written")
    return True, "dry run clean"


def main():
    ap = argparse.ArgumentParser(description="Run a day's re-skin batch")
    ap.add_argument("--commit", action="store_true")
    ap.add_argument("--max", type=int, default=0, help="cap listings this run")
    ap.add_argument("--unattended", action="store_true",
                    help="set WAVEBREAK_UNATTENDED so the write gate is armed")
    a = ap.parse_args()

    if a.unattended:
        import write_gate
        write_gate.arm()
        print("write gate ARMED (unattended). A write with no declared context will be refused "
              "rather than allowed.\n")

    import reskin_apply as R
    import list as L

    # The schedule decides WHICH listings, so there is one source of truth rather than two.
    batches, done = R.plan()
    due = batches[0][1] if batches else []
    print(f"SCHEDULE says {due}")

    # CAP THE RUN TO WHAT IS ACTUALLY LEFT TODAY, not to the batch's own size.
    # Raising the store-wide cap to 6 on 2026-09-19 exposed this: the plan immediately offered
    # six listings for a day that had already spent three slots, so a batch would have run three
    # Writes and then had the rest refused mid-run by the gate. Refusing is safe but it is a
    # confusing way to discover a limit, and it wastes the EPS uploads that come before the PUT.
    # Planning against the remaining budget is the honest fix.
    import journal
    PROACTIVE = ("PRICING", "PROMO", "COPY", "LISTING", "MEDIA")
    spent = sum(journal.spent_today(c) for c in PROACTIVE)
    remaining = max(0, R.RESKIN_PLAN["rate_per_day"] - spent)
    print(f"budget: {spent}/{R.RESKIN_PLAN['rate_per_day']} used today, {remaining} slot(s) left")
    if remaining == 0:
        print("\nno slots left today. The scheduler will pick this up tomorrow.")
        return
    if len(due) > remaining:
        print(f"  holding {len(due) - remaining} of them for tomorrow (budget)")
        due = due[:remaining]

    todo = [k for k in due if k in BATCH]
    for k in due:
        if k in NEEDS_A_HUMAN:
            print(f"  SKIP {k}: {NEEDS_A_HUMAN[k]}")
    if a.max:
        todo = todo[:a.max]
    if not todo:
        print("\nnothing this batch can do. See the SKIP lines above.")
        return

    token = L.mint_access_token()
    print(f"\n{len(todo)} listing(s) in this batch\n")

    results = []
    for key in todo:
        script, prefix, frames = BATCH[key]
        group_key, skus, item_id = R.target(key)
        try:
            grp, items, live, mirrors, swatches = R.live_gallery(group_key, skus, token)
        except SystemExit as e:
            results.append((key, False, str(e)[:110]))
            print(f"\n=== {key} ===\n  REFUSED by the runner: {str(e)[:110]}")
            continue
        ok, note = run_one(key, script, prefix, frames, a.commit, composed_positions(live))
        results.append((key, ok, note))
        print(f"  {'OK  ' if ok else 'FAIL'} {note}")

    print("\n" + "=" * 60)
    for key, ok, note in results:
        print(f"  {'OK  ' if ok else 'FAIL'}  {key:24} {note[:80]}")
    failed = [k for k, ok, _ in results if not ok]
    print(f"\n{len(results) - len(failed)} ok, {len(failed)} failed")
    if not a.commit:
        print("\nDRY RUN. Add --commit to write.")


if __name__ == "__main__":
    main()
