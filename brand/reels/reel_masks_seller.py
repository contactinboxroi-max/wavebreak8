"""Old Man Winter Co., third cut: moving footage of this mask being worn, pulled off and shown in a group, the
beats of the most seen ads for it (docs/reel-study-2026-11-14.md, "What the top ads do"), with one line held on
screen the whole time. Draft, not posted.

Where the footage comes from (found 2026-11-15, owner "B" then "yes"): two listing videos that several AliExpress
sellers of these same faces carry (src/seller-A.mp4 from item 1005013392454539, src/seller-B.mp4 from item
1005013438876454). They are sellers' advertising, not buyers' videos. Who filmed them is not known and some scenes
may be AI-made, so the post goes out with Instagram's AI label. Each film has a Chinese caption strip across the
top 10 in 100 of the picture; it is cut off (TOP_A, TOP_B). The shop walk and the long moustache close-up in B are
left out. No word about warmth or weather.

    python brand/reels/reel_masks_seller.py [--sheet]
"""
import numpy as np

from studio import FPS, H, HERE, REPO, W, Clip, Sound, caption, ease, music, render, sequence, tag

SRC = HERE / "src"
LINE = "Send this to your ski buddy \U0001F602"
TOP_A, TOP_B = 100, 190   # rows of each 720 x 960 source that hold its Chinese caption strip: cut off


class Whole(Clip):
    """The whole width of a seller film, enlarged 1.5 times (the first cut cropped the sides and enlarged 2.3 times,
    which the owner saw as low quality). The picture sits in the middle of the tall frame, lightly sharpened, over a
    blurred, darkened copy of itself that fills the bands above and below, where the words go."""

    def __init__(self, path, start=0.0, speed=1.0, top=TOP_A):
        super().__init__(path, start=start, speed=speed)
        h = round((960 - top) * W / 720 / 2) * 2
        self.vf = (f"crop=iw:ih-{top}:0:{top},split[a][b];"
                   f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=30,"
                   f"eq=brightness=-0.12[bg];"
                   f"[b]scale={W}:{h}:flags=lanczos,cas=0.45[fg];[bg][fg]overlay=0:{(H - h) // 2},"
                   + (f"setpts=PTS/{speed}," if speed != 1.0 else "") + f"fps={FPS}")


def build():
    a = lambda start, speed=1.0: Whole(SRC / "seller-A.mp4", start=start, speed=speed)
    reveal = a(0.0, 1.3)          # goggles up, then the mask comes off: so it is a mask
    laugh = a(8.75)               # the group selfie, two women laughing
    lift = a(5.0)                 # three faces on the chairlift
    board = a(7.25)               # the snowboard selfie
    three = Whole(SRC / "seller-B.mp4", start=6.25, top=TOP_B)   # three in masks, the moustache in front
    car = a(10.0)                 # the grin out of the car window
    walk = a(11.3)                # he walks out with his skis: under the name

    def moving(clip, second=None):
        def draw(t, over):
            caption(over, LINE, 150, size=66)
            if second:
                caption(over, second, 236, size=50)
            tag(over, "Sellers' video of this mask")
            return clip.at(t)
        return draw

    def end(t, over):
        k = ease(t / 0.35)
        caption(over, "OLD MAN WINTER CO.", 760, size=104, name="impact.ttf", alpha=k)
        caption(over, "One for you. Two for your crew.", 900, size=50, name="Inter-Regular.otf", alpha=k)
        caption(over, "Link in bio", 990, size=50, alpha=k)
        tag(over, "Sellers' video of this mask")
        return walk.at(t).astype(np.float32) / 255 * (1 - 0.66 * k)

    return sequence([(3.7, moving(reveal, "yes, it is a ski mask")), (1.0, moving(laugh)), (1.8, moving(lift)),
                     (1.3, moving(board)), (1.2, moving(three)), (1.1, moving(car)), (2.0, end)])


def sound(starts, total):
    s = Sound(total)
    music(s, REPO / "reels/music/mixkit-happy-spring-535.mp3", start=28.5, vol=0.42, fade_in=0.2, fade_out=1.2)
    for at in starts[1:-1]:
        s.tick(at, hz=1500, vol=0.16, decay=0.01)
    s.thump(starts[-1], hz=65, vol=0.45, decay=0.12)
    return s


if __name__ == "__main__":
    frame, starts, total = build()
    render(HERE / "old-man-winter" / "seller-footage.mp4", total, frame, sound(starts, total),
           [0.2, 1.2, 2.6, 3.4, 4.2, 5.4, 8.6, total - 0.4])
