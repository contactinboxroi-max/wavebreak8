"""Motion for Up Again's drawn films: timing, follow-through and a camera, shared by every film (2026-12-04).

Written after the owner asked to "get better at code animation first" (2026-12-04). The films before this one
moved every part smoothly on every frame and stopped every part at once, which reads as a puppet. The fixes are the
classic ones (Thomas and Johnston, The Illusion of Life, 1981), here as small tools:

    key(t, keys)       pose to pose: a value moved between held keys, each move with its own ease
    ease(x, how)       slow in and slow out, an overshoot that settles, or an anticipation that winds up first
    on(t, n)           animate on twos or threes: the drawing is held n frames (the camera still moves every frame)
    Follow             follow-through: ears, tail and jowls trail their driver and settle after it stops
    Camera             a push-in and a pan, with parallax: far layers move less than near ones

Nothing here draws. A film draws its own pictures with these numbers (sketch.py or a style of its own).
The scan of tools, skills and repos behind this (what was checked, ranked, and left out): research/findings/2026-12-04-q-0197.md."""
import numpy as np

FPS = 30


def ease(x, how="io"):
    """x from 0 to 1, shaped. io: slow out and slow in. out: fast start, soft landing. in: soft start, fast end.
    back: passes the target and settles (a flop, a head snapping round). wind: dips the other way first (anticipation)."""
    x = min(max(float(x), 0.0), 1.0)
    if how == "lin":
        return x
    if how == "in":
        return x ** 3
    if how == "out":
        return 1 - (1 - x) ** 3
    if how == "back":                    # overshoots by about 10%, then settles
        c = 1.70158
        return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
    if how == "wind":                    # dips about 10% the wrong way, then goes
        c = 1.70158
        return (c + 1) * x ** 3 - c * x ** 2
    return 3 * x * x - 2 * x ** 3       # io


def mix(a, b, u):
    """a to b by u: numbers and arrays in between, dicts key by key, anything else (a word such as a face) switches
    halfway, as a drawn swap does."""
    if isinstance(a, dict):
        return {k: mix(a[k], b[k], u) for k in a}
    if isinstance(a, str) or a is None:
        return a if u < 0.5 else b
    if isinstance(a, (tuple, list, np.ndarray)):
        a = np.asarray(a, float)
        return a + (np.asarray(b, float) - a) * u
    return a + (b - a) * u


def key(t, keys):
    """keys: [(time, value), (time, value, how), ...] in time order; a key's `how` shapes the move INTO it.
    Before the first key and after the last the value is held. Values: numbers, arrays, dicts of them (a pose)."""
    if t <= keys[0][0]:
        return keys[0][1]
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            return mix(a[1], b[1], ease((t - a[0]) / max(b[0] - a[0], 1e-9), b[2] if len(b) > 2 else "io"))
    return keys[-1][1]


def on(t, n=2):
    """The time of the drawing on screen at t, when drawings are held n frames each."""
    return np.floor(t * FPS / n) * n / FPS


class Follow:
    """A loose part that lags its driver and swings past it before it settles: an ear after the head turns.

    drive(t) gives the driver's value (an angle, say); the follower is a damped spring pulled toward it, run once over
    the whole film so any frame can be asked for in any order. stiff: how hard it is pulled (higher, quicker);
    The second order system from t3ssel8r's "Giving Personality to Procedural Animations using Math" (the maths
    only, written here): f how quick (cycles a second), zeta how fast the swing dies (1 no swing, lower swings
    more), r how it starts (0 slow and late, 1 at once, above 1 overshoots at the start, below 0 winds up the
    other way first: anticipation for free)."""

    def __init__(self, drive, seconds, f=2.0, zeta=0.4, r=0.0):
        n = int(seconds * FPS) + 2
        k1 = zeta / (np.pi * f)
        k2 = 1 / (2 * np.pi * f) ** 2
        k3 = r * zeta / (2 * np.pi * f)
        h = 1.0 / FPS / 4                               # 4 small steps a frame keep it steady
        k2 = max(k2, h * h / 2 + h * k1 / 2, h * k1)
        x_prev = y = float(drive(0.0))
        v = 0.0
        self.out = np.empty(n)
        for i in range(n):
            for j in range(1, 5):
                x = float(drive((i - 1 + j / 4) / FPS)) if i else y
                xd = (x - x_prev) / h
                x_prev = x
                y += h * v
                v += h * (x + k3 * xd - y - k1 * v) / k2
            self.out[i] = y

    def __call__(self, t):
        i = min(max(t * FPS, 0), len(self.out) - 1)
        i0 = int(i)
        i1 = min(i0 + 1, len(self.out) - 1)
        return self.out[i0] + (self.out[i1] - self.out[i0]) * (i - i0)


