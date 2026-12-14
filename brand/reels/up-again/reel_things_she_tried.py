"""things-she-tried (B1 of the books test, the books arm): funny failed home fixes, then the steps (2026-12-06).

The piece: experts/brands/up-again/pieces/things-she-tried/ (its idea, chain and shots files). Drawn in the look the
owner picked on 2026-12-04 (ink.py), with the shared dog (dog.py), her (person.py) and motion (anim.py); the pillow
stairs, her kneel and her bun when she faces us are drawn here, in this file only.
"Things she tried / before the steps:" stays on screen to the end card; under it each try's number shows in full from
its first frame; the steps get none. No window in any scene (v7: in some scenes and not in others).

    A  0.0  "1. Pillow stairs": the whole bed from the side, so it reads as a bed from frame 0. He sits by cushions
            stacked like stairs against it; the camera moves in; he climbs on, hind paws on the bottom cushion, front
            paws on the next, and the stack sags and slides sideways under him for a second till he sits on the flat
            heap. A flat look at us. (v7 reader 27: "I never see the dog try it".)
    B  3.2  "2. Lifting him": she kneels behind him, bent over, her near hand under his chest, her far one at his
            rear, and lifts: she gets him partway, his paws about 8 in off the floor, and at the top she winces; she
            sets him gently back on his feet, he sits, and her hand goes to her lower back while she winces down at
            him. He keeps his own length (v8's long tube read "strange, not funny"), she never looks at us (v8:
            "blank"), and nothing drops. The footstool is gone: with the shared dog his head reaches the top of the
            bed from any stool, so it could not fail on screen.
    C  6.3  The steps, close: he gets up and trots up them onto the bed, the camera going with him; he flips round
            (a cut-out turn, no thin in-between) and looks back down; a cut to the room, wide, all of her inside it
            with room to spare (v8: "cut off by the left edge"): her, standing by the
            bed, smiling, eyes shut, a hand on her chest.
    END 9.0 a buyer's own photo of the same steps, "Bed steps for small old dogs", "Link in bio", for 2.4 s.

    python reel_things_she_tried.py              the film, its sheet and the check (stages 1 to 3 must be done)
    python reel_things_she_tried.py --at 0 3.1   stills of those moments, in the scratch folder named by OUT"""
import os
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
REPO = HERE.parent.parent.parent
sys.path.insert(0, str(HERE.parent))
import dog  # noqa: E402
import ink  # noqa: E402
import person  # noqa: E402
from anim import Camera, ease, key, mix, on, rot  # noqa: E402
from studio import FPS, H, W, Sound, caption  # noqa: E402

OUT = Path(os.environ.get("WB8_SCRATCH", tempfile.gettempdir())) / "anim" / "things-she-tried"
LINES = ("Things she tried", "before the steps:")
BED = -200.0                             # the bed's head end, at the left: its headboard and pillow
T_B, T_C, T_END = 3.2, 6.7, 9.0          # the lift, the steps, the end card (v10: her back beat 0.4 s longer)
END = T_END + 2.4
CUTS = [T_B, T_C, T_END]                 # and T_WIDE, added below
LABELS = [(0.0, "1. Pillow stairs"), (T_B, "2. Lifting him")]   # none on the steps
LABEL_SIZE, LABEL_Y = 76, 505
FL = ink.FLOOR_Y
S = ink.S

ROOM = [s for s in ink.backdrop() if s[0] not in ("window", "sky", "moon", "bar")] + ink.bed(foot=BED, head_left=True)
STEPS = ink.steps()
OX = ink.OFF_X                           # the dog is drawn this far left of his rig's x


def breath(t):
    return 0.012 * np.sin(2 * np.pi * t / 1.9)


# ---- the props, drawn here: soft cushions and the folded blanket ----
def cushion(x0, x1, y0, h, name="pillow", fill=ink.PILLOW, d=0.8, puff=6.0):
    """A soft cushion lying on its side against the bed: its front from x0 to x1, from y0 (its bottom) up h; its top
    and its left end recede by the steps' depth (ink.D), so it reads as a block, not a flat shape. Returns its outline
    and the seam along its front's top edge."""
    q = ink.D * d
    box = [(x0, y0), (x1, y0), (x1, y0 - h), (x1 + q[0], y0 - h + q[1]), (x0 + q[0], y0 - h + q[1]), (x0 + q[0], y0 + q[1])]
    c = np.mean(box, axis=0)
    pts = []
    for a, b in zip(box, box[1:] + box[:1]):              # each side bulges out a little: stuffed, not boxed
        m = (np.array(a) + b) / 2
        out = m - c
        pts += [a, m + out / (np.linalg.norm(out) + 1e-9) * puff]
    seam = [(x0 + 6, y0 - h + 3), ((x0 + x1) / 2, y0 - h + 1), (x1 - 6, y0 - h + 3)]
    return [(name, dog.smooth(pts, 5), fill, 1.0, True), ("fold", np.array(seam), None, 1.0, True)]


