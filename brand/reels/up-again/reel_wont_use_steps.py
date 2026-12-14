"""wont-use-steps (the who-film test): the buyer's own doubt, answered by one dog and one tread.

The piece: experts/brands/up-again/pieces/wont-use-steps/. Drawn in the look of ink.py with the shared dog (dog.py)
and motion (anim.py). No person is drawn. One drawing is made twice: the two versions differ only in the opening words
(OPENERS) and, outside this file, the caption's first line.

    A  0.0  night. He sits square at the foot of the steps, body side on, his face turned to us, a slow blink.
            The opener sits above him on the bare wall (two lines) until 2.5 s and is gone by 3.4 s.
    B  1.5  his head turns back to the steps and his eyes go up the four treads and back.
    C  3.0  he leans down toward the first tread, two small sniffs short of it, sits back and faces us again.
    D  4.3  he stands (his rear last), takes two slow steps to the foot of the riser, holds a front paw in the air
            over the first tread, and sets it down at 5.6 s: "He took one."
    E  5.6  the other front paw, then the hind paws one at a time, until all four stand on the first tread.
    F  6.8  he sits there, chin up, eyes on the next tread; "What did yours do first?" sits under line 2.
    END 8.4 a buyer's own photo of the same steps, "Bed steps for small old dogs", "Link in bio", for 2.4 s.

    python reel_wont_use_steps.py                    both films, their sheets and the check
    python reel_wont_use_steps.py --version child    one version
    python reel_wont_use_steps.py --sheet            only the sheets
    python reel_wont_use_steps.py --at 1.0 5.6       stills of those moments, in the scratch folder named by OUT

Exports for who_diff.py: frame(t, version), sound(version=None), LINE_BOX, FPS, END."""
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

OUT = Path(os.environ.get("WB8_SCRATCH", tempfile.gettempdir())) / "anim" / "wont-use-steps"
PIECE = "wont-use-steps"
OPENERS = {"owner": ("He won't use", "the steps."), "child": ("Mom's dog won't", "use the steps.")}
LINE2 = "He took one."
LINE3 = "What did yours do first?"
Y1, Y2, Y3 = 330, 330, 440                  # the opener's two lines are at Y1 and Y1 + 86; line 2 at Y2; line 3 at Y3
T_TOUCH, T_LINE3, T_END, END = 5.6, 6.8, 8.4, 10.8
OPEN_FULL, OPEN_GONE = 2.5, 3.4

FL = ink.FLOOR_Y
TR = ink.ground(30.0)                       # the first tread, as the dog stands on it
XS = -185.0                                 # where his hips sit on the floor
SIT = dog.sitting(XS, FL)
TREAD = {"hind_far": 16.0, "hind_near": 24.0, "front_far": 31.0, "front_near": 41.0}   # his four paws, all on step one
HIP_END = dog.P(-34.0, TR - 32.0)
PITCH_END = -46.0

SET = ink.backdrop() + ink.bed(foot=30.0) + ink.steps()


def breath(t):
    return 0.012 * np.sin(2 * np.pi * t / 1.9)


# ---- the paws: each moves from place to place on a list of timed moves ----
class Track:
    """One paw. moves: (start, end, destination, lift, kind). step: a lifted step; climb: up first, then forward, over
    a riser's edge; drop: forward first, then down onto a tread. at(t) gives the paw and the height it bears on."""

    def __init__(self, start, moves):
        self.start, self.moves = dog.P(*start), [(a, b, dog.P(*d), lift, kind) for a, b, d, lift, kind in moves]

    def at(self, t):
        src = self.start
        for t0, t1, dst, lift, kind in self.moves:
            if t >= t1:
                src = dst
                continue
            if t <= t0:
                break
            u = (t - t0) / (t1 - t0)
            if kind == "climb":
                fx, fy = ease((u - 0.3) / 0.7), ease(min(u / 0.7, 1.0), "out")
            elif kind == "drop":
                fx, fy = ease(u), ease(u, "in")
            else:
                fx = fy = ease(u)
            pos = src + (dst - src) * np.array([fx, fy]) - dog.P(0.0, lift * np.sin(np.pi * u))
            return pos, src[1] + (dst[1] - src[1]) * ease(u)
        return src, src[1]


def stand_paws(hip_x):
    return dog.standing((hip_x, FL - dog.STAND), 0.0, FL)


