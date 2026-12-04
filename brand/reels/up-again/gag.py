"""A style test for Up Again's drawn films (2026-12-04): one short gag, the same motion, drawn four ways.

Owner, 2026-12-04: "Get better at code animation first. scan for useful design, editing, production, whatever
useful film-making skills and repos out there, and create a unique style." The motion is anim.py (timing, follow
through, camera) and dog.py (the rig, the walk); this file is the set (the room, the bed, the real grey steps), the
gag's timing, and four looks to choose from:

    storybook   pencil and watercolour (sketch.py), the look of the drawn films so far (owner yes, 2026-12-03)
    paper       cut paper: flat pieces, a soft shadow under each, no lines, a print's grain
    line        ink line only on bare paper; the only colour is the steps (their real grey) and his rust collar
    line-dog    the same, with the dog in his own colours too: he and his steps are the only colour in an ink world

In both ink looks the bed is only lines and reads as a white box in the first frame. Adding "blanket" and "fold" to
ACCENT colours the blanket and the bed reads (style-line-dog-blanket.jpg, left as now, right with it). Not applied:
waits on the owner's pick.

The gag, 10.8 s in three shots: wide, he sits at the foot of the steps looking up at the bed; close, he turns to us,
deadpan, and sighs; wide, he gets up, walks up the four steps, gives us a look from the bed and flops. A test to
choose a look, not a film to post: it has no brief and no yes.

    python gag.py <look> [--sheet]     brand/reels/up-again/style-<look>.mp4 and its sheet of eight frames
    python gag.py side                 the looks made so far in one film: four as a 2 by 2 grid, else in a row
"""
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
import dog  # noqa: E402
from anim import Camera, Follow, ease, key, mix, on  # noqa: E402
from sketch import Page, paper_grain  # noqa: E402
from studio import FPS, H, W, Sound, caption, check, render  # noqa: E402

# ---- the set, in the rig's world pixels (dog.py: 9.5 to the inch), y down, the floor at 0 ----
S = 9.5
T, R, N = 7 * S, 4.5 * S, 4                 # the product: 4 steps of 7 in by 4.5 in, 18 in high, 16 in wide
D = np.array([-38.0, -22.0])                # the steps' 16 in width, drawn in a cartoon's shallow depth (receding up left)
TOP = -21 * S                               # a 21 in mattress (the page: beds up to about 23 in)
BL, LEN = -110.0, 76 * S                    # the bed's foot end (left) and its 76 in length; its head end, pillow, right
DB = np.array([-96.0, -56.0])               # the bed's depth (60 in, drawn shallow)
WALL_Y = -110                               # where the back wall meets the floor, behind the bed
OFF_X = D[0] * 0.45                         # he walks the middle of the steps' width, so sits this far left of their front
EDGES = [k * T for k in range(N + 1)]

WALL, FLOOR, SKIRT = (198, 207, 214), (226, 214, 196), (236, 232, 224)
SKY, MOON, FRAME, PRINT = (46, 58, 84), (246, 238, 204), (138, 90, 59), (240, 234, 220)
MATT, SHEET, BLANKET, WOOD, UNDER, PILLOW = (234, 230, 222), (242, 239, 232), (52, 66, 90), (138, 90, 59), (150, 140, 128), (250, 248, 243)
G_SIDE, G_RISER, G_TREAD = (132, 134, 138), (152, 154, 158), (178, 180, 183)


def ground(x):
    """The surface under x as drawn (y on the page): the floor and the treads at the middle of the steps' width;
    past the top step, the mattress behind them (the steps stand against the bed's side, as most owners place them)."""
    if x >= N * T:
        return TOP + 1.5 * D[1]
    return -R * min(max(np.floor(x / T) + 1, 0), N) + 0.45 * D[1]


def rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def quad(a, b, d):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return np.array([a, b, b + d, a + d], float)


