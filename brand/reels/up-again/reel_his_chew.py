"""his-chew (B4 of the books test, the his-way arm): the old dog who still does bedtime his way (2026-12-06).

The piece: experts/brands/up-again/pieces/his-chew/ (its idea, chain and shots files); the idea as the owner said yes
to it: experts/brands/up-again/briefs/2026-12-04-books-test.md, "B4 his-chew". Drawn in the look the owner picked on
2026-12-04 (ink.py), with the shared dog (dog.py) and motion (anim.py), in never-use-them's bedroom: the bed's head end
at the left, her asleep in it (her shoulder and arm under the covers), the steps against its near side; on the floor
left of the headboard, his own round dog bed. Three shots (him going, the room without him, him back with his toy),
the camera on ones, one zoom in each while he climbs and settles (plain pans: the steps keep one size, the bed never
tilts), all four steps whole in every shot once he is at them. The words stay up to the end card. He turns head first
(his head swings round in profile, then his body follows): v5's turn drew a thin, mask-like face for two frames.

    A  0.0   night. He sits on the floor by the bed, near her pillow, face in profile, looking up at it; all four
             steps in the shot. "He can't jump anymore. / He still does bedtime his way."
       1.1   he gets up, walks to the steps and up two of them; stops and looks up at the bed.
       2.65  his ears lift: a thought. He backs down the two steps, paw by paw, to the floor (no turn on a tread, no
             slip, no jump), turns round on the floor and walks off past her pillow.
    B  4.13  cut as his nose reaches the edge (his whole head in every frame): the room, wider, her asleep, no dog.
    C  4.43  cut back to him at his own dog bed on the floor, left of the headboard, head down: he lifts his rope toy
             off it in his mouth, turns and walks back past the bed's head end, up all four steps and onto the bed,
             and down by her with it still in his mouth; a slow blink, one thump of his tail. The camera pulls
             straight back to the whole bed.
    END 9.0  a buyer's own photo of the same steps, "Bed steps for small old dogs", "Link in bio", 2.4 s.

The toy is a short, thick knotted rope toy, cream with green twist strands, a fat frayed tuft at each knot, 1.5 times
v4's size: not a bone (a bone shape reads as a treat), not red and white (a candy cane), not long and thin past his
muzzle (whiskers, a cigar). The brief asks for a chew that reads as a toy, not food: it comes off his own bed, not
out of a bowl.

    python reel_his_chew.py              the film, its sheet and the check (the piece's stages 1 to 3 must be done)
    python reel_his_chew.py --at 0 3.1   stills of those moments, in the scratch folder named by OUT"""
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
from anim import Camera, ease, key, mix, on, rot  # noqa: E402
from studio import FPS, H, W, Sound, caption  # noqa: E402

OUT = Path(os.environ.get("WB8_SCRATCH", tempfile.gettempdir())) / "anim" / "his-chew"
LINES = ("He can't jump anymore.", "He still does bedtime his way.")
BED = -170.0                             # the bed's head end, at the left: headboard and pillow in the first frame;
                                         # 40 right of never-use-them's, so he lies on the bed, not at its very end
XS = -150.0                              # his seat on the floor, by her pillow, his nose clear of the steps
X0 = -140.0                              # his hips standing at the foot of the steps (no paw on the first riser)
XSTOP = 36.0                             # his hips two steps up: hind paws on the first tread, front on the third
XBACK = -120.0                           # his hips when the backing down reaches the floor
XP = -490.0                              # where he is when we see him again: at his own dog bed, left of the
                                         # headboard, facing it, his head down to the toy on it (his walk is still
                                         # counted from X0, so his footfalls on the steps match the first climb)
