"""foot-of-the-bed (P1 of the source by stage brief, stage 1): an old dog asleep at the foot of a bed, years going by.

The piece: experts/brands/up-again/pieces/foot-of-the-bed/ (its idea, chain and shots files). Drawn in the shared ink
look (ink.py) with the shared dog (dog.py) and motion (anim.py). One shot, no cut until the end card.

    A  0.0  first frame: the old dog asleep at the foot of the bed, a little grey on his muzzle; the words "He picked this
            spot years ago." are already on it and fade out from 3.6 s.
    B  0.9  one continuous move of the camera while the window sun and moon cross three and a bit times and the blanket changes at
            each night: years go by, he does not move.
    C  4.2  the camera comes in on his face: the grey spreads over his muzzle and his brows go white.
    D  5.5  a hand comes in from the right and rests on his head; he opens one eye and closes it. "Still his spot."
    END 7.2 the account's handle on paper, nothing else.

    python reel_foot_of_the_bed.py              the film, its sheet and the check (the piece's stages 1 to 3 must be done)
    python reel_foot_of_the_bed.py --at 0 3.1   stills of those moments, in the scratch folder named by OUT"""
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
from anim import Camera, ease, key, mix, on  # noqa: E402
from studio import FPS, H, W, Sound, caption  # noqa: E402

OUT = Path(os.environ.get("WB8_SCRATCH", tempfile.gettempdir())) / "anim" / "foot-of-the-bed"
FIRST = ["He picked this spot", "years ago."]      # on screen from the first frame, gone before the payoff line
LINE = "Still his spot."
HANDLE = "@upagaindogs"
FOOT = 30.0
XD = 150.0                               # where his hips are, on the bed, a little in from its foot
T_HAND, T_WORDS, T_END, END = 5.35, 5.9, 7.2, 8.8
T_FIRST_OUT = 3.6                        # the first line starts to fade here and is gone 0.5 s later
CUTS = [T_END]
MAT = ink.TOP + 1.5 * ink.D[1]           # the mattress top, under him

# the blankets, one for each year: the side in shade and the top in the light
BLANKETS = [((52, 66, 90), (64, 80, 107)), ((150, 74, 66), (176, 96, 84)), ((100, 130, 110), (122, 152, 132)),
            ((112, 76, 100), (138, 98, 124))]
SKY_AT = [(0.0, (244, 206, 176)), (0.12, (206, 226, 242)), (0.30, (172, 207, 236)), (0.42, (236, 176, 124)),
          (0.52, (128, 96, 112)), (0.62, (46, 58, 84)), (0.85, (46, 58, 84)), (0.95, (150, 128, 150)), (1.0, (244, 206, 176))]
TINT_AT = [(0.0, (1.0, 0.965, 0.92)), (0.15, (1.0, 1.0, 1.0)), (0.35, (1.0, 0.995, 0.97)), (0.45, (1.0, 0.93, 0.84)),
           (0.58, (0.80, 0.84, 0.95)), (0.85, (0.80, 0.84, 0.95)), (0.95, (0.95, 0.93, 0.93)), (1.0, (1.0, 0.965, 0.92))]
GREY_MUZZLE, TAN_MUZZLE = (214, 210, 202), (214, 174, 124)
TAN_BROW, WHITE_BROW = (226, 190, 140), (250, 248, 242)


def table(f, rows):
    xs = [r[0] for r in rows]
    return tuple(float(np.interp(f, xs, [r[1][k] for r in rows])) for k in range(len(rows[0][1])))


def phase(t):
    """Days gone by since the first frame: three and a bit, going quickest in the middle."""
    return key(t, [(0.0, 0.02), (0.9, 0.07), (4.2, 3.42, "io")])


def grey(t):
    """How grey his muzzle and brows are, 0 to 1."""
    return key(t, [(0.0, 0.38), (3.0, 0.5), (5.2, 1.0, "io")])