def moved(shapes, dx, dy, ang):
    """Shapes turned by ang degrees about their middle (positive: clockwise on screen) and moved by (dx, dy)."""
    c = np.mean(shapes[0][1], axis=0)
    return [(n, rot(q, c, ang) + (dx, dy), f, d, e) for n, q, f, d, e in shapes]


# ---- A: pillow stairs; he climbs on and they sag and slide out from under him ----
XS_A = -128.0                            # his seat in A: far enough in that the wide first frame has all of him
# the stairs she built: a couch cushion, the bed's spare blanket folded, a bed pillow and a small cushion, stacked
# like stairs against the bed's side up to the top of the mattress. Each: (x0, x1, bottom, height, degrees) stacked,
# then after the sag (spread out low, slid right, the top ones furthest), its name and fill, and how late in the sag
# it starts (the top ones go first: the stack tips away from him)
PILE = [((-27, 243, 0, 44, 0), (-37, 253, 0, 26, 0), "pillow", ink.PILLOW, 0.25),
        ((55, 245, -44, 56, 0), (118, 318, -18, 18, -3), "blanket", ink.BLANKET, 0.12),
        ((119, 247, -100, 60, 0), (232, 368, -6, 26, 5), "pillow", ink.PILLOW, 0.05),
        ((175, 249, -160, 62, 0), (322, 410, 0, 24, 9), "pillow", ink.PILLOW, 0.0)]
SAG0, SAG1 = 1.3, 2.3                    # the stack goes over a whole second: a slow sag and slide, never a drop
PAW1 = (0.35, 0.65)                      # up: front paws on the bottom cushion
CLIMB = (0.65, 1.15)                     # on: front paws on the blanket, hind paws on the bottom cushion
SETTLE = (1.55, 2.3)                     # he sinks with it into a sit on the flat heap
A_US = (2.4, 2.52)                       # his face to us, flat


def sag(t, lag=0.0):
    return ease((t - SAG0 - lag) / (SAG1 - SAG0 - lag))


def cushion_at(i, t):
    up, flat, _, _, lag = PILE[i]
    u = sag(t, lag)
    return [a + (b - a) * u for a, b in zip(up, flat)], u


def pile(t):
    out = []
    for i, (up, flat, name, fill, lag) in enumerate(PILE):
        (x0, x1, y0, h, ang), u = cushion_at(i, t)
        tip = 10.0 * np.sin(np.pi * u) * (i > 0)                   # the upper ones tip as they slide off
        out += moved(cushion(x0, x1, y0, h, name, fill, puff=6 + 3 * u), 0, 0, ang + tip)
    return out


def tread(i, t, x):
    """His paw on cushion i at x (its place before the sag), carried along: the rig point on its top."""
    (x0, x1, y0, h, ang), u = cushion_at(i, t)
    return dog.P(x + x0 - PILE[i][0][0], y0 - h + FL)


SIT_A = dog.sitting(XS_A, FL)
LEVEL = -SIT_A["pitch"]                  # the head level on a sitting dog (the same for every seat)
HEAP = dog.sitting(-5.0, PILE[0][1][2] - PILE[0][1][3] + FL)    # sitting on the flattened couch cushion


def a_up():
    hip = dog.P(-115, FL - 80)
    c = dog.chest_of(hip, -15)
    return dog.pose(hip=hip, pitch=-15.0, head=8.0, lid=0.3, look=dog.P(0.8, -0.8), tail=-10.0,
                    paws={"hind_far": dog.P(-119, FL), "hind_near": dog.P(-109, FL),
                          "front_far": dog.P(c[0] + 8, -44 + FL), "front_near": dog.P(c[0] + 18, -44 + FL)})


def a_on(t):
    """Climbing on: hind paws on the bottom cushion, front paws on the blanket, carried as they go."""
    return dog.pose(hip=dog.P(10, FL - 130), pitch=-34.0, head=24.0, lid=0.2, look=dog.P(0.6, -1.0), tail=-10.0,
                    paws={"hind_far": tread(0, t, 6), "hind_near": tread(0, t, 16),
                          "front_far": tread(1, t, 101), "front_near": tread(1, t, 111)})