def room():
    """The room back to front: (name, points, fill, depth, edge). fill None is a line; depth 1 is the dog's plane,
    less is further back (it moves less when the camera does)."""
    out = [("floor", rect(-3000, WALL_Y, 4000, 3000), FLOOR, 1.0, False),
           ("wall", rect(-3000, -3000, 4000, WALL_Y), WALL, 0.85, False),
           ("skirting", rect(-3000, WALL_Y - 16, 4000, WALL_Y), SKIRT, 0.85, True)]
    wx0, wy0, wx1, wy1 = 230, -900, 450, -620                 # the window over the bed: night
    out += [("window", rect(wx0 - 14, wy0 - 14, wx1 + 14, wy1 + 14), FRAME, 0.85, True),
            ("sky", rect(wx0, wy0, wx1, wy1), SKY, 0.85, True),
            ("moon", dog.ellipse(wx0 + 150, wy0 + 70, 24, 24), MOON, 0.85, True),
            ("bar", rect((wx0 + wx1) / 2 - 5, wy0, (wx0 + wx1) / 2 + 5, wy1), FRAME, 0.85, True),
            ("bar", rect(wx0, (wy0 + wy1) / 2 - 5, wx1, (wy0 + wy1) / 2 + 5), FRAME, 0.85, True)]
    px0, py0, px1, py1 = 20, -640, 190, -510                  # a picture on the wall: him, young, mid-leap
    out += [("picture", rect(px0, py0, px1, py1), FRAME, 0.85, True),
            ("print", rect(px0 + 12, py0 + 12, px1 - 12, py1 - 12), PRINT, 0.85, True)]
    leap = dog.pose(hip=(0, 0), pitch=-14, head=10, lid=0.0, ear=-30, tail=-40,
                    paws={"hind_far": dog.P(-70, 40), "hind_near": dog.P(-60, 46),
                          "front_far": dog.P(170, -10), "front_near": dog.P(178, 0)})
    c = np.array([(px0 + px1) / 2 - 6, (py0 + py1) / 2 + 6])
    for nm, pts, col in dog.parts(leap):
        out.append(("young_" + nm, c + (pts - (60, -10)) * 0.34, col, 0.85, col is not None and nm not in dog.NOLINE))
    # the bed, its near side against the back of the steps (one steps' width, D, behind their front)
    BR = BL + LEN
    out += [("under", rect(BL, -26, BR, 0) + D, UNDER, 1.0, False),
            ("foot_base", quad((BL, -24), (BL, -114), DB) + D, WOOD, 1.0, True),
            ("foot_mattress", quad((BL, -114), (BL, TOP), DB) + D, MATT, 1.0, True),
            ("top", quad((BL, TOP), (BR, TOP), DB) + D, SHEET, 1.0, True),
            ("mattress", rect(BL, TOP, BR, -114) + D, MATT, 1.0, True),
            ("base", rect(BL, -114, BR, -24) + D, WOOD, 1.0, True),
            ("leg", rect(BL + 8, -26, BL + 30, 0) + D, WOOD, 1.0, True)]
    x0, x1 = BL + 30, BR - 150                                 # the blanket: over the top and down the side; pillow bare
    out.append(("blanket", np.array([[x0 + DB[0], TOP + DB[1]], [x1 + DB[0], TOP + DB[1]], [x1, TOP], [x1 + 6, -150],
                                     [x1 - 160, -146], [x1 - 330, -158], [x1 - 520, -147], [x0, -160], [x0 - 14, TOP + 4]]) + D,
                BLANKET, 1.0, True))
    out.append(("fold", np.array([[x1 - 4, TOP + 2], [x1 - 30 + DB[0] * 0.7, TOP + DB[1] * 0.7]]) + D, None, 1.0, True))
    out += [("headboard", quad((BR, TOP - 150), (BR, -24), DB) + D, WOOD, 1.0, True),
            ("headboard_edge", rect(BR, TOP - 150, BR + 16, -24) + D, WOOD, 1.0, True)]
    out.append(("pillow", dog.smooth([(BR - 120, TOP + 2), (BR - 14, TOP + 2), (BR - 6 + DB[0] * 0.5, TOP - 30 + DB[1] * 0.5),
                                      (BR - 40 + DB[0] * 0.8, TOP - 40 + DB[1] * 0.8), (BR - 140 + DB[0] * 0.8, TOP - 36 + DB[1] * 0.8),
                                      (BR - 136, TOP - 22)], 6) + D, PILLOW, 1.0, True))
    # the steps: risers and treads (receding faces) first, then the near side and its ribs; true grey, as sold
    for k in range(N):
        x, y0, y1 = k * T, -k * R, -(k + 1) * R
        out.append(("riser", quad((x, y0), (x, y1), D), G_RISER, 1.0, True))
        for j in range(1, 5):
            a = np.array([x, y0 + (y1 - y0) * j / 5])
            out.append(("rib", np.array([a + D * 0.06, a + D * 0.94]), None, 1.0, True))
        out.append(("tread", quad((x, y1), (x + T, y1), D), G_TREAD, 1.0, True))
    prof = [(0, 0)] + [p for k in range(N) for p in ((k * T, -(k + 1) * R), ((k + 1) * T, -(k + 1) * R))] + [(N * T, 0)]
    out.append(("side", np.array(prof, float), G_SIDE, 1.0, True))
    for j in range(1, 2 * N):                                 # corduroy ribs along the side
        y = -j * R / 2 + R / 4
        out.append(("rib", np.array([[np.floor(-y / R) * T + 8, y], [N * T - 8, y]]), None, 1.0, True))
    out.append(("seam", np.array([[2 * T, -2 * R], [N * T, -2 * R]]), None, 1.0, True))
    c = np.array([0.0, -R / 2]) + D * 0.5                     # the small brown tag on the bottom step
    out.append(("tag", np.array([c + (-4, -10), c + (4, -10), c + (4, 10), c + (-4, 10)]), WOOD, 1.0, True))
    return out


