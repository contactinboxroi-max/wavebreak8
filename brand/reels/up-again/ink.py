"""The look of Up Again's drawn films from 2026-12-04, and the set every one of them shares.

The look is the owner's pick of the style test (gag.py; owner, 2026-12-04: "My pick: 4, ink with the dog in colour,
plus one fix."; docs/owner-decisions.md): ink lines on bare paper, colour only on the dog, the steps (their real
grey), the blanket (the fix: as bare lines the bed read as a white box) and the night. People are ink only.

The set, in the rig's world pixels (dog.py: 9.5 to the inch), y down, the floor at 0: the bedroom, the bed with its
mattress top at 21 in (the page: beds up to about 23 in), and the steps as sold: 4 steps of 7 in by 4.5 in, 18 in
high, 16 in wide, grey corduroy, a small brown tag on the bottom step. The steps stand against the bed's near side.

    draw(shapes, cam, tc, k)   one frame of the look: shapes are (name, points, fill, depth, edge), back to front
    backdrop(), bed(...), steps(), ground(x, steps)   the set's pieces and the surface under x
    finish(im, t)              the film's grain, new every frame (studio.check fails a repeated frame)"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))   # studio.py
import dog  # noqa: E402
from sketch import Page, paper_grain  # noqa: E402
from studio import H, W  # noqa: E402

S = 9.5
T, R, N = 7 * S, 4.5 * S, 4                 # the product: 4 steps of 7 in by 4.5 in, 18 in high, 16 in wide
D = np.array([-38.0, -22.0])                # the steps' 16 in width, drawn in a cartoon's shallow depth (receding up left)
TOP = -21 * S                               # a 21 in mattress (the page: beds up to about 23 in)
BL, LEN = -110.0, 76 * S                    # the bed's foot end (left) and its 76 in length; its head end, pillow, right
BR = BL + LEN
DB = np.array([-142.0, -82.0])              # the bed's depth: 60 in, at the same slant as the steps' 16 in (D)
WALL_Y = -110                               # where the back wall meets the floor, behind the bed
OFF_X = D[0] * 0.45                         # he walks the middle of the steps' width, so sits this far left of their front
EDGES = [k * T for k in range(N + 1)]
FLOOR_Y = 0.45 * D[1]                       # the floor under him, at the middle of the steps' width

WALL, FLOOR = (198, 207, 214), (226, 214, 196)
SKY, MOON, FRAME, PRINT = (46, 58, 84), (246, 238, 204), (138, 90, 59), (240, 234, 220)
MATT, SHEET, BLANKET, WOOD, UNDER, PILLOW = (234, 230, 222), (242, 239, 232), (52, 66, 90), (138, 90, 59), (150, 140, 128), (250, 248, 243)
TOP_B, LUMP = (64, 80, 107), (76, 94, 124)   # the blanket's lit top, her rise under it
THROW = (188, 108, 66)                      # his own small blanket on hers, near his collar's colour
G_SIDE, G_RISER, G_TREAD = (132, 134, 138), (152, 154, 158), (178, 180, 183)
PAPER, INK = (247, 244, 238), (35, 42, 51)
RIB = (104, 106, 112)                       # the corduroy's ribs, a darker grey: in ink they read as "concrete"
SKIN, CHEEK, SWEATER, TROUSERS = (238, 206, 180), (232, 168, 150), (146, 166, 138), (96, 104, 120)

# the only parts that keep their colour; everything else is bare paper inside its ink line
ACCENT = {"side", "riser", "tread", "tag", "sky", "blanket", "blanket_top", "lump", "dent", "throw", "under",
          "young_eye", "young_nose"}
# people keep their colour like the dog (2026-12-04: drawn white, she read as "a ghost" and "a mannequin" to two cold
# readers): skin, a sage sweater, dark trousers, black hair


def ground(x, steps=True):
    """The surface under x as drawn (y on the page): the floor, the treads at the middle of the steps' width when the
    steps are there, and past the top step the mattress behind them."""
    if steps and x >= N * T:
        return TOP + 1.5 * D[1]
    if not steps:
        return FLOOR_Y
    return -R * min(max(np.floor(x / T) + 1, 0), N) + FLOOR_Y


def rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def quad(a, b, d):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return np.array([a, b, b + d, a + d], float)


def backdrop(picture=None):
    """Floor, wall, the night window over the bed, and, when `picture` gives its top left corner, a picture of him
    young, mid-leap. None by default: his-spot's second cold readers took the framed dog for "another dog; maybe it
    died" (2026-12-04)."""
    out = [("floor", rect(-3000, WALL_Y, 4000, 3000), FLOOR, 1.0, False),         # no skirting: on bare paper its
           ("wall", rect(-3000, -3000, 4000, WALL_Y), WALL, 0.85, False)]          # lines and wash came out of the
    # bed's far end at mattress height, "stray lines poke out of the bed's right side" (C3, C4 readers, 2026-12-04)
    wx0, wy0, wx1, wy1 = 230, -900, 450, -620
    out += [("window", rect(wx0 - 14, wy0 - 14, wx1 + 14, wy1 + 14), FRAME, 0.85, True),
            ("sky", rect(wx0, wy0, wx1, wy1), SKY, 0.85, True),
            ("moon", dog.ellipse(wx0 + 150, wy0 + 70, 24, 24), MOON, 0.85, True),
            ("bar", rect((wx0 + wx1) / 2 - 5, wy0, (wx0 + wx1) / 2 + 5, wy1), FRAME, 0.85, True),
            ("bar", rect(wx0, (wy0 + wy1) / 2 - 5, wx1, (wy0 + wy1) / 2 + 5), FRAME, 0.85, True)]
    if picture is None:
        return out
    px0, py0 = picture
    px1, py1 = px0 + 170, py0 + 130
    out += [("picture", rect(px0, py0, px1, py1), FRAME, 0.85, True),
            ("print", rect(px0 + 12, py0 + 12, px1 - 12, py1 - 12), PRINT, 0.85, True)]
    leap = dog.pose(hip=(0, 0), pitch=-14, head=10, lid=0.0, ear=-30, tail=-40,
                    paws={"hind_far": dog.P(-70, 40), "hind_near": dog.P(-60, 46),
                          "front_far": dog.P(170, -10), "front_near": dog.P(178, 0)})
    c = np.array([(px0 + px1) / 2 - 6, (py0 + py1) / 2 + 6])
    for nm, pts, col in dog.parts(leap):
        out.append(("young_" + nm, c + (pts - (60, -10)) * 0.34, col, 0.85, col is not None and nm not in dog.NOLINE))
    return out


