"""floor-bed (C4 of the books test, the current way arm): she moved her bed to the floor for him (2026-12-04).

The piece: experts/brands/up-again/pieces/floor-bed/ (its idea, chain and shots files). Drawn in the look the owner
picked on 2026-12-04 (ink.py), with the shared dog (dog.py), her (person.py, ink.her_head) and motion (anim.py), in
the bedroom of his-spot and never-use-them: the bed's head end at the left, the steps against its near side.

    A  0.0   night. Their mattress lies on the floor in front of the bed frame, which stands empty, its slats bare.
             She is asleep on it, her head on the pillow; he is curled asleep beside her, his face to hers. "She
             moved her bed to the floor for him."
    B  2.6   morning, the same room: she sits on the end of the mattress, leans forward with her hands on her knees
             and pushes herself up off the floor slowly, in two goes; upright, a hand to the small of her back, she
             winces, then looks back at him. He lifts his head and watches her. (Her stiff morning is a scene, not a
             claim: nothing is said about injury.)
    C  6.3   that night: the mattress is back on its frame, the steps beside it, and she is asleep in her bed. He
             walks up all four steps by himself, onto the bed, and lies down by her feet; a slow blink, one thump of
             his tail.
    END 10.4 a buyer's own photo of the same steps, "Bed steps for small old dogs", "Link in bio", 2.4 s.

    python reel_floor_bed.py              the film, its sheet and the check (the piece's stages 1 to 3 must be done)
    python reel_floor_bed.py --at 0 3.1   stills of those moments, in the scratch folder named by OUT"""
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

OUT = Path(os.environ.get("WB8_SCRATCH", tempfile.gettempdir())) / "anim" / "floor-bed"
LINES = ("She moved her bed", "to the floor for him.")
BED = -210.0                             # the bed's head end, at the left, as in never-use-them
SH = np.array([0.0, 340.0])              # the mattress on the floor, well in front of the frame, the frame's legs and
# the floor between them in sight (at 278 the slats sat right over them: "a top bunk", "under the bed", C4 readers, 2026-12-04)
X0 = -230.0                              # where his walk is counted from (never-use-them's, its reach checked)
XD = 278.0                               # his hips on the bed, by her feet
T_B, T_C, T_END = 2.6, 6.3, 10.4
END = T_END + 2.4
T_IN = T_C + 0.3                         # he walks in
T_ON = T_IN + 1.6                        # he reaches the bed
CUTS = [T_B, T_C, T_END]
WIDE = (95.0, -255.0, 1.3)                # the last shot: the whole bed, her asleep and him by her feet
FL = ink.FLOOR_Y
MORNING_SKY = (204, 219, 232)


def mat_y(depth):
    """The top of the mattress on the floor, depth 0 at its near edge to 1 at its far edge."""
    return float(ink.on_top(0.0, depth)[1] + SH[1])


def depth_x(depth):
    return float(ink.DB[0] * depth + ink.D[0])


MATTRESS = {"top", "mattress", "foot_mattress", "blanket", "blanket_top", "fold", "pillow", "lump", "lump_top"}


def floor_mattress(sleeper):
    return [(n, q + SH, c, d, e) for n, q, c, d, e in ink.bed(sleeper=sleeper, head=False, foot=BED, head_left=True)
            if n in MATTRESS]


RAIL = -80.0                              # the side rail's underside: open below it, between the legs


