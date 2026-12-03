"""A pencil and watercolour look, drawn in code, for Up Again's drawn films (piece stubborn-dog, 2026-12-03).

Nothing here is AI-made. Every line is a smooth curve through hand-set points, pushed a little off its path by a slow
wave, so it reads as drawn by hand; `boil` picks a new wave, so the same drawing redrawn on the next beat moves a hair
like a hand-drawn animation does. Colour is a wash laid a little off the lines, as a painter's fill is.

Use: page = Page(seed); page.wash(points, colour); page.ink(points); ...; page.image() is the frame (W x H, RGB).
Coordinates are frame pixels at W x H; drawing happens at SS times that and is shrunk at the end."""
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

SS = 2                                   # drawn at twice the size, shrunk once: smooth pencil edges
INK = (52, 46, 44)                       # a warm graphite
PAPER = (247, 244, 238)                  # the page colour of the Up Again site (--paper #F7F4EE)


def spline(pts, closed=False, per=14):
    """A Catmull-Rom curve through the points."""
    p = np.asarray(pts, float)
    if len(p) < 3:
        return np.vstack([np.linspace(p[0], p[-1], per * 2)])
    q = np.vstack([p[-1], p, p[0], p[1]]) if closed else np.vstack([p[0], p, p[-1]])
    t = np.linspace(0, 1, per, endpoint=False)[:, None]
    out = []
    for i in range(1, len(q) - 2):
        p0, p1, p2, p3 = q[i - 1], q[i], q[i + 1], q[i + 2]
        out.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2
                          + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(q[-2][None, :])
    return np.vstack(out)


def ellipse(cx, cy, rx, ry, rot=0.0, n=10):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    x, y = rx * np.cos(a), ry * np.sin(a)
    c, s = np.cos(np.radians(rot)), np.sin(np.radians(rot))
    return np.stack([cx + x * c - y * s, cy + x * s + y * c], 1)


def _normals(c):
    d = np.gradient(c, axis=0)
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)


