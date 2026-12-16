"""Scenes: the drawn Up Again films' best moments as named, reusable scenes.

Each scene is the drawing of one moment of a film that broke out (her-back, bed-days, his-chew), copied here so a film
can be made from a spec without a reel file of its own. A scene is drawn in the look of ink.py with the shared dog
(dog.py), her (person.py), the old dog (a local copy of the dog's parts, below) and motion (anim.py).

    SCENES                       {name: Scene}
    Scene.params                 the scene's default params (merged under a beat's own params; unknown keys refused)
    Scene.draw(t_local, dur, params)
                                 (shapes, camera) for the moment t_local of a beat that lasts dur seconds. The scene's
                                 own action (its natural length, Scene.span) is played across dur, so a beat of any
                                 length holds the whole move.
    frame(shapes, cam, t, over)  one RGB frame (numpy, H by W by 3): ink.draw, the old dog's grey, the optional words
                                 layer `over` (a PIL RGBA image of the frame's size), then ink.finish.

    scenes                       waits-by-bed    his-chew's first shot: the old dog by the bed, up the steps, a thought
                                 owner-lifts     her-back's first two shots: she lifts him on, then straightens, wincing
                                 climbs-steps    bed-days: the 14 year old dog walks to the steps and climbs them
                                 settles-on-bed  bed-days: she turns on the bed, walks to her pillow and sits
                                 toy-bedtime     his-chew's last shot: he fetches his toy and brings it to bed

    python scenes.py --stills    one still per scene in the scratch folder (WB8_SCRATCH, else the temp folder)
    python scenes.py --selftest  every scene drawn at its start, middle and end"""