def act_a(t):
    sit = dog.pose(**{**SIT_A, "head": LEVEL + 6}, lid=0.45, look=dog.P(0.7, -0.6), squash=1 + breath(t), tail=40.0)
    if t < PAW1[0]:
        return sit
    up = a_up()
    if t < PAW1[1]:
        u = (t - PAW1[0]) / (PAW1[1] - PAW1[0])
        p = mix(sit, up, ease(u, "back"))
        p["paws"] = dog.steps_between(sit["paws"], up["paws"], u, lift=30.0)
        return p
    on_ = a_on(t)
    if t < CLIMB[1]:
        u = (t - CLIMB[0]) / (CLIMB[1] - CLIMB[0])
        p = mix(up, on_, ease(u))
        p["paws"] = dog.steps_between(up["paws"], on_["paws"], u, lift=42.0)
        return p
    heap = dog.pose(**{**HEAP, "head": LEVEL - 4}, lid=0.55, look=dog.P(0.0, 0.2), tail=40.0, squash=1 + breath(t))
    w = ease((t - SETTLE[0]) / (SETTLE[1] - SETTLE[0]))
    p = mix(on_, heap, w)
    p["paws"] = mix(on_["paws"], heap["paws"], w)
    p["lid"] = 0.2 + 0.35 * w
    if t > SAG0:                                                  # his eyes go down to it as it goes
        p["look"] = dog.P(0.4, 0.9 * (1 - w))
    us = key(t, [(A_US[0], 0.0), (A_US[1], 1.0, "out")])
    if us > 0:
        p["lid"] = 0.55 + 0.45 * dog.blink(t, 2.85)
        p["look"] = dog.P(0.0, 0.0)
    if us > 0.5:
        p["face"] = "front"
    return p


# ---- her, kneeling (person.py stands her; a kneel is her knees set by hand, here) ----
def kneel(x, facing, lean, hands, **face):
    """Her, up on both knees, her hips at x: her ankles behind her, so each knee lands on the floor under her hip,
    and her shoes turned over, toes back, as a kneeling foot lies. Only in B, where her feet stay out of the frame."""
    f = facing
    hip = dog.P(x - f * 26 * np.sin(np.radians(lean)), FL - 166 + 10 * (1 - np.cos(np.radians(lean))))
    feet = {"far": dog.P(x - f * 138, FL + 14), "near": dog.P(x - f * 150, FL + 16)}
    return person.pose(hip=hip, lean=lean, facing=f, feet=feet, hands=hands, thumb={"far": 1, "near": 1}, **face)


SHOE = (64, 58, 54)                      # a dark shoe, its sole up (a white one, toes back, read as "a blob of a foot")


def kneel_leg(p, side):
    """One kneeling leg, drawn here: the thigh down to the knee on the floor under her hip, the shin back along the
    floor, shortened as it goes away from us (person.py's full shin, flat on the page, read as "a long rubbery
    tube"), and the shoe lying sole up, its toe on the floor behind."""
    f = p["facing"]
    top = person.at(p, -6 if side == "far" else 6, 0)
    knee = dog.P(top[0] + f * 10, FL - 6 + (2 if side == "near" else 0))
    ankle = knee + dog.P(-f * (86 if side == "far" else 94), -10)
    trousers = dog.smooth(dog._tube([top, knee, ankle], 58, 34)[::2], 4)
    shoe = dog.smooth([ankle + dog.P(f * x, y) for x, y in
                       ((10, -16), (-4, -20), (-26, -10), (-44, 2), (-46, 10), (-30, 12), (6, 12), (14, 0))], 4)
    sole = np.array([ankle + dog.P(f * x, y) for x, y in ((-4, -19), (-26, -9), (-43, 3))])
    return [("her_leg", trousers, ink.TROUSERS, 1.0, True), ("her_shoe", shoe, SHOE, 1.0, True),
            ("fold", sole, None, 1.0, True)]


def her_parts(p, layer="all"):
    out, legs = [], iter(("far", "far", "near", "near"))
    for n, q, c, d, e in person.parts(p, layer):
        if p.get("kneel") and n in ("her_leg", "her_shoe"):
            side = next(legs)
            if n == "her_leg":
                out += kneel_leg(p, side)
            continue
        if n == "her_face":
            out.append(bun(p))                                    # behind her face and hair: only its top shows
        out.append((n, q, c, d, e))
    return out


# ---- B: she lifts him with both hands, gets him partway up, her back gives, and she sets him gently down ----
# (v8 stretched him into a long tube, which read "strange, not funny", and the lift had no outcome: reader 32)
HER_B = -150.0                           # her hips, kneeling behind him, facing the way he faces
XH = HER_B + 190.0                       # his hips, standing on the floor in front of her, his rear by her hands
STAND_B = dog.P(XH, FL - dog.STAND)
SIT_B = dog.sitting(XH - 14.0, FL)       # where he ends: sitting, set down
UP = 85.0                                # how far she gets him: his paws about 8 in off the floor (they hang 8
                                         # lower), the bed 21 in
LIFT = (T_B + 0.35, T_B + 1.05)          # up, with both hands
OUCH = T_B + 1.05                        # at the top her back gives: a wince
DOWN = (T_B + 1.4, T_B + 2.0)            # she sets him gently back on his feet
SITS = (T_B + 2.0, T_B + 2.3)            # and he sits
BACK = (T_B + 2.05, T_B + 2.35)          # her near hand goes to her lower back; she straightens a little