S1, S2, S3 = -183.0, -160.0, -140.0         # his hips as he stands, after the first slow step, at the foot of the riser
P1, P2, P3 = stand_paws(S1), stand_paws(S2), stand_paws(S3)
HOVER = dog.P(24.0, TR - 24.0)              # the near front paw held in the air, level over the first tread
TRACKS = {
    "front_near": Track(SIT["paws"]["front_near"], [
        (4.30, 4.62, P1["front_near"], 14, "step"), (4.62, 4.92, P2["front_near"], 14, "step"),
        (4.92, 5.12, P3["front_near"], 12, "step"),
        (5.12, 5.30, HOVER, 0, "climb"), (5.55, T_TOUCH, (TREAD["front_near"], TR), 0, "drop")]),
    "front_far": Track(SIT["paws"]["front_far"], [
        (4.38, 4.70, P1["front_far"], 14, "step"), (4.70, 5.00, P2["front_far"], 14, "step"),
        (5.00, 5.20, P3["front_far"], 12, "step"),
        (5.80, 6.10, (TREAD["front_far"], TR), 16, "climb")]),
    "hind_near": Track(SIT["paws"]["hind_near"], [
        (4.52, 4.84, P1["hind_near"], 14, "step"), (4.84, 5.14, P2["hind_near"], 14, "step"),
        (5.14, 5.40, P3["hind_near"], 12, "step"),
        (5.66, 5.94, (-80.0, FL), 14, "step"),
        (6.10, 6.52, (TREAD["hind_near"], TR), 36, "step")]),
    "hind_far": Track(SIT["paws"]["hind_far"], [
        (4.60, 4.92, P1["hind_far"], 14, "step"), (4.92, 5.22, P2["hind_far"], 14, "step"),
        (5.22, 5.48, P3["hind_far"], 12, "step"),
        (5.78, 6.06, (-88.0, FL), 14, "step"),
        (6.30, 6.74, (TREAD["hind_far"], TR), 36, "step")]),
}
HIP_X = [(0.0, XS), (4.5, S1), (4.9, S2), (5.2, S3, "io"), (5.55, -128.0, "io"), (T_TOUCH, -118.0), (6.1, -92.0, "io"),
         (6.5, -66.0, "io"), (6.9, HIP_END[0], "io")]


def stance(hx, paws, sup):
    """Hips and chest of a standing dog from where his paws bear (as dog.walk sets them): no leg past its reach."""
    hind, front = (sup["hind_far"], sup["hind_near"]), (sup["front_far"], sup["front_near"])
    hip_y = 0.65 * max(hind) + 0.35 * min(hind) - dog.STAND
    chest_y = 0.65 * max(front) + 0.35 * min(front) - dog.STAND
    for _ in range(4):
        pitch = float(np.degrees(np.arcsin(np.clip((chest_y - hip_y) / dog.L, -0.45, 0.45))))
        over = dog._overreach(dict(hip=dog.P(hx, hip_y), pitch=pitch, squash=1.0), paws)
        hip_y, chest_y = hip_y + max(over["hind"], 0.0), chest_y + max(over["front"], 0.0)
    pitch = float(np.degrees(np.arcsin(np.clip((chest_y - hip_y) / dog.L, -0.45, 0.45))))
    return dict(hip=dog.P(hx, hip_y), pitch=pitch, sit=0.0)


def slow_blink(t, at):
    return key(t, [(at, 0.0), (at + 0.16, 1.0, "in"), (at + 0.3, 1.0), (at + 0.58, 0.0, "out")])


SNIFF = [(2.95, 0.0), (3.3, 1.0, "io"), (3.42, 0.55, "io"), (3.56, 1.0, "io"), (3.7, 0.55, "io"), (3.82, 1.0, "io"),
         (3.98, 0.0, "io")]                 # the lean toward the tread, and its two small dips
FRONT_FACE = [(0.0, 1.5), (3.98, 4.5)]      # when his face is turned to us


def facing(t):
    return any(a <= t < b for a, b in FRONT_FACE)


SWAPS = [a for ab in FRONT_FACE for a in ab if a > 0.0]