ROOM = room()

# ---- the gag's timing ----
XS, X0, XB = -185.0, -145.0, 285.0          # where he sits; his hips once up (the walk starts); his hips on the bed
T1, T2 = 1.6, 3.7                           # the two cuts
T_UP, T_WALK, T_STOP, T_SET = 3.85, 4.25, 8.3, 8.6
T_LOOK, T_FLOP, T_DOWN = 8.75, 9.05, 9.4
END = 10.8
CUTS = [T1, T2]


def blink(t, at):
    return key(t, [(at, 0.0), (at + 0.067, 1.0, "in"), (at + 0.1, 1.0), (at + 0.2, 0.0, "out")])


def hx(t):
    return key(t, [(T_WALK, X0), (T_WALK + 0.6, X0 + 30, "in"), (T_STOP - 0.6, XB - 30, "lin"), (T_STOP, XB, "out")])


def walking(t):
    return dog.walk(hx(t), ground, X0, edges=EDGES)


def steps_between(a, b, u, lift=14.0):
    """Paws from a to b by u, each a quick step (lifted, not slid), one after another."""
    out = {}
    for i, nm in enumerate(("front_near", "front_far", "hind_near", "hind_far")):
        w = float(np.clip((u - i * 0.15) / 0.55, 0, 1))
        dist = float(np.hypot(*(b[nm] - a[nm])))
        out[nm] = a[nm] + (b[nm] - a[nm]) * ease(w) - np.array([0.0, lift * np.sin(np.pi * w) * min(dist / 20, 1)])
    return out


SIT = dog.sitting(XS, ground(XS))


