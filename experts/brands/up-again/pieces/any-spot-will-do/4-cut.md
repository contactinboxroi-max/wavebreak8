# 4. Cut: any-spot-will-do

Written by `brand/reels/up-again/reel_any_spot_will_do.py` on 2026-12-13: `brand/reels/up-again/any-spot-will-do.mp4`. The tool's check passes.

How it was made: drawn in code in the ink look (`ink.py`), the dog from `dog.py`, the motion from `anim.py`, all three
unedited; the room is the bedroom of first-night-up (the round floor bed, the bed above with its pillow end at the left, the
four steps against its near side) with the bed moved 180 units left so its middle is a little left of the top step. No
person, no AI footage, no photo except the last card (the buyer's photo, as every Up Again film). Story 9.0 s, end card
2.4 s, 11.40 s in all, 1080 x 1920, 30 fps, drawn on twos, the camera on ones, sound made in the script. Camera: close
frame (zoom 1.8) on the floor bed and the bed's head end, its right edge at world x = -50 and the steps' leftmost point at
-38, so no step is in the picture until 2.2 s; then a pan right with him and a pull back to zoom 1.3. The only planned cut
is the one to the end card at 9.0 s (`CUTS = [T_END]`).

The command, from the repo root:

    python brand/reels/up-again/reel_any_spot_will_do.py

Its real printed output (the render took 12 min 46 s: other builders were using the machine):

    any-spot-will-do.mp4 7.56 MB | sound peak 0.20
    check: ok

`check(out, cuts=CUTS)` is the last line of the script's `__main__` block, as in `reel_her_back.py`; it prints a list of
problems or "check: ok", and the script then calls `pieces.write_cut`, which wrote the two lines at the top of this file.
The gate before the render (`pieces.gate("up-again", "any-spot-will-do", 3)` and `pieces.unlisted`) passed: stages 1 to 3
done, and the cut uses only the two files `3-shots.md` lists.

Measured on the file with ffmpeg: Duration 00:00:11.40, h264 yuv420p 1080x1920, 30 fps, aac mono 44100 Hz, 7.56 MB.