def acting(t):
    paws, sup = {}, {}
    for nm, tr in TRACKS.items():
        paws[nm], sup[nm] = tr.at(t)
    lean = key(t, SNIFF)
    dip = key(t, [(3.3, 0.0), (3.42, 1.0, "io"), (3.56, 0.0, "io"), (3.7, 1.0, "io"), (3.84, 0.0, "io")])
    sit1 = dict(hip=SIT["hip"], pitch=SIT["pitch"] + 14.0 * lean, sit=1.0)
    stand = stance(key(t, HIP_X), paws, sup)
    sit2 = dict(hip=HIP_END, pitch=PITCH_END, sit=1.0)
    body = mix(mix(sit1, stand, ease((t - 4.32) / 0.5)), sit2, ease((t - 6.3) / 0.6))
    sat = t < 4.32 or t > 6.3                                   # level head while he sits, an eased tilt while he walks
    head_level = -body["pitch"] if sat else -0.55 * body["pitch"]
    head = head_level
    look = dog.P(0.0, 0.0)
    if t < 1.5:                                                 # facing us, a slow blink, then his eyes up the steps and back
        head += key(t, [(0.0, 0.0), (1.2, 0.0), (1.5, -3.0, "io")])
        look = dog.P(0.9, -1.0) * key(t, [(1.3, 0.0), (1.36, 1.0), (1.52, 1.0), (1.58, 0.0)])
    elif t < 3.0:                                               # eyes up the four treads, one at a time, his head still
        head += -4.0
        look = key(t, [(1.5, dog.P(0.9, 0.7)), (1.75, dog.P(1.0, 0.2), "io"), (2.0, dog.P(1.0, -0.3), "io"),
                       (2.25, dog.P(1.0, -0.7), "io"), (2.55, dog.P(0.9, -1.0), "io"), (2.9, dog.P(0.9, 0.3), "io")])
        head += key(t, [(1.5, 0.0), (2.55, -8.0, "io"), (2.95, 0.0, "io")])
    elif t < 4.32:                                              # the lean, the sniffs, then back square
        head += 34.0 * lean + 5.0 * dip
        look = dog.P(0.9, 0.8) * lean + dog.P(0.0, 0.0)
    elif t < 5.6:                                               # he looks at the tread and the paw over it
        look = dog.P(1.0, key(t, [(4.5, 0.0), (5.2, -0.4)]))
    else:
        look = key(t, [(5.6, dog.P(1.0, -0.2)), (6.9, dog.P(0.9, -1.0), "io")])
    head += key(t, [(6.5, 0.0), (6.9, -9.0, "io")])
    neck = -30.0 * lean + 8.0 * dip
    lid = 0.4 + 0.58 * (slow_blink(t, 1.0) + slow_blink(t, 4.05) + slow_blink(t, 7.35))
    lid = min(lid, 0.98)
    tail = key(t, [(0.0, 44.0), (4.3, 44.0), (4.8, -8.0, "io"), (6.4, -8.0), (6.9, 40.0, "io"),
                   (7.5, 40.0), (7.75, 12.0, "io"), (8.05, 40.0, "io")])
    return dog.pose(hip=body["hip"], pitch=body["pitch"], sit=body["sit"], paws=paws, head=head, neck=neck,
                    face="front" if facing(t) else "side", lid=lid, brow=0.0, look=look, tail=tail,
                    squash=1 + breath(t) * (1.0 if sat else 0.0))


pose_at = dog.performer(acting, T_END, swaps=SWAPS)


def shapes(t):
    return SET + ink.dog_shapes(pose_at(t))


# ---- the camera: on ones, while the drawing changes on twos ----
def cam_x(t):
    return key(t, [(0.0, -64.0), (T_END, 55.0, "io")])


def cam_y(t):
    return key(t, [(0.0, -126.0), (T_END, -185.0, "io")])


def zoom(t):
    return key(t, [(0.0, 2.5), (T_END, 2.15, "io")])


CAM = Camera(W, H, cam_x, cam_y, zoom)


def opener_alpha(t):
    return 1.0 if t <= OPEN_FULL else max(0.0, (OPEN_GONE - t) / (OPEN_GONE - OPEN_FULL))


def words(over, t, version):
    if t < OPEN_GONE:
        a = opener_alpha(t)
        for i, line in enumerate(OPENERS[version]):
            caption(over, line, Y1 + 86 * i, size=72, alpha=a)
    if T_TOUCH <= t:
        caption(over, LINE2, Y2, size=72, alpha=min(1.0, (t - T_TOUCH) / 0.2))
    if T_LINE3 <= t:
        caption(over, LINE3, Y3, size=64, alpha=min(1.0, (t - T_LINE3) / 0.25))


