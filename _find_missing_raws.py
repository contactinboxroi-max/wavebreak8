#!/usr/bin/env python3
"""_find_missing_raws.py - which of the 25 missing raw frames exist in another folder?

The owner has a second copy of the kit images folder at
`C:\\Users\\Hugil\\OneDrive\\Desktop\\eBay dropshipping\\kit images`. This checks it against the
exact list of files the 7 blocked compose scripts want, and reports what is present.

It does NOT copy anything on its own. Copying files into a repo is a change, and the mapping
between the two folders should be seen before it happens.

    python _find_missing_raws.py
    python _find_missing_raws.py --copy
"""
import argparse
import shutil
from pathlib import Path

HERE = Path(__file__).parent
SRC = Path(r"C:\Users\Hugil\OneDrive\Desktop\eBay dropshipping\kit images")
DEST = HERE / "kit images"

# Exactly what each blocked compose script loads, read off the scripts themselves.
NEEDED = {
    "beach-dry-set-v4": ["_b4v_bag.jpg", "_b4v_bag_24.jpg", "_b4v_sizes.png", "_b4v_waist.jpg"],
    "dive-light-kit": ["_dive_primary_1.jpg", "_dive_primary_2.jpg", "_dive_strobe_1.jpg"],
    "fishing-tool-kit": ["_fish_pliers_1.jpg", "_fish_scissors_2.jpg", "_fish_zinger_0.jpg"],
    "kayak-deck-bag-kit": ["_kayak_deckbag_1.jpg", "_kayak_deckbag_2.jpg",
                           "_kayak_deckbag_main.jpg", "_kayak_pouch.jpg"],
    "scuba-mesh-gear-bag-kit": ["_scuba_bag_a.jpg", "_scuba_bag_c.jpg", "_scuba_antifog.jpg"],
    "ski-snowboard-travel-kit": ["_skibag_0.jpg", "_skibag_1.jpg", "_skibag_3.jpg",
                                 "_skistrap_0.jpg", "_skistrap_3.jpg"],
    "surf-changing-mat-kit": ["_surfmat_0.jpg", "_surfmat_1.jpg", "_surfmat_2.jpg"],
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--copy", action="store_true", help="actually copy the files across")
    a = ap.parse_args()

    if not SRC.exists():
        raise SystemExit(f"source folder not found: {SRC}")

    have = {p.name for p in SRC.iterdir() if p.is_file()}
    print(f"{SRC}")
    print(f"  {len(have)} file(s) there\n")

    total_need = total_have = 0
    to_copy = []
    for key, files in NEEDED.items():
        found = [f for f in files if f in have]
        missing = [f for f in files if f not in have]
        total_need += len(files)
        total_have += len(found)
        mark = "OK  " if not missing else ("PART" if found else "NONE")
        print(f"  {mark} {key:28} {len(found)}/{len(files)}"
              + (f"   still missing: {', '.join(missing)}" if missing else ""))
        to_copy += [(f, key) for f in found]

    print(f"\n{total_have} of {total_need} file(s) available\n")

    if not to_copy:
        print("nothing to copy.")
        return
    if not a.copy:
        print("DRY RUN. Add --copy to bring them into kit images/.")
        return

    copied = 0
    for name, key in to_copy:
        dest = DEST / name
        if dest.exists():
            print(f"  SKIP {name} (already here)")
            continue
        shutil.copy2(SRC / name, dest)
        copied += 1
    print(f"\ncopied {copied} file(s) into {DEST}")
    print("Now run: python _render_all_compose.py   to see which scripts come back to life.")


if __name__ == "__main__":
    main()
