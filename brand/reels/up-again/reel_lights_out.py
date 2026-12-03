"""Up Again film "lights-out": experts/brands/up-again/pieces/lights-out/. One variable against stubborn-dog: the
chain of questions after 2.6 s. The opening is stubborn-dog's (the same picture and words, redrawn with new pencil
lines so it is not a repost); then the question grows instead of shrinking: she goes to bed, the lights go out, and he
is left on the floor in the dark (will he sleep alone tonight?); he looks up at her, sighs, and his eye finds the steps
(will he give in?); he climbs them in the dark and lies down against her; "His idea, obviously."; the same last card.
The climb, the bed and the close are stubborn-dog's own drawings, at the same story times, so the length is the same.

    python brand/reels/up-again/reel_lights_out.py              the cut (15 s), checked, 4-cut.md written
    python brand/reels/up-again/reel_lights_out.py --at 3.0 5.0 frames of the cut, as PNGs
    --piece=lights-out-plan | --piece=lights-out-proud   the same film with other opening words (the next test)
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio import FPS, REPO, W, H, caption  # noqa: E402
import sketch  # noqa: E402
from sketch import INK, ellipse  # noqa: E402
import reel_stubborn_dog as sd  # noqa: E402
from reel_stubborn_dog import (P, smooth, keys, GRAIN, SKIN, SLEEVE, PEN_ARM, opening_room, body_front, face, arm, tail_shape, A_DOG, A_S, BX, MATTRESS, DB,  # noqa: E402
                               NAVY, SHEET, WALLC, COAT, PEN_DOG, PEN_BLANKET, PEN_BED, PEN_STEPS, GREY_RISER, GREY_TREAD,
                               WOOD, FLOORC, RUST, BED_LEN, T_FLOP, T_LINE, T_UP, T_GO, T_STOP, GAIT, CYCLE, track, rot)

HERE = Path(__file__).parent
MUSIC_GENTLE = REPO / "reels/music/mixkit-wedding-01-657.mp3"
# The opening words are the variable of the next test (owner "Yes", 2026-12-03): each version changes only the second
# line of the first 2.6 s, and is redrawn with its own pencil lines so no two films share a frame.
VARIANTS = {"lights-out": ("He does not accept help.", 500),
            "lights-out-plan": ("He has a plan.", 600),
            "lights-out-proud": ("And very proud.", 700),
            "still-jumps": ("He still tries to jump.", 800),
            "stopped-asking": ("He stopped asking to come up.", 900)}
PIECE = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--piece=")), "lights-out")
LINE2, SEED_SHIFT = VARIANTS[PIECE]
# The feeling test (owner "Go", 2026-12-03): against the pride films above, the opening picture (0 to 2.6 s), its words,
# the last line and the music change together; everything from 2.6 s on is the same code.
FEELING = {"still-jumps": "worry", "stopped-asking": "guilt"}.get(PIECE, "pride")
LAST_LINE = {"worry": "No more jumping.", "guilt": "Back in his spot."}.get(FEELING, "His idea, obviously.")
OUT = REPO / "footage/upagain" / PIECE


class _Page(sketch.Page):
    """The same drawings with new pencil lines: every page's seed moved, so no frame repeats stubborn-dog's."""
    def __init__(self, w, h, seed=0, **k):
        super().__init__(w, h, seed=seed + SEED_SHIFT, **k)


sd.Page = _Page
Page = _Page

HAIR, HAIR_PEN, HAIR_MOON = (104, 70, 50), (60, 40, 30), (150, 112, 86)
LIT_BLANKET = (74, 88, 112)


# ---------------------------------------------------------------- her, asleep, her back to you
def her_front(pg, book=None):
    """In the opening's view: she lies on her side under the navy blanket, the back of her head on the left pillow,
    her arm (the same knitted sleeve as the hands that tried to lift him) out over the covers. book: 0 to 1, how far
    the page she is turning has gone, and her arm is up holding a book (stopped-asking's opening); None, no book."""
    top = sd.ob(0, 28, sd.BED_IN)[1]
    hc = P(282, top - 148)
    pg.pen = HAIR_PEN
    bun = [tuple(p) for p in ellipse(hc[0] - 52, hc[1] - 50, 30, 26, 0, 10)]
    pg.wash(bun, HAIR, edge_dark=0.85)
    pg.ink(bun, closed=True, width=3.0)
    head = [tuple(p) for p in ellipse(hc[0], hc[1], 80, 70, -6, 14)]
    pg.wash(head, HAIR, edge_dark=0.85)
    pg.ink(head, closed=True, width=3.6)
    for a, b in (((-50, -40), (-6, 10)), ((-20, -62), (20, -4)), ((14, -64), (40, -10)), ((44, -50), (58, -8)), ((-66, -10), (-30, 30))):
        pg.ink([hc + P(*a), hc + P(*b)], width=2.0, passes=1, alpha=170, breaks=0)
    ear = [tuple(p) for p in ellipse(hc[0] + 74, hc[1] + 10, 13, 20, 10, 8)]
    pg.wash(ear, SKIN, edge_dark=0.9, bloom=False)
    pg.ink(ear, closed=True, width=2.2, passes=1, breaks=0)
    mound = [P(120, top - 4), P(128, top - 70), P(170, top - 100), P(236, top - 96), P(300, top - 118), P(380, top - 150),
             P(460, top - 136), P(520, top - 104), P(560, top - 70), P(566, top - 4)]
    pg.wash(mound, LIT_BLANKET, edge_dark=0.85)
    pg.pen = PEN_BLANKET
    pg.ink(mound[1:9], width=3.6)
    for a, b, c in (((200, top - 70), (260, top - 54), (330, top - 60)), ((420, top - 100), (470, top - 70), (500, top - 30))):
        pg.ink([P(*a), P(*b), P(*c)], width=1.8, passes=1, alpha=140)
    if book is not None:
        reading(pg, top, book)
        return
    path = [P(380, top - 144), P(430, top - 118), P(470, top - 80), P(498, top - 44)]   # her arm, out over the covers
    from sketch import spline, _normals
    c = spline(path)
    n = _normals(c)
    w = np.linspace(19, 15, len(c))[:, None]
    i0 = int(0.62 * len(c))
    left, right = c + n * w, c - n * w
    pg.pen = PEN_ARM
    pg.wash(list(left[:i0 + 1]) + list(right[:i0 + 1][::-1]), SLEEVE, smooth=False)
    pg.wash(list(left[i0:]) + list(right[i0:][::-1]) + [], SKIN, smooth=False)
    pg.ink(left, width=2.8, smooth=False)
    pg.ink(right, width=2.8, smooth=False)
    for f in (0.15, 0.3, 0.45):
        i = int(f * (len(c) - 1))
        pg.ink([c[i] + n[i] * w[i] * 0.85, c[i] - n[i] * w[i] * 0.85], width=1.2, passes=1, alpha=120)
    pg.ink([c[i0] + n[i0] * w[i0] * 1.15, c[i0] - n[i0] * w[i0] * 1.15], width=3.6, passes=1)
    hand = [tuple(p) for p in ellipse(c[-1][0] + 8, c[-1][1] + 12, 24, 16, 60, 10)]
    pg.wash(hand, SKIN, edge_dark=0.9)
    pg.ink(hand, closed=True, width=2.6, breaks=0)


def reading(pg, top, turn):
    """Her arm up from the covers, holding an open book beside her head, its cover toward you; a page turning."""
    from sketch import spline, _normals
    path = [P(390, top - 140), P(440, top - 190), P(470, top - 250), P(482, top - 292)]
    c = spline(path)
    n = _normals(c)
    w = np.linspace(19, 15, len(c))[:, None]
    i0 = int(0.62 * len(c))
    left, right = c + n * w, c - n * w
    pg.pen = PEN_ARM
    pg.wash(list(left[:i0 + 1]) + list(right[:i0 + 1][::-1]), SLEEVE, smooth=False)
    pg.wash(list(left[i0:]) + list(right[i0:][::-1]), SKIN, smooth=False)
    pg.ink(left, width=2.8, smooth=False)
    pg.ink(right, width=2.8, smooth=False)
    spine = P(486, top - 300)                                               # the book, open toward her
    lc = [spine, P(392, top - 334), P(386, top - 446), spine + P(0, -118)]
    rc = [spine, P(572, top - 330), P(580, top - 442), spine + P(0, -118)]
    pg.pen = (90, 50, 36)
    for cov in (lc, rc):
        pg.wash(cov, (156, 64, 52), smooth=False, edge_dark=0.85)
        pg.ink(cov, closed=True, smooth=False, width=3.0)
    pg.ink([spine, spine + P(0, -118)], width=3.4, smooth=False, passes=1)
    if 0 < turn < 1:                                                        # the page, going over
        x = 572 - 180 * turn
        pg.pen = (120, 110, 100)
        pg_ = [spine, P(x, top - 328 + 8 * np.sin(np.pi * turn)), P(x + 4, top - 440), spine + P(0, -118)]
        pg.wash(pg_, (250, 248, 240), smooth=False, edge_dark=0.95, bloom=False)
        pg.ink(pg_, closed=True, smooth=False, width=2.0, passes=1)
    hand = [tuple(p) for p in ellipse(c[-1][0] + 2, c[-1][1] - 4, 22, 17, -30, 10)]
    pg.pen = PEN_ARM
    pg.wash(hand, SKIN, edge_dark=0.9)
    pg.ink(hand, closed=True, width=2.6, breaks=0)


def her_side(pg, cam):
    """In the side view of the bed: her shape under the navy blanket, lying on her side with her back to you, knees
    drawn up; the back of her head on the pillow, out of the covers."""
    o = P(-cam[0], -cam[1])
    base = MATTRESS + DB[1] * 0.45
    right = BX + BED_LEN
    yb = MATTRESS + DB[1] * 0.3
    hump = [(290, 60), (300, -10), (340, -90), (420, -140), (520, -150), (610, -120), (700, -170), (800, -232), (900, -236),
            (990, -190), (1060, -200), (1120, -214), (1170, -180), (1196, -120), (1200, 60)]
    shape = [P(BX + x, base + y) + o for x, y in hump]
    pg.wash(shape, NAVY, edge_dark=0.82)
    rim = [P(BX + x, base + y) + o for x, y in hump[1:14]]
    rim2 = [P(BX + x + 6, base + y + 22) + o for x, y in hump[1:14]][::-1]
    pg.wash(rim + rim2, LIT_BLANKET, smooth=True, edge_dark=0.95, bloom=False, shift=(0, 0))
    pg.pen = PEN_BLANKET
    pg.ink(rim, width=3.6)
    for x0, x1, y in ((380, 520, -90), (720, 880, -170), (980, 1120, -150)):     # the cloth over her
        pg.ink([P(BX + x0, base + y) + o, P(BX + (x0 + x1) / 2, base + y + 24) + o, P(BX + x1, base + y + 6) + o], width=1.8, passes=1, alpha=140)
    hc = P(BX + 1262, yb - 118) + o                                              # the back of her head, on the pillow
    pg.pen = HAIR_PEN
    bun = [P(*p) for p in ellipse(hc[0] + 40, hc[1] - 62, 30, 26, 0, 10)]
    pg.wash(bun, HAIR_MOON, edge_dark=0.85)
    pg.ink(bun, closed=True, width=3.0)
    hd = [P(*p) for p in ellipse(hc[0], hc[1], 76, 68, 10, 14)]
    pg.wash(hd, HAIR_MOON, edge_dark=0.85)
    pg.ink(hd, closed=True, width=3.6)
    for a, b in (((-40, -50), (0, 0)), ((-6, -60), (30, -10)), ((30, -50), (54, -14)), ((-60, -10), (-24, 30))):
        pg.ink([hc + P(*a), hc + P(*b)], width=2.0, passes=1, alpha=170, breaks=0)
    pg.pen = PEN_BLANKET
    collar = [hc + P(-80, 40), hc + P(-30, 64), hc + P(40, 66), hc + P(90, 48)]     # the blanket tucked up to her neck
    pg.ink(collar, width=3.4)


_bed = sd.bed


def bed_with_her(pg, cam):
    _bed(pg, cam)
    her_side(pg, cam)


sd.bed = bed_with_her


# ---------------------------------------------------------------- the dark
NIGHT = np.array([0.46, 0.53, 0.78], np.float32)


def dark(img, k, spots=((540, 960, 900),)):
    """The lamp is off: the picture goes to moonlight blue, a little lighter where the light falls (pixel spots)."""
    if k <= 0:
        return img
    a = np.asarray(img, np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    lift = np.zeros((H, W), np.float32)
    for sp in spots:
        cx, cy, r = sp[:3]
        g = sp[3] if len(sp) > 3 else 1.0
        lift = np.maximum(lift, g * np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r)))
    m = NIGHT[None, None, :] * (0.78 + 0.34 * lift[..., None])
    d = a * m + 6
    return np.clip(a * (1 - k) + d * k, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- the story
#   A    0.0  stubborn-dog's opening: her hands try to lift him; nose up; "He's 15." / "He does not accept help."
#   L    2.6  the same view, later: she is in bed, her back to you; click, the lamp goes out; he is left on the floor in
#             the dark, looking up at her; his eyes go heavy; the camera comes in on him
#   C    5.2  close, in the dark: he looks up at the bed, a long sigh, then his eye slides to the step beside him
#   E    6.4  up the four steps in the dark (stubborn-dog's climb)
#   F    9.2  onto the bed; he lies down against her; "His idea, obviously."
#   G   11.4  close: chin on his paws, against her; one eye opens at you
#   END 12.7  a buyer's own photo of the same steps, "Link in bio"
STORY = [("A", 0.0), ("L", 2.6), ("C", 5.2), ("E", 6.4), ("F", 9.2), ("G", 11.4), ("END", 12.7)]
SEGS = [(0.0, 15.0)]
T_CLICK = 3.2


def shot_of(st):
    name = STORY[0][0]
    for n, t0 in STORY:
        if st >= t0:
            name = n
    return name


def start_of(name):
    return dict(STORY)[name]


def body_pose(pg, c, s, sink=0.0, paw=0.0, paw2=0.0):
    """body_front, crouched or asking: sink (pixels) lowers his face and chest while his paws stay on the floor (below
    0, he rises); paw and paw2 (body units) lift the front paw on your left and on your right off the floor."""
    pg.pen = PEN_DOG
    k = 1 - sink / (512 * s)

    def F(*pts):
        return [c + P(x * s, y * s * k) for x, y in pts]
    tail_shape(pg, F((-250, 520), (-300, 506), (-344, 474), (-358, 436)), w=9 * s)
    haunch = F(*[tuple(p) for p in ellipse(-150, 400, 118, 132, 0, 12)])
    pg.wash(haunch, COAT)
    pg.ink(haunch, closed=True, width=4.2)
    hind = F(*[tuple(p) for p in ellipse(-206, 522, 62, 24, 0, 10)])
    pg.wash(hind, COAT)
    pg.ink(hind, closed=True, width=3.6, breaks=0)
    chest = F((-104, 40), (-136, 180), (-146, 340), (-122, 470), (-40, 500), (60, 500), (128, 470), (146, 340), (132, 180), (100, 40))
    pg.wash(chest, COAT)
    pg.wash(F((-60, 120), (40, 110), (70, 280), (0, 360), (-70, 280)), (234, 208, 168), shift=(3, 2), bloom=False, edge_dark=0.95)
    pg.ink(chest[:5], width=4.4)
    pg.ink(chest[5:], width=4.4)
    for x in (-70, 66):
        up = paw if x < 0 else paw2
        legp = F((x - 36, 300), (x + 36, 300), (x + 32 + 0.3 * up, 500 - up), (x - 32 + 0.3 * up, 500 - up))
        pg.wash(legp, COAT, smooth=False)
        pg.ink([legp[0], legp[3]], width=3.6, smooth=False)
        pg.ink([legp[1], legp[2]], width=3.6, smooth=False)
        paw_ = F(*[tuple(p) for p in ellipse(x + 4 + 0.3 * up, 512 - up, 52, 26, -14 * up / 60, 10)])
        pg.wash(paw_, COAT)
        pg.ink(paw_, closed=True, width=3.6, breaks=0)
        for kk in (-1, 0, 1):
            pg.ink(F((x + 4 + 0.3 * up + kk * 17, 496 - up), (x + 4 + 0.3 * up + kk * 17, 512 - up)), width=1.8, passes=1, breaks=0)
    band_top = F((-104, 70), (0, 96), (104, 72))
    band_bot = F((-108, 100), (0, 128), (108, 102))
    pg.wash(band_top + band_bot[::-1], RUST)
    pg.ink(band_top, width=3.0, passes=1)
    pg.ink(band_bot, width=3.0, passes=1)


def opening_page(st):
    """The pride opening's own view and slow push, so the three feelings open on the same camera."""
    return Page(W, H, seed=11, boil=int(round(st * 12)), grain=GRAIN, view=(540, 960 - 30 * smooth(st / 2.6), 1.0 + 0.04 * smooth(st / 2.6)))


def open_worry(st):
    """Worry: at bedtime he is crouched on the floor at the foot of the bed, staring up at the top of it, his rear
    wiggling, a dashed line showing the jump he means to make; he springs, his front paws come up, and her hand catches
    him under the chest and sets him back down before his hind paws leave the floor; he looks at her hand and sits.
    No fall, no jump, no pain."""
    pg = opening_page(st)
    opening_room(pg)
    held = smooth((st - 0.85) / 0.15)                                     # her hand has him
    sink = keys(st, [(0.0, 70), (0.35, 84), (0.6, 84), (0.82, -60), (0.95, -60), (1.4, 0)])
    paws = keys(st, [(0.0, 0), (0.6, 0), (0.82, 110), (0.95, 110), (1.4, 0)])
    wig = 6 * np.sin(st * 16) if st < 0.6 else 0.0
    c = A_DOG + P(wig, sink)
    k = 1 - sink / (512 * A_S)
    pg.wash(ellipse(A_DOG[0] - 30, 1660, 250, 30, 0, 12), (214, 202, 186), amp=2.0, shift=(0, 0), edge_dark=0, bloom=False)
    body_pose(pg, c, A_S, sink=sink, paw=paws, paw2=paws)
    eager = held < 0.5
    tilt = keys(st, [(0.0, -22), (0.95, -22), (1.35, 2), (2.2, -10)])
    look = (keys(st, [(0.0, 0.2), (0.95, 0.2), (1.15, -0.9), (1.9, -0.9), (2.3, -0.2)]),
            keys(st, [(0.0, -1.0), (0.95, -1.0), (1.15, 0.7), (1.9, 0.7), (2.3, -1.0)]))
    face(pg, c, A_S, tilt, near="open", far="open", look=look,
         brow=(1.0, 1.0) if eager else (0.4, 0.2), mouth="shut", ears=keys(st, [(0.0, 3.0), (0.95, 3.0), (1.4, -5.0), (2.3, 0.0)]))
    pg.pen = INK
    if st < 1.0:                                                         # the jump he has in mind, up onto the bed
        p0, p1, p2 = c + P(10, -130), P(c[0] - 40, 600), P(c[0] - 150, 960)
        al = int(240 * (1 - smooth((st - 0.8) / 0.2)))

        def bez(a):
            return (1 - a) ** 2 * p0 + 2 * a * (1 - a) * p1 + a * a * p2
        for i in range(11):                                              # white dashes, edged, so they read on the navy
            q0, q1 = bez(i / 11), bez((i + 0.55) / 11)
            pg.ink([q0, q1], width=15.0, passes=1, breaks=0, alpha=al, colour=(40, 40, 56), smooth=False)
            pg.ink([q0, q1], width=9.0, passes=1, breaks=0, alpha=al, colour=(252, 250, 244), smooth=False)
        tip = bez(1.0)
        d = (tip - bez(0.92)) / np.linalg.norm(tip - bez(0.92))
        nrm = P(-d[1], d[0])
        head_ = [tip + d * 18, tip - d * 50 + nrm * 34, tip - d * 50 - nrm * 34]
        pg.wash(head_, (252, 250, 244), smooth=False, edge_dark=0, bloom=False, shift=(0, 0))
        pg.ink(head_, closed=True, width=3.0, passes=1, breaks=0, colour=(40, 40, 56), smooth=False, alpha=al)
    if st < 0.6:                                                         # the wiggle, both sides of his rear
        h = c + P(-150 * A_S, 330 * A_S)
        for a, b in (((-110, -40), (-140, 0)), ((-118, 10), (-150, 50)), ((150, -40), (180, 0)), ((158, 10), (190, 50))):
            pg.ink([h + P(*a), h + P(*b)], width=3.6, passes=1, breaks=0)
    if 0.62 < st < 0.95:                                                 # up he springs: lines under his front paws
        for x in (-70, 66):
            y0 = c[1] + (512 - 110) * A_S * k + 40
            pg.ink([P(c[0] + x * A_S, y0), P(c[0] + x * A_S, y0 + 50)], width=2.8, passes=1, breaks=0)
    hand_in = smooth((st - 0.5) / 0.3) * (1 - smooth((st - 1.9) / 0.5))
    if hand_in > 0.01:
        near = [P(-260, 1160), P(-110, 1250), P(40, 1330), P(150, 1390), P(212, 1420)]
        to = P(c[0] - 42 - 212, c[1] + 182 * A_S * k - 1420)             # the hand at his chest, moving with him
        away = P(-520, -60) * (1 - hand_in)
        arm(pg, [p + to + away for p in near], width=88, wrist=60, thumb=-1)
    return pg.image()


def open_guilt(st):
    """Guilt: at bedtime she reads in bed with her back to you; he sits on the floor below and looks up at her; he
    starts to lift a paw to ask, then puts it down and looks at the floor, and does not ask; she turns a page."""
    pg = opening_page(st)
    opening_room(pg)
    her_front(pg, book=smooth((st - 1.6) / 0.45) if st < 2.05 else 0.0)
    pg.wash(ellipse(A_DOG[0] - 30, 1660, 250, 30, 0, 12), (214, 202, 186), amp=2.0, shift=(0, 0), edge_dark=0, bloom=False)
    paw = keys(st, [(0.0, 0), (0.35, 0), (0.7, 110), (1.05, 110), (1.4, 0)])
    body_pose(pg, A_DOG, A_S, paw=paw)
    down = keys(st, [(0.0, 0), (1.05, 0), (1.4, 1), (2.0, 1), (2.45, 0)])
    tilt = -12 + 20 * down
    look = (-0.2 + 0.3 * down, -1.0 + 1.6 * down)
    face(pg, A_DOG, A_S, tilt, near="half" if 1.2 < st < 2.1 else "open", far="half" if 1.2 < st < 2.1 else "open",
         look=look, brow=(0.9 - 0.6 * down, 0.9 - 0.6 * down), mouth="shut", ears=-7 * down)
    return pg.image()


def shot_A(st):
    if FEELING == "worry":
        return open_worry(st)
    if FEELING == "guilt":
        return open_guilt(st)
    return sd.shot_A(st)


def shot_L(st):
    tau = st - start_of("L")
    push = smooth((tau - 0.65) / 1.5)
    view = (540 - 120 * push, 930 + 190 * push, 1.04 + 0.24 * push)
    pg = Page(W, H, seed=12, boil=int(round(st * 12)), grain=GRAIN, view=view)
    opening_room(pg)
    her_front(pg)
    pg.wash(ellipse(A_DOG[0] - 30, 1660, 250, 30, 0, 12), (214, 202, 186), amp=2.0, shift=(0, 0), edge_dark=0, bloom=False)
    body_front(pg, A_DOG, A_S)
    heavy = tau > 1.0
    tilt = keys(tau, [(0.0, -12), (1.1, -12), (1.6, -2)])                 # looking up at her, then his head goes down
    look = (keys(tau, [(0.0, -0.2), (1.1, -0.2), (1.6, -0.1)]), keys(tau, [(0.0, -1.0), (1.1, -1.0), (1.6, -0.3)]))
    face(pg, A_DOG, A_S, tilt, near="half" if heavy else "open", far="half" if heavy else "open", look=look,
         brow=(0.7, 0.7), mouth="shut", ears=keys(tau, [(0.9, 0.0), (1.4, -7.0)]))
    if tau > 0.8:                                                            # she is asleep
        pg.pen = INK
        top = sd.ob(0, 28, sd.BED_IN)[1]
        for i, (zx, zy, s) in enumerate(((380, top - 262, 30), (430, top - 330, 40))):
            if tau > 0.8 + 0.25 * i:
                pg.ink([P(zx, zy), P(zx + s, zy), P(zx, zy + s), P(zx + s, zy + s)], width=3.6, passes=1, smooth=False, breaks=0)
    img = pg.image()
    k = smooth((st - T_CLICK) / 0.12)
    return dark(img, k, spots=((340, 1180, 520), (900, 520, 360), (330, 840, 300)))


def shot_C(st):
    """Close, in the dark: he looks up at the bed; a sigh; his eye slides to the step beside him; a brow goes up."""
    tau = st - start_of("C")
    pg = Page(W, H, seed=22, boil=int(round(st * 12)), grain=GRAIN, view=(70, 20, 3.1))
    pg.wash([P(-400, -600), P(400, -600), P(400, 150), P(-400, 150)], WALLC, smooth=False, cover=False, edge_dark=0, bloom=False)
    pg.wash([P(-400, 150), P(400, 150), P(400, 600), P(-400, 600)], FLOORC, smooth=False, cover=False, edge_dark=0, bloom=False, shift=(0, 0))
    pg.wash([P(-400, 128), P(400, 128), P(400, 150), P(-400, 150)], (242, 240, 234), smooth=False, cover=False, edge_dark=0, bloom=False, shift=(0, 0))
    pg.ink([P(-400, 128), P(400, 128)], width=2.0, passes=1, alpha=150, smooth=False)
    pg.ink([P(-400, 150), P(400, 150)], width=2.4, passes=1, alpha=180, smooth=False)
    pg.pen = PEN_STEPS                                                   # the bottom step, beside him, tag and all
    riser = [P(96, 60), P(278, 60), P(278, 420), P(96, 420)]
    tread = [P(96, 60), P(278, 60), P(248, 36), P(66, 36)]
    pg.wash(riser, GREY_RISER, smooth=False)
    pg.wash(tread, GREY_TREAD, smooth=False)
    for y in range(86, 420, 30):
        pg.ink([P(104, y), P(274, y)], width=1.4, passes=1, alpha=110, smooth=False)
    tag = [P(236, 362), P(258, 362), P(258, 390), P(236, 390)]
    pg.wash(tag, WOOD, smooth=False, shift=(1, 1), bloom=False)
    pg.ink(tag, closed=True, smooth=False, width=1.8, passes=1, breaks=0)
    pg.ink(riser, closed=True, smooth=False, width=3.4)
    pg.ink(tread, closed=True, smooth=False, width=3.0)
    pg.pen = PEN_DOG
    c = P(-30, -30)
    tilt = keys(tau, [(0.0, -20), (0.42, -20), (0.62, -6), (0.9, -10)])     # up at the bed; the sigh drops it
    chest = rot([c + P(x, y) for x, y in ((-96, 40), (-118, 200), (-132, 460), (150, 460), (130, 200), (96, 50))], c, tilt * 0.3)
    pg.wash(chest, COAT)
    pg.ink(chest[:3], width=4.2)
    pg.ink(chest[3:], width=4.2)
    band_top = rot([c + P(x, y) for x, y in ((-104, 96), (0, 122), (110, 100))], c, tilt * 0.3)
    band_bot = rot([c + P(x, y) for x, y in ((-106, 124), (0, 152), (112, 128))], c, tilt * 0.3)
    pg.wash(band_top + band_bot[::-1], RUST)
    pg.ink(band_top, width=3.0, passes=1)
    pg.ink(band_bot, width=3.0, passes=1)
    sigh = 0.45 < tau < 0.66
    eyes = "shut" if sigh else "half"
    look = (keys(tau, [(0.0, -0.3), (0.7, -0.3), (0.82, 1.0)]), keys(tau, [(0.0, -1.0), (0.7, -1.0), (0.82, 0.25)]))
    brow = (keys(tau, [(0.0, 0.6), (0.7, 0.3), (0.95, 1.0)]), keys(tau, [(0.0, 0.6), (0.7, 0.3)]))
    face(pg, c, 1.0, tilt, near=eyes, far=eyes if tau < 0.7 else "shut", look=look, brow=brow, mouth="shut",
         ears=keys(tau, [(0.9, 0), (1.0, 4), (1.1, 0)]))
    if 0.5 < tau < 0.85:                                                   # the sigh, out of his nose
        pg.pen = INK
        n = c + P(96, 52)
        for a, b in (((0, 0), (40, 10)), ((4, 18), (44, 34))):
            pg.ink([n + P(*a), n + P(*b)], width=3.0, passes=1, breaks=0)
    return dark(pg.image(), 1.0, spots=((930, 1400, 330, 2.2), (380, 800, 560, 1.7)))


def shot_E(st):
    return dark(sd.shot_E(st), 1.0, spots=((540, 900, 620),))


def shot_F(st):
    """Onto the bed in the dark, then he lies down against her; the camera back far enough to see her on the pillow."""
    tau = st - start_of("F")
    pg = sd.scene(st, (BX + 700, MATTRESS - 330, 0.64 + 0.03 * smooth(tau / 2.2)))
    if st < T_FLOP:
        sd.walking_dog(pg, st)
    else:
        off = sd.depth(sd.U_END)
        x, y = sd.U_END + 50 + off[0], MATTRESS + off[1]
        wag = 14 * np.sin((st - T_FLOP) * 10) * np.exp(-(st - T_FLOP) * 1.2)
        sd.dog_lying(pg, x, y, eyes="shut", mouth="smile", tail_wag=wag)
    return dark(pg.image(), 1.0, spots=((420, 1000, 520), (760, 900, 420), (640, 500, 260), (900, 880, 220)))


def shot_G(st):
    """Close: chin on his paws on the blanket, his back against her; one eye opens at you."""
    tau = st - start_of("G")
    pg = Page(W, H, seed=31, boil=int(round(st * 12)), grain=GRAIN, view=(0, 0, 2.6))
    pg.wash([P(-400, -600), P(400, -600), P(400, 30), P(-400, 30)], WALLC, smooth=False, cover=False, edge_dark=0, bloom=False)
    pg.wash([P(-400, 10), P(400, 10), P(400, 110), P(-400, 110)], SHEET, smooth=False, cover=False, edge_dark=0, shift=(0, 0))
    pg.pen = PEN_BED
    pg.ink([P(-400, 12), P(400, 8)], width=2.4, passes=1, smooth=False)
    pg.pen = PEN_BLANKET                                                   # her, under the blanket, just behind him
    her = [P(-420, 40), P(-300, -60), P(-120, -110), P(80, -150), P(260, -170), P(420, -190), P(420, 120), P(-420, 120)]
    pg.wash(her, NAVY, edge_dark=0.82)
    pg.ink(her[:7], width=3.4)
    for x0, x1, y in ((-250, -100, -40), (40, 200, -100), (240, 380, -130)):
        pg.ink([P(x0, y), P((x0 + x1) / 2, y - 16), P(x1, y + 4)], width=1.8, passes=1, alpha=140)
    pg.pen = PEN_DOG
    c = P(30, -30)
    body = [P(-60, 60), P(-150, -20), P(-300, -10), P(-420, 60), P(-420, 200), P(-40, 200)]
    pg.wash(body, COAT)
    pg.ink(body[:4], width=4.4)
    pg.wash([P(-400, 110), P(400, 110), P(400, 600), P(-400, 600)], NAVY, smooth=False, cover=True, edge_dark=0.85)
    pg.pen = PEN_BLANKET
    for x0, x1, y in ((-380, -200, 170), (-120, 60, 240), (120, 330, 190), (-300, -60, 330), (80, 360, 360)):
        pg.ink([P(x0, y), P((x0 + x1) / 2, y - 24), P(x1, y + 6)], width=2.0, passes=1, alpha=150)
    pg.pen = PEN_DOG
    for cx, cy, rx in ((-34, 128, 60), (92, 122, 54)):                     # his paws, under his chin
        paw = [tuple(p) for p in ellipse(cx, cy, rx, 28, -4, 10)]
        pg.wash(paw, COAT)
        pg.ink(paw, closed=True, width=3.6)
        for k in (-1, 0, 1):
            pg.ink([P(cx + rx * 0.55 + k * 2, cy - 10 + k * 12), P(cx + rx * 0.85, cy - 8 + k * 12)], width=1.8, passes=1, breaks=0)
    near = "happy" if tau < 0.35 else "half"
    brow = (keys(tau, [(0.35, 0.0), (0.45, 1.0)]), 0.0)
    face(pg, c, 1.0, 9, near=near, far="happy", look=(-0.15, 0.1), brow=brow, mouth="smile")
    return dark(pg.image(), 1.0, spots=((560, 900, 560),))


SHOTS = {"A": shot_A, "L": shot_L, "C": shot_C, "E": shot_E, "F": shot_F, "G": shot_G}


def draw(st):
    return np.asarray(SHOTS[shot_of(st)](st))


def cut_times():
    return [t for _, t in STORY[1:]]


_cache = {}


def frame(t):
    st = t
    name = shot_of(st)
    if name == "END":
        base = sd.end_card(st - start_of("END"))
    else:
        tq = max(int(st * 12) / 12.0, start_of(name))                 # drawn on twos: twelve drawings a second
        if name == "L" and abs(st - T_CLICK) < 0.13:                    # the lamp goes out on its own frame
            tq = st
        if (name, tq) not in _cache:
            _cache.clear()
            _cache[(name, tq)] = draw(tq)
        base = _cache[(name, tq)]
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if st < 2.9:
        a = 1 - smooth((st - 2.55) / 0.35)
        caption(over, "He's 15.", 230, size=84, alpha=a)
        caption(over, LINE2, 340, size=76, alpha=a)
    if T_LINE <= st < start_of("END"):
        k = smooth((st - T_LINE) / 0.3)
        caption(over, LAST_LINE, 260 + (1 - k) * 30, size=84, alpha=k)
    im = Image.alpha_composite(Image.fromarray(base).convert("RGBA"), over).convert("RGB")
    rng = np.random.default_rng(int(round(t * FPS)) + 9)
    soft = np.asarray(Image.fromarray(rng.normal(128, 40, (H // 12, W // 12)).clip(0, 255).astype(np.uint8))
                      .resize((W, H), Image.BICUBIC), np.float32)[..., None] - 128
    grain = rng.normal(0, 2.4, (H, W, 1)) + soft * 0.06
    return np.clip(np.asarray(im, np.float32) + grain, 0, 255).astype(np.uint8)


def sound(total):
    from studio import Sound, music
    s = Sound(total)
    if FEELING == "pride":
        music(s, REPO / "reels/music/mixkit-comical-2.mp3", start=0.0, vol=0.28, fade_in=0.2, fade_out=1.4)
        s.hiss(0.0, 0.35, vol=0.05)                                      # her hands come in (as stubborn-dog)
        s.hiss(0.30, 0.48, vol=0.07, smooth=3)                           # the huff
        s.tick(0.34, hz=420, vol=0.10, decay=0.05)
        s.thump(1.3, hz=85, vol=0.10, decay=0.05)                        # back on the floor, heavy
        s.hiss(1.7, 2.2, vol=0.035)                                      # and they go
    else:                                                                # worry and guilt: a gentle tune, as climb-again
        music(s, MUSIC_GENTLE, start=1.6, vol=0.28, fade_in=0.2, fade_out=1.4)
    if FEELING == "worry":
        for t in (0.12, 0.3, 0.48, 0.66, 0.84):                          # his nails on the floor as he wiggles
            s.tick(t, hz=2200, vol=0.05, decay=0.015)
        s.hiss(0.8, 1.05, vol=0.05)                                      # her hand comes in
        s.thump(1.1, hz=220, vol=0.06, decay=0.03)                       # flat on his chest
        s.thump(1.6, hz=90, vol=0.08, decay=0.05)                        # he sits back down
        s.hiss(1.9, 2.3, vol=0.035)                                      # and it goes
    if FEELING == "guilt":
        s.thump(0.7, hz=160, vol=0.025, decay=0.03)                      # the paw, barely lifted
        s.thump(1.4, hz=150, vol=0.05, decay=0.03)                       # and put down again
        s.hiss(1.62, 1.95, vol=0.045, smooth=6)                          # her page turns
    s.tick(T_CLICK - 0.02, hz=1500, vol=0.16, decay=0.02)            # the lamp: click
    s.tick(T_CLICK + 0.03, hz=900, vol=0.08, decay=0.02)
    s.hiss(start_of("C") + 0.45, start_of("C") + 1.05, vol=0.04, smooth=12)   # the long sigh
    s.tick(start_of("C") + 0.78, hz=2600, vol=0.05)                  # his eye, to the step
    s.tick(start_of("C") + 0.97, hz=1800, vol=0.04)                  # the brow
    last = {}
    for i in range(int((T_STOP - start_of("E")) * 60)):               # soft pads of paws on foam, quieter: she is asleep
        t = start_of("E") + i / 60
        u, _ = track(t)
        for kk in GAIT:
            n = int(u / CYCLE + GAIT[kk])
            if kk in last and n != last[kk]:
                s.thump(t, hz=130, vol=0.035, decay=0.03)
            last[kk] = n
    s.thump(T_FLOP, hz=70, vol=0.25, decay=0.12)                     # down, gently
    s.hiss(T_FLOP + 0.15, T_FLOP + 0.85, vol=0.03, smooth=12)        # a long, pleased sigh
    s.tick(start_of("G") + 0.35, hz=2600, vol=0.05)                  # one eye, at you
    s.bell(start_of("END") + 0.7, 783.99, vol=0.06, decay=0.8)
    return s


if __name__ == "__main__":
    if "--at" in sys.argv:
        OUT.mkdir(parents=True, exist_ok=True)
        for a in sys.argv[sys.argv.index("--at") + 1:]:
            Image.fromarray(frame(float(a))).save(OUT / f"at-{a}.png")
            print(OUT / f"at-{a}.png")
    else:
        from studio import render, check
        sys.path.insert(0, str(REPO))
        import pieces
        used = [__file__, Path(sd.__file__), REPO / "cloudflare/upagain/public/img/buyer-bed-dogs.jpg"]
        if FEELING != "pride":
            used.append(MUSIC_GENTLE)
        stop = pieces.gate("up-again", PIECE, 3) + pieces.unlisted("up-again", PIECE, used)
        if stop:
            raise SystemExit("not made: " + "; ".join(stop))
        total = 15.0
        out = HERE / f"{PIECE}.mp4"
        sheet = [round(total * f, 2) for f in (0.04, 0.12, 0.24, 0.38, 0.52, 0.68, 0.8, 0.93)]
        render(out, total, frame, sound(total), sheet)
        problems = check(out, cuts=cut_times())
        print(problems or "check: ok")
        pieces.write_cut("up-again", PIECE, "brand/reels/up-again/reel_lights_out.py", out, problems)