XD = 278.0                               # his hips on the bed, by her knees
T_UP, T_W1, T_S1, T_LOOK, T_IDEA, T_BK, T_BK2 = 1.1, 1.4, 2.1, 2.25, 2.65, 2.85, 3.45
TURN = (3.6, 3.82)                       # his turn on the floor, away from the steps
T_CUT = 124 / FPS                        # the cut away, as his nose reaches the edge: his whole head in, every frame
T_IN = 133 / FPS                         # the room without him, 0.3 s (v5's 0.4 s, less the time the pickup needs)
T_LIFT = (T_IN + 4 / FPS, T_IN + 12 / FPS)   # his head down at his bed, then up with the toy in his mouth
TURN3 = (146 / FPS, 146 / FPS + 0.22)    # his turn back toward the steps, as long as the first one
T_ON = 222 / FPS                         # on the bed
T_STEP = T_ON - 1.45                     # his front paws at the first step: the climb takes as long as in v4
T_END = 270 / FPS                        # 1.6 s on the bed, the story 9.0 s (whole frames: a cut on a float lands a
END = T_END + 2.4                        # frame late)
CUTS = [T_CUT, T_IN, T_END]              # three shots: him going, the room without him, him back with his toy
EMPTY = (30.0, -250.0, 1.5)              # the room without him: the bed, her asleep, the steps, the empty floor;
                                         # wider than the first shot by about as much as v5's was
Z1 = Z3 = 1.75                           # one zoom for the first and last shots, plain pans only, so the steps keep
                                         # one size and the bed never tilts; wide enough that all four steps are whole
                                         # in the first shot from its first frame (v5's 2.3 cut the top step off), and
                                         # in the last from the moment he reaches them to the end (v5's 2.4 cut them)
C1 = -33.0                               # the first shot holds still: the steps' right end and his turn both in it
LEAD3 = (84.0, 150.0)                    # the last shot, the camera this far right of his hips: his bed, him and her
                                         # head at the start; him left of the middle as he reaches the steps
C3_BED = 235.0                           # and where it settles: the four steps and him on the bed, whole
Y_WALK, Y_BED = -290.0, -305.0           # the last shot's height on the floor (her head and the headboard's top
                                         # under the words), then on the bed
PULL = (T_ON + 0.8, T_ON + 1.35)         # then a straight pull back, once he is down
WIDE = (135.0, -190.0, 1.3)              # the last shot: the whole bed, her asleep and him by her with his toy; the
                                         # window above the words (at -255 its sill ran under them)
FL = ink.FLOOR_Y
FLAT = lambda x: FL                      # noqa: E731  the floor alone, for his walk out (drawn facing left)

FEET = ink.feet(BED + ink.LEN - 40)       # her two feet bumps: left out, they sat under his chest where he lies
# her shoulder and arm under the covers, from under her chin to the bed's edge: the pillow's white lobe there read as
# a white arm and her head as pasted on (v4 cold reader); in the covers' colour, its outline is the line of her
# shoulder under her head and of her arm along the edge of the bed
ARM = [("her_arm", dog.smooth([(-178, -271), (-190, -250), (-197, -226), (-150, -218), (-80, -219), (-58, -229),
                               (-62, -246), (-90, -254), (-138, -260), (-152, -275), (-158, -292), (-170, -304)], 6), ink.LUMP, 1.0, True)]
NIGHT = [sh for sh in ink.bed(sleeper=True, foot=BED, head_left=True)
         if not any(sh[0] == f[0] and np.array_equal(np.asarray(sh[1]), np.asarray(f[1])) for f in FEET)]
_i = next(i for i, sh in enumerate(NIGHT) if sh[0].startswith("her_"))
# where the floor meets the wall, left of the bed only, ending under the headboard's far corner (nothing pokes out of
# the bed's other end); seen only in the last shot, where v5 had him in a blank space (v5 cold reader 25)
FLOORLINE = [("crease", np.array([(-3000.0, -128.0), (-350.0, -128.0)]), None, 1.0, True)]
# his own round dog bed on the floor there: a back bolster, the cushion, the lower front bolster; his toy lies on its
# near edge. Brick red and plum, so the cream toy stands out on it, and a bed, not a bowl: he lifts a toy off his bed
DOGBED = [("dog_bed_back", dog.smooth([(-700, -38), (-696, -60), (-676, -70), (-570, -70), (-550, -60), (-545, -38)], 6),
           (160, 98, 84), 1.0, True),
          ("dog_bed_cushion", dog.ellipse(-622, -42, 70, 9), (118, 78, 80), 1.0, True),
          ("dog_bed_front", dog.smooth([(-704, -40), (-700, -22), (-686, -14), (-560, -14), (-546, -22), (-541, -40),
                                        (-560, -33), (-622, -30), (-684, -33)], 6), (160, 98, 84), 1.0, True)]
