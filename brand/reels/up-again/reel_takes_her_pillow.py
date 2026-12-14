"""takes-her-pillow: the old dog who is not asking for help, he is taking over. Two versions of one drawn film.

The piece: experts/brands/up-again/pieces/takes-her-pillow/ (its idea, chain and shots files). Drawn in the look of
ink.py with the shared dog (dog.py) and motion (anim.py). One bedroom at night: the bed with its pillow and headboard
at the left, the four steps against its near side, his round bed on the floor under her pillow. Two shots joined by
one hard cut, the same camera framing in both.

    A  0.0  he lies in his own round bed, eyes on the bed above; she sleeps on her pillow. "She said he's too old for the bed."
       0.9  he gets up, walks to the steps, climbs the four, turns on the mattress and walks along it to her pillow.
       5.5  cut as his nose reaches the pillow.
    B  5.5  he lies on the pillow, chin down, eyes shut, tail thumps; she lies awake at the edge of the bed, on her
            back, the cover drawn up to her chin. "It's his pillow now."
    END 8.6 a buyer's own photo of the same steps, "Bed steps for small old dogs", "Link in bio", for 2.4 s.

The versions differ in one line: the opener above the joke line (OPENERS), drawn from the first frame and gone by 2.5 s.
Everything outside LINE_BOX, and the sound, is the same in both.

    python reel_takes_her_pillow.py                       both films, their sheets and the check
    python reel_takes_her_pillow.py --version owner       one of them
    python reel_takes_her_pillow.py --at 0 3.1            stills of those moments, in the scratch folder named by OUT"""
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
import studio  # noqa: E402
from anim import Camera, ease, key, mix, on  # noqa: E402
from studio import FPS, H, W, Sound, caption  # noqa: E402

OUT = Path(os.environ.get("WB8_SCRATCH", tempfile.gettempdir())) / "anim" / "takes-her-pillow"
VERSIONS = ("owner", "child")
OPENERS = {"owner": "Your dog, your bed.", "child": "Mom's dog, mom's bed."}
OPEN_Y, OPEN_SIZE, OPEN_FADE = 300, 64, (2.1, 2.5)       # the opener: where, how big, when it fades out
JOKE = ("She said he's too old", "for the bed.")
PAYOFF = "It's his pillow now."
LINE_BOX = (100, 262, 980, 404)                          # everything the opener draws, with its edge and shadow
T_UP, T_W0, T_ST, T_TOP = (0.9, 1.25), 1.25, 2.0, 3.6    # he rises, walks, reaches the steps, is on the bed
T_TURN = (3.75, 4.05)                                    # his turn on the mattress, then the walk along it
T_WL, T_WL2 = 4.05, 4.95                                 # the walk to her pillow starts and ends
T_CUT = 165 / FPS                                        # the hard cut, as his nose comes to the pillow
T_END = T_CUT + 3.1                                      # the story ends, the buyer's photo follows
END = T_END + 2.4
CUTS = [T_CUT, T_END]
FL = ink.FLOOR_Y
MAT = ink.TOP + 1.5 * ink.D[1]                           # the mattress under him as he walks it
MATL = ink.TOP + 0.25 * ink.DB[1] + ink.D[1]             # the mattress under him as he lies on the pillow, at its near edge
BED = -170.0                                             # the bed's head end (pillow and headboard) at the left
XL, X0, XT = -300.0, -140.0, 270.0                       # his hips: lying in his bed, at the foot of the steps, on the mattress
XEND = XT + 150.0                                        # where the walk along the mattress ends, in his own right facing world
CT = XT + ink.OFF_X                                      # the vertical line he turns about, and walks away from
HX = 175.0                                               # along the bed: where her head lies when she is awake at the edge
FLIP_LEAD = 2 / FPS                                      # his head turns one drawing before his body

# ---- the room ----
FEET = ink.feet(BED + ink.LEN - 40)                      # her two feet bumps, left out: they sat under him on the pillow side
ARM = [("her_arm", dog.smooth([(-178, -271), (-190, -250), (-197, -226), (-150, -218), (-80, -219), (-58, -229),
                               (-62, -246), (-90, -254), (-138, -260), (-152, -275), (-158, -292), (-170, -304)], 6),
        ink.LUMP, 1.0, True)]                           # her shoulder and arm under the covers, under her chin
SLEEP = [sh for sh in ink.bed(sleeper=True, foot=BED, head_left=True)
         if not any(sh[0] == f[0] and np.array_equal(np.asarray(sh[1]), np.asarray(f[1])) for f in FEET)]
