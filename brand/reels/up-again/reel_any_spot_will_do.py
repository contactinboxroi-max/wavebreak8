"""any-spot-will-do (P4 of the source-by-stage brief, stage 2): the 16 year old dog everyone says any spot will do for.

The piece: experts/brands/up-again/pieces/any-spot-will-do/ (its idea, chain and shots files). Drawn in the ink look
(ink.py) with the shared dog (dog.py) and motion (anim.py), in the bedroom of first-night-up: his round bed on the
floor, her bed above it, the four steps against the bed's near side. The camera keeps the steps out of the picture
until he walks to them (stage 2: the steps are the last beat). No person: the human bed is empty.

    A  0.0  he stands by his floor bed, looks down at it, then up at the bed above. "He's 16. Everyone says / any spot will do."
    B  2.1  he walks to the foot of the steps; the camera follows and the steps come into view. "He disagrees."
       3.6  he climbs the four steps alone: front paws up, a pause, hind paws after.
       6.1  on the bed he turns round, walks to the middle, circles once and lies down.
    END 9.0 a buyer's own photo of the same steps, "Bed steps for small old dogs", "Link in bio", for 2.4 s.

    python reel_any_spot_will_do.py              the film, its sheet and the check (the piece's stages 1 to 3 must be done)
    python reel_any_spot_will_do.py --at 0 3.1   stills of those moments, in the scratch folder named by OUT"""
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
from studio import FPS, H, W, SAFE, Sound, caption  # noqa: E402

OUT = Path(os.environ.get("WB8_SCRATCH", tempfile.gettempdir())) / "anim" / "any-spot-will-do"
LINES = ("He's 16. Everyone says", "any spot will do.")
SAY = "He disagrees."
P = dog.P
FL = ink.FLOOR_Y

# ---- the clock (seconds) ----
T_DOWN = (0.25, 0.7)                              # his head goes down to the floor bed
T_UPL = (1.3, 1.65)                               # and comes up to the bed above
T_WALK = (2.1, 3.45)                              # across the boards to the foot of the steps
T_SET = (3.45, 3.6)                               # his feet set at the bottom
T_CL = 3.65                                       # the climb starts
CYC = 0.36                                        # one tread
LAST = 0.7                                        # the last go: front paws on the mattress, hind paws on the top step
T_TOP = T_CL + 4 * CYC + LAST
T_STAND = (T_TOP, T_TOP + 0.28)                   # all four paws on the mattress
T_TURN1 = (T_STAND[1], T_STAND[1] + 0.3)          # he turns to face the pillow end
T_WALK2 = (T_TURN1[1], T_TURN1[1] + 0.7)          # a few steps along the bed, to its middle
T_CIRC = (T_WALK2[1], T_WALK2[1] + 0.5)           # one turn round, in place
T_LIE = (T_CIRC[1], T_CIRC[1] + 0.6)              # and down
T_END = 9.0
END = T_END + 2.4
CUTS = [T_END]
T_SAY = T_WALK[0]                                 # "He disagrees." comes in as he starts to walk

# ---- the room ----
BED = -220.0                                      # the bed's left end: headboard and pillow
MIDDLE = BED + ink.LEN / 2                        # the middle of the bed
CX_BED = -250.0                                   # the round dog bed's middle
HW = 100.0                                        # its half width
BED_Y = FL - 10.0
XSTART = -430.0                                   # his hips, standing by the floor bed
X0 = -130.0                                       # his hips at the foot of the steps
XT = 200.0                                        # his hips on the mattress after the climb
MATY = ink.ground(ink.N * ink.T)


