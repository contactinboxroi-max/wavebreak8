"""first-night-up, drawn in the ink look (ink.py) with the shared dog (dog.py) and motion (anim.py).

The piece: experts/brands/up-again/pieces/first-night-up/ (its idea, chain and shots files). One wide night bedroom
held to the end: the bed with its headboard and pillow at the left, her awake on her back, the four steps against the
bed's side, and on the floor at the left a round dog bed. The old dog lies on it looking up, gets up, walks to the
steps, climbs them one at a time, and she goes still; then she smiles and pats the pillow, he turns on the bed and
lies down beside her, and the round bed is empty. Two versions: only the opening words differ.

    A  0.0  he lies on the round bed looking up at her; she strokes the blanket. Opener and "Years on the floor by her bed."
       2.5  the opener goes, "Tonight." comes in; he is up and walks to the foot of the steps
       3.6  four treads, front paws up, a pause, hind paws after; her eyes slide to him, her head turns, her hand stops
       5.4  front paws on the mattress, hind paws on the top step: she is still, her breath held
       6.3  he stands on the bed; she smiles and pats the pillow twice
       7.2  he turns, comes to her and lies down; the round bed below is empty
    END 9.5 a buyer's own photo of the same steps, "Bed steps for small old dogs", "Link in bio", for 2.4 s

    python reel_first_night_up.py                      both films, their sheets and the check
    python reel_first_night_up.py --version child      one version
    python reel_first_night_up.py --at 1.0 5.5         stills of those moments, in the scratch folder named by OUT
    python reel_first_night_up.py --sheet              the sheets only"""
import argparse
import os
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).parent
REPO = HERE.parent.parent.parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import dog  # noqa: E402
import ink  # noqa: E402
from anim import Camera, ease, key, mix, on, two_bone  # noqa: E402
from studio import FPS, H, W, SAFE, Sound, caption, font  # noqa: E402

OUT = Path(os.environ.get("WB8_SCRATCH", tempfile.gettempdir())) / "anim" / "first-night-up"
OPENERS = {"owner": "His climb up, alone.", "child": "Mom's dog climbs up alone."}
LINE2, LINE3 = "Years on the floor by her bed.", "Tonight."
P = dog.P
FL = ink.FLOOR_Y
MATY = ink.ground(ink.N * ink.T)                  # the mattress under his paws, past the top step
TREAD = ink.T

# ---- the clock (seconds) ----
T_EARS = 1.45                                     # his head lifts, his ears rise
T_UP = (1.8, 2.5)                                 # he gets up, front first, rear last
T_WALK = (2.55, 3.3)                              # across the boards to the foot of the steps
T_SET = (3.3, 3.45)                               # his feet set at the bottom
T_CL = 3.6                                        # the climb starts
CYC = 0.45                                        # one tread
T_TOP = T_CL + 4 * CYC + 0.9                      # front paws on the mattress, hind paws on the top step, then up
T_STAND = (T_TOP, T_TOP + 0.4)                    # all four paws on the mattress
T_TURN = (7.2, 7.5)                               # he turns round on the bed
T_SHUF = (7.5, 7.85)                              # a few steps toward her
T_LIE = (7.85, 8.4)                               # and down beside her
T_END = 9.5
END = T_END + 2.4
T_PAT = (6.8, 7.1)                                # her two pats land
T_OPEN_OUT = 2.5                                  # the opener is gone

# ---- the room ----
BED = -40.0                                       # the bed's left end: headboard and pillow
H0 = ink.HER_HEAD(BED, True)                      # her head, on the pillow
CX_BED = -228.0                                   # the round dog bed's middle
BED_Y = FL - 10.0                                 # the top of its cushion, under him
XL = CX_BED - 60.0                                # his hips lying on it
X0 = -130.0                                       # his hips at the foot of the steps
XT = 200.0                                        # his hips on the mattress, where he turns
XC = XT + ink.OFF_X + dog.L * 0.45                # the middle of his body, the mirror line for his turn


