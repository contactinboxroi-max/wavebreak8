"""Evening Stitch Co. film: "Just one more row" (draft for the owner's eye, 2026-11-14; not posted).

A navy swatch knits itself, stitch by stitch, into the lie every knitter tells: JUST ONE MORE ROW. The
clock runs from 9:04 PM past 1 AM and the room goes dark; a stitch drops unseen; the neck light clicks
on and shows the hole; the rows rip back and knit again in the light. Every stitch is drawn by code.
It is an animation, so it makes no claim about what the real light does beyond "a light on your hands".

Seen on Instagram the same day (keyword "knitting humor", through the owner's Chrome): posts on black
yarn and eyesight, and on "just one more row", so the joke is one this crowd already tells.

Run: python brand/reels/knit_row.py [--sheet]   or   --chart (the film's chart as a picture to post)
"""
import cv2
import numpy as np

from studio import H, RNG, W, Sound, ease, fade, fit, flatten, font, grain, layer, render, words, HERE

SECONDS = 19
CW, RH, COLS, ROWS = 40, 28, 26, 43
X0, CB, CH, PY0 = 20, 1236, 1244, 304        # left edge; canvas y of row 0's bottom; canvas height; canvas top on the page
SPW, SPH = 56, 62
NAVY, CREAM = np.array([0.17, 0.24, 0.44], np.float32), np.array([0.96, 0.92, 0.85], np.float32)
LINEN = np.array([0.91, 0.88, 0.81], np.float32)   # the table the knitting lies on
GLOW, INK, SOFT = (232, 163, 61), (250, 246, 238), (150, 158, 178)
SERIF, SANS, SANS_B = "DMSerifDisplay-Regular.ttf", "Inter-Regular.otf", "Inter-SemiBold.otf"
HOLE_C, HOLE_ROWS = 12, (24, 25, 26, 27)
T_DARK, T_ON, T_RIP, T_AGAIN, T_DONE = 6.0, 9.4, 10.5, 11.9, 16.0

GLYPHS = {
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
}


def chart():
    """The colorwork chart, row 0 at the bottom: three plain rows, then ROW, MORE, ONE, JUST going up."""
    rows = [[0] * COLS for _ in range(3)]
    for word in ("ROW", "MORE", "ONE", "JUST"):
        left = (COLS - (len(word) * 6 - 1)) // 2
        for line in range(6, -1, -1):
            row = [0] * COLS
            for k, ch in enumerate(word):
                for j, bit in enumerate(GLYPHS[ch][line]):
                    row[left + k * 6 + j] = int(bit)
            rows.append(row)
        rows += [[0] * COLS for _ in range(3)]
    return rows


def sprite():
    """One knit stitch, a V of two round strands: how much it covers each pixel, and how lit each pixel is."""
    yy, xx = np.mgrid[0:SPH, 0:SPW].astype(np.float32)
    best_h = np.zeros((SPH, SPW), np.float32)
    alpha = np.zeros((SPH, SPW), np.float32)
    shade = np.zeros((SPH, SPW), np.float32)
    rad = 8.0
    for (ax, ay), (bx, by) in (((28 - 11.2, 9), (28 - 2, 52)), ((28 + 11.2, 9), (28 + 2, 52))):
        vx, vy = bx - ax, by - ay
        length = np.hypot(vx, vy)
        t = np.clip(((xx - ax) * vx + (yy - ay) * vy) / length ** 2, 0, 1)
        d = np.hypot(xx - (ax + t * vx), yy - (ay + t * vy))
        side = (vx * (yy - ay) - vy * (xx - ax)) / length / rad
        height = np.sqrt(np.clip(1 - (d / rad) ** 2, 0, 1))
        a = np.clip((rad - d) / 2.0 + 0.5, 0, 1)
        s = (0.30 + 0.62 * height - 0.10 * side) * (1 + 0.09 * np.sin(2 * np.pi * t * 2.6 + 2.2 * side))
        take = height >= best_h
        shade = np.where(take & (a > 0), s, shade)
        best_h = np.maximum(best_h, height)
        alpha = np.maximum(alpha, a)
    return alpha[..., None], np.clip(shade, 0, 1.1)[..., None]


CHART = chart()
A3, S3 = sprite()
JIT = RNG.uniform(0.93, 1.07, (ROWS, COLS)).astype(np.float32)
SHIFT = RNG.integers(-1, 2, (ROWS, COLS, 2))
CAN = np.zeros((CH, W, 3), np.float32)
STATE = {"n": 0, "take": 0}
ROWS_Y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
WEAVE = cv2.GaussianBlur(RNG.standard_normal((H, W)).astype(np.float32), (0, 0), 1.2)[..., None] * 0.035
PAGE = LINEN * (1.04 - 0.10 * ROWS_Y) * (1 + WEAVE)
LY, LX = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32) * 4


