#!/usr/bin/env python3
"""_sync_raw_frames.py - bring every raw/scratch frame over from the second kit-images folder.

WHY A FULL SYNC RATHER THAN A LIST: the first pass copied exactly the 25 filenames the blocked
scripts loaded at that moment, and two scripts then failed on files that were not in that list
(`_fish_grip_sw_E.jpg`, and a whole `_src_beach4/` subfolder). Chasing names one at a time is a
loop that never ends, because a compose script can reference a file I did not read.

So this copies everything that is MISSING and NOTHING that is already here:

  * files whose name starts with `_` (the scratch convention both folders already use)
  * the `_src_*` and `_colorslides` SUBFOLDERS, recursively

IT NEVER OVERWRITES. Anything already present is skipped, so the backups this repo made before
its own re-skins (`_backup_*`) cannot be clobbered by a copy from the other folder, which would
silently destroy the before-state those backups exist to preserve.

    python _sync_raw_frames.py            # dry run
    python _sync_raw_frames.py --copy
"""
import argparse
import shutil
from pathlib import Path

HERE = Path(__file__).parent
DEST = HERE / "kit images"
SRC = Path(r"C:\Users\Hugil\OneDrive\Desktop\eBay dropshipping\kit images")


def wanted(src_root):
    """(path, relative destination) for everything that should come across."""
    out = []
    for p in src_root.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(src_root)
        top = rel.parts[0]
        if top.startswith("_") or top.startswith("_src") or top == "_colorslides":
            out.append((p, rel))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--copy", action="store_true")
    a = ap.parse_args()

    if not SRC.exists():
        raise SystemExit(f"source folder not found: {SRC}")

    items = wanted(SRC)
    missing = [(s, r) for s, r in items if not (DEST / r).exists()]
    present = len(items) - len(missing)

    print(f"source : {SRC}")
    print(f"dest   : {DEST}")
    print(f"  {len(items)} candidate(s) there, {present} already here, "
          f"{len(missing)} MISSING\n")

    by_folder = {}
    for s, r in missing:
        by_folder.setdefault(str(r.parent), []).append(r.name)
    for folder, names in sorted(by_folder.items()):
        shown = ", ".join(sorted(names)[:6])
        more = f" ... +{len(names) - 6}" if len(names) > 6 else ""
        print(f"  {folder:24} {len(names):3} file(s)  {shown}{more}")

    if not missing:
        print("\nnothing missing. Both folders agree.")
        return
    if not a.copy:
        print(f"\nDRY RUN. Add --copy to bring {len(missing)} file(s) across. "
              f"Nothing already here is touched.")
        return

    copied = 0
    for s, r in missing:
        d = DEST / r
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(s, d)
        copied += 1
    print(f"\ncopied {copied} file(s). Nothing existing was overwritten.")


if __name__ == "__main__":
    main()
