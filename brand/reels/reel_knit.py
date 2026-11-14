"""Evening Stitch Co. Reel, in the shape of the Glowraid Reel in the owner's saves (docs/reel-study-2026-11-14.md):
a knitter with her phone torch in her teeth, "Vs..." the real light in real buyers' hands, "The solution" the same
knitter under the light, then buyers' own photos as proof. Draft, not posted.

What is real and what is not, and the film says so on screen: the knitter is AI-made (a 4 second clip and one
picture, Higgsfield, 2026-11-14); the box, the light in a hand, the lit fabric and the worn light are photos by
buyers of this item at the supplier (footage/knitting-neck-light/, numbers 16, 30, 66, 19, 25). Left out: photo 13,
a lit book whose page shows an author's portrait, and photo 5, where a clothing brand's logo fills the frame.

The openings were read cold by a fresh reader (two rounds, in the study file). "The problem" alone scored lowest.

    python brand/reels/reel_knit.py [--opening F]    the film (G unless told)
    python brand/reels/reel_knit.py --first          only the first frame of every opening, for the cold read test
"""
import sys

import numpy as np
from PIL import Image

from studio import HERE, REPO, Clip, Sound, Still, caption, ease, music, render, sequence, tag

SRC, BUY = HERE / "src", REPO / "footage" / "knitting-neck-light"
PHOTO = "review-photo_1005007594151139_{:03d}.jpg"
SAD, EYES, STARS = "\U0001F629", "\U0001F440", "\U0001F929"
OPENINGS = {   # zoom on the torch clip, the words, and a line that arrives after 1.7 seconds
    "C": (1.0, [f"POV: navy yarn at 9pm {SAD}"], None),
    "D": (1.0, [f"Every knitter has done this {SAD}"], None),
    "F": (1.28, [f"Every knitter has done this {SAD}"], f"watch what fixes it {EYES}"),
    "G": (1.28, ["Dark yarn after dark?", f"Every knitter has done this {SAD}"], None),
}


def build(opening):
    zoom, words, later = OPENINGS[opening]
    torch = Clip(SRC / "torch-clip.mp4", zoom=zoom, fy=0.22)
    vs = [Still(BUY / PHOTO.format(16), 1.0, 1.10, 0.5, 0.45, 1.2), Still(BUY / PHOTO.format(30), 1.12, 1.0, 0.5, 0.4, 1.2),
          Still(BUY / PHOTO.format(66), 1.0, 1.10, 0.5, 0.35, 1.2)]
    after = Still(SRC / "after-b.png", 1.0, 1.12, 0.5, 0.62, 6.3)
    proof = [Still(BUY / PHOTO.format(19), 1.0, 1.08, 0.5, 0.5, 1.2), Still(BUY / PHOTO.format(25), 1.0, 1.08, 0.5, 0.45, 1.2)]

    def problem(t, over):
        for k, line in enumerate(words):
            caption(over, line, 230 + k * 92, size=64)
        if later and t > 1.7:
            caption(over, later, 230 + len(words) * 92, size=50, alpha=ease((t - 1.7) / 0.25))
        tag(over, "AI-made scene")
        return torch.at(t)

    def versus(k):
        def draw(t, over):
            caption(over, f"Vs... {EYES}", 230, size=68)
            tag(over, "A real buyer's photo")
            return vs[k].at(t)
        return draw

    def solution(t, over):
        lit = after.at(t).astype(np.float32) / 255
        x = t - 0.6                                   # the switch, 0.6 seconds in
        on = 0.0 if x < 0 else 0.55 if x < 0.07 else 0.15 if x < 0.14 else 0.15 + 0.85 * ease((x - 0.14) / 0.45)
        dark = lit.mean(axis=2, keepdims=True) * 0.10 * np.array([0.8, 0.9, 1.2], np.float32)
        if x > 0.2:
            caption(over, f"The solution {STARS}", 230, size=68, alpha=ease((x - 0.2) / 0.25))
        tag(over, "AI-made scene")
        return dark + (lit - dark) * on

    def real(k):
        def draw(t, over):
            caption(over, "Real buyers. Their own photos \U0001F4F8", 230, size=54)
            tag(over, "A real buyer's photo")
            return proof[k].at(t)
        return draw

    def end(t, over):
        a = ease(t / 0.4)
        caption(over, "Evening Stitch Co.", 800, size=92, name="DMSerifDisplay-Regular.ttf", alpha=a)
        caption(over, "A small light for your hands.", 930, size=48, name="Inter-Regular.otf", alpha=a)
        tag(over, "AI-made scene")
        return after.at(4.3 + t).astype(np.float32) / 255 * (1 - 0.62 * a)

    return sequence([(3.4, problem), (1.17, versus(0)), (1.17, versus(1)), (1.16, versus(2)), (4.3, solution),
                     (1.2, real(0)), (1.2, real(1)), (2.0, end)])


def sound(starts, total):
    s = Sound(total)
    music(s, REPO / "reels/music/mixkit-wedding-01-657.mp3", start=8.0, vol=0.32, fade_in=0.4, fade_out=1.8)
    for at in starts[1:4] + starts[5:7]:              # a soft tap on each cut
        s.tick(at, hz=900, vol=0.10, decay=0.02)
    on = starts[4] + 0.6
    s.thump(on, hz=120, vol=0.3, decay=0.02)          # the switch
    s.tick(on, hz=1900, vol=0.35, decay=0.006)
    s.pad(on + 0.1, starts[5], (220.0, 277.18, 329.63), vol=0.02, attack=0.5, release=1.0)
    return s


if __name__ == "__main__":
    out = HERE / "evening-stitch"
    if "--first" in sys.argv:
        for name in OPENINGS:
            Image.fromarray(build(name)[0](0.3)).resize((540, 960), Image.LANCZOS).save(out / f"opening-{name}.jpg", quality=88)
        print("first frames:", ", ".join(OPENINGS))
    else:
        name = sys.argv[sys.argv.index("--opening") + 1] if "--opening" in sys.argv else "G"
        frame, starts, total = build(name)
        render(out / f"every-knitter-{name}.mp4", total, frame, sound(starts, total), [0.3, 2.6, 3.8, 5.0, 7.2, 9.5, 11.6, 14.9])