def on_top(x, depth):
    """A point on the mattress top: x along the bed, depth 0 at its near edge to 1 at its far edge."""
    return np.array([x, TOP]) + DB * depth + D


def bed(dent=None, sleeper=False, foot=BL, head=True, head_left=False, wiggle=0.0):
    """The bed, its near side against the back of the steps (one steps' width, D, behind their front), its left end
    at x = foot (its foot end, or its head end when head_left). dent: the x of the hollow an old dog's years of
    sleeping left in the blanket, near the near edge. sleeper: her, asleep, her head on the pillow and her body a long
    rise in the blanket; head False leaves her head to the film (awake, turned, her arms). HER_HEAD(foot, head_left) is
    where it rests. head_left puts the pillow and the tall headboard at the left end, the end we see, and her two feet
    as bumps under the blanket at the right, so a hollow by them can only be a dog's spot (his-spot's cold readers,
    2026-12-04: a hollow on the near half of the bed read as a person's side, "or is 'he' a person who died?")."""
    BL, BR = foot, foot + LEN
    out = [("under", rect(BL, -26, BR, 0) + D, UNDER, 1.0, False),
           ("foot_base", quad((BL, -24), (BL, -114), DB) + D, WOOD, 1.0, True),
           ("foot_mattress", quad((BL, -114), (BL, TOP), DB) + D, MATT, 1.0, True),
           ("top", quad((BL, TOP), (BR, TOP), DB) + D, SHEET, 1.0, True),
           ("mattress", rect(BL, TOP, BR, -114) + D, MATT, 1.0, True),
           ("base", rect(BL, -114, BR, -24) + D, WOOD, 1.0, True),
           ("leg", rect(BL + 8, -26, BL + 30, 0) + D, WOOD, 1.0, True)]
    x0, x1 = (BL + 70, BR - 16) if head_left else (BL + 30, BR - 70)     # the blanket, under the pillow's near half so
    # the pillow lies on it (on the bare sheet, white on white, it read as "a floating oval": C3 readers, 2026-12-04)
    out.append(("blanket", np.array([[x0 + DB[0], TOP + DB[1]], [x1 + DB[0], TOP + DB[1]], [x1, TOP], [x1 + 6, -150],
                                     [x1 - 160, -146], [x1 - 330, -158], [x1 - 520, -147], [x0, -160], [x0 - 14, TOP + 4]]) + D,
                BLANKET, 1.0, True))
    out.append(("blanket_top", np.array([[x0 + DB[0], TOP + DB[1]], [x1 + DB[0], TOP + DB[1]], [x1, TOP], [x0 - 14, TOP + 4]]) + D,
                TOP_B, 1.0, True))                # the top in the light, the side in shade: the bed's edge reads
    fold = (x0 + 4, x0 + 30) if head_left else (x1 - 4, x1 - 30)                   # the turned down edge, pillow side
    out.append(("fold", np.array([[fold[0], TOP + 2], [fold[1] + DB[0] * 0.7, TOP + DB[1] * 0.7]]) + D, None, 1.0, True))
    if dent is not None:                       # his spot: his own small blanket on hers, over the near edge, and the
        out += throw(dent)                     # hollow his years pressed into it
    lo = 150 if head_left else 70              # the board at the left end: the headboard when the head is there
    out += [("footboard", quad((BL, TOP - lo), (BL, -24), DB) + D, WOOD, 1.0, True),       # a bed from either end
            ("footboard_edge", rect(BL - 16, TOP - lo, BL, -24) + D, WOOD, 1.0, True)]
    if not head_left:                          # no board at the foot when the head is at the left: drawn, it read as a wall
        out += [("headboard", quad((BR, TOP - 150), (BR, -24), DB) + D, WOOD, 1.0, True),
                ("headboard_edge", rect(BR, TOP - 150, BR + 16, -24) + D, WOOD, 1.0, True)]
    m, e = (1, BL) if head_left else (-1, BR)                                     # the pillow, mirrored along the bed
    out.append(("pillow", dog.smooth([(e + m * 120, TOP + 2), (e + m * 14, TOP + 2), (e + m * 6 + DB[0] * 0.5, TOP - 30 + DB[1] * 0.5),
                                      (e + m * 40 + DB[0] * 0.8, TOP - 40 + DB[1] * 0.8), (e + m * 140 + DB[0] * 0.8, TOP - 36 + DB[1] * 0.8),
                                      (e + m * 136, TOP - 22)], 6) + D, PILLOW, 1.0, True))
    if sleeper:                                # her body under the covers, on her side facing us: ankles, knees, hip,
        out += body(*((BR - 62, BL + 118) if head_left else (BL + 40, BR - 118)))  # waist, shoulder, up to her head
        if head_left:                          # her two feet, toes up under the blanket: someone is asleep in this bed
            out += feet(BR - 40, wiggle)
    if sleeper and head:                       # her head on the pillow, turned to us, asleep
        out += her_head(HER_HEAD(foot, head_left), facing=1 if not head_left else -1)
    return out