def blanket(t):
    p = phase(t)
    idx = sum(ease((p - (n + 0.62)) / 0.22, "io") for n in range(3))
    i = min(int(idx), 2)
    return [tuple(mix(np.array(a), np.array(b), idx - i)) for a, b in zip(BLANKETS[i], BLANKETS[i + 1])]


def room(t):
    """The room at time t: the window's sky and its sun or moon, and the bed with this year's blanket."""
    f = phase(t) % 1.0
    sky = table(f, SKY_AT)
    day = f < 0.5
    u = (f if day else f - 0.5) / 0.5
    out = []
    for name, pts, fill, depth, edge in ink.backdrop():
        if name == "sky":
            fill = tuple(int(v) for v in sky)
        elif name == "moon":
            x0, x1, y1 = 230 + 28, 450 - 28, -620 - 30
            c = np.array([x0 + u * (x1 - x0), y1 - 175 * np.sin(np.pi * u)])
            show = float(np.clip(np.sin(np.pi * u) * 4, 0, 1))
            body = (252, 214, 118) if day else (246, 238, 204)
            fill = tuple(int(a + (b - a) * show) for a, b in zip(sky, body))
            pts = dog.ellipse(c[0], c[1], 24, 24)
        out.append(("sky" if name == "moon" else name, pts, fill, depth, edge))
    side, top = blanket(t)
    for name, pts, fill, depth, edge in ink.bed(foot=FOOT):
        if name == "blanket":
            fill = tuple(int(v) for v in side)
        elif name == "blanket_top":
            fill = tuple(int(v) for v in top)
        out.append((name, pts, fill, depth, edge))
    return out


# ---- him: asleep, at the foot of the bed, in the same place all the way through ----
LYING = dog.lying(XD, MAT)


def breath(t):
    return 0.016 * np.sin(2 * np.pi * t / 2.6)


def acting(t):
    """Lying with his chin on his paws, breathing slowly; the hand lands, he opens one eye, then shuts it."""
    lid = 0.97
    head = 24.0
    tail = 20.0
    if t >= T_HAND:
        u = t - T_HAND
        head = 24.0 + key(u, [(0.0, 0.0), (0.45, 0.0), (0.6, 3.5, "out"), (0.9, 2.0)])
        lid = key(u, [(0.0, 0.97), (0.5, 0.97), (0.75, 0.62, "io"), (1.25, 0.6), (1.6, 0.93, "io")])
        tail = 20.0 + 12 * np.sin(np.pi * np.clip((u - 0.85) / 0.7, 0, 1))
    return dog.pose(**{**LYING, "head": head}, lid=lid, look=dog.P(0.5, 0.5), brow=-0.3, squash=1 + breath(t), tail=tail)


pose_at = dog.performer(acting, T_END)


def dog_in_time(t, td):
    """His shapes with the grey of his muzzle and brows for this moment."""
    g = grey(td)
    out = []
    for name, pts, fill, depth, edge in ink.dog_shapes(pose_at(td)):
        if name == "dog_muzzle":
            fill = tuple(int(a + (b - a) * g) for a, b in zip(TAN_MUZZLE, GREY_MUZZLE))
        elif name == "dog_brow":
            fill = tuple(int(a + (b - a) * g) for a, b in zip(TAN_BROW, WHITE_BROW))
        out.append((name, pts, fill, depth, edge))
    return out


def head_top():
    """Where the top of his skull is, in the world, once his head has settled under the hand."""
    p = acting(T_HAND + 1.0)
    sk = [q for n, q, _ in dog.parts(p) if n == "skull"][0] + (ink.OFF_X, 0.0)
    return sk[np.argmin(sk[:, 1])] + (0.0, 6.0)


def hand(t):
    """A forearm in a sleeve from the right, down to a hand lying on his head."""
    top = head_top()
    u = ease((t - T_HAND + 0.75) / 0.9, "out")
    away = (1 - u) * 330.0
    end = top + (22.0, -14.0) + (away, -away * 0.35)                       # the wrist, above and behind the skull
    pts = [end + (300.0, -170.0), end + (170.0, -110.0), end + (60.0, -38.0), end]
    shapes = ink.arm(pts, width=44, wrist=30, thumb=-1, sleeve=0.5)
    out = []
    for name, q, fill, depth, edge in shapes:
        if name in ("her_hand", "her_finger"):
            q = end + (np.asarray(q) - end) * 1.55
        out.append((name, q, fill, depth, edge))
    return out