def dogbed():
    """His round bed on the floor: a back bolster, the cushion, and a low front rim."""
    hw, c = HW, CX_BED
    back = dog.smooth([(c - hw, -22), (c - hw + 5, -50), (c - hw + 30, -64), (c + hw - 30, -64), (c + hw - 5, -50),
                       (c + hw, -22)], 6)
    rim = dog.smooth([(c - hw - 3, -24), (c - hw + 3, -10), (c - hw + 20, -4), (c + hw - 20, -4), (c + hw - 3, -10),
                      (c + hw + 3, -24), (c + hw - 22, -16), (c, -13), (c - hw + 22, -16)], 6)
    col, dark = (160, 98, 84), (118, 78, 80)
    return ([("dog_bed_back", back, col, 1.0, True), ("dog_bed_cushion", dog.ellipse(c, -17, hw - 6, 10), dark, 1.0, True)],
            [("dog_bed_front", rim, col, 1.0, True)])


BED_BACK, BED_FRONT = dogbed()
ROOM = ink.backdrop() + ink.bed(sleeper=False, head=False, head_left=True, foot=BED) + ink.steps()


def breath(t):
    return 0.012 * np.sin(2 * np.pi * t / 1.9)


# ---- him, drawn facing right in his own space; the mirror in him() turns him round ----
FLATF = lambda x: FL                              # noqa: E731
STAND_FL = dict(hip=P(XSTART, FL - dog.STAND), pitch=0.0, paws=dog.standing(P(XSTART, FL - dog.STAND), 0.0, FL))


def act_look(t):
    """Standing by his floor bed: his head goes down to it and stays a moment, then comes up to the bed above, ears up."""
    head = key(t, [(0.0, -4.0), (T_DOWN[0], -4.0), (T_DOWN[1], 44.0, "io"), (T_UPL[0], 44.0), (T_UPL[1], -26.0, "io"),
                   (T_WALK[0], -26.0)])
    look = key(t, [(0.0, P(0.9, -0.2)), (T_DOWN[0], P(0.9, -0.2)), (T_DOWN[1], P(0.9, 0.7), "io"), (T_UPL[0], P(0.9, 0.7)),
                   (T_UPL[1], P(0.8, -0.9), "io")])
    p = dog.pose(**STAND_FL, head=head, lid=0.42 + 0.5 * dog.blink(t, 1.05), look=look,
                 brow=key(t, [(T_UPL[0], -0.2), (T_UPL[1], 0.3, "out")]), squash=1 + breath(t),
                 tail=-12.0 + 4.0 * np.sin(2 * np.pi * 0.7 * t))
    p["ear"] = -20.0 * key(t, [(T_UPL[1] - 0.1, 0.0), (T_UPL[1] + 0.1, 1.0, "out"), (T_WALK[0], 0.4, "io")])
    return p


def hx_walk(t):
    return key(t, [(T_WALK[0], XSTART), (T_WALK[0] + 0.15, XSTART + 6, "in"), (T_WALK[1], X0, "out")])


def act_walk(t):
    w = dog.walk(hx_walk(t), FLATF, XSTART)
    blend = ease(min((t - T_WALK[0]) / 0.15, 1.0))
    if blend < 1:
        w["paws"] = mix(STAND_FL["paws"], w["paws"], blend)
    return dog.pose(**w, tail=-6 + 8 * np.sin(2 * np.pi * 2.0 * t), lid=0.35, look=P(1.0, -0.4), brow=-0.2, squash=1 + breath(t))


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
    span = CYC if j < n_cyc else LAST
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


SET = {nm: lane_paw(nm, 0) for nm in LANES}
FOOT_POSE = settle(hips_of(0), SET)


def act_foot(t):
    """Feet set at the bottom, his nose near the first tread, a look up it."""
    p = dict(FOOT_POSE)
    if t < T_SET[1]:
        p["paws"] = dog.steps_between(dog.walk(X0 - 1e-3, FLATF, XSTART)["paws"], SET, (t - T_SET[0]) / (T_SET[1] - T_SET[0]), lift=5.0)
    return dog.pose(**p, head=10.0 - 6.0 * ease((t - 3.5) / 0.15), tail=-6.0, lid=0.4, look=P(1.0, -0.4), squash=1 + breath(t))


