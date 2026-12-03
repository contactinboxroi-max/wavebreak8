"""A pencil and watercolour look, drawn in code, for Up Again's drawn films (piece stubborn-dog, 2026-12-03).

Nothing here is AI-made. Every line is a smooth curve through hand-set points, pushed a little off its path by a slow
wave, so it reads as drawn by hand; `boil` picks a new wave, so the same drawing redrawn on the next beat moves a hair
like a hand-drawn animation does. Colour is a wash laid a little off the lines, as a painter's fill is.

The loose hand (refined 2026-12-03, at the owner's yes to "keep the look, change how it's drawn"): lines swell and thin
with the hand's pressure and lift off the page in places; straight edges are drawn one at a time and cross at the
corners, as a hand draws a box; each thing has its own coloured pencil (`page.pen`); the wash spills past the lines
and dries unevenly, darker in one place and paler in another.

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


def densify(pts, step=10.0, closed=False):
    """Straight segments cut into short ones, so the hand's wave can bend them: no ruler lines."""
    p = np.asarray(pts, float)
    if closed:
        p = np.vstack([p, p[:1]])
    out = [p[0]]
    for a, b in zip(p[:-1], p[1:]):
        n = max(1, int(np.linalg.norm(b - a) / step))
        out.extend(a + (b - a) * (np.arange(1, n + 1) / n)[:, None])
    out = np.array(out)
    return out[:-1] if closed else out


def ellipse(cx, cy, rx, ry, rot=0.0, n=10):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    x, y = rx * np.cos(a), ry * np.sin(a)
    c, s = np.cos(np.radians(rot)), np.sin(np.radians(rot))
    return np.stack([cx + x * c - y * s, cy + x * s + y * c], 1)


def _normals(c):
    d = np.gradient(c, axis=0)
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)


def _arclen(c):
    return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])