_i = next(i for i, sh in enumerate(SLEEP) if sh[0].startswith("her_"))
FLOORLINE = [("crease", np.array([(-3000.0, -128.0), (-228.0, -128.0)]), None, 1.0, True)]
WINDOW = {"window", "sky", "moon", "bar"}
BACKDROP = [(n, q + (-850.0, 0.0) if n in WINDOW else q, f, 1.0 if n in WINDOW else d, e)
            for n, q, f, d, e in ink.backdrop()]       # the night window high at the left, clear of the words
RED, PLUM = (160, 98, 84), (118, 78, 80)
DOGBED = [("dog_bed_back", dog.smooth([(-408, -22), (-404, -52), (-380, -68), (-220, -74), (-60, -68), (-34, -52),
                                       (-30, -22)], 6), RED, 1.0, True),
          ("dog_bed_rim", dog.ellipse(-218, -10, 188, 21), RED, 1.0, True),
          ("dog_bed_cushion", dog.ellipse(-218, -15, 160, 12), PLUM, 1.0, True)]
STEPS = ink.steps()
ROOM_A = BACKDROP + FLOORLINE + SLEEP[:_i] + ARM + SLEEP[_i:] + STEPS + DOGBED
BARE = ink.bed(sleeper=False, foot=BED, head_left=True)
ROOM_B = BACKDROP + FLOORLINE + BARE + STEPS + DOGBED


def breath(t):
    return 0.012 * np.sin(2 * np.pi * t / 1.9)


def ground_flat(x):
    return MAT


# ---- A: him, in his own world facing right; flip(t) says when he is drawn facing left ----
LIE = dog.lying(XL, FL)
STAND_HIP = dog.P(XL, FL - dog.STAND)
STAND_PAWS = dog.standing(STAND_HIP, 0.0, FL)
STAND = dog.pose(hip=STAND_HIP, pitch=0.0, paws=STAND_PAWS, head=-6.0, lid=0.4, look=dog.P(1.0, -0.3), brow=-0.3, tail=-4.0)
TOP_HIP = dog.P(XT, MAT - dog.STAND)
TOP_STAND = dog.pose(hip=TOP_HIP, pitch=0.0, paws=dog.standing(TOP_HIP, 0.0, MAT), tail=-12.0, lid=0.35, look=dog.P(1.0, -0.2))
END_HIP = dog.P(XEND, MAT - dog.STAND)
END_STAND = dog.pose(hip=END_HIP, pitch=0.0, paws=dog.standing(END_HIP, 0.0, MAT), head=14.0, tail=-8.0, lid=0.3,
                     look=dog.P(1.0, 0.5), brow=0.0)


def act_lie(t):
    """In his own bed, eyes open and fixed on the bed above him: a slow blink, then his brows lift."""
    return dog.pose(**{**LIE, "head": 2.0}, lid=0.42 + 0.58 * dog.blink(t, 0.5), look=dog.P(0.8, -0.9),
                    brow=key(t, [(0.0, -0.3), (0.72, -0.3), (0.86, -0.95, "out")]), squash=1 + breath(t), tail=24.0)


def act_up(t):
    """Up out of his bed, front first, his rear after: the hips rise past standing and settle."""
    a, u = act_lie(T_UP[0]), (t - T_UP[0]) / (T_UP[1] - T_UP[0])
    p = mix(a, STAND, ease(u, "back"))
    p["paws"] = dog.steps_between(a["paws"], STAND_PAWS, u)
    return p


def hx1(t):
    return key(t, [(T_W0, XL), (T_W0 + 0.12, XL + 8, "in"), (T_ST, X0, "lin"), (T_TOP - 0.18, XT - 14, "lin"), (T_TOP, XT, "out")])


def act_climb(t):
    """Across the floor to the steps and up all four, onto the mattress."""
    w = dog.walk(hx1(t), ink.ground, XL, edges=ink.EDGES)
    blend = ease(min((t - T_W0) / 0.15, 1.0))
    if blend < 1:
        w["paws"] = mix(STAND_PAWS, w["paws"], blend)
    return dog.pose(**w, tail=-8 + 10 * np.sin(2 * np.pi * 2.2 * t), lid=0.36, look=dog.P(1.0, -0.4), brow=-0.2, squash=1 + breath(t))