def frame():
    """The bed frame, the same in every shot: a side rail on four legs with the floor's shade under it, slats across
    its top over the dark space below them, the far rail, and (apart, so a mattress can go between) the headboard at
    the left. Bare, it reads as a frame only if the space under it shows (my first try, a solid base, looked like a box)."""
    BL, BR, D, DB = BED, BED + ink.LEN, ink.D, ink.DB
    out = [("under", ink.quad((BL, 0), (BR, 0), DB) + D, ink.UNDER, 1.0, False)]        # the floor's shade under it
    for x in (BL + 8, BR - 30):                                                          # the far legs
        out.append(("leg", ink.rect(x, RAIL, x + 22, 0) + D + DB, ink.WOOD, 1.0, True))
    out.append(("under", ink.quad((BL, -114), (BR, -114), DB) + D, ink.UNDER, 1.0, True))   # seen between the slats
    for x in np.arange(BL + 34, BR - 40, 76.0):
        out.append(("slat", ink.quad((x, -114), (x + 26, -114), DB) + D, ink.WOOD, 1.0, True))
    out += [("rail", ink.quad((BL, -114), (BR, -114), DB * 0.07) + D + DB * 0.93, ink.WOOD, 1.0, True),   # far rail
            ("rail", ink.quad((BR - 14, -114), (BR, -114), DB) + D, ink.WOOD, 1.0, True),                 # foot rail
            ("rail", ink.rect(BL, -114, BR, RAIL) + D, ink.WOOD, 1.0, True)]                              # near rail
    for x in (BL + 8, BL + ink.LEN / 2 - 11, BR - 30):                                   # the near legs
        out.append(("leg", ink.rect(x, RAIL, x + 22, 0) + D, ink.WOOD, 1.0, True))
    return out


def headboard():
    BL, D, DB = BED, ink.D, ink.DB
    return [("footboard", ink.quad((BL, ink.TOP - 150), (BL, -24), DB) + D, ink.WOOD, 1.0, True),
            ("footboard_edge", ink.rect(BL - 16, ink.TOP - 150, BL, -24) + D, ink.WOOD, 1.0, True)]


def bed_up(sleeper):
    """The mattress back on the frame: the frame, the mattress, the headboard at its end, then the pillow and her."""
    parts = ink.bed(sleeper=sleeper, foot=BED, head_left=True)
    high_n = {"pillow", "lump", "lump_top"}
    low = [(n, q, c, d, e) for n, q, c, d, e in parts if n in MATTRESS - high_n]
    high = [(n, q, c, d, e) for n, q, c, d, e in parts if n in high_n or n.startswith("her_")]
    return frame() + low + headboard() + high


def morning(shapes):
    return [(n, q, MORNING_SKY if n == "sky" else c, d, e) for n, q, c, d, e in shapes if n != "moon"]


FLOOR_NIGHT = ink.backdrop() + frame() + headboard() + floor_mattress(True)
FLOOR_MORNING = morning(ink.backdrop() + frame() + headboard() + floor_mattress(False))
NIGHT = ink.backdrop() + bed_up(True) + ink.steps()


def breath(t, period=1.9):
    return 0.012 * np.sin(2 * np.pi * t / period)


# ---- A: asleep on the floor; he is curled up facing her (drawn by flip) ----
DA = 0.08                                 # his depth on the mattress: at its near edge, in front of her
XA = -35.0                                # his nose a hand from her face (her head drawn at her full size, 1.4)


def act_a(t):
    lie = dog.lying(XA, mat_y(DA))
    return dog.pose(**{**lie, "head": 40.0 + 2 * np.sin(2 * np.pi * t / 2.6)}, lid=1.0, brow=0.0, tail=60.0,
                    ear=-14 * dog.blink(t, 1.3), squash=1 + 1.4 * breath(t, 2.6), mouth="shut")


def her_a(t):
    """Asleep, her head on the pillow turned to him, her shoulder a rise in the covers beside it."""
    h = ink.HER_HEAD(BED, True) + SH
    lift = 2.0 * np.sin(2 * np.pi * t / 3.1)                       # her slow breathing
    shoulder = dog.smooth([h + (14, 46), h + (30, 4 - lift), h + (70, -12 - lift), h + (118, 0), h + (150, 46)], 5)
    return [("lump", shoulder, ink.LUMP, 1.0, True)] + ink.her_head(h, 0.0, -1, person.HEAD, 0.0, 0.0, 0.4, lift)


# ---- B: morning; she gets up off the floor, in two goes; he watches from the mattress ----
DS = 0.40                                 # her depth on the mattress
SEAT = dog.P(ink.BED_END if hasattr(ink, "BED_END") else BED + ink.LEN + depth_x(DS) - 40.0, mat_y(DS))
FOOT_Y = mat_y(DS) + (-ink.TOP - 114) + 0.0  # the floor under her feet: the mattress is 9 in deep
FEET = {"far": dog.P(SEAT[0] + 92, FOOT_Y - 4), "near": dog.P(SEAT[0] + 110, FOOT_Y + 6)}
STAND = person.standing(SEAT[0] + 100, FOOT_Y, 1)
XB = 150.0
DB_ = 0.25


