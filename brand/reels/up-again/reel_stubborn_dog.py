"""Up Again film "stubborn-dog" (candidate C, stage 2 to 3): experts/brands/up-again/pieces/stubborn-dog/.
A pencil and watercolour sketch drawn in code (sketch.py), not AI-made. Her arms reach down to lift the old dog; he
turns his nose up and away; she gives up; he walks up the four steps by himself as if it was his idea. The steps are
drawn to the live page's sizes (cloudflare/upagain/public/index.html: 4 steps, 18 in to the top, 28 in long, 16 in
wide, each step 7 in deep), grey corduroy with the small brown tag on the bottom step, as in Petfairs' photo
cloudflare/upagain/public/img/steps-grey.jpg. The film ends on that real photo.

    python brand/reels/up-again/reel_stubborn_dog.py --still     the opening frame only, as a PNG
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio import FPS, REPO, W, H, caption  # noqa: E402
from sketch import Page, ellipse, paper_grain  # noqa: E402

HERE = Path(__file__).parent
OUT = REPO / "footage/upagain/stubborn-dog"

PX = 22.0                                   # pixels per inch
FLOOR = 1470                                # the floor line (the front of the steps stands on it)
RISE, TREAD = 4.5 * PX, 7 * PX              # 4 steps to 18 in, 28 in long
SX = 400                                    # the front foot of the bottom step
BX = SX + 4 * TREAD                         # where the bed starts
D = np.array([-92.0, -54.0])                # the steps' 16 in width, drawn in a cartoon's shallow depth
DB = np.array([-190.0, -112.0])             # the bed's, deeper
MATTRESS = FLOOR - 23 * PX                  # a 23 in bed, the tallest the steps suit

COAT, EAR, GREYMUZ = (226, 190, 140), (178, 128, 84), (236, 230, 218)
GREY_SIDE, GREY_RISER, GREY_TREAD = (132, 134, 138), (152, 154, 158), (178, 180, 183)
RUST, WOOD, NAVY, SHEET, SKIN, SLEEVE = (180, 99, 46), (138, 90, 59), (52, 66, 90), (240, 236, 228), (240, 205, 176), (196, 120, 70)
GRAIN = paper_grain(W, H)


def P(*xy):
    return np.array(xy, float)


def quad(a, d):
    """A face from edge a (two points) pushed back by depth d."""
    return [a[0], a[1], a[1] + d, a[0] + d]


def steps(pg, cam):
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


def bed(pg, cam):
    o = P(-cam[0], -cam[1])
    base, frame_top = FLOOR - 4 * PX, FLOOR - 11 * PX
    right = BX + 1400
    # the end that faces the steps, in shadow: the wooden frame, then the mattress
    pg.wash(quad([P(BX, base) + o, P(BX, frame_top) + o], DB), (120, 80, 54), smooth=False)
    pg.wash(quad([P(BX, frame_top) + o, P(BX, MATTRESS) + o], DB), (214, 208, 198), smooth=False)
    # the long side: frame, mattress, and the top
    pg.wash([P(BX, frame_top) + o, P(right, frame_top) + o, P(right, base) + o, P(BX, base) + o], WOOD, smooth=False)
    pg.wash([P(BX, MATTRESS) + o, P(right, MATTRESS) + o, P(right, frame_top) + o, P(BX, frame_top) + o], SHEET, smooth=False)
    pg.wash(quad([P(BX, MATTRESS) + o, P(right, MATTRESS) + o], DB), (236, 232, 224), smooth=False)
    # the pillow at the far end, on the sheet; the navy blanket folded down before it, hanging over the side
    yb = MATTRESS + DB[1] * 0.3
    pillow = [P(BX + 600, yb + 6) + o, P(BX + 588, yb - 36) + o, P(BX + 620, yb - 74) + o, P(BX + 790, yb - 72) + o,
              P(BX + 832, yb - 34) + o, P(BX + 822, yb + 4) + o, P(BX + 710, yb + 12) + o]
    pg.wash(pillow, (250, 248, 243), edge_dark=0.95)
    pg.ink(pillow, width=3.6, closed=True)
    pg.ink([P(BX + 640, yb - 30) + o, P(BX + 700, yb - 40) + o], width=1.6, passes=1, alpha=120)
    hem = [P(BX + 150 + i * 70, MATTRESS + 118 + (16 if i % 2 else 0)) + o for i in range(6)]
    blanket = [P(BX + 120, MATTRESS + DB[1]) + o, P(BX + 540, MATTRESS + DB[1]) + o, P(BX + 528, MATTRESS + 4) + o,
               P(BX + 514, MATTRESS + 128) + o] + hem[::-1] + [P(BX + 60, MATTRESS + 40) + o]
    pg.wash(blanket, NAVY, edge_dark=0.82)
    band = [P(BX + 540, MATTRESS + DB[1]) + o, P(BX + 578, MATTRESS + DB[1]) + o, P(BX + 566, MATTRESS + 2) + o, P(BX + 528, MATTRESS + 4) + o]
    pg.wash(band, (246, 244, 238), smooth=False, edge_dark=0.95)
    pg.ink(band + [band[0]], width=2.6, smooth=False, passes=1)
    pg.ink([P(BX + 60, MATTRESS + 40) + o] + hem + [P(BX + 514, MATTRESS + 128) + o, P(BX + 528, MATTRESS + 4) + o], width=3.6)
    pg.ink([P(BX + 60, MATTRESS + 40) + o, P(BX + 120, MATTRESS + DB[1]) + o], width=3.2)
    for x0, x1 in ((BX + 200, BX + 330), (BX + 360, BX + 470)):               # soft folds on top and down the side
        pg.ink([P(x0, MATTRESS + DB[1] * 0.7) + o, P((x0 + x1) / 2, MATTRESS + DB[1] * 0.45) + o, P(x1, MATTRESS + DB[1] * 0.6) + o], width=1.8, passes=1, alpha=140)
    for i in range(1, 4):
        pg.ink([P(BX + 150 + i * 100, MATTRESS + 10) + o, P(BX + 158 + i * 100, MATTRESS + 108) + o], width=1.6, passes=1, alpha=120)
    for x in (BX + 26, right - 60):                                            # legs
        pg.wash([P(x, base) + o, P(x + 34, base) + o, P(x + 30, FLOOR) + o, P(x + 4, FLOOR) + o], WOOD, smooth=False)
        pg.ink([P(x, base) + o, P(x + 4, FLOOR) + o], width=3)
        pg.ink([P(x + 34, base) + o, P(x + 30, FLOOR) + o], width=3)
    pg.ink([P(BX, base) + o, P(BX, MATTRESS) + o, P(BX + 60, MATTRESS) + o], width=4.2, smooth=False)
    pg.ink([P(BX + 528, MATTRESS) + o, P(right, MATTRESS) + o], width=4.0, smooth=False)
    pg.ink([P(BX, frame_top) + o, P(right, frame_top) + o], width=3.2, smooth=False)
    pg.ink([P(BX, base) + o, P(right, base) + o], width=3.6, smooth=False)
    pg.ink([P(BX, MATTRESS) + o, P(BX, MATTRESS) + o + DB, P(BX + 120, MATTRESS) + o + DB], width=3.4, smooth=False)
    pg.ink([P(BX, base) + o, P(BX, base) + o + DB], width=2.4, smooth=False)
    pg.ink([P(BX, frame_top) + o, P(BX, frame_top) + o + DB], width=2.0, smooth=False)


def shadow(pg, x0, x1, y=FLOOR):
    """A soft grey shadow on the floor under a thing."""
    pg.wash([P(x0, y - 4), P((x0 + x1) / 2, y - 12), P(x1, y - 4), P(x1 - 10, y + 10), P((x0 + x1) / 2, y + 16), P(x0 + 10, y + 10)],
            (222, 218, 210), amp=2.0, shift=(0, 0))


def rot(pts, c, deg):
    a = np.radians(deg)
    m = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    return [(np.asarray(p) - c) @ m.T + c for p in pts]


def head(pg, hc, pivot, turn, s, eyes="shut", mouth="shut", hmph=False, ear_swing=0.0):
    """The old dog's head, facing right, built at its centre hc and tipped by `turn` degrees about the neck.
    eyes: shut (unimpressed), open, peek (one lid half up). mouth: shut (firm) or smile (pleased with himself)."""
    def Hd(*pts):
        return rot([hc + P(x * s, y * s) for x, y in pts], pivot, turn)
    skull = Hd(*[tuple(p) for p in ellipse(0, 0, 62, 56, 0, 12)])
    muzzle = Hd((30, -20), (70, -24), (98, -12), (102, 12), (88, 30), (52, 34), (28, 24))
    ear = Hd((-16, -50), (-46, -34), (-60, 6), (-50, 44), (-32, 40), (-22, 2), (-4, -40))
    ear = rot(ear, Hd((-10, -46))[0], ear_swing)
    pg.wash(skull, COAT)
    pg.wash(muzzle, GREYMUZ)
    pg.hatch(Hd((44, 12), (88, 14), (86, 28), (52, 30)), angle=-20, gap=10, width=1.3, alpha=55)      # grey on the chin
    pg.hatch(Hd((4, -44), (40, -44), (40, -22), (4, -24)), angle=70, gap=7, width=1.5, alpha=80)     # grey round the eye
    pg.ink(skull, width=4.4, closed=True)
    pg.ink(muzzle, width=4.0)
    pg.wash(ear, EAR)
    pg.ink(ear, width=4.0, closed=True)
    nose = Hd((100, -8))[0]
    pg.dot(nose[0], nose[1], 11 * s)
    if mouth == "smile":
        pg.ink(Hd((98, 18), (80, 26), (58, 20)), width=2.8, passes=1)
        pg.ink(Hd((58, 20), (52, 14)), width=2.4, passes=1)
    else:
        pg.ink(Hd((96, 18), (80, 24), (60, 22)), width=2.8, passes=1)
    if eyes == "shut":
        pg.ink(Hd((4, -16), (19, -8), (36, -15)), width=4.6, passes=1)
    elif eyes == "peek":
        pg.ink(Hd((4, -18), (20, -22), (36, -18)), width=4.0, passes=1)          # the lid, half up
        e = Hd((21, -14))[0]
        pg.dot(e[0], e[1], 5.0 * s)
    else:
        e = Hd((21, -16))[0]
        pg.dot(e[0], e[1], 7.0 * s)
        pg.ink(Hd((8, -26), (22, -30), (36, -25)), width=2.4, passes=1)          # the upper lid
    if hmph:
        pg.ink(Hd((112, -30), (128, -40)), width=2.4, passes=1)                  # a small "hmph"
        pg.ink(Hd((116, -14), (136, -16)), width=2.4, passes=1)
    brow_up = -54 if eyes == "shut" else -46
    pg.ink(Hd((0, -38), (18, brow_up), (42, -44)), width=5.6, passes=2)                 # the old dog's eyebrow
    for x in (4, 14, 24, 34, 44):
        pg.ink(Hd((x, brow_up + 6), (x + 5, brow_up - 8)), width=1.8, passes=1, alpha=170)   # its long grey hairs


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
    pg.hatch(L((20, -30), (0, -110), (30, -170), (60, -120), (70, -40)), angle=60, gap=13, alpha=70)
    pg.ink(body, width=4.6, closed=True)
    pg.ink(L((122, -8), (58, -18), (30, -74), (56, -126), (108, -128)), width=3.6)                 # the thigh
    pg.ink(L((70, 2), (74, -14), (118, -16), (124, -2)), width=3.4)                                # the hind paw
    pg.wash(near_leg, COAT)
    pg.ink(near_leg, width=4.0)
    pg.ink(L((166, -8), (167, 3)), width=2.2, passes=1)
    pg.ink(L((184, -8), (185, 3)), width=2.2, passes=1)
    pivot = L((150, -248))[0]
    head(pg, L((168, -296))[0], pivot, head_turn + lean, s, eyes, mouth, hmph)
    collar_band(pg, rot(L((112, -252), (146, -240), (178, -222)), pivot, head_turn * 0.4))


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
    pg.ink(list(c + n * w), width=thick, smooth=False)
    pg.ink(list(c - n * w), width=thick, smooth=False)
    foot = [paw + P(-w2 * 0.6, -w2 * 0.5), paw + P(w2 * 1.3, -w2 * 0.6), paw + P(w2 * 1.6, w2 * 0.1),
            paw + P(w2 * 1.2, w2 * 0.55), paw + P(-w2 * 0.5, w2 * 0.55)]
    pg.wash(foot, colour, amp=1.0)
    pg.ink(foot, width=thick * 0.9, closed=True)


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
        return 23 * PX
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
    h = h0 + (h1 - h0) * min(1.0, 1.7 * q) + (22 + 0.15 * abs(h1 - h0)) * np.sin(np.pi * q) * amp
    return x, h


def dog_standing(pg, u, off, amp=1.0, crouch=0.0, head_turn=0.0, eyes="open", mouth="shut", wag=0.0, sink=0.0):
    """The old dog on all fours, facing right, his middle at u on his track; his paws follow the ground.
    crouch lifts his front and sinks his seat, for getting up; off is where his track lies (the steps' middle)."""
    paws = {k: paw_at(u, k, amp) for k in HIPS}
    hind = (paws["hind_near"][1] + paws["hind_far"][1]) / 2
    front = (paws["front_near"][1] + paws["front_far"][1]) / 2
    pitch = -np.degrees(np.arctan2(front - hind, 160 * S)) - 18 * crouch
    lift = (hind + front) / 2
    step = 2 * np.pi * u / (CYCLE / 2)
    bob = 3.5 * np.sin(step) * amp
    root = P(u, FLOOR - lift + 8 + 30 * crouch + 36 * sink + bob) + off

    def B(*pts):                                               # body points, tipped with the climb
        return rot([root + P(x * S, y * S) for x, y in pts], root, pitch)

    def paw_pt(k):
        x, h = paws[k]
        return P(x, FLOOR - h - 4) + off
    torso = B((-122, -126), (-106, -168), (-30, -182), (55, -184), (112, -170), (142, -128), (132, -88),
              (40, -70), (-50, -74), (-110, -94))
    tail = B((-112, -150), (-136, -170), (-150, -196), (-148, -216))
    tail = rot(tail, tail[0], wag)
    darker = (204, 168, 120)
    for k, bend in (("hind_far", 1.0), ("front_far", 1.0)):
        hip = B((HIPS[k], -112))[0]
        if k.startswith("hind"):
            leg(pg, hip, paw_pt(k), 50 * S, 56 * S, 36 * S, 23 * S, darker, bend)
        else:
            leg(pg, hip, paw_pt(k), 46 * S, 52 * S, 30 * S, 23 * S, darker, bend)
    tail_shape(pg, tail)
    pg.wash(torso, COAT)
    pg.hatch(B((-100, -150), (-20, -160), (40, -150), (-20, -120), (-90, -118)), angle=70, gap=13, alpha=60)
    pg.ink(torso, width=4.6, closed=True)
    pg.ink(B((-40, -86), (-30, -104)), width=2.4, passes=1)                     # the belly fold
    for k, bend in (("hind_near", 1.0), ("front_near", 1.0)):
        hip = B((HIPS[k], -112))[0]
        if k.startswith("hind"):
            thigh = B((-120, -128), (-98, -156), (-56, -150), (-40, -114), (-62, -92), (-104, -96))
            pg.wash(thigh, COAT)
            leg(pg, hip, paw_pt(k), 50 * S, 56 * S, 38 * S, 25 * S, COAT, bend)
            pg.ink(thigh[1:5], width=3.8)
        else:
            leg(pg, hip, paw_pt(k), 46 * S, 52 * S, 32 * S, 25 * S, COAT, bend)
    pivot = B((118, -166))[0]
    hc = B((160, -214))[0]
    head(pg, hc, pivot, head_turn + pitch * 0.6 - 2.5 * np.sin(step + 0.8) * amp + 8 * sink, S, eyes, mouth,
         ear_swing=9 * np.sin(step + 1.6) * amp)
    collar_band(pg, rot(B((98, -178), (122, -168), (140, -150)), pivot, head_turn * 0.4))
    return root


def dog_lying(pg, ox, oy, s=1.15, eyes="shut", mouth="smile", tail_wag=0.0):
    """Flat out on the bed, chin on his paws, very pleased with himself. (ox, oy): his middle, on the blanket."""
    def L(*pts):
        return [P(ox + x * s, oy + y * s) for x, y in pts]
    tail_shape(pg, rot(L((-122, -30), (-150, -24), (-172, -10), (-178, 4)), P(ox - 122 * s, oy - 30 * s), tail_wag))
    body = L((-128, -8), (-130, -50), (-96, -92), (-20, -104), (60, -100), (118, -80), (140, -40), (130, -2), (40, 4), (-60, 4))
    pg.wash(body, COAT)
    pg.hatch(L((-110, -60), (-60, -94), (0, -96), (-40, -60), (-100, -40)), angle=70, gap=13, alpha=60)
    pg.ink(body, width=4.6, closed=True)
    thigh = L((-120, -10), (-122, -56), (-80, -76), (-40, -50), (-46, -10))
    pg.ink(thigh[1:], width=3.8)
    pg.ink(L((-46, -4), (-10, -6), (4, 2)), width=3.4)                         # the hind paw, tucked
    for dx in (0, 22):                                                         # front legs, stretched out
        f = L((96 + dx, -20), (150 + dx, -14), (196 + dx, -12), (204 + dx, 2), (150 + dx, 4), (100 + dx, 4))
        pg.wash(f, COAT if dx else (206, 170, 122))
        pg.ink(f, width=3.8, closed=True)
    pivot = P(ox + 132 * s, oy - 70 * s)
    head(pg, P(ox + 176 * s, oy - 58 * s), pivot, 6, s, eyes, mouth)
    collar_band(pg, [P(ox + 106 * s, oy - 94 * s), P(ox + 124 * s, oy - 72 * s), P(ox + 132 * s, oy - 44 * s)])


def arm(pg, path, width=74, wrist=56, thumb=1):
    """Her arm in a knitted sleeve, reaching along the path to an open hand."""
    from sketch import spline, _normals
    c = spline(path)
    n = _normals(c)
    w = np.linspace(width, wrist, len(c))[:, None] / 2
    left, right = c + n * w, c - n * w
    sleeve = list(left) + list(right[::-1])
    pg.wash(sleeve, SLEEVE, smooth=False)
    pg.ink(left, width=4.2, smooth=False)
    pg.ink(right, width=4.2, smooth=False)
    for f in np.linspace(0.12, 0.8, 6):                                                    # the knit
        i = int(f * (len(c) - 1))
        pg.ink([c[i] + n[i] * w[i] * 0.85, c[i] - n[i] * w[i] * 0.85], width=1.4, passes=1, alpha=120)
    i = len(c) - 1
    d = (c[-1] - c[-4]) / np.linalg.norm(c[-1] - c[-4])
    cuff = [c[-1] + n[-1] * w[-1] * 1.08 - d * 18, c[-1] + n[-1] * w[-1] * 1.08, c[-1] - n[-1] * w[-1] * 1.08, c[-1] - n[-1] * w[-1] * 1.08 - d * 18]
    pg.ink([cuff[0], cuff[3]], width=3.2, passes=1)
    # the open hand, in the arm's own frame: d along the arm, n across it; thumb on the side `thumb`
    def Hn(*pts):
        return [c[-1] + d * u + n[-1] * v * thumb for u, v in pts]
    hand = Hn((0, -26), (30, -30), (60, -30), (88, -24), (98, -12), (98, 4), (92, 18), (76, 26), (52, 28),
              (42, 34), (40, 50), (30, 54), (20, 40), (10, 28), (0, 24))
    pg.wash(hand, SKIN)
    pg.ink(hand, width=3.4, closed=True)
    for v in (-14, -2, 10):                                                               # the fingers
        pg.ink(Hn((56, v + 4), (90, v + 6)), width=1.7, passes=1, alpha=180)


# ---------------------------------------------------------------- the film
# 0 to 2.5 s her hands come in, he puts his nose up (the hook, silent); 2.5 to 3.2 they give up; 3.3 he peeks, then
# looks at the steps; 4.4 he gets up; 4.75 to 10.9 he walks up all four steps and onto the bed; 11.2 he flops, pleased;
# 11.5 "His idea, obviously."; 13.4 the real photo of the steps, "Link in bio".
HOOK_VIEW = (330, 1206, 1.62)                # the opening: close on the old dog, the first steps behind him
OX = 90                                      # where he sits
U0, U_END = OX + 100 * S, BX + 200           # his middle when he stands up, and on the bed
T_OUT, T_PEEK, T_LOOK, T_RISE, T_WALK, T_STOP, T_FLOP, T_LINE, T_END, T_ALL = 2.5, 3.3, 3.7, 4.6, 5.0, 11.0, 11.45, 11.7, 13.7, 16.3
T_LEAN, T_WINK = 4.35, 12.5                  # he leans forward before he gets up; he opens one eye at you, on the bed
ARM_FAR = [P(-40, 700), P(70, 930), P(200, 1150), P(318, 1236)]
ARM_NEAR = [P(-150, 860), P(-60, 1080), P(20, 1270), P(66, 1352)]
BACK = P(-260, -360)                         # the way her arms come in and go out


def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def track(t):
    """His middle on the track, and how much his legs swing (0 standing, 1 walking)."""
    k = (t - T_WALK) / (T_STOP - T_WALK)
    u = U0 + (U_END - U0) * smooth(k)
    speed = (U_END - U0) * 6 * k * (1 - k) / (T_STOP - T_WALK) if 0 < k < 1 else 0.0
    return u, min(1.0, speed / 110)


def depth(u):
    return D * 0.5 * smooth((u - 230) / 150)


def view(t):
    if t < T_RISE:
        return (HOOK_VIEW[0], HOOK_VIEW[1], HOOK_VIEW[2] + 0.05 * smooth(t / T_RISE))
    u, _ = track(t)
    off = depth(u)
    ground = FLOOR - terrain(u) + off[1]
    follow = (u + off[0] + 110, ground - 190, 1.3)
    hook_end = (HOOK_VIEW[0], HOOK_VIEW[1], HOOK_VIEW[2] + 0.05)
    k = smooth((t - T_RISE) / 1.4)
    cam = tuple(a + (b - a) * k for a, b in zip(hook_end, follow))
    if t >= T_STOP:
        uo = depth(U_END)
        rest = (U_END + uo[0] + 40, MATTRESS + uo[1] - 150, 1.5)
        k2 = smooth((t - T_STOP) / 1.1)
        cam = tuple(a + (b - a) * k2 for a, b in zip(cam, rest))
    return cam


def draw(t):
    """One drawing of the scene at time t (the drawings change twelve times a second, as hand animation does)."""
    pg = Page(W, H, seed=11, boil=int(round(t * 12)), grain=GRAIN, view=view(t))
    cam = (0, 0)
    pg.ink([P(-400, FLOOR + 2), P(BX + 1400, FLOOR - 1)], width=3.0, amp=1.0, passes=1)          # the floor
    for x in range(-400, int(BX) + 1400, 120):
        pg.ink([P(x, FLOOR + 30), P(x + 60, FLOOR + 28)], width=1.4, amp=0.6, passes=1, alpha=80)
    shadow(pg, 300, BX + 40)
    bed(pg, cam)
    steps(pg, cam)
    hands_in = (0.9 + 0.1 * smooth(t / 0.4)) * (1 - smooth((t - T_OUT) / 0.7))
    wiggle = P(0, 6 * np.sin(t * 9)) if t < T_OUT else P(0, 0)
    if t < T_RISE:
        shadow(pg, 50, 330)
        if hands_in > 0.01:
            arm(pg, [p + BACK * (1 - hands_in) + wiggle for p in ARM_FAR], thumb=1)
        turn = -22 + (-10) * smooth((t - 0.35) / 0.2)                         # already turned away; then the toss
        eyes, hmph = "shut", t < T_OUT + 0.4
        if t >= T_PEEK:
            eyes = "peek"
        if t >= T_LOOK:
            turn, eyes = -30 + 36 * smooth((t - T_LOOK) / 0.4), "open"
        lean = 9 * smooth((t - T_LEAN) / 0.2)
        dog_sitting(pg, OX, FLOOR - 4, head_turn=turn, eyes=eyes, hmph=hmph, lean=lean)
        if hands_in > 0.01:
            arm(pg, [p + BACK * (1 - hands_in) - wiggle for p in ARM_NEAR], thumb=-1)
        if t < T_OUT:
            for a, b in (((372, 1214), (398, 1200)), ((378, 1252), (406, 1250)), ((30, 1400), (6, 1412))):
                pg.ink([P(*a), P(*b)], width=2.2, passes=1)
    elif t < T_FLOP:
        u, amp = track(t)
        off = depth(u)
        crouch = 1 - smooth((t - T_RISE) / (T_WALK - T_RISE))
        sx = u - 40 + off[0]
        gy = FLOOR - terrain(u) + off[1]
        shadow(pg, sx - 110, sx + 150, gy)
        wag = 12 * np.sin(t * 11) if t < T_STOP else 4 * np.sin(t * 6)
        sink = smooth((t - T_STOP - 0.12) / (T_FLOP - T_STOP - 0.12))
        eyes = "shut" if sink > 0.5 or 7.4 < t < 7.5 else "open"            # a blink on the way up; eyes close as he settles
        dog_standing(pg, u, off, amp=amp, crouch=crouch, head_turn=-4 if t < T_STOP else 0, eyes=eyes, wag=wag, sink=sink)
    else:
        off = depth(U_END)
        x, y = U_END + off[0], MATTRESS + off[1]
        wag = 14 * np.sin((t - T_FLOP) * 10) * np.exp(-(t - T_FLOP) * 1.2)
        dog_lying(pg, x, y, eyes="peek" if T_WINK <= t < T_WINK + 0.6 else "shut", mouth="smile", tail_wag=wag)
        if t < T_FLOP + 0.35:                                                   # the plop
            for a, b in (((x - 200, y - 40), (x - 236, y - 70)), ((x + 260, y - 40), (x + 300, y - 66)),
                         ((x - 190, y + 4), (x - 236, y + 6)), ((x + 270, y + 2), (x + 312, y + 4))):
                pg.ink([P(*a), P(*b)], width=2.6, passes=1)
    return pg.image()


def end_card(tau):
    """The real thing: a buyer's own photo of the same steps, taped onto the page, then the link."""
    from PIL import ImageDraw
    from studio import font
    from reel_bed_fit import NIGHT, BUYER, pill
    page = np.empty((H, W, 3), np.float32)
    page[:] = np.array((247, 244, 238), np.float32) * GRAIN[..., None]
    im = Image.fromarray(page.astype(np.uint8)).convert("RGBA")
    z = 1.0 + 0.04 * min(tau / 2.6, 1.0)
    bw = int(600 * z)
    bh = int(BUYER.height * bw / BUYER.width)
    card = Image.new("RGBA", (bw + 36, bh + 36), (255, 255, 255, 255))
    card.paste(BUYER.resize((bw, bh), Image.LANCZOS), (18, 18))
    card = card.rotate(-2.0, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    cx, cy = W // 2, 750
    ImageDraw.Draw(sh).rectangle([cx - card.width // 2 + 10, cy - card.height // 2 + 16, cx + card.width // 2 + 10, cy + card.height // 2 + 16], fill=(60, 50, 40, 70))
    from PIL import ImageFilter
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    im.alpha_composite(card, (cx - card.width // 2, cy - card.height // 2))
    tape = Image.new("RGBA", (190, 54), (236, 226, 196, 170))
    for x, y, a in ((cx - card.width // 2 + 40, cy - card.height // 2 - 20, 8), (cx + card.width // 2 - 220, cy - card.height // 2 - 14, -6)):
        tt = tape.rotate(a, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(tt, (int(x), int(y)))
    d = ImageDraw.Draw(im)
    pill(d, "A buyer's own photo", W / 2, 200, fill=NIGHT, ink=(247, 244, 238), size=44)
    if tau > 1.0:
        k = smooth((tau - 1.0) / 0.3)
        pill(d, "Link in bio", W / 2, 1254 - (1 - k) * 18, size=60)
    return np.asarray(im.convert("RGB"))


_cache = {}


def frame(t):
    if t >= T_END:
        base = end_card(t - T_END)
    else:
        tq = int(t * 12) / 12.0
        if tq not in _cache:
            _cache.clear()
            _cache[tq] = draw(tq)
        base = _cache[tq]
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if t < T_OUT + 0.6:
        a = 1 - smooth((t - T_OUT - 0.2) / 0.4)
        caption(over, "He's 15.", 230, size=84, alpha=a)
        caption(over, "He does not accept help.", 340, size=76, alpha=a)
    if T_LINE <= t < T_END:
        k = smooth((t - T_LINE) / 0.3)
        caption(over, "His idea, obviously.", 260 + (1 - k) * 30, size=84, alpha=k)
    im = Image.alpha_composite(Image.fromarray(base).convert("RGBA"), over).convert("RGB")
    rng = np.random.default_rng(int(round(t * FPS)) + 3)                              # the film's grain, every frame:
    soft = np.asarray(Image.fromarray(rng.normal(128, 40, (H // 12, W // 12)).clip(0, 255).astype(np.uint8))  # fine, and a soft
                      .resize((W, H), Image.BICUBIC), np.float32)[..., None] - 128     # flicker of the paper that survives
    grain = rng.normal(0, 2.4, (H, W, 1)) + soft * 0.06                                # the encoder (no two frames alike)
    return np.clip(np.asarray(im, np.float32) + grain, 0, 255).astype(np.uint8)


def sound():
    from studio import Sound, music
    s = Sound(T_ALL)
    music(s, REPO / "reels/music/mixkit-comical-2.mp3", start=0.0, vol=0.28, fade_in=0.2, fade_out=1.4)
    s.hiss(0.0, 0.35, vol=0.05)                                    # her hands come in
    s.tick(0.6, hz=420, vol=0.10, decay=0.05)                       # hmph
    s.hiss(T_OUT, T_OUT + 0.5, vol=0.04)                            # and go
    s.tick(T_PEEK, hz=2600, vol=0.05)                               # one eye opens
    s.tick(T_WINK, hz=2600, vol=0.05)                               # and on the bed, at you
    s.thump(T_RISE + 0.1, hz=90, vol=0.12, decay=0.05)              # up he gets
    last = {}
    for i in range(int((T_STOP - T_WALK) * 60)):                     # a soft pad of paws on foam, each time one lands
        t = T_WALK + i / 60
        u, _ = track(t)
        for k in GAIT:
            n = int(u / CYCLE + GAIT[k])
            if k in last and n != last[k]:
                s.thump(t, hz=130, vol=0.045, decay=0.03)
            last[k] = n
    s.thump(T_FLOP, hz=70, vol=0.35, decay=0.12)                    # flop
    s.hiss(T_FLOP, T_FLOP + 0.5, vol=0.03)
    s.bell(T_END + 1.0, 783.99, vol=0.06, decay=0.8)
    return s


def still():
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "hook.png"
    Image.fromarray(frame(0.6)).save(path)
    print(path)


if __name__ == "__main__":
    if "--still" in sys.argv:
        still()
    elif "--at" in sys.argv:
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
        out = HERE / "stubborn-dog.mp4"
        render(out, T_ALL, frame, sound(), [0.6, 2.0, 3.9, 5.6, 7.6, 9.6, 12.6, 15.2])
        if "--sheet" not in sys.argv:
            problems = check(out, cuts=[T_END])
            print(problems or "check: ok")
            pieces.write_cut("up-again", "stubborn-dog", "brand/reels/up-again/reel_stubborn_dog.py", out, problems)