def act_climb(t):
    w = careful(t)
    return dog.pose(**w, tail=-6 + 2 * np.sin(2 * np.pi * 1.1 * t), lid=0.4, look=P(1.0, -0.4), brow=-0.2, squash=1 + breath(t))


HIP_T = P(XT, MATY - dog.STAND)
ON_BED = dog.pose(hip=HIP_T, pitch=0.0, paws=dog.standing(HIP_T, 0.0, MATY), head=-2.0, lid=0.35, look=P(1.0, -0.2),
                  tail=-8.0)
XCL = XT + ink.OFF_X + dog.L * 0.45               # the middle of his body on landing: the mirror's line while he turns
U = float(XCL - MIDDLE)                           # how far along the bed he walks, to its middle
XS = XT + U                                       # his hips (in his own space) when he has walked it


def act_stand(t):
    """Front paws on the mattress and hind paws up on the top step, then all four paws on the bed."""
    a = act_climb(T_TOP - 1e-6)
    u = (t - T_STAND[0]) / (T_STAND[1] - T_STAND[0])
    p = mix(a, ON_BED, ease(u))
    p["paws"] = dog.steps_between(a["paws"], ON_BED["paws"], u, lift=12.0)
    return p


def travel(t):
    """How far he has walked back along the bed (in his own space, to the right; mirrored, he goes left)."""
    return key(t, [(T_WALK2[0], 0.0), (T_WALK2[0] + 0.1, 3.0, "in"), (T_WALK2[1], U, "out")])


def act_walk2(t):
    d = travel(t)
    w = dog.walk(XT + d, lambda x: MATY, XT, stride=50.0, lift=6.0)
    blend = ease(min((t - T_WALK2[0]) / 0.12, 1.0))
    if blend < 1:
        w["paws"] = mix(ON_BED["paws"], w["paws"], blend)
    return dog.pose(**w, tail=-4 + 8 * np.sin(2 * np.pi * 1.8 * t), lid=0.3, look=P(1.0, -0.4), squash=1 + breath(t))


def stand_at(x):
    hp = P(x, MATY - dog.STAND)
    return dog.pose(hip=hp, pitch=0.0, paws=dog.standing(hp, 0.0, MATY), tail=-4.0, lid=0.3, look=P(1.0, -0.3))


def act_circle(t):
    """Standing in the middle, head low as a dog's is when it turns to settle."""
    p = stand_at(XS)
    p["head"] = key(t, [(T_CIRC[0], -2.0), (T_CIRC[0] + 0.2, 9.0, "io"), (T_CIRC[1], 6.0, "io")])
    p["squash"] = 1 + breath(t)
    return p


def act_down(t):
    """Down in the middle: the hips sink, the chest follows, the head lands after the body; a slow blink, one thump of the tail."""
    t1 = T_LIE[0]
    stand = stand_at(XS)
    stand["head"] = 6.0
    b = dog.pose(**{**dog.lying(XS - 6, MATY), "head": 26.0}, lid=0.5, tail=34.0)
    u = (t - t1) / 0.25
    p = mix(stand, b, ease(u, "back") if u < 1 else 1.0)
    p["paws"] = mix(stand["paws"], b["paws"], ease(min(u, 1), "out"))
    p["squash"] = key(t, [(t1, 1.04), (t1 + 0.25, 0.88, "in"), (t1 + 0.35, 1.03, "out"), (t1 + 0.5, 1.0)]) + breath(t)
    p["head"] = key(t, [(t1 + 0.05, 6.0), (t1 + 0.3, 30.0, "back"), (t1 + 0.5, 26.0), (t1 + 0.9, 26.0), (t1 + 1.2, 23.0, "io")])
    p["lid"] = key(t, [(t1 + 0.25, 0.5), (t1 + 0.5, 0.55)]) + 0.45 * dog.blink(t, T_END - 0.6)
    p["tail"] = 34 - 30 * dog.blink(t, T_END - 0.3)
    return p


