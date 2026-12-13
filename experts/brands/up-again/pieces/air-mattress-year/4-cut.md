# 4. Cut: air-mattress-year

Written by `brand/reels/up-again/reel_air_mattress_year.py` on 2026-12-13: `brand/reels/up-again/air-mattress-year.mp4`. The tool's check passes.

## The command and its real output
Run from the repo root on 2026-12-13 (the render took 10 min 10 s):

    python brand/reels/up-again/reel_air_mattress_year.py
    air-mattress-year.mp4 7.85 MB | sound peak 0.29
    check: ok

`check(out, cuts=CUTS)` is the last call of the script's `__main__` block (studio.check, CUTS = [4.0, 6.8]); it returned an
empty list of problems, printed as "check: ok". The film: `brand/reels/up-again/air-mattress-year.mp4`, 9.00 s, 1080 x 1920,
30 fps, 7.85 MB; the sheet: `brand/reels/up-again/air-mattress-year-sheet.jpg`.