def _line_box():
    """The pixels either opener can touch, drawn on a blank layer: the union of both, a little wide."""
    import studio
    seen = set(studio.OUTSIDE)
    box = None
    for v in OPENERS:
        over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for i, line in enumerate(OPENERS[v]):
            caption(over, line, Y1 + 86 * i, size=72)
        b = over.getchannel("A").getbbox()
        box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    studio.OUTSIDE.clear()
    studio.OUTSIDE.update(seen)
    return (box[0] - 8, box[1] - 8, box[2] + 8, box[3] + 8)


LINE_BOX = _line_box()


def frame(t, version="owner"):
    if t >= T_END:
        from reel_stubborn_dog import end_card
        return ink.finish(end_card(t - T_END), t)
    k = int(round(on(t, 2) * FPS))
    im = Image.fromarray(ink.draw(shapes(on(t, 2)), CAM, t, k)).convert("RGBA")
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    words(over, t, version)
    return ink.finish(Image.alpha_composite(im, over).convert("RGB"), t)


def sound(version=None):
    """The same sound for both versions: the room, his shuffles and paws, one small bell as the paw lands."""
    s = Sound(END)
    s.pad(0.0, END, [174.6, 220.0, 261.6], vol=0.024, attack=0.4, release=1.2)
    s.hiss(0.0, 1.0, vol=0.012, smooth=40)                            # the room
    s.hiss(1.45, 1.6, vol=0.02, smooth=18)                            # his head turns
    for a in (3.4, 3.68):
        s.hiss(a, a + 0.14, vol=0.05, smooth=8)                       # two small sniffs
    s.hiss(4.3, 4.75, vol=0.035, smooth=20)                           # he gets up
    for nm, tr in TRACKS.items():
        for t0, t1, dst, lift, kind in tr.moves:
            if t1 - t0 < 0.15 or t1 > T_END:
                continue
            on_step = dst[1] < FL - 20
            if on_step:
                s.thump(t1, hz=120, vol=0.08, decay=0.05)
            else:
                s.tick(t1, hz=900 if "front" in nm else 700, vol=0.05, decay=0.012)
    s.bell(T_TOUCH, 659.25, vol=0.05, decay=0.5)                      # the paw lands: "He took one."
    s.thump(6.84, hz=70, vol=0.12, decay=0.07)                        # he settles on the tread
    s.hiss(7.75, 8.0, vol=0.025, smooth=14)                           # his tail
    s.bell(T_END + 0.7, 783.99, vol=0.06, decay=0.8)
    return s


def _args():
    a = sys.argv[1:]
    ver = a[a.index("--version") + 1] if "--version" in a else "both"
    if ver not in ("owner", "child", "both"):
        raise SystemExit("--version owner|child|both")
    at = []
    if "--at" in a:
        for x in a[a.index("--at") + 1:]:
            if x.startswith("--"):
                break
            at.append(x)
    return (["owner", "child"] if ver == "both" else [ver]), at


if __name__ == "__main__":
    sys.path.insert(0, str(REPO))
    import pieces
    versions, at = _args()
    used = [__file__, REPO / "cloudflare/upagain/public/img/buyer-bed-dogs.jpg"]
    stop = pieces.gate("up-again", PIECE, 3) + pieces.unlisted("up-again", PIECE, used)
    if stop:
        raise SystemExit("not made: " + "; ".join(stop))
    if at:
        OUT.mkdir(parents=True, exist_ok=True)
        for v in versions:
            for x in at:
                Image.fromarray(frame(float(x), v)).save(OUT / f"at-{v}-{x}.png")
                print(OUT / f"at-{v}-{x}.png")
        sys.exit()
    from studio import check, render
    snd = sound()
    sheet_at = [0.3, 1.2, 2.3, 3.6, 5.3, 6.1, 6.9, 7.8]
    problems = {}
    for v in versions:
        out = HERE / f"{PIECE}-{v}.mp4"
        render(out, END, lambda t, v=v: frame(t, v), snd, sheet_at)
        if "--sheet" not in sys.argv:
            problems[v] = check(out, cuts=[T_END])
            print(v, problems[v] or "check: ok")
    if len(problems) == 2:
        joined = [f"{v}: {p}" for v, ps in problems.items() for p in ps]
        pieces.write_cut("up-again", PIECE, "brand/reels/up-again/reel_wont_use_steps.py", HERE / f"{PIECE}-owner.mp4", joined,
                         note="the child version (brand/reels/up-again/wont-use-steps-child.mp4) is the same cut with other opening words")
        if joined:
            raise SystemExit(1)
