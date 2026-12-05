"""Up Again's old dog as a cut-out rig: one character every drawn film shares (2026-12-04).

The films before this one drew a new dog for every pose, so each new film meant new drawing and the poses stayed
stiff. Here the dog is a skeleton (hips, chest, neck, head, four two part legs, ears, tail) with parts pinned at
their joints, like a paper puppet; a pose is a handful of numbers and anim.py moves them. parts(pose) returns the
pieces in drawing order as (name, points, colour) in world pixels, already smoothed; a style decides how to put
them on the page. A part whose colour is None is a line only (the mouth); NOLINE parts are filled with no line.

Who he is (kept from stubborn-dog, the first drawn film): a small old dog, up to 25 lb, a warm tan coat, a grey
muzzle, white old-man eyebrows, heavy lids, long soft ears, a rust collar (the site's warm colour #A4551F). A big
round head reads as a puppy, so the head stays modest; his back dips a little and his chest is deep, as an old
dog's are. Proportions: hip to chest 100, hips 90 above the floor, about 136 at the shoulder, nose to tail about
250; at 9.5 world pixels to the inch that is a 14 inch dog, a beagle's size.

Version 3 (same day), after the first pose sheet: the ear hung over the eye, the leg tops showed through the body as
creases, and the body was as long as a dachshund's. Now the legs and neck hang behind the body, the ear sits behind
the eye, the body is shorter, and walk() moves the paws over any floor or steps."""
import numpy as np

from anim import Follow, ease, key, rot, two_bone
from sketch import spline

COAT = (205, 164, 112)
COAT_FAR = (176, 136, 90)          # the far legs, in shade
EAR = (126, 86, 54)
MUZZLE = (204, 198, 188)
BROW = (250, 248, 242)
COLLAR = (164, 85, 31)             # the site's warm colour #A4551F
TAG = (214, 178, 92)               # a brass name tag
INK = (35, 42, 51)                 # the site's ink #232A33
WHITE = (255, 255, 255)
NOLINE = {"glint", "muzzle", "brow"}   # grey muzzle and white brows as fur, no line of their own: outlined, two cold
                                     # readers saw "a cap", "a visor", "a stuck-on sock" (his-spot, 2026-12-04)

L = 100.0                          # hip to chest (shoulder)
STAND = 90.0                       # hips to floor, standing
TOP = 8.0                          # the legs hang from this far below the spine
HIND = (46.0, 48.0)                # thigh, lower leg
FRONT = (44.0, 48.0)               # upper arm, forearm


def P(x, y):
    return np.array([x, y], float)


def smooth(pts, per=8):
    return spline(np.asarray(pts, float), closed=True, per=per)


def ellipse(cx, cy, rx, ry, n=28, deg=0.0):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    pts = np.stack([cx + rx * np.cos(a), cy + ry * np.sin(a)], 1)
    return rot(pts, P(cx, cy), deg) if deg else pts


def _tube(spine, w0, w1, per=6):
    """An outline round a curve, w0 wide at its start and w1 at its end: a tail, a leg."""
    c = spline(np.asarray(spine, float), per=per)
    d = np.gradient(c, axis=0)
    n = np.stack([-d[:, 1], d[:, 0]], 1) / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-9)
    w = np.linspace(w0, w1, len(c))[:, None] / 2
    return np.vstack([c + n * w, (c - n * w)[::-1]])


def chest_of(hip, pitch):
    return P(*hip) + rot([P(L, 0)], P(0, 0), pitch)[0]


def standing(hip, pitch=0.0, floor=None):
    """Four paws under a dog standing still with his hips at `hip`, on a floor at height `floor` (world y)."""
    hip = P(*hip)
    chest = chest_of(hip, pitch)
    f = hip[1] + STAND if floor is None else floor
    return {"hind_far": P(hip[0] - 4, f), "hind_near": P(hip[0] + 6, f),
            "front_far": P(chest[0] + 8, f), "front_near": P(chest[0] + 18, f)}