BODY = ([0, .08, .3, .52, .62, .74, .88, .96, 1], [3, 4, 4.5, 9, 9, 6.5, 9, 8.5, 5])   # along her, feet to head:
# how high (in) the covers stand over her ankles, knees, hip, waist, shoulder. 4 to 5 in read as no one: "a floating
# head", "an empty sofa" (all six readers of C1 to C3, 2026-12-04)


def body(a, b, prof=BODY):
    """Her body under the covers from x = a (her feet) to x = b (under her head): the covers' top in ink along the
    middle of the bed, lit a shade lighter than the blanket and coming down to it with no line at its foot."""
    u = np.linspace(0.0, 1.0, 40)
    ridge = np.array([on_top(x, 0.6) + (0, -h * S) for x, h in zip(a + u * (b - a), np.interp(u, *prof))])
    base = np.array([on_top(x, 0.38) for x in np.linspace(b, a, 8)])
    return [("lump", np.vstack([ridge, base]), LUMP, 1.0, False), ("lump_top", dog.spline(ridge, per=2), None, 1.0, True)]


def feet(x, wiggle=0.0):
    """Her two feet under the blanket at x along the bed, toes up: two narrow bumps, the far one a little higher;
    wiggle 0 to 1 tips them (she feels him settle against them)."""
    out = []
    for depth, h in ((0.72, 32.0), (0.52, 28.0)):
        c = on_top(x, depth)
        k = 1 + 0.25 * wiggle * (1 if depth > 0.6 else -0.6)
        out.append(("lump", dog.smooth([c + (-16, 4), c + (-13, -h * 0.75 * k), c + (-5, -h * k), c + (5, -h * 0.85 * k),
                                        c + (11, 4)], 5), LUMP, 1.0, True))
    return out