def shapes(td):
    s = room(td) + dog_in_time(td, td)
    if td > T_HAND - 0.8:
        s += hand(td)
    return s


# ---- the camera: wide on the bed while the days go, then in on his face, then on his face and the hand ----
def cam_x(t):
    return key(t, [(0.0, 250.0), (3.9, 258.0, "io"), (5.0, 312.0, "io"), (T_END, 322.0)])


def cam_y(t):
    return key(t, [(0.0, -436.0), (3.9, -430.0, "io"), (5.0, -335.0, "io"), (T_END, -330.0)])


def zoom(t):
    return key(t, [(0.0, 2.0), (3.9, 2.05, "io"), (5.0, 2.6, "io"), (T_END, 2.7)])


CAM = Camera(W, H, cam_x, cam_y, zoom)


def tint(im, f):
    r, g, b = table(f, TINT_AT)
    a = np.asarray(im, np.float32) * (r, g, b)
    return a.clip(0, 255).astype(np.uint8)


def end_card(tau):
    from sketch import paper_grain
    page = np.empty((H, W, 3), np.float32)
    page[:] = np.array(ink.PAPER, np.float32) * ink.GRAIN[..., None]
    im = Image.fromarray(page.astype(np.uint8)).convert("RGBA")
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a = ease(tau / 0.4)
    caption(over, HANDLE, 700, size=84, fill=ink.INK, edge=False, alpha=a)
    return Image.alpha_composite(im, over).convert("RGB")


def frame(t):
    if t >= T_END:
        return ink.finish(end_card(t - T_END), t)
    td = max(on(t, 2), 0.0)
    k = int(round(on(t, 2) * FPS))
    im = ink.draw(shapes(td), CAM, t, k)
    im = Image.fromarray(tint(im, phase(td) % 1.0)).convert("RGBA")
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a1 = 1 - ease((t - T_FIRST_OUT) / 0.5)
    if a1 > 0:
        caption(over, FIRST[0], 760, size=76, x=130, alpha=a1)
        caption(over, FIRST[1], 850, size=76, x=130, alpha=a1)
    if t > T_WORDS:
        caption(over, LINE, 400, size=76, x=130, alpha=ease((t - T_WORDS) / 0.4))
    return ink.finish(Image.alpha_composite(im, over).convert("RGB"), t)


def sound():
    s = Sound(END)
    s.pad(0.0, END, [174.6, 220.0, 261.6], vol=0.024, attack=0.4, release=1.2)
    for a in np.arange(0.6, T_END - 1.0, 2.6):                  # his slow breathing
        s.hiss(a, a + 0.9, vol=0.02, smooth=40)
    s.hiss(T_HAND - 0.3, T_HAND + 0.5, vol=0.03, smooth=30)     # a sleeve
    s.thump(T_HAND + 0.5, hz=70, vol=0.07, decay=0.06)          # the hand lands
    s.thump(T_HAND + 1.75, hz=90, vol=0.06, decay=0.05)         # his tail, once
    s.bell(T_END + 0.5, 783.99, vol=0.06, decay=0.8)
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
    used = [__file__]
    stop = pieces.gate("up-again", "foot-of-the-bed", 3) + pieces.unlisted("up-again", "foot-of-the-bed", used)
    if stop:
        raise SystemExit("not made: " + "; ".join(stop))
    out = HERE / "foot-of-the-bed.mp4"
    render(out, END, frame, sound(), [0.2, 1.2, 2.4, 3.6, 4.6, 5.6, 6.6, 8.2])
    problems = check(out, cuts=CUTS)
    print(problems or "check: ok")
    pieces.write_cut("up-again", "foot-of-the-bed", "brand/reels/up-again/reel_foot_of_the_bed.py", out, problems)
