"""Signed, Love Dad, second cut: a read-along of the card (docs/reel-study-2026-11-14.md, "What the top ads do").
The most seen ad for a card necklace opens on a daughter in tears and then puts the card's words on screen as
subtitles. We have no such footage and may not promise tears, so this cut keeps only what is ours and true:
the card's own printed words, a line at a time, big enough to read, over the real pendant in a real palm, ending
on the card's own signature. Draft, not posted.

Order and cuts follow what fresh readers said of the first try: open on the pendant, not on the crowded card;
change the picture with every line (a closer and a wider framing of the same clip take turns); end on a plain
ask. Every line is word for word from the supplier's photo of the card. Nothing is AI-made. The pink ribbon does
not ship and the label says so. No metal, plating or gem is named.

    python brand/reels/reel_dad_read.py [--sheet]
"""
import numpy as np
from PIL import Image, ImageDraw

from reel_dad import CARD, PALM
from studio import HERE, REPO, Clip, Sound, Still, caption, ease, font, music, render, sequence, tag

HEART = "❤️"
LINES = [("He didn't know what to write.", 2.2),          # the opening, with a second line under it
         ("Never forget that I love you forever.", 1.9),
         ("You are braver than you believe,", 1.7),
         ("and loved more than you know.", 1.7),
         ("I can't promise to be here for the rest of your life,", 2.0),
         ("but I can promise to love you for the rest of mine.", 2.1)]
PEN = ImageDraw.Draw(Image.new("RGB", (8, 8)))


def wrapped(text, size, width=940):
    """The line broken into rows that fit the frame."""
    f, rows, row = font("Inter-SemiBold.otf", size), [], ""
    for word in text.split():
        trial = (row + " " + word).strip()
        if PEN.textlength(trial, font=f) <= width:
            row = trial
        else:
            rows.append(row)
            row = word
    return rows + [row]


def build():
    wide = Clip(PALM, start=1.0, fx=0.56)
    near = Clip(PALM, start=1.0, fx=0.56, fy=0.38, zoom=1.45)
    signed = Still(CARD, 1.0, 1.10, 0.5, 0.5, 3.7, box=(630, 760, 1030, 1471))   # the card's last lines and its signature
    begins = [sum(s for _, s in LINES[:k]) for k in range(len(LINES))]

    def line(k):
        def draw(t, over):
            words, _ = LINES[k]
            if k == 0:
                caption(over, words, 230, size=64)
                caption(over, f"So he didn't have to {HEART}", 318, size=64, alpha=ease((t - 0.9) / 0.3))
            else:
                for j, row in enumerate(wrapped(words, 66)):
                    caption(over, row, 1130 + j * 84, size=66, alpha=ease(t / 0.25))
            tag(over, "Real footage of the necklace")
            clip = near if k % 2 else wide                        # closer, wider, closer: the picture moves with the words
            return clip.at(begins[k] + t).astype(np.float32) / 255 * 0.9
        return draw

    def signature(t, over):
        tag(over, "The real card. Ribbon not included.")
        return signed.at(t)

    def end(t, over):
        a = ease(t / 0.4)
        caption(over, "Signed, Love Dad", 760, size=100, name="DMSerifDisplay-Regular.ttf", fill=(201, 164, 92), alpha=a)
        caption(over, f"Send this to a dad {HEART}", 900, size=56, alpha=a)
        caption(over, "Link in bio", 990, size=48, name="Inter-Regular.otf", alpha=a)
        tag(over, "The real card. Ribbon not included.")
        return signed.at(1.6 + t).astype(np.float32) / 255 * (1 - 0.74 * a)

    return sequence([(s, line(k)) for k, (_, s) in enumerate(LINES)] + [(1.6, signature), (2.1, end)])


def sound(starts, total):
    s = Sound(total)
    music(s, REPO / "reels/music/mixkit-wedding-01-657.mp3", start=30.0, vol=0.38, fade_in=0.4, fade_out=2.0)
    for at in starts[1:-1]:
        s.tick(at, hz=800, vol=0.06, decay=0.02)
    s.bell(starts[-2], 659.25, vol=0.05, decay=1.2)      # on the card's own "Love, Dad"
    return s


if __name__ == "__main__":
    frame, starts, total = build()
    render(HERE / "signed-love-dad" / "read-it-out-loud.mp4", total, frame, sound(starts, total),
           [0.2, 1.6, starts[1] + 0.8, starts[2] + 0.8, starts[4] + 0.8, starts[5] + 0.8, starts[6] + 0.6, total - 0.4])