def throw(x, a=-70.0, b=64.0, deep=0.34):
    """His own small blanket at x along the bed: on the top from the near edge to `deep`, over the near edge and a
    little way down the side, and the round hollow his years pressed into it (no ink line inside: version 1's
    hollow, lines on the navy, read as "a sniff line" and "a smudge" off his nose)."""
    e = TOP + D[1]                             # the near top edge, on the page
    pts = [on_top(x + a + 8, deep), on_top(x - 10, deep + 0.03), on_top(x + b - 6, deep - 0.02), (x + b + 4 + D[0], e + 1),
           (x + b + D[0], e + 40), (x + 30 + D[0], e + 47), (x - 30 + D[0], e + 41), (x + a + 6 + D[0], e + 49),
           (x + a + D[0], e + 2)]
    out = [("throw", dog.smooth(pts, 4), THROW, 1.0, True),
           ("fold", np.array([(x + a + 2 + D[0], e + 1), (x + b + 2 + D[0], e + 1)]), None, 1.0, True)]
    c = on_top(x, deep * 0.5)
    for j in range(6):                         # the hollow: rings, each a little darker and smaller, no edge
        f = 1 - j * 0.14
        out.append(("throw", dog.ellipse(c[0] + j, c[1] + j * 0.6, 48 * f, 11 * f, n=32),
                    tuple(v * (0.93 - 0.05 * j) for v in THROW), 1.0, False))
    return out


def HER_HEAD(foot=BL, head_left=False):
    return on_top(foot + (92 if head_left else LEN - 92), 0.55) + (0, -34)


# her hair: two caps of the ball, the top (down to her forehead) and the back (round to her ears and her nape), so in
# profile the hairline bends behind the ear (one tilted cap cut straight across her face, "a helmet")
HAIR = [(np.array([0.0, -1.0, 0.12]) / np.hypot(1.0, 0.12), np.radians(47.0)),
        (np.array([0.0, -0.25, -0.97]) / np.hypot(0.25, 0.97), np.radians(95.0))]


def _turn(p, yaw, nod):
    """Head space (x right, y down, z toward us) to view space: nod (degrees, down positive) about x, then yaw
    (degrees, toward +x positive) about y."""
    p = np.atleast_2d(np.asarray(p, float))
    a, b = np.radians(nod), np.radians(yaw)
    y = p[:, 1] * np.cos(a) + p[:, 2] * np.sin(a)
    z = -p[:, 1] * np.sin(a) + p[:, 2] * np.cos(a)
    return np.stack([p[:, 0] * np.cos(b) + z * np.sin(b), y, -p[:, 0] * np.sin(b) + z * np.cos(b)], 1)


def _on(x, y):
    """The point of the unit ball at (x, y) on its front, and the ball's two surface directions there (right, down)."""
    q = np.array([x, y, np.sqrt(max(1.0 - x * x - y * y, 0.0))])
    t1 = np.cross([0.0, 1.0, 0.0], q)
    t1 /= np.linalg.norm(t1)
    return q, t1, np.cross(q, t1)


def _seen_cap(c, alpha, n=72):
    """The part of a cap of the unit ball (centre direction c in view space, angular radius alpha) that faces us, as an
    outline in view x, y: its rim where the rim is on our side, closed along the ball's edge where it is not."""
    c = np.asarray(c, float) / np.linalg.norm(c)
    u = np.cross(c, [0.0, 0.0, 1.0] if abs(c[2]) < 0.9 else [1.0, 0.0, 0.0])
    u /= np.linalg.norm(u)
    v = np.cross(c, u)
    phi = np.linspace(0, 2 * np.pi, n, endpoint=False)
    rim = np.cos(alpha) * c + np.sin(alpha) * (np.cos(phi)[:, None] * u + np.sin(phi)[:, None] * v)
    vis = rim[:, 2] >= 0
    if vis.all():
        return rim[:, :2]
    if not vis.any():                          # the rim all behind: the cap is all behind, or holds the whole front
        return None if c[2] < 0 else np.stack([np.cos(phi), np.sin(phi)], 1)
    start = next(i for i in range(n) if vis[i] and not vis[i - 1])
    run = [rim[(start + k) % n] for k in range(n) if vis[(start + k) % n]][:int(vis.sum())]
    ta, tb = np.arctan2(run[0][1], run[0][0]), np.arctan2(run[-1][1], run[-1][0])
    d = (ta - tb) % (2 * np.pi)                # back along the ball's edge from the run's end to its start, the way
    mid = tb + d / 2                           # that stays inside the cap
    if np.cos(mid) * c[0] + np.sin(mid) * c[1] < np.cos(alpha):
        d -= 2 * np.pi
    edge = [(np.cos(tb + d * k), np.sin(tb + d * k)) for k in np.linspace(0, 1, 24)[1:-1]]
    return np.vstack([np.array(run)[:, :2], np.array(edge)])