def sitting(x, floor):
    """A dog sitting on the floor: his seat at x, chest raised, front legs straight down."""
    hip = P(x, floor - 32)
    chest_y = floor - (FRONT[0] + FRONT[1] - 6) - TOP
    pitch = -np.degrees(np.arcsin(np.clip((hip[1] - chest_y) / L, -1, 1)))
    chest = chest_of(hip, pitch)
    paws = {"hind_far": P(x + 34, floor), "hind_near": P(x + 46, floor),
            "front_far": P(chest[0] + 2, floor), "front_near": P(chest[0] + 12, floor)}
    return dict(hip=hip, pitch=pitch, sit=1.0, paws=paws, head=-pitch)    # the head level, not tipped back with the chest


def lying(x, floor):
    """A dog lying down on a surface at height `floor`: belly down, front legs out in front, chin low."""
    paws = {"hind_far": P(x + 30, floor), "hind_near": P(x + 42, floor),
            "front_far": P(x + L + 70, floor), "front_near": P(x + L + 82, floor)}
    return dict(hip=P(x, floor - 34), pitch=0.0, sit=1.0, paws=paws, neck=-20.0, head=18.0)


def pose(**kw):
    """A full pose with every number at its rest value; pass only what changes.
    hip, pitch (degrees, chest up is negative), squash (1 rest; the body's height, its length takes the inverse),
    head (degrees from the body's line, up is negative), neck (stretch, pixels), face (side or front), lid (0 open,
    1 shut), brow (-1 sad, 1 cross), look (eye, -1 to 1 each way), mouth (shut, puff, smile), ear and tail
    (degrees, usually from anim.Follow), sit (0 to 1), paws (dict, default: standing)."""
    p = dict(hip=P(0, 0), pitch=0.0, squash=1.0, head=0.0, neck=0.0, face="side", lid=0.3, brow=0.0,
             look=P(0, 0), mouth="shut", ear=0.0, tail=0.0, sit=0.0, paws=None)
    p.update(kw)
    p["hip"] = P(*p["hip"])
    if p["paws"] is None:
        p["paws"] = standing(p["hip"], p["pitch"])
    return p


def _body(p):
    """Body space to world: x along the spine from the hip, y down; squash keeps his volume (shorter is wider)."""
    hip, sq = p["hip"], p["squash"]
    st = 1 / np.sqrt(sq)
    return lambda *pts: rot([hip + P(x * st, y * sq) for x, y in pts], hip, p["pitch"])


def pivot(p):
    """The top of the neck, where the head turns: for anything that follows the head (ears, a camera)."""
    return _body(p)((L + 20, -60 - p["neck"]))[0]


def _leg(top, paw, bones, bend, w_top, w_bot):
    """A leg as one soft outline, thick at the top and tapering to the paw, folded at the knee; then the paw."""
    k = two_bone(top, paw, *bones, bend)
    return smooth(_tube([top, k, paw], w_top, w_bot)[::2], 4), ellipse(paw[0] + 5, paw[1] - 6, 14, 7)


