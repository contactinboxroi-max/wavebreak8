"""new-bed-ignored (stage 1 of the source plan): a new soft bed, and an old dog who has other plans.

The piece: experts/brands/up-again/pieces/new-bed-ignored/. Drawn in the look of ink.py with the shared dog (dog.py)
and motion (anim.py), the rig and the sheet of reel_her_back.py. No person, no product, no steps, no link, no price.

    A  0.0  "New bed." is up from the first frame. A new round bed is set down on the floor and settles; a small old dog stands at the left, eyes on it.
    B  1.1  he walks right, in front of the bed, chin up, past it.
    C  3.9  he reaches the old flat mat by the door, steps, lies down on its worn patch and sighs.
    D  4.9  his face turns to us. "He has other plans." joins "New bed." from 5.5 s.
    END 7.0 the handle only, "@upagaindogs", for 1.8 s.

    python reel_new_bed_ignored.py              the film, its sheet and the check (the piece's stages 1 to 3 must be done)
    python reel_new_bed_ignored.py --at 0 3.1   stills of those moments, in the scratch folder named by OUT"""
import os
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).parent
REPO = HERE.parent.parent.parent
sys.path.insert(0, str(HERE.parent))
import dog  # noqa: E402
import ink  # noqa: E402
from anim import Camera, ease, key, mix, on  # noqa: E402
from studio import FPS, H, W, Sound, _note, caption, font  # noqa: E402

OUT = Path(os.environ.get("WB8_SCRATCH", tempfile.gettempdir())) / "anim" / "new-bed-ignored"
LINES = ("New bed.", "He has other plans.")
HANDLE = "@upagaindogs"
T_WALK, T_STOP, T_LIE, T_FACE = 1.1, 3.9, 4.05, 4.9
T_PLANS, T_END, END = 5.5, 7.0, 8.8
CUTS = [T_END]

DF = 16.0                                 # the floor under his paws: nearer us than the bed's base, so he passes in front
BASE = -4.0                               # the bed's base on the floor, a little behind his path
WALL_Y = ink.WALL_Y
BED_X, BED_RX = -40.0, 118.0
HX0, HX1, HXL = -330.0, 150.0, 175.0     # hips: where he stands at first, where he stops, where he lies
MAT = (100.0, 470.0)                      # the old mat's near edge, left and right
DOOR = (120.0, 450.0)

BED_C, BED_BACK, BED_IN = (104, 150, 158), (82, 126, 136), (236, 226, 204)
MAT_C, MAT_WORN = (160, 142, 122), (176, 160, 140)


def breath(t):
    return 0.012 * np.sin(2 * np.pi * t / 1.9)


def rrect(x0, y0, x1, y1, r, n=7):
    out = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for a in np.radians(np.linspace(a0, a0 + 90, n)):
            out.append((cx + r * np.cos(a), cy + r * np.sin(a)))
    return np.array(out, float)


# ---- the set: the door, the old mat, a baseboard; the bed comes and settles ----
def room():
    x0, x1 = DOOR
    out = [("base", np.array([(-900.0, WALL_Y), (1100.0, WALL_Y)]), None, 1.0, True),
           ("frame", ink.rect(x0 - 24, -1000, x1 + 24, WALL_Y), ink.PAPER, 1.0, True),
           ("door", ink.rect(x0, -1000, x1, WALL_Y), ink.PAPER, 1.0, True),
           ("panel", ink.rect(x0 + 34, WALL_Y - 330, x1 - 34, WALL_Y - 40), ink.PAPER, 1.0, True),
           ("panel", ink.rect(x0 + 34, WALL_Y - 700, x1 - 34, WALL_Y - 380), ink.PAPER, 1.0, True),
           ("knob", dog.ellipse(x1 - 44, WALL_Y - 380, 16, 16), ink.INK, 1.0, True)]
    m0, m1, ny, fy, sh = MAT[0], MAT[1], 44.0, -30.0, -26.0
    out.append(("under", np.array([(m0, ny), (m1, ny), (m1 + sh, fy), (m0 + sh, fy)]), MAT_C, 1.0, True))
    out.append(("dent", dog.ellipse((m0 + m1) / 2 + sh / 2 + 10, (ny + fy) / 2, 120, 15), MAT_WORN, 1.0, True))   # his worn spot
    for k in (0.3, 0.7):                                        # woven stripes along the mat
        y = ny + (fy - ny) * k
        out.append(("rib", np.array([(m0 + sh * k + 8, y), (m1 + sh * k - 8, y)]), None, 1.0, True))
    for k in np.linspace(0.08, 0.92, 7):                        # frayed fringe at both ends
        y = ny + (fy - ny) * k
        xl, xr = m0 + sh * k, m1 + sh * k
        out.append(("rib", np.array([(xl, y), (xl - 14, y + 2)]), None, 1.0, True))
        out.append(("rib", np.array([(xr, y), (xr + 14, y - 2)]), None, 1.0, True))
    return out