def _outline(nose, n=36):
    """Her face's outline, the unit circle; where the tip of her nose stands out past it (her head turned), the line
    runs out round the tip and back, so it never cuts across her nose (it did, as she looked down at him in his-spot,
    2026-12-04). nose: bridge, tip, base, in the same units. Returns the outline and the two points where the nose
    leaves and rejoins the circle (None when the tip is inside)."""
    b, t, s = (np.asarray(p, float) for p in nose)
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    circle = np.stack([np.cos(a), np.sin(a)], 1)
    if np.hypot(*t) <= 1.0:
        return circle, None

    def cross(p, q):                           # where the segment from p (inside) to q (outside) meets the circle
        p = p * min(1.0, 0.999 / max(np.hypot(*p), 1e-9))
        d = q - p
        A, B, C = d @ d, 2 * p @ d, p @ p - 1
        return p + d * (-B + np.sqrt(max(B * B - 4 * A * C, 0.0))) / (2 * A)

    c1, c2 = cross(b, t), cross(s, t)
    a1, a2, at = (np.arctan2(p[1], p[0]) for p in (c1, c2, t))
    da = (a1 - a2) % (2 * np.pi)               # round the circle from c2 to c1, the way that misses the tip
    if (at - a2) % (2 * np.pi) < da:
        da -= 2 * np.pi
    arc = [(np.cos(a2 + da * k), np.sin(a2 + da * k)) for k in np.linspace(0, 1, n)]
    return np.vstack([arc, [c1, t, c2]]), (c1, c2)


def her_head(h, awake=0.0, facing=1, scale=1.0, wince=0.0, smile=0.0, turn=0.4, nod=0.0, look=(0.0, 0.0)):
    """Her head as a ball that turns, the way a professional head turn rig works (Blender draws a face on a 3D head;
    Live2D, Spine and Rive bend one): eyes, brows, nose, mouth, cheeks, hair and bun sit on the ball, so as she turns
    the far eye narrows and slides toward the nose, the nose reaches the edge, the hair and the bun come round. The
    owner, shown four still faces (2026-12-04): "I don't want to choose a static option. I want it to stay fluid.
    professional." turn: 0 faces us, 1 is full profile toward `facing`; nod: degrees down; look: where the eyes aim
    in the face, -1 to 1 each way; awake 0 shut, 1 open; wince over 0.5 squeezes them; smile 0 to 1."""
    yaw = facing * 90.0 * turn
    R = np.array([30.0, 34.0]) * scale
    c = np.asarray(h, float) + np.array([0.0, 2.0]) * scale

    def P(pts):                                # head space to the page, and how much each point faces us
        q = _turn(pts, yaw, nod)
        return c + q[:, :2] * R, q[:, 2]

    out = []
    bun, bz = P(np.array([0.0, -0.8, -0.6]) * 1.12)
    bun = ("her_hair", dog.ellipse(bun[0, 0], bun[0, 1], 0.34 * R[0], 0.32 * R[1], n=18), INK, 1.0, True)
    if bz[0] < 0:
        out.append(bun)                        # behind her head when she faces us: only its top shows
    bridge, tip, base = _on(0.0, 0.17)[0], _on(0.0, 0.27)[0] * 1.15, _on(0.0, 0.34)[0]
    nose, _ = P([bridge, tip, base])
    face, sides = _outline((nose - c) / R)
    out.append(("her_face", c + face * R, SKIN, 1.0, True))
    for d, alpha in HAIR:
        hair = _seen_cap(_turn(d, yaw, nod)[0], alpha)
        if hair is not None:
            out.append(("her_hair", c + hair * R * 1.06, INK, 1.0, True))
    if bz[0] >= 0:
        out.append(bun)

    def mark(name, pts, fill=None, edge=True, least=0.12, cut=True):
        q, z = P(pts)
        if z.mean() <= least:                  # a part turned to the ball's edge is gone
            return
        n = (q - c) / R                        # where it falls in her outline, the unit circle
        r = np.hypot(n[:, 0], n[:, 1])
        if cut and fill is not None:           # a patch of colour is cut by her outline, as on a ball
            q = c + n * np.minimum(1.0, 0.97 / np.maximum(r, 1e-9))[:, None] * R
        elif cut:                              # a line stops at her outline, never runs across it (the far eye's
            q = q[r < 0.97]                    # lid mid-blink crossed it in the first head-turn clip, 2026-12-04)
            if len(q) < 2:
                return
        out.append((name, q, fill, 1.0, edge))

    ring = np.linspace(0, 2 * np.pi, 14, endpoint=False)
    for sx in (-1, 1):                         # her cheeks
        q, t1, t2 = _on(0.5 * sx, 0.33)
        mark("her_cheek", [q + t1 * 0.2 * np.cos(a) + t2 * 0.13 * np.sin(a) for a in ring], CHEEK, False)
    if sides is None:                          # her nose, inside her face: its line
        out.append(("her_nose", nose, None, 1.0, True))
    else:                                      # standing out past her cheek, her outline draws it; inside, its sides
        for a, b in ((nose[0], c + sides[0] * R), (c + sides[1] * R, nose[2])):
            if np.hypot(*(b - a)) > 2.0:
                out.append(("her_nose", np.array([a, b]), None, 1.0, True))
    u = np.linspace(-1, 1, 7)
    curve = 0.25 + 0.75 * smile                # a little soft even at rest
    mouth = [_on(0.17 * k, 0.56 + curve * (0.04 * (1 - k * k) - 0.02))[0] for k in u]
    q, z = P(mouth)
    if (z > 0.08).sum() >= 2:
        out.append(("her_lash", q[z > 0.08], None, 1.0, True))
    lx, ly = look
    seen = [P(_on(0.36 * sx + 0.06 * lx, 0.02 + 0.05 * ly)[0]) for sx in (-1, 1)]    # each open eye's centre
    for i, sx in enumerate((-1, 1)):           # her eyes and brows
        q, z = seen[i]                         # an open eye is a dark oval that aims where she looks, drawn flat on
        n = (q[0] - c) / R                     # the page, narrowing only a little as she turns (fully foreshortened,
        w = 0.10 * (0.6 + 0.4 * z[0])          # a profile eye is a sliver; cartoons keep it round)
        room = np.sqrt(max(1.0 - n[1] ** 2, 0.0)) - abs(n[0]) - 0.03          # to her outline at that height
        if z[0] < seen[1 - i][1][0]:           # the far eye narrows between her nose and her outline, then is gone,
            w = min(w, room)                   # its lid and brow with it (the first clip, 2026-12-04: it bulged past
        else:                                  # the outline, and its shut lid flickered on the edge mid-blink); the
            n[0] -= np.sign(n[0]) * max(w - room, 0.0)                         # near eye keeps its width, set back
        if w <= 0.05 or z[0] <= 0.12:
            continue
        e, t1, t2 = _on(0.36 * sx, 0.02)
        inner = -sx                            # the end of the brow nearer her nose
        if wince > 0.5:                        # squeezed shut: a > and a <, the brows pulled down to the nose
            mark("her_lash", [e + t1 * 0.11 * -inner + t2 * -0.07, e + t1 * 0.07 * inner, e + t1 * 0.11 * -inner + t2 * 0.07])
            continue
        if awake < 0.5:                        # shut: a soft curve, low in the middle
            mark("her_lash", [e + t1 * 0.11 * k + t2 * (0.05 * (1 - k * k)) for k in u])
        else:
            p = c + n * R
            out.append(("her_eye", dog.ellipse(p[0], p[1], w * R[0], 0.135 * R[1], n=14), INK, 1.0, False))
        mark("her_lid", [e + t1 * 0.13 * k + t2 * (-0.27 + 0.04 * k * k) for k in u])
    return out