def parts(p):
    """The dog in drawing order, back to front: [(name, points, colour)], world pixels."""
    B = _body(p)
    out, later = [], []
    base = B((-30, -22))[0]                       # the tail: low, as an old dog carries it; swung by `tail`
    spine = rot([base, base + P(-20, -4), base + P(-38, -14), base + P(-50, -30)], base, p["tail"])
    out.append(("tail", _tube(spine, 13, 4), COAT))
    tops = {"hind": B((0, TOP))[0], "front": B((L, TOP))[0]}
    for side, shade in (("far", COAT_FAR), ("near", COAT)):   # legs hang behind the body: no creases where they join
        for end, bones, wt, wb, bend in (("hind", HIND, 30, 16, -1.0), ("front", FRONT, 24, 16, 1.0)):
            nm = f"{end}_{side}"
            leg, foot = _leg(tops[end] + (P(-5, -3) if side == "far" else P(0, 0)), p["paws"][nm], bones, bend, wt, wb)
            out.append((nm, leg, shade))
            (later if nm == "hind_near" and p["sit"] > 0.5 else out).append((nm + "_paw", foot, shade))
    pv = pivot(p)
    nb0, nb1 = B((L - 14, -26))[0], B((L + 22, 0))[0]
    out.append(("neck", smooth([nb0, pv + P(-24, -2), pv + P(14, -6), nb1], 6), COAT))
    out.append(("body", smooth(B((-38, -4), (-28, -28), (8, -36), (52, -30), (98, -38), (124, -14), (124, 16),
                                 (100, 36), (64, 30), (30, 24), (-4, 28), (-28, 18))), COAT))
    if p["sit"] > 0:                              # sitting or lying: the round haunch over the folded hind leg
        r = 36 * p["sit"]
        out.append(("haunch", ellipse(*B((6, 4))[0], r * 1.12, r, deg=p["pitch"] * 0.5), COAT))
    out += later
    u = pv - (nb0 + nb1) / 2                      # the collar: a band across the neck, its tag at the throat
    u /= np.linalg.norm(u) + 1e-9
    n = P(-u[1], u[0])
    c = (nb0 + nb1) / 2 + (pv - (nb0 + nb1) / 2) * 0.4
    out.append(("collar", smooth([c - n * 24 - u * 5, c + n * 24 - u * 5, c + n * 24 + u * 5, c - n * 24 + u * 5], 4), COLLAR))
    out.append(("tag", ellipse(*(c + n * 18 - u * 11), 5.5, 6.5, n=14), TAG))
    out += head(pv, p["pitch"] + p["head"], p)
    return out


def head(pv, angle, p):
    """The head about its pivot (the top of the neck). side: profile facing right. front: turned to us.
    The ears hang straight down whatever the head does (gravity); `ear` swings them."""
    def Hd(*pts):
        return rot([pv + P(x, y) for x, y in pts], pv, angle)

    lid, brow, ear, look, mouth = p["lid"], p["brow"], p["ear"], p["look"], p["mouth"]
    out = []
    if p["face"] == "front":
        for s in (-1, 1):                         # both ears hang either side of the face
            root = Hd((s * 34, -48))[0]
            e = smooth([root + P(s * x, y) for x, y in ((-4, -4), (14, 0), (22, 36), (16, 70), (2, 74), (-8, 44), (-10, 10))])
            out.append(("ear", rot(e, root, -s * ear), EAR))          # positive: both ears lift away from the face
        out.append(("skull", ellipse(*Hd((0, -28))[0], 44, 42, deg=angle), COAT))
        puff = mouth == "puff"                   # a sigh: the cheeks blow out, so the muzzle widens
        out.append(("snout", ellipse(*Hd((0, 6 if puff else 4))[0], 34 if puff else 28, 24 if puff else 22, deg=angle), COAT))
        out.append(("muzzle", ellipse(*Hd((0, 8 if puff else 6))[0], 29 if puff else 23, 19 if puff else 17, deg=angle), MUZZLE))
        for s in (-1, 1):
            out += _eye(Hd((s * 18, -32))[0], lid, look, -s * brow, angle, flip=s < 0)
        out.append(("nose", smooth(Hd((-11, -9), (11, -9), (6, 3), (-6, 3)), 5), INK))
        lip = ((-12, 12), (-5, 17), (0, 11), (5, 17), (12, 12)) if mouth != "smile" else ((-14, 9), (-6, 18), (0, 12), (6, 18), (14, 9))
        out.append(("mouth", spline(Hd(*lip), per=4), None))
        return _turning(out, pv, angle, p)
    out.append(("ear_far", smooth(Hd((-6, -58), (12, -66), (18, -52), (2, -50)), 4), EAR))
    jowl = 6 if mouth == "puff" else 0         # skull and snout one shape, so the grey reads as his own fur
    out.append(("skull", smooth(Hd((-30, -20), (-28, -50), (0, -68), (32, -60), (48, -44), (76, -35), (88, -22), (84, -6),
                                   (68, 2 + jowl), (42, 6 + jowl), (10, 6), (-18, 4))), COAT))
    out.append(("muzzle", smooth(Hd((50, -38), (75, -31), (83, -21), (80, -9), (67, -2 + jowl), (44, 1 + jowl), (35, -9),
                                    (39, -27))), MUZZLE))
    out.append(("nose", smooth(Hd((78, -38), (92, -33), (92, -21), (80, -19)), 5), INK))
    lip = ((84, -10), (68, -3), (52, -5)) + (((45, -13),) if mouth == "smile" else ())
    out.append(("mouth", spline(Hd(*lip), per=6), None))
    out += _eye(Hd((26, -40))[0], lid, look, brow, angle)
    root = Hd((-16, -56))[0]
    e = smooth([root + P(x, y) for x, y in ((-6, -4), (10, -4), (15, 24), (11, 52), (0, 60), (-11, 45), (-13, 14))])
    out.append(("ear", rot(e, root, ear), EAR))
    return _turning(out, pv, angle, p)