def new_bed(t):
    """A round bed set down from a hand's height, landing with a soft squash that settles."""
    lift = key(t, [(0.0, -26.0), (0.25, 0.0, "in")])
    sq = key(t, [(0.0, 1.0), (0.25, 1.0), (0.31, 0.86, "in"), (0.46, 1.07, "out"), (0.64, 0.98, "io"), (0.86, 1.0, "io")])
    wd = 1 / np.sqrt(sq)

    def f(p):
        p = np.asarray(p, float)
        return np.stack([BED_X + (p[:, 0] - BED_X) * wd, BASE + (p[:, 1] - BASE) * sq + lift], 1)

    rx = BED_RX
    out = [("under", dog.ellipse(BED_X, BASE + 2, rx + 14, 11), ink.UNDER, 1.0, False),
           ("blanket", f(rrect(BED_X - rx, BASE - 92, BED_X + rx, BASE - 40, 24)), BED_BACK, 1.0, True),      # the far bolster
           ("blanket_top", f(dog.ellipse(BED_X, BASE - 54, rx - 16, 24)), BED_IN, 1.0, True),                 # the cushion
           ("blanket", f(rrect(BED_X - rx, BASE - 50, BED_X + rx, BASE, 26)), BED_C, 1.0, True)]              # the near bolster
    for dx in (-84.0, -36.0, 18.0, 70.0):                            # soft creases in the near bolster
        a = np.array([(BED_X + dx, BASE - 38), (BED_X + dx + 6, BASE - 26), (BED_X + dx + 2, BASE - 12)])
        out.append(("crease", f(a), None, 1.0, True))
    return out


# ---- the dog ----
XS = HX0
STAND0 = dog.standing((XS, DF - dog.STAND), 0.0, DF)
LYING = dog.lying(HXL, DF)


def hx(t):
    return key(t, [(T_WALK, HX0), (T_WALK + 0.25, HX0 + 12.0, "in"), (T_STOP - 0.25, HX1 - 14.0, "lin"), (T_STOP, HX1, "out")])


def ground(x, steps=False):
    return DF


def face_front(t):
    return t >= T_FACE


def act(t):
    if t < T_WALK:                                   # standing at the left; the bed lands, his head comes up and round to it
        g = key(t, [(0.0, 0.0), (0.3, 0.0), (0.45, 1.0, "out"), (0.9, 1.0), (1.1, 0.0, "io")])
        return dog.pose(hip=(XS, DF - dog.STAND), pitch=0.0, paws=STAND0, tail=-8.0 + 6 * np.sin(2 * np.pi * 1.2 * t),
                        head=-7.0 * g, lid=0.3 - 0.12 * g, brow=-0.5 * g, look=dog.P(1.0, 0.5) * (0.6 + 0.4 * g),
                        squash=1 + breath(t))
    if t < T_STOP:                                   # walks past, chin up, eyes front; a glance back as he passes the bed
        w = dog.walk(hx(t), ground, HX0)
        past = key(t, [(T_WALK, 0.0), (1.6, 1.0, "io"), (3.0, 1.0), (3.5, 0.0, "io")])
        glance = key(t, [(1.9, 0.0), (2.1, 1.0, "io"), (2.5, 1.0), (2.7, 0.0, "io")])
        look = dog.P(1.0, -0.2) * (1 - glance) + dog.P(-1.0, 0.6) * glance
        return dog.pose(**{**w, "head": w["head"] - 9.0 * past}, tail=-14 + 12 * np.sin(2 * np.pi * 2.0 * t),
                        lid=0.34, look=look, brow=0.25 * past, squash=1 + breath(t))
    stand = dog.pose(hip=dog.P(HX1, DF - dog.STAND), pitch=0.0, paws=dog.standing((HX1, DF - dog.STAND), 0.0, DF),
                     tail=-12.0, lid=0.34, look=dog.P(1.0, 0.0), brow=0.2)
    a = act(T_STOP - 1e-6)
    if t < T_LIE:                                    # four quick steps from his walking paws to standing
        u = (t - T_STOP) / (T_LIE - T_STOP)
        p = mix(a, stand, ease(u))
        p["paws"] = dog.steps_between(a["paws"], stand["paws"], u)
        return p
    down = key(t, [(T_LIE, 0.0), (T_LIE + 0.3, 1.0)])
    lie = dog.lying(HXL, DF)
    head = 18.0 + 6.0 * ease((t - 4.5) / 0.5) if not face_front(t) else 4.0
    sigh = 1.0 if 4.55 < t < 5.0 else 0.0
    b = dog.pose(**{**lie, "head": head}, lid=0.5 - 0.12 * ease((t - 4.9) / 0.3) + 0.5 * dog.blink(t, 5.8) - 0.0,
                 tail=34.0 - 28 * dog.blink(t, 6.1), look=dog.P(0.0, 0.0) if face_front(t) else dog.P(1.0, 0.1),
                 brow=0.1 if face_front(t) else 0.0, mouth="puff" if sigh else "shut",
                 face="front" if face_front(t) else "side")
    u = (t - T_LIE) / 0.28
    p = mix(stand, b, ease(u, "back") if u < 1 else 1.0)
    p["paws"] = mix(stand["paws"], b["paws"], ease(min(u, 1.0), "out"))
    p["face"] = b["face"]
    p["squash"] = key(t, [(T_LIE + 0.22, 1.04), (T_LIE + 0.44, 0.88, "in"), (T_LIE + 0.54, 1.02, "out"), (T_LIE + 0.7, 1.0)]) + breath(t)
    return p