def dogbed():
    """His round bed on the floor: a back bolster, the cushion, and a low front rim (all before him, so he steps over
    it, never behind it)."""
    hw, c = 135.0, CX_BED
    back = dog.smooth([(c - hw, -22), (c - hw + 5, -50), (c - hw + 30, -64), (c + hw - 30, -64), (c + hw - 5, -50),
                       (c + hw, -22)], 6)
    rim = dog.smooth([(c - hw - 3, -24), (c - hw + 3, -10), (c - hw + 20, -4), (c + hw - 20, -4), (c + hw - 3, -10),
                      (c + hw + 3, -24), (c + hw - 22, -16), (c, -13), (c - hw + 22, -16)], 6)
    col, dark = (160, 98, 84), (118, 78, 80)
    return ([("dog_bed_back", back, col, 1.0, True), ("dog_bed_cushion", dog.ellipse(c, -17, hw - 6, 10), dark, 1.0, True)],
            [("dog_bed_front", rim, col, 1.0, True)])


BED_BACK, BED_FRONT = dogbed()
ROOM = ink.backdrop() + ink.bed(sleeper=True, head=False, head_left=True, foot=BED) + ink.steps()
PILLOW_AT = next(i for i, s in enumerate(ROOM) if s[0] == "pillow")


def pillow(t):
    """The pillow, pressed down a little where her hand lands."""
    name, pts, fill, d, e = ROOM[PILLOW_AT]
    dip = sum(5.0 * np.exp(-((t - c) / 0.07) ** 2) for c in T_PAT)
    q = np.array(pts, float)
    near = np.exp(-((q[:, 0] - (H0[0] + 100.0)) / 55.0) ** 2) * (q[:, 1] < q[:, 1].mean())
    q[:, 1] += dip * near
    return (name, q, fill, d, e)


def breath(t):
    return 0.012 * np.sin(2 * np.pi * t / 1.9)


# ---- her ----
def level(t):
    """How full her breath is (0 to 1): slow and even, held full from the moment she sees him stand on the top step
    until he is up and she smiles."""
    norm = lambda u: 0.5 + 0.5 * np.sin(2 * np.pi * u / 3.4)
    if t < 5.0:
        return norm(t)
    return key(t, [(5.0, norm(5.0)), (5.45, 1.0, "out"), (6.3, 1.0), (6.9, 0.25, "io"), (7.6, norm(7.6), "io")]) if t < 7.6 else norm(t)


STROKE_STOP = 4.5


def stroke(t):
    """Her hand's slow stroke along the blanket, stopped mid stroke when her head turns to him."""
    return 12.0 * np.sin(2 * np.pi * min(t, STROKE_STOP) / 2.2)


REST = H0 + (104.0, 74.0)                         # her wrist at rest on the blanket
PAT_AT = H0 + (96.0, 22.0)                        # her wrist on the pillow beside her head
SHOULDER = H0 + (34.0, 46.0)


def wrist(t):
    r = REST + (stroke(t), 0.0)
    return key(t, [(6.3, r), (6.62, PAT_AT + (0, -58), "io"), (T_PAT[0], PAT_AT, "in"), (T_PAT[0] + 0.14, PAT_AT + (0, -40), "out"),
                   (T_PAT[1], PAT_AT, "in"), (T_PAT[1] + 0.3, PAT_AT + (0, -4), "out")]) if t >= 6.3 else r