NIGHT = ink.backdrop() + FLOORLINE + NIGHT[:_i] + ARM + NIGHT[_i:] + ink.steps() + DOGBED


def breath(t):
    return 0.012 * np.sin(2 * np.pi * t / 1.9)


# ---- his acting, in his own world, facing right; flip(t) says when he is drawn facing left ----
SIT = dog.sitting(XS, FL)
UP = -SIT["pitch"] - 36.0                # his head tipped up to the bed
STAND_HIP = dog.P(X0, FL - dog.STAND)
STAND_PAWS = dog.standing(STAND_HIP, 0.0, FL)
STAND = dog.pose(hip=STAND_HIP, pitch=0.0, paws=STAND_PAWS, head=-6.0, lid=0.4, look=dog.P(1.0, -0.3), brow=-0.3,
                 tail=-4.0)


def walk(x, ground=ink.ground, x0=X0):
    return dog.walk(x, ground, x0, edges=ink.EDGES if ground is ink.ground else ())


STOP_W = walk(XSTOP)
STOP_PAWS = dict(STOP_W["paws"], front_far=walk(XSTOP + 12)["paws"]["front_far"])   # the far front paw, mid-step at
                                                                                      # XSTOP, set down where it lands


def act_a(t):
    """Sitting by her pillow, looking up at the bed from the first frame: the head lifts to measure it, a slow blink,
    the tail sweeps once."""
    head = UP + key(t, [(0.0, 5.0), (0.3, 5.0), (0.8, -4.0, "io"), (1.1, -2.0)])
    return dog.pose(**{**SIT, "head": head}, lid=0.42 + 0.58 * dog.blink(t, 0.62), look=dog.P(0.8, -0.8), brow=-0.5,
                    squash=1 + breath(t), tail=52.0 - 14 * np.sin(np.pi * np.clip((t - 0.2) / 0.6, 0, 1)))


def act_up(t):
    """Up off his seat: the hips rise past standing and settle."""
    a, u = act_a(T_UP), (t - T_UP) / (T_W1 - T_UP)
    p = mix(a, STAND, ease(u, "back"))
    p["paws"] = dog.steps_between(a["paws"], STAND_PAWS, u)
    return p


def hx1(t):
    return key(t, [(T_W1, X0), (T_W1 + 0.12, X0 + 8, "in"), (T_S1, XSTOP, "out")])


def act_climb(t):
    """To the steps and up two of them; the first 0.15 s blends his paws from standing."""
    w = walk(hx1(t))
    blend = ease(min((t - T_W1) / 0.15, 1.0))
    if blend < 1:
        w["paws"] = mix(STAND_PAWS, w["paws"], blend)
    return dog.pose(**w, tail=-8 + 10 * np.sin(2 * np.pi * 2.2 * t), lid=0.38, look=dog.P(1.0, -0.4), brow=-0.2,
                    squash=1 + breath(t))


def stop_pose(t, **kw):
    return dog.pose(**{**STOP_W, "paws": STOP_PAWS, **kw}, squash=1 + breath(t))