def _turning(out, pv, angle, p):
    """A head mid-turn is drawn narrower for a frame or two (p['turn'] under 1), every part of it alike, so the swap
    between side and front reads as a turn."""
    hs = p.get("turn", 1.0)
    if hs == 1.0:
        return out
    k = np.array([hs, 1 / np.sqrt(hs)])
    return [(n, rot(pv + (rot(q, pv, -angle) - pv) * k, pv, angle), c) for n, q, c in out]


def _eye(c, lid, look, brow, angle, flip=False):
    """An old dog's eye: dark, round, a glint, a heavy lid coming down over it (lid 0 open, 1 shut) and a white
    tufted eyebrow that tips with brow (-1 sad, inner end up; 1 cross)."""
    ex, ey = c
    lx, ly = look
    out = [("eye", ellipse(ex + lx * 3, ey + ly * 3, 7.5, 8.5), INK),
           ("glint", ellipse(ex + lx * 3 + 2.5, ey + ly * 3 - 3, 2.2, 2.2, n=10), WHITE)]
    if lid > 0.02:
        cover = ellipse(ex, ey, 11, 11.5)
        cover[:, 1] = np.minimum(cover[:, 1], ey - 10 + 19 * min(lid, 1.0))
        out.append(("lid", cover, COAT))
    s = -1 if flip else 1
    tuft = smooth([(ex - 8 * s, ey - 15), (ex, ey - 21), (ex + 9 * s, ey - 22), (ex + 16 * s, ey - 19),
                   (ex + 8 * s, ey - 15)], 5)
    out.append(("brow", rot(tuft, P(ex, ey - 18), angle * 0.3 + brow * 16), BROW))
    return out


PHASE = {"hind_far": 0.0, "front_far": 0.25, "hind_near": 0.5, "front_near": 0.75}   # a walk: one side, then the other
DUTY = 0.65                        # the share of each step a paw stays on the ground