def acting(t):
    """Everything but the ears: the pose at t, in the dog's own world."""
    breath = 0.012 * np.sin(2 * np.pi * t / 1.8)
    if t < T_UP:
        face = key(t, [(1.88, "side"), (2.05, "front"), (3.45, "front"), (3.62, "side")])
        head = SIT["head"] + key(t, [(1.80, -24.0), (1.88, -18.0), (2.05, 0.0, "out"), (2.75, 0.0), (3.05, -9.0), (3.42, 13.0, "out"),
                                     (3.62, 0.0), (T2, 0.0), (T_UP, 6.0)])
        look = key(t, [(1.88, np.array([0.7, -0.8])), (2.05, np.array([0.0, 0.0])), (3.45, np.array([0.0, 0.0])),
                       (3.62, np.array([1.0, 0.0]))])
        lid = key(t, [(0, 0.3), (1.88, 0.3), (2.05, 0.55), (2.75, 0.55), (3.05, 0.3), (3.4, 0.88), (3.62, 0.5)])
        lid += (1 - lid) * max(blink(t, 0.85), blink(t, 2.45))
        p = dog.pose(**SIT, face=face, lid=lid, look=look,
                     brow=key(t, [(2.05, -0.5), (2.3, -0.3), (2.75, -0.3), (3.05, -0.8), (3.45, -1.0), (3.62, -0.4)]),
                     squash=1 + breath + key(t, [(2.75, 0.0), (3.05, 0.07), (3.4, -0.12, "out"), (3.6, -0.03), (T2, 0.0), (T_UP, -0.06)]),
                     mouth="puff" if 3.08 <= t < 3.36 else "shut", tail=60.0)
        p["head"] = head
        return p
    if t < T_WALK:                                            # up: the hips rise past standing and settle, front paws step
        a, b = acting(T_UP - 1e-6), dog.pose(**walking(T_WALK), tail=-10.0, lid=0.4, look=np.array([1.0, 0.0]))
        u = (t - T_UP) / (T_WALK - T_UP)
        p = mix(a, b, ease(u, "back"))
        p["paws"] = steps_between(a["paws"], b["paws"], u)
        p["face"] = "side"
        return p
    if t < T_STOP:
        return dog.pose(**walking(t), tail=-10 + 12 * np.sin(2 * np.pi * 1.8 * t), lid=0.4 + 0.6 * blink(t, 6.2),
                        look=np.array([1.0, -0.3]), squash=1 + breath)
    stand = dict(hip=dog.P(XB, ground(XB) - dog.STAND), pitch=0.0, paws=dog.standing((XB, ground(XB) - dog.STAND), 0.0, ground(XB)))
    if t < T_FLOP + 0.1:
        a = dog.pose(**walking(T_STOP), tail=-10 + 12 * np.sin(2 * np.pi * 1.8 * T_STOP), lid=0.4, look=np.array([1.0, -0.3]))
        b = dog.pose(**stand, tail=-14.0, lid=0.4, look=np.array([1.0, -0.3]))
        p = mix(a, b, ease((t - T_STOP) / (T_SET - T_STOP)))
        p["paws"] = steps_between(a["paws"], b["paws"], (t - T_STOP) / (T_SET - T_STOP))
        p["face"] = key(t, [(T_LOOK - 0.08, "side"), (T_LOOK + 0.06, "front"), (T_FLOP, "front"), (T_FLOP + 0.08, "side")])
        p["lid"] = key(t, [(T_LOOK, 0.4), (T_LOOK + 0.1, 0.5), (T_FLOP, 0.5)])
        p["brow"] = key(t, [(T_LOOK, 0.0), (T_LOOK + 0.1, 0.35), (T_FLOP, 0.35), (T_FLOP + 0.1, 0.0)])
        p["mouth"] = "smile" if T_LOOK + 0.06 <= t < T_FLOP else "shut"
        p["look"] = key(t, [(T_LOOK, np.array([1.0, -0.3])), (T_LOOK + 0.1, np.array([0.0, 0.0])), (T_FLOP, np.array([0.0, 0.0]))])
        p["squash"] = 1 + breath + key(t, [(T_FLOP - 0.02, 0.0), (T_FLOP + 0.1, 0.05, "out")])
        return p
    a = acting(T_FLOP + 0.1 - 1e-6)                           # the flop: down past lying, squashed, then settled
    b = dog.pose(**dog.lying(XB, ground(XB)), lid=0.6, tail=20.0)
    u = (t - T_FLOP - 0.1) / (T_DOWN - T_FLOP - 0.1)
    p = mix(a, b, ease(u, "back") if u < 1 else 1.0)
    p["paws"] = mix(a["paws"], b["paws"], ease(u, "out"))
    p["face"] = "side"
    p["squash"] = key(t, [(T_FLOP + 0.1, 1.05), (T_DOWN, 0.84, "in"), (T_DOWN + 0.12, 1.04, "out"), (T_DOWN + 0.3, 1.0)]) + breath * 1.5
    p["head"] = key(t, [(T_FLOP + 0.15, a["head"]), (T_DOWN + 0.05, 24.0, "back"), (T_DOWN + 0.3, 18.0)])   # the head lands after the body
    p["lid"] = key(t, [(T_DOWN, 0.6), (9.9, 0.75), (10.4, 1.0)])
    p["mouth"] = "smile" if t > 9.7 else "shut"
    p["tail"] = 20 - 40 * max(blink(t, 9.7), blink(t, 10.05))  # two thumps on the blanket
    return p