def act_stop(t):
    """Two steps up he stops: the far front paw comes down, he looks up at the bed; then his ears lift (a thought)
    and his head comes level: he has decided."""
    if t < T_LOOK:
        a = act_climb(T_S1 - 1e-6)
        u = (t - T_S1) / (T_LOOK - T_S1)
        p = mix(a, stop_pose(t, head=STOP_W["head"], tail=-6.0, lid=0.38, look=dog.P(1.0, -0.4), brow=-0.2), ease(u))
        p["paws"] = dog.steps_between(a["paws"], STOP_PAWS, u)
        return p
    head = key(t, [(T_LOOK, STOP_W["head"]), (T_LOOK + 0.3, -14.0, "io"), (T_IDEA, -12.0), (T_IDEA + 0.08, -20.0, "out"),
                   (T_BK, 6.0, "io")])
    p = stop_pose(t, head=head, tail=-6.0, look=dog.P(1.0, key(t, [(T_LOOK, -0.4), (T_LOOK + 0.2, -1.0)])),
                  lid=key(t, [(T_IDEA, 0.4), (T_IDEA + 0.06, 0.1, "out"), (T_BK, 0.3)]),
                  brow=key(t, [(T_IDEA, -0.4), (T_IDEA + 0.06, 0.4, "out")]))
    p["ear"] = -22.0 * key(t, [(T_IDEA, 0.0), (T_IDEA + 0.06, 1.0, "out"), (T_BK + 0.1, 0.2, "io")])
    p["tail"] = -6.0 + 26 * dog.blink(t, T_IDEA + 0.05)
    return p


def hb(t):
    return key(t, [(T_BK, XSTOP), (T_BK + 0.1, XSTOP - 6, "in"), (T_BK2, XBACK, "out")])


def act_back(t):
    """He backs down the way he came, hind paws first, a step at a time, to the floor; then the last front paw comes
    off the first tread and he stands square on the floor at the foot of the steps."""
    if t < T_BK2:
        w = walk(hb(t))
        a = act_stop(T_BK - 1e-6)
        blend = ease(min((t - T_BK) / 0.15, 1.0))
        p = dog.pose(**w, tail=-4.0, lid=0.3, look=dog.P(1.0, 0.2), brow=0.2, squash=1 + breath(t))
        if blend < 1:
            p = mix(a, p, blend)
            p["paws"] = mix(STOP_PAWS, w["paws"], blend)
        return p
    a = act_back(T_BK2 - 1e-6)
    u = (t - T_BK2) / (TURN[0] - T_BK2)
    p = mix(a, STAND, ease(u))
    p["paws"] = dog.steps_between(a["paws"], STAND_PAWS, u)
    return p


def wx(t):
    return key(t, [(TURN[1], X0), (TURN[1] + 0.12, X0 + 8, "in"), (TURN[1] + 1.0, X0 + 8 + 0.88 * 380, "lin")])


def act_out(t):
    """Facing left (flip): out of the shot across the floor, in his own world a walk to the right on flat floor."""
    w = walk(wx(t), FLAT)
    blend = ease(min((t - TURN[1]) / 0.15, 1.0))
    if blend < 1:
        w["paws"] = mix(STAND_PAWS, w["paws"], blend)
    return dog.pose(**w, tail=-6 + 8 * np.sin(2 * np.pi * 2.2 * t), lid=0.3, look=dog.P(1.0, 0.1), brow=0.1,
                    squash=1 + breath(t))


HIP3 = dog.P(XP, FL - dog.STAND)
PAWS3 = dog.standing(HIP3, 0.0, FL)
STAND3 = dog.pose(hip=HIP3, pitch=0.0, paws=PAWS3, head=-6.0, lid=0.3, look=dog.P(1.0, -0.2), brow=0.2, tail=-4.0)
PICK = dog.pose(hip=HIP3 + (0, 10), pitch=10.0, paws=PAWS3, neck=-16.0, head=40.0, lid=0.4, look=dog.P(1.0, 0.5),
                tail=6.0)                # head down at his bed, the toy in his mouth on its near edge (drawn facing left)


def hx2(t):
    return key(t, [(TURN3[1], XP), (TURN3[1] + 0.15, XP + 12, "in"), (T_STEP, X0, "lin"), (T_ON - 0.18, XD - 14, "lin"),
                   (T_ON, XD, "out")])