def acting(t):
    if t < T_WALK[0]:
        return act_look(t)
    if t < T_WALK[1]:
        return act_walk(t)
    if t < T_CL:
        return act_foot(t)
    if t < T_TOP:
        return act_climb(t)
    if t < T_STAND[1]:
        return act_stand(t)
    if t < T_TURN1[1]:
        return dict(ON_BED, paws=dict(ON_BED["paws"]), squash=1 + breath(t))
    if t < T_WALK2[1]:
        return act_walk2(t)
    if t < T_CIRC[1]:
        return act_circle(t)
    return act_down(min(t, T_END - 1e-3))


def flip(t):
    """1 facing right, -1 facing left: through zero in the turn on the bed, again twice in the circle."""
    if t < T_TURN1[0]:
        return 1.0
    if t < T_TURN1[1]:
        return float(np.cos(np.pi * ease((t - T_TURN1[0]) / (T_TURN1[1] - T_TURN1[0]))))
    h = (T_CIRC[0] + T_CIRC[1]) / 2
    if t < T_CIRC[0]:
        return -1.0
    if t < h:
        return float(-np.cos(np.pi * ease((t - T_CIRC[0]) / (h - T_CIRC[0]))))
    if t < T_CIRC[1]:
        return float(np.cos(np.pi * ease((t - h) / (T_CIRC[1] - h))))
    return -1.0


def centre(p):
    return p["hip"][0] + ink.OFF_X + dog.L * 0.45


def world_x(t):
    """Where the middle of his body is in the world: where he landed, then back along the bed as he walks."""
    if t < T_TURN1[0]:
        return None
    return XCL - (travel(t) if t >= T_WALK2[0] else 0.0)


pose_at = dog.performer(acting, T_END)
LEAD = 2 / FPS                                    # his head turns one drawing before his body


def him(t):
    """His shapes. Facing left he is drawn mirrored about the middle of his body; mid-turn his body narrows while his
    head stays a whole profile, already facing the new way one drawing early. Never the front face."""
    p = pose_at(t)
    s = flip(t)
    shapes = ink.dog_shapes(p)
    hd = 1.0 if flip(t + LEAD) >= 0 else -1.0
    xw = world_x(t)
    if xw is None or (s == 1.0 and hd == 1.0 and abs(xw - centre(p)) < 1e-6):
        return shapes
    c = centre(p)
    pv = dog.pivot(p)[0] + ink.OFF_X
    pv2 = xw + (pv - c) * s
    h0 = next(i for i, sh in enumerate(shapes) if sh[0] == "dog_tag") + 1
    return [(n, np.column_stack([xw + (q[:, 0] - c) * s if k < h0 else pv2 + (q[:, 0] - pv) * hd, q[:, 1]]), col, d, e)
            for k, (n, q, col, d, e) in enumerate(shapes)]


def shapes(t):
    return ROOM + BED_BACK + BED_FRONT + him(t)


# ---- the camera: on ones, while the drawing changes on twos. Until he walks, its right edge stays left of the steps ----
def cam_x(t):
    return key(t, [(0.0, -350.0), (T_WALK[0], -350.0), (T_WALK[1] + 0.1, 20.0, "io"), (T_TOP, 40.0, "io"),
                   (T_WALK2[1], 110.0, "io"), (T_END, 110.0)])


def zoom(t):
    return key(t, [(0.0, 1.8), (T_WALK[0], 1.8), (T_WALK[1] + 0.1, 1.3, "io"), (T_END, 1.32)])


def cam_y(t):
    return key(t, [(0.0, -180.0), (T_WALK[0], -180.0), (T_WALK[1] + 0.1, -240.0, "io")])


CAM = Camera(W, H, cam_x, cam_y, zoom, home=(0.0, -250.0))