def her(t):
    lvl = level(t)
    b, a = BED + 92.0, BED + 190.0
    top = [ink.on_top(x, 0.55) + (0, -46 - 3.5 * lvl + 10 * ((x - a) / (b - a)) ** 2) for x in np.linspace(a, b, 7)]
    low = [ink.on_top(x, 0.55) + (0, 4) for x in np.linspace(b, a, 4)]
    out = [("her_torso", dog.smooth(top + low, 4), ink.SWEATER, 1.0, True)]
    w = wrist(t)
    e = two_bone(SHOULDER, w, 62.0, 58.0, -1.0)
    out += ink.arm([SHOULDER, e, w], width=30, wrist=22, thumb=1, sleeve=0.55)
    look_down = key(t, [(3.95, 0.0), (4.2, 1.0, "io")])                    # her eyes slide from the ceiling to him
    turn = key(t, [(4.4, 0.1), (4.85, 0.55, "io")])                        # then her head turns
    smile = key(t, [(6.4, 0.0), (7.2, 1.0, "io")])
    shut = any(c <= t < c + 0.1 for c in (1.2, 3.0, 7.9))
    look = (0.9 * look_down, -0.2 + 0.6 * look_down)
    return out + ink.her_head(H0, 0.0 if shut else 1.0, 1, 1.35, 0.0, smile, turn, 3.0 * look_down, look)


# ---- him, facing right in his own world; flip(t) says when he is drawn facing left ----
LY = dog.lying(XL, BED_Y)
LY["paws"] = {"hind_far": P(XL + 28, BED_Y), "hind_near": P(XL + 40, BED_Y),
              "front_far": P(XL + 128, BED_Y), "front_near": P(XL + 142, BED_Y)}
STAND_HIP = P(XL, BED_Y - dog.STAND)
STAND_BED = dog.pose(hip=STAND_HIP, pitch=0.0, paws=dog.standing(STAND_HIP, 0.0, BED_Y), head=-6.0, lid=0.4,
                     look=P(1.0, -0.3), brow=-0.3, tail=-4.0)
FLATF = lambda x: FL                              # noqa: E731


def act_lie(t):
    """Curled on the round bed, head up, eyes on her; a slow blink; then his head lifts and his ears rise."""
    head = -16.0 + key(t, [(0.0, 0.0), (0.9, 2.0, "io"), (T_EARS, 0.0, "io"), (T_EARS + 0.3, -10.0, "out")])
    p = dog.pose(**{**LY, "head": head, "neck": -16.0}, lid=0.45 + 0.55 * dog.blink(t, 0.9) - 0.25 * ease((t - T_EARS) / 0.2),
                 look=P(0.8, -0.9), brow=key(t, [(T_EARS, -0.3), (T_EARS + 0.2, 0.3, "out")]), squash=1 + breath(t), tail=10.0)
    p["ear"] = -20.0 * key(t, [(T_EARS, 0.0), (T_EARS + 0.12, 1.0, "out"), (T_UP[0], 0.3, "io")])
    return p


def act_up(t):
    """Up off the cushion: the chest first, the hips last."""
    a, u = act_lie(T_UP[0]), (t - T_UP[0]) / (T_UP[1] - T_UP[0])
    p = mix(a, STAND_BED, ease(u, "io"))
    p["pitch"] = key(u, [(0.0, 0.0), (0.45, -14.0, "out"), (1.0, 0.0, "io")])
    p["hip"] = P(XL, (a["hip"][1] + (STAND_BED["hip"][1] - a["hip"][1]) * ease((u - 0.25) / 0.75)))
    p["paws"] = dog.steps_between(a["paws"], STAND_BED["paws"], u)
    return p


def hx_walk(t):
    return key(t, [(T_WALK[0], XL), (T_WALK[0] + 0.15, XL + 6, "in"), (T_WALK[1], X0, "out")])


def act_walk(t):
    """Even strides across the boards, head level, no hurry."""
    w = dog.walk(hx_walk(t), FLATF, XL)
    blend = ease(min((t - T_WALK[0]) / 0.15, 1.0))
    if blend < 1:
        w["paws"] = mix(STAND_BED["paws"], w["paws"], blend)
    return dog.pose(**w, tail=-6 + 8 * np.sin(2 * np.pi * 2.0 * t), lid=0.35, look=P(1.0, -0.5), brow=-0.2, squash=1 + breath(t))