def act_in(t):
    """At his bed, head down: he lifts his rope toy off it and turns round (flip), then back across the floor with it
    in his mouth, up all four steps, onto the bed and down by her, the toy still in his mouth; a slow blink, one
    thump of his tail."""
    on_bed = ink.ground(XD) - dog.STAND
    wag = np.sin(2 * np.pi * 2.2 * t)
    if t < TURN3[1]:
        p = mix(PICK, STAND3, ease((t - T_LIFT[0]) / (T_LIFT[1] - T_LIFT[0]), "out"))
        p["tail"] = p["tail"] + (10 * wag if t > T_LIFT[0] else 0.0)
        p["squash"] = 1 + breath(t)
        return p
    if t < T_ON:
        w = walk(hx2(t))
        blend = ease(min((t - TURN3[1]) / 0.15, 1.0))
        if blend < 1:
            w["paws"] = mix(PAWS3, w["paws"], blend)
        return dog.pose(**w, tail=-4 + 14 * wag, lid=0.3, look=dog.P(1.0, -0.4), brow=0.2, squash=1 + breath(t))
    stand = dog.pose(hip=dog.P(XD, on_bed), pitch=0.0, paws=dog.standing((XD, on_bed), 0.0, ink.ground(XD)), tail=-12.0,
                     lid=0.35, look=dog.P(1.0, -0.2))
    a = act_in(T_ON - 1e-6)
    t1 = T_ON + 0.13
    if t < t1:
        p = mix(a, stand, ease((t - T_ON) / 0.13))
        p["paws"] = dog.steps_between(a["paws"], stand["paws"], (t - T_ON) / 0.13)
        return p
    b = dog.pose(**{**dog.lying(XD - 6, ink.ground(XD)), "head": 26.0}, lid=0.5, tail=34.0)
    u = (t - t1) / 0.25                                      # down past lying, squashed, then settled
    p = mix(stand, b, ease(u, "back") if u < 1 else 1.0)
    p["paws"] = mix(stand["paws"], b["paws"], ease(min(u, 1), "out"))
    p["squash"] = key(t, [(t1, 1.04), (t1 + 0.25, 0.88, "in"), (t1 + 0.35, 1.03, "out"), (t1 + 0.5, 1.0)]) + breath(t)
    p["head"] = key(t, [(t1 + 0.05, stand["head"]), (t1 + 0.3, 30.0, "back"), (t1 + 0.5, 26.0), (t1 + 0.9, 26.0),
                        (t1 + 1.2, 23.0, "io")])            # the head lands after the body, then rests a little lower
    p["lid"] = key(t, [(t1 + 0.25, 0.5), (t1 + 0.5, 0.55)]) + 0.45 * dog.blink(t, T_ON + 0.8)
    p["tail"] = 34 - 30 * dog.blink(t, T_ON + 1.1)
    return p


def acting(t):
    if t < T_UP:
        return act_a(t)
    if t < T_W1:
        return act_up(t)
    if t < T_S1:
        return act_climb(t)
    if t < T_BK:
        return act_stop(t)
    if t < TURN[1]:
        return act_back(t) if t < TURN[0] else dict(STAND)
    if t < T_IN:
        return act_out(min(t, T_CUT))
    return act_in(min(t, T_END - 1e-3))


def flip(t):
    """1 facing right, -1 facing left; through zero in each turn, the way a cut-out dog turns on paper: away from
    the steps in the first shot, back toward them at his bed in the last."""
    if t >= T_IN:
        if t < TURN3[0]:
            return -1.0
        if t < TURN3[1]:
            return -float(np.cos(np.pi * ease((t - TURN3[0]) / (TURN3[1] - TURN3[0]))))
        return 1.0
    if t < TURN[0]:
        return 1.0
    if t < TURN[1]:
        return float(np.cos(np.pi * ease((t - TURN[0]) / (TURN[1] - TURN[0]))))
    return -1.0


