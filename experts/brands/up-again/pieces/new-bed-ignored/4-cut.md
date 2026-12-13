# 4. Cut: new-bed-ignored

Written by `brand/reels/up-again/reel_new_bed_ignored.py` on 2026-12-13: `brand/reels/up-again/new-bed-ignored.mp4`. The tool's check passes.

Made with: `python brand/reels/up-again/reel_new_bed_ignored.py` (from the repo root). The `__main__` block ends with
`problems = check(out, cuts=CUTS)` as in `reel_her_back.py`, with `CUTS = [7.0]` (the one planned cut, scene to end card).
The scene itself is one continuous shot (the camera pans and pushes in; no cut inside it). The film: 8.80 s, 1080 x 1920,
30 fps, 7.89 MB, AAC mono (ffmpeg's own read), sound made in the script (`sound()`).

Real printed output of that run:

```
new-bed-ignored.mp4 7.89 MB | sound peak 0.30
check: ok
```

The same check run again on the finished file (`check(out, cuts=CUTS)`), and the safe-zone words read after drawing the
two caption frames (studio.OUTSIDE):

```
check: ok
outside: []
```

Frame sheet (made by `studio.render`, 8 frames at 0.1, 0.8, 1.8, 3.0, 4.4, 5.3, 6.5 and 7.6 s):
`brand/reels/up-again/new-bed-ignored-sheet.jpg`.