def walk(x, ground, x0, stride=66.5, edges=(), lift=12.0):
    """A dog walking right with his hips at x, over a surface ground(x) (the world y under x), from x0 where the walk
    began. Each paw plants, stays while the body passes over it, then swings to its next place, hind then front of
    one side, then the other. No paw lands on a step's lip (any x in `edges`). Returns hip, pitch and paws for pose().
    ponytail: walks up or along only; a walk down needs the swing's height eased the other way."""
    def plant(nm, n):
        o = (L + (18.0 if "near" in nm else 8.0)) if "front" in nm else (6.0 if "near" in nm else -4.0)
        px = x0 + (n + DUTY / 2 - PHASE[nm]) * stride + o
        for e in edges:                           # the paw spans px - 9 to px + 19: keep all of it on one tread
            if e - 20 < px < e + 12:
                px = e - 20 if px < e - 4 else e + 12
        return P(px, ground(px))

    paws, sup = {}, {}
    for nm, ph in PHASE.items():
        c = (x - x0) / stride + ph
        n = np.floor(c)
        u, a = c - n, plant(nm, n)
        if u < DUTY:
            paws[nm], sup[nm] = a, a[1]
            continue
        b, w = plant(nm, n + 1), (u - DUTY) / (1 - DUTY)
        up = 0.3 if b[1] < a[1] - 1 else 0.0      # a step up: the paw rises clear of the lip before it reaches forward
        wx, wy = ease((w - up) / (1 - up)), ease(min(w / (1 - up * 1.6), 1.0), "out")
        paws[nm] = P(a[0] + (b[0] - a[0]) * wx, a[1] + (b[1] - a[1]) * wy - lift * np.sin(np.pi * w))
        sup[nm] = a[1] + (b[1] - a[1]) * w
    def height(a, b):                            # nearer the lower paw, so the leg on the lower step still reaches
        return 0.65 * max(sup[a], sup[b]) + 0.35 * min(sup[a], sup[b]) - STAND
    hip_y, chest_y = height("hind_far", "hind_near"), height("front_far", "front_near")
    for _ in range(4):                           # no leg longer than its bones: a stretched one reads as a stilt
        pitch = float(np.degrees(np.arcsin(np.clip((chest_y - hip_y) / L, -0.45, 0.45))))   # past 27 degrees he reads as rearing
        over = _overreach(dict(hip=P(x, hip_y), pitch=pitch, squash=1.0), paws)
        hip_y, chest_y = hip_y + max(over["hind"], 0.0), chest_y + max(over["front"], 0.0)
    pitch = float(np.degrees(np.arcsin(np.clip((chest_y - hip_y) / L, -0.45, 0.45))))
    return dict(hip=P(x, hip_y), pitch=pitch, paws=paws, head=-0.55 * pitch)   # he looks up the steps, not at the ceiling


def _overreach(p, paws, slack=0.97):
    """How far past its reach (pixels) the longest hind leg and the longest front leg are, the legs hung as parts()
    hangs them."""
    B = _body(p)
    return {end: max(float(np.hypot(*(paws[f"{end}_{s}"] - B((k, TOP))[0] - (P(-5, -3) if s == "far" else 0))))
                     for s in ("far", "near")) - slack * sum(bones)
            for end, bones, k in (("hind", HIND, 0.0), ("front", FRONT, L))}


def blink(t, at):
    """0 to 1 to 0: a lid coming down quickly and lifting slower, starting at `at`."""
    return key(t, [(at, 0.0), (at + 0.067, 1.0, "in"), (at + 0.1, 1.0), (at + 0.2, 0.0, "out")])


def steps_between(a, b, u, lift=14.0):
    """Paws from a to b by u (0 to 1), each a quick step (lifted, not slid), front first, one after another."""
    out = {}
    for i, nm in enumerate(("front_near", "front_far", "hind_near", "hind_far")):
        w = float(np.clip((u - i * 0.15) / 0.55, 0, 1))
        dist = float(np.hypot(*(b[nm] - a[nm])))
        out[nm] = a[nm] + (b[nm] - a[nm]) * ease(w) - P(0.0, lift * np.sin(np.pi * w) * min(dist / 20, 1))
    return out