def knit(i, take):
    r, k = divmod(i, COLS)
    c = COLS - 1 - k if r % 2 == 0 else k
    x0, yb = X0 + c * CW, CB - r * RH
    col = CREAM if CHART[r][c] else NAVY
    if take == 1 and c == HOLE_C and r in HOLE_ROWS:   # the dropped stitch: a gap with one loose strand
        CAN[yb - 45:yb - 15, x0:x0 + CW] = (0.015, 0.015, 0.02)
        CAN[yb - 32:yb - 29, x0 - 3:x0 + CW + 3] = col * 0.55
        return
    CAN[yb - 45:yb - (15 if r else -4), x0:x0 + CW] = col * 0.17
    sy, sx = yb - 58 + SHIFT[r, c, 0], x0 - 8 + SHIFT[r, c, 1]
    box = CAN[sy:sy + SPH, sx:sx + SPW]
    box[:] = box * (1 - A3) + col * JIT[r, c] * S3 * A3


def set_count(n, take):
    if take != STATE["take"] or n < STATE["n"]:
        CAN[:] = 0
        STATE.update(n=0, take=take)
    for i in range(STATE["n"], n):
        knit(i, take)
    STATE["n"] = n


def count_at(t):
    """How many stitches are on the fabric at time t, and which take (1 has the dropped stitch)."""
    if t < T_DARK:
        return int(78 + 520 * (t / T_DARK) ** 1.15), 1
    if t < T_RIP:
        return int(598 + 130 * min((t - T_DARK) / 3.3, 1)), 1
    if t < T_AGAIN:
        x = min((t - T_RIP) / 1.2, 1)
        return int(728 - 104 * (3 * x * x - 2 * x ** 3)), 1 if t < T_AGAIN - 0.1 else 2
    return int(624 + 494 * min((t - T_AGAIN) / (T_DONE - T_AGAIN), 1) ** 0.9), 2


def clock(t):
    pts = [(0, 1264), (6, 1420), (9.4, 1498), (10.5, 1502), (12, 1510), (16, 1547), (99, 1547)]
    for (t0, m0), (t1, m1) in zip(pts, pts[1:]):
        if t <= t1:
            m = int(m0 + (m1 - m0) * (t - t0) / (t1 - t0)) % 1440
            return f"{m // 60 % 12 or 12}:{m % 60:02d} {'AM' if m < 720 else 'PM'}"


def frame(t):
    n, take = count_at(t)
    set_count(n, take)
    page = PAGE.copy()
    page[PY0:PY0 + CH] = np.where(CAN.sum(axis=2, keepdims=True) > 0, CAN, page[PY0:PY0 + CH])
    top = (max(n, 1) - 1) // COLS
    ny = PY0 + CB - top * RH - 49                                 # the needle, through the newest loops
    across = np.sin(np.linspace(0.15, np.pi - 0.15, 18, dtype=np.float32))[:, None, None]
    page[ny - 9:ny + 9, 0:1052] = np.array([0.86, 0.66, 0.40], np.float32) * (0.45 + 0.55 * across)

    dark = ease((t - 3.2) / 3.1)
    amb = np.array([1.0, 0.97, 0.90], np.float32) * (1 - dark) + np.array([0.085, 0.10, 0.15], np.float32) * dark
    on = 0.0 if t < T_ON else (0.5 if t < T_ON + 0.07 else 0.15 if t < T_ON + 0.14 else 0.15 + 0.85 * ease((t - T_ON - 0.14) / 0.5))
    wide = ease((t - T_DONE + 0.4) / 1.0)
    cx, cy = 540, (ny + 70) * (1 - wide) + 930 * wide
    if T_ON <= t < T_RIP:
        cx, cy = X0 + HOLE_C * CW + 20, 800                       # the light lands on the hole
    sigma = 400 + 420 * wide
    pool = np.exp(-((LX - cx) ** 2 + (LY - cy) ** 2) / (2 * sigma ** 2))[..., None]
    pool = pool * np.clip((LY - 250) / 200, 0, 1)[..., None]     # the lamp points down: the words above stay readable
    light = amb + on * pool * np.array([1.0, 0.90, 0.72], np.float32)
    page = grain(page * cv2.resize(light, (W, H), interpolation=cv2.INTER_LINEAR))

    over, d = layer()
    card = ease((t - T_DONE - 0.9) / 0.6)
    ink = tuple(int(a + (b - a) * dark) for a, b in zip((31, 42, 68), INK))       # dark words by day, pale by night
    amber = tuple(int(a + (b - a) * dark) for a, b in zip((168, 104, 16), GLOW))
    a, dy = fade(t, -0.3, 3.0)
    words(d, "Every knitter's", font(SERIF, 128), 560, ink, a, dy)                 # the hook, big, from the first frame
    words(d, "favorite lie:", font(SERIF, 128), 710, amber, a, dy)
    lines = [(3.4, T_DARK, "It gets late."),
             (T_DARK + 0.2, T_ON - 0.1, "Dark yarn. One lamp. Good luck."), (T_ON + 0.15, T_RIP, "Oh no."),
             (T_RIP + 0.05, T_AGAIN - 0.1, "Rip it back."), (T_AGAIN + 0.1, T_DONE + 0.9, "Okay. Just one more.")]
    for start, stop, line in lines:
        if start <= t < stop + 0.3:
            a, dy = fade(t, start, stop)
            words(d, line, fit(SERIF, 74, line, 1000), 105, ink, a * (1 - card), dy)
    words(d, clock(t), font(SANS_B, 56), 212, amber, 1 - card)
    if T_ON + 0.1 < t < T_RIP + 0.2:                               # a ring round the dropped stitch
        a, _ = fade(t, T_ON + 0.15, T_RIP)
        d.ellipse((X0 + HOLE_C * CW + 20 - 70, 800 - 92, X0 + HOLE_C * CW + 20 + 70, 800 + 92), outline=GLOW + (int(255 * a),), width=6)
    if card > 0:
        d.rectangle((0, 0, W, H), fill=(14, 19, 34, int(205 * card)))
        a, dy = fade(t, T_DONE + 1.1)
        words(d, "Evening Stitch Co.", font(SERIF, 96), 760, INK, a, dy)
        a, dy = fade(t, T_DONE + 1.4)
        words(d, "A small light for your hands.", font(SANS, 48), 900, INK, a, dy)
        words(d, "For one more row.", font(SERIF, 66), 990, GLOW, a, dy)
    return flatten(page, over)


