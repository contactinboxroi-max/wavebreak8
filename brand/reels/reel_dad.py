"""Signed, Love Dad Reel (docs/reel-study-2026-11-14.md). The real card first, because the cold read scored it
highest: the card and one line, then "The problem" (a hand stuck over a blank card), "Vs..." (the real pendant in
a real palm), "The solution" (the card again, its words already printed). Draft, not posted.

Everything in it is real footage, and the film says which: the writing hand is a Pexels clip (id 13084156, free
to use, nobody recognisable); the pendant in a palm is another seller's video of the same necklace
(footage/daughter-love-knot-necklace-black-card/); the card is the supplier's real photo, cropped to the card; a sliver of the pink
ribbon, which does not ship, still shows at the edges, so the label says so. No metal, plating or gem is named.

    python brand/reels/reel_dad.py [--opening F]    the film (F unless told)
    python brand/reels/reel_dad.py --first          only the first frame of every opening, for the cold read test
"""
import sys

import numpy as np
from PIL import Image

from studio import HERE, REPO, Clip, Sound, Still, caption, ease, music, render, sequence, tag

STOCK = REPO / "footage" / "stock"
PALM = REPO / "footage/daughter-love-knot-necklace-black-card/other-seller_1005005628383920_1100152740089_mp4.mp4"
CARD = REPO / "reels/ads/black-card-v2/start_4x5.png"
BOX = (400, 250, 1120, 1530)        # the card alone: no ribbon, no flowers
OOF, EYES, HEART = "\U0001F62C", "\U0001F440", "❤️"
OPENINGS = {   # True: the card comes first, then the problem; False: the problem comes first
    "B": (False, [f"The problem {OOF}", "Dad. Blank card. 20 minutes."]),
    "F": (True, ["He didn't know what to write.", f"So he didn't have to {HEART}"]),
    "G": (True, [f"What a dad would write {HEART}"]),
    "H": (True, [f"Dads: this card is already written {HEART}"]),
}


def build(opening):
    card_first, words = OPENINGS[opening]
    hook_card = Still(CARD, 1.0, 1.10, 0.5, 0.5, 2.6, box=BOX)
    card = Still(CARD, 1.0, 1.13, 0.5, 0.5, 6.0, box=BOX)
    blank = Clip(STOCK / "pexels_13084156.mp4", start=1.5, fx=0.42)
    palm = Clip(PALM, start=1.0, fx=0.56)

    def said(over, lines, y=230):
        for k, line in enumerate(lines):
            caption(over, line, y + k * 92, size=64 if k == 0 else 54)

    def hook(t, over):
        said(over, words)
        tag(over, "The real card. Ribbon not included.")
        return hook_card.at(t)

    def problem(lines):
        def draw(t, over):
            said(over, lines)
            tag(over, "Stock footage")
            return blank.at(t)
        return draw

    def versus(t, over):
        caption(over, f"Vs... {EYES}", 230, size=68)
        tag(over, "Real footage of the necklace")
        return palm.at(t)

    def solution(t, over):
        caption(over, f"The solution {HEART}", 230, size=68)
        if t > 1.2:
            caption(over, "Already written. Signed Love, Dad.", 322, size=50, alpha=ease((t - 1.2) / 0.3))
        tag(over, "The real card. Ribbon not included.")
        return card.at(t)

    def end(t, over):
        a = ease(t / 0.4)
        caption(over, "Signed, Love Dad", 800, size=100, name="DMSerifDisplay-Regular.ttf", fill=(201, 164, 92), alpha=a)
        caption(over, "The words are already written.", 935, size=48, name="Inter-Regular.otf", alpha=a)
        tag(over, "The real card. Ribbon not included.")
        return card.at(3.6 + t).astype(np.float32) / 255 * (1 - 0.72 * a)

    stuck = [f"The problem {OOF}", "Dad. Blank card. 20 minutes."]
    parts = ([(2.6, hook), (2.8, problem(stuck))] if card_first else [(3.2, problem(words))]) + \
            [(1.8, versus), (3.6, solution), (2.4, end)]
    return sequence(parts)


def sound(starts, total):
    s = Sound(total)
    music(s, REPO / "reels/music/mixkit-wedding-01-657.mp3", start=30.0, vol=0.36, fade_in=0.4, fade_out=1.8)
    for at in starts[1:-1]:
        s.tick(at, hz=900, vol=0.10, decay=0.02)
    s.bell(starts[-2] + 1.2, 659.25, vol=0.05, decay=1.0)
    return s


if __name__ == "__main__":
    out = HERE / "signed-love-dad"
    if "--first" in sys.argv:
        for name in OPENINGS:
            Image.fromarray(build(name)[0](0.3)).resize((540, 960), Image.LANCZOS).save(out / f"opening-{name}.jpg", quality=88)
        print("first frames:", ", ".join(OPENINGS))
    else:
        name = sys.argv[sys.argv.index("--opening") + 1] if "--opening" in sys.argv else "F"
        frame, starts, total = build(name)
        marks = [0.3, starts[1] + 0.3, starts[1] + 1.8, starts[2] + 0.6, starts[-2] + 0.5, starts[-2] + 2.6, starts[-1] + 0.2, total - 0.4]
        render(out / f"already-written-{name}.mp4", total, frame, sound(starts, total), marks)