def right_edge(t):
    """The world x at the picture's right edge (the dog's plane)."""
    return cam_x(t) + (W / 2) / zoom(t)


# ---- the words ----
Y1, Y2, Y3 = 300, 386, 480


def words(t):
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    caption(over, LINES[0], Y1, size=64)
    caption(over, LINES[1], Y2, size=64)
    a = float(np.clip((t - T_SAY) / 0.3, 0.0, 1.0))
    if a > 0:
        caption(over, SAY, Y3, size=56, alpha=a)
    return over


def frame(t):
    """The 1080 x 1920 picture at t seconds."""
    if t >= T_END:
        from reel_stubborn_dog import end_card
        return ink.finish(end_card(t - T_END), t)
    k = int(round(on(t, 2) * FPS))
    im = Image.fromarray(ink.draw(shapes(on(t, 2)), CAM, t, k)).convert("RGBA")
    return ink.finish(Image.alpha_composite(im, words(t)).convert("RGB"), t)


# ---- the sound ----
def footfall_ticks(s):
    last = {}
    for t in np.arange(T_WALK[0], T_WALK[1], 1 / 240):
        x = hx_walk(t)
        for nm, ph in dog.PHASE.items():
            n = int(np.floor((x - XSTART) / 66.5 + ph))
            if nm in last and n > last[nm]:
                s.tick(t, hz=1300 if "front" in nm else 1200, vol=0.04, decay=0.012)
            last[nm] = n
    for j in range(5):                                           # each paw set on its tread
        span = CYC if j < 4 else LAST
        for nm, w0, w1 in ORDER:
            s.tick(T_CL + j * CYC + w1 * span, hz=900 if "front" in nm else 700, vol=0.04, decay=0.012)
    last = {}
    for t in np.arange(T_WALK2[0], T_WALK2[1], 1 / 240):
        for nm, ph in dog.PHASE.items():
            n = int(np.floor(travel(t) / 50.0 + ph))
            if nm in last and n > last[nm]:
                s.tick(t, hz=700 if "front" in nm else 600, vol=0.03, decay=0.012)
            last[nm] = n


def sound():
    s = Sound(END)
    s.pad(0.0, END, [174.6, 220.0, 261.6], vol=0.024, attack=0.4, release=1.2)
    s.hiss(T_DOWN[0], T_DOWN[1] + 0.3, vol=0.012, smooth=40, flutter=0.5)      # a breath out at the floor bed
    footfall_ticks(s)
    s.thump(T_STAND[0] + 0.2, hz=85, vol=0.07, decay=0.05)       # up onto the bed
    s.hiss(T_CIRC[0], T_CIRC[1], vol=0.02, smooth=30)            # the turn
    s.thump(T_LIE[0] + 0.3, hz=80, vol=0.12, decay=0.06)         # down in the middle
    s.hiss(T_LIE[0] + 0.4, T_LIE[0] + 0.9, vol=0.04, smooth=14, flutter=20)
    s.thump(T_END - 0.3, hz=95, vol=0.07, decay=0.05)            # one thump of his tail
    s.bell(T_END + 0.7, 783.99, vol=0.06, decay=0.8)
    return s


SHEET_AT = [0.5, 1.2, 1.9, 3.0, 4.2, 5.4, 6.6, 7.8]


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
    stop = pieces.gate("up-again", "any-spot-will-do", 3) + pieces.unlisted("up-again", "any-spot-will-do", used)
    if stop:
        raise SystemExit("not made: " + "; ".join(stop))
    out = HERE / "any-spot-will-do.mp4"
    render(out, END, frame, sound(), SHEET_AT)
    problems = check(out, cuts=CUTS)
    print(problems or "check: ok")
    pieces.write_cut("up-again", "any-spot-will-do", "brand/reels/up-again/reel_any_spot_will_do.py", out, problems)