def act_b(t):
    """Standing on the floor, looking up at the bed; lifted level, all four paws a little off the floor, legs hanging
    loose, his face calm; set back down on his feet and he sits, looking up at the bed again. Nothing drops."""
    up = UP * (key(t, [(LIFT[0], 0.0), (LIFT[1], 1.0, "io")]) - key(t, [(DOWN[0], 0.0), (DOWN[1], 1.0, "io")]))
    wob = 3.0 * np.sin(2 * np.pi * (t - OUCH) / 0.5) * ((t > OUCH) & (t < DOWN[0]))    # her arms shake a little
    hip = STAND_B + (0.0, -up + wob)
    paws = dog.standing(hip, 0.0, FL)
    off = up / UP
    hang = {k: v + (3 * off if "front" in k else -3 * off, -up + wob + 8 * off) for k, v in dog.standing(STAND_B, 0.0, FL).items()}
    p = dog.pose(hip=hip, pitch=0.0, paws=hang, head=-10.0 + 6 * off, lid=0.35, look=dog.P(0.7, -0.7 + 0.5 * off),
                 tail=-10.0 + 10 * off, squash=1 + breath(t))
    if t < SITS[0]:
        return p
    sit = dog.pose(**{**SIT_B, "head": LEVEL + 8}, lid=0.45, look=dog.P(0.6, -0.8), brow=-0.2, tail=30.0,
                   squash=1 + breath(t))
    u = ease((t - SITS[0]) / (SITS[1] - SITS[0]))
    q = mix(p, sit, u)
    q["paws"] = mix(p["paws"], sit["paws"], u)
    return q


ARCH = BACK[1] + 0.45                    # she straightens further, her hand still on her back
LEAN_ARCH = 16.0
TURN_GRIM, NOD_GRIM, HEAD_GRIM, SMILE_GRIM = 0.5, 10.0, 6.0, -1.0
HOLD_NEAR = (50.0, 26.0)                 # her near hand, open, under his chest (from his hips)
HOLD_FAR = (-8.0, 28.0)                  # her far hand at his rear, behind him


def her_b(t):
    """Kneeling behind him, facing his way: bent over him, her near arm across him to her open hand under his chest
    and her far hand at his rear (v9's first render showed one hand only, on his hind leg); she straightens to lift
    him, gets him partway, winces at the top, bends to set him gently down on his feet, and her near hand goes to her
    lower back while she winces and looks down at him. Never a look to us (v8's flat look at the camera read as
    blank)."""
    d = act_b(min(t, SITS[0] - 1e-3))                                   # she lets go as he sits
    hip = d["hip"] + (OX, 0.0)
    held = {"near": hip + HOLD_NEAR, "far": hip + HOLD_FAR}
    lean = key(t, [(T_B, 68.0), (LIFT[0], 68.0), (LIFT[1], 50.0, "io"), (DOWN[0], 50.0), (DOWN[1], 69.0, "io"),
                   (BACK[0], 69.0), (BACK[1], 30.0, "io"), (ARCH, LEAN_ARCH, "io")])
    p = kneel(HER_B, 1, lean, held)
    back = ease((t - BACK[0]) / (BACK[1] - BACK[0]))
    rest = person.at(p, 40, 4)                                           # her far hand on her thigh
    lower = person.at(p, -52, -44)                                       # her near hand on her lower back
    arc = dog.P(0.0, -45.0 * np.sin(np.pi * back))                     # the far hand lifts clear of his tail as he sits
    p["hands"] = {"near": mix(held["near"], lower, back), "far": mix(held["far"], rest, back) + arc}
    p["thumb"] = {"near": -1, "far": -1}                 # thumbs out of sight: one under his belly read as a nub
    strain = key(t, [(LIFT[0], 0.0), (LIFT[1], 0.35, "io")])
    ouch = key(t, [(OUCH, 0.0), (OUCH + 0.1, 1.0, "out"), (BACK[1] + 0.5, 1.0), (T_C, 0.75, "io")])
    grim = key(t, [(BACK[0], 0.0), (ARCH, 1.0, "io")])          # v9 reader 34: "small and on screen for about half
    # a second": now her eyes squeezed shut, her mouth pulled down, her face turned a little more our way (eyes shut,
    # never a look at us) and her head tipped back as she straightens, held to the cut
    p.update(turn=0.85 - TURN_GRIM * grim, nod=26.0 - 8 * ouch - NOD_GRIM * grim, look=(0.6, 0.7),
             awake=1.0 - 0.6 * ouch, wince=max(strain, ouch), head=10.0 * (1 - back) - HEAD_GRIM * grim,
             smile=SMILE_GRIM * grim)
    p["kneel"] = True
    return p