def arm(path, width=32.0, wrist=24.0, thumb=1, sleeve=0.55):
    """Her arm as shapes, ink only: a knitted sleeve rolled to the elbow, a bare forearm, an open hand past the end of
    the path. Drawn after stubborn-dog's arm (its cold reads: "arms like pipes" until the sleeves were rolled), at
    this scale; thumb 1 or -1 picks the side the thumb is on."""
    from sketch import _normals, spline
    c = spline(np.asarray(path, float))
    n = _normals(c)
    w = np.linspace(width, wrist, len(c))[:, None] / 2
    i0 = int(sleeve * len(c))
    w[i0:] *= 0.82                             # the forearm, slimmer than the sleeve
    left, right = c + n * w, c - n * w
    out = [("her_sleeve", np.vstack([left[:i0 + 1], right[:i0 + 1][::-1]]), SWEATER, 1.0, True),
           ("her_arm", np.vstack([left[i0:], right[i0:][::-1]]), SKIN, 1.0, True)]
    for f in np.linspace(0.12, sleeve - 0.08, 4):                                   # the knit
        i = int(f * (len(c) - 1))
        out.append(("her_knit", np.array([c[i] + n[i] * w[i] * 0.85, c[i] - n[i] * w[i] * 0.85]), None, 1.0, True))
    out.append(("her_cuff", np.array([c[i0] + n[i0] * w[i0 - 1] * 1.15, c[i0] - n[i0] * w[i0 - 1] * 1.15]), None, 1.0, True))
    d = (c[-1] - c[-4]) / np.linalg.norm(c[-1] - c[-4])
    k = 0.43                                   # stubborn-dog drew at 22 px an inch

    def Hn(*pts):
        return np.array([c[-1] + d * u * k + n[-1] * v * k * thumb for u, v in pts])
    hand = Hn((0, -26), (30, -30), (60, -30), (88, -24), (98, -12), (98, 4), (92, 18), (76, 26), (52, 28),
              (42, 34), (40, 50), (30, 54), (20, 40), (10, 28), (0, 24))
    out.append(("her_hand", dog.smooth(hand, 3), SKIN, 1.0, True))
    for v in (-14, -2, 10):                                                         # the fingers
        out.append(("her_finger", Hn((56, v + 4), (90, v + 6)), None, 1.0, True))
    return out


