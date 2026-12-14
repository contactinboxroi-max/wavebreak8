"""her-back (C2 of the books test, the current way arm): the owner whose nightly lifting is wearing her out (2026-12-04).

The piece: experts/brands/up-again/pieces/her-back/ (its idea, chain and shots files). Drawn in the look the owner
picked on 2026-12-04 (ink.py), with the shared dog (dog.py), her (person.py) and motion (anim.py).

    A  0.0  night. He sits on the floor at the bed, looking up. Her arms come in from beside him and lift him.
            "She's lifted him / every night for two years."
    B  2.3  wide: she has set him on the bed; she straightens up slowly, a hand on her lower back, and winces.
    C  4.6  the next night: the steps stand by the bed. She lies back on her pillow, both hands free, behind her
            head; he walks up alone and lies down beside her; she smiles.
    END 7.4 a buyer's own photo of the same steps, "Bed steps for small old dogs", "Link in bio", for 2.4 s (his-spot's
            cold readers, 2026-12-04: a card of 1.4 s "lasts about a second").

    python reel_her_back.py              the film, its sheet and the check (the piece's stages 1 to 3 must be done)
    python reel_her_back.py --at 0 3.1   stills of those moments, in the scratch folder named by OUT"""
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
import person  # noqa: E402
from anim import Camera, ease, key, mix, on, two_bone  # noqa: E402
from studio import FPS, H, W, Sound, caption  # noqa: E402

OUT = Path(os.environ.get("WB8_SCRATCH", tempfile.gettempdir())) / "anim" / "her-back"
LINES = ("She's lifted him", "every night for two years.")
FOOT = 30.0
XS, XB, XC = 150.0, 220.0, 250.0         # he sits on the floor; where she sets him on the bed; where he lies the next night
T_B, T_C, T_END, END = 2.3, 4.6, 7.4, 9.8
CUTS = [T_B, T_C, T_END]
FL = ink.FLOOR_Y
MAT = ink.TOP + 1.5 * ink.D[1]           # the mattress top, under him once he is on the bed
HER_FLOOR = 30.0                         # she stands a little nearer us than he sits
HER_X = 500.0                            # where she stands, beside him

NIGHT1 = ink.backdrop() + ink.bed(foot=FOOT)
NIGHT2 = ink.backdrop() + ink.bed(sleeper=True, head=False, foot=FOOT) + ink.steps()


def breath(t):
    return 0.012 * np.sin(2 * np.pi * t / 1.9)


# ---- A: on the floor; her arms come and lift him ----
SIT = dog.sitting(XS, FL)
UP = -SIT["pitch"] - 34.0
LIFT_AT = 1.25


def lift(t):
    return key(t, [(LIFT_AT, 0.0), (2.15, 96.0, "io")])


def act_a(t):
    """Sitting, looking up at the bed; when her hands come he lets his head drop a little: this happens every night."""
    p = dog.pose(**{**SIT, "head": UP + key(t, [(0.0, 2.0), (1.0, -2.0), (1.4, 8.0, "io")])},
                 lid=key(t, [(0.0, 0.38), (1.1, 0.38), (1.4, 0.6)]) + 0.6 * dog.blink(t, 0.45), look=dog.P(0.7, -0.6),
                 brow=-0.5, squash=1 + breath(t), tail=50.0)
    up = lift(t)
    p["hip"] = p["hip"] + (0, -up)
    hang = min(up, 22.0)                                     # off the floor his legs hang a little below him
    p["paws"] = {k: v + (0, -up + hang * (1.0 if "front" in k else 0.6)) for k, v in p["paws"].items()}
    return p


def arms_a(t, side):
    """Her arms, from just outside the frame on the right where she crouches beside him: in under his chest and his
    rump, then up with him."""
    up = lift(t)
    d = act_a(t)
    chest = dog.chest_of(d["hip"], d["pitch"]) + (ink.OFF_X, 0)
    rump = d["hip"] + (ink.OFF_X, 0)
    sh = {"near": dog.P(405, -176), "far": dog.P(420, -192)}[side] + (0, -up * 0.9)
    goal = {"near": chest + (18, 30), "far": rump + (16, -6)}[side]   # the far hand behind him, hidden by his body
    rest = sh + (60, 40)                                     # out of the frame until she reaches in
    w = mix(rest, goal, key(t, [(0.3, 0.0), (0.95, 1.0, "out")]))
    e = two_bone(sh, w, person.UPPER, person.FORE, -1.0)
    return ink.arm([sh, e, w], width=40, wrist=28, thumb=1 if side == "near" else -1, sleeve=0.5)


# ---- B: wide; she straightens up with a hand on her lower back ----
LYING_B = dog.lying(XB, MAT)