class Page:
    def __init__(self, w, h, seed=0, boil=0, grain=None, view=None):
        self.w, self.h, self.seed, self.boil = w, h, seed, boil
        self.cx, self.cy, self.z = view if view else (w / 2, h / 2, 1.0)
        self.wash_layer = Image.new("RGB", (w * SS, h * SS), (255, 255, 255))
        self.ink_layer = Image.new("L", (w * SS, h * SS), 0)
        self.wd, self.idr = ImageDraw.Draw(self.wash_layer), ImageDraw.Draw(self.ink_layer)
        self.grain = grain
        self.n = 0                       # each call gets its own wave, the same one in every frame of a beat

    def tf(self, pts):
        """World to frame: the camera's centre goes to the middle of the frame, scaled by its zoom."""
        p = np.asarray(pts, float)
        return (p - (self.cx, self.cy)) * self.z + (self.w / 2, self.h / 2)

    def _rng(self, key=None):
        self.n += 1
        return np.random.default_rng(abs(hash((self.seed, self.boil, key if key is not None else self.n))) % 2 ** 32)

    def _wobble(self, c, amp, rng):
        """Push a curve off its path by a slow wave: the hand's own small error."""
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
        off = np.zeros(len(c))
        for lam in (260.0, 90.0, 37.0):
            off += rng.normal(0, amp * (lam / 260.0) ** 0.35) * np.sin(2 * np.pi * s / lam + rng.uniform(0, 6.3))
        return c + _normals(c) * off[:, None] + rng.normal(0, amp * 0.5, 2)

    def ink(self, pts, width=4.2, closed=False, amp=1.6, passes=2, key=None, smooth=True, alpha=235):
        """A pencil line through the points: tapered, a little uneven, drawn twice the way a sketch is."""
        rng = self._rng(key)
        base = self.tf(spline(pts, closed) if smooth else np.asarray(pts, float))
        width *= self.z ** 0.75
        if closed:
            base = np.vstack([base, base[:3]])
        for k in range(passes):
            c = self._wobble(base, amp * (1 if k == 0 else 1.7), rng)
            if not closed:                   # overshoot the ends a little, as a quick hand does
                u0, u1 = c[0] - c[1], c[-1] - c[-2]
                u0, u1 = u0 / (np.linalg.norm(u0) + 1e-9), u1 / (np.linalg.norm(u1) + 1e-9)
                c = np.vstack([c[0] + u0 * rng.uniform(0, 7), c, c[-1] + u1 * rng.uniform(0, 9)])
            m = len(c)
            u = np.linspace(0, 1, m)
            taper = np.clip(np.minimum(u, 1 - u) * (6 if closed else 5), 0.25, 1) if not closed else np.ones(m)
            press = 1 + 0.22 * np.sin(u * rng.uniform(3, 9) + rng.uniform(0, 6))
            wd = width * (1 if k == 0 else 0.45) * taper * press * SS
            n = _normals(c)
            left, right = c * SS + n * wd[:, None] / 2, c * SS - n * wd[:, None] / 2
            poly = [tuple(p) for p in np.vstack([left, right[::-1]])]
            self.idr.polygon(poly, fill=alpha if k == 0 else int(alpha * 0.55))

    def wash(self, pts, colour, closed=True, amp=3.0, shift=(4, 3), key=None, smooth=True, cover=True, edge_dark=0.9):
        """A flat watercolour fill, laid a little off the lines."""
        rng = self._rng(key)
        base = self.tf(spline(pts, closed) if smooth else np.asarray(pts, float))
        edge = self._wobble(base, amp, rng)
        c = edge + np.array(shift) * self.z + rng.normal(0, 1.2, 2)
        self.wd.polygon([tuple(p) for p in c * SS], fill=tuple(int(v) for v in colour))
        if edge_dark:                        # pigment pools where a wash dries, a darker rim
            rim = tuple(int(v * edge_dark) for v in colour)
            self.wd.line([tuple(p) for p in np.vstack([c, c[:1]]) * SS], fill=rim, width=int(5 * SS * self.z ** 0.75), joint="curve")
        if cover:                            # a thing in front hides the lines of what is behind it
            self.idr.polygon([tuple(p) for p in edge * SS], fill=0)

    def hatch(self, pts, angle=35, gap=11, width=2.2, key=None, alpha=150):
        """Short pencil strokes inside a shape: shade, or the grey of an old muzzle."""
        rng = self._rng(key)
        c = self.tf(spline(pts, True)) * SS
        gap *= self.z ** 0.75
        width *= self.z ** 0.75
        mask = Image.new("L", self.ink_layer.size, 0)
        ImageDraw.Draw(mask).polygon([tuple(p) for p in c], fill=255)
        x0, y0 = c.min(0)
        x1, y1 = c.max(0)
        tmp = Image.new("L", self.ink_layer.size, 0)
        td = ImageDraw.Draw(tmp)
        a = np.radians(angle)
        d = np.array([np.cos(a), np.sin(a)])
        nrm = np.array([-d[1], d[0]])
        ctr = np.array([(x0 + x1) / 2, (y0 + y1) / 2])
        half = np.hypot(x1 - x0, y1 - y0) / 2
        for o in np.arange(-half, half, gap * SS):
            jit = rng.normal(0, 2.0 * SS)
            p = ctr + nrm * (o + jit)
            a0, a1 = p - d * half * rng.uniform(0.8, 1.0), p + d * half * rng.uniform(0.8, 1.0)
            td.line([tuple(a0), tuple(a1)], fill=alpha, width=int(width * SS))
        self.ink_layer = ImageChops.lighter(self.ink_layer, ImageChops.multiply(tmp, mask))
        self.idr = ImageDraw.Draw(self.ink_layer)

    def dot(self, x, y, r, key=None):
        rng = self._rng(key)
        (x, y), r = self.tf([(x, y)])[0], r * self.z
        x, y = x + rng.normal(0, 0.6), y + rng.normal(0, 0.6)
        self.idr.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=240)

    def image(self):
        """The finished page: paper, the washes multiplied in, the graphite on top."""
        wash = self.wash_layer.filter(ImageFilter.GaussianBlur(1.2 * SS)).resize((self.w, self.h), Image.LANCZOS)
        ink = self.ink_layer.filter(ImageFilter.GaussianBlur(0.5 * SS)).resize((self.w, self.h), Image.LANCZOS)
        paper = np.empty((self.h, self.w, 3), np.float32)
        paper[:] = np.array(PAPER, np.float32) / 255
        if self.grain is not None:
            paper *= self.grain[..., None]
        w = np.asarray(wash, np.float32) / 255
        if self.grain is not None:
            w = 1 - (1 - w) * granulation(self.w, self.h)[..., None]
        out = paper * w
        if self.grain is not None:                       # pigment pools in the paper's tooth
            out *= (0.94 + 0.06 * self.grain[..., None])
        a = (np.asarray(ink, np.float32) / 255)[..., None]
        out = out * (1 - a) + (np.array(INK, np.float32) / 255) * a
        return (np.clip(out, 0, 1) * 255).astype(np.uint8)


def paper_grain(w, h, seed=7):
    """The paper's tooth: fixed for the whole film (paper does not boil)."""
    rng = np.random.default_rng(seed)
    g = rng.normal(0, 1, (h // 2, w // 2)).astype(np.float32)
    g = np.asarray(Image.fromarray(((g * 0.5 + 0.5).clip(0, 1) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
    fine = rng.normal(0, 1, (h, w)).astype(np.float32)
    return np.clip(0.975 + 0.03 * (g - 0.5) + 0.012 * fine, 0.9, 1.0)


_GRAN = {}


def granulation(w, h, seed=5):
    """How much pigment each spot of the page takes: blotchy at two sizes, like watercolour on cold-press paper."""
    if (w, h) not in _GRAN:
        rng = np.random.default_rng(seed)
        out = np.ones((h, w), np.float32)
        for cell, amt in ((90, 0.10), (22, 0.07), (5, 0.05)):
            g = rng.normal(0, 1, (h // cell + 2, w // cell + 2)).astype(np.float32)
            g = np.asarray(Image.fromarray(((g * 0.25 + 0.5).clip(0, 1) * 255).astype(np.uint8)).resize((w + 2 * cell, h + 2 * cell), Image.BICUBIC), np.float32)[cell:cell + h, cell:cell + w] / 255
            out += (g - 0.5) * 2 * amt
        _GRAN[(w, h)] = np.clip(out, 0.75, 1.2)
    return _GRAN[(w, h)]