def steps():
    """The steps, risers and treads (receding faces) first, then the near side and its ribs; true grey, as sold."""
    out = []
    for k in range(N):
        x, y0, y1 = k * T, -k * R, -(k + 1) * R
        out.append(("riser", quad((x, y0), (x, y1), D), G_RISER, 1.0, True))
        for j in range(1, 5):
            a = np.array([x, y0 + (y1 - y0) * j / 5])
            out.append(("rib", np.array([a + D * 0.06, a + D * 0.94]), None, 1.0, True))
        out.append(("tread", quad((x, y1), (x + T, y1), D), G_TREAD, 1.0, True))
    prof = [(0, 0)] + [p for k in range(N) for p in ((k * T, -(k + 1) * R), ((k + 1) * T, -(k + 1) * R))] + [(N * T, 0)]
    out.append(("side", soft(prof, {1 + 2 * k for k in range(N)} | {2 * N}), G_SIDE, 1.0, True))
    for j in range(1, 2 * N):                 # corduroy ribs along the side
        y = -j * R / 2 + R / 4
        out.append(("rib", np.array([[np.floor(-y / R) * T + 8, y], [N * T - 8, y]]), None, 1.0, True))
    out.append(("seam", np.array([[2 * T, -2 * R], [N * T, -2 * R]]), None, 1.0, True))
    c = np.array([0.0, -R / 2]) + D * 0.5     # the small brown tag on the bottom step
    out.append(("tag", np.array([c + (-4, -10), c + (4, -10), c + (4, 10), c + (-4, 10)]), WOOD, 1.0, True))
    return out


def soft(pts, corners, r=9.0):
    """A polygon with the corners at these indices rounded (r pixels back along each side): the steps' foam noses."""
    pts = np.asarray(pts, float)
    out = []
    for i, p in enumerate(pts):
        if i not in corners:
            out.append(p)
            continue
        a, b = pts[i - 1] - p, pts[(i + 1) % len(pts)] - p
        p1, p2 = p + a / np.linalg.norm(a) * r, p + b / np.linalg.norm(b) * r
        out += [(1 - u) ** 2 * p1 + 2 * u * (1 - u) * p + u ** 2 * p2 for u in np.linspace(0, 1, 6)]
    return np.array(out)


def dog_shapes(pose, at=(OFF_X, 0.0)):
    """The dog as shapes for draw(): at shifts him to the middle of the steps' width (the default). His haunch is
    drawn without its line while it is still small, as he sits or gets up (outlined, it read as a ring, a button on
    his hip, mid-move: his-spot's frames, 2026-12-04)."""
    return [("dog_" + nm, pts + at, col, 1.0, col is not None and nm not in dog.NOLINE
             and not (nm == "haunch" and pose["sit"] < 0.7)) for nm, pts, col in dog.parts(pose)]


GRAIN = paper_grain(W, H)