def act_top(t):
    """Up on the bed: his front paws, then his hind, settle on the mattress; he looks along it to her pillow."""
    a, u = act_climb(T_TOP - 1e-6), (t - T_TOP) / 0.13
    if u < 1:
        p = mix(a, TOP_STAND, ease(u))
        p["paws"] = dog.steps_between(a["paws"], TOP_STAND["paws"], u)
        return p
    p = dict(TOP_STAND)
    p["squash"] = 1 + breath(t)
    p["head"] = key(t, [(T_TOP + 0.13, TOP_STAND["head"]), (T_TURN[0], -4.0, "io")])
    return p


def xo(t):
    return key(t, [(T_WL, XT), (T_WL + 0.12, XT + 6, "in"), (T_WL2, XEND, "out")])


def act_along(t):
    """Along the mattress to her pillow, slow and even, in his own right facing world (drawn mirrored)."""
    w = dog.walk(xo(t), ground_flat, XT)
    blend = ease(min((t - T_WL) / 0.15, 1.0))
    if blend < 1:
        w["paws"] = mix(TOP_STAND["paws"], w["paws"], blend)
    return dog.pose(**w, tail=-6 + 8 * np.sin(2 * np.pi * 2.2 * t), lid=0.32, look=dog.P(1.0, 0.1), squash=1 + breath(t))


def act_look(t):
    """He stops at her pillow, his nose by the edge, and looks at it: one brow lifts."""
    a, u = act_along(T_WL2 - 1e-6), (t - T_WL2) / 0.25
    if u < 1:
        p = mix(a, END_STAND, ease(u))
        p["paws"] = dog.steps_between(a["paws"], END_STAND["paws"], u)
        return p
    p = dict(END_STAND)
    p["squash"] = 1 + breath(t)
    p["brow"] = key(t, [(T_WL2 + 0.2, 0.0), (T_WL2 + 0.32, -0.9, "out")])
    p["lid"] = 0.3 + 0.5 * dog.blink(t, T_WL2 + 0.55)
    return p


def act_a(t):
    if t < T_UP[0]:
        return act_lie(t)
    if t < T_UP[1]:
        return act_up(t)
    if t < T_TOP:
        return act_climb(t)
    if t < T_TURN[0]:
        return act_top(t)
    if t < T_WL:
        return dict(act_top(T_TURN[0] - 1e-6), head=-4.0)
    if t < T_WL2:
        return act_along(t)
    return act_look(t)


def flip(t):
    """1 facing right, -1 facing left; through zero in the turn, the way a cut-out dog turns on paper."""
    if t < T_TURN[0]:
        return 1.0
    if t < T_TURN[1]:
        return float(np.cos(np.pi * ease((t - T_TURN[0]) / (T_TURN[1] - T_TURN[0]))))
    return -1.0


def turned(shapes, p, s, hd, c):
    """The dog drawn mirrored about c: his body narrows by s, his head stays a whole profile facing hd (one drawing
    ahead of the body), so he looks round over his shoulder and the body follows: never the front face."""
    pv = dog.pivot(p)[0] + ink.OFF_X
    pv2 = c + (pv - c) * s
    h0 = next(i for i, sh in enumerate(shapes) if sh[0] == "dog_tag") + 1
    return [(n, np.column_stack([c + (q[:, 0] - c) * s if k < h0 else pv2 + (q[:, 0] - pv) * hd, q[:, 1]]), col, d, e)
            for k, (n, q, col, d, e) in enumerate(shapes)]


# ---- B: on her pillow ----
LIEP = dog.lying(0.0, MATL)


def act_b(t):
    """Lying on her pillow, chin down, eyes shut; his tail thumps once now and once later."""
    tb = t - T_CUT
    tail = 18.0 + 24 * (dog.blink(t, T_CUT + 0.35) + dog.blink(t, T_CUT + 2.25))
    return dog.pose(**{**LIEP, "head": 30.0}, lid=0.96, look=dog.P(1.0, 0.3), brow=0.1, squash=1 + 0.014 * np.sin(2 * np.pi * tb / 1.9),
                    tail=tail)


def acting(t):
    return act_a(t) if t < T_CUT else act_b(t)


pose_at = dog.performer(acting, T_END, cuts=[T_CUT])
_nose = max(q[:, 0].max() for n, q, *_ in ink.dog_shapes(act_b(T_CUT)) if n == "dog_nose")
CB = (_nose + (-250.0)) / 2                              # the mirror line that lays his nose on the pillow's left end