# ---- C: the steps, close on him as he climbs; then back to her ----
HER_D = -275.0                           # she stands by the head of the bed, out of the close shot till the cut
XS_D = -75.0                             # his seat by the bottom step
SIT_D = dog.sitting(XS_D, FL)
STAND_HIP = dog.P(XS_D + 26, FL - dog.STAND)
T_UP = T_C + 0.3                         # he is up on his feet
T_ON = T_UP + 1.25                       # all four paws on the mattress; the top step slower than the rest (v9
                                         # rushed it and read as a leap: reader 34, "leaps up off the top step")
SETTLE_D = 0.13                          # his paws settle into a stand, one after another
XB = 284.0                               # his hips on the bed: every paw on the mattress, before and after the flip
T_WIDE = T_ON + SETTLE_D                 # a cut to the room, wide, once he stands on the bed (v8's first render
                                         # pulled back, and for four frames she was half a body at the left edge)
T_TURN = T_WIDE + 0.12                   # in the wide he flips round to her: one drawing to the next
T_JOY = T_TURN                           # and she smiles, eyes shut, a hand on her chest
BED_Y = ink.TOP + ink.D[1] - 1.0         # his paws on the bed just behind its front edge, so they read as on it
                                         # (ink.ground puts them deeper, on the dark top, where they looked in the air)
CUTS.insert(2, T_WIDE)


def gnd(x):
    """The surface under him in C: ink.ground, with the bed at BED_Y."""
    return BED_Y if x >= ink.EDGES[-1] else ink.ground(x)


def climb(x, x0=None, stride=66.5, lift=12.0):
    """dog.walk (its paws, order and body, copied) over gnd, with one change at the top step: a front paw whose next
    place falls on the bed's lip stays on the top step instead of reaching early for the bed. In dog.walk both front
    paws were on the bed while both hind paws were still a step below, his chest sat low between them, his front legs
    folded flat out in front of him, and he read as leaping (v9 reader 34, "leaps up off the top step")."""
    x0 = STAND_HIP[0] if x0 is None else x0
    lip = ink.EDGES[-1]

    def plant(nm, n):
        o = (dog.L + (18.0 if "near" in nm else 8.0)) if "front" in nm else (6.0 if "near" in nm else -4.0)
        px = x0 + (n + dog.DUTY / 2 - dog.PHASE[nm]) * stride + o
        for e in ink.EDGES:
            if e - 20 < px < e + 12:
                px = e - 20 if px < (e if e == lip and "front" in nm else e - 4) else e + 12
        return dog.P(px, gnd(px))

    paws, sup = {}, {}
    for nm, ph in dog.PHASE.items():
        c = (x - x0) / stride + ph
        n = np.floor(c)
        u, a = c - n, plant(nm, n)
        if u < dog.DUTY:
            paws[nm], sup[nm] = a, a[1]
            continue
        b, w = plant(nm, n + 1), (u - dog.DUTY) / (1 - dog.DUTY)
        up = 0.3 if b[1] < a[1] - 1 else 0.0
        wx, wy = ease((w - up) / (1 - up)), ease(min(w / (1 - up * 1.6), 1.0), "out")
        paws[nm] = dog.P(a[0] + (b[0] - a[0]) * wx, a[1] + (b[1] - a[1]) * wy - lift * np.sin(np.pi * w))
        sup[nm] = a[1] + (b[1] - a[1]) * w

    def height(a, b):
        return 0.65 * max(sup[a], sup[b]) + 0.35 * min(sup[a], sup[b]) - dog.STAND
    hip_y, chest_y = height("hind_far", "hind_near"), height("front_far", "front_near")
    for _ in range(4):
        pitch = float(np.degrees(np.arcsin(np.clip((chest_y - hip_y) / dog.L, -0.45, 0.45))))
        over = dog._overreach(dict(hip=dog.P(x, hip_y), pitch=pitch, squash=1.0), paws)
        hip_y, chest_y = hip_y + max(over["hind"], 0.0), chest_y + max(over["front"], 0.0)
    pitch = float(np.degrees(np.arcsin(np.clip((chest_y - hip_y) / dog.L, -0.45, 0.45))))
    return dict(hip=dog.P(x, hip_y), pitch=pitch, paws=paws, head=-0.55 * pitch)


def hx(t):
    """His hips along the steps: the lower steps at the pace reader 34 passed, the top step and the bed slower."""
    mid = T_UP + 0.12 + 0.38
    return key(t, [(T_UP, STAND_HIP[0]), (T_UP + 0.12, STAND_HIP[0] + 14, "in"), (mid, 110.0, "lin"),
                   (T_ON - 0.12, XB - 10, "lin"), (T_ON, XB, "out")])


