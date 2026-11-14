"""Old Man Winter Co., second cut: the shape of the most seen ads for this very mask (docs/reel-study-2026-11-14.md,
"What the top ads do"). Those ads are not problem and solution: they are a fast run of reveals with one line held
on screen the whole time, such as "Send this to your ski buddy". Draft, not posted.

Ours has no real footage on a slope, so the moving shots are the store's own AI-made shots (labelled on screen),
cut with two real buyers. Order and cuts follow what fresh readers said of the first try: open on the room
laughing, show within four seconds that it is a mask (it comes off), keep the bright grins, drop the dark selfies.
No word about warmth or weather; the cigarette face is not shown.

    python brand/reels/reel_masks_send.py [--sheet]
"""
import numpy as np

from reel_masks import BUY, LAST, PHOTO, WORN
from studio import HERE, REPO, Clip, Sound, Still, caption, ease, music, render, sequence, tag

CLIPS = REPO / "reels/ads/balaclava-3pack/clips"
LINE = "Send this to your ski buddy \U0001F602"


def build():
    party = Clip(CLIPS / "shot3_kling40_t1.mp4", start=0.3)       # he walks in, the room cracks up
    off = Clip(CLIPS / "shot4_kling40_t3.mp4", start=1.2)         # the mask comes off: so it is a mask
    lift = Clip(CLIPS / "shot1_kling40_t1.mp4", start=0.5)        # the side eye on the chairlift
    bike = Clip(CLIPS / "shot2_kling40_t1.mp4", start=1.0)        # the driver at the lights
    grins = [Still(BUY / PHOTO.format(WORN[3]), 1.04, 1.14, 0.5, 0.42, 0.9),    # the grin in the hallway
             Still(BUY / PHOTO.format(WORN[2]), 1.04, 1.14, 0.5, 0.42, 0.9)]    # the grin in the car
    last = Still(BUY / PHOTO.format(LAST), 1.0, 1.08, 0.5, 0.42, 2.0)

    def moving(clip, second=None):
        def draw(t, over):
            caption(over, LINE, 230, size=64)
            if second:
                caption(over, second, 318, size=52)
            tag(over, "AI-made scene")
            return clip.at(t)
        return draw

    def buyer(k):
        def draw(t, over):
            caption(over, LINE, 230, size=64)
            tag(over, "Real buyers, their own photos")
            return grins[k].at(t)
        return draw

    def end(t, over):
        a = ease(t / 0.35)
        caption(over, "OLD MAN WINTER CO.", 760, size=104, name="impact.ttf", alpha=a)
        caption(over, "One for you. Two for your crew.", 900, size=50, name="Inter-Regular.otf", alpha=a)
        caption(over, "Link in bio", 990, size=50, alpha=a)
        tag(over, "A real buyer's photo")
        return last.at(t).astype(np.float32) / 255 * (1 - 0.66 * a)

    return sequence([(2.0, moving(party)), (2.3, moving(off, "yes, it is a ski mask")), (2.0, moving(lift)),
                     (0.9, buyer(0)), (0.9, buyer(1)), (1.6, moving(bike)), (2.0, end)])


def sound(starts, total):
    s = Sound(total)
    music(s, REPO / "reels/music/mixkit-happy-spring-535.mp3", start=28.5, vol=0.42, fade_in=0.2, fade_out=1.2)
    for at in starts[1:-1]:
        s.tick(at, hz=1500, vol=0.16, decay=0.01)
    s.thump(starts[-1], hz=65, vol=0.45, decay=0.12)
    return s


if __name__ == "__main__":
    frame, starts, total = build()
    render(HERE / "old-man-winter" / "send-this.mp4", total, frame, sound(starts, total),
           [0.2, 1.4, 2.6, 3.8, 5.0, 6.6, 8.2, total - 0.4])