def on_knee(p, side):
    """Her wrist on top of her thigh a hand short of the knee, so the hand lies over the kneecap."""
    top = person.at(p, -6 if side == "far" else 6, 0)
    k = two_bone(top, FEET[side] + (0, -person.ANKLE), person.THIGH, person.SHIN, -1.0)
    u = (top - k) / np.linalg.norm(top - k)                       # up the thigh, toward her hip
    return k + u * 36 + np.array([-u[1], u[0]]) * 16              # and out of it, on its top


def her_b(t):
    sit_hip = SEAT + (0.0, -36.0)
    # her hips: sat, then forward over her feet, half up (the first go), a rest, then up (the second)
    hx = key(t, [(3.0, sit_hip[0]), (3.5, sit_hip[0] + 30, "io"), (4.0, STAND["hip"][0] - 30, "io"),
                 (4.35, STAND["hip"][0] - 26), (5.0, STAND["hip"][0], "io")])
    hy = key(t, [(3.4, sit_hip[1]), (4.0, (sit_hip[1] + STAND["hip"][1]) / 2 + 20, "io"),
                 (4.35, (sit_hip[1] + STAND["hip"][1]) / 2 + 24), (5.0, STAND["hip"][1], "io")])
    lean = key(t, [(T_B, 14.0), (3.0, 16.0), (3.5, 52.0, "io"), (4.0, 62.0, "io"), (4.35, 60.0), (5.0, 8.0, "io"),
                   (5.3, -6.0, "out"), (5.9, -2.0, "io")])
    p = person.pose(hip=dog.P(hx, hy), lean=lean, facing=1, feet=FEET, hands=STAND["hands"], awake=1.0)
    on_knees = {s: on_knee(p, s) for s in ("far", "near")}
    hang = {s: p["hip"] + (STAND["hands"][s] - STAND["hip"]) for s in ("far", "near")}
    off = ease((t - 4.55) / 0.45)                                  # her hands leave her knees as she comes up
    hands = {s: mix(on_knees[s], hang[s], off) for s in ("far", "near")}
    back = person.at(p, -58, -34)                                  # the small of her back
    hands["far"] = mix(hands["far"], back, ease((t - 4.85) / 0.4))
    p["hands"] = hands
    p["thumb"] = {"far": 1 if t < 4.75 else -1, "near": 1 if t < 4.75 else -1}   # pressed on her knees, then free
    p["wince"] = 1.0 if 5.05 < t < 5.75 else 0.0
    look_back = ease((t - 5.75) / 0.35)                            # then her head turns back to him
    p["turn"] = key(t, [(T_B, 0.8), (5.0, 0.75)]) - 1.2 * look_back     # over her shoulder, to him: a 3/4 the
    # other way (at 0.85 her face ended square to the camera and read as looking at us, not him; v1, 2026-12-04)
    p["nod"] = key(t, [(T_B, 22.0), (3.5, 30.0, "io"), (4.35, 30.0), (5.0, 6.0, "io"), (5.3, -8.0, "out")]) + 22 * look_back
    p["look"] = (-0.9 * look_back, 0.6)
    p["head"] = key(t, [(5.0, 4.0), (5.3, -6.0, "out"), (5.75, -6.0), (6.1, 6.0, "io")])
    p["smile"] = 0.25 * look_back
    return p


def act_b(t):
    """Lying on the mattress, his head up, watching her; his brows lift as she winces; a slow blink."""
    lie = dog.lying(XB, mat_y(DB_))
    up = key(t, [(T_B, 0.0), (3.1, 1.0, "io")])
    return dog.pose(**{**lie, "head": 28.0 - 34 * up, "neck": -20.0 + 18 * up}, lid=0.35 + 0.6 * dog.blink(t, 4.2),
                    look=dog.P(1.0, -0.5 * up), brow=key(t, [(4.9, 0.0), (5.2, 0.8, "io")]), tail=30.0,
                    squash=1 + breath(t))