# the ears trail the head (anim.Follow): where the head goes fast, they swing; the drive is sampled once, finely
_ts = np.arange(0, END + 0.2, 1 / (4 * FPS))
_pv = np.array([[*dog.pivot(a), a["pitch"] + a["head"]] for a in map(acting, _ts)])
_fol = [Follow(lambda t, k=k: np.interp(t, _ts, _pv[:, k]), END + 0.1, f=1.5, zeta=0.22) for k in range(3)]


SWAPS = [1.965, 3.535, T_LOOK - 0.01, T_FLOP + 0.04]      # the moments the face swaps between side and front


def pose_at(t):
    p = acting(t)
    swing = sum(g * (np.interp(t, _ts, _pv[:, k]) - _fol[k](t)) for k, g in enumerate((0.55, 0.5, 0.6)))
    p["ear"] = float(np.clip(swing, -40, 40))
    p["turn"] = 1 - 0.24 * max(0.0, 1 - min(abs(t - s) for s in SWAPS) / 0.07)
    return p


# ---- the camera: on ones (every frame), while the drawing changes on twos ----
HEAD = dog.pivot(acting(T1)) + (OFF_X, 0)
_target = np.array([[a["hip"][0] + OFF_X + 75, a["hip"][1] - 60] for a in map(acting, _ts)])
_cam = [Follow(lambda t, k=k: np.interp(t, _ts, _target[:, k]), END + 0.1, f=0.55, zeta=1.0) for k in range(2)]


def cam_x(t):
    if t < T1:
        return -45 + 6 * t / T1
    if t < T2:
        return HEAD[0] + 12 + 4 * (t - T1)
    return key(t, [(T_SET, _cam[0](T_SET)), (END, XB + OFF_X + 130)]) if t > T_SET else _cam[0](t)


def cam_y(t):
    if t < T1:
        return -228 - 4 * t / T1
    if t < T2:
        return HEAD[1] - 6 - 3 * (t - T1)
    return key(t, [(T_SET, _cam[1](T_SET)), (END, ground(XB) - 70)]) if t > T_SET else _cam[1](t)


def zoom(t):
    if t < T1:
        return 2.25 + 0.06 * t / T1
    if t < T2:
        return 4.0 + 0.12 * (t - T1) / (T2 - T1)
    return key(t, [(T2, 2.1), (6.0, 2.0), (T_SET, 2.05), (END, 2.6, "io")])


CAM = Camera(W, H, cam_x, cam_y, zoom)


def shapes(t):
    """Everything in the picture at t, back to front, in world pixels: the room, then him."""
    out = list(ROOM)
    for nm, pts, col in dog.parts(pose_at(t)):
        out.append(("dog_" + nm, pts + (OFF_X, 0), col, 1.0, col is not None and nm not in dog.NOLINE))
    return out


# ---- the looks: each turns the shapes into a frame ----
GRAIN = paper_grain(W, H)
PENS = {"dog": (80, 48, 30), "young": (80, 48, 30), "rib": (66, 72, 86), "seam": (66, 72, 86), "side": (66, 72, 86),
        "riser": (66, 72, 86), "tread": (66, 72, 86), "tag": (66, 72, 86), "blanket": (34, 42, 64), "fold": (34, 42, 64)}


def pen(name):
    return PENS.get(name.split("_")[0], (94, 66, 48))