pose_at = dog.performer(acting, T_END, cuts=[T_IN])   # no narrowed head: he never faces us (see him())
CX = X0 + ink.OFF_X + dog.L * 0.45       # he turns about the middle of his body
CX3 = XP + ink.OFF_X + dog.L * 0.45      # and at his bed
LEAD = 2 / FPS                           # his head turns one drawing before his body


# ---- his rope toy ----
ROPE, STRIPE = (238, 226, 198), (88, 136, 98)     # cream and green: red and white bands read as a candy cane
TOY_A, TOY_B = 28.0, 72.0                # its two knots, as drawn in v4 (head space)
TOY_K = 1.5                              # v5: 1.5 times v4's size, about its middle (50, 3), moved to (47, 5): the
TOY_C0, TOY_C1 = np.array([50.0, 3.0]), np.array([47.0, 5.0])   # front knot ends at x 95, under the tip of his
                                         # nose (94), and its tufts hang below his jaw, against what is behind him


def toy(p, at=(ink.OFF_X, 0.0)):
    """A short thick rope toy held across his mouth, bitten in the middle: a knot at each end and a fat frayed tuft
    hanging down from each, nothing thin sticking out (a long thin rope past his muzzle read as whiskers or a cigar).
    It turns with his head (head space: profile facing right, the pivot at the top of the neck)."""
    pv, ang = dog.pivot(p), p["pitch"] + p["head"]

    def hd(pts):
        q = (np.asarray(pts, float) - TOY_C0) * TOY_K + TOY_C1
        return rot(pv + q, pv, ang) + at

    out = []
    for x, s in ((TOY_A, -1.0), (TOY_B, 1.0)):              # the tufts first, under the knots
        c = np.array([x, 10.0])
        out.append(("dog_toy_tuft", hd(dog.smooth([c + (-7, 0), c + (-9 + s, 9), c + (-7 + 2 * s, 15),
                                                   c + (-3 + s, 11), c + (2 * s, 16), c + (3 + s, 11),
                                                   c + (7 + 2 * s, 15), c + (9 + s, 9), c + (7, 0)], 5)),
                    ROPE, 1.0, True))
        for k in (-3.5, 3.5):                                # its strands, inside it
            out.append(("dog_mouth", hd([c + (k, 4), c + (k * 1.2 + s, 12)]), None, 1.0, True))
    u = np.linspace(0.0, 1.0, 9)
    spine = np.column_stack([TOY_A + (TOY_B - TOY_A) * u, 1 + 2 * (2 * u - 1) ** 2])
    out.append(("dog_toy", hd(dog._tube(spine, 16.0, 16.0)), ROPE, 1.0, True))
    for i, x in enumerate((39.0, 44.5, 50.0, 55.5, 61.0)):  # the twist: green strands and ink lay lines, slanting
        c = np.array([x, 1.0])
        if i % 2:
            out.append(("dog_toy_stripe", hd([c + (-7, -8), c + (-2.5, -8), c + (7, 8), c + (2.5, 8)]), STRIPE, 1.0,
                        False))
        else:
            out.append(("dog_mouth", hd([c + (-6, -7), c + (6, 7)]), None, 1.0, True))
    for x in (TOY_A, TOY_B):                                 # a knot at each end, its wraps drawn as two thin lines
        out.append(("dog_toy_knot", hd(dog.ellipse(x, 3, 10, 10)), ROPE, 1.0, True))
        for k in (-3.5, 3.5):
            out.append(("dog_mouth", hd([(x + k - 2.5, -5), (x + k + 1, 3), (x + k - 2.5, 11)]), None, 1.0, True))
    return out