class Camera:
    """Where the camera looks (cx, cy in world pixels) and how close (zoom), as functions of time.
    to_frame(pts, t, depth): depth 1 is the dog's plane; 0.5 a wall that moves half as much; 0 the sky, fixed.
    A far layer is laid out as seen from `home` (default: where the camera starts) and moves less as it leaves."""

    def __init__(self, w, h, cx, cy, zoom, home=None):
        self.w, self.h, self.cx, self.cy, self.zoom = w, h, cx, cy, zoom
        self.home = np.array(home if home is not None else (cx(0.0), cy(0.0)), float)

    def at(self, t, depth=1.0):
        cx, cy, z = self.cx(t), self.cy(t), self.zoom(t)
        z = 1 + (z - 1) * depth
        return cx, cy, z

    def to_frame(self, pts, t, depth=1.0):
        cx, cy, z = self.at(t, depth)
        p = np.asarray(pts, float)
        # a far layer follows only part of the camera's move away from home
        return (p - (self.home + (np.array([cx, cy]) - self.home) * depth)) * z + (self.w / 2, self.h / 2)


def two_bone(hip, paw, l1, l2, bend=1.0):
    """The knee of a two part leg from hip to paw (2D inverse kinematics). bend 1 or -1 picks which way it folds."""
    hip, paw = np.asarray(hip, float), np.asarray(paw, float)
    d = paw - hip
    dist = float(np.hypot(*d)) + 1e-6
    if dist >= l1 + l2:
        return hip + d * (l1 / (l1 + l2))
    a = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
    h = np.sqrt(max(l1 * l1 - a * a, 0.0))
    return hip + d * (a / dist) + np.array([-d[1], d[0]]) / dist * h * bend


def rot(pts, c, deg):
    """Points turned by deg degrees about c (screen y points down, so positive turns clockwise on screen)."""
    a = np.radians(deg)
    m = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    p = np.asarray(pts, float) - c
    return p @ m.T + c


if __name__ == "__main__":
    # the checks: eases end where they should, back overshoots, wind dips, keys hold at both ends, a spring settles
    assert abs(ease(0, "back")) < 1e-9 and abs(ease(1, "back") - 1) < 1e-9 and max(ease(x / 100, "back") for x in range(101)) > 1.05
    assert min(ease(x / 100, "wind") for x in range(101)) < -0.05
    ks = [(1.0, 0.0), (2.0, 10.0, "io")]
    assert key(0.0, ks) == 0 and key(3.0, ks) == 10 and abs(key(1.5, ks) - 5) < 1e-9
    m = mix({"a": 0.0, "face": "side", "p": np.zeros(2)}, {"a": 4.0, "face": "front", "p": np.ones(2)}, 0.75)
    assert m["a"] == 3 and m["face"] == "front" and np.allclose(m["p"], 0.75)
    assert on(0.05, 2) == on(0.0, 2) and on(0.07, 2) > on(0.0, 2)
    f = Follow(lambda t: 0.0 if t < 0.5 else 30.0, 3.0, f=2.0, zeta=0.3)
    assert f(0.4) == 0 and max(f.out) > 31 and abs(f(2.9) - 30) < 0.5           # it swings past 30 and settles there
    g = Follow(lambda t: key(t, [(0.5, 0.0), (1.0, 30.0)]), 3.0, f=2.0, zeta=0.6, r=-1.5)
    assert min(g.out) < -0.5 and abs(g(2.9) - 30) < 0.5                          # r below 0: it dips the other way first
    k = two_bone((0, 0), (0, 100), 60, 60, 1)
    assert abs(np.hypot(*k) - 60) < 1e-6 and abs(np.hypot(k[0], k[1] - 100) - 60) < 1e-6
    cam = Camera(1080, 1920, lambda t: 540 + 100 * t, lambda t: 960, lambda t: 1.5)
    assert np.allclose(cam.to_frame([(540, 960)], 0, 1.0), [(540, 960)]) and np.allclose(cam.to_frame([(0, 0)], 0, 0.0), [(0, 0)])
    assert np.allclose(cam.to_frame([(640, 960)], 1, 1.0), [(540, 960)]) and np.allclose(cam.to_frame([(590, 960)], 1, 0.5), [(540, 960)])
    print("anim ok")