# ---- C: that night; the bed back on its frame, the steps beside it; up he goes ----
def hx(t):
    return key(t, [(T_IN, -150.0), (T_IN + 0.12, -140.0, "in"), (T_ON - 0.18, XD - 14, "lin"), (T_ON, XD, "out")])


def act_c(t):
    """Up the four steps by himself, onto the bed, and down by her feet; a slow blink, one thump of his tail."""
    on_bed = ink.ground(XD) - dog.STAND
    if t < T_ON:
        w = dog.walk(hx(t), ink.ground, X0, edges=ink.EDGES)
        return dog.pose(**w, tail=-10 + 14 * np.sin(2 * np.pi * 2.2 * t), lid=0.3, look=dog.P(1.0, -0.4),
                        squash=1 + breath(t))
    stand = dog.pose(hip=dog.P(XD, on_bed), pitch=0.0, paws=dog.standing((XD, on_bed), 0.0, ink.ground(XD)), tail=-12.0,
                     lid=0.35, look=dog.P(1.0, -0.2))
    a = act_c(T_ON - 1e-6)
    t1 = T_ON + 0.13
    if t < t1:
        p = mix(a, stand, ease((t - T_ON) / 0.13))
        p["paws"] = dog.steps_between(a["paws"], stand["paws"], (t - T_ON) / 0.13)
        return p
    b = dog.pose(**{**dog.lying(XD - 6, ink.ground(XD)), "head": 30.0}, lid=0.5, tail=34.0)
    u = (t - t1) / 0.25                                      # the flop: down past lying, squashed, then settled
    p = mix(stand, b, ease(u, "back") if u < 1 else 1.0)
    p["paws"] = mix(stand["paws"], b["paws"], ease(min(u, 1), "out"))
    p["squash"] = key(t, [(t1, 1.04), (t1 + 0.25, 0.86, "in"), (t1 + 0.35, 1.03, "out"), (t1 + 0.5, 1.0)]) + breath(t)
    p["head"] = key(t, [(t1 + 0.05, stand["head"]), (t1 + 0.3, 34.0, "back"), (t1 + 0.5, 30.0), (t1 + 0.85, 30.0),
                        (t1 + 1.1, 27.0, "io")])
    p["lid"] = key(t, [(t1 + 0.25, 0.5), (t1 + 0.5, 0.45)]) + 0.55 * dog.blink(t, T_ON + 0.75)
    p["mouth"] = "smile" if t > t1 + 0.35 else "shut"
    p["tail"] = 34 - 30 * dog.blink(t, T_ON + 1.05)
    return p


def acting(t):
    if t < T_B:
        return act_a(t)
    if t < T_C:
        return act_b(t)
    if t < T_IN:
        return act_c(T_IN)
    return act_c(min(t, T_END - 1e-3))


pose_at = dog.performer(acting, T_END, cuts=[T_B, T_C])


def him(t):
    p = pose_at(t)
    shapes = ink.dog_shapes(p, at=(0.0, 0.0) if t < T_C else (ink.OFF_X, 0.0))
    if t >= T_B:
        return shapes
    cx = p["hip"][0] + dog.L * 0.45                           # in A he faces left, to her
    return [(n, np.column_stack([2 * cx - q[:, 0], q[:, 1]]), c, d, e) for n, q, c, d, e in shapes]


def shapes(t):
    if t < T_B:
        return FLOOR_NIGHT + her_a(t) + him(t)
    if t < T_C:
        return FLOOR_MORNING + him(t) + person.parts(her_b(t))
    if t < T_IN:
        return NIGHT
    return NIGHT + him(t)


# ---- the camera: on ones (every frame), while the drawing changes on twos ----
def cam_x(t):
    if t < T_B:
        return key(t, [(0.0, -80.0), (T_B, -74.0, "io")])
    if t < T_C:                                               # with her as she leans out and comes up
        return key(t, [(T_B, 430.0), (3.3, 440.0, "io"), (4.0, 480.0, "io"), (5.0, 470.0, "io"), (T_C, 466.0)])
    return key(t, [(T_C, 20.0), (T_IN + 0.3, 24.0, "io"), (T_ON, 280.0, "io"), (T_ON + 0.65, 292.0, "io"),
                   (T_ON + 1.5, WIDE[0], "io"), (T_END, WIDE[0] - 3)])   # then back to them both: he ended alone,
    # "the payoff I wanted, both of them in bed together like the opening, never comes" (C4 cold reader, 2026-12-04)