# where each paw lands, tread by tread: lane 0 on the boards at the foot, lane 1 the first step, ... lane 5 the mattress
LANES = {"front_near": [-22, 44, 110, 176, 242, 292], "front_far": [-32, 32, 98, 164, 230, 280],
         "hind_near": [-126, -58, 30, 100, 166, 222], "hind_far": [-136, -70, 14, 88, 154, 210]}
ORDER = (("front_near", 0.0, 0.2), ("front_far", 0.1, 0.3), ("hind_near", 0.55, 0.78), ("hind_far", 0.72, 1.0))


def lane_paw(nm, n):
    x = LANES[nm][n]
    return P(x, ink.ground(x))


def up_step(a, b, w, lift=9.0):
    """One paw from a to b: up clear of the lip first, then forward, as dog.walk lifts a paw up a step."""
    up = 0.3 if b[1] < a[1] - 1 else 0.0
    wx, wy = ease((w - up) / (1 - up)), ease(min(w / (1 - up * 1.6), 1.0), "out")
    return P(a[0] + (b[0] - a[0]) * wx, a[1] + (b[1] - a[1]) * wy - lift * np.sin(np.pi * w))


def settle(x, paws, sup=None):
    """Hips, tilt and paws for a dog standing on these paws (as dog.walk sets a body over its paws)."""
    sup = sup or {k: v[1] for k, v in paws.items()}

    def height(a, b):
        return 0.65 * max(sup[a], sup[b]) + 0.35 * min(sup[a], sup[b]) - dog.STAND
    hip_y, chest_y = height("hind_far", "hind_near"), height("front_far", "front_near")
    for _ in range(4):
        pitch = float(np.degrees(np.arcsin(np.clip((chest_y - hip_y) / dog.L, -0.45, 0.45))))
        over = dog._overreach(dict(hip=P(x, hip_y), pitch=pitch, squash=1.0), paws)
        hip_y, chest_y = hip_y + max(over["hind"], 0.0), chest_y + max(over["front"], 0.0)
    pitch = float(np.degrees(np.arcsin(np.clip((chest_y - hip_y) / dog.L, -0.45, 0.45))))
    return dict(hip=P(x, hip_y), pitch=pitch, paws=paws)


def hips_of(n):
    return 0.5 * (LANES["hind_near"][n] + LANES["hind_far"][n]) + 1.0


