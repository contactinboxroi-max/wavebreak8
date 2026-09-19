#!/usr/bin/env python3
"""_render_all_compose.py - run every compose script and report which ones actually work.

WHY: a migration that compiles is not a migration that renders. Each script fetches its own
supplier images and writes its own frames, so the only proof is running them. This reports
per-script success and the files each one wrote, so a silent failure cannot hide.

    python _render_all_compose.py
    python _render_all_compose.py --only care,kids
"""
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
IMG = HERE / "kit images"


def main():
    only = None
    if "--only" in sys.argv:
        only = [s.strip() for s in sys.argv[sys.argv.index("--only") + 1].split(",")]

    scripts = sorted(p for p in HERE.glob("compose_*images*.py")
                     if "brand" not in p.name and "pin" not in p.name)
    if only:
        scripts = [p for p in scripts if any(o in p.name for o in only)]

    print(f"rendering {len(scripts)} script(s)\n")
    ok, failed = [], []
    for p in scripts:
        before = {f.name: f.stat().st_mtime for f in IMG.glob("*.png")}
        t0 = time.time()
        r = subprocess.run([sys.executable, str(p)], capture_output=True, text=True,
                           cwd=str(HERE), timeout=300)
        took = time.time() - t0
        after = {f.name: f.stat().st_mtime for f in IMG.glob("*.png")}
        wrote = [n for n, m in after.items() if before.get(n) != m]

        if r.returncode == 0:
            ok.append(p.name)
            print(f"  OK    {p.name:42} {took:4.0f}s  {len(wrote)} frame(s)")
            for n in sorted(wrote):
                print(f"          {n}")
        else:
            failed.append(p.name)
            print(f"  FAIL  {p.name:42} {took:4.0f}s")
            tail = (r.stderr or r.stdout or "").strip().splitlines()[-6:]
            for line in tail:
                print(f"          {line}")

    print(f"\n{len(ok)} ok, {len(failed)} failed")
    if failed:
        print("failed:")
        for n in failed:
            print(f"  {n}")
        sys.exit(1)


if __name__ == "__main__":
    main()