def him(t):
    """His shapes. Facing left he is drawn mirrored about the middle of his body; mid-turn his body narrows (s) while
    his head stays a whole profile, already facing the new way one drawing early, at the top of his narrowed neck:
    he looks round over his shoulder and his body follows. Never the front face: narrowed, it read as a thin mask
    (v5's frames 112 and 113, cold reader 25)."""
    if T_CUT <= t < T_IN:
        return []                                            # out of the room, fetching it
    p = pose_at(t)
    s = flip(t)
    shapes = ink.dog_shapes(p)
    if t >= T_IN:                                            # the toy in his mouth: over the muzzle, under the nose,
        i = next(i for i, sh in enumerate(shapes) if sh[0] == "dog_nose")   # lip line, eye and ear
        shapes = shapes[:i] + toy(p) + shapes[i:]
    hd = 1.0 if flip(t + LEAD) >= 0 else -1.0
    if s == 1.0 and hd == 1.0:
        return shapes
    c = CX if t < T_IN else CX3
    pv = dog.pivot(p)[0] + ink.OFF_X
    pv2 = c + (pv - c) * s
    h0 = next(i for i, sh in enumerate(shapes) if sh[0] == "dog_tag") + 1   # the head's parts (and the toy) follow
    return [(n, np.column_stack([c + (q[:, 0] - c) * s if k < h0 else pv2 + (q[:, 0] - pv) * hd, q[:, 1]]), col, d, e)
            for k, (n, q, col, d, e) in enumerate(shapes)]


def shapes(t):
    return NIGHT + him(t)


# ---- the camera: on ones (every frame), while the drawing changes on twos ----
def follow(t):
    """The last shot's pan: his hips, averaged over 0.6 s so the camera eases into his changes of speed, and a lead
    that moves him from the middle (his bed, her head at the right) to left of the middle by the time he reaches the
    steps, so the four steps come whole into the shot then, and stay whole (the camera only moves right after)."""
    hips = float(np.mean([hx2(min(max(t + d, T_IN), T_ON)) for d in np.linspace(-0.3, 0.3, 13)]))
    return hips + key(t, [(TURN3[1], LEAD3[0]), (T_STEP, LEAD3[1], "io"), (T_ON, C3_BED - XD, "io")])


HOLD = np.array([follow(PULL[0]), Y_BED])
ANCHOR = (HOLD * Z3 - np.array(WIDE[:2]) * WIDE[2]) / (Z3 - WIDE[2])   # the one point that stays put as the camera
                                                                       # pulls straight back: nothing slides or tilts


def pulled(t):
    z = key(t, [(PULL[0], Z3), (PULL[1], WIDE[2], "io"), (T_END, WIDE[2] * 1.01)])
    return ANCHOR - (ANCHOR - HOLD) * Z3 / z, z


def cam_x(t):
    if t < T_CUT:                                            # still: all four steps and his turn in the shot; he
        return C1                                            # walks out of it (the left edge where v5's was at the cut)
    if t < T_IN:
        return EMPTY[0]
    if t < PULL[0]:
        return follow(t)
    return pulled(t)[0][0]


def cam_y(t):
    if t < T_CUT:
        return key(t, [(0.0, -236.0), (T_UP, -238.0), (T_S1 + 0.1, -262.0, "io"), (T_BK, -264.0),
                       (TURN[1], -244.0, "io"), (T_CUT, -244.0)])
    if t < T_IN:
        return EMPTY[1]
    if t < PULL[0]:                                          # up with him as he climbs, so his head stays under the words
        return key(t, [(T_STEP - 0.1, Y_WALK), (T_ON, Y_BED, "io")])
    return pulled(t)[0][1]


def zoom(t):
    if t < T_CUT:
        return Z1
    if t < T_IN:
        return EMPTY[2] * (1 + 0.015 * (t - T_CUT) / (T_IN - T_CUT))   # a breath of a push in on the empty room
    if t < PULL[0]:
        return Z3
    return pulled(t)[1]


CAM = Camera(W, H, cam_x, cam_y, zoom, home=(-112.0, -236.0))   # the window where v5 had it


def frame(t):
    if t >= T_END:
        from reel_stubborn_dog import end_card
        return ink.finish(end_card(t - T_END), t)
    k = int(round(on(t, 2) * FPS))                              # a new drawing every second frame, never one from
    td = max(on(t, 2), max([0.0] + [c for c in CUTS if c <= t]))  # before a cut
    im = Image.fromarray(ink.draw(shapes(td), CAM, t, k)).convert("RGBA")
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    caption(over, LINES[0], 470, size=62)                     # the words stay up to the end card (v4 faded them
    caption(over, LINES[1], 552, size=62)                     # at 3 s): his head stays under them in every shot
    return ink.finish(Image.alpha_composite(im, over).convert("RGB"), t)