class Page:
    def __init__(self, w, h, seed=0, boil=0, grain=None, view=None):
        self.w, self.h, self.seed, self.boil = w, h, seed, boil
        view = view if view else (w / 2, h / 2, 1.0)
        self.cx, self.cy, self.z = view[:3]
        self.roll = np.radians(view[3]) if len(view) > 3 else 0.0      # a tilted camera, in degrees
        self.wash_layer = Image.new("RGB", (w * SS, h * SS), (255, 255, 255))
        self.ink_layer = Image.new("L", (w * SS, h * SS), 0)
        self.ink_col = Image.new("RGB", (w * SS, h * SS), INK)
        self.wd, self.idr, self.icd = ImageDraw.Draw(self.wash_layer), ImageDraw.Draw(self.ink_layer), ImageDraw.Draw(self.ink_col)
        self.grain = grain
        self.pen = INK                   # the coloured pencil in hand; each thing in a scene picks its own
        self.n = 0                       # each call gets its own wave, the same one in every frame of a beat

    def tf(self, pts):
        """World to frame: the camera's centre goes to the middle of the frame, scaled by its zoom."""
        p = (np.asarray(pts, float) - (self.cx, self.cy)) * self.z
        if self.roll:
            c, s = np.cos(self.roll), np.sin(self.roll)
            p = p @ np.array([[c, s], [-s, c]])
        return p + (self.w / 2, self.h / 2)

    def _rng(self, key=None):
        self.n += 1
        return np.random.default_rng(abs(hash((self.seed, self.boil, key if key is not None else self.n))) % 2 ** 32)

    def _still_rng(self, tag):
        """A choice that does not boil: the same in every drawing (where the paint pooled, where the pencil lifted)."""
        return np.random.default_rng(abs(hash((self.seed, tag, self.n))) % 2 ** 32)

    def _box(self, poly, pad=2):
        x0, y0 = np.floor(poly.min(0)).astype(int) - pad
        x1, y1 = np.ceil(poly.max(0)).astype(int) + pad
        W2, H2 = self.ink_layer.size
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W2), min(y1, H2)
        return (int(x0), int(y0), int(x1), int(y1)) if x1 > x0 + 1 and y1 > y0 + 1 else None

    def _wobble(self, c, amp, rng):
        """Push a curve off its path by a slow wave: the hand's own small error."""
        s = _arclen(c)
        off = np.zeros(len(c))
        for lam in (260.0, 90.0, 37.0):
            off += rng.normal(0, amp * (lam / 260.0) ** 0.35) * np.sin(2 * np.pi * s / lam + rng.uniform(0, 6.3))
        return c + _normals(c) * off[:, None] + rng.normal(0, amp * 0.5, 2)

    def _stroke(self, c, wd, alpha, colour):
        """One pass of the pencil along c (frame pixels), wd wide at each point (drawing pixels)."""
        if len(c) < 2:
            return
        n = _normals(c)
        poly = np.vstack([c * SS + n * wd[:, None] / 2, (c * SS - n * wd[:, None] / 2)[::-1]])
        box = self._box(poly)
        if box is None:
            return
        tmp = Image.new("L", (box[2] - box[0], box[3] - box[1]), 0)
        ImageDraw.Draw(tmp).polygon([tuple(p) for p in poly - box[:2]], fill=int(alpha))
        self.ink_layer.paste(ImageChops.lighter(self.ink_layer.crop(box), tmp), box)     # graphite builds up, never thins
        self.ink_col.paste(tuple(int(v) for v in colour), box, tmp.point(lambda v: 255 if v else 0))

    def ink(self, pts, width=4.2, closed=False, amp=1.6, passes=2, key=None, smooth=True, alpha=235, colour=None,
            breaks=1.0, corners=True):
        """A pencil line through the points: it swells and thins with the hand, lifts off in places (breaks), and is
        gone over a second time, lighter and looser. A box's straight edges are drawn one by one and cross at the
        corners (corners)."""
        colour = colour or self.pen
        p = np.asarray(pts, float)
        if not smooth and corners and len(p) > 2:
            seg = np.linalg.norm(np.diff(np.vstack([p, p[:1]]) if closed else p, axis=0), axis=1)
            if seg.min() > 24:
                for i in range(len(seg)):
                    a, b = p[i], p[(i + 1) % len(p)]
                    self.ink([a, b], width, False, amp, passes, None, False, alpha, colour, breaks, False)
                return
        rng = self._rng(key)
        still = self._still_rng(1)
        base = self.tf(spline(p, closed) if smooth else densify(p, 10, closed))
        z = self.z
        width *= z ** 0.75
        if closed:
            base = np.vstack([base, base[1:4]])
        s = _arclen(base)
        L = s[-1]
        keep = np.ones(len(base), bool)                      # where the pencil lifts: the same places every drawing
        if breaks and L > 70 * z:
            for _ in range(still.poisson(breaks * L / (420 * z))):
                g0 = still.uniform(0.12, 0.88) * L
                g = still.uniform(7, 18) * z
                keep &= ~((s > g0 - g / 2) & (s < g0 + g / 2))
        for k in range(passes):
            c = self._wobble(base, amp * (1 if k == 0 else 2.3), rng)
            kp = keep.copy()
            if not closed:                   # overshoot the ends, as a quick hand does
                u0, u1 = c[0] - c[1], c[-1] - c[-2]
                u0, u1 = u0 / (np.linalg.norm(u0) + 1e-9), u1 / (np.linalg.norm(u1) + 1e-9)
                c = np.vstack([c[0] + u0 * rng.uniform(2, 11) * z, c, c[-1] + u1 * rng.uniform(3, 13) * z])
                kp = np.concatenate([[True], kp, [True]])
            idx = np.flatnonzero(kp)
            runs = np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1) if len(idx) else []
            whole = closed and len(runs) == 1 and len(runs[0]) == len(c)
            for r in runs:
                if len(r) < 3:
                    continue
                cr = c[r]
                sr = _arclen(cr)
                lr = sr[-1]
                taper = np.ones(len(cr)) if whole else np.clip(np.minimum(sr, lr - sr) / (16 * z) + 0.15, 0.15, 1)
                u = sr / (lr + 1e-9)
                press = (1 + 0.36 * np.sin(u * rng.uniform(2, 5) * np.pi + rng.uniform(0, 6.3))
                         + 0.12 * np.sin(u * rng.uniform(9, 16) + rng.uniform(0, 6.3)))
                wd = width * (1 if k == 0 else 0.42) * taper * np.clip(press, 0.45, 1.6) * SS
                self._stroke(cr, wd, alpha if k == 0 else alpha * 0.5, colour)

    def wash(self, pts, colour, closed=True, amp=4.0, shift=(8, 6), key=None, smooth=True, cover=True, edge_dark=0.9,
             bloom=True):
        """A watercolour fill laid off the lines (it spills past them), darker where it pooled at the rim and in a
        patch inside, paler where the brush ran dry."""
        rng = self._rng(key)
        p = np.asarray(pts, float)
        base = self.tf(spline(p, closed) if smooth else densify(p, 12, closed))
        edge = self._wobble(base, amp * 0.4, rng)
        c = self._wobble(base, amp, rng) + np.array(shift) * self.z + rng.normal(0, 1.2, 2)
        colour = tuple(int(v) for v in colour)
        self.wd.polygon([tuple(q) for q in c * SS], fill=colour)
        box = self._box(c * SS) if bloom else None
        if box is not None:
            still = self._still_rng(2)
            bw, bh = box[2] - box[0], box[3] - box[1]
            shape = Image.new("L", (bw, bh), 0)
            ImageDraw.Draw(shape).polygon([tuple(q) for q in c * SS - box[:2]], fill=255)
            sw, sh = max(bw // 8, 2), max(bh // 8, 2)
            for tone, k in ((0.84, 0.55), (None, 0.45)):            # a pooled patch, then a dry, paler one
                blob = Image.new("L", (sw, sh), 0)
                cx, cy = still.uniform(0.2, 0.8) * sw, still.uniform(0.2, 0.8) * sh
                rx, ry = still.uniform(0.2, 0.45) * sw, still.uniform(0.2, 0.45) * sh
                ImageDraw.Draw(blob).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=int(255 * k))
                blob = blob.filter(ImageFilter.GaussianBlur(max(min(sw, sh) * 0.18, 1))).resize((bw, bh), Image.BICUBIC)
                tint = tuple(int(v * tone) for v in colour) if tone else tuple(int(v + (255 - v) * 0.45) for v in colour)
                self.wash_layer.paste(tint, box, ImageChops.multiply(shape, blob))
        if edge_dark:                        # pigment pools where a wash dries, a darker rim
            rim = tuple(int(v * edge_dark) for v in colour)
            self.wd.line([tuple(q) for q in np.vstack([c, c[:1]]) * SS], fill=rim, width=int(5 * SS * self.z ** 0.75), joint="curve")
        if cover:                            # a thing in front hides the lines of what is behind it
            self.idr.polygon([tuple(q) for q in edge * SS], fill=0)

    def hatch(self, pts, angle=35, gap=11, width=2.2, key=None, alpha=150, colour=None):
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
        strokes = ImageChops.multiply(tmp, mask)
        self.ink_layer = ImageChops.lighter(self.ink_layer, strokes)
        self.ink_col.paste(tuple(colour or self.pen), (0, 0), strokes.point(lambda v: 255 if v else 0))
        self.idr = ImageDraw.Draw(self.ink_layer)

    def dot(self, x, y, r, key=None, colour=None):
        rng = self._rng(key)
        (x, y), r = self.tf([(x, y)])[0], r * self.z
        x, y = x + rng.normal(0, 0.6), y + rng.normal(0, 0.6)
        box = [(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS]
        self.idr.ellipse(box, fill=240)
        self.icd.ellipse(box, fill=tuple(colour or (40, 32, 30)))

    def erase(self, x, y, r):
        """Lift the graphite off a small spot: the light caught in an eye."""
        (x, y), r = self.tf([(x, y)])[0], r * self.z
        self.idr.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=0)

    def image(self):
        """The finished page: paper, the washes multiplied in, the coloured pencil on top."""
        wash = self.wash_layer.filter(ImageFilter.GaussianBlur(1.2 * SS)).resize((self.w, self.h), Image.LANCZOS)
        ink = self.ink_layer.filter(ImageFilter.GaussianBlur(0.5 * SS)).resize((self.w, self.h), Image.LANCZOS)
        col = np.asarray(self.ink_col.resize((self.w, self.h), Image.LANCZOS), np.float32) / 255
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
        if self.grain is not None:                       # pencil skips over the paper's tooth
            a = a * (0.82 + 0.18 * granulation(self.w, self.h)[..., None] / 1.2)
        out = out * (1 - a) + col * a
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