def act_d(t):
    perk = key(t, [(T_C + 0.03, 0.0), (T_C + 0.1, 1.0, "out")])
    sit = dog.pose(**{**SIT_D, "head": LEVEL - 4 - 12 * perk}, lid=0.55 - 0.3 * perk, look=dog.P(1.0, -0.2),
                   brow=0.3 * perk, squash=1 + breath(t), tail=40.0 - 30 * perk)
    stand = dog.pose(hip=STAND_HIP, pitch=0.0, paws=dog.standing(STAND_HIP, 0.0, FL), head=-14.0, lid=0.2,
                     look=dog.P(1.0, -0.3), tail=-20.0)
    if t < T_C + 0.1:
        return sit
    if t < T_UP:
        u = (t - T_C - 0.1) / (T_UP - T_C - 0.1)
        p = mix(sit, stand, ease(u, "back"))
        p["paws"] = dog.steps_between(sit["paws"], stand["paws"], u)
        for k in ("hind_far", "hind_near"):                      # his hind paws stay down as he stands (no paw
            p["paws"][k] = mix(sit["paws"][k], stand["paws"][k], ease(u))   # off the floor but the front ones)
        return p
    if t < T_ON:
        w = climb(hx(t))
        p = dog.pose(**w, tail=-24 + 22 * np.sin(2 * np.pi * 4.0 * t), lid=0.2, look=dog.P(1.0, -0.4),
                     squash=1 + breath(t))
        if t < T_UP + 0.12:
            p["paws"] = mix(stand["paws"], p["paws"], ease((t - T_UP) / 0.12))
        return p
    on_bed = BED_Y - dog.STAND
    top = dog.pose(hip=dog.P(XB, on_bed), pitch=0.0, paws=dog.standing((XB, on_bed), 0.0, BED_Y), head=-6.0,
                   lid=0.2, look=dog.P(1.0, 0.2), tail=-24.0)
    if t < T_ON + SETTLE_D:                                      # from his last stride into a stand, a paw at a time
        a, u = act_d(T_ON - 1e-6), (t - T_ON) / SETTLE_D
        p = mix(a, top, ease(u))
        p["paws"] = dog.steps_between(a["paws"], top["paws"], u)
        return p
    if t < T_TURN:
        return top
    back = key(t, [(T_TURN, 0.0), (T_TURN + 0.25, 1.0, "out")])
    p = dict(top)
    p["head"] = -6.0 + 26.0 * back                               # turned round: his head down toward her
    p["look"] = dog.P(1.0, 0.2 + 0.6 * back)
    p["lid"] = 0.2 + 0.15 * back
    p["mouth"] = "smile" if back > 0.5 else "shut"
    p["tail"] = -24 + 26 * np.sin(2 * np.pi * 3.2 * t)
    p["squash"] = key(t, [(T_TURN, 0.9), (T_TURN + 0.1, 1.05, "out"), (T_TURN + 0.2, 1.0, "io")])
    return p


def her_d(t):
    """Standing by the head of the bed, her hands at her sides; she watches him go up, and when he looks back down at
    her she smiles, eyes shut, her near hand on her chest."""
    st = person.standing(HER_D, FL, 1)
    follow = key(t, [(T_UP, 0.0), (T_ON, 1.0, "io")])
    joy = key(t, [(T_JOY, 0.0), (T_JOY + 0.25, 1.0, "out")])
    p = person.pose(**st, turn=0.6 + 0.15 * follow - 0.4 * joy, nod=14.0 - 26.0 * follow + 6 * joy,
                    look=(0.5, 0.4 - 0.9 * follow), awake=1.0)
    chest = person.at(p, 30, -112)                               # her palm flat on her chest
    p["hands"] = {"far": p["hands"]["far"], "near": mix(p["hands"]["near"], chest, ease(joy))}
    p["thumb"] = {"far": -1, "near": -1}
    p["smile"] = 0.15 * follow + 0.85 * joy
    p["awake"] = 1.0 - joy
    p["head"] = -8.0 * joy                                       # her head tips back a little
    return p


def acting(t):
    if t < T_B:
        return act_a(t)
    if t < T_C:
        return act_b(t)
    return act_d(min(t, T_END - 1e-3))


def flip(t):
    """1 facing right, -1 facing left: on the bed he flips round to her from one drawing to the next (a cut-out turn;
    v7's in-between, a face on a body drawn at 0.4 of its width, read as thin)."""
    return -1.0 if T_TURN <= t < T_END else 1.0


pose_at = dog.performer(acting, T_END, cuts=[T_B, T_C])


def him(t):
    p = pose_at(t)
    if p["face"] == "front":
        p["ear"] = float(np.clip(p["ear"], 0.0, 10.0))           # a swing inward hid both ears behind his face (v6)
    shapes = ink.dog_shapes(p)
    if flip(t) > 0:
        return shapes
    cx = XB + OX + dog.L * 0.55                                  # mirrored about the middle of his paws, so they
    # stay on the mattress both ways (about 0.45, his front paws would land over the top step, in the air)
    return [(n, np.column_stack([2 * cx - q[:, 0], q[:, 1]]), c, d, e) for n, q, c, d, e in shapes]