import os
import sys
import tempfile
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
for _p in (HERE.parent, HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import dog  # noqa: E402
import ink  # noqa: E402
import person  # noqa: E402
from anim import Camera, ease, key, mix, on, rot, two_bone  # noqa: E402
from sketch import spline  # noqa: E402
from studio import FPS, H, W  # noqa: E402

OUT = Path(os.environ.get("WB8_SCRATCH", tempfile.gettempdir())) / "anim" / "scenes"
P = dog.P


# ---- the scene object ----
class Shapes(list):
    """Ink shapes (name, points, fill, depth, edge), back to front; `tint` is the old dog's grey zones and skull when
    the scene has her (frame() lays the grey on after drawing), else None."""
    tint = None


class Scene:
    """One named scene. params holds the defaults; span is the (start, end) seconds of the winner's own action that
    draw() plays across the beat; world(p) builds (and caches) the scene's drawing for params p."""

    def __init__(self, name, params, span, world, cuts=(), doc=""):
        self.name, self.params, self._span, self._world, self.cuts = name, dict(params), span, world, tuple(cuts)
        self.__doc__ = doc

    def span(self, p=None):
        return self._span(self._merge(p)) if callable(self._span) else self._span

    def _merge(self, params):
        extra = sorted(set(params or {}) - set(self.params))
        if extra:
            raise ValueError(f"scene {self.name}: unknown param {extra[0]!r}; its params are {sorted(self.params)}")
        return {**self.params, **(params or {})}

    def draw(self, t_local, dur, params=None):
        p = self._merge(params)
        if dur <= 0:
            raise ValueError(f"scene {self.name}: a beat needs a length above 0 seconds, not {dur}")
        t0, t1 = self.span(p)

        def at(x):                                          # the beat's clock to the scene's own action clock
            return t0 + (t1 - t0) * min(max(float(x) / dur, 0.0), 1.0)
        tw = at(t_local)
        td = max([at(on(t_local, 2))] + [c for c in self.cuts if c <= tw])   # drawings change on twos, never one from
        w = self._world(None)                                                # before a cut; the camera moves on ones
        shapes, (cx, cy, z) = w.at(tw, td, p)
        cx, cy, z = cx + p["pan_x"], cy + p["pan_y"], z * p["zoom_by"]
        cam = Camera(W, H, lambda t: cx, lambda t: cy, lambda t: z, home=w.home)
        return shapes, cam


COMMON = {"pan_x": 0.0, "pan_y": 0.0, "zoom_by": 1.0}
COMMON_DOC = """    pan_x, pan_y  world pixels added to the camera's centre (default 0)
    zoom_by       the camera's zoom times this (default 1)"""


def _make(build):
    """A world builder that builds its drawing once and hands back the same one after."""
    @lru_cache(maxsize=None)
    def world(_):
        return build()
    return world


def tint(im, cam, t, greys, skull):
    """The old dog's fur: each zone (a silver muzzle, pale round her eyes, grey brow marks) blurred by its feather so
    its edge fades into the coat, kept inside her skull's outline, and laid only on coat-coloured pixels (her ink lines,
    eyes, nose, ears and collar keep theirs). Zones later in the list lie over earlier ones."""
    coat_seen = np.array((192, 151, 99), float)
    z = cam.at(t, 1.0)[2]
    zs = [(cam.to_frame(q, t, 1.0), s, f * z, c) for q, s, f, c in greys]
    sk = cam.to_frame(skull, t, 1.0)
    r = max(f for _, _, f, _ in zs)
    allp = np.vstack([sk] + [q for q, *_ in zs])
    x0, y0 = int(max(np.floor(allp[:, 0].min() - 3 * r), 0)), int(max(np.floor(allp[:, 1].min() - 3 * r), 0))
    x1, y1 = int(min(np.ceil(allp[:, 0].max() + 3 * r), W)), int(min(np.ceil(allp[:, 1].max() + 3 * r), H))
    if x1 - x0 < 2 or y1 - y0 < 2:
        return im
    shift = np.zeros((y1 - y0, x1 - x0, 3), np.float32)
    for q, s, f, c in zs:
        a = Image.new("L", (x1 - x0, y1 - y0), 0)
        ImageDraw.Draw(a).polygon([tuple(p) for p in q - (x0, y0)], fill=255)
        a = np.asarray(a.filter(ImageFilter.GaussianBlur(float(f))), np.float32) / 255 * s
        shift = shift * (1 - a[..., None]) + a[..., None] * (c - coat_seen)
    a = Image.new("L", (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(a).polygon([tuple(p) for p in sk - (x0, y0)], fill=255)
    inside = np.asarray(a.filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255
    pix = im[y0:y1, x0:x1].astype(np.float32)
    fur = np.clip(1.6 - np.linalg.norm(pix - coat_seen, axis=2) / 45, 0, 1)
    im[y0:y1, x0:x1] = np.clip(pix + (inside * fur)[..., None] * shift, 0, 255).astype(np.uint8)
    return im


def frame(shapes, cam, t, over=None):
    """One RGB frame (numpy, H by W by 3) of shapes drawn through cam: the drawing changes on twos while the film
    time t numbers the grain; `over` is an optional RGBA layer (the words) laid on before the grain."""
    k = int(round(on(t, 2) * FPS))
    im = np.array(ink.draw(shapes, cam, t, k))
    if getattr(shapes, "tint", None):
        im = tint(im, cam, t, *shapes.tint)
    if over is not None:
        im = Image.alpha_composite(Image.fromarray(im).convert("RGBA"), over).convert("RGB")
    return ink.finish(im, t)


# ======================================================================================================
# his-chew: the old dog who still does bedtime his way (shot A: waits-by-bed; shot C: toy-bedtime)
# ======================================================================================================
def _his_chew():
    BED = -170.0                         # the bed's head end, at the left: headboard and pillow in the first frame
    XS = -150.0                          # his seat on the floor, by her pillow
    X0 = -140.0                          # his hips standing at the foot of the steps
    XSTOP = 36.0                         # his hips two steps up
    XBACK = -120.0                       # his hips when the backing down reaches the floor
    XP = -490.0                          # his place at his own dog bed, left of the headboard
    XD = 278.0                           # his hips on the bed, by her knees
    T_UP, T_W1, T_S1, T_LOOK, T_IDEA, T_BK, T_BK2 = 1.1, 1.4, 2.1, 2.25, 2.65, 2.85, 3.45
    TURN = (3.6, 3.82)                   # his turn on the floor, away from the steps
    T_CUT = 124 / FPS                    # shot A ends as his nose reaches the edge
    T_IN = 133 / FPS                     # shot C starts: the room without him is the cut between
    T_LIFT = (T_IN + 4 / FPS, T_IN + 12 / FPS)   # his head down at his bed, then up with the toy in his mouth
    TURN3 = (146 / FPS, 146 / FPS + 0.22)        # his turn back toward the steps
    T_ON = 222 / FPS                     # on the bed
    T_STEP = T_ON - 1.45                 # his front paws at the first step
    T_END = 270 / FPS                    # shot C ends
    Z1 = Z3 = 1.75                       # zoom of shots A and C: all four steps whole once he is at them
    C1 = -33.0                           # shot A's camera centre: the steps' right end and his turn both in it
    LEAD3 = (84.0, 150.0)                # shot C: the camera this far right of his hips at the start and at the steps
    C3_BED = 235.0                       # and where it settles: the four steps and him on the bed, whole
    Y_WALK, Y_BED = -290.0, -305.0       # shot C's height on the floor, then on the bed
    PULL = (T_ON + 0.8, T_ON + 1.35)     # the straight pull back, once he is down
    WIDE = (135.0, -190.0, 1.3)          # the last view: the whole bed, her asleep and him by her with his toy
    FL = ink.FLOOR_Y
    FLAT = lambda x: FL                  # noqa: E731  the floor alone, for his walk out

    FEET = ink.feet(BED + ink.LEN - 40)
    # her shoulder and arm under the covers, in the covers' colour
    ARM = [("her_arm", dog.smooth([(-178, -271), (-190, -250), (-197, -226), (-150, -218), (-80, -219), (-58, -229),
                                   (-62, -246), (-90, -254), (-138, -260), (-152, -275), (-158, -292), (-170, -304)], 6),
            ink.LUMP, 1.0, True)]
    NIGHT = [sh for sh in ink.bed(sleeper=True, foot=BED, head_left=True)
             if not any(sh[0] == f[0] and np.array_equal(np.asarray(sh[1]), np.asarray(f[1])) for f in FEET)]
    _i = next(i for i, sh in enumerate(NIGHT) if sh[0].startswith("her_"))
    FLOORLINE = [("crease", np.array([(-3000.0, -128.0), (-350.0, -128.0)]), None, 1.0, True)]
    # his own round dog bed on the floor: a back bolster, the cushion, the lower front bolster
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
    UP = -SIT["pitch"] - 36.0            # his head tipped up to the bed
    STAND_HIP = dog.P(X0, FL - dog.STAND)
    STAND_PAWS = dog.standing(STAND_HIP, 0.0, FL)
    STAND = dog.pose(hip=STAND_HIP, pitch=0.0, paws=STAND_PAWS, head=-6.0, lid=0.4, look=dog.P(1.0, -0.3), brow=-0.3,
                     tail=-4.0)

    def walk(x, ground=ink.ground, x0=X0):
        return dog.walk(x, ground, x0, edges=ink.EDGES if ground is ink.ground else ())

    STOP_W = walk(XSTOP)
    STOP_PAWS = dict(STOP_W["paws"], front_far=walk(XSTOP + 12)["paws"]["front_far"])

    def act_a(t):
        """Sitting by her pillow, looking up at the bed: the head lifts to measure it, a slow blink, the tail sweeps."""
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
        """Two steps up he stops and looks up at the bed; then his ears lift (a thought) and his head comes level."""
        if t < T_LOOK:
            a = act_climb(T_S1 - 1e-6)
            u = (t - T_S1) / (T_LOOK - T_S1)
            p = mix(a, stop_pose(t, head=STOP_W["head"], tail=-6.0, lid=0.38, look=dog.P(1.0, -0.4), brow=-0.2), ease(u))
            p["paws"] = dog.steps_between(a["paws"], STOP_PAWS, u)
            return p
        head = key(t, [(T_LOOK, STOP_W["head"]), (T_LOOK + 0.3, -14.0, "io"), (T_IDEA, -12.0),
                       (T_IDEA + 0.08, -20.0, "out"), (T_BK, 6.0, "io")])
        p = stop_pose(t, head=head, tail=-6.0, look=dog.P(1.0, key(t, [(T_LOOK, -0.4), (T_LOOK + 0.2, -1.0)])),
                      lid=key(t, [(T_IDEA, 0.4), (T_IDEA + 0.06, 0.1, "out"), (T_BK, 0.3)]),
                      brow=key(t, [(T_IDEA, -0.4), (T_IDEA + 0.06, 0.4, "out")]))
        p["ear"] = -22.0 * key(t, [(T_IDEA, 0.0), (T_IDEA + 0.06, 1.0, "out"), (T_BK + 0.1, 0.2, "io")])
        p["tail"] = -6.0 + 26 * dog.blink(t, T_IDEA + 0.05)
        return p

    def hb(t):
        return key(t, [(T_BK, XSTOP), (T_BK + 0.1, XSTOP - 6, "in"), (T_BK2, XBACK, "out")])

    def act_back(t):
        """He backs down the way he came, hind paws first, a step at a time, then stands square at the foot."""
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
        """Facing left (flipped): out of the shot across the floor, in his own world a walk to the right."""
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
                    tail=6.0)            # head down at his bed, the toy in his mouth (drawn facing left)

    def hx2(t):
        return key(t, [(TURN3[1], XP), (TURN3[1] + 0.15, XP + 12, "in"), (T_STEP, X0, "lin"), (T_ON - 0.18, XD - 14, "lin"),
                       (T_ON, XD, "out")])

    def act_in(t):
        """At his bed, head down: he lifts his rope toy and turns round, then back across the floor with it in his
        mouth, up all four steps, onto the bed and down by her; a slow blink, one thump of his tail."""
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
        stand = dog.pose(hip=dog.P(XD, on_bed), pitch=0.0, paws=dog.standing((XD, on_bed), 0.0, ink.ground(XD)),
                         tail=-12.0, lid=0.35, look=dog.P(1.0, -0.2))
        a = act_in(T_ON - 1e-6)
        t1 = T_ON + 0.13
        if t < t1:
            p = mix(a, stand, ease((t - T_ON) / 0.13))
            p["paws"] = dog.steps_between(a["paws"], stand["paws"], (t - T_ON) / 0.13)
            return p
        b = dog.pose(**{**dog.lying(XD - 6, ink.ground(XD)), "head": 26.0}, lid=0.5, tail=34.0)
        u = (t - t1) / 0.25
        p = mix(stand, b, ease(u, "back") if u < 1 else 1.0)
        p["paws"] = mix(stand["paws"], b["paws"], ease(min(u, 1), "out"))
        p["squash"] = key(t, [(t1, 1.04), (t1 + 0.25, 0.88, "in"), (t1 + 0.35, 1.03, "out"), (t1 + 0.5, 1.0)]) + breath(t)
        p["head"] = key(t, [(t1 + 0.05, stand["head"]), (t1 + 0.3, 30.0, "back"), (t1 + 0.5, 26.0), (t1 + 0.9, 26.0),
                            (t1 + 1.2, 23.0, "io")])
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
        """1 facing right, -1 facing left; through zero in each turn, the way a cut-out dog turns on paper."""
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

    pose_at = dog.performer(acting, T_END, cuts=[T_IN])
    CX = X0 + ink.OFF_X + dog.L * 0.45   # he turns about the middle of his body
    CX3 = XP + ink.OFF_X + dog.L * 0.45  # and at his bed
    LEAD = 2 / FPS                       # his head turns one drawing before his body

    # ---- his rope toy ----
    ROPE, STRIPE = (238, 226, 198), (88, 136, 98)
    TOY_A, TOY_B = 28.0, 72.0            # its two knots, in head space
    TOY_K = 1.5
    TOY_C0, TOY_C1 = np.array([50.0, 3.0]), np.array([47.0, 5.0])

    def toy(p, at=(ink.OFF_X, 0.0)):
        """A short thick rope toy held across his mouth, bitten in the middle: a knot at each end and a fat frayed tuft
        hanging down from each. It turns with his head (head space: profile facing right, pivot at the top of the neck)."""
        pv, ang = dog.pivot(p), p["pitch"] + p["head"]

        def hd(pts):
            q = (np.asarray(pts, float) - TOY_C0) * TOY_K + TOY_C1
            return rot(pv + q, pv, ang) + at

        out = []
        for x, s in ((TOY_A, -1.0), (TOY_B, 1.0)):          # the tufts first, under the knots
            c = np.array([x, 10.0])
            out.append(("dog_toy_tuft", hd(dog.smooth([c + (-7, 0), c + (-9 + s, 9), c + (-7 + 2 * s, 15),
                                                       c + (-3 + s, 11), c + (2 * s, 16), c + (3 + s, 11),
                                                       c + (7 + 2 * s, 15), c + (9 + s, 9), c + (7, 0)], 5)),
                        ROPE, 1.0, True))
            for k in (-3.5, 3.5):                            # its strands, inside it
                out.append(("dog_mouth", hd([c + (k, 4), c + (k * 1.2 + s, 12)]), None, 1.0, True))
        u = np.linspace(0.0, 1.0, 9)
        spine = np.column_stack([TOY_A + (TOY_B - TOY_A) * u, 1 + 2 * (2 * u - 1) ** 2])
        out.append(("dog_toy", hd(dog._tube(spine, 16.0, 16.0)), ROPE, 1.0, True))
        for i, x in enumerate((39.0, 44.5, 50.0, 55.5, 61.0)):   # the twist: green strands and ink lay lines
            c = np.array([x, 1.0])
            if i % 2:
                out.append(("dog_toy_stripe", hd([c + (-7, -8), c + (-2.5, -8), c + (7, 8), c + (2.5, 8)]), STRIPE, 1.0,
                            False))
            else:
                out.append(("dog_mouth", hd([c + (-6, -7), c + (6, 7)]), None, 1.0, True))
        for x in (TOY_A, TOY_B):                             # a knot at each end, its wraps as two thin lines
            out.append(("dog_toy_knot", hd(dog.ellipse(x, 3, 10, 10)), ROPE, 1.0, True))
            for k in (-3.5, 3.5):
                out.append(("dog_mouth", hd([(x + k - 2.5, -5), (x + k + 1, 3), (x + k - 2.5, 11)]), None, 1.0, True))
        return out

    def him(t, with_toy=True):
        """His shapes. Facing left he is drawn mirrored about the middle of his body; mid-turn his body narrows (s)
        while his head stays a whole profile, already facing the new way one drawing early: he looks round over his
        shoulder and his body follows."""
        if T_CUT <= t < T_IN:
            return []                                        # out of the room, fetching it
        p = pose_at(t)
        s = flip(t)
        shapes = ink.dog_shapes(p)
        if t >= T_IN and with_toy:                           # the toy: over the muzzle, under the nose, lip line,
            i = next(i for i, sh in enumerate(shapes) if sh[0] == "dog_nose")   # eye and ear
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

    # ---- the camera ----
    def follow(t):
        """Shot C's pan: his hips averaged over 0.6 s, and a lead that moves him from the middle to left of it by the
        time he reaches the steps, so the four steps come whole into the shot then and stay whole."""
        hips = float(np.mean([hx2(min(max(t + d, T_IN), T_ON)) for d in np.linspace(-0.3, 0.3, 13)]))
        return hips + key(t, [(TURN3[1], LEAD3[0]), (T_STEP, LEAD3[1], "io"), (T_ON, C3_BED - XD, "io")])

    HOLD = np.array([follow(PULL[0]), Y_BED])
    ANCHOR = (HOLD * Z3 - np.array(WIDE[:2]) * WIDE[2]) / (Z3 - WIDE[2])   # stays put as the camera pulls straight back

    def pulled(t):
        z = key(t, [(PULL[0], Z3), (PULL[1], WIDE[2], "io"), (T_END, WIDE[2] * 1.01)])
        return ANCHOR - (ANCHOR - HOLD) * Z3 / z, z

    def cam_a(t):
        y = key(t, [(0.0, -236.0), (T_UP, -238.0), (T_S1 + 0.1, -262.0, "io"), (T_BK, -264.0), (TURN[1], -244.0, "io"),
                    (T_CUT, -244.0)])
        return C1, y, Z1

    def cam_c(t):
        if t < PULL[0]:
            y = key(t, [(T_STEP - 0.1, Y_WALK), (T_ON, Y_BED, "io")])   # up with him as he climbs
            return follow(t), y, Z3
        (x, y), z = pulled(t)
        return x, y, z

    def shot_a(tw, td, p):
        return Shapes(NIGHT + him(min(td, T_CUT - 1e-3))), cam_a(min(tw, T_CUT))

    def shot_c(tw, td, p):
        return Shapes(NIGHT + him(min(max(td, T_IN), T_END - 1e-3), p["toy"])), cam_c(min(max(tw, T_IN), T_END))

    return SimpleNamespace(T_CUT=T_CUT, T_IN=T_IN, T_END=T_END, shot_a=shot_a, shot_c=shot_c, home=(-112.0, -236.0))


_his_chew_world = _make(_his_chew)


def _waits_world(_):
    w = _his_chew_world(None)
    return SimpleNamespace(at=lambda tw, td, p: w.shot_a(tw, td, p), home=w.home)


def _toy_world(_):
    w = _his_chew_world(None)
    return SimpleNamespace(at=lambda tw, td, p: w.shot_c(tw, td, p), home=w.home)


# ======================================================================================================
# her-back: the owner whose nightly lifting is wearing her out (shots A and B: owner-lifts)
# ======================================================================================================
def _her_back():
    FOOT = 30.0
    XS, XB = 150.0, 220.0                # he sits on the floor; where she sets him on the bed
    T_B, T_C = 2.3, 4.6                  # the cut to the wide shot; the end of the scene
    FL = ink.FLOOR_Y
    MAT = ink.TOP + 1.5 * ink.D[1]       # the mattress top, under him once he is on the bed
    HER_FLOOR = 30.0                     # she stands a little nearer us than he sits
    HER_X = 500.0                        # where she stands, beside him
    NIGHT1 = ink.backdrop() + ink.bed(foot=FOOT)

    def breath(t):
        return 0.012 * np.sin(2 * np.pi * t / 1.9)

    # ---- A: on the floor; her arms come and lift him ----
    SIT = dog.sitting(XS, FL)
    UP = -SIT["pitch"] - 34.0
    LIFT_AT = 1.25

    def lift(t):
        return key(t, [(LIFT_AT, 0.0), (2.15, 96.0, "io")])

    def act_a(t):
        """Sitting, looking up at the bed; when her hands come he lets his head drop a little."""
        p = dog.pose(**{**SIT, "head": UP + key(t, [(0.0, 2.0), (1.0, -2.0), (1.4, 8.0, "io")])},
                     lid=key(t, [(0.0, 0.38), (1.1, 0.38), (1.4, 0.6)]) + 0.6 * dog.blink(t, 0.45), look=dog.P(0.7, -0.6),
                     brow=-0.5, squash=1 + breath(t), tail=50.0)
        up = lift(t)
        p["hip"] = p["hip"] + (0, -up)
        hang = min(up, 22.0)                                 # off the floor his legs hang a little below him
        p["paws"] = {k: v + (0, -up + hang * (1.0 if "front" in k else 0.6)) for k, v in p["paws"].items()}
        return p

    def arms_a(t, side):
        """Her arms, from just outside the frame on the right where she crouches beside him: in under his chest and
        his rump, then up with him."""
        up = lift(t)
        d = act_a(t)
        chest = dog.chest_of(d["hip"], d["pitch"]) + (ink.OFF_X, 0)
        rump = d["hip"] + (ink.OFF_X, 0)
        sh = {"near": dog.P(405, -176), "far": dog.P(420, -192)}[side] + (0, -up * 0.9)
        goal = {"near": chest + (18, 30), "far": rump + (16, -6)}[side]   # the far hand behind him, hidden by his body
        rest = sh + (60, 40)                                 # out of the frame until she reaches in
        w = mix(rest, goal, key(t, [(0.3, 0.0), (0.95, 1.0, "out")]))
        e = two_bone(sh, w, person.UPPER, person.FORE, -1.0)
        return ink.arm([sh, e, w], width=40, wrist=28, thumb=1 if side == "near" else -1, sleeve=0.5)

    # ---- B: wide; she straightens up with a hand on her lower back ----
    LYING_B = dog.lying(XB, MAT)

    def her_b(t):
        stand = person.standing(HER_X, HER_FLOOR, -1)
        u = ease((t - 2.6) / 1.1)                                 # slowly up from the bend
        lean = key(t, [(T_B, 58.0), (2.6, 58.0), (3.7, 4.0, "io"), (3.95, -5.0, "out"), (4.5, -1.0, "io")])
        hip = stand["hip"] + (16 * (1 - u), 30 * (1 - u))
        p = person.pose(hip=hip, lean=lean, facing=-1,
                        feet={"far": dog.P(HER_X + 14, HER_FLOOR), "near": dog.P(HER_X - 22, HER_FLOOR)},
                        hands=stand["hands"], head=key(t, [(3.6, 6.0), (3.95, -8.0), (4.5, 0.0)]))
        on_him = {"near": dog.P(XB + 100, MAT - 40), "far": dog.P(XB + 30, MAT - 44)}
        off = key(t, [(T_B, 0.0), (2.6, 1.0, "out")])
        bent = {k: v + (0, -36 * off) for k, v in on_him.items()}
        hang = {k: p["hip"] + (stand["hands"][k] - stand["hip"]) for k in ("near", "far")}
        back = person.at(p, -58, -34)                             # the small of her back
        h = {"near": mix(bent["near"], hang["near"], ease((t - 2.6) / 1.0)),
             "far": mix(bent["far"], hang["far"], ease((t - 2.6) / 0.6))}
        h["far"] = mix(h["far"], back, ease((t - 3.05) / 0.45))
        p["hands"] = h
        p["wince"] = 1.0 if 3.45 < t < 4.25 else 0.0
        p["awake"] = 1.0
        back_to_him = ease((t - 4.25) / 0.3)   # bent, her eyes on him; up, her head back with the ache; then a look at him
        p["turn"] = key(t, [(T_B, 0.8), (2.6, 0.8), (3.7, 0.55, "io")]) + 0.3 * back_to_him
        p["nod"] = key(t, [(T_B, 25.0), (2.6, 25.0), (3.7, -6.0, "io")]) + 16.0 * back_to_him
        p["look"] = (0.7 - 0.7 * ease((t - 2.6) / 0.8) + 0.9 * back_to_him,
                     0.8 - 0.8 * ease((t - 2.6) / 0.8) + 0.3 * back_to_him)
        p["smile"] = 0.3 * back_to_him
        return p

    def act_b(t):
        """On the bed where she set him, watching her; one slow thump of his tail."""
        return dog.pose(**{**LYING_B, "head": 14.0}, lid=0.42, look=dog.P(1.0, -0.5),
                        brow=key(t, [(T_B, 0.0), (3.6, -0.8)]), squash=1 + breath(t), tail=30.0 - 26 * dog.blink(t, 2.55))

    def acting(t):
        return act_a(t) if t < T_B else act_b(min(t, T_C))

    pose_at = dog.performer(acting, T_C, cuts=[T_B])

    def shapes(t):
        if t < T_B:
            return NIGHT1 + arms_a(t, "far") + ink.dog_shapes(pose_at(t)) + arms_a(t, "near")
        return NIGHT1 + ink.dog_shapes(pose_at(t)) + person.parts(her_b(t))

    def cam(t):
        if t < T_B:
            return (key(t, [(0.0, 200.0), (T_B, 204.0, "io")]),
                    key(t, [(0.0, -180.0), (LIFT_AT, -184.0), (T_B, -226.0, "io")]),    # up with him
                    key(t, [(0.0, 3.4), (T_B, 3.5, "io")]))
        return 330.0 + 4 * (t - T_B), -330.0, 1.95 + 0.06 * (t - T_B) / (T_C - T_B)

    def at(tw, td, p):
        tw, td = min(tw, T_C - 1e-3), min(td, T_C - 1e-3)
        return Shapes(shapes(td)), cam(tw)

    return SimpleNamespace(T_B=T_B, T_C=T_C, at=at, home=(200.0, -180.0))


_her_back_world = _make(_her_back)


def _lifts_world(_):
    return _her_back_world(None)


# ======================================================================================================
# bed-days: the 14 year old dog everyone says is done with the bed (climbs-steps, settles-on-bed)
# ======================================================================================================
def _bed_days():
    S_DOG = 0.65                         # she is drawn at 0.65 of the rig's size (her units: the rig's)
    FL = ink.FLOOR_Y
    S = ink.S
    TOP = -4 * ink.R                     # the mattress top at 18 in, level with the top step
    MB = -80.0                           # the mattress's bottom on its frame
    DB = 0.4 * ink.DB                    # the bed's depth drawn shallow: a side view, its top a flat band
    D = ink.D
    MAT = TOP + D[1] + DB[1] * 0.2       # where her paws stand on the mattress, on the navy top
    EDGES = [e / S_DOG for e in ink.EDGES]   # the steps' lips, in her units
    STRIDE = ink.T / S_DOG               # one tread a stride
    STRIDE_BED = 0.9 * STRIDE

    # ---- the times, on the scene's clock (the winning film's, so her tail's sway keeps its phase) ----
    T_GO = 3.55                          # she walks to the steps, slow and stiff
    SET_IN = T_GO + 0.5, T_GO + 0.62     # at the bottom she sets her feet, all four on the boards
    T_CL = SET_IN[1]                     # and climbs: each tread her front paws up, a pause, her hind paws
    LV = 0.37                            # one tread
    T_ON = T_CL + 4 * LV                 # her front paws on the top step
    T_UPH = T_ON + 0.34                  # her hind paws up on the top step
    T_LOOK = T_UPH + 0.02                # she looks back along the bed at her pillow
    T_T0, T_T1 = T_UPH + 0.08, T_UPH + 0.36   # she turns round (her hind paws come up onto the mattress)
    T_FLIP = (T_T0 + T_T1) / 2
    T_W0 = T_T1 + 0.03                   # she walks back along the bed
    T_SIT = 7.25                         # and sits by her pillow
    SIT_IN = 0.25
    T_END = 9.0

    def g_world(x):
        """The surface under x (world), as she walks it: floor, the four treads, the mattress past the top step."""
        if x >= ink.N * ink.T:
            return MAT
        return -ink.R * min(max(np.floor(x / ink.T) + 1, 0), ink.N) + FL

    def g_her(u):
        return FL + (g_world(u * S_DOG) - FL) / S_DOG

    def to_world(q):
        return np.column_stack([q[:, 0] * S_DOG + ink.OFF_X, FL + (q[:, 1] - FL) * S_DOG])

    def wx(u):
        return u * S_DOG + ink.OFF_X

    def hv(y):
        return FL + (y - FL) / S_DOG

    # ---- her, 14: the rig's skeleton drawn older (a local copy of dog.parts and dog.head) ----
    HEAD_K = 0.84                        # her head against her body
    EYE_K = 0.92                         # her eye a little smaller still, under its heavy lid
    BODY9 = [(-46, -4), (-38, -24), (-4, -32), (42, -24), (90, -34), (124, -18), (134, 10), (116, 38), (74, 44),
             (32, 38), (-6, 32), (-32, 14)]   # longer and deeper than the rig's, a dip behind the shoulders
    MUZZLE_GREY = np.array((196, 196, 198), float)
    EYE_GREY = np.array((206, 205, 203), float)
    BROW_GREY = np.array((120, 122, 128), float)
    BROW9 = (236, 236, 234)

    def pivot9(p):
        """The top of her neck, lower and further forward than the rig's: an old dog carries her head low."""
        return dog._body(p)((dog.L + 26, -50 - p["neck"]))[0]

    def _hd(pv, angle):
        return lambda *pts: rot([pv + P(x, y) * HEAD_K for x, y in pts], pv, angle)

    def head9(pv, angle, p):
        """dog.head (side face) at HEAD_K, without the hard grey muzzle patch: her grey is a tint (grey_zones)."""
        Hd = _hd(pv, angle)
        lid, brow, ear, look, mouth = p["lid"], p["brow"], p["ear"], p["look"], p["mouth"]
        out = [("ear_far", dog.smooth(Hd((-6, -58), (12, -66), (18, -52), (2, -50)), 4), dog.EAR)]
        jowl = 6 if mouth == "puff" else 0
        out.append(("skull", dog.smooth(Hd((-30, -20), (-28, -50), (0, -68), (32, -60), (48, -44), (76, -35), (88, -22),
                                           (84, -6), (68, 2 + jowl), (42, 6 + jowl), (10, 6), (-18, 4))), dog.COAT))
        out.append(("nose", dog.smooth(Hd((78, -38), (92, -33), (92, -21), (80, -19)), 5), dog.INK))
        lip = ((84, -10), (68, -3), (52, -5)) + (((45, -13),) if mouth == "smile" else ())
        out.append(("mouth", spline(Hd(*lip), per=6), None))
        c = Hd((26, -40))[0]
        out += [(n, c + (q - c) * HEAD_K * EYE_K, col) for n, q, col in dog._eye(c, lid, look, brow, angle)]
        root = Hd((-16, -56))[0]
        e = dog.smooth([root + P(x, y) * HEAD_K for x, y in ((-6, -4), (10, -4), (15, 24), (11, 52), (0, 60), (-11, 45),
                                                              (-13, 14))])
        out.append(("ear", rot(e, root, ear), dog.EAR))
        return dog._turning(out, pv, angle, p)

    def grey_zones(p, wide=False):
        """Where her grey fur is, in her units, as (polygon, strength, feather, colour): over her muzzle, round her eye
        and on her brow (bigger in the wide shot, where her head is small); tint() softens each edge by its feather."""
        pv, angle = pivot9(p), p["pitch"] + p["head"]
        Hd = _hd(pv, angle)
        f = 4.5 * HEAD_K
        if wide:
            f = 3.0 * HEAD_K
            muzzle = dog.smooth(Hd((36, -50), (62, -48), (86, -40), (98, -24), (94, -2), (70, 10), (40, 14), (14, 10),
                                   (6, -10), (16, -34)), 6)
            eye = dog.smooth(Hd((2, -38), (8, -58), (30, -64), (50, -54), (50, -34), (32, -24), (10, -26)), 6)
            brow = dog.smooth(Hd((0, -56), (6, -80), (40, -88), (62, -66), (44, -54), (18, -48)), 6)
        else:
            muzzle = dog.smooth(Hd((44, -46), (64, -44), (84, -38), (96, -24), (92, -4), (70, 6), (44, 10), (24, 6),
                                   (20, -12), (30, -32)), 6)
            eye = dog.smooth(Hd((10, -40), (16, -52), (30, -56), (42, -50), (42, -36), (32, -28), (18, -30)), 6)
            brow = dog.smooth(Hd((6, -54), (12, -74), (40, -80), (56, -64), (42, -55), (20, -50)), 6)
        zones = [(eye, 0.85 if wide else 0.8, f, EYE_GREY), (brow, 1.0, f, BROW_GREY), (muzzle, 1.0, f, MUZZLE_GREY)]
        hs = p.get("turn", 1.0)
        if hs != 1.0:                                       # narrowed with the head as it swaps (dog._turning)
            k = np.array([hs, 1 / np.sqrt(hs)])
            zones = [(rot(pv + (rot(q, pv, -angle) - pv) * k, pv, angle), s, w, c) for q, s, w, c in zones]
        return zones

    def old_parts(p):
        """dog.parts for a 14 year old, in drawing order, her units: the same skeleton (hips, chest at dog.L, the legs
        where dog.walk puts her paws), drawn longer and lower, a dip in her back, her tail low, a smaller head."""
        B = dog._body(p)
        out, later = [], []
        base = B((-38, -16))[0]                             # her tail hangs from low on her rump; `tail` lifts it
        spine = rot([base, base + P(-16, 5), base + P(-30, 14), base + P(-40, 27)], base, p["tail"])
        out.append(("tail", dog._tube(spine, 12, 4), dog.COAT))
        tops = {"hind": B((0, dog.TOP))[0], "front": B((dog.L, dog.TOP))[0]}
        for side, shade in (("far", dog.COAT_FAR), ("near", dog.COAT)):
            for end, bones, wt, wb, bend in (("hind", dog.HIND, 30, 15, -1.0), ("front", dog.FRONT, 24, 15, 1.0)):
                nm = f"{end}_{side}"
                leg, foot = dog._leg(tops[end] + (P(-5, -3) if side == "far" else P(0, 0)), p["paws"][nm], bones, bend,
                                     wt, wb)
                out.append((nm, leg, shade))
                (later if nm == "hind_near" and p["sit"] > 0.5 else out).append((nm + "_paw", foot, shade))
        pv = pivot9(p)
        nb0, nb1 = B((dog.L - 16, -24))[0], B((dog.L + 26, 6))[0]
        out.append(("neck", dog.smooth([nb0, pv + P(-20, -2), pv + P(12, -4), nb1], 6), dog.COAT))
        out.append(("body", dog.smooth(B(*BODY9)), dog.COAT))
        if p["sit"] > 0:
            r = 36 * p["sit"]
            out.append(("haunch", dog.ellipse(*B((4, 6))[0], r * 1.12, r, deg=p["pitch"] * 0.5), dog.COAT))
        out += later
        u = pv - (nb0 + nb1) / 2
        u /= np.linalg.norm(u) + 1e-9
        n = P(-u[1], u[0])
        c = (nb0 + nb1) / 2 + (pv - (nb0 + nb1) / 2) * 0.4
        out.append(("collar", dog.smooth([c - n * 22 - u * 5, c + n * 22 - u * 5, c + n * 22 + u * 5, c - n * 22 + u * 5],
                                         4), dog.COLLAR))
        out.append(("tag", dog.ellipse(*(c + n * 16 - u * 11), 5.0, 6.0, n=14), dog.TAG))
        out += head9(pv, p["pitch"] + p["head"], p)
        return out

    HEAD = {"dog_" + n for n in ("ear", "ear_far", "skull", "nose", "mouth", "eye", "glint", "lid", "brow")}

    def draw_pose(p, wide=False):
        """Her shapes in her units, facing right, and her grey zones: the brows bigger and grey-white, old-man brows."""
        out = []
        for nm, q, col in old_parts(p):
            if nm == "brow":
                m = q.mean(axis=0)
                q, col = m + (q - m) * (1.8 if wide else 1.35), BROW9
            out.append(("dog_" + nm, q, col, 1.0, col is not None and nm not in dog.NOLINE
                        and not (nm == "haunch" and p["sit"] < 0.7)))
        return out, grey_zones(p, wide)

    def span_x(shapes):
        a = np.vstack([q for _, q, *_ in shapes])
        return a[:, 0].min(), a[:, 0].max()

    BODY_LEN = float(np.ptp(span_x(draw_pose(dog.pose(hip=(0.0, 0.0)))[0]))) * S_DOG   # her length, nose to tail
    END_GAP = 0.5 * BODY_LEN             # at the end her nearest point is this short of the top step

    # ---- the turn and the bed's top: her hips at each stage (her units) ----
    XA = EDGES[2] + 0.7 * (EDGES[3] - EDGES[2])    # her front paws reach the top step, her hind paws on the third
    XH = EDGES[3] + 0.17 * (EDGES[4] - EDGES[3])   # her hind paws come up onto the top step: she turns round here
    PIVOT = XH
    ON_Y = g_her(XH)                     # the top step's tread, her units
    MAT_Y = hv(MAT)                      # the navy top, her units
    END_HEAD = 4.0                       # her head on the bed at the end, before the chin comes up

    def sit_end(xe):
        return dog.pose(**dict(dog.sitting(xe, MAT_Y), head=dog.sitting(xe, MAT_Y)["head"] + END_HEAD - 16.0), lid=0.95)

    def _end_seat():
        """Her hips at the end, in the turned frame: as near the steps as leaves her END_GAP short of the top step."""
        for xe in np.arange(PIVOT, 2 * PIVOT + 400, 2.0):
            lo, hi = span_x(draw_pose(sit_end(xe))[0])
            right = wx(2 * PIVOT - lo)                      # mirrored: her rear is at the right
            if right <= ink.N * ink.T - ink.T - END_GAP:
                return xe
        raise SystemExit("no room on the bed for her end seat")

    XE = _end_seat()
    _lo, _hi = span_x(draw_pose(sit_end(XE))[0])
    END_NOSE = wx(2 * PIVOT - _hi)       # her nose's world x at the end

    # ---- the room: a wood floor, the bed side on: its head end at the left, the steps against its side ----
    FLOORWOOD = (214, 192, 160)          # pale boards
    FRAMEWOOD = (98, 76, 62)             # the bed's frame, legs and headboard, dark wood
    SHADE = (176, 154, 126)              # the floor in the bed's shadow
    PL = 100.0                           # the pillow's length along the bed
    PILLOW_R = END_NOSE - 8 - D[0]       # its near end, in the bed's own x: by her nose at the end
    HB = PILLOW_R - PL - 4               # the headboard: the pillow lies against it
    FE_W = ink.N * ink.T + 34.0          # the foot end (world): past the steps, its leg and frame in view
    FE = FE_W - D[0]
    WALL_Y = -70.0
    COLOURED = {"floorwood", "frame", "leg", "headboard", "headboard_edge", "shade"}   # drawn in colour: renamed "under"
    rect, quad = ink.rect, ink.quad

    def floor():
        """The boards: a pale wood floor up to the wall, their long seams across it, wider apart nearer us, and the
        joints between their ends."""
        out = [("floorwood", rect(-3000, WALL_Y, 4000, 3000), FLOORWOOD, 1.0, False)]
        ys = [-6 + 15 * k ** 1.3 for k in range(1, 12)]
        for y in ys:
            out.append(("seam", np.array([[-3000, y], [3000, y]]), None, 1.0, True))
        for i, (a, b) in enumerate(zip([-22.0] + ys, ys)):
            for x in np.arange(-3000 + 173 * (i % 3), 3000, 520):
                out.append(("seam", np.array([[x, a + 1], [x, b - 1]]), None, 1.0, True))
        return out

    def bed():
        """The bed side on, its top at 18 in, level with the top step: the tall headboard at the head end (the left),
        the pillow lying against it; the navy blanket over the flat top, its edge turned over the near side; the white
        mattress on a dark wood rail; a leg at each end, the foot end's in view past the steps."""
        out = [("shade", quad((HB, 0), (FE, 0), DB) + D, SHADE, 1.0, False)]
        for x in (HB + 8, FE - 26):                                                      # the far legs
            out.append(("leg", rect(x, -26, x + 20, 0) + D + DB, FRAMEWOOD, 1.0, True))
        out += [("top", quad((HB, TOP), (FE, TOP), DB) + D, ink.SHEET, 1.0, True),
                ("mattress", rect(HB, TOP, FE, MB) + D, ink.MATT, 1.0, True),
                ("frame", rect(HB, MB, FE, -24) + D, FRAMEWOOD, 1.0, True)]
        for x in (HB + 8, FE - 26):                                                      # the near legs
            out.append(("leg", rect(x, -26, x + 22, 0) + D, FRAMEWOOD, 1.0, True))
        x0, x1 = PILLOW_R - PL * 0.45, FE      # the blanket, under the pillow's near half so the pillow lies on it
        out.append(("blanket_top", np.array([(x0 + DB[0], TOP + DB[1]), (x1 + DB[0], TOP + DB[1]), (x1, TOP),
                                             (x0, TOP)]) + D, ink.TOP_B, 1.0, True))
        hem = [(x, TOP + 15 + 2 * np.sin(x / 29.0)) for x in np.linspace(x1, x0, 60)]
        out.append(("blanket", np.array([(x0 - 3, TOP - 1), (x1, TOP - 1), (x1, TOP + 15)] + hem) + D, ink.BLANKET, 1.0,
                    True))
        e, k = HB, PL / 100.0
        out.append(("pillow", dog.smooth([(e + 96 * k, TOP) + DB * 0.12, (e + 10, TOP) + DB * 0.12,
                                          (e + 4, TOP - 18) + DB * 0.4, (e + 16, TOP - 34) + DB * 0.8,
                                          (e + 86 * k, TOP - 34) + DB * 0.8, (e + 104 * k, TOP - 16) + DB * 0.4], 6) + D,
                    ink.PILLOW, 1.0, True))
        out.append(("headboard", quad((HB - 14, TOP - 150), (HB - 14, -24), DB) + D, FRAMEWOOD, 1.0, True))
        out.append(("headboard_edge", rect(HB - 16, TOP - 150, HB, -24) + D, FRAMEWOOD, 1.0, True))
        return out

    ROOM = floor() + bed()
    STEPS = [s for s in ink.steps() if s[0] != "tag"]      # no brown tag: on the side it read as a door

    # ---- her acting, in her units (the rig's), on her own ground ----
    def breath(t):
        return 0.01 * np.sin(2 * np.pi * t / 2.2)

    XB = -150.0 - 58.0                   # where she stands at the start of the walk
    BACK_HIP = P(XB, FL - dog.STAND)
    BACK_PAWS = dog.standing(BACK_HIP, 0.0, FL)

    TR = EDGES[1] - EDGES[0]             # one tread, her units

    def stance(h):
        """Her paws with her hips at h, each on the tread (or the boards) under it."""
        xs = {"hind_far": h - 6, "hind_near": h + 4, "front_far": h + 97, "front_near": h + 107}
        return {k: P(x, g_her(x)) for k, x in xs.items()}

    LEVELS = [XA - (3 - j) * TR for j in range(-1, 4)]   # her hips: all four paws on the boards at the foot of the
    LEVELS[0] -= 16.0                                     # steps, then front paws on tread j + 1, hind paws on tread j
    HOLD = LEVELS[0]
    FLOOR_STRIDE = 0.7 * STRIDE          # her stride on the boards to the steps: short, old

    def hx(t):
        """Her hips on the boards: a slow start, the walk to the foot of the steps, a beat there."""
        return key(t, [(T_GO, XB), (T_GO + 0.12, XB + 4, "in"), (SET_IN[0] - 0.1, HOLD - 3, "lin"), (SET_IN[0], HOLD, "out")])

    def floor_walk(t):
        """Slow and stiff to the steps: short strides, low paws, and a hitch (her rear dips) each time her near hind
        paw lands."""
        x = hx(t)
        w = dog.walk(x, lambda u: FL, XB, stride=FLOOR_STRIDE, lift=3.0)
        c = (x - XB) / FLOOR_STRIDE + dog.PHASE["hind_near"]
        u = c % 1.0
        dip = 6.0 * np.sin(np.pi * u / 0.24) if c >= 1.0 and u < 0.24 else 0.0
        return dict(w, hip=w["hip"] + P(0.0, dip), pitch=w["pitch"] - 0.5 * dip, head=10.0)

    def up_step(a, b, w, lift=7.0):
        """One paw from a to b (w 0 to 1): up clear of the lip first, then forward, as dog.walk lifts a paw up a step."""
        up = 0.3 if b[1] < a[1] - 1 else 0.0
        wx_, wy_ = ease((w - up) / (1 - up)), ease(min(w / (1 - up * 1.6), 1.0), "out")
        return P(a[0] + (b[0] - a[0]) * wx_, a[1] + (b[1] - a[1]) * wy_ - lift * np.sin(np.pi * w))

    ORDER = (("front_near", 0.0, 0.18), ("front_far", 0.1, 0.28), ("hind_near", 0.54, 0.78), ("hind_far", 0.74, 1.0))

    def settle(x, paws):
        """Hips, tilt and paws for her standing on these paws (as dog.walk sets a body over its paws)."""
        sup = {k: v[1] for k, v in paws.items()}

        def height(a, b):
            return 0.65 * max(sup[a], sup[b]) + 0.35 * min(sup[a], sup[b]) - dog.STAND
        hip_y, chest_y = height("hind_far", "hind_near"), height("front_far", "front_near")
        for _ in range(4):
            pitch = float(np.degrees(np.arcsin(np.clip((chest_y - hip_y) / dog.L, -0.45, 0.45))))
            over = dog._overreach(dict(hip=P(x, hip_y), pitch=pitch, squash=1.0), paws)
            hip_y, chest_y = hip_y + max(over["hind"], 0.0), chest_y + max(over["front"], 0.0)
        pitch = float(np.degrees(np.arcsin(np.clip((chest_y - hip_y) / dog.L, -0.45, 0.45))))
        return dict(hip=P(x, hip_y), pitch=pitch, paws=paws)

    def climb(t):
        """Up the steps an old dog's way: on each tread her front paws go up first, one then the other, her hips a
        little forward and her rear low; a pause, front paws up and hind paws below, her head on the tread ahead; then
        her hind paws follow, one then the other, and her hips come up over them. No hop."""
        j = int(min(max((t - T_CL) // LV, 0), 3))
        u = float(np.clip((t - T_CL - j * LV) / LV, 0, 1))
        a, b = stance(LEVELS[j]), stance(LEVELS[j + 1])
        paws, sup = {}, {}
        rise = ease(np.clip((u - 0.54) / 0.46, 0, 1), "io")          # her hips come up through both hind steps
        for nm, w0, w1 in ORDER:
            w = float(np.clip((u - w0) / (w1 - w0), 0, 1))
            paws[nm] = up_step(a[nm], b[nm], w)
            wy_ = rise if nm.startswith("hind") else w
            sup[nm] = P(paws[nm][0], a[nm][1] + (b[nm][1] - a[nm][1]) * wy_)
        # hips forward a little with the front paws, then no further ahead than her hind paws carry them
        h = key(u, [(0.0, LEVELS[j]), (0.26, LEVELS[j + 1] - 0.7 * TR, "out")])
        h = max(h, 0.5 * (paws["hind_far"][0] + paws["hind_near"][0]) + 1.0)
        return dict(settle(h, sup), paws=paws, pause=float(np.sin(np.pi * np.clip((u - 0.24) / 0.34, 0, 1))))

    SMOOTH = ((-2, 1.0), (-1, 2.0), (0, 3.0), (1, 2.0), (2, 1.0))   # her tilt: frames either side and their weights
    LAG = ((-4, 1.0), (-3, 2.0), (-2, 3.0), (-1, 4.0), (0, 5.0))    # her hip height: this frame and the four before

    def careful(t):
        """climb() with her tilt smoothed over five frames and her hips' height over this frame and the four before,
        then set down wherever a leg would not reach; her paws as they are. Her head is up a little at each pause, her
        eyes on the next tread."""
        def at(k):
            return climb(float(np.clip(t + k / FPS, T_CL, T_ON - 1e-6)))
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

    def act_d(t):
        """To the steps across the boards, head low and steady, tail low; her feet set at the bottom; and up them."""
        if t < SET_IN[0]:
            w = floor_walk(t)
        elif t < T_CL:
            w = dict(settle(HOLD, stance(HOLD)), head=10.0)
        else:
            w = careful(t)
        p = dog.pose(**w, tail=-6 + 2 * np.sin(2 * np.pi * 1.1 * t), lid=0.5, look=P(1.0, 0.2), brow=-0.2,
                     squash=1 + breath(t))
        head0 = 8.0                                         # her head as she stands up from the sit before the walk
        into = ease((t - T_GO) / 0.2)
        p["paws"] = {k: BACK_PAWS[k] + (p["paws"][k] - BACK_PAWS[k]) * into for k in p["paws"]}
        if SET_IN[0] <= t < SET_IN[1]:
            p["paws"] = dog.steps_between(floor_walk(SET_IN[0] - 1e-4)["paws"], stance(HOLD),
                                          (t - SET_IN[0]) / (SET_IN[1] - SET_IN[0]), lift=5.0)
        p["head"] = head0 + (p["head"] - head0) * ease((t - T_GO) / 0.3)
        if t >= SET_IN[0]:
            p["head"] = 10.0 + (p["head"] - 10.0) * ease((t - SET_IN[0]) / 0.3)
        return p

    FACE = dict(tail=-4.0, lid=0.35, look=P(0.6, 0.3), brow=-0.1)

    def _arrive():
        a = act_d(T_ON - 1e-6)
        ch = XH + dog.L * 0.93
        two = {"hind_far": P(XH - 4, ON_Y), "hind_near": P(XH + 6, ON_Y),     # front paws up on the mattress, then her
               "front_far": P(ch + 8, MAT_Y), "front_near": P(ch + 18, MAT_Y)}   # hind paws up on the top step
        a2 = dog.pose(**settle(XH, two), head=4.0, **FACE)
        hip3 = P(XH, MAT_Y - dog.STAND)
        a3 = dog.pose(hip=hip3, pitch=0.0, paws=dog.standing(hip3, 0.0, MAT_Y), head=6.0, **FACE)
        return a, a2, a3

    A0, A2, A3 = _arrive()

    def act_e(t):
        """At the top: her front paws up off the top step onto the mattress, then her hind paws up onto the top step;
        she looks back along the bed at her pillow and turns round, her hind paws coming up onto the mattress."""
        if t < T_UPH:
            u = (t - T_ON) / (T_UPH - T_ON)
            p = mix(A0, A2, ease(u, "io"))
            p["paws"] = dog.steps_between(A0["paws"], A2["paws"], u, lift=12.0)
            return p
        u = float(np.clip((t - T_T0) / (T_T1 - T_T0), 0, 1))
        p = mix(A2, A3, ease(u, "io"))
        p["paws"] = {k: mix(A2["paws"][k], A3["paws"][k], ease(np.clip(u * 1.5 - (0.5 if "front" in k else 0), 0, 1)))
                     - P(0, 8 * np.sin(np.pi * np.clip(u * 2 - (0.0 if "hind" in k else 1.0), 0, 1)))
                     for k in A2["paws"]}
        return p

    X0M = PIVOT - 30.0                   # after the turn she is drawn mirrored: her walk back is a walk to the right

    def xm(t):
        return key(t, [(T_W0, PIVOT), (T_W0 + 0.15, PIVOT + 10, "in"), (T_SIT - 0.15, XE - 8, "lin"), (T_SIT, XE, "out")])

    def act_f(t):
        """Back along the bed to her pillow, slow and steady, then she sits on the navy top: chin up, eyes shut."""
        flat = lambda u: MAT_Y  # noqa: E731
        if t < T_SIT:
            w = dog.walk(xm(t), flat, X0M, stride=STRIDE_BED, lift=5.0)
            p = dog.pose(**{**w, "head": 6.0}, squash=1 + breath(t), **FACE)
            into = ease((t - T_W0) / 0.15)
            p["paws"] = {k: A3["paws"][k] + (p["paws"][k] - A3["paws"][k]) * into for k in p["paws"]}
            end = dog.standing(P(XE, MAT_Y - dog.STAND), 0.0, MAT_Y)
            out = ease((t - (T_SIT - 0.12)) / 0.12)
            p["paws"] = {k: p["paws"][k] + (end[k] - p["paws"][k]) * out for k in p["paws"]}
            return p
        hip = P(XE, MAT_Y - dog.STAND)
        stand = dog.pose(hip=hip, pitch=0.0, paws=dog.standing(hip, 0.0, MAT_Y), head=6.0, **FACE)
        sit = sit_end(XE)
        u = (t - T_SIT) / SIT_IN
        p = mix(stand, sit, ease(u, "io") if u < 1 else 1.0)
        p["paws"] = mix(stand["paws"], sit["paws"], ease(min(u, 1), "out"))
        p["sit"] = ease(min(max(u, 0), 1))
        p["squash"] = key(t, [(T_SIT, 1.0), (T_SIT + SIT_IN - 0.02, 0.95, "in"), (T_SIT + SIT_IN + 0.12, 1.01, "out"),
                              (T_SIT + SIT_IN + 0.22, 1.0)]) + breath(t)
        t2 = T_SIT + SIT_IN - 0.03
        target = sit["head"] + key(t, [(t2, 14.0), (t2 + 0.3, 0.0, "io")])    # her chin comes up once she is down
        p["head"] = stand["head"] + (target - stand["head"]) * (ease(u, "io") if u < 1 else 1.0)
        p["lid"] = key(t, [(t2, 0.35), (t2 + 0.25, 0.95, "io")])
        p["brow"] = key(t, [(t2, 0.0), (t2 + 0.25, -0.45)])
        p["look"] = P(0.6, -0.2)
        p["mouth"] = "smile" if t > t2 + 0.1 else "shut"
        p["tail"] = -4.0 + 10 * np.sin(np.pi * np.clip((t - t2 - 0.1) / 0.3, 0, 1))   # one slow thump on the blanket
        return p

    def acting(t):
        if t < T_ON:
            return act_d(max(t, T_GO))
        if t < T_W0:
            return act_e(t)
        return act_f(min(t, T_END - 1e-3))

    perf = dog.performer(lambda u: acting(T_GO + u), T_END - T_GO, swaps=[T_LOOK - T_GO, T_FLIP - T_GO])

    def pose_at(t):
        return perf(t - T_GO)

    def flip(t):
        """1 facing right, -1 facing left: through zero as she turns, the way a cut-out dog turns on paper."""
        if t < T_T0:
            return 1.0
        return float(np.cos(np.pi * ease(min((t - T_T0) / (T_T1 - T_T0), 1.0))))

    def looking_back(t):
        """Her head turned back over her shoulder (side on, her profile mirrored at the top of her neck) from her look
        back until her body turns round to follow it: no front face."""
        return T_LOOK <= t and flip(t) > 0

    def her_all(t, wide=True):
        """Her shapes and grey zones in the world: posed in her units, turned, then scaled down. Side on all through:
        as she turns her head looks back first (mirrored at the top of her neck), then her body follows round
        (mirrored about her hips), never narrower than 80%; after the turn she is drawn mirrored (facing left)."""
        p = dict(pose_at(t))
        p["ear"] = 0.6 * p["ear"]              # her ears swing less: a heavy old dog's ears
        shapes, greys = draw_pose(p, wide)
        if looking_back(t):
            nx = pivot9(p)[0]
            m = lambda q: np.column_stack([2 * nx - q[:, 0], q[:, 1]])  # noqa: E731
            shapes = [(n, m(q) if n in HEAD else q, c, d, e) for n, q, c, d, e in shapes]
            greys = [(m(q), s, f, c) for q, s, f, c in greys]
        s = flip(t)
        if s != 1.0:
            k = np.sign(s) * max(abs(s), 0.8)
            m = lambda q: np.column_stack([PIVOT + (q[:, 0] - PIVOT) * k, q[:, 1]])  # noqa: E731
            shapes = [(n, m(q), c, d, e) for n, q, c, d, e in shapes]
            greys = [(m(q), s_, f, c) for q, s_, f, c in greys]
        return ([(n, to_world(q), c, d, e) for n, q, c, d, e in shapes],
                [(to_world(q), s_, f * S_DOG, c) for q, s_, f, c in greys])

    # the one wide frame: the headboard at the left, her whole climb and walk, the bed's foot end and the steps at the right
    CXW, CYW, ZW = 37.10229440992099, -290.40201737819984, 1.916563756028734

    def at(tw, td, p):
        hs, greys = her_all(min(max(td, T_GO), T_END - 1e-3))
        sh = Shapes([("under" if n in COLOURED else n, q, c, d, e) for n, q, c, d, e in ROOM + STEPS + hs])
        if p["grey"]:
            sh.tint = (greys, next(q for n, q, *_ in hs if n == "dog_skull"))
        return sh, (CXW, CYW, ZW)

    return SimpleNamespace(T_GO=T_GO, T_ON=T_ON, T_UPH=T_UPH, T_SIT=T_SIT, SIT_IN=SIT_IN, at=at, home=(CXW, CYW))


_bed_days_world = _make(_bed_days)


def _bed_world(_):
    return _bed_days_world(None)


# ======================================================================================================
# the library
# ======================================================================================================
def _scenes():
    hc, hb, bd = _his_chew_world(None), _her_back_world(None), _bed_days_world(None)
    cam_doc = COMMON_DOC
    return {
        "waits-by-bed": Scene(
            "waits-by-bed", {**COMMON, "end": hc.T_CUT}, lambda p: (0.0, min(max(float(p["end"]), 0.5), hc.T_CUT)), _waits_world, doc=f"""\
His-chew's first shot: night, the old dog sits on the floor by the bed near her pillow, looking up at it; he gets up,
walks to the steps and up two of them, stops and looks up, his ears lift (a thought), he backs down paw by paw and walks
off. All four steps are whole in the shot. Seconds of the action: {hc.T_CUT:.2f}.
    end           seconds of the action to play across the beat, 0.5 to {hc.T_CUT:.2f} (default the whole shot; 2.85
                  stops as his ears lift, 1.1 is only him sitting and looking up)
{cam_doc}"""),
        "owner-lifts": Scene(
            "owner-lifts", dict(COMMON), (0.0, hb.T_C), _lifts_world, cuts=(hb.T_B,), doc=f"""\
Her-back's first two shots: night, he sits on the floor by the bed looking up; her arms come in from beside him and lift
him onto it. Cut to wide: she has set him on the bed and straightens up slowly, a hand on her lower back, and winces;
he watches her from the bed. Seconds of the action: {hb.T_C:.2f}, the cut at {hb.T_B:.2f}.
{cam_doc}"""),
        "climbs-steps": Scene(
            "climbs-steps", {**COMMON, "grey": True}, (bd.T_GO, bd.T_UPH), _bed_world, doc=f"""\
Bed-days: the 14 year old dog, slow and stiff, walks across the boards to the foot of the four steps and climbs them
the careful way (front paws up one then the other, a pause, hind paws after), her front paws onto the bed's top and
her hind paws up onto the top step. One fixed wide frame of the room. Seconds of the action: {bd.T_UPH - bd.T_GO:.2f}.
    grey          her grey muzzle, eyes and brows (default True; False draws her plain coat)
{cam_doc}"""),
        "settles-on-bed": Scene(
            "settles-on-bed", {**COMMON, "grey": True}, (bd.T_UPH, bd.T_SIT + bd.SIT_IN + 0.9), _bed_world, doc=f"""\
Bed-days: at the top of the steps the old dog looks back along the bed at her pillow, turns round on the mattress, walks
back along it to her pillow and sits, chin up, eyes shut, one slow thump of her tail. One fixed wide frame of the room.
Seconds of the action: {bd.T_SIT + bd.SIT_IN + 0.9 - bd.T_UPH:.2f}.
    grey          her grey muzzle, eyes and brows (default True; False draws her plain coat)
{cam_doc}"""),
        "toy-bedtime": Scene(
            "toy-bedtime", {**COMMON, "toy": True}, (hc.T_IN, hc.T_END), _toy_world, doc=f"""\
His-chew's last shot: at his own round dog bed on the floor he lifts his cream and green rope toy in his mouth, turns,
walks back past the bed's head end, up all four steps and onto the bed, and down by her with it still in his mouth; a
slow blink, one thump of his tail; the camera pulls straight back to the whole bed. Seconds of the action:
{hc.T_END - hc.T_IN:.2f}.
    toy           the rope toy in his mouth (default True; False leaves it out)
{cam_doc}"""),
    }


SCENES = _scenes()


# ---- proof ----
def stills():
    """One still per scene, at the moment that shows its name best, in OUT."""
    OUT.mkdir(parents=True, exist_ok=True)
    at = {"waits-by-bed": 0.12, "owner-lifts": 0.4, "climbs-steps": 0.55, "settles-on-bed": 0.95, "toy-bedtime": 0.98}
    paths = []
    for name, sc in SCENES.items():
        t0, t1 = sc.span()
        dur = t1 - t0
        t = at[name] * dur
        shapes, cam = sc.draw(t, dur)
        path = OUT / f"{name}.png"
        Image.fromarray(frame(shapes, cam, t)).save(path)
        paths.append(path)
        print(path)
    return paths


def selftest():
    """Every scene drawn at its start, middle and end: shapes and a camera each time, and a real frame in the middle;
    an unknown param is refused."""
    for name, sc in SCENES.items():
        t0, t1 = sc.span()
        dur = t1 - t0
        for t in (0.0, dur / 2, dur):
            shapes, cam = sc.draw(t, dur)
            assert len(shapes) > 0, f"{name} at {t:.2f}: no shapes"
            assert isinstance(cam, Camera), f"{name} at {t:.2f}: no camera"
            assert all(np.isfinite(q).all() for _, q, *_ in shapes), f"{name} at {t:.2f}: a shape is not finite"
        im = frame(*sc.draw(dur / 2, dur), dur / 2)
        assert im.shape == (H, W, 3) and im.dtype == np.uint8 and im.std() > 5, f"{name}: blank frame"
        try:
            sc.draw(0.0, dur, {"nope": 1})
        except ValueError:
            pass
        else:
            raise AssertionError(f"{name}: an unknown param was accepted")
        print("ok", name, f"{dur:.2f}s")
    print("scenes ok")


if __name__ == "__main__":
    if "--stills" in sys.argv:
        stills()
    elif "--selftest" in sys.argv:
        selftest()
    else:
        print(__doc__)