def storybook(t, k, tc):
    pg = Page(W, H, seed=3, boil=k, grain=GRAIN)
    for name, pts, fill, depth, edge in shapes(t):
        q = CAM.to_frame(pts, tc, depth)
        z = CAM.at(tc, depth)[2]
        big = name in ("floor", "wall")
        if fill is not None:
            pg.wash(q, fill, smooth=False, amp=0 if big else 2.4, shift=(0, 0) if big else (4, 3), cover=edge,
                    bloom=not big, edge_dark=None if big else 0.9)
        if edge or fill is None:
            pg.pen = pen(name)
            w = (1.3 if name in ("rib", "fold", "dog_mouth") else 3.0 if name.startswith(("dog", "young")) else 2.6)
            pg.ink(q, width=w * z ** 0.6 / 1.6, closed=fill is not None, smooth=False, amp=0.9, passes=2 if w > 2 else 1)
    return pg.image()


_RNG = np.random.default_rng(11)
_PAPER_TEX = np.asarray(Image.fromarray(_RNG.normal(128, 30, (H // 3, W // 3)).clip(0, 255).astype(np.uint8))
                        .resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1)), np.float32)[..., None] / 128.0


def paper(t, k, tc):
    """Cut paper: each piece flat, a soft shadow under it, edges a hair rough (they shift on each drawing)."""
    SSP = 2
    canvas = Image.new("RGB", (W * SSP, H * SSP), (247, 244, 238))
    rng = np.random.default_rng(k)
    for name, pts, fill, depth, edge in shapes(t):
        q = CAM.to_frame(pts, tc, depth) * SSP
        z = CAM.at(tc, depth)[2]
        if fill is None:                                       # lines become thin cut strips (ribs, the mouth)
            ImageDraw.Draw(canvas).line([tuple(p) for p in q], fill=(70, 66, 64) if name.startswith("dog") else (120, 122, 126),
                                        width=max(2, int(2.2 * z ** 0.6 * SSP / 1.6)), joint="curve")
            continue
        if len(q) > 6:
            q = q + rng.normal(0, 0.5 * SSP, q.shape)
        poly = [tuple(p) for p in q]
        if name not in ("floor", "wall") and edge:
            x0, y0 = np.floor(q.min(0)).astype(int) - 24
            x1, y1 = np.ceil(q.max(0)).astype(int) + 24
            x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W * SSP), min(y1, H * SSP)
            if x1 > x0 + 2 and y1 > y0 + 2:
                m = Image.new("L", (x1 - x0, y1 - y0), 0)
                off = np.array([4.0, 7.0]) * z ** 0.5 * SSP / 1.6
                ImageDraw.Draw(m).polygon([(p[0] - x0 + off[0], p[1] - y0 + off[1]) for p in q], fill=120)
                m = m.filter(ImageFilter.GaussianBlur(2.5 * SSP * z ** 0.5))
                canvas.paste((40, 34, 30), (x0, y0, x1, y1), m)
        ImageDraw.Draw(canvas).polygon(poly, fill=tuple(int(v) for v in fill))
    out = np.asarray(canvas.resize((W, H), Image.LANCZOS), np.float32)
    return np.clip(out * (0.93 + 0.07 * _PAPER_TEX), 0, 255).astype(np.uint8)


ACCENT = {"side", "riser", "tread", "tag", "dog_collar", "dog_tag", "dog_eye", "dog_nose", "young_eye", "young_nose",
          "sky", "dog_glint", "dog_lid"}


def line(t, k, tc, dog_too=False):
    """Ink on bare paper; colour only where it matters: the steps in their real grey, his rust collar, the night
    (dog_too: and the dog himself)."""
    pg = Page(W, H, seed=5, boil=k, grain=GRAIN)
    for name, pts, fill, depth, edge in shapes(t):
        if name in ("floor", "wall"):
            continue
        q = CAM.to_frame(pts, tc, depth)
        z = CAM.at(tc, depth)[2]
        if fill is not None:
            col = fill if name in ACCENT or (dog_too and name.startswith("dog_")) else (247, 244, 238)
            if name == "dog_lid" and not dog_too:
                col = (247, 244, 238)
            pg.wash(q, col, smooth=False, amp=1.2, shift=(0, 0), cover=True, bloom=False, edge_dark=None)
        if edge or fill is None:
            w = 1.2 if name in ("rib", "seam", "fold", "dog_mouth") else 3.4
            pg.ink(q, width=w * z ** 0.6 / 1.6, closed=fill is not None, smooth=False, amp=0.7, passes=1, breaks=0.4,
                   colour=(35, 42, 51))
    return pg.image()


