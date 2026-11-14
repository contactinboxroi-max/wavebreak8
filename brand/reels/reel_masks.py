"""Old Man Winter Co. Reel (docs/reel-study-2026-11-14.md). A face first, because the cold read scored the face
highest: a real buyer in the mask, then "The problem" (six skiers nobody can tell apart), "Vs..." (the mask itself),
"The solution" (four real buyers wearing it), then the chairlift double take from the store's own film. Draft.

What is real and what is not, and the film says so on screen: the six skiers are an AI-made picture (Higgsfield,
2026-11-14) and the chairlift clip is the AI-made shot 1 of reels/ads/balaclava-3pack; the mask on the bed and
the people wearing it are photos by buyers of this item at the supplier, eyes covered
(footage/funny-face-balaclava-3pack/). No word about warmth or weather; the cigarette face is not shown.

    python brand/reels/reel_masks.py [--opening H]    the film (G unless told)
    python brand/reels/reel_masks.py --first          only the first frame of every opening, for the cold read test
"""
import sys

import numpy as np
from PIL import Image

from studio import H, HERE, REPO, RNG, W, Clip, Sound, Still, caption, ease, music, render, sequence, tag
from PIL import ImageDraw

SRC, BUY = HERE / "src", REPO / "footage" / "funny-face-balaclava-3pack"
PHOTO = "review-photo_3256813129266143_{}_jpg.jpg"
LAID = "A822f646f4ab6442884293d52b2ee224eY"
WORN = ["Ab6b07bd39348439596df6da9796f8fb61", "Acf400814c4b449ddbe35523ac3ce5c12m", "A7bed84962f434afbb844a03767de8f1d5",
        "A5d079aee2579400f8e548cee1151fd9bH"]        # moustache and sunglasses, moustache and goggles, grin in a car, grin
LAST = "Ad65fb8cea5e846d0b5125bbd92396c9e6"
SHOT1 = REPO / "reels/ads/balaclava-3pack/clips/shot1_kling40_t1.mp4"
FLAT, EYES, LOL = "\U0001F610", "\U0001F440", "\U0001F602"
OPENINGS = {   # what the first seconds show ("lineup", "lift" or a buyer's number in WORN), and the words on it
    "B": ("lineup", [f"The problem {FLAT}", "which one is Dave?"]),
    "E": ("lift", ["Wear it. Count the double takes."]),
    "F": (1, [f"It's a ski mask. Look closer {EYES}"]),
    "G": (0, [f"POV: your dad on the ski trip {LOL}"]),
    "H": (1, [f"That is not his face {EYES}"]),
}
SNOW = RNG.uniform([0, 0, 2, 90, 0], [W, H, 5, 260, 6.28], (70, 5))


def build(opening):
    kind, words = OPENINGS[opening]
    lineup = Still(SRC / "lineup-b.png", 1.0, 1.10, 0.5, 0.52, 3.0)
    laid = Still(BUY / PHOTO.format(LAID), 1.0, 1.10, 0.5, 0.5, 1.3)
    worn = [Still(BUY / PHOTO.format(n), 1.04, 1.12, 0.5, 0.42, 1.0) for n in WORN]
    lift = Clip(SHOT1, start=0.6 if kind != "lift" else 0.0)
    last = Still(BUY / PHOTO.format(LAST), 1.0, 1.08, 0.5, 0.42, 2.1)
    face = Still(BUY / PHOTO.format(WORN[kind]), 1.0, 1.14, 0.5, 0.40, 2.0) if isinstance(kind, int) else None

    def said(over, lines):
        for k, line in enumerate(lines):
            caption(over, line, 230 + k * 92, size=64 if k == 0 else 52)

    def hook(t, over):
        said(over, words)
        tag(over, "A real buyer's photo")
        return face.at(t)

    def problem(lines):
        def draw(t, over):
            said(over, lines)
            tag(over, "AI-made scene")
            d = ImageDraw.Draw(over)                    # a little snow, so the picture breathes
            for x, y, size, speed, phase in SNOW:
                px, py = (x + 30 * np.sin(phase + t)) % W, (y + speed * t) % H
                d.ellipse((px - size, py - size, px + size, py + size), fill=(255, 255, 255, 170))
            return lineup.at(t)
        return draw

    def product(t, over):
        caption(over, f"Vs... {EYES}", 230, size=68)
        tag(over, "A real buyer's photo")
        return laid.at(t)

    def wearing(k):
        def draw(t, over):
            caption(over, f"The solution {LOL}", 230, size=68)
            tag(over, "Real buyers, their own photos")
            return worn[k].at(t)
        return draw

    def chairlift(lines):
        def draw(t, over):
            said(over, lines)
            tag(over, "AI-made scene")
            return lift.at(t)
        return draw

    def end(t, over):
        a = ease(t / 0.35)
        caption(over, "OLD MAN WINTER CO.", 790, size=104, name="impact.ttf", alpha=a)
        caption(over, "One for you. Two for your crew.", 930, size=50, name="Inter-Regular.otf", alpha=a)
        tag(over, "A real buyer's photo")
        return last.at(t).astype(np.float32) / 255 * (1 - 0.66 * a)

    dave = [f"The problem {FLAT}", "which one is Dave?"]
    rest = [(1.3, product)] + [(1.0, wearing(k)) for k in range(4) if k != kind]   # the opening's buyer is not shown twice
    if kind == "lineup":
        parts = [(3.0, problem(words))] + rest + [(2.4, chairlift([f"Count the double takes {EYES}"])), (2.1, end)]
    elif kind == "lift":
        parts = [(3.0, chairlift(words)), (2.2, problem(dave))] + rest + [(2.1, end)]
    else:
        parts = [(1.9, hook), (2.2, problem(dave))] + rest + [(2.4, chairlift([f"Count the double takes {EYES}"])), (2.1, end)]
    return sequence(parts)


def sound(starts, total):
    s = Sound(total)
    music(s, REPO / "reels/music/mixkit-happy-spring-535.mp3", start=28.5, vol=0.42, fade_in=0.2, fade_out=1.2)
    for at in starts[1:-1]:                              # a camera click on each cut
        s.tick(at, hz=1500, vol=0.16, decay=0.01)
    s.thump(starts[-1], hz=65, vol=0.45, decay=0.12)
    return s


if __name__ == "__main__":
    out = HERE / "old-man-winter"
    if "--first" in sys.argv:
        for name in OPENINGS:
            Image.fromarray(build(name)[0](0.3)).resize((540, 960), Image.LANCZOS).save(out / f"opening-{name}.jpg", quality=88)
        print("first frames:", ", ".join(OPENINGS))
    else:
        name = sys.argv[sys.argv.index("--opening") + 1] if "--opening" in sys.argv else "G"
        frame, starts, total = build(name)
        marks = [0.3, starts[1] + 0.4, starts[2] + 0.5, starts[3] + 0.5, starts[4] + 0.5, starts[5] + 0.5, starts[-2] + 1.0, total - 0.5]
        render(out / f"ski-trip-{name}.mp4", total, frame, sound(starts, total), marks)