def him(t):
    p = pose_at(t)
    shapes = ink.dog_shapes(p)
    if t >= T_CUT:
        return [(n, np.column_stack([2 * CB - q[:, 0], q[:, 1]]), col, d, e) for n, q, col, d, e in shapes]
    s = flip(t)
    hd = 1.0 if flip(t + FLIP_LEAD) >= 0 else -1.0
    if s == 1.0 and hd == 1.0:
        return shapes
    return turned(shapes, p, s, hd, CT)


# ---- her, awake at the edge of the bed ----
def her_b(t):
    """On her back at the bed's near edge, off the pillow, the cover drawn up to her chin; her eyes on the ceiling, then
    sliding to him and back; one long breath out; her eyes close."""
    tb = t - T_CUT
    h = ink.on_top(HX, 0.1) + (0, -44)
    up = ease((tb - 1.1) / 1.0)                                      # the cover drawn up while she breathes out
    swell = 1 + 0.05 * np.sin(2 * np.pi * tb / 1.9) + 0.12 * np.sin(np.pi * np.clip((tb - 0.9) / 1.4, 0, 1))
    far = np.linspace(0.0, 370.0, 40)                                # along the bed, from under her head to her feet
    rise = np.interp(far, [0, 40, 90, 150, 230, 370], [3.0 + 1.0 * up, 3.4 + 1.2 * up, 4.0 + 1.2 * up, 7.5, 8.0, 3.0])
    xs = HX + 10 + far
    ridge = np.array([ink.on_top(x, 0.2) + (0, -r * ink.S * swell) for x, r in zip(xs, rise)])
    base = np.array([ink.on_top(x, 0.0) for x in xs[::-1][::5]])
    out = [("lump", np.vstack([ridge, base]), ink.LUMP, 1.0, False), ("lump_top", dog.spline(ridge, per=2), None, 1.0, True)]
    shut = tb > 2.45 or 0.55 < tb < 0.67
    glance = ease((tb - 0.9) / 0.35) - ease((tb - 1.7) / 0.35)       # her eyes slide to him and back
    out += ink.her_head(h, 0.0 if shut else 1.0, -1, 1.25, 0.0, 0.0, 0.3, 2.0, (-0.9 * glance, -0.75 + 0.75 * glance))
    return out


def pillow_dent():
    """The hollow he has pressed into her pillow, with two creases running out of it."""
    c = np.array([-168.0, MATL + 4])
    return [("dent", dog.ellipse(c[0], c[1], 84, 11, n=32), (226, 221, 211), 1.0, False),
            ("fold", np.array([c + (-96, -14), c + (-112, 12)]), None, 1.0, True),
            ("fold", np.array([c + (96, -12), c + (108, 12)]), None, 1.0, True)]


def shapes(t):
    if t < T_CUT:
        return ROOM_A + him(t)
    return ROOM_B + pillow_dent() + him(t) + her_b(t)


# ---- the camera: on ones, while the drawing changes on twos ----
Z_A = 1.4


def cam_x(t):
    if t < T_CUT:
        return key(t, [(0.0, -60.0), (T_UP[1], -60.0), (T_ST, -10.0, "io"), (T_TOP, 100.0, "io"), (T_TURN[1], 100.0),
                       (T_WL2, -40.0, "io")])
    return -30.0


def cam_y(t):
    if t < T_CUT:
        return key(t, [(0.0, -200.0), (T_ST, -200.0), (T_TOP, -238.0, "io")])
    return -290.0


def zoom(t):
    if t < T_CUT:
        return Z_A
    return key(t, [(T_CUT, 1.85), (T_END, 1.97, "io")])


CAM = Camera(W, H, cam_x, cam_y, zoom, home=(-60.0, -200.0))
_base = {}


def _picture(t):
    """The drawn frame without the words, kept for the last second asked for: both versions share it."""
    if _base.get("t") != t:
        if t >= T_END:
            from reel_stubborn_dog import end_card
            im = ink.finish(end_card(t - T_END), t)
        else:
            k = int(round(on(t, 2) * FPS))
            td = max(on(t, 2), max([0.0] + [c for c in CUTS if c <= t]))
            im = Image.fromarray(ink.draw(shapes(td), CAM, t, k)).convert("RGBA")
        _base.update(t=t, im=im)
    return _base["im"]