LOOKS = {"storybook": storybook, "paper": paper, "line": line, "line-dog": lambda t, k, tc: line(t, k, tc, True)}
LINE = "He's 14. The bed is still his."


def frame_fn(look):
    draw = LOOKS[look]

    def frame(t):
        k = int(round(on(t, 2) * FPS))                         # the drawing: a new one every second frame, never
        td = max(on(t, 2), max([0.0] + [c for c in CUTS if c <= t]))   # one from before a cut
        im = Image.fromarray(draw(td, k, t)).convert("RGBA")   # the camera of this very frame: it moves on ones
        over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if t < T2 - 0.15:
            caption(over, LINE, 560, size=72, alpha=min(1.0, t / 0.2, (T2 - 0.15 - t) / 0.25))
        im = np.asarray(Image.alpha_composite(im, over).convert("RGB"), np.float32)
        rng = np.random.default_rng(int(round(t * FPS)) + 3)    # a fine grain, new every frame: no two frames alike
        return np.clip(im + rng.normal(0, 2.0, (H, W, 1)), 0, 255).astype(np.uint8)
    return frame


def sound():
    s = Sound(END)
    s.pad(0.0, END, [196.0, 246.9, 293.7], vol=0.022, attack=0.8, release=1.4)
    s.hiss(2.78, 3.05, vol=0.03, smooth=40)                     # in through the nose
    s.hiss(3.06, 3.5, vol=0.06, smooth=14, flutter=22)          # the sigh, out through floppy lips
    last = {}
    for t in np.arange(T_WALK, T_STOP, 1 / 240):               # a soft tap each time a paw lands
        for nm, ph in dog.PHASE.items():
            n = int(np.floor((hx(t) - X0) / 66.5 + ph))
            if nm in last and n > last[nm]:
                s.tick(t, hz=900 if "front" in nm else 700, vol=0.05, decay=0.012)
            last[nm] = n
    s.thump(T_DOWN, hz=70, vol=0.35)
    for at in (9.7, 10.05):
        s.thump(at + 0.07, hz=95, vol=0.12, decay=0.05)
    return s


NAMES = {"storybook": "1 Storybook", "paper": "2 Paper", "line": "3 Ink", "line-dog": "4 Ink, dog in colour"}


def side_by_side():
    """The looks made so far in one film to compare on a phone: a row of three, or a 2 by 2 grid of four, each
    panel numbered at its foot."""
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    looks = [n for n in LOOKS if (HERE / f"style-{n}.mp4").exists()]
    font = r"C\:/Windows/Fonts/arialbd.ttf"                  # ffmpeg wants the drive's colon escaped
    lab = ";".join(f"[{i}:v]scale=540:960,drawbox=y=900:h=60:w=540:color=white@0.85:t=fill,"
                   f"drawtext=fontfile='{font}':text='{NAMES[n]}':x=18:y=915:fontsize=30:fontcolor=0x232A33[p{i}]"
                   for i, n in enumerate(looks))
    pads = "".join(f"[p{i}]" for i in range(len(looks)))
    grid = (f"{pads}xstack=inputs=4:layout=0_0|w0_0|0_h0|w0_h0[v]" if len(looks) == 4
            else f"{pads}hstack=inputs={len(looks)}[v]")
    out = HERE / "style-side-by-side.mp4"
    subprocess.run([ff, "-y", "-loglevel", "error", *sum((["-i", str(HERE / f"style-{n}.mp4")] for n in looks), []),
                    "-filter_complex", f"{lab};{grid}", "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-crf", "21",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    print(out.name, looks, f"{out.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    if sys.argv[1] == "side":
        side_by_side()
        sys.exit()
    look = sys.argv[1]
    mp4 = HERE / f"style-{look}.mp4"
    render(mp4, END, frame_fn(look), sound(), [0.3, 1.2, 2.3, 3.3, 4.6, 6.2, 8.9, 10.5])
    if "--sheet" not in sys.argv:
        print(check(mp4, cuts=CUTS) or "check: pass")