def bun(p):
    """Her bun, on top of her head whenever she turns to us: person.py's bun sits behind the head ball, so face on only
    a sliver showed and she read as "a different person, almost a man" (v7 reader 27). Here it is pushed out along
    its own direction till it stands clear of the head; in profile it is where person.py draws it."""
    hip = p["hip"]
    neck0 = rot([hip + dog.P(10, -person.TORSO - 2)], hip, p["lean"])[0]
    tilt = p["lean"] * 0.35 + p["head"]
    h = neck0 + rot([dog.P(14, -48)], dog.P(0, 0), tilt)[0]
    R = np.array([30.0, 34.0]) * person.HEAD
    c = h + np.array([0.0, 2.0]) * person.HEAD
    v = ink._turn(np.array([0.0, -0.8, -0.6]) * 1.12, 90.0 * p["turn"], p["nod"])[0][:2]
    v = v * max(1.0, 1.12 / (np.linalg.norm(v) + 1e-9))
    q = rot(dog.ellipse(*(c + v * R), 0.34 * R[0], 0.32 * R[1], n=18), h, tilt * 0.5)
    if p["facing"] < 0:
        q = np.column_stack([2 * hip[0] - q[:, 0], q[:, 1]])
    return ("her_hair", q, ink.INK, 1.0, True)


def shapes(t):
    if t < T_B:
        return ROOM + pile(t) + him(t)
    if t < T_C:
        p = her_b(t)
        return ROOM + her_parts(p, "far") + him(t) + her_parts(p, "front")
    return ROOM + STEPS + her_parts(her_d(t)) + him(t)


# ---- the camera: on ones, while the drawing changes on twos. Given as the frame's left and top edges ----
WIDE = (-262.0, -1030.0, 1.45)           # A's first frame: the whole bed, so it reads as a bed from frame 0
A_IN = (-240.0, -790.0, 1.72)            # A moves in to him and the stack
C_IN = (-168.0, -735.0, 2.1)             # the steps, close: she is just out of frame at the left
C_TOP = (20.0, -735.0, 2.1)              # with him at the top, his nose 55 rig units clear of the right edge (v10 try 1
                                         # cut it)
C_OUT = (-395.0, -1121.0, 1.175)         # the wide shot: all of her and all of him, 45 to spare each side (v8 reader
                                         # 32: "cut off by the left edge"; v10: his tail, flipped, cut off at the
                                         # right), her bun well under the words


def centre(v):
    return np.array([v[0] + W / 2 / v[2], v[1] + H / 2 / v[2], v[2]])


def edges(c):
    return np.array([c[0] - W / 2 / c[2], c[1] - H / 2 / c[2], c[2]])


def between(a, b, u):
    """From framing a to b by u: the middle moves straight and the zoom by ratio, so nothing swims."""
    ca, cb = centre(a), centre(b)
    z = ca[2] * (cb[2] / ca[2]) ** u
    return edges(np.array([ca[0] + (cb[0] - ca[0]) * u, ca[1] + (cb[1] - ca[1]) * u, z]))


def view(t):
    if t < T_B:
        return between(WIDE, A_IN, ease((t - 0.15) / 0.9))
    if t < T_C:
        z = 1.75 + 0.02 * (t - T_B)
        cx = -14.0 + 4 * (t - T_B)
        cy = CY_B + 2 * (t - T_B)
        push = key(t, [(BACK[0], 0.0), (ARCH + 0.15, 1.0, "io")])   # in on her as her back gives: her face big
        z, cx, cy = z + (PUSH[2] - z) * push, cx + (PUSH[0] - cx) * push, cy + (PUSH[1] - cy) * push
        return np.array([cx - W / 2 / z, cy - H / 2 / z, z])
    go = ease((hx(min(t, T_ON)) - STAND_HIP[0]) / (XB - STAND_HIP[0]), "io") if t >= T_UP else 0.0
    go = 0.9 * go + 0.1 * key(t, [(T_ON - 0.2, 0.0), (T_WIDE, 1.0, "io")])   # the last of it as he settles: a camera
    v = between(C_IN, C_TOP, go)                                         # at rest held two frames alike (check)
    return C_OUT if t >= T_WIDE else v


PUSH = (-72.0, -330.0, 2.05)             # B's push in: the middle and zoom, her hand on her back and him still in
CY_B = -277.0                            # B: her bun well under the label when she straightens, her shoes in


def zoom(t):
    return float(view(t)[2])


def cam_x(t):
    v = view(t)
    return float(v[0] + W / 2 / v[2])


def cam_y(t):
    v = view(t)
    return float(v[1] + H / 2 / v[2])


CAM = Camera(W, H, cam_x, cam_y, zoom)