def her_b(t):
    stand = person.standing(HER_X, HER_FLOOR, -1)
    u = ease((t - 2.6) / 1.1)                                     # slowly up from the bend
    lean = key(t, [(T_B, 58.0), (2.6, 58.0), (3.7, 4.0, "io"), (3.95, -5.0, "out"), (4.5, -1.0, "io")])
    hip = stand["hip"] + (16 * (1 - u), 30 * (1 - u))
    p = person.pose(hip=hip, lean=lean, facing=-1, feet={"far": dog.P(HER_X + 14, HER_FLOOR), "near": dog.P(HER_X - 22, HER_FLOOR)},
                    hands=stand["hands"], head=key(t, [(3.6, 6.0), (3.95, -8.0), (4.5, 0.0)]))
    on_him = {"near": dog.P(XB + 100, MAT - 40), "far": dog.P(XB + 30, MAT - 44)}
    off = key(t, [(T_B, 0.0), (2.6, 1.0, "out")])
    bent = {k: v + (0, -36 * off) for k, v in on_him.items()}
    hang = {k: p["hip"] + (stand["hands"][k] - stand["hip"]) for k in ("near", "far")}
    back = person.at(p, -58, -34)                                 # the small of her back
    h = {"near": mix(bent["near"], hang["near"], ease((t - 2.6) / 1.0)),
         "far": mix(bent["far"], hang["far"], ease((t - 2.6) / 0.6))}
    h["far"] = mix(h["far"], back, ease((t - 3.05) / 0.45))
    p["hands"] = h
    p["wince"] = 1.0 if 3.45 < t < 4.25 else 0.0
    p["awake"] = 1.0
    back_to_him = ease((t - 4.25) / 0.3)       # bent, her eyes on him; up, her head back with the ache; then a look at him
    p["turn"] = key(t, [(T_B, 0.8), (2.6, 0.8), (3.7, 0.55, "io")]) + 0.3 * back_to_him
    p["nod"] = key(t, [(T_B, 25.0), (2.6, 25.0), (3.7, -6.0, "io")]) + 16.0 * back_to_him
    p["look"] = (0.7 - 0.7 * ease((t - 2.6) / 0.8) + 0.9 * back_to_him, 0.8 - 0.8 * ease((t - 2.6) / 0.8) + 0.3 * back_to_him)
    p["smile"] = 0.3 * back_to_him
    return p


def act_b(t):
    """On the bed where she set him, watching her; one slow thump of his tail."""
    return dog.pose(**{**LYING_B, "head": 14.0}, lid=0.42, look=dog.P(1.0, -0.5), brow=key(t, [(T_B, 0.0), (3.6, -0.8)]),
                    squash=1 + breath(t), tail=30.0 - 26 * dog.blink(t, 2.55))


# ---- C: the next night; she is in bed, hands free; he walks up by himself ----
def hx(t):
    return key(t, [(T_C, -145.0), (T_C + 0.15, -130.0, "in"), (6.05, XC - 14, "lin"), (6.25, XC, "out")])


def act_c(t):
    on_bed = MAT - dog.STAND
    if t < 6.25:
        w = dog.walk(hx(t), ink.ground, -145.0, edges=ink.EDGES)
        return dog.pose(**w, tail=-10 + 14 * np.sin(2 * np.pi * 2.2 * t), lid=0.3, look=dog.P(1.0, -0.4), squash=1 + breath(t))
    stand = dog.pose(hip=dog.P(XC, on_bed), pitch=0.0, paws=dog.standing((XC, on_bed), 0.0, MAT), tail=-12.0, lid=0.35,
                     look=dog.P(1.0, -0.2))
    a = act_c(6.25 - 1e-6)
    if t < 6.38:
        p = mix(a, stand, ease((t - 6.25) / 0.13))
        p["paws"] = dog.steps_between(a["paws"], stand["paws"], (t - 6.25) / 0.13)
        return p
    b = dog.pose(**{**dog.lying(XC - 6, MAT), "head": 24.0}, lid=0.45, tail=34.0, look=dog.P(1.0, -0.6))
    u = (t - 6.38) / 0.25
    p = mix(stand, b, ease(u, "back") if u < 1 else 1.0)
    p["paws"] = mix(stand["paws"], b["paws"], ease(min(u, 1), "out"))
    p["squash"] = key(t, [(6.38, 1.04), (6.6, 0.88, "in"), (6.7, 1.02, "out"), (6.85, 1.0)]) + breath(t)
    p["mouth"] = "smile" if t > 6.7 else "shut"
    return p


