"""Signed, Love Dad film: "How dads say I love you" (draft for the owner's eye, 2026-11-14; not posted).

Three things a dad says instead of the words write themselves in gold, as if by hand. Then the
card that says the rest: the supplier's real photo of the necklace on its printed card. The lines are
ours and claim nothing about the product; the photo's pink ribbon and flowers are named as not included,
as on post 7.

Run: python brand/reels/dad_lines.py [--sheet]
"""
import numpy as np
from PIL import Image

from studio import H, HERE, REPO, W, Sound, ease, fade, fit, flatten, font, layer, render, words

SECONDS = 13
BLACK, GOLD, WARM, SOFT = (20, 20, 20), (201, 164, 92), (245, 240, 230), (140, 133, 119)
SERIF, SANS, HAND = "DMSerifDisplay-Regular.ttf", "Inter-Regular.otf", "segoesc.ttf"
LINES = [(1.5, "Did you check your tires?"), (3.5, "Text me when you land."), (5.5, "You need money?")]
T_CARD, T_END = 7.9, 10.6
WRITE = 1.5                                            # seconds to write one line
PHOTO = Image.open(REPO / "brand/posts/signed-love-dad/1.jpg").convert("RGB").resize((820, 820), Image.LANCZOS)
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
PAGE = (np.array(BLACK, np.float32) / 255 + np.zeros((H, W, 3), np.float32)
        + np.exp(-((XX - 540) ** 2 + (YY - 700) ** 2) / (2 * 620.0 ** 2))[..., None] * np.array([0.07, 0.055, 0.025], np.float32))


def written(text, f, progress):
    """The line as a picture whose ink appears from left to right, like a pen crossing the page."""
    w, h = int(f.getlength(text)) + 30, int(f.size * 1.7)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    from PIL import ImageDraw
    ImageDraw.Draw(im).text((10, 8), text, font=f, fill=GOLD + (255,))
    a = np.asarray(im).copy()
    edge = np.clip((progress * (w + 60) - np.arange(w)) / 50, 0, 1)
    a[..., 3] = (a[..., 3] * edge[None, :]).astype(np.uint8)
    return Image.fromarray(a)


def frame(t):
    over, d = layer()
    card, end = ease((t - T_CARD) / 0.5), ease((t - T_END) / 0.45)
    a, dy = fade(t, -0.3)
    words(d, "How dads say", font(SERIF, 112), 230, WARM, a * (1 - end), dy)
    words(d, "I love you:", font(SERIF, 112), 358, GOLD, a * (1 - end), dy)
    if card < 1:
        for k, (start, line) in enumerate(LINES):
            if t > start:
                f = fit(HAND, 80, line, 940)
                ink = written(line, f, (t - start) / WRITE)
                if card > 0:
                    ink.putalpha(ink.getchannel("A").point(lambda v: int(v * (1 - card))))
                over.alpha_composite(ink, ((W - ink.width) // 2, 620 + k * 190))
    if card > 0 and end < 1:
        a, dy = fade(t, T_CARD + 0.1)
        words(d, "The card says the rest.", font(SERIF, 62), 520, WARM, a * (1 - end), dy)
        photo = PHOTO.copy()
        photo.putalpha(int(255 * ease((t - T_CARD - 0.4) / 0.6) * (1 - end)))
        d.rectangle((126, 646, 954, 1474), outline=GOLD + (int(255 * card * (1 - end)),), width=3)
        over.alpha_composite(photo, (130, 650))
        words(d, "The supplier's photo. The pink ribbon and the flowers are not included.", font(SANS, 27), 1500, SOFT,
              card * (1 - end))
    if end > 0:
        a, dy = fade(t, T_END + 0.1)
        words(d, "Signed, Love Dad", font(SERIF, 112), 760, GOLD, a, dy)
        d.line((440, 920, 640, 920), fill=GOLD + (int(255 * a),), width=3)
        a, dy = fade(t, T_END + 0.5)
        words(d, "The words are already written.", font(SANS, 48), 960, WARM, a, dy)
    return flatten(PAGE, over)


def sound():
    s = Sound(SECONDS)
    s.pad(0, SECONDS, (110.0, 164.81, 220.0, 277.18), vol=0.04, attack=1.5, release=2.0)
    for (start, _), hz in zip(LINES, (440.0, 554.37, 659.25)):
        s.bell(start, hz, vol=0.12, decay=0.9)
        s.hiss(start + 0.05, start + WRITE, vol=0.06, smooth=3, flutter=7)      # the pen
    s.bell(T_CARD + 0.4, 329.63, vol=0.13, decay=1.2)
    for at, hz in ((T_END + 0.1, 440.0), (T_END + 0.3, 659.25), (T_END + 0.5, 880.0)):
        s.bell(at, hz, vol=0.12, decay=1.0)
    return s


if __name__ == "__main__":
    render(HERE / "signed-love-dad" / "dads-dont-say.mp4", SECONDS, frame, sound(),
           [0.1, 2.3, 4.4, 7.2, 8.3, 9.6, 11.0, 12.5])