def frame(t):
    if t >= T_END:
        from reel_stubborn_dog import end_card
        return ink.finish(end_card(t - T_END), t)
    k = int(round(on(t, 2) * FPS))
    td = max(on(t, 2), max([0.0] + [c for c in CUTS if c <= t]))
    im = Image.fromarray(ink.draw(shapes(td), CAM, t, k)).convert("RGBA")
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    caption(over, LINES[0], 300, size=72)
    caption(over, LINES[1], 386, size=72)
    if t < T_C:                                                 # each label in full from its first frame
        label = max((a for a in LABELS if a[0] <= t), default=(None, None))[1]
        if label:
            caption(over, label, LABEL_Y, size=LABEL_SIZE)
    return ink.finish(Image.alpha_composite(im, over).convert("RGB"), t)


def sound():
    s = Sound(END)
    s.pad(0.0, END, [174.6, 220.0, 261.6], vol=0.024, attack=0.4, release=1.2)
    for at, _ in LABELS:                                        # each try's number lands with a soft tick
        s.tick(at + 0.02, hz=1500, vol=0.03, decay=0.01)
    for at, hz in ((PAW1[0] + 0.12, 620), (PAW1[0] + 0.2, 560), (CLIMB[0] + 0.12, 640), (CLIMB[0] + 0.2, 600),
                   (CLIMB[0] + 0.3, 520), (CLIMB[0] + 0.38, 480)):
        s.tick(at, hz=hz, vol=0.045, decay=0.015)               # paws onto the cushions, front then hind
    s.hiss(SAG0, SAG1, vol=0.05, smooth=40)                     # the stack sagging, a long soft slide
    for i, (_, _, _, _, lag) in enumerate(PILE):
        s.thump(SAG1 - 0.05 * i, hz=60 + 8 * i, vol=0.05, decay=0.08)   # each cushion settles, top one first
    s.hiss(A_US[1] + 0.1, A_US[1] + 0.35, vol=0.035, smooth=14, flutter=20)   # his sigh at us
    s.hiss(T_B + 0.02, T_B + 0.25, vol=0.03, smooth=30)         # her sleeves
    for i, hz in enumerate((294.0, 330.0, 370.0)):              # up he goes, a bit
        s.bell(LIFT[0] + 0.1 + i * 0.22, hz, vol=0.025, decay=0.12)
    s.bell(OUCH + 0.02, 155.6, vol=0.045, decay=0.35)           # her back gives: one low note, flat
    s.hiss(DOWN[0], DOWN[1], vol=0.02, smooth=40)               # set down slowly
    for at, hz in ((DOWN[1] - 0.04, 700), (DOWN[1] - 0.01, 640)):
        s.tick(at, hz=hz, vol=0.04, decay=0.015)                # his paws back on the floor, softly
    s.thump(SITS[1], hz=70, vol=0.04, decay=0.06)               # and he sits
    s.thump(T_UP - 0.15, hz=95, vol=0.05, decay=0.04)           # up on his feet
    last = {}
    for t in np.arange(T_UP, T_ON, 1 / 240):                    # a soft pad each time a paw lands
        for nm, ph in dog.PHASE.items():
            n = int(np.floor((hx(t) - STAND_HIP[0]) / 66.5 + ph))
            if nm in last and n > last[nm]:
                s.tick(t, hz=900 if "front" in nm else 700, vol=0.05, decay=0.012)
            last[nm] = n
    s.thump(T_ON + 0.05, hz=80, vol=0.08, decay=0.05)           # onto the bed
    s.hiss(T_TURN - 0.03, T_TURN + 0.08, vol=0.03, smooth=8)    # the flip round
    s.bell(T_JOY + 0.05, 659.25, vol=0.04, decay=0.6)           # her smile
    s.bell(T_END + 0.7, 783.99, vol=0.06, decay=0.8)
    return s


if __name__ == "__main__":
    if "--at" in sys.argv:
        OUT.mkdir(parents=True, exist_ok=True)
        for a in sys.argv[sys.argv.index("--at") + 1:]:
            Image.fromarray(frame(float(a))).save(OUT / f"at-{a}.png")
            print(OUT / f"at-{a}.png")
        sys.exit()
    from studio import check, render
    sys.path.insert(0, str(REPO))
    import pieces
    used = [__file__, REPO / "cloudflare/upagain/public/img/buyer-bed-dogs.jpg"]
    stop = pieces.gate("up-again", "things-she-tried", 3) + pieces.unlisted("up-again", "things-she-tried", used)
    if stop:
        raise SystemExit("not made: " + "; ".join(stop))
    out = HERE / "things-she-tried.mp4"
    render(out, END, frame, sound(), [0.2, 0.9, 1.6, 2.5, 3.0, 4.2, 5.2, 6.5, 8.4, 9.6])
    problems = check(out, cuts=CUTS)
    print(problems or "check: ok")
    pieces.write_cut("up-again", "things-she-tried", "brand/reels/up-again/reel_things_she_tried.py", out, problems)