def footfalls(s, xs, ts, x0, hz=(900, 700), vol=0.045, back=False):
    """A soft tick each time a paw lands, from the walk's own phases; backing (x falling), a paw lands where its
    forward step would have lifted it."""
    last = {}
    for t, x in zip(ts, xs):
        for nm, ph in dog.PHASE.items():
            c = (x - x0) / 66.5 + ph
            n = int(np.floor(c - dog.DUTY if back else c))
            if nm in last and n != last[nm]:
                s.tick(t, hz=hz[0] if "front" in nm else hz[1], vol=vol, decay=0.012)
            last[nm] = n


def sound():
    s = Sound(END)
    s.pad(0.0, END, [174.6, 220.0, 261.6], vol=0.024, attack=0.4, release=1.2)
    s.thump(T_UP + 0.2, hz=95, vol=0.05, decay=0.04)            # up on his feet
    ts = np.arange(T_W1, T_S1, 1 / 240)
    footfalls(s, [hx1(t) for t in ts], ts, X0)       # up two steps, soft on the foam
    s.tick(T_S1 + 0.12, hz=900, vol=0.04, decay=0.012)          # the far front paw set down
    s.tick(T_IDEA + 0.04, hz=1800, vol=0.025, decay=0.006)      # the ears lift: a small click of a thought
    ts = np.arange(T_BK, T_BK2, 1 / 240)
    footfalls(s, [hb(t) for t in ts], ts, X0, vol=0.035, back=True)   # backing down, in the reverse order
    s.tick(T_BK2 + 0.08, hz=800, vol=0.035, decay=0.012)
    ts = np.arange(TURN[1], T_CUT, 1 / 240)
    footfalls(s, [wx(t) for t in ts], ts, X0, hz=(1300, 1200), vol=0.04)   # claws on the floor, going
    ts = np.arange(T_CUT, T_CUT + 0.3, 1 / 240)
    footfalls(s, [wx(t) for t in ts], ts, X0, hz=(1300, 1200), vol=0.02)   # and going, out of the room
    s.hiss(T_LIFT[0], T_LIFT[0] + 0.12, vol=0.02, smooth=8, flutter=30)   # the toy off his bed: a soft rustle
    s.tick(T_LIFT[0] + 0.04, hz=520, vol=0.03, decay=0.02)
    ts = np.arange(TURN3[1], T_ON, 1 / 240)
    footfalls(s, [hx2(t) for t in ts], ts, X0, hz=(1300, 1200), vol=0.04)  # coming back, then the steps
    s.thump(T_ON + 0.38, hz=80, vol=0.12, decay=0.06)           # down on the bed
    s.hiss(T_ON + 0.45, T_ON + 0.95, vol=0.045, smooth=14, flutter=20)   # a long contented sigh
    s.thump(T_ON + 1.15, hz=95, vol=0.07, decay=0.05)           # one thump of his tail on the blanket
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
    stop = pieces.gate("up-again", "his-chew", 3) + pieces.unlisted("up-again", "his-chew", used)
    if stop:
        raise SystemExit("not made: " + "; ".join(stop))
    out = HERE / "his-chew.mp4"
    render(out, END, frame, sound(), [0.3, 1.3, 2.2, 2.8, 3.3, 3.7, T_CUT - 0.1, T_CUT + 0.2, T_IN + 0.05, T_LIFT[1],
                                       TURN3[1] + 0.1, T_STEP + 0.6, T_ON + 0.4, T_END - 0.3, T_END + 0.8])
    problems = check(out, cuts=CUTS)
    print(problems or "check: ok")
    pieces.write_cut("up-again", "his-chew", "brand/reels/up-again/reel_his_chew.py", out, problems)
