#!/usr/bin/env python3
"""compose_dive_light_frames.py - build ALL EIGHT of dive-light's gallery frames.

WHY THIS WRAPPER EXISTS. Every other listing's frames come from ONE compose script, so
reskin_batch can run that script and diff the directory to see what was written. dive-light is the
exception: its eight frames come from TWO scripts, and neither produces the full set.

    compose_dive_light_gallery.py    six frames, dl_g1 .. dl_g6
    compose_dive_light_images.py     two frames, dive_light_hero and dive_light_value

SO WITHOUT THIS, dive-light could not be a batch entry at all: the batch would run one script and
find half the frames missing, or worse, run the wrong one and re-skin half the gallery.

IT DOES NOT DECIDE THE ORDER. The published order INTERLEAVES the two sets, and it lives in
reskin_batch.BATCH where it can be read next to the reasoning. This script only makes the files.

    python compose_dive_light_frames.py
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent

# Order matters only in that both must run. The GALLERY order is set by reskin_batch.BATCH.
SCRIPTS = ["compose_dive_light_gallery.py", "compose_dive_light_images.py"]


def main():
    for name in SCRIPTS:
        p = HERE / name
        if not p.exists():
            sys.exit(f"missing {name}")
        r = subprocess.run([sys.executable, name], cwd=str(HERE), timeout=300)
        if r.returncode != 0:
            sys.exit(f"{name} failed with exit {r.returncode}")
    print("composed 8 dive-light frame(s) from 2 scripts")


if __name__ == "__main__":
    main()
