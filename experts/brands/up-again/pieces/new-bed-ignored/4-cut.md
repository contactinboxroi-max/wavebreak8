# 4. Cut: new-bed-ignored

Written by `brand/reels/up-again/reel_new_bed_ignored.py` on 2026-12-13: `brand/reels/up-again/new-bed-ignored.mp4`. The tool's check passes.

Re-render 2026-12-13 (owner approved "Re-render both"): "New bed." is on screen from 0.0 s to 7.0 s; "He has other plans." joins
beneath it at 5.5 s (0.2 s fade). Same words as before, so nothing new for studio.SAFE.

Made with: `python brand/reels/up-again/reel_new_bed_ignored.py` (from the repo root). The `__main__` block ends with
`problems = check(out, cuts=CUTS)` as in `reel_her_back.py`, with `CUTS = [7.0]` (the one planned cut, scene to end card).
The scene itself is one continuous shot (the camera pans and pushes in; no cut inside it). The film: 8.8 s (END = 8.8 in the
script), 1080 x 1920, 30 fps, sound made in the script (`sound()`).

Real printed output of the re-render run:

```
new-bed-ignored.mp4 7.88 MB | sound peak 0.30
check: ok
```

Frame sheet (made by `studio.render`, 8 frames at 0.1, 0.8, 1.8, 3.0, 4.4, 5.3, 6.5 and 7.6 s):
`brand/reels/up-again/new-bed-ignored-sheet.jpg`.