def frame(t, version="owner"):
    """One 1080 x 1920 frame (an array) of a version's film."""
    if t >= T_END:
        return _picture(t)
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if t < OPEN_FADE[1]:
        caption(over, OPENERS[version], OPEN_Y, size=OPEN_SIZE, alpha=min(1.0, (OPEN_FADE[1] - t) / (OPEN_FADE[1] - OPEN_FADE[0])))
    if t < T_CUT:
        caption(over, JOKE[0], 412, size=64)
        caption(over, JOKE[1], 490, size=64)
    else:
        caption(over, PAYOFF, 412, size=72)
    return ink.finish(Image.alpha_composite(_picture(t), over).convert("RGB"), t)


def footfalls(s, xs, ts, x0, hz=(900, 700), vol=0.045):
    """A soft tick each time a paw lands, from the walk's own phases."""
    last = {}
    for t, x in zip(ts, xs):
        for nm, ph in dog.PHASE.items():
            n = int(np.floor((x - x0) / 66.5 + ph))
            if nm in last and n != last[nm]:
                s.tick(t, hz=hz[0] if "front" in nm else hz[1], vol=vol, decay=0.012)
            last[nm] = n


def sound(version=None):
    """The same sound for both versions: the made sounds are laid on a track whose noise starts from one seed."""
    studio.RNG.bit_generator.state = np.random.default_rng(8).bit_generator.state
    s = Sound(END)
    s.pad(0.0, END, [174.6, 220.0, 261.6], vol=0.024, attack=0.4, release=1.2)
    s.hiss(T_UP[0], T_UP[1] + 0.2, vol=0.03, smooth=24)             # up out of his bed
    ts = np.arange(T_W0, T_TOP, 1 / 240)
    footfalls(s, [hx1(t) for t in ts], ts, XL, hz=(1300, 1200), vol=0.04)
    ts = np.arange(T_WL, T_WL2, 1 / 240)
    footfalls(s, [xo(t) for t in ts], ts, XT, hz=(900, 700), vol=0.035)
    s.thump(T_CUT + 0.04, hz=80, vol=0.1, decay=0.06)               # down on her pillow
    s.thump(T_CUT + 0.4, hz=95, vol=0.07, decay=0.05)               # his tail
    s.hiss(T_CUT + 1.0, T_CUT + 2.0, vol=0.05, smooth=14, flutter=12)   # her long breath out
    s.thump(T_CUT + 2.3, hz=95, vol=0.06, decay=0.05)               # his tail again
    s.bell(T_END + 0.7, 783.99, vol=0.06, decay=0.8)
    return s


def build(version):
    """One version's film: its file, its sheet, and the problems studio.check finds in it."""
    out = HERE / f"takes-her-pillow-{version}.mp4"
    studio.render(out, END, lambda t: frame(t, version), sound(version),
                  [0.3, 1.2, 2.2, 3.3, 4.6, T_CUT - 0.1, T_CUT + 0.3, T_CUT + 1.7])
    return out, studio.check(out, cuts=CUTS)


if __name__ == "__main__":
    versions = VERSIONS
    if "--version" in sys.argv:
        v = sys.argv[sys.argv.index("--version") + 1]
        versions = VERSIONS if v == "both" else (v,)
    if "--at" in sys.argv:
        OUT.mkdir(parents=True, exist_ok=True)
        for v in versions:
            for a in sys.argv[sys.argv.index("--at") + 1:]:
                if a.startswith("--"):
                    break
                Image.fromarray(frame(float(a), v)).save(OUT / f"at-{v}-{a}.png")
                print(OUT / f"at-{v}-{a}.png")
        sys.exit()
    sys.path.insert(0, str(REPO))
    import pieces
    used = [__file__, REPO / "cloudflare/upagain/public/img/buyer-bed-dogs.jpg"]
    stop = pieces.gate("up-again", "takes-her-pillow", 3) + pieces.unlisted("up-again", "takes-her-pillow", used)
    if stop:
        raise SystemExit("not made: " + "; ".join(stop))
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(len(versions)) as pool:
        done = list(pool.map(build, versions))
    problems = []
    for v, (out, bad) in zip(versions, done):
        print(out.name, bad or "check: ok")
        problems += [f"{v}: {p}" for p in bad]
    if len(versions) == len(VERSIONS):
        pieces.write_cut("up-again", "takes-her-pillow", "brand/reels/up-again/reel_takes_her_pillow.py", done[0][0], problems,
                         note="the child version, takes-her-pillow-child.mp4, is the same cut with other opening words")
    sys.exit(1 if problems else 0)