def climb(t):
    """Up a tread, an old dog's way: the front paws go up first, one then the other, his hips a little forward; a
    pause, front paws up and hind paws below; then the hind paws follow, one then the other, and his hips come up over
    them. No hop: a paw at a time, the others planted."""
    n_cyc = 4
    j = int(min(max((t - T_CL) // CYC, 0), n_cyc))
    span = CYC if j < n_cyc else 0.9
    u = float(np.clip((t - T_CL - j * CYC) / span, 0, 1))
    paws, sup = {}, {}
    rise = ease(np.clip((u - 0.55) / 0.45, 0, 1))
    for nm, w0, w1 in ORDER:
        w = float(np.clip((u - w0) / (w1 - w0), 0, 1))
        a, b = lane_paw(nm, j), lane_paw(nm, j + 1)
        paws[nm] = up_step(a, b, w)
        wy = rise if nm.startswith("hind") else w
        sup[nm] = a[1] + (b[1] - a[1]) * wy
    h0, h1 = hips_of(j), hips_of(j + 1)
    h = key(u, [(0.0, h0), (0.3, h0 + 0.35 * (h1 - h0), "out"), (0.55, h0 + 0.35 * (h1 - h0)), (1.0, h1, "io")])
    h = max(h, 0.5 * (paws["hind_far"][0] + paws["hind_near"][0]) + 1.0)
    pause = float(np.sin(np.pi * np.clip((u - 0.25) / 0.35, 0, 1)))
    return dict(settle(h, paws, sup), pause=pause)


SMOOTH = ((-2, 1.0), (-1, 2.0), (0, 3.0), (1, 2.0), (2, 1.0))
LAG = ((-4, 1.0), (-3, 2.0), (-2, 3.0), (-1, 4.0), (0, 5.0))


def careful(t):
    """climb() with the tilt smoothed over five frames and the hips' height over this frame and the four before, then
    set down wherever a leg would not reach; the paws as they are."""
    def at(k):
        return climb(float(np.clip(t + k / FPS, T_CL, T_TOP - 1e-6)))
    c = at(0)
    pitch = sum(w * at(k)["pitch"] for k, w in SMOOTH) / sum(w for _, w in SMOOTH)
    hip = P(c["hip"][0], sum(w * at(k)["hip"][1] for k, w in LAG) / sum(w for _, w in LAG))
    chest_y = hip[1] + dog.L * np.sin(np.radians(pitch))
    for _ in range(12):
        over = dog._overreach(dict(hip=hip, pitch=pitch, squash=1.0), c["paws"])
        if max(over.values()) <= 0.0:
            break
        hip = hip + P(0.0, max(over["hind"], 0.0))
        chest_y += max(over["front"], 0.0)
        pitch = float(np.degrees(np.arcsin(np.clip((chest_y - hip[1]) / dog.L, -0.45, 0.45))))
    return dict(hip=hip, pitch=pitch, paws=c["paws"], head=-0.5 * pitch - 2.0 - 4.0 * c["pause"])


FOOT = dog.walk(X0, FLATF, XL)
SET = {nm: lane_paw(nm, 0) for nm in LANES}
FOOT_POSE = settle(hips_of(0), SET)


def act_foot(t):
    """Feet set at the bottom, his nose near the first tread, a look up it."""
    p = dict(FOOT_POSE)
    if t < T_SET[1]:
        p["paws"] = dog.steps_between(dog.walk(X0 - 1e-3, FLATF, XL)["paws"], SET, (t - T_SET[0]) / (T_SET[1] - T_SET[0]), lift=5.0)
    return dog.pose(**p, head=10.0 - 6.0 * ease((t - 3.45) / 0.15), tail=-6.0, lid=0.4, look=P(1.0, -0.4), squash=1 + breath(t))


def act_climb(t):
    w = careful(t)
    return dog.pose(**w, tail=-6 + 2 * np.sin(2 * np.pi * 1.1 * t), lid=0.4, look=P(1.0, -0.4), brow=-0.2, squash=1 + breath(t))


ON_TOP = {"hind_far": lane_paw("hind_far", 5), "hind_near": lane_paw("hind_near", 5),
          "front_far": lane_paw("front_far", 5), "front_near": lane_paw("front_near", 5)}
HIP_T = P(XT, MATY - dog.STAND)
ON_BED = dog.pose(hip=HIP_T, pitch=0.0, paws=dog.standing(HIP_T, 0.0, MATY), head=-2.0, lid=0.35, look=P(1.0, -0.2),
                  tail=-8.0)


def act_stand(t):
    """Front paws on the mattress and hind paws up on the top step, then all four paws on the bed, ears up."""
    a = act_climb(T_TOP - 1e-6)
    u = (t - T_STAND[0]) / (T_STAND[1] - T_STAND[0])
    p = mix(a, ON_BED, ease(u))
    p["paws"] = dog.steps_between(a["paws"], ON_BED["paws"], u, lift=12.0)
    return p


def act_bed(t):
    """Standing on the bed: a glance back at her, an ear lift when she pats, one slow wag."""
    p = dict(ON_BED, paws=dict(ON_BED["paws"]))
    p["squash"] = 1 + breath(t)
    p["look"] = P(-0.9, -0.5) if t > T_PAT[0] - 0.4 else P(1.0, -0.2)
    p["ear"] = -22.0 * key(t, [(T_PAT[0], 0.0), (T_PAT[0] + 0.06, 1.0, "out"), (T_PAT[0] + 0.45, 0.2, "io")])
    p["tail"] = -8.0 + 14 * np.sin(2 * np.pi * 1.6 * max(t - T_PAT[0], 0.0)) * ease((t - T_PAT[0]) / 0.3) * (1 - ease((t - 7.35) / 0.15))
    p["lid"] = 0.35 - 0.15 * ease((t - T_PAT[0]) / 0.1)
    return p


XS = XT + 36.0                                    # where he lies down, a few steps along from where he turned


def xw(t):
    return key(t, [(T_SHUF[0], XT), (T_SHUF[0] + 0.1, XT + 3, "in"), (T_SHUF[1], XS, "out")])


def act_shuf(t):
    w = dog.walk(xw(t), lambda x: MATY, XT, stride=50.0, lift=6.0)
    blend = ease(min((t - T_SHUF[0]) / 0.12, 1.0))
    if blend < 1:
        w["paws"] = mix(ON_BED["paws"], w["paws"], blend)
    return dog.pose(**w, tail=-4 + 10 * np.sin(2 * np.pi * 1.8 * t), lid=0.3, look=P(1.0, -0.4), squash=1 + breath(t))


def act_down(t):
    """Down beside her: the hips sink, the chest follows, the head lands after the body; a slow blink, one thump of the tail."""
    a = act_shuf(T_SHUF[1] - 1e-6)
    t1 = T_LIE[0]
    stand = dog.pose(hip=P(XS, MATY - dog.STAND), pitch=0.0, paws=dog.standing((XS, MATY - dog.STAND), 0.0, MATY), tail=-4.0, lid=0.3,
                     look=P(1.0, -0.3))
    if t < t1 + 0.1:
        p = mix(a, stand, ease((t - T_SHUF[1]) / 0.1)) if t >= T_SHUF[1] else a
        p["paws"] = dog.steps_between(a["paws"], stand["paws"], (t - T_SHUF[1]) / 0.1) if t >= T_SHUF[1] else a["paws"]
        return p
    b = dog.pose(**{**dog.lying(XS - 6, MATY), "head": 26.0}, lid=0.5, tail=34.0)
    u = (t - t1 - 0.1) / 0.25
    p = mix(stand, b, ease(u, "back") if u < 1 else 1.0)
    p["paws"] = mix(stand["paws"], b["paws"], ease(min(u, 1), "out"))
    p["squash"] = key(t, [(t1 + 0.1, 1.04), (t1 + 0.35, 0.88, "in"), (t1 + 0.45, 1.03, "out"), (t1 + 0.6, 1.0)]) + breath(t)
    p["head"] = key(t, [(t1 + 0.15, stand["head"]), (t1 + 0.4, 30.0, "back"), (t1 + 0.6, 26.0), (t1 + 1.0, 26.0), (t1 + 1.3, 23.0, "io")])
    p["lid"] = key(t, [(t1 + 0.35, 0.5), (t1 + 0.6, 0.55)]) + 0.45 * dog.blink(t, 8.75)
    p["tail"] = 34 - 30 * dog.blink(t, 9.0)
    return p


def acting(t):
    if t < T_UP[0]:
        return act_lie(t)
    if t < T_UP[1]:
        return act_up(t)
    if t < T_WALK[0]:
        return dict(STAND_BED, squash=1 + breath(t))
    if t < T_WALK[1]:
        return act_walk(t)
    if t < T_CL:
        return act_foot(t)
    if t < T_TOP:
        return act_climb(t)
    if t < T_STAND[1]:
        return act_stand(t)
    if t < T_TURN[1]:
        return act_bed(t)
    if t < T_SHUF[0]:
        return act_bed(T_TURN[1] - 1e-3)
    if t < T_SHUF[1]:
        return act_shuf(t)
    return act_down(min(t, T_END - 1e-3))


def flip(t):
    """1 facing right, -1 facing left; through zero in the turn on the bed."""
    if t < T_TURN[0]:
        return 1.0
    if t < T_TURN[1]:
        return float(np.cos(np.pi * ease((t - T_TURN[0]) / (T_TURN[1] - T_TURN[0]))))
    return -1.0


pose_at = dog.performer(acting, T_END)
LEAD = 2 / FPS                                    # his head turns one drawing before his body


def him(t):
    """His shapes. Facing left he is drawn mirrored about the middle of his body; mid-turn his body narrows while his
    head stays a whole profile, already facing the new way one drawing early: he looks round and his body follows.
    Never the front face: narrowed, it read as a thin mask."""
    p = pose_at(t)
    s = flip(t)
    shapes = ink.dog_shapes(p)
    hd = 1.0 if flip(t + LEAD) >= 0 else -1.0
    if s == 1.0 and hd == 1.0:
        return shapes
    pv = dog.pivot(p)[0] + ink.OFF_X
    pv2 = XC + (pv - XC) * s
    h0 = next(i for i, sh in enumerate(shapes) if sh[0] == "dog_tag") + 1
    return [(n, np.column_stack([XC + (q[:, 0] - XC) * s if k < h0 else pv2 + (q[:, 0] - pv) * hd, q[:, 1]]), col, d, e)
            for k, (n, q, col, d, e) in enumerate(shapes)]


def shapes(t):
    room = ROOM[:PILLOW_AT] + [pillow(t)] + ROOM[PILLOW_AT + 1:]
    return room + BED_BACK + BED_FRONT + her(t) + him(t)


# ---- the camera: on ones, while the drawing changes on twos ----
def cam_x(t):
    return key(t, [(0.0, 5.0), (T_CL, 5.0), (T_TOP, 30.0, "io"), (T_TURN[1], 30.0), (T_LIE[1] + 0.3, 10.0, "io")])


CAM = Camera(W, H, cam_x, lambda t: -250.0, lambda t: 1.30 + 0.015 * min(t / T_END, 1.0), home=(0.0, -250.0))


# ---- the words ----
def _fit(text, size=72):
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    while size > 30:
        f = font("Inter-SemiBold.otf", size)
        if sum(d.textlength(s, font=f) for s in text.replace(" ", " \0").split("\0")) <= SAFE[2] - SAFE[0]:
            break
        size -= 2
    return size


def _width(text, size):
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    f = font("Inter-SemiBold.otf", size)
    return sum(d.textlength(s, font=f) for s in text.replace(" ", " \0").split("\0"))


OPEN_SIZE = min(56, *(_fit(t) for t in OPENERS.values()))
Y_OPEN, Y_LINE2, Y_LINE3 = 480, 560, 630
_w = max(_width(t, OPEN_SIZE) for t in OPENERS.values())
LINE_BOX = (int((W - _w) / 2 - 16), Y_OPEN - 14, int((W + _w) / 2 + 16), int(Y_OPEN + OPEN_SIZE * 1.3 + 16))


def words(version, t):
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a = float(np.clip((T_OPEN_OUT - t) / 0.3, 0.0, 1.0))
    if a > 0:
        caption(over, OPENERS[version], Y_OPEN, size=OPEN_SIZE, alpha=a)
    caption(over, LINE2, Y_LINE2, size=56)
    caption(over, LINE3, Y_LINE3, size=56, alpha=float(np.clip((t - T_OPEN_OUT) / 0.3, 0.0, 1.0)))
    return over


def frame(t, version="owner"):
    """The 1080 x 1920 picture at t seconds for one version; the version changes only the opener."""
    if t >= T_END:
        from reel_stubborn_dog import end_card
        return ink.finish(end_card(t - T_END), t)
    k = int(round(on(t, 2) * FPS))
    im = Image.fromarray(ink.draw(shapes(on(t, 2)), CAM, t, k)).convert("RGBA")
    return ink.finish(Image.alpha_composite(im, words(version, t)).convert("RGB"), t)


# ---- the sound: the same for both versions ----
def footfall_ticks(s):
    ts = np.arange(T_WALK[0], T_WALK[1], 1 / 240)
    last = {}
    for t in ts:
        x = hx_walk(t)
        for nm, ph in dog.PHASE.items():
            n = int(np.floor((x - XL) / 66.5 + ph))
            if nm in last and n > last[nm]:
                s.tick(t, hz=1300 if "front" in nm else 1200, vol=0.04, decay=0.012)
            last[nm] = n
    for j in range(5):                                           # each paw set on its tread
        span = CYC if j < 4 else 0.9
        for nm, w0, w1 in ORDER:
            s.tick(T_CL + j * CYC + w1 * span, hz=900 if "front" in nm else 700, vol=0.04, decay=0.012)


def sound(version=None):
    """The film's sound, one track for both versions (version is not used)."""
    s = Sound(END)
    s.pad(0.0, END, [174.6, 220.0, 261.6], vol=0.024, attack=0.4, release=1.2)
    for c in (0.4, 3.8, 7.3):                                    # her slow breath in and out
        s.hiss(c, c + 0.9, vol=0.014, smooth=40, flutter=0.5)
    s.hiss(T_UP[0] + 0.1, T_UP[1], vol=0.03, smooth=20)          # him getting up
    s.thump(T_UP[1] - 0.15, hz=95, vol=0.05, decay=0.04)
    footfall_ticks(s)
    s.thump(T_STAND[0] + 0.25, hz=85, vol=0.07, decay=0.05)      # up onto the bed
    s.hiss(6.35, 6.7, vol=0.02, smooth=30)                       # her breath let go
    for c in T_PAT:
        s.thump(c, hz=140, vol=0.06, decay=0.04)                 # the pillow's soft tap
        s.hiss(c - 0.03, c + 0.09, vol=0.014, smooth=10)
    s.thump(T_LIE[0] + 0.4, hz=80, vol=0.12, decay=0.06)         # down beside her
    s.hiss(T_LIE[0] + 0.5, T_LIE[0] + 1.0, vol=0.04, smooth=14, flutter=20)
    s.thump(9.05, hz=95, vol=0.07, decay=0.05)                   # one thump of his tail
    s.bell(T_END + 0.7, 783.99, vol=0.06, decay=0.8)
    return s


SHEET_AT = [0.6, 2.0, 3.1, 4.5, 5.7, 6.95, 8.2, 9.3]
FILES = {"owner": HERE / "first-night-up-owner.mp4", "child": HERE / "first-night-up-child.mp4"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", choices=("owner", "child", "both"), default="both")
    ap.add_argument("--at", nargs="+", type=float)
    ap.add_argument("--sheet", action="store_true")
    a = ap.parse_args()
    versions = ("owner", "child") if a.version == "both" else (a.version,)
    if a.at:
        OUT.mkdir(parents=True, exist_ok=True)
        for v in versions:
            for t in a.at:
                Image.fromarray(frame(t, v)).save(OUT / f"at-{v}-{t}.png")
                print(OUT / f"at-{v}-{t}.png")
        return
    from studio import check, render
    sys.path.insert(0, str(REPO))
    import pieces
    used = [__file__, REPO / "cloudflare/upagain/public/img/buyer-bed-dogs.jpg"]
    stop = pieces.gate("up-again", "first-night-up", 3) + pieces.unlisted("up-again", "first-night-up", used)
    if stop:
        raise SystemExit("not made: " + "; ".join(stop))
    snd = sound()
    problems = {}
    for v in versions:
        render(FILES[v], END, lambda t, v=v: frame(t, v), snd, SHEET_AT)
        if not a.sheet:
            problems[v] = [f"{v}: {p}" for p in check(FILES[v])]
            print(v, problems[v] or "check: ok")
    if a.sheet or len(versions) < 2:
        return
    joined = problems["owner"] + problems["child"]
    pieces.write_cut("up-again", "first-night-up", "brand/reels/up-again/reel_first_night_up.py", FILES["owner"], joined,
                     "with first-night-up-child.mp4, the same cut with other opening words")
    raise SystemExit(1 if joined else 0)


if __name__ == "__main__":
    main()
