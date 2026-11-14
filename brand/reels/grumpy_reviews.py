"""Old Man Winter Co. film: "Old Man Winter reviews your ski trip" (draft for the owner's eye, 2026-11-14; not posted).

Four real buyers in the masks (their own photos, eyes covered, the ones already posted as post 4) each give
one deadpan review of a ski trip thing, one star each, until the mask itself gets five. Typed out like a
review, with snow falling. No claim about the mask beyond what it is: nothing about warmth or weather.

Run: python brand/reels/grumpy_reviews.py [--sheet]
"""
import numpy as np
from PIL import Image, ImageFilter

from studio import H, HERE, REPO, RNG, W, Sound, ease, fade, flatten, font, layer, render, star, words

SECONDS = 13
RED, COAL, WHITE, GREY = (200, 16, 46), (34, 38, 43), (255, 255, 255), (124, 130, 138)
IMPACT, SANS_B, SANS = "impact.ttf", "Inter-SemiBold.otf", "Inter-Regular.otf"
FIRST, EACH, T_END = 0.3, 2.5, 10.3
REVIEWS = [  # which buyer photo (quarter of the picture), the thing reviewed, its stars, the line
    ((0, 0), "THE LIFT LINE", 1, "In my day we walked up."),
    ((1, 0), "APRÈS-SKI", 1, "So it's sitting. You invented sitting."),
    ((0, 1), "YOUR GOGGLE TAN", 1, "Raccoon."),
    ((1, 1), "THIS MASK", 5, "Finally. Someone with my face."),
]
BUYERS = Image.open(REPO / "brand/posts/old-man-winter/1.jpg").convert("RGB")
FACES = [BUYERS.crop((qx * 540 + 4, qy * 540 + 4, qx * 540 + 536, qy * 540 + 536)).resize((900, 900), Image.LANCZOS)
         .filter(ImageFilter.UnsharpMask(2, 60, 2)) for (qx, qy), *_ in REVIEWS]
ROWS = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
PAGE = (np.array(COAL, np.float32) / 255) * (1.15 - 0.35 * ROWS) + np.zeros((H, W, 3), np.float32)
SNOW = RNG.uniform([0, 0, 2, 60, 0], [W, H, 6, 190, 6.28], (110, 5))  # x, y, size, fall speed, phase


def wrap(d, text, f, width):
    lines, line = [], ""
    for word in text.split():
        trial = (line + " " + word).strip()
        if d.textlength(trial, font=f) <= width:
            line = trial
        else:
            lines.append(line)
            line = word
    return lines + [line]


def frame(t):
    over, d = layer()
    end = ease((t - T_END) / 0.35)
    k = min(int(max(t - FIRST, 0) / EACH), len(REVIEWS) - 1)
    local = t - FIRST - k * EACH
    _, thing, stars, line = REVIEWS[k]

    if end < 1:
        a, dy = fade(t, -0.3)
        words(d, "OLD MAN WINTER", font(IMPACT, 104), 120, WHITE, a * (1 - end), dy)
        words(d, "REVIEWS YOUR SKI TRIP", font(IMPACT, 66), 242, RED, a * (1 - end), dy)
        slide = int(1100 * (1 - ease(local / 0.22))) if t > FIRST + 0.01 else 0   # each card slams in from the right
        typed = max(local - 0.45, 0) * 28
        bob = int(3 * np.sin(t * 9)) if 0 < typed < len(line) else 0             # he nods while he talks
        zoom = 1 + 0.05 * min(local / EACH, 1)
        face = FACES[k].resize((int(900 * zoom), int(900 * zoom)), Image.BILINEAR)
        off = (face.width - 860) // 2
        face = face.crop((off, off, off + 860, off + 860))
        x, y = 110 + slide, 350 + bob
        d.rectangle((x + 8, y + 8, x + 888, y + 888), fill=RED + (255,))          # red shadow
        d.rectangle((x - 10, y - 10, x + 870, y + 870), fill=WHITE + (255,))
        over.paste(face, (x, y))
        d.rectangle((x, y + 806, x + 330, y + 860), fill=(0, 0, 0, 150))
        d.text((x + 16, y + 818), "A real buyer's own photo", font=font(SANS, 26), fill=WHITE + (235,))

        a, dy = fade(local, 0.05, rise=0.2)
        words(d, thing, font(IMPACT, 84), 1262, RED, a * (1 - end), dy)
        for i in range(5):
            pop = ease((local - 0.25 - i * 0.05) / 0.18)
            if pop > 0:
                star(d, W / 2 + (i - 2) * 84, 1408, 34 * (0.5 + 0.5 * pop), (RED if i < stars else GREY) + (int(255 * (1 - end)),))
        said = "“" + line[:int(typed)] + ("”" if typed >= len(line) else "")
        f = font(SANS_B, 58)
        for j, row in enumerate(wrap(d, said, f, 940)):
            words(d, row, f, 1470 + j * 72, WHITE, 1 - end)
    if end > 0:
        a, dy = fade(t, T_END + 0.15)
        name, co = "OLD MAN WINTER ", "CO."
        f = font(IMPACT, 122)
        x = (W - d.textlength(name + co, font=f)) / 2
        words(d, name, f, 700, WHITE, a, dy, x=x)
        words(d, co, f, 700, RED, a, dy, x=x + d.textlength(name, font=f))
        a, dy = fade(t, T_END + 0.5)
        words(d, "Grumpy old man ski masks.", font(SANS_B, 56), 880, WHITE, a, dy)
        words(d, "One for you. Two for your crew.", font(SANS, 48), 960, WHITE, a, dy)
        words(d, "The people in this film are real buyers, in their own photos.", font(SANS, 28), 1090, GREY, a, dy)
    for x, y, size, speed, phase in SNOW:                                          # snow over everything
        px, py = (x + 30 * np.sin(phase + t * 0.9)) % W, (y + speed * t) % H
        d.ellipse((px - size, py - size, px + size, py + size), fill=(255, 255, 255, 150))
    return flatten(PAGE, over)


def sound():
    s = Sound(SECONDS)
    for k, (_, _, stars, line) in enumerate(REVIEWS):
        at = FIRST + k * EACH
        s.thump(at + 0.2, hz=70, vol=0.5)                                          # the card lands
        for c in range(len(line)):
            if line[c] != " ":
                s.tick(at + 0.45 + c / 28, hz=RNG.uniform(1100, 1400), vol=0.05, decay=0.005)
        if stars == 5:
            for i, hz in enumerate((1046.5, 1318.5, 1568.0, 2093.0)):
                s.bell(at + 0.3 + i * 0.07, hz, vol=0.07, decay=0.4)
    s.thump(T_END + 0.15, hz=60, vol=0.6, decay=0.14)
    s.bell(T_END + 0.5, 523.25, vol=0.06)
    return s


if __name__ == "__main__":
    render(HERE / "old-man-winter" / "grumpy-reviews.mp4", SECONDS, frame, sound(),
           [0.1, 1.6, 3.4, 4.6, 6.4, 8.6, 9.9, 12.2])