def untangle(pts):
    """The outline without the small loops a tight bend ties in it (inside a bent knee or elbow): PIL fills a loop as
    a hole and the ink draws its edges, a see-through notch in the leg (never-use-them's climb, 2026-12-04)."""
    p = np.asarray(pts, float)
    i = 0
    while i < len(p) - 3:
        a, r = p[i], p[i + 1] - p[i]
        c, s = p[i + 2:-1][: len(p) // 2], np.diff(p[i + 2:], axis=0)[: len(p) // 2]   # a loop is the short way round
        den = r[0] * s[:, 1] - r[1] * s[:, 0]
        with np.errstate(divide="ignore", invalid="ignore"):
            t = ((c[:, 0] - a[0]) * s[:, 1] - (c[:, 1] - a[1]) * s[:, 0]) / den
            u = ((c[:, 0] - a[0]) * r[1] - (c[:, 1] - a[1]) * r[0]) / den
        hit = np.nonzero((np.abs(den) > 1e-9) & (t > 0) & (t < 1) & (u > 0) & (u < 1))[0]
        if len(hit):
            p = np.vstack([p[:i + 1], a + t[hit[0]] * r, p[i + 3 + hit[0]:]])
        else:
            i += 1
    return p


def draw(shapes, cam, tc, k):
    """One frame of the look: k numbers the drawing (its lines wobble a little on each new one), tc is the camera's
    time (the camera moves on every frame while the drawing changes on twos)."""
    pg = Page(W, H, seed=5, boil=k, grain=GRAIN)
    for name, pts, fill, depth, edge in shapes:
        if name in ("floor", "wall"):
            continue
        q = cam.to_frame(pts, tc, depth)
        z = cam.at(tc, depth)[2]
        if fill is not None:
            q = untangle(q)
            col = fill if name in ACCENT or name.startswith(("dog_", "her_")) or fill == INK else PAPER
            pg.wash(q, col, smooth=False, amp=0.4 if name == "her_eye" else 1.2, shift=(0, 0), cover=True, bloom=False,
                    edge_dark=None)            # her eye is small: the usual wobble bit a notch out of it (2026-12-04)
        if edge or fill is None:
            w = (2.2 if name == "her_knit" else 1.2 if name in ("rib", "seam", "fold", "crease", "dog_mouth", "her_lash", "her_lid",
                                                             "her_finger") else 3.4)
            pg.ink(q, width=w * z ** 0.6 / 1.6, closed=fill is not None, smooth=False, amp=0.7, passes=1, breaks=0.4,
                   colour=RIB if name == "rib" else INK)
    return pg.image()


def finish(im, t, fps=30):
    """A fine grain, new on every frame, over the finished picture: no two frames alike."""
    rng = np.random.default_rng(int(round(t * fps)) + 3)
    return np.clip(np.asarray(im, np.float32) + rng.normal(0, 2.0, (H, W, 1)), 0, 255).astype(np.uint8)


if __name__ == "__main__":
    # the checks: the steps' top tread is 18 in up and the mattress 3 in above it; the floor is flat without the steps;
    # a dent and a sleeper add their parts; only the accent parts and the dog keep their colour
    assert abs(-ground(N * T - 1) + FLOOR_Y - 18 * S) < 1e-6 and ground(10, steps=False) == FLOOR_Y
    assert abs(TOP + 18 * S + 3 * S) < 1e-6                     # the mattress 3 in above the top tread
    names = {n for n, *_ in bed(dent=285, sleeper=True)}
    assert {"throw", "lump", "her_face", "her_hair"} <= names and "throw" not in {n for n, *_ in bed()}
    left = bed(dent=380, sleeper=True, foot=-177, head_left=True)          # the head at the left: her feet, two bumps
    assert sum(n == "lump" for n, *_ in left) == 3 and HER_HEAD(-177, True)[0] < 0 < on_top(380, 0.2)[0]
    assert "headboard" not in {n for n, *_ in left}                       # no board at the foot
    assert all(np.isfinite(p).all() and len(p) >= 2 for _, p, *_ in backdrop() + bed(285, True) + steps())
    eyes = lambda **kw: sum(n == "her_eye" for n, *_ in her_head(np.zeros(2), 1.0, 1, 1.0, **kw))   # her turning head:
    assert eyes(turn=0.0) == 2 and eyes(turn=1.0) == 1           # in profile the far eye has gone behind
    tip = max(q[:, 0].max() for n, q, *_ in her_head(np.zeros(2), 1.0, 1, 1.0, turn=1.0) if n == "her_face")
    assert tip > 33.0                                             # and her outline goes out round her nose
    knee, _ = dog._leg(np.zeros(2), np.array([0.0, 45.0]), dog.HIND, -1.0, 30, 16)   # a hind leg folded to step up:
    assert len(untangle(knee)) < len(knee) and len(untangle(untangle(knee))) == len(untangle(knee))   # its loop cut
    calm = dog.ellipse(0, 0, 40, 20)
    assert np.array_equal(untangle(calm), calm)                   # an outline with no loop is left as it is
    for k in np.linspace(0, 1, 41):                               # the outline stays one closed shape all the way round
        f = next(q for n, q, *_ in her_head(np.zeros(2), 1.0, -1, 1.0, turn=k, nod=20.0) if n == "her_face")
        g = np.vstack([f, f[:1]])
        area = 0.5 * np.sum(g[:-1, 0] * g[1:, 1] - g[1:, 0] * g[:-1, 1])
        assert abs(abs(area) - np.pi * 30 * 34) < 0.12 * np.pi * 30 * 34, (k, area)
    for k in np.linspace(0, 1, 41):                               # turning, shut or open, nothing but her nose and
        for a in (0.0, 1.0):                                      # hair crosses her outline
            for n, q, *_ in her_head(np.zeros(2), a, 1, 1.0, turn=k, nod=12.0, look=(0.9, 0.5)):
                if n not in ("her_nose", "her_hair", "her_face"):
                    assert ((q / (30.0, 34.0) - (0, 2 / 34.0)) ** 2).sum(1).max() < 1.0, (n, k, a)
    print("ink ok")