def sound():
    s = Sound(SECONDS)
    s.pad(0, 6.6, (146.83, 220.0, 293.66), vol=0.018, attack=0.6, release=2.0)
    last = count_at(0)[0]
    for i in range(1, SECONDS * 30):
        n = count_at(i / 30)[0]
        if n // 7 != last // 7:   # a needle click every few stitches, quicker on the way back down
            s.tick(i / 30 + RNG.uniform(0, 0.02), hz=RNG.uniform(1700, 2500) * (1.5 if n < last else 1), vol=0.06)
        last = n
    s.thump(T_ON, hz=120, vol=0.25, decay=0.02)
    s.tick(T_ON, hz=1900, vol=0.35, decay=0.006)
    s.bell(T_ON + 0.3, 392.0, vol=0.07, decay=0.35)               # two falling notes: oh no
    s.bell(T_ON + 0.55, 311.13, vol=0.07, decay=0.5)
    s.hiss(T_RIP, T_AGAIN - 0.2, vol=0.07, smooth=4)
    s.pad(T_AGAIN, SECONDS, (146.83, 220.0, 293.66, 369.99), vol=0.03, attack=1.0, release=1.4)
    for at, hz in ((T_DONE, 587.33), (T_DONE + 0.3, 739.99), (T_DONE + 0.6, 880.0), (T_DONE + 1.1, 1174.66)):
        s.bell(at, hz)
    return s


def chart_picture():
    """The film's chart as a picture knitters can save. Nobody has knitted it yet, and it says so."""
    from PIL import Image, ImageDraw
    from studio import REPO
    cell, top = 27, 104
    left = (1080 - COLS * cell) // 2
    im = Image.new("RGB", (1080, 1350), (250, 246, 238))
    d = ImageDraw.Draw(im)
    navy, line = (31, 42, 68), (170, 174, 186)
    words(d, "Just one more row", font(SERIF, 56), 22, navy)
    for r in range(ROWS):
        for c in range(COLS):
            x, y = left + c * cell, top + (ROWS - 1 - r) * cell
            d.rectangle((x, y, x + cell, y + cell), fill=navy if CHART[r][c] else (255, 255, 255), outline=line)
        if r == 0 or (r + 1) % 5 == 0:
            d.text((left + COLS * cell + 10, top + (ROWS - 1 - r) * cell + 3), str(r + 1), font=font(SANS, 20), fill=navy)
    for c in range(COLS):
        n = COLS - c                                    # stitches are counted from the right
        if n == 1 or n % 5 == 0:
            d.text((left + c * cell + 5, top + ROWS * cell + 6), str(n), font=font(SANS, 20), fill=navy)
    for k in range(0, COLS + 1, 5):                     # a heavier line every five stitches and rows
        x = left + (COLS - k) * cell
        d.line((x, top, x, top + ROWS * cell), fill=navy, width=2)
    for k in range(0, ROWS + 1, 5):
        y = top + (ROWS - k) * cell
        d.line((left, y, left + COLS * cell, y), fill=navy, width=2)
    d.rectangle((left, top, left + COLS * cell, top + ROWS * cell), outline=navy, width=3)
    words(d, "26 stitches by 43 rows. Read from the bottom up. Filled square: your second color.", font(SANS, 24), 1296, navy)
    words(d, "Not test knitted yet: swatch first.  Evening Stitch Co.", font(SANS, 22), 1326, (110, 118, 140))
    out = REPO / "brand/posts/evening-stitch/chart-just-one-more-row.png"
    im.save(out)
    print(out)


if __name__ == "__main__":
    import sys
    if "--chart" in sys.argv:
        sys.exit(chart_picture())
    render(HERE / "evening-stitch" / "just-one-more-row.mp4", SECONDS, frame, sound(),
           [0.1, 2.9, 5.6, 8.9, 9.9, 11.2, 14.5, 18.4])
