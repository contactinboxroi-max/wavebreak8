"""Up Again film "stubborn-dog" (candidate C, stage 2 to 3): experts/brands/up-again/pieces/stubborn-dog/.
A pencil and watercolour sketch drawn in code (sketch.py), not AI-made. Her arms reach down to lift the old dog; he
turns his nose up and away; she gives up; he walks up the four steps by himself as if it was his idea. The steps are
drawn to the live page's sizes (cloudflare/upagain/public/index.html: 4 steps, 18 in to the top, 28 in long, 16 in
wide, each step 7 in deep), grey corduroy with the small brown tag on the bottom step, as in Petfairs' photo
cloudflare/upagain/public/img/steps-grey.jpg. The film ends on that real photo.

    python brand/reels/up-again/reel_stubborn_dog.py              the full cut (about 15 s), checked, 4-cut.md written
    python brand/reels/up-again/reel_stubborn_dog.py --short      a 9.6 s cut from the same drawings, to test length
    python brand/reels/up-again/reel_stubborn_dog.py --at 1.0 5.0 frames of the cut, as PNGs
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio import FPS, REPO, W, H, caption  # noqa: E402
from sketch import INK, Page, ellipse, paper_grain  # noqa: E402

HERE = Path(__file__).parent
OUT = REPO / "footage/upagain/stubborn-dog"

PX = 22.0                                   # pixels per inch
FLOOR = 1470                                # the floor line (the front of the steps stands on it)
RISE, TREAD = 4.5 * PX, 7 * PX              # 4 steps to 18 in, 28 in long
SX = 400                                    # the front foot of the bottom step
BX = SX + 4 * TREAD                         # where the bed starts
D = np.array([-92.0, -54.0])                # the steps' 16 in width, drawn in a cartoon's shallow depth
DB = np.array([-190.0, -112.0])             # the bed's, deeper
BED_IN = 21                                 # a 21 in bed (the page: beds up to about 23 in), so the last step up is small
MATTRESS = FLOOR - BED_IN * PX

COAT, EAR, GREYMUZ = (226, 190, 140), (178, 128, 84), (204, 202, 198)   # the muzzle: grey, as at 15
FROST = (250, 248, 244)                     # white hairs over the grey
AGED = (226, 220, 210)                      # the frost that spreads up an old dog's face from the muzzle
WHITEBROW = (240, 238, 232)                 # his white brows
BROW = (112, 106, 100)                      # the long grey hairs of an old dog's brows
GREY_SIDE, GREY_RISER, GREY_TREAD = (132, 134, 138), (152, 154, 158), (178, 180, 183)
RUST, WOOD, NAVY, SHEET, SKIN, SLEEVE = (180, 99, 46), (138, 90, 59), (52, 66, 90), (240, 236, 228), (240, 205, 176), (196, 120, 70)
PEN_STEPS, PEN_DOG, PEN_BED, PEN_BLANKET, PEN_ARM = (66, 72, 86), (80, 48, 30), (94, 66, 48), (34, 42, 64), (124, 62, 34)
GRAIN = paper_grain(W, H)


def P(*xy):
    return np.array(xy, float)


def quad(a, d):
    """A face from edge a (two points) pushed back by depth d."""
    return [a[0], a[1], a[1] + d, a[0] + d]


def steps(pg, cam):
    pg.pen = PEN_STEPS
    o = P(-cam[0], -cam[1])
    prof = [P(SX, FLOOR)]
    for k in range(4):
        prof += [P(SX + k * TREAD, FLOOR - (k + 1) * RISE), P(SX + (k + 1) * TREAD, FLOOR - (k + 1) * RISE)]
    prof += [P(SX + 4 * TREAD, FLOOR)]
    prof = [p + o for p in prof]
    for k in range(4):                                       # risers (they face the dog) and treads
        x, y0, y1 = SX + k * TREAD, FLOOR - k * RISE, FLOOR - (k + 1) * RISE
        riser = quad([P(x, y0) + o, P(x, y1) + o], D)
        tread = quad([P(x, y1) + o, P(x + TREAD, y1) + o], D)
        pg.wash(riser, GREY_RISER, smooth=False, amp=1.5)
        pg.wash(tread, GREY_TREAD, smooth=False, amp=1.5)
        for j in range(1, 5):                                # corduroy ribs, as in the photo
            f = j / 5
            a = P(x, y0 + (y1 - y0) * f) + o
            pg.ink([a + D * 0.06, a + D * 0.94], width=1.3, amp=0.6, passes=1, alpha=110)
        pg.ink([P(x, y1) + o, P(x, y1) + o + D], width=3.2, amp=0.9, passes=1)
        pg.ink([P(x, y1) + o + D, P(x + TREAD, y1) + o + D], width=2.6, amp=0.9, passes=1)
        if k == 0:                                           # the small brown tag on the bottom step
            c = P(x, (y0 + y1) / 2 + 6) + o + D * 0.5
            tag = [c + P(0, -11) + D * -0.09, c + P(0, -11) + D * 0.09, c + P(0, 11) + D * 0.09, c + P(0, 11) + D * -0.09]
            pg.wash(tag, WOOD, smooth=False, amp=0.6, shift=(1, 1))
            pg.ink(tag + [tag[0]], width=1.6, amp=0.4, passes=1, smooth=False)
        pg.ink([P(x, y0) + o + D, P(x, y1) + o + D], width=2.4, amp=0.9, passes=1)
    pg.wash(prof, GREY_SIDE, smooth=False, amp=1.8)
    for j in range(1, 9):                                    # ribs on the side
        y = FLOOR - j * RISE * 0.5 + RISE * 0.25
        k = int((FLOOR - y) // RISE)
        x0 = SX + k * TREAD
        pg.ink([P(x0 + 10, y) + o, P(BX - 10, y) + o], width=1.2, amp=0.7, passes=1, alpha=90)
    pg.ink([P(SX + 2 * TREAD, FLOOR - 2 * RISE) + o, P(BX, FLOOR - 2 * RISE) + o], width=2.2, amp=0.8, passes=1)  # the seam of the two blocks
    pg.ink(prof + [prof[0]], width=4.4, smooth=False, amp=1.2)


BED_LEN = 1500                              # the bed's long side, from its foot (by the steps) to the headboard
WALL = FLOOR - 250                          # where the back wall meets the floor
WALLC, FLOORC = (206, 216, 222), (234, 224, 208)
SKY, MOON, CURTAIN = (62, 78, 112), (246, 238, 204), (226, 212, 186)
WIN = (BX + 170, FLOOR - 1330, BX + 560, FLOOR - 900)           # the window over the bed (x0, y0, x1, y1)
PIC = (SX + 120, FLOOR - 1170, SX + 360, FLOOR - 960)            # a picture on the wall: him, young, mid-leap


def room(pg):
    """The bedroom behind it all: a soft blue wall, a pale wooden floor, the skirting, a night window, a picture."""
    pg.pen = INK
    x0, x1 = -1600, BX + BED_LEN + 1600
    pg.wash([P(x0, -3000), P(x1, -3000), P(x1, WALL), P(x0, WALL)], WALLC, smooth=False, cover=False, edge_dark=0, bloom=False)
    pg.wash([P(x0, WALL), P(x1, WALL), P(x1, FLOOR + 1200), P(x0, FLOOR + 1200)], FLOORC, smooth=False, cover=False, edge_dark=0, bloom=False, shift=(0, 0))
    pg.wash([P(x0, WALL - 34), P(x1, WALL - 34), P(x1, WALL), P(x0, WALL)], (242, 240, 234), smooth=False, cover=False, edge_dark=0, bloom=False, shift=(0, 0))
    pg.ink([P(x0, WALL - 34), P(x1, WALL - 34)], width=2.2, passes=1, alpha=150, smooth=False)
    pg.ink([P(x0, WALL), P(x1, WALL)], width=2.6, passes=1, alpha=190, smooth=False)
    for y in (WALL + 46, WALL + 112, WALL + 196, FLOOR + 60, FLOOR + 190, FLOOR + 360, FLOOR + 580):   # boards, wider toward you
        pg.ink([P(x0, y), P(x1, y)], width=1.4, passes=1, alpha=60, amp=2.4, smooth=False, colour=(150, 120, 90))
    # the window: night outside (it is bedtime), a moon, curtains
    wx0, wy0, wx1, wy1 = WIN
    pane = [P(wx0, wy0), P(wx1, wy0), P(wx1, wy1), P(wx0, wy1)]
    pg.wash(pane, SKY, smooth=False, edge_dark=0.85)
    pg.wash(ellipse(wx1 - 100, wy0 + 96, 34, 34, 0, 10), MOON, edge_dark=0.95, bloom=False, shift=(2, 2))
    pg.wash(ellipse(wx1 - 86, wy0 + 86, 30, 30, 0, 10), SKY, edge_dark=0, bloom=False, shift=(2, 2))   # a crescent
    for sx, sy in ((wx0 + 70, wy0 + 70), (wx0 + 150, wy0 + 160), (wx0 + 260, wy0 + 60), (wx0 + 90, wy0 + 300), (wx1 - 60, wy1 - 90)):
        pg.wash(ellipse(sx, sy, 5, 5, 0, 6), MOON, edge_dark=0, bloom=False, shift=(0, 0))
    pg.pen = PEN_BED
    pg.ink(pane, closed=True, smooth=False, width=4.4)
    pg.ink([P((wx0 + wx1) / 2, wy0), P((wx0 + wx1) / 2, wy1)], width=3.0, smooth=False)
    pg.ink([P(wx0, (wy0 + wy1) / 2), P(wx1, (wy0 + wy1) / 2)], width=3.0, smooth=False)
    sill = [P(wx0 - 30, wy1), P(wx1 + 30, wy1), P(wx1 + 30, wy1 + 26), P(wx0 - 30, wy1 + 26)]
    pg.wash(sill, (240, 236, 228), smooth=False, edge_dark=0.92)
    pg.ink(sill, closed=True, smooth=False, width=3.0)
    for cx0, cx1, sgn in ((wx0 - 70, wx0 + 40, 1), (wx1 - 40, wx1 + 70, -1)):
        cur = [P(cx0, wy0 - 40), P(cx1, wy0 - 40), P(cx1 + 10 * sgn, wy0 + 180), P(cx1 - 6 * sgn, wy1 + 60), P(cx0 + 4 * sgn, wy1 + 70), P(cx0 - 6 * sgn, wy0 + 200)]
        pg.wash(cur, CURTAIN, edge_dark=0.85)
        pg.pen = (150, 120, 90)
        pg.ink(cur, closed=True, width=3.2)
        for f in (0.3, 0.55, 0.8):                                                 # the folds of the cloth
            pg.ink([P(cx0 + (cx1 - cx0) * f, wy0 - 20), P(cx0 + (cx1 - cx0) * f + 5 * sgn, wy1 + 50)], width=1.6, passes=1, alpha=140)
    pg.pen = PEN_BED
    pg.ink([P(wx0 - 110, wy0 - 40), P(wx1 + 110, wy0 - 40)], width=4.0, smooth=False)                 # the rail
    picture(pg, PIC)


def picture(pg, box):
    """A framed drawing on the wall: him at two, mid-leap after a ball (the same coat and ears)."""
    pg.pen = PEN_BED
    px0, py0, px1, py1 = box
    k = (px1 - px0) / 240
    outer = [P(px0, py0), P(px1, py0), P(px1, py1), P(px0, py1)]
    inner = [P(px0 + 18 * k, py0 + 18 * k), P(px1 - 18 * k, py0 + 18 * k), P(px1 - 18 * k, py1 - 18 * k), P(px0 + 18 * k, py1 - 18 * k)]
    pg.wash(outer, WOOD, smooth=False, edge_dark=0.85)
    pg.wash(inner, (246, 242, 230), smooth=False, edge_dark=0.95, bloom=False, shift=(2, 2))
    pg.ink(outer, closed=True, smooth=False, width=3.4)
    pg.ink(inner, closed=True, smooth=False, width=2.2, passes=1)
    cx, cy = (px0 + px1) / 2, (py0 + py1) / 2 + 6 * k
    pg.pen = PEN_DOG
    young = rot([P(cx + x * k, cy + y * k) for x, y in ((-50, 0), (-30, -16), (14, -18), (40, -6), (34, 10), (-10, 14), (-44, 12))], P(cx, cy), -14)
    pg.wash(young, COAT, shift=(2, 2), bloom=False)
    pg.ink(young, closed=True, width=2.0, passes=1, breaks=0)
    hd = P(cx + 52 * k, cy - 30 * k)
    pg.wash(ellipse(hd[0], hd[1], 17 * k, 15 * k, 0, 8), COAT, shift=(2, 2), bloom=False)
    pg.ink(ellipse(hd[0], hd[1], 17 * k, 15 * k, 0, 8), closed=True, width=2.0, passes=1, breaks=0)
    pg.ink([hd + P(-8, -10) * k, hd + P(-26, -24) * k, hd + P(-34, -18) * k], width=2.0, passes=1, breaks=0)       # an ear, flying
    for a0, a1 in (((-30, 8), (-58, 26)), ((-40, 4), (-64, 6)), ((22, 4), (48, 22)), ((30, 0), (58, -4))):
        pg.ink([P(cx + a0[0] * k, cy + a0[1] * k), P(cx + a1[0] * k, cy + a1[1] * k)], width=2.0, passes=1, breaks=0)
    pg.wash(ellipse(cx + 84 * k, cy - 52 * k, 9 * k, 9 * k, 0, 8), (200, 80, 60), shift=(1, 1), bloom=False)           # the ball
    pg.ink(ellipse(cx + 84 * k, cy - 52 * k, 9 * k, 9 * k, 0, 8), closed=True, width=1.6, passes=1, breaks=0)




def bed(pg, cam):
    pg.pen = PEN_BED
    o = P(-cam[0], -cam[1])
    base, frame_top = FLOOR - 4 * PX, FLOOR - 11 * PX
    right = BX + BED_LEN
    # the headboard at the far end, seen at a slant, with its edge toward you
    hb_top = MATTRESS - 300
    hb = quad([P(right, FLOOR) + o, P(right, hb_top) + o], DB)
    pg.wash(hb, (150, 100, 66), smooth=False, edge_dark=0.85)
    pg.ink(hb, closed=True, smooth=False, width=3.6)
    edge = [P(right, hb_top) + o, P(right + 30, hb_top + 6) + o, P(right + 30, FLOOR) + o, P(right, FLOOR) + o]
    pg.wash(edge, (120, 78, 50), smooth=False)
    pg.ink(edge, closed=True, smooth=False, width=3.2)
    # the end that faces the steps, in shadow: the wooden frame, then the mattress
    pg.wash(quad([P(BX, base) + o, P(BX, frame_top) + o], DB), (120, 80, 54), smooth=False)
    pg.wash(quad([P(BX, frame_top) + o, P(BX, MATTRESS) + o], DB), (214, 208, 198), smooth=False)
    # the long side: frame, mattress, and the top
    pg.wash([P(BX, frame_top) + o, P(right, frame_top) + o, P(right, base) + o, P(BX, base) + o], WOOD, smooth=False)
    pg.wash([P(BX, MATTRESS) + o, P(right, MATTRESS) + o, P(right, frame_top) + o, P(BX, frame_top) + o], SHEET, smooth=False)
    pg.wash(quad([P(BX, MATTRESS) + o, P(right, MATTRESS) + o], DB), (236, 232, 224), smooth=False)
    # the pillow by the headboard; the navy blanket over the rest, folded back at its top and hanging over the side
    yb = MATTRESS + DB[1] * 0.3
    pillow = [P(right - 330, yb + 6) + o, P(right - 342, yb - 36) + o, P(right - 310, yb - 74) + o, P(right - 140, yb - 72) + o,
              P(right - 98, yb - 34) + o, P(right - 108, yb + 4) + o, P(right - 220, yb + 12) + o]
    pg.wash(pillow, (250, 248, 243), edge_dark=0.95)
    pg.ink(pillow, width=3.6, closed=True)
    pg.ink([P(right - 290, yb - 30) + o, P(right - 230, yb - 40) + o], width=1.6, passes=1, alpha=120)
    BE = BX + 1130                                                              # where the blanket is folded back
    hem = [P(BX + 150 + i * 70, MATTRESS + 118 + (16 if i % 2 else 0)) + o for i in range(14)]
    blanket = [P(BX, MATTRESS) + o + DB, P(BE + 12, MATTRESS + DB[1]) + o, P(BE, MATTRESS + 4) + o,
               P(BE - 14, MATTRESS + 128) + o] + hem[::-1] + [P(BX + 60, MATTRESS + 40) + o, P(BX, MATTRESS) + o]
    pg.wash(blanket, NAVY, edge_dark=0.82)
    flap = [P(BX, MATTRESS) + o + DB, P(BX, MATTRESS) + o] + [P(BX, MATTRESS + 96 + (12 if i % 2 else 0)) + o + DB * (i / 4) for i in range(5)]
    pg.wash(flap, (44, 56, 78), edge_dark=0.82)                                    # and hanging over the foot
    pg.pen = PEN_BLANKET
    band = [P(BE + 12, MATTRESS + DB[1]) + o, P(BE + 50, MATTRESS + DB[1]) + o, P(BE + 38, MATTRESS + 2) + o, P(BE, MATTRESS + 4) + o]
    pg.wash(band, (246, 244, 238), smooth=False, edge_dark=0.95)
    pg.ink(band + [band[0]], width=2.6, smooth=False, passes=1)
    pg.ink([P(BX + 60, MATTRESS + 40) + o] + hem + [P(BE - 14, MATTRESS + 128) + o, P(BE, MATTRESS + 4) + o], width=3.6)
    pg.ink([P(BX + 60, MATTRESS + 40) + o, P(BX, MATTRESS) + o], width=3.2)
    pg.ink(flap[2:], width=3.2)
    for x0, x1 in ((BX + 200, BX + 330), (BX + 360, BX + 470), (BX + 640, BX + 790), (BX + 880, BX + 1010)):   # soft folds
        pg.ink([P(x0, MATTRESS + DB[1] * 0.7) + o, P((x0 + x1) / 2, MATTRESS + DB[1] * 0.45) + o, P(x1, MATTRESS + DB[1] * 0.6) + o], width=1.8, passes=1, alpha=140)
    for i in range(1, 10):
        pg.ink([P(BX + 150 + i * 100, MATTRESS + 10) + o, P(BX + 158 + i * 100, MATTRESS + 108) + o], width=1.6, passes=1, alpha=120)
    pg.pen = PEN_BED
    for x in (BX + 26, right - 60):                                            # legs
        pg.wash([P(x, base) + o, P(x + 34, base) + o, P(x + 30, FLOOR) + o, P(x + 4, FLOOR) + o], WOOD, smooth=False)
        pg.ink([P(x, base) + o, P(x + 4, FLOOR) + o], width=3)
        pg.ink([P(x + 34, base) + o, P(x + 30, FLOOR) + o], width=3)
    pg.ink([P(BX, base) + o, P(BX, MATTRESS + 96) + o], width=4.2, smooth=False)
    pg.ink([P(BE, MATTRESS) + o, P(right, MATTRESS) + o], width=4.0, smooth=False)
    pg.ink([P(BX, frame_top) + o, P(right, frame_top) + o], width=3.2, smooth=False)
    pg.ink([P(BX, base) + o, P(right, base) + o], width=3.6, smooth=False)
    pg.ink([P(BX, MATTRESS) + o, P(BX, MATTRESS) + o + DB], width=3.4, smooth=False)
    pg.ink([P(BX, base) + o, P(BX, base) + o + DB], width=2.4, smooth=False)
    pg.ink([P(BX, frame_top) + o, P(BX, frame_top) + o + DB], width=2.0, smooth=False)


def shadow(pg, x0, x1, y=FLOOR):
    """A soft grey shadow on the floor under a thing."""
    pg.wash([P(x0, y - 4), P((x0 + x1) / 2, y - 12), P(x1, y - 4), P(x1 - 10, y + 10), P((x0 + x1) / 2, y + 16), P(x0 + 10, y + 10)],
            (214, 202, 186), amp=2.0, shift=(0, 0), edge_dark=0, bloom=False)


def rot(pts, c, deg):
    a = np.radians(deg)
    m = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    return [(np.asarray(p) - c) @ m.T + c for p in pts]


def head(pg, hc, pivot, turn, s, eyes="shut", mouth="shut", hmph=False, ear_swing=0.0, collar=None):
    """The old dog's head, facing right, built at its centre hc and tipped by `turn` degrees about the neck.
    eyes: shut (unimpressed), open, peek (one lid half up). mouth: shut (firm) or smile (pleased with himself).
    An old dog's head: not too big for his body (a big round head reads as a puppy), a long grey muzzle, grey round
    the eye, heavy lids with bags under them, long ears; collar (points) goes on under the ear."""
    hc = pivot + (hc - pivot) * 1.02
    s = s * 1.02

    def Hd(*pts):
        return rot([hc + P(x * s, y * s) for x, y in pts], pivot, turn)
    skull = Hd(*[tuple(p) for p in ellipse(0, -2, 58, 52, 0, 12)])
    muzzle = Hd((20, -18), (58, -22), (90, -14), (98, 6), (90, 28), (60, 36), (24, 24))
    ear = Hd((-12, -48), (-40, -38), (-56, -2), (-58, 50), (-44, 72), (-26, 54), (-20, 6), (0, -42))
    ear = rot(ear, Hd((-6, -46))[0], ear_swing)
    pg.wash(skull, COAT)
    pg.wash(Hd((2, -30), (40, -34), (60, -22), (60, 20), (10, 16), (-4, -8)), AGED, shift=(2, 2), bloom=False, edge_dark=1.0)   # the frost up round the eye
    pg.hatch(Hd((-8, -40), (40, -46), (44, -30), (0, -26)), angle=80, gap=5, width=1.4, alpha=200, colour=FROST)
    pg.wash(muzzle, GREYMUZ)
    pg.hatch(Hd((40, 12), (88, 14), (86, 28), (50, 32)), angle=-20, gap=10, width=1.2, alpha=45)       # grey on the chin
    pg.ink(skull, width=4.0, closed=True)
    pg.ink(muzzle, width=3.6)
    for x, y in ((34, -8), (48, -14), (62, -12), (76, -8), (42, 6), (56, 10), (70, 12), (82, 4), (50, 22), (66, 26)):
        pg.ink(Hd((x, y), (x + 7, y + 4)), width=1.6, passes=1, alpha=230, breaks=0, colour=FROST)   # white hairs
    if collar is not None:
        collar_band(pg, collar)
    pg.wash(ear, EAR)
    pg.ink(ear, width=3.8, closed=True)
    nose = Hd((94, -4))[0]
    pg.dot(nose[0], nose[1], 12 * s)
    shine = Hd((90, -9))[0]
    pg.erase(shine[0], shine[1], 2.6 * s)
    if mouth == "smile":
        pg.ink(Hd((92, 18), (74, 28), (54, 22)), width=2.6, passes=1, breaks=0)
        pg.ink(Hd((54, 22), (49, 16)), width=2.2, passes=1, breaks=0)
    else:
        pg.ink(Hd((90, 19), (72, 26), (54, 24)), width=2.6, passes=1, breaks=0)
    if eyes == "shut":
        pg.ink(Hd((4, -14), (19, -7), (34, -13)), width=4.2, passes=1, breaks=0)
    elif eyes == "peek":
        pg.ink(Hd((4, -17), (19, -21), (34, -17)), width=3.8, passes=1, breaks=0)       # the lid, half up
        e = Hd((19, -12))[0]
        pg.dot(e[0], e[1], 5.5 * s)
    else:
        e = Hd((19, -12))[0]
        pg.dot(e[0], e[1], 7.0 * s)
        g = Hd((16, -15))[0]
        pg.erase(g[0], g[1], 2.2 * s)                                               # light in his eye
        pg.ink(Hd((5, -18), (19, -22), (34, -17)), width=3.2, passes=1, breaks=0)    # a heavy upper lid
    pg.ink(Hd((8, -1), (19, 3), (31, -1)), width=1.6, passes=1, alpha=150, breaks=0)   # the bag under it
    if hmph:
        pg.ink(Hd((112, -28), (128, -38)), width=2.4, passes=1, breaks=0)            # a small "hmph"
        pg.ink(Hd((116, -12), (136, -14)), width=2.4, passes=1, breaks=0)
    brow_up = -46 if eyes == "shut" else -40
    pg.pen = BROW
    pg.wash(Hd((-2, -30), (17, brow_up - 4), (42, -34), (40, -28), (17, brow_up + 4), (0, -26)), WHITEBROW, shift=(1, 1), bloom=False)
    pg.ink(Hd((0, -32), (17, brow_up), (40, -36)), width=3.2, passes=1, breaks=0)            # the old dog's white eyebrow
    for x in (2, 12, 22, 32, 42):
        pg.ink(Hd((x, brow_up + 6), (x + 5, brow_up - 9)), width=1.6, passes=1, alpha=200, breaks=0, colour=FROST)   # its long hairs
    pg.pen = PEN_DOG


def collar_band(pg, pts):
    pg.wash([pts[0] + P(-2, -9), pts[1] + P(0, -9), pts[2] + P(3, -9), pts[2] + P(3, 9), pts[1] + P(0, 9), pts[0] + P(-2, 9)], RUST)
    pg.ink([c + P(0, -9) for c in pts], width=2.4, passes=1)
    pg.ink([c + P(0, 9) for c in pts], width=2.4, passes=1)


def tail_shape(pg, pts, w=8):
    up = [p + P(0, -w) for p in pts[:-1]] + [pts[-1] + P(4, 0)]
    down = [p + P(0, w) for p in pts[:-1]][::-1]
    pg.wash(up + down, COAT)
    pg.ink(up + down[:-1], width=3.6)


def dog_sitting(pg, ox, oy, s=1.15, head_turn=-24, eyes="shut", mouth="shut", hmph=False, lean=0.0):
    """The old dog, sitting, facing right; (ox, oy) is the back of his seat on the floor. lean tips him forward over
    his front paws, the drawing before he gets up."""
    pg.pen = PEN_DOG
    feet = P(ox + 180 * s, oy)

    def L(*pts):
        return rot([P(ox + x * s, oy + y * s) for x, y in pts], feet, lean)
    body = L((10, 0), (-6, -58), (2, -128), (36, -192), (92, -238), (148, -240), (184, -204), (192, -146),
             (180, -84), (162, -42), (132, -10), (80, 2))
    far_leg = L((128, -110), (132, -40), (130, -4), (176, 2), (176, -14), (156, -18), (158, -110))
    near_leg = L((146, -112), (150, -40), (148, -6), (152, 4), (204, 4), (206, -12), (180, -18), (178, -60), (180, -112))
    tail_shape(pg, L((-4, -26), (-40, -24), (-66, -14), (-70, 0)))
    pg.wash(far_leg, (206, 170, 122))
    pg.ink(far_leg, width=3.4)
    pg.wash(body, COAT)
    pg.ink(body, width=4.6, closed=True)
    pg.ink(L((122, -8), (58, -18), (30, -74), (56, -126), (108, -128)), width=3.6)                 # the thigh
    pg.ink(L((70, 2), (74, -14), (118, -16), (124, -2)), width=3.4)                                # the hind paw
    pg.wash(near_leg, COAT)
    pg.ink(near_leg, width=4.0)
    pg.ink(L((166, -8), (167, 3)), width=2.2, passes=1)
    pg.ink(L((184, -8), (185, 3)), width=2.2, passes=1)
    pivot = L((150, -248))[0]
    head(pg, L((168, -296))[0], pivot, head_turn + lean, s, eyes, mouth, hmph,
         collar=rot(L((112, -252), (146, -240), (178, -222)), pivot, head_turn * 0.4))


def knee(hip, paw, l1, l2, bend):
    d = paw - hip
    dist = float(np.hypot(*d)) + 1e-6
    if dist >= l1 + l2:
        return hip + d * (l1 / (l1 + l2))
    a = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
    h = np.sqrt(max(l1 * l1 - a * a, 0.0))
    return hip + d * (a / dist) + np.array([-d[1], d[0]]) / dist * h * bend


def leg(pg, hip, paw, l1, l2, w1, w2, colour, bend=1.0, thick=4.0):
    k = knee(hip, paw, l1, l2, bend)
    from sketch import spline, _normals
    c = spline([hip, k, paw], per=10)
    n = _normals(c)
    w = np.linspace(w1, w2, len(c))[:, None] / 2
    shape = list(c + n * w) + list((c - n * w)[::-1])
    pg.wash(shape, colour, smooth=False, amp=1.5)
    pg.ink(list(c + n * w), width=thick * 0.85, smooth=False)
    pg.ink(list(c - n * w), width=thick * 0.85, smooth=False)
    foot = [paw + P(-w2 * 0.55, -w2 * 0.45), paw + P(w2 * 0.5, -w2 * 0.7), paw + P(w2 * 1.35, -w2 * 0.35),
            paw + P(w2 * 1.5, w2 * 0.2), paw + P(w2 * 1.0, w2 * 0.55), paw + P(-w2 * 0.45, w2 * 0.5)]
    pg.wash(foot, colour, amp=1.0)
    pg.ink(foot, width=thick * 0.8, closed=True, breaks=0)


S = 1.15                                      # the dog's size, the same in every pose
HIPS = {"hind_far": -58, "hind_near": -72, "front_far": 106, "front_near": 92}
GAIT = {"hind_far": 0.5, "front_far": 0.75, "hind_near": 0.0, "front_near": 0.25}
CYCLE = 150.0                                 # the ground covered by one full step of all four legs
STANCE = 0.62


def terrain(x):
    """How high the ground is under a point of the dog's track: the floor, each step, then the mattress."""
    if x < SX:
        return 0.0
    if x >= BX:
        return BED_IN * PX
    return (int((x - SX) // TREAD) + 1) * RISE


def paw_at(u, hx, amp):
    """Where one paw is, for a dog whose middle is at u on its track: (x, height above the floor)."""
    A = STANCE * CYCLE * amp
    phi = (u / CYCLE + GAIT[hx]) % 1.0
    base = u + HIPS[hx] * S
    if phi < STANCE:                                            # planted: it stays where it landed
        x = base + A * (0.5 - phi / STANCE)
        return x, terrain(x)
    q = (phi - STANCE) / (1 - STANCE)
    start = u - (phi - STANCE) * CYCLE + HIPS[hx] * S - A / 2
    land = u + (1 - phi) * CYCLE + HIPS[hx] * S + A / 2
    h0, h1 = terrain(start), terrain(land)
    x = base + A * (-0.5 + q)
    h = h0 + (h1 - h0) * min(1.0, 1.7 * q) + (16 + 0.12 * abs(h1 - h0)) * np.sin(np.pi * q) * amp
    return x, h


def dog_standing(pg, u, off, amp=1.0, crouch=0.0, head_turn=0.0, eyes="open", mouth="shut", wag=0.0, sink=0.0):
    """The old dog on all fours, facing right, his middle at u on his track; his paws follow the ground.
    crouch lifts his front and sinks his seat, for getting up; off is where his track lies (the steps' middle)."""
    pg.pen = PEN_DOG
    paws = {k: paw_at(u, k, amp) for k in HIPS}
    hind = (paws["hind_near"][1] + paws["hind_far"][1]) / 2
    front = (paws["front_near"][1] + paws["front_far"][1]) / 2
    pitch = -np.degrees(np.arctan2(front - hind, 160 * S)) - 9 * crouch
    lift = (hind + front) / 2
    step = 2 * np.pi * u / (CYCLE / 2)
    bob = 1.6 * np.sin(step) * amp
    root = P(u, FLOOR - lift - 16 + 30 * crouch + 50 * sink + bob) + off

    def B(*pts):                                               # body points, tipped with the climb
        return rot([root + P(x * S, y * S) for x, y in pts], root, pitch)

    def paw_pt(k):
        x, h = paws[k]
        return P(x, FLOOR - h - 4) + off
    torso = B((-122, -126), (-106, -168), (-40, -178), (10, -170), (62, -180), (112, -170), (142, -128), (132, -88),
              (40, -64), (-50, -68), (-110, -94))
    tail = B((-112, -150), (-136, -170), (-150, -196), (-148, -216))
    tail = rot(tail, tail[0], wag)
    darker = (204, 168, 120)
    for k, bend in (("hind_far", 1.0), ("front_far", 1.0)):
        hip = B((HIPS[k], -112))[0]
        if k.startswith("hind"):
            leg(pg, hip, paw_pt(k), 60 * S, 66 * S, 36 * S, 23 * S, darker, bend)
        else:
            leg(pg, hip, paw_pt(k), 56 * S, 62 * S, 30 * S, 23 * S, darker, bend)
    tail_shape(pg, tail)
    pg.wash(torso, COAT)
    pg.ink(torso, width=4.6, closed=True)
    pg.ink(B((-40, -86), (-30, -104)), width=2.4, passes=1)                     # the belly fold
    for k, bend in (("hind_near", 1.0), ("front_near", 1.0)):
        hip = B((HIPS[k], -112))[0]
        if k.startswith("hind"):
            thigh = B((-120, -128), (-98, -156), (-56, -150), (-40, -114), (-62, -92), (-104, -96))
            pg.wash(thigh, COAT)
            leg(pg, hip, paw_pt(k), 60 * S, 66 * S, 38 * S, 25 * S, COAT, bend)
            pg.ink(thigh[1:5], width=3.8)
        else:
            leg(pg, hip, paw_pt(k), 56 * S, 62 * S, 32 * S, 25 * S, COAT, bend)
    pivot = B((118, -166))[0]
    hc = B((160, -214))[0]
    head(pg, hc, pivot, head_turn + pitch * 0.6 - 2.5 * np.sin(step + 0.8) * amp + 8 * sink, S, eyes, mouth,
         ear_swing=9 * np.sin(step + 1.6) * amp, collar=rot(B((98, -178), (122, -168), (140, -150)), pivot, head_turn * 0.4))
    return root


def dog_lying(pg, ox, oy, s=1.15, eyes="shut", mouth="smile", tail_wag=0.0):
    """Flat out on the bed, chin on his paws, very pleased with himself. (ox, oy): his middle, on the blanket."""
    pg.pen = PEN_DOG

    def L(*pts):
        return [P(ox + x * s, oy + y * s) for x, y in pts]
    tail_shape(pg, rot(L((-122, -30), (-150, -24), (-172, -10), (-178, 4)), P(ox - 122 * s, oy - 30 * s), tail_wag))
    body = L((-128, -8), (-130, -50), (-96, -92), (-20, -104), (60, -100), (118, -80), (140, -40), (130, -2), (40, 4), (-60, 4))
    pg.wash(body, COAT)
    pg.ink(body, width=4.6, closed=True)
    thigh = L((-120, -10), (-122, -56), (-80, -76), (-40, -50), (-46, -10))
    pg.ink(thigh[1:], width=3.8)
    pg.ink(L((-46, -4), (-10, -6), (4, 2)), width=3.4)                         # the hind paw, tucked
    for dx in (0, 22):                                                         # front legs, stretched out
        f = L((96 + dx, -20), (150 + dx, -14), (196 + dx, -12), (204 + dx, 2), (150 + dx, 4), (100 + dx, 4))
        pg.wash(f, COAT if dx else (206, 170, 122))
        pg.ink(f, width=3.8, closed=True)
    pivot = P(ox + 132 * s, oy - 70 * s)
    head(pg, P(ox + 176 * s, oy - 58 * s), pivot, 6, s, eyes, mouth,
         collar=[P(ox + 106 * s, oy - 94 * s), P(ox + 124 * s, oy - 72 * s), P(ox + 132 * s, oy - 44 * s)])


def arm(pg, path, width=74, wrist=56, thumb=1, sleeve=0.55):
    """Her arm: a knitted sleeve rolled to the elbow, a bare forearm, an open hand at the end of the path."""
    from sketch import spline, _normals
    c = spline(path)
    n = _normals(c)
    w = np.linspace(width, wrist, len(c))[:, None] / 2
    w[int(sleeve * len(c)):] *= 0.82                                                       # the forearm, slimmer than the sleeve
    left, right = c + n * w, c - n * w
    i0 = int(sleeve * len(c))
    pg.pen = PEN_ARM
    pg.wash(list(left[:i0 + 1]) + list(right[:i0 + 1][::-1]), SLEEVE, smooth=False)
    pg.wash(list(left[i0:]) + list(right[i0:][::-1]), SKIN, smooth=False)
    pg.ink(left[:i0 + 1], width=4.2, smooth=False)
    pg.ink(right[:i0 + 1], width=4.2, smooth=False)
    pg.ink(left[i0:], width=3.4, smooth=False)
    pg.ink(right[i0:], width=3.4, smooth=False)
    for f in np.linspace(0.12, sleeve - 0.08, 4):                                          # the knit
        i = int(f * (len(c) - 1))
        pg.ink([c[i] + n[i] * w[i] * 0.85, c[i] - n[i] * w[i] * 0.85], width=1.4, passes=1, alpha=120)
    pg.ink([c[i0] + n[i0] * w[i0 - 1] * 1.15, c[i0] - n[i0] * w[i0 - 1] * 1.15], width=5.0, passes=1)   # the rolled cuff
    d = (c[-1] - c[-4]) / np.linalg.norm(c[-1] - c[-4])

    def Hn(*pts):
        return [c[-1] + d * u + n[-1] * v * thumb for u, v in pts]
    hand = Hn((0, -26), (30, -30), (60, -30), (88, -24), (98, -12), (98, 4), (92, 18), (76, 26), (52, 28),
              (42, 34), (40, 50), (30, 54), (20, 40), (10, 28), (0, 24))
    pg.wash(hand, SKIN)
    pg.ink(hand, width=3.4, closed=True)
    for v in (-14, -2, 10):                                                               # the fingers
        pg.ink(Hn((56, v + 4), (90, v + 6)), width=1.7, passes=1, alpha=180)


# ---------------------------------------------------------------- his face, close (three quarters toward you)


def face(pg, c, s=1.0, tilt=0.0, near="shut", far="shut", look=(0.0, 0.0), brow=(0.0, 0.0), mouth="shut", ears=0.0):
    """His face turned three quarters toward you (a little to your right), for the close shots. c: the middle of his
    skull; s: its scale (1 = a skull about 200 wide); tilt: degrees about c, negative tips the nose up.
    near, far: each eye shut (lids down, unimpressed), happy (closed, pleased), half (open under a heavy lid) or open.
    look: where his pupils point, -1 to 1 (across, down). brow: how far each brow is raised, 0 to 1."""
    pg.pen = PEN_DOG

    def F(*pts):
        return rot([c + P(x * s, y * s) for x, y in pts], c, tilt)
    far_ear = F((58, -72), (96, -66), (122, -14), (124, 56), (106, 102), (84, 80), (72, 20))
    far_ear = rot(far_ear, F((70, -66))[0], -ears)
    pg.wash(far_ear, EAR)
    pg.ink(far_ear, closed=True, width=4.0)
    skull = F(*[tuple(p) for p in ellipse(0, 0, 102, 94, 0, 14)])
    pg.wash(skull, COAT)
    muzzle = F((-36, 30), (-22, 4), (20, -6), (64, 0), (98, 26), (102, 70), (84, 108), (20, 118), (-30, 104), (-46, 66))
    frost = F((-70, -10), (-52, -52), (-12, -48), (14, -60), (40, -50), (90, -56), (106, -14), (104, 40), (-56, 40))
    pg.wash(frost, AGED, shift=(3, 2), bloom=False, edge_dark=1.0)                 # the frost, up round both eyes
    pg.hatch(F((-80, -36), (-50, -70), (20, -78), (100, -72), (116, -30), (96, -42), (20, -56), (-56, -44)), angle=80, gap=6, width=1.6, alpha=200, colour=FROST)
    pg.hatch(F((-86, -10), (-70, 30), (-56, 60), (-76, 40)), angle=70, gap=6, width=1.6, alpha=200, colour=FROST)
    pg.hatch(F((108, -14), (118, 30), (104, 50), (98, 10)), angle=70, gap=6, width=1.6, alpha=200, colour=FROST)
    pg.wash(muzzle, GREYMUZ, shift=(4, 3))
    pg.hatch(F((-24, 60), (84, 60), (72, 96), (0, 100)), angle=-20, gap=11, width=1.4, alpha=50)
    for x0 in (-60, 36):
        pg.hatch(F((x0, -46), (x0 + 50, -46), (x0 + 50, -10), (x0, -10)), angle=70, gap=9, width=1.4, alpha=55)
    pg.ink(skull, closed=True, width=4.4)
    pg.ink(F((-46, 66), (-30, 104), (20, 118), (84, 108), (102, 70)), width=3.6)               # the chin, and the jowls
    pg.ink(F((-36, 96), (-40, 116), (-26, 122)), width=2.6, passes=1, breaks=0)
    pg.ink(F((90, 100), (96, 118), (82, 124)), width=2.6, passes=1, breaks=0)
    pg.ink(F((-36, 30), (-22, 4), (6, -4)), width=2.6, passes=1, alpha=170)                     # the muzzle's edge
    for x, y in ((-26, 40), (-14, 54), (-30, 70), (82, 34), (88, 50), (74, 80), (-8, 84), (56, 88), (30, 92), (4, 26), (-18, 22), (90, 18)):
        pg.ink(F((x, y), (x + 9, y + 5)), width=2.0, passes=1, alpha=230, breaks=0, colour=FROST)   # white hairs
    nose = F((20, 18), (46, 10), (74, 18), (72, 36), (46, 50), (24, 36))
    pg.wash(nose, (54, 42, 40), edge_dark=0.8, shift=(2, 2), bloom=False)
    pg.ink(nose, closed=True, width=3.0, breaks=0)
    g = F((34, 20))[0]
    pg.erase(g[0], g[1], 4.5 * s)
    if mouth == "smile":
        pg.ink(F((46, 50), (46, 62)), width=3.0, passes=1, breaks=0)
        pg.ink(F((8, 56), (26, 72), (46, 62), (66, 72), (86, 56)), width=3.2, passes=1, breaks=0)
    else:
        pg.ink(F((46, 50), (46, 64)), width=3.0, passes=1, breaks=0)
        pg.ink(F((14, 72), (46, 64), (80, 70)), width=3.2, passes=1, breaks=0)
    for ex, ey, r, state in ((-34, -24, 15, near), (62, -26, 13, far)):
        if state in ("open", "half"):
            px, py = look[0] * r * 0.5, look[1] * r * 0.35
            e = F((ex + px, ey + py))[0]
            pg.dot(e[0], e[1], r * s)
            gl = F((ex + px - r * 0.35, ey + py - r * 0.4))[0]
            pg.erase(gl[0], gl[1], r * 0.3 * s)
            if state == "half":                                   # a heavy lid: coat over the top half of the eye
                lid = F((ex - r * 1.6, ey - r * 1.7), (ex + r * 1.6, ey - r * 1.7), (ex + r * 1.6, ey - r * 0.15),
                        (ex, ey + r * 0.05), (ex - r * 1.6, ey - r * 0.15))
                pg.wash(lid, COAT, shift=(0, 0), amp=0.8, edge_dark=0, bloom=False)
                pg.ink(F((ex - r * 1.3, ey - r * 0.1), (ex, ey + r * 0.1), (ex + r * 1.3, ey - r * 0.1)), width=3.8, passes=1, breaks=0)
            else:
                pg.ink(F((ex - r * 1.2, ey - r * 1.2), (ex, ey - r * 1.6), (ex + r * 1.2, ey - r * 1.2)), width=2.4, passes=1, breaks=0)
        elif state == "shut":                                     # lids down: not interested
            pg.ink(F((ex - r * 1.2, ey - r * 0.1), (ex, ey + r * 0.35), (ex + r * 1.2, ey - r * 0.1)), width=4.0, passes=1, breaks=0)
        else:                                                     # happy: shut and pleased
            pg.ink(F((ex - r * 1.2, ey + r * 0.35), (ex, ey - r * 0.4), (ex + r * 1.2, ey + r * 0.35)), width=4.0, passes=1, breaks=0)
        pg.ink(F((ex - r * 1.1, ey + r * 1.25), (ex, ey + r * 1.65), (ex + r * 1.1, ey + r * 1.25)), width=2.0, passes=1, alpha=150, breaks=0)   # bags
    near_ear = F((-60, -76), (-100, -64), (-132, -10), (-132, 62), (-112, 110), (-88, 88), (-78, 24), (-54, -40))
    near_ear = rot(near_ear, F((-62, -70))[0], ears)
    pg.wash(near_ear, EAR)
    pg.ink(near_ear, closed=True, width=4.2)
    pg.pen = BROW
    for bx, by, up in ((-34, -54, brow[0]), (62, -56, brow[1])):
        u = 16 * up
        bw_ = F((bx - 30, by + 8 - u * 0.4), (bx - 4, by - 10 - u), (bx + 28, by + 4 - u * 0.5), (bx + 26, by + 12 - u * 0.5), (bx - 4, by - 0 - u), (bx - 30, by + 14 - u * 0.4))
        pg.wash(bw_, WHITEBROW, shift=(1, 1), bloom=False, edge_dark=0.95)              # white, bushy
        pg.ink(F((bx - 30, by + 8 - u * 0.4), (bx - 4, by - 10 - u), (bx + 28, by + 4 - u * 0.5)), width=3.0, passes=1, breaks=0)
        for k in range(7):
            x = bx - 28 + k * 9
            pg.ink(F((x, by - u * 0.7 - 4), (x + 8, by - u * 0.7 - 22)), width=2.2, passes=1, alpha=230, breaks=0, colour=FROST if k % 2 else WHITEBROW)
    pg.pen = PEN_DOG


# ---------------------------------------------------------------- the film
# The story's own clock (story time, in seconds), shot by shot. EDITS picks which stretches of it a cut shows, so the
# full cut and a shorter one are made from the same drawings.
#   A   0.0  on the floor at the foot of the bed, he looks up at it; her hands try to lift him; nose up, a huff
#            ("He's 15." / "He does not accept help."); they give up
#   B   2.6  close: one eye opens and slides to the steps; a brow goes up
#   D   3.9  he sits, looking at the steps; leans, gets up and walks to them
#   E   6.4  low beside him, up all four
#   F   9.2  the bedroom: onto the bed, and down he goes; "His idea, obviously."
#   G  11.4  close: chin on his paws, he opens one eye at you
#   END 12.7 a buyer's own photo of the same steps, "Link in bio"
STORY = [("A", 0.0), ("B", 2.6), ("D", 3.9), ("E", 6.4), ("F", 9.2), ("G", 11.4), ("END", 12.7)]
EDITS = {"full": [(0.0, 15.0)],
         "9s": [(0.0, 1.9), (2.6, 3.4), (6.6, 11.2), (11.4, 12.2), (12.7, 14.6)]}
OX = 90                                      # where he sits
U0 = OX + 100 * S                            # his middle when he stands up
T_LEAN, T_UP, T_GO, V, T_STOP = 4.75, 4.95, 5.3, 228.0, 10.1    # he leans, gets up, sets off at V px a second, stops on the bed
T_FLOP, T_LINE = 10.45, 10.6
ARM_FAR = [P(-40, 700), P(70, 930), P(200, 1150), P(318, 1236)]
ARM_NEAR = [P(-150, 860), P(-60, 1080), P(20, 1270), P(66, 1352)]
BACK = P(-260, -360)                         # the way her arms come in and go out


def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def keys(t, ks):
    """A value set at key times (t, value), eased between them, as an animator's key poses."""
    if t <= ks[0][0]:
        return ks[0][1]
    for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
        if t < t1:
            return v0 + (v1 - v0) * smooth((t - t0) / (t1 - t0))
    return ks[-1][1]


def shot_of(st):
    name = STORY[0][0]
    for n, t0 in STORY:
        if st >= t0:
            name = n
    return name


def start_of(name):
    return dict(STORY)[name]


def track(st):
    """His middle on the track at story time st, and how much his legs swing (0 still, 1 walking)."""
    a, d = 0.6, 0.9                                       # 0.6 s to get going, 0.9 s to slow to a stop
    if st <= T_GO:
        return U0, 0.0
    if st < T_GO + a:
        x = st - T_GO
        return U0 + V * x * x / (2 * a), x / a
    u1 = U0 + V * a / 2
    t_slow = T_STOP - d
    if st < t_slow:
        return u1 + V * (st - T_GO - a), 1.0
    u2 = u1 + V * (t_slow - T_GO - a)
    x = min(st - t_slow, d)
    return u2 + V * (x - x * x / (2 * d)), max(0.0, 1 - x / d)


U_END = track(T_STOP)[0]


def depth(u):
    return D * 0.5 * smooth((u - 230) / 150)


def ramp(u):
    """The steps as one slope, for a camera that rises smoothly with him."""
    return min(max((u - SX + 40) / (4 * TREAD), 0.0), 1.0) * 4 * RISE


def scene(st, view):
    pg = Page(W, H, seed=11, boil=int(round(st * 12)), grain=GRAIN, view=view)
    room(pg)
    pg.pen = INK
    pg.ink([P(-1400, FLOOR + 2), P(BX + 2400, FLOOR - 1)], width=3.0, amp=1.0, passes=1, smooth=False)        # the floor's edge
    shadow(pg, 300, BX + 40)
    bed(pg, (0, 0))
    steps(pg, (0, 0))
    return pg


def walking_dog(pg, st):
    u, amp = track(st)
    off = depth(u)
    crouch = 1 - smooth((st - T_UP) / (T_GO - T_UP))
    sx = u - 40 + off[0]
    shadow(pg, sx - 110, sx + 150, FLOOR - terrain(u) + off[1])
    wag = 5 * np.sin(st * 5) if st < T_STOP else 3 * np.sin(st * 4)
    sink = smooth((st - T_STOP - 0.05) / (T_FLOP - T_STOP - 0.05))
    eyes = "shut" if sink > 0.5 or 7.6 < st < 7.7 else "open"                 # a blink on the way up
    dog_standing(pg, u, off, amp=amp, crouch=crouch, head_turn=4 if st < T_STOP else 0, eyes=eyes, wag=wag, sink=sink)


# ---------------------------------------------------------------- the opening, from the floor in front of him
# Seen low and in front of him, the way the buyer's own photo is taken (the film's last frame): the foot of the bed
# across the back, the four steps standing against it and coming toward you, and him on the floor beside the bottom
# step, nearest the camera, so his face is big and the bed is above him.
OU, OKX, OKY = 20.0, -7.0, 7.5                # pixels for an inch across and up; an inch of depth moves left and up
O0 = P(600, 1600)                             # the steps' front bottom left corner
A_DOG, A_S = P(326, 1286), 0.7                # the middle of his face, and its size: his head about level with the third step


def ob(w, d, h):
    """A point of the opening's room: w inches across (from the steps' left side), d inches back toward the bed, h up."""
    return O0 + P(w * OU + d * OKX, -h * OU - d * OKY)


def opening_room(pg):
    """The wall, a night window, the floor, the foot of the bed with its navy blanket, pillows and headboard, the steps."""
    pg.pen = INK
    floor_y = ob(0, 28, 0)[1]
    pg.wash([P(-200, -200), P(1300, -200), P(1300, floor_y), P(-200, floor_y)], WALLC, smooth=False, cover=False, edge_dark=0, bloom=False)
    pg.wash([P(-200, floor_y), P(1300, floor_y), P(1300, 2200), P(-200, 2200)], FLOORC, smooth=False, cover=False, edge_dark=0, bloom=False, shift=(0, 0))
    for w in range(-60, 90, 9):                                                   # floorboards, running toward the bed
        pg.ink([ob(w, -40, 0), ob(w, 28, 0)], width=1.4, passes=1, alpha=60, amp=2.0, smooth=False, colour=(150, 120, 90))
    # the window: night (it is bedtime), a moon
    pane = [P(690, 420), P(1010, 420), P(1010, 650), P(690, 650)]
    pg.wash(pane, SKY, smooth=False, edge_dark=0.85)
    pg.wash(ellipse(930, 500, 30, 30, 0, 10), MOON, edge_dark=0.95, bloom=False, shift=(2, 2))
    pg.wash(ellipse(943, 491, 27, 27, 0, 10), SKY, edge_dark=0, bloom=False, shift=(2, 2))
    for sx, sy in ((740, 470), (820, 560), (790, 450), (980, 610)):
        pg.wash(ellipse(sx, sy, 5, 5, 0, 6), MOON, edge_dark=0, bloom=False, shift=(0, 0))
    pg.pen = PEN_BED
    pg.ink(pane, closed=True, smooth=False, width=4.4)
    pg.ink([P(850, 420), P(850, 650)], width=3.0, smooth=False)
    cur = [P(1000, 380), P(1100, 380), P(1100, 700), P(1010, 712), P(1004, 560)]
    pg.wash(cur, CURTAIN, edge_dark=0.85)
    pg.pen = (150, 120, 90)
    pg.ink(cur, closed=True, width=3.2)
    for fx in (1030, 1060):
        pg.ink([P(fx, 400), P(fx + 4, 700)], width=1.6, passes=1, alpha=140)
    picture(pg, (90, 470, 290, 650))                                               # him young, as in the bedroom
    # the bed: headboard and pillows far off, the blanket's top, then its foot toward you
    pg.pen = PEN_BED
    top = ob(0, 28, BED_IN)[1]                                                   # the top of the mattress at its foot
    hb = [P(60, top - 250), P(1020, top - 250), P(1030, top - 60), P(50, top - 60)]
    pg.wash(hb, (150, 100, 66), smooth=False, edge_dark=0.85)
    pg.ink(hb, closed=True, smooth=False, width=3.6)
    for x0 in (150, 560):                                                        # two pillows
        pil = [P(x0, top - 80), P(x0 + 10, top - 150), P(x0 + 140, top - 170), P(x0 + 300, top - 150), P(x0 + 320, top - 80)]
        pg.wash(pil, (250, 248, 243), edge_dark=0.95)
        pg.ink(pil, closed=True, width=3.4)
    band = [ob(-24, 28, BED_IN) + P(0, -96), ob(36, 28, BED_IN) + P(0, -96), ob(36, 28, BED_IN), ob(-24, 28, BED_IN)]
    pg.wash(band, (74, 88, 112), smooth=False, edge_dark=0.85)                   # the blanket over the top, lit
    x0, x1 = ob(-24, 28, 0)[0], ob(36, 28, 0)[0]
    frame = [P(x0, ob(0, 28, 11)[1]), P(x1, ob(0, 28, 11)[1]), P(x1, ob(0, 28, 4)[1]), P(x0, ob(0, 28, 4)[1])]
    pg.wash(frame, WOOD, smooth=False)
    pg.wash([P(x0, ob(0, 28, 4)[1]), P(x1, ob(0, 28, 4)[1]), P(x1, ob(0, 28, 0)[1]), P(x0, ob(0, 28, 0)[1])], (96, 84, 76), smooth=False, bloom=False)   # dark under the bed
    for lx in (x0 + 60, x1 - 100):
        leg = [P(lx, ob(0, 28, 4)[1]), P(lx + 40, ob(0, 28, 4)[1]), P(lx + 36, ob(0, 28, 0)[1]), P(lx + 4, ob(0, 28, 0)[1])]
        pg.wash(leg, WOOD, smooth=False)
        pg.ink(leg, closed=True, smooth=False, width=3.0)
    mat = [P(x0, top), P(x1, top), P(x1, ob(0, 28, 11)[1]), P(x0, ob(0, 28, 11)[1])]
    pg.wash(mat, SHEET, smooth=False)
    hem = [P(x1 - i * 66, ob(0, 28, 12.6)[1] + (14 if i % 2 else 0)) for i in range(int((x1 - x0) / 66) + 2)]
    blanket = [P(x0, top - 6), P(x1, top - 6)] + hem
    pg.wash(blanket, NAVY, edge_dark=0.82)
    pg.pen = PEN_BLANKET
    pg.ink(hem, width=3.6)
    pg.ink([P(x0, top - 2), P(x1, top - 2)], width=3.4, smooth=False)
    pg.ink(band[:2], width=3.0, smooth=False)
    for fx in (60, 260, 470, 700, 900):                                          # the folds where it hangs
        pg.ink([P(fx, top + 16), P(fx + 12, top + 100), P(fx + 4, ob(0, 28, 13.0)[1] - 4)], width=1.8, passes=1, alpha=140)
    pg.pen = PEN_BED
    pg.ink([P(x0, ob(0, 28, 11)[1]), P(x1, ob(0, 28, 11)[1])], width=3.4, smooth=False)
    pg.ink([P(x0, ob(0, 28, 4)[1]), P(x1, ob(0, 28, 4)[1])], width=3.4, smooth=False)
    # the steps against it, exactly as built: four steps to 18 in, 28 in long, 16 in wide, a soft grey knit, a seam
    # where the two blocks meet, the small brown tag low on the right of the bottom step
    pg.pen = PEN_STEPS
    pg.wash([ob(16, -1, 0), ob(21, -1, 0), ob(21, 28, 0), ob(16, 28, 0)], (214, 202, 186), amp=2.0, shift=(0, 0), edge_dark=0, bloom=False)   # its shadow
    prof = [(0, 0), (0, 4.5), (7, 4.5), (7, 9), (14, 9), (14, 13.5), (21, 13.5), (21, 18), (28, 18), (28, 0)]
    side = [ob(0, d, h) for d, h in prof]
    pg.wash(side, GREY_SIDE, smooth=False, amp=1.8)
    for k in (3, 2, 1, 0):
        riser = [ob(0, 7 * k, 4.5 * k), ob(16, 7 * k, 4.5 * k), ob(16, 7 * k, 4.5 * k + 4.5), ob(0, 7 * k, 4.5 * k + 4.5)]
        tread = [ob(0, 7 * k, 4.5 * k + 4.5), ob(16, 7 * k, 4.5 * k + 4.5), ob(16, 7 * k + 7, 4.5 * k + 4.5), ob(0, 7 * k + 7, 4.5 * k + 4.5)]
        pg.wash(tread, GREY_TREAD, smooth=False, amp=1.5)
        pg.wash(riser, GREY_RISER, smooth=False, amp=1.5)
        for face_ in (tread, riser):                                             # the knit, as in the photo
            pg.hatch(face_, angle=35, gap=7, width=1.0, alpha=45)
            pg.hatch(face_, angle=-35, gap=7, width=1.0, alpha=45)
        for j in range(1, 4):                                                    # the corduroy ribs
            pg.ink([ob(0.5, 7 * k, 4.5 * k + 1.1 * j), ob(15.5, 7 * k, 4.5 * k + 1.1 * j)], width=1.2, amp=0.6, passes=1, alpha=80, smooth=False)
            pg.ink([ob(0.5, 7 * k + 1.75 * j, 4.5 * k + 4.5), ob(15.5, 7 * k + 1.75 * j, 4.5 * k + 4.5)], width=1.1, amp=0.6, passes=1, alpha=60, smooth=False)
        pg.ink(tread, closed=True, smooth=False, width=2.8, amp=0.9)
        pg.ink(riser, closed=True, smooth=False, width=3.4, amp=0.9)
    tag = [ob(12.4, 0, 1.2), ob(14.0, 0, 1.2), ob(14.0, 0, 2.7), ob(12.4, 0, 2.7)]
    pg.wash(tag, WOOD, smooth=False, amp=0.6, shift=(1, 1), bloom=False)
    pg.ink(tag, closed=True, width=1.8, amp=0.4, passes=1, smooth=False, breaks=0)
    pg.ink([ob(0, 14, 9), ob(0, 28, 9)], width=2.2, amp=0.8, passes=1, smooth=False)                 # the seam
    pg.ink(side, closed=True, smooth=False, width=4.4, amp=1.2)


def body_front(pg, c, s, look_up=0.0):
    """His body below the face, sitting, turned three quarters toward you: haunch, chest, front legs and paws, tail."""
    pg.pen = PEN_DOG

    def F(*pts):
        return [c + P(x * s, y * s) for x, y in pts]
    tail_shape(pg, F((-250, 520), (-300, 506), (-344, 474), (-358, 436)), w=9 * s)
    haunch = F(*[tuple(p) for p in ellipse(-150, 400, 118, 132, 0, 12)])
    pg.wash(haunch, COAT)
    pg.ink(haunch, closed=True, width=4.2)
    hind = F(*[tuple(p) for p in ellipse(-206, 522, 62, 24, 0, 10)])
    pg.wash(hind, COAT)
    pg.ink(hind, closed=True, width=3.6, breaks=0)
    chest = F((-104, 40), (-136, 180), (-146, 340), (-122, 470), (-40, 500), (60, 500), (128, 470), (146, 340), (132, 180), (100, 40))
    pg.wash(chest, COAT)
    pg.wash(F((-60, 120), (40, 110), (70, 280), (0, 360), (-70, 280)), (234, 208, 168), shift=(3, 2), bloom=False, edge_dark=0.95)   # a paler chest
    pg.ink(chest[:5], width=4.4)
    pg.ink(chest[5:], width=4.4)
    for x in (-70, 66):                                                           # front legs and paws
        legp = F((x - 36, 300), (x + 36, 300), (x + 32, 500), (x - 32, 500))
        pg.wash(legp, COAT, smooth=False)
        pg.ink([legp[0], legp[3]], width=3.6, smooth=False)
        pg.ink([legp[1], legp[2]], width=3.6, smooth=False)
        paw = F(*[tuple(p) for p in ellipse(x + 4, 512, 52, 26, 0, 10)])
        pg.wash(paw, COAT)
        pg.ink(paw, closed=True, width=3.6, breaks=0)
        for k in (-1, 0, 1):
            pg.ink(F((x + 4 + k * 17, 496), (x + 4 + k * 17, 512)), width=1.8, passes=1, breaks=0)
    band_top = F((-104, 70), (0, 96), (104, 72))
    band_bot = F((-108, 100), (0, 128), (108, 102))
    pg.wash(band_top + band_bot[::-1], RUST)
    pg.ink(band_top, width=3.0, passes=1)
    pg.ink(band_bot, width=3.0, passes=1)


def shot_A(st):
    """The opening, all in one frame: him on the floor at the foot of the bed, looking up at it; her hands come down to
    lift him onto it; he shuts his eyes and puts his nose in the air, and makes himself heavy; her hands give up."""
    pg = Page(W, H, seed=11, boil=int(round(st * 12)), grain=GRAIN, view=(540, 960 - 30 * smooth(st / 2.6), 1.0 + 0.04 * smooth(st / 2.6)))
    opening_room(pg)
    hands_in = (0.75 + 0.25 * smooth(st / 0.25)) * (1 - smooth((st - 1.7) / 0.5))
    up = smooth((st - 0.3) / 0.3) * (1 - smooth((st - 0.95) / 0.35))                  # up toward the bed; he goes heavy and slides back down
    lift = 130 * up
    wiggle = P(0, 4 * np.sin(st * 11)) if 0.6 < st < 0.95 else P(0, 0)
    c = A_DOG + P(34 * up, -lift)
    away = P(-520, -160) * (1 - hands_in)
    far = [P(-170, 960), P(20, 1030), P(170, 1130), P(320, 1260), P(446, 1408)]
    near = [P(-230, 1180), P(-80, 1250), P(60, 1330), P(160, 1400), P(222, 1460)]
    pg.wash(ellipse(A_DOG[0] - 30, 1660, 250 - lift * 0.8, 30, 0, 12), (214, 202, 186), amp=2.0, shift=(0, 0), edge_dark=0, bloom=False)   # his shadow
    if hands_in > 0.01:
        arm(pg, [p + away + wiggle + P(34 * up, -lift) for p in far], width=84, wrist=58, thumb=1)
    body_front(pg, c, A_S)
    wanting = st < 0.28
    tilt = keys(st, [(0.0, -6), (0.26, -6), (0.34, 2), (0.48, -22), (0.7, -18)])       # looking up at the bed; a dip; the toss
    face(pg, c, A_S, tilt, near="open" if wanting else "shut", far="open" if wanting else "shut",
         look=(0.7, -1.0), brow=(0.7, 0.7) if wanting else (0.0, 0.0), mouth="shut")
    if hands_in > 0.01:
        arm(pg, [p + away - wiggle + P(34 * up, -lift) for p in near], width=88, wrist=60, thumb=-1)
    pg.pen = INK
    if 0.32 < st < 0.75:                                                            # up he goes: lines under his paws
        for k, x in enumerate((-160, -40, 80)):
            y0 = A_DOG[1] + 560 * A_S - lift + 40
            pg.ink([P(c[0] + x * A_S, y0 + 10 * k), P(c[0] + x * A_S, y0 + 60 + 10 * k)], width=2.6, passes=1, breaks=0)
    if 0.45 < st < 1.7:                                                             # hmph
        n = c + P(118, -86) * A_S
        for a, b in (((0, 0), (26, -20)), ((10, 34), (40, 30))):
            pg.ink([n + P(*a), n + P(*b)], width=3.4, passes=1, breaks=0)
    return pg.image()


def shot_B(st):
    """Close: one eye opens, slides to the steps beside him; a brow goes up."""
    tau = st - start_of("B")
    pg = Page(W, H, seed=21, boil=int(round(st * 12)), grain=GRAIN, view=(0, 0, 3.3))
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
    pg.pen = PEN_DOG                                                     # his chest and collar, below the face
    c = P(-30, -30)
    tilt = keys(tau, [(0.0, -24), (0.85, -24), (1.1, -10)])
    chest = rot([c + P(x, y) for x, y in ((-96, 40), (-118, 200), (-132, 460), (150, 460), (130, 200), (96, 50))], c, tilt * 0.3)
    pg.wash(chest, COAT)
    pg.ink(chest[:3], width=4.2)
    pg.ink(chest[3:], width=4.2)
    band_top = rot([c + P(x, y) for x, y in ((-104, 96), (0, 122), (110, 100))], c, tilt * 0.3)
    band_bot = rot([c + P(x, y) for x, y in ((-106, 124), (0, 152), (112, 128))], c, tilt * 0.3)
    pg.wash(band_top + band_bot[::-1], RUST)
    pg.ink(band_top, width=3.0, passes=1)
    pg.ink(band_bot, width=3.0, passes=1)
    near = "shut" if tau < 0.3 else "half"
    look = (keys(tau, [(0.3, 0.0), (0.45, 1.0)]), 0.25)
    brow = (keys(tau, [(0.6, 0.0), (0.7, 1.0)]), 0.0)
    face(pg, c, 1.0, tilt, near=near, far="shut", look=look, brow=brow, mouth="shut", ears=keys(tau, [(0.6, 0), (0.7, 4), (0.8, 0)]))
    return pg.image()


def shot_D(st):
    """He leans, gets up, and walks to the steps."""
    pg = scene(st, (500, FLOOR - 260, 1.2))
    if st < T_UP:
        shadow(pg, 50, 330)
        dog_sitting(pg, OX, FLOOR - 4, head_turn=8, eyes="open", lean=9 * smooth((st - T_LEAN) / 0.2))
    else:
        walking_dog(pg, st)
    return pg.image()


def shot_E(st):
    """Low beside him, rising with him: up all four steps."""
    u, _ = track(st)
    off = depth(u)
    pg = scene(st, (u + off[0] + 190, FLOOR - ramp(u) + off[1] - 170, 1.32))
    walking_dog(pg, st)
    return pg.image()


def shot_F(st):
    """The bedroom: onto the bed, and down he goes, pleased."""
    tau = st - start_of("F")
    pg = scene(st, (BX + 150, MATTRESS - 250, 1.0 + 0.03 * smooth(tau / 2.2)))
    if st < T_FLOP:
        walking_dog(pg, st)
    else:
        off = depth(U_END)
        x, y = U_END + 50 + off[0], MATTRESS + off[1]
        wag = 14 * np.sin((st - T_FLOP) * 10) * np.exp(-(st - T_FLOP) * 1.2)
        dog_lying(pg, x, y, eyes="shut", mouth="smile", tail_wag=wag)
        pg.pen = INK
        if st < T_FLOP + 0.35:                                                   # the plop
            for a, b in (((x - 200, y - 40), (x - 236, y - 70)), ((x + 260, y - 40), (x + 300, y - 66)),
                         ((x - 190, y + 4), (x - 236, y + 6)), ((x + 270, y + 2), (x + 312, y + 4))):
                pg.ink([P(*a), P(*b)], width=2.6, passes=1, breaks=0)
    return pg.image()


def shot_G(st):
    """Close: chin on his paws on the blanket; one eye opens at you."""
    tau = st - start_of("G")
    pg = Page(W, H, seed=31, boil=int(round(st * 12)), grain=GRAIN, view=(0, 0, 2.6))
    pg.wash([P(-400, -600), P(400, -600), P(400, 30), P(-400, 30)], WALLC, smooth=False, cover=False, edge_dark=0, bloom=False)
    pg.wash([P(-400, 10), P(400, 10), P(400, 110), P(-400, 110)], SHEET, smooth=False, cover=False, edge_dark=0, shift=(0, 0))
    pg.pen = PEN_BED
    pg.ink([P(-400, 12), P(400, 8)], width=2.4, passes=1, smooth=False)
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
    return pg.image()


SHOTS = {"A": shot_A, "B": shot_B, "D": shot_D, "E": shot_E, "F": shot_F, "G": shot_G}


def draw(st):
    return SHOTS[shot_of(st)](st)


def end_card(tau):
    """The real thing: a buyer's own photo of the same steps, taped onto the page, then the link. The photo fills the
    safe zone's width, its labels laid over its edges (at 640 px it read as "a small snapshot", "the dogs are specks",
    with "half the frame empty": the C films' cold readers, 2026-12-04; stubborn-dog posted with the smaller one)."""
    from PIL import ImageDraw
    from studio import font
    from reel_bed_fit import NIGHT, BUYER, pill
    page = np.empty((H, W, 3), np.float32)
    page[:] = np.array((247, 244, 238), np.float32) * GRAIN[..., None]
    im = Image.fromarray(page.astype(np.uint8)).convert("RGBA")
    z = 1.0 + 0.04 * min(tau / 2.3, 1.0)
    photo = BUYER.crop((0, 90, BUYER.width, BUYER.height - 60))                  # the dogs on the bed and the steps, whole
    bw = int(740 * z)
    bh = int(photo.height * bw / photo.width)
    card = Image.new("RGBA", (bw + 36, bh + 36), (255, 255, 255, 255))
    card.paste(photo.resize((bw, bh), Image.LANCZOS), (18, 18))
    drop = 1 - smooth(tau / 0.28)                                                  # laid onto the page
    card = card.rotate(-2.0 + 4 * drop, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    cx, cy = W // 2, int(682 - 70 * drop)
    ImageDraw.Draw(sh).rectangle([cx - card.width // 2 + 10, cy - card.height // 2 + 16, cx + card.width // 2 + 10, cy + card.height // 2 + 16], fill=(60, 50, 40, 70))
    from PIL import ImageFilter
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    im.alpha_composite(card, (cx - card.width // 2, cy - card.height // 2))
    tape = Image.new("RGBA", (190, 54), (236, 226, 196, 170))
    for x, y, a in ((cx - card.width // 2 + 40, cy - card.height // 2 - 20, 8), (cx + card.width // 2 - 220, cy - card.height // 2 - 14, -6)):
        tt = tape.rotate(a, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(tt, (int(x), int(y)))
    d = ImageDraw.Draw(im)
    pill(d, "A buyer's own photo", W / 2, 180, fill=NIGHT, ink=(247, 244, 238), size=54)
    pill(d, "Bed steps for small old dogs", W / 2, 1160, fill=(247, 244, 238), ink=INK, size=56)
    if tau > 0.35:
        k = smooth((tau - 0.35) / 0.3)
        pill(d, "Link in bio", W / 2, 1262 - (1 - k) * 18, size=58)
    return np.asarray(im.convert("RGB"))


_cache = {}


def story_time(segs, t):
    """Where in the story a moment of the cut falls."""
    at = 0.0
    for s0, s1 in segs:
        if t < at + (s1 - s0) or (s0, s1) == segs[-1]:
            return s0 + (t - at)
        at += s1 - s0


def cut_times(segs):
    """The cut's planned cuts: where its stretches join, and the shot changes inside them."""
    out, at = [], 0.0
    for i, (s0, s1) in enumerate(segs):
        if i:
            out.append(round(at, 3))
        for _, b in STORY[1:]:
            if s0 < b < s1:
                out.append(round(at + b - s0, 3))
        at += s1 - s0
    return sorted(set(out))


def length(segs):
    return sum(s1 - s0 for s0, s1 in segs)


def make_frame(segs):
    def frame(t):
        st = story_time(segs, t)
        name = shot_of(st)
        if name == "END":
            base = end_card(st - start_of("END"))
        else:
            tq = max(int(st * 12) / 12.0, start_of(name))          # drawn on twos: twelve drawings a second
            if (name, tq) not in _cache:
                _cache.clear()
                _cache[(name, tq)] = draw(tq)
            base = _cache[(name, tq)]
        over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if st < 2.9:
            a = 1 - smooth((st - 2.55) / 0.35)
            caption(over, "He's 15.", 230, size=84, alpha=a)
            caption(over, "He does not accept help.", 340, size=76, alpha=a)
        if T_LINE <= st < start_of("END"):
            k = smooth((st - T_LINE) / 0.3)
            caption(over, "His idea, obviously.", 260 + (1 - k) * 30, size=84, alpha=k)
        im = Image.alpha_composite(Image.fromarray(base).convert("RGBA"), over).convert("RGB")
        rng = np.random.default_rng(int(round(t * FPS)) + 3)                              # the film's grain, every frame:
        soft = np.asarray(Image.fromarray(rng.normal(128, 40, (H // 12, W // 12)).clip(0, 255).astype(np.uint8))  # fine, and a soft
                          .resize((W, H), Image.BICUBIC), np.float32)[..., None] - 128     # flicker of the paper that survives
        grain = rng.normal(0, 2.4, (H, W, 1)) + soft * 0.06                                # the encoder (no two frames alike)
        return np.clip(np.asarray(im, np.float32) + grain, 0, 255).astype(np.uint8)
    return frame


def sound(segs):
    """Every sound is placed on the story's clock, then moved to wherever the cut shows that moment."""
    from studio import Sound, music
    s = Sound(length(segs))
    music(s, REPO / "reels/music/mixkit-comical-2.mp3", start=0.0, vol=0.28, fade_in=0.2, fade_out=1.4)

    def at(st):
        out = 0.0
        for s0, s1 in segs:
            if s0 <= st < s1:
                return out + st - s0
            out += s1 - s0
        return None

    def put(kind, st, *a, **k):
        o = at(st)
        if o is not None:
            getattr(s, kind)(o, *a, **k)

    def put_hiss(st0, st1, **k):
        o = at(st0)
        if o is not None:
            s.hiss(o, o + (st1 - st0), **k)
    put_hiss(0.0, 0.35, vol=0.05)                                   # her hands come in
    put_hiss(0.30, 0.48, vol=0.07, smooth=3)                        # the huff
    put("tick", 0.34, hz=420, vol=0.10, decay=0.05)
    put("thump", 1.3, hz=85, vol=0.10, decay=0.05)                 # back on the floor, heavy
    put_hiss(1.7, 2.2, vol=0.035)                                   # and they go
    put("tick", 2.95, hz=2600, vol=0.05)                            # one eye opens
    put("tick", 3.28, hz=1800, vol=0.04)                            # the brow
    put("thump", 3.95, hz=55, vol=0.25, decay=0.25)                 # the steps: dun
    put("thump", T_UP + 0.1, hz=90, vol=0.12, decay=0.05)           # up he gets
    last = {}
    for i in range(int((T_STOP - T_GO) * 60)):                       # a soft pad of paws on foam, each time one lands
        t = T_GO + i / 60
        u, _ = track(t)
        for k in GAIT:
            n = int(u / CYCLE + GAIT[k])
            if k in last and n != last[k]:
                put("thump", t, hz=130, vol=0.045, decay=0.03)
            last[k] = n
    put("thump", T_FLOP, hz=70, vol=0.35, decay=0.12)               # flop
    put_hiss(T_FLOP, T_FLOP + 0.5, vol=0.03)
    put_hiss(T_FLOP + 0.15, T_FLOP + 0.85, vol=0.03, smooth=12)    # and a long, pleased sigh
    put("tick", start_of("G") + 0.35, hz=2600, vol=0.05)            # one eye, at you
    put("bell", start_of("END") + 0.7, 783.99, vol=0.06, decay=0.8)
    return s


if __name__ == "__main__":
    edit = "9s" if "--short" in sys.argv else "full"
    segs = EDITS[edit]
    frame = make_frame(segs)
    if "--still" in sys.argv:
        OUT.mkdir(parents=True, exist_ok=True)
        Image.fromarray(frame(0.6)).save(OUT / "hook.png")
        print(OUT / "hook.png")
    elif "--at" in sys.argv:                                     # moments of the cut (not of the story)
        OUT.mkdir(parents=True, exist_ok=True)
        for a in sys.argv[sys.argv.index("--at") + 1:]:
            Image.fromarray(frame(float(a))).save(OUT / f"at-{a}.png")
            print(OUT / f"at-{a}.png")
    else:
        from studio import render, check
        sys.path.insert(0, str(REPO))
        import pieces
        used = [__file__, REPO / "cloudflare/upagain/public/img/buyer-bed-dogs.jpg"]
        stop = pieces.gate("up-again", "stubborn-dog", 3) + pieces.unlisted("up-again", "stubborn-dog", used)
        if stop:
            raise SystemExit("not made: " + "; ".join(stop))
        total = length(segs)
        out = HERE / ("stubborn-dog.mp4" if edit == "full" else "stubborn-dog-9s.mp4")
        sheet = [round(total * f, 2) for f in (0.04, 0.12, 0.24, 0.38, 0.52, 0.68, 0.8, 0.93)]
        render(out, total, frame, sound(segs), sheet)
        if "--sheet" not in sys.argv:
            problems = check(out, cuts=cut_times(segs))
            print(problems or "check: ok")
            if edit == "full":
                pieces.write_cut("up-again", "stubborn-dog", "brand/reels/up-again/reel_stubborn_dog.py", out, problems)