def cam_y(t):
    if t < T_B:
        return key(t, [(0.0, -96.0), (T_B, -84.0, "io")])
    if t < T_C:
        return -269.0
    return key(t, [(T_C, -270.0), (T_IN + 0.3, -262.0, "io"), (T_ON, -290.0, "io"), (T_ON + 0.65, -293.0),
                   (T_ON + 1.5, WIDE[1], "io"), (T_END, WIDE[1])])


def zoom(t):
    if t < T_B:
        return key(t, [(0.0, 2.2), (T_B, 2.6, "io")])          # a slow push in: "nothing moves" (C4 readers)
    if t < T_C:
        return 2.0 + 0.04 * (t - T_B) / (T_C - T_B)
    return key(t, [(T_C, 1.75), (T_IN + 0.3, 1.8, "io"), (T_ON, 2.35, "io"), (T_ON + 0.65, 2.42, "io"),
                   (T_ON + 1.5, WIDE[2], "io"), (T_END, WIDE[2] * 1.02)])


CAM = Camera(W, H, cam_x, cam_y, zoom)


def frame(t):
    if t >= T_END:
        from reel_stubborn_dog import end_card
        return ink.finish(end_card(t - T_END), t)
    k = int(round(on(t, 2) * FPS))                              # a new drawing every second frame, never one from
    td = max(on(t, 2), max([0.0] + [c for c in CUTS if c <= t]))  # before a cut
    im = Image.fromarray(ink.draw(shapes(td), CAM, t, k)).convert("RGBA")
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if t < 3.0:
        a = min(1.0, (3.0 - t) / 0.3)
        caption(over, LINES[0], 300, size=72, alpha=a)
        caption(over, LINES[1], 386, size=72, alpha=a)
    return ink.finish(Image.alpha_composite(im, over).convert("RGB"), t)


def sound():
    s = Sound(END)
    s.pad(0.0, END, [174.6, 220.0, 261.6], vol=0.024, attack=0.4, release=1.2)
    for at in np.arange(0.4, T_B, 1.3):                         # his slow breathing, asleep
        s.hiss(at, at + 0.5, vol=0.02, smooth=30)
    s.hiss(3.5, 4.0, vol=0.045, smooth=14, flutter=12)          # her first push, a breath out
    s.hiss(4.35, 5.0, vol=0.05, smooth=14, flutter=12)          # the second
    s.hiss(5.1, 5.6, vol=0.035, smooth=20)                      # the ache, a slow breath
    last = {}
    for t in np.arange(T_IN, T_ON, 1 / 240):
        for nm, ph in dog.PHASE.items():
            n = int(np.floor((hx(t) - X0) / 66.5 + ph))
            if nm in last and n > last[nm]:
                s.tick(t, hz=900 if "front" in nm else 700, vol=0.05, decay=0.012)
            last[nm] = n
    s.thump(T_ON + 0.38, hz=80, vol=0.1, decay=0.06)            # the flop onto the bed
    s.thump(T_ON + 1.1, hz=95, vol=0.07, decay=0.05)            # one thump of his tail on the blanket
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
    stop = pieces.gate("up-again", "floor-bed", 3) + pieces.unlisted("up-again", "floor-bed", used)
    if stop:
        raise SystemExit("not made: " + "; ".join(stop))
    out = HERE / "floor-bed.mp4"
    render(out, END, frame, sound(), [0.3, 1.5, 2.8, 3.7, 4.2, 4.8, 5.4, 6.0, 6.8, 7.6, 8.6, 9.8, 11.4])
    problems = check(out, cuts=CUTS)
    print(problems or "check: ok")
    pieces.write_cut("up-again", "floor-bed", "brand/reels/up-again/reel_floor_bed.py", out, problems)