pose_at = dog.performer(act, T_END, swaps=[T_FACE])
ROOM = room()


def shapes(t):
    return ROOM + new_bed(t) + ink.dog_shapes(pose_at(t), at=(0.0, 0.0))


# ---- the camera: on ones, while the drawing changes on twos ----
def cam_x(t):
    return key(t, [(0.0, -100.0), (T_WALK, -100.0), (T_STOP, 70.0, "io"), (5.3, 255.0, "io")])


def cam_y(t):
    return key(t, [(0.0, -92.0), (T_STOP, -98.0), (5.3, -113.0, "io")])


def zoom(t):
    return key(t, [(0.0, 1.75), (T_STOP, 1.8, "io"), (5.3, 2.25, "io"), (T_END, 2.32, "io")])


CAM = Camera(W, H, cam_x, cam_y, zoom)


def end_card(tau):
    """The handle only: bare paper, the handle in the dog's collar colour. No product, no link."""
    page = np.empty((H, W, 3), np.float32)
    page[:] = np.array(ink.PAPER, np.float32) * ink.GRAIN[..., None]
    im = Image.fromarray(page.astype(np.uint8)).convert("RGB")
    d = ImageDraw.Draw(im)
    f = font("InterDisplay-Bold.otf", 76)
    k = ease(tau / 0.4)
    w = d.textlength(HANDLE, font=f)
    cy = 640 + 20 * (1 - k)
    _note(HANDLE, 540 - w / 2 - 44, cy - 66, 540 + w / 2 + 44, cy + 66)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.rounded_rectangle([540 - w / 2 - 44, cy - 66, 540 + w / 2 + 44, cy + 66], 66, fill=dog.COLLAR + (int(255 * k),))
    ld.text((540, cy), HANDLE, font=f, fill=ink.PAPER + (int(255 * k),), anchor="mm")
    return np.asarray(Image.alpha_composite(im.convert("RGBA"), layer).convert("RGB"))


def frame(t):
    if t >= T_END:
        return ink.finish(end_card(t - T_END), t)
    k = int(round(on(t, 2) * FPS))
    im = Image.fromarray(ink.draw(shapes(on(t, 2)), CAM, t, k)).convert("RGBA")
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    caption(over, LINES[0], 300, size=72)
    if t >= T_PLANS:
        caption(over, LINES[1], 386, size=72, alpha=min(1.0, (t - T_PLANS) / 0.2))
    return ink.finish(Image.alpha_composite(im, over).convert("RGB"), t)


def sound():
    s = Sound(END)
    s.pad(0.0, END, [174.6, 220.0, 261.6], vol=0.024, attack=0.4, release=1.2)
    s.hiss(0.25, 0.6, vol=0.04, smooth=24)                       # the bed settles
    s.thump(0.31, hz=90, vol=0.07, decay=0.06)
    last = {}
    for t in np.arange(T_WALK, T_STOP, 1 / 240):
        for nm, ph in dog.PHASE.items():
            n = int(np.floor((hx(t) - HX0) / 66.5 + ph))
            if nm in last and n > last[nm]:
                s.tick(t, hz=900 if "front" in nm else 700, vol=0.05, decay=0.012)
            last[nm] = n
    s.thump(T_LIE + 0.45, hz=70, vol=0.25)                       # down on the mat
    s.hiss(4.55, 5.0, vol=0.04, smooth=14, flutter=6)            # his long sigh
    s.thump(6.15, hz=80, vol=0.08, decay=0.05)                   # one thump of his tail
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
    stop = pieces.gate("up-again", "new-bed-ignored", 3) + pieces.unlisted("up-again", "new-bed-ignored", used)
    if stop:
        raise SystemExit("not made: " + "; ".join(stop))
    out = HERE / "new-bed-ignored.mp4"
    render(out, END, frame, sound(), [0.1, 0.8, 1.8, 3.0, 4.4, 5.3, 6.5, 7.6])
    problems = check(out, cuts=CUTS)
    print(problems or "check: ok")
    pieces.write_cut("up-again", "new-bed-ignored", "brand/reels/up-again/reel_new_bed_ignored.py", out, problems)