def performer(acting, seconds, cuts=(), swaps=()):
    """pose_at(t): acting(t) (a pose) with the ears trailing the head and swinging past it (anim.Follow), and the
    head drawn narrower for a frame or two at each swap between side and front (`swaps`, seconds). The ears start
    afresh at each cut, so a new shot does not open on them swinging."""
    fps = 30
    bounds = [0.0, *sorted(cuts), seconds + 0.2]
    segs = []
    for s0, s1 in zip(bounds, bounds[1:]):
        ts = np.arange(s0, s1, 1 / (4 * fps))
        pv = np.array([[*pivot(a), a["pitch"] + a["head"]] for a in map(acting, ts)])
        fol = [Follow(lambda u, k=k, ts=ts, pv=pv: np.interp(u + ts[0], ts, pv[:, k]), s1 - s0, f=1.5, zeta=0.22)
               for k in range(3)]
        segs.append((s0, s1, ts, pv, fol))

    def pose_at(t):
        p = acting(t)
        s0, _, ts, pv, fol = next((s for s in segs if s[0] <= t < s[1]), segs[-1])
        swing = sum(g * (np.interp(t, ts, pv[:, k]) - fol[k](t - s0)) for k, g in enumerate((0.55, 0.5, 0.6)))
        p["ear"] = float(np.clip(swing, -40, 40)) + p.get("ear", 0.0)
        p["turn"] = 1 - 0.24 * max(0.0, 1 - min([abs(t - s) for s in swaps] + [1.0]) / 0.07)
        return p
    return pose_at


if __name__ == "__main__":
    # the checks: every part a real shape; sitting adds the haunch with the front legs able to reach the floor; the
    # front face has two ears; walking up four steps, no paw is ever below the surface under it, and a planted paw
    # never sits on a lip
    ps = parts(pose(hip=(300, 600)))
    assert {"body", "skull", "ear", "hind_near", "front_far_paw", "tail", "collar"} <= {n for n, _, _ in ps}
    assert all(len(pts) >= 3 and np.isfinite(pts).all() for _, pts, _ in ps)
    s = sitting(300, 700)
    assert "haunch" in [n for n, _, _ in parts(pose(**s))]
    top = chest_of(s["hip"], s["pitch"]) + P(0, TOP)
    assert np.hypot(*(s["paws"]["front_near"] - top)) <= FRONT[0] + FRONT[1] + 1
    assert sum(n == "ear" for n, _, _ in parts(pose(hip=(300, 600), face="front"))) == 2
    a = {n: q for n, q, _ in parts(pose(hip=(300, 600), face="front"))}
    b = {n: q for n, q, _ in parts(pose(hip=(300, 600), face="front", turn=0.8))}
    w = lambda q: np.ptp(q[:, 0])
    assert abs(w(b["skull"]) / w(a["skull"]) - 0.8) < 0.01      # mid-turn, the whole head narrows, the skull with it
    T, R = 66.5, 42.75
    def g(x):
        return -R * min(max(np.floor(x / T) + 1, 0), 4)
    for x in np.arange(-150, 200, 1.5):
        w = walk(x, g, -150, edges=[k * T for k in range(5)])
        for nm, q in w["paws"].items():
            assert q[1] <= g(q[0] + 19) + 0.5, (x, nm, q)       # the paw spans x - 9 to x + 19
    bed = lambda x: g(x) if x < 4 * T else -4 * R - 51.6       # and on up onto a bed above the top step
    for x0 in (-150.0, -145.0, -230.0):
        for x in np.arange(-84, 300, 1.0):
            w = walk(x, bed, x0, edges=[k * T for k in range(5)])
            assert max(_overreach(dict(hip=w["hip"], pitch=w["pitch"], squash=1.0), w["paws"], 1.0).values()) <= 0.5, (x0, x)
    act = lambda t: pose(hip=(0, 0), head=0.0 if t < 1.0 else 40.0)
    assert abs(performer(act, 2.0, cuts=[1.0])(1.0)["ear"]) < 1.0  # a new shot opens with the ears at rest
    assert abs(performer(act, 2.0)(1.1)["ear"]) > 5.0                # in one shot, a sudden head move swings them
    print("dog ok")