def her_c(t):
    """Lying back on her pillow with both hands free, behind her head, elbows out (the brief: "she lies down, both
    hands free"; a book in her hands read as a jumble at this size); she smiles as he lies down beside her. Her chest
    and shoulders show above the covers, so her arms come from a body (v11's two cold readers: "only a head on a
    pillow", "a floating head", her hands "like big ears", 2026-12-04)."""
    h = ink.HER_HEAD(FOOT)
    smile = key(t, [(6.45, 0.0), (6.8, 1.0, "io")])
    gaze = key(t, [(5.8, 0.0), (6.1, 1.0, "out")])                # her eyes find him on the steps, then her head
    turn = key(t, [(6.25, 0.12), (6.65, 0.55, "io")])             # turns to him as he lies down beside her
    a, b = FOOT + ink.LEN - 148, FOOT + ink.LEN - 96                # from the covers' edge to under her head
    top = [ink.on_top(x, 0.55) + (0, -46 + 10 * ((x - a) / (b - a)) ** 2) for x in np.linspace(a, b, 7)]
    low = [ink.on_top(x, 0.55) + (0, 4) for x in np.linspace(b, a, 4)]
    out = [("her_torso", dog.smooth(top + low, 4), ink.SWEATER, 1.0, True)]
    for sh, el, w in (((24, 34), (56, -26), (2, -22)), ((-26, 36), (-60, -24), (-4, -20))):   # far arm, then near
        out += ink.arm([h + sh, h + el, h + w], width=30, wrist=22, thumb=1, sleeve=0.55)
    return out + ink.her_head(h, 1.0, -1, 1.0, 0.0, smile, turn, 6.0 * gaze, (-0.9 * gaze, -0.3 + 0.4 * gaze))


def acting(t):
    if t < T_B:
        return act_a(t)
    if t < T_C:
        return act_b(t)
    return act_c(min(t, T_END - 1e-3))


pose_at = dog.performer(acting, T_END, cuts=[T_B, T_C])


def shapes(t):
    if t < T_B:
        return NIGHT1 + arms_a(t, "far") + ink.dog_shapes(pose_at(t)) + arms_a(t, "near")
    if t < T_C:
        return NIGHT1 + ink.dog_shapes(pose_at(t)) + person.parts(her_b(t))
    return NIGHT2 + her_c(t) + ink.dog_shapes(pose_at(t))


# ---- the camera: on ones, while the drawing changes on twos ----
def cam_x(t):
    if t < T_B:
        return key(t, [(0.0, 200.0), (T_B, 204.0, "io")])
    if t < T_C:
        return 330.0 + 4 * (t - T_B)
    return key(t, [(T_C, 70.0), (6.0, 350.0, "io"), (T_END, 430.0)])   # her whole head and shoulders in, not cut


def cam_y(t):
    if t < T_B:
        return key(t, [(0.0, -180.0), (LIFT_AT, -184.0), (T_B, -226.0, "io")])   # up with him
    if t < T_C:
        return -330.0
    return key(t, [(T_C, -200.0), (6.0, -300.0, "io"), (T_END, -315.0)])


def zoom(t):
    if t < T_B:
        return key(t, [(0.0, 3.4), (T_B, 3.5, "io")])
    if t < T_C:
        return 1.95 + 0.06 * (t - T_B) / (T_C - T_B)
    return key(t, [(T_C, 2.2), (6.0, 2.25, "io"), (T_END, 2.35, "io")])


CAM = Camera(W, H, cam_x, cam_y, zoom)


def frame(t):
    if t >= T_END:
        from reel_stubborn_dog import end_card
        return ink.finish(end_card(t - T_END), t)
    k = int(round(on(t, 2) * FPS))
    td = max(on(t, 2), max([0.0] + [c for c in CUTS if c <= t]))
    im = Image.fromarray(ink.draw(shapes(td), CAM, t, k)).convert("RGBA")
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if t < 3.4:
        a = min(1.0, (3.4 - t) / 0.3)
        caption(over, LINES[0], 300, size=72, alpha=a)        # above her head when she stands, in B
        caption(over, LINES[1], 386, size=72, alpha=a)
    return ink.finish(Image.alpha_composite(im, over).convert("RGB"), t)


def sound():
    s = Sound(END)
    s.pad(0.0, END, [174.6, 220.0, 261.6], vol=0.024, attack=0.4, release=1.2)
    s.hiss(0.5, 1.0, vol=0.03, smooth=30)                       # her sleeves
    s.hiss(1.7, 2.25, vol=0.04, smooth=20)                      # up he goes
    s.thump(2.42, hz=80, vol=0.1, decay=0.05)                   # set down on the bed
    s.hiss(3.4, 4.1, vol=0.05, smooth=14, flutter=12)           # her long breath out
    s.thump(2.62, hz=95, vol=0.06, decay=0.05)                  # his tail
    last = {}
    for t in np.arange(T_C, 6.25, 1 / 240):
        for nm, ph in dog.PHASE.items():
            n = int(np.floor((hx(t) + 145.0) / 66.5 + ph))
            if nm in last and n > last[nm]:
                s.tick(t, hz=900 if "front" in nm else 700, vol=0.05, decay=0.012)
            last[nm] = n
    s.thump(6.6, hz=70, vol=0.25)                               # down beside her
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
    stop = pieces.gate("up-again", "her-back", 3) + pieces.unlisted("up-again", "her-back", used)
    if stop:
        raise SystemExit("not made: " + "; ".join(stop))
    out = HERE / "her-back.mp4"
    render(out, END, frame, sound(), [0.3, 1.2, 2.0, 2.8, 3.6, 4.2, 5.2, 6.7, 8.6])
    problems = check(out, cuts=CUTS)
    print(problems or "check: ok")
    pieces.write_cut("up-again", "her-back", "brand/reels/up-again/reel_her_back.py", out, problems)
