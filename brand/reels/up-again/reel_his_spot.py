"""his-spot (C1 of the books test, the current way arm): the old dog who used to sleep in the bed (2026-12-04).

The piece: experts/brands/up-again/pieces/his-spot/ (its idea, chain and shots files). Drawn in the look the owner
picked on 2026-12-04 (ink.py), with the shared dog (dog.py) and motion (anim.py).

    A  0.0   night. He sits on the floor by the bed, looking up at the hollow his years left in the blanket, down by
             her feet. "He used to sleep right there."
    B  1.5   (the same shot) he gets up, crouches to jump, looks at the height, gives up and lies down. No jump, no fall.
    C  3.35  close: she is at the edge of the bed; she wakes, looks down, and her hand comes down onto his head.
    D  4.4   the next night: she bends at the bed and sets the steps down, lets go and straightens.
       5.3   he walks up them and lies down in his spot by her feet; her feet stir.
    END 8.75 a buyer's own photo of the same steps, "Bed steps for small old dogs", "Link in bio".

Version 2, after two cold reads of version 1 (pieces/his-spot/5-check.md): the hollow moved from the bed's near half
(read as a person's side: "Or is 'he' a person who died?") to the foot of the bed, beside her feet; she is in colour,
not white; he moves from the first second; her hands bring the steps ("steps appear from nowhere"); he stays in his
spot for longer before the last card.

Version 3, after two cold reads of version 2: no picture on the wall ("another dog; maybe it died"); his grey muzzle and
white brows drawn as fur, with no line of their own ("a cap", "a visor", "a stuck-on sock"); a crouch with the hips
low, to spring, not a play bow; her head on a pillow with her body under the covers behind it, two eyes ("a bodiless
head", "a sly wink"); her whole body sets the steps down (her arms alone read as "tube arms" from nowhere); the steps'
noses rounded, as foam ("a concrete block"); the last card a second longer ("lasts about a second").

    python reel_his_spot.py              the film, its sheet and the check (the piece's stages 1 to 3 must be done)
    python reel_his_spot.py --at 0 3.1   stills of those moments, in the scratch folder named by OUT"""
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
from anim import Camera, ease, key, mix, on  # noqa: E402
from studio import FPS, H, W, Sound, caption  # noqa: E402

OUT = Path(os.environ.get("WB8_SCRATCH", tempfile.gettempdir())) / "anim" / "his-spot"
LINE = "He used to sleep right there."
BED = -106.0                             # the bed's left end, its head end: her pillow is out of the first frame,
                                         # her feet and his old spot are in it
XS, XD = 120.0, 356.0                    # where he sits on the floor; his hips once he lies on the bed
DENT_X = XD + 94                         # his spot: his own small blanket and its hollow, right under him at the end
T_B, T_C, T_D, T_D2, T_END, END = 1.5, 3.35, 4.4, 5.3, 8.75, 11.15
T_ON = T_D2 + 1.43                       # he reaches his spot
CUTS = [T_C, T_D, T_D2, T_END]
WIDE = (199.0, -255.0, 1.3)               # the last shot: the whole bed, her asleep and him in his spot
FL = ink.FLOOR_Y


def room(dent=True, sleeper=True, wiggle=0.0):
    return ink.backdrop() + ink.bed(dent=DENT_X if dent else None, sleeper=sleeper, foot=BED, head_left=True,
                                           wiggle=wiggle)


NIGHT1 = room()
NIGHT_C = room(dent=False, sleeper=False)  # the close shot: she has moved to the edge, so no shape of her further in
NIGHT_D = room(sleeper=False)              # she is up, setting the steps down; his blanket waits on the bed
STEPS = ink.steps()


# ---- his acting, in his own world (ink.dog_shapes moves him to the middle of the steps' width) ----
SIT = dog.sitting(XS, FL)
UP = -SIT["pitch"] - 38.0                # his head tipped up to the hollow
STAND_HIP = dog.P(XS + 26, FL - dog.STAND)
STAND_PAWS = dog.standing(STAND_HIP, 0.0, FL)
LIE_X = XS - 4
LIE = dog.lying(LIE_X, FL)


def breath(t):
    return 0.012 * np.sin(2 * np.pi * t / 1.9)


def act_a(t):
    """Sitting, looking up at his spot, from the first frame: a front paw lifts and taps down (he wants up), the head
    lifts to measure the height, a slow blink, the tail sweeps once."""
    lid = 0.35 + 0.65 * dog.blink(t, 1.0)
    head = UP + key(t, [(0.0, 4.0), (0.25, 4.0), (0.75, -5.0, "io"), (1.5, -2.0)])
    tap = np.sin(np.pi * np.clip((t - 0.08) / 0.4, 0, 1))          # the near front paw: up and down again
    paws = dict(SIT["paws"])
    paws["front_near"] = paws["front_near"] + dog.P(5 * tap, -16 * tap)
    return dog.pose(**{**SIT, "head": head, "paws": paws}, lid=lid, look=dog.P(0.8, -0.7), brow=-0.4,
                    squash=1 + breath(t) - 0.01 * tap, tail=58.0 - 14 * np.sin(np.pi * np.clip((t - 0.3) / 0.6, 0, 1)))


def act_b(t):
    """Up, a crouch to jump with two little wind-ups of the hips, then he gives up and lies down."""
    a = act_a(T_B)
    stand = dog.pose(hip=STAND_HIP, pitch=0.0, paws=STAND_PAWS, head=-34.0, lid=0.3, look=dog.P(0.8, -0.8), brow=-0.2,
                     tail=-6.0)
    crouch = dog.pose(hip=STAND_HIP + (-14, 26), pitch=-9.0, paws=STAND_PAWS, head=-40.0, lid=0.2, look=dog.P(0.9, -1.0),
                      brow=0.3, tail=-14.0, squash=0.93)   # hips low, chest up: loaded to spring (front down and
                                                           # hips up read as "a play bow", 2026-12-04)
    if t < T_B + 0.35:                                       # up: the hips rise past standing and settle
        u = (t - T_B) / 0.35
        p = mix(a, stand, ease(u, "back"))
        p["paws"] = dog.steps_between(a["paws"], STAND_PAWS, u)
        return p
    if t < T_B + 1.02:                                       # the crouch, then the wind-ups: he means to jump
        p = mix(stand, crouch, ease((t - T_B - 0.35) / 0.25, "wind"))
        w0 = T_B + 0.62
        bob = max(0.0, np.sin(2 * np.pi * (t - w0) / 0.2)) if w0 < t < w0 + 0.4 else 0.0
        p["hip"] = p["hip"] + (0, 6 * bob)
        p["squash"] = p["squash"] - 0.03 * bob
        return p
    give = dog.pose(hip=STAND_HIP + (-4, 4), pitch=3.0, paws=STAND_PAWS, head=-6.0, lid=0.62, look=dog.P(0.4, 0.4),
                    brow=-1.0, tail=8.0, squash=0.97)
    t1 = T_B + 1.02
    if t < t1 + 0.28:                                        # the height wins: he lets the crouch go
        return mix(crouch, give, ease((t - t1) / 0.28))
    lie = dog.pose(**{**LIE, "head": 26.0}, lid=0.55, look=dog.P(0.6, -0.9), brow=-1.0, tail=30.0)
    t2 = t1 + 0.28
    u = (t - t2) / 0.45                                      # down: front first, then the hips, a sigh as he lands
    p = mix(give, lie, ease(u))
    p["pitch"] = give["pitch"] + (lie["pitch"] - give["pitch"]) * ease(u) + 16 * np.sin(np.pi * min(u, 1))
    p["paws"] = mix(give["paws"], lie["paws"], ease(min(u * 1.25, 1)))
    p["sit"] = ease(min(max((u - 0.3) / 0.7, 0), 1))
    p["squash"] = key(t, [(t2, 0.97), (t2 + 0.45, 0.9, "in"), (t2 + 0.55, 1.0, "out")]) + breath(t)
    return p


def act_c(t):
    """On the floor, chin down, eyes up at the bed; her hand comes to rest on his head and his eyes close."""
    p = dog.pose(**{**LIE, "head": 26.0}, look=dog.P(0.5, -0.9), brow=-0.8, squash=1 + breath(t))
    p["lid"] = key(t, [(T_C, 0.55), (T_C + 0.45, 0.5), (T_C + 0.62, 0.92, "in"), (T_D, 0.95)])
    p["brow"] = key(t, [(T_C, -0.8), (T_C + 0.62, -0.2)])
    p["head"] = key(t, [(T_C, 26.0), (T_C + 0.4, 26.0), (T_C + 0.5, 31.0, "out"), (T_C + 0.78, 28.0)])  # her hand's
    p["tail"] = 30.0 - 30 * dog.blink(t, T_C + 0.75)                                                 # weight
    return p


def hx(t):
    return key(t, [(T_D2, 40.0), (T_D2 + 0.15, 52.0, "in"), (T_ON - 0.18, XD - 14, "lin"), (T_ON, XD, "out")])


def act_d(t):
    """The next night: up the steps, onto the bed, and down into his spot."""
    on_bed = ink.ground(XD) - dog.STAND
    if t < T_ON:
        w = dog.walk(hx(t), ink.ground, -145.0, edges=ink.EDGES)
        return dog.pose(**w, tail=-10 + 14 * np.sin(2 * np.pi * 2.2 * t), lid=0.3, look=dog.P(1.0, -0.4),
                        squash=1 + breath(t))
    stand = dog.pose(hip=dog.P(XD, on_bed), pitch=0.0, paws=dog.standing((XD, on_bed), 0.0, ink.ground(XD)), tail=-12.0,
                     lid=0.35, look=dog.P(1.0, -0.2))
    a = act_d(T_ON - 1e-6)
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
                        (t1 + 1.1, 27.0, "io")])            # the head lands after the body, then rests a little lower
    p["lid"] = key(t, [(t1 + 0.25, 0.5), (t1 + 0.5, 1.0)])
    p["mouth"] = "smile" if t > t1 + 0.35 else "shut"
    p["tail"] = 34 - 30 * dog.blink(t, t1 + 0.35)
    return p


def acting(t):
    if t < T_B:
        return act_a(t)
    if t < T_C:
        return act_b(t)
    if t < T_D:
        return act_c(t)
    return act_d(min(t, T_END - 1e-3))


pose_at = dog.performer(acting, T_END, cuts=[T_C, T_D, T_D2])


# ---- her ----
HER = dog.P(XS + 170, ink.TOP + ink.D[1] - 24)                     # shot C: her head, at the bed's near edge


def her(t):
    """Shot C: she lies at the near edge, the blanket up to her shoulder; she wakes, looks down, and her hand comes
    down onto his head (version 1's arm grew from under her head: now it comes out from under the blanket)."""
    head = dog.pivot(acting(t)) + (ink.OFF_X, 0) + (-8, -58)        # the back of his head, clear of his face
    edge = ink.TOP + ink.D[1]
    reach = key(t, [(T_C, 0.0), (T_C + 0.15, 0.0), (T_C + 0.47, 1.0, "out")])
    pat = 3 * np.sin(2 * np.pi * max(t - T_C - 0.55, 0) / 0.6) * (t > T_C + 0.55)   # a slow stroke once it is there
    rest = HER + (6, 64)                                              # asleep: the hand just over the edge
    wrist = rest + (head + (34, -6) - rest) * reach
    elbow = HER + (44, 40) + dog.P(-4, 52) * reach                    # from her shoulder (under the blanket, beside
    path = [HER + (62, 8), HER + (56, 30), elbow, wrist + (0, pat)]   # her head) down over the edge in its sleeve,
                                                                      # then the forearm bends in to his head
    awake = key(t, [(T_C, 0.0), (T_C + 0.07, 0.0), (T_C + 0.13, 1.0)])   # asleep, then awake: her eyes open on him
    awake *= not (T_C + 0.26 < t < T_C + 0.31)                        # a blink as her head comes round
    gaze = key(t, [(T_C + 0.1, 0.0), (T_C + 0.2, 1.0, "out")])         # her eyes go to him first, her head follows
    turn = key(t, [(T_C, 0.25), (T_C + 0.14, 0.25), (T_C + 0.44, 0.62, "io")])
    nod = key(t, [(T_C, 0.0), (T_C + 0.14, 0.0), (T_C + 0.44, 22.0, "io")])
    lean = key(t, [(T_C, 0.0), (T_C + 0.13, 0.0), (T_C + 0.35, 4.0, "io")])
    pillow = dog.smooth([HER + q for q in [(-76, 28), (-82, 4), (-62, -24), (18, -32), (54, -14), (46, 28)]], 6)
    body = dog.smooth([HER + q for q in [(6, 30), (8, 6), (34, -12), (80, -18), (150, -12), (230, -6), (230, 36)]], 6)
    return ([("pillow", pillow, ink.PILLOW, 1.0, True)] + ink.arm(path, thumb=-1, sleeve=0.36)
            + [("lump", body + (0, lean * 0.5), ink.LUMP, 1.0, True)]    # her head on a pillow, her shoulder and body
            + ink.her_head(HER + (0, lean), awake, -1, 1.0, 0.0, reach, turn, nod, (-0.9 * gaze, 0.7 * gaze)))


HER_DX = 372.0                           # shot D: where she stands at the bedside, right of the steps' top


def set_down(t):
    """Shot D's first moments: she bends at the bed, sets the steps down the last inches by their top step, lets go
    and straightens with a small smile (version 2 showed her arms alone, from the top of the frame: "tube arms",
    "steps from nowhere"). The steps' own drop and squash come back with her."""
    drop = key(t, [(T_D, -34.0), (T_D + 0.22, 0.0, "in")])
    squash = key(t, [(T_D + 0.22, 1.0), (T_D + 0.27, 0.95, "out"), (T_D + 0.37, 1.0, "io")])
    stand = person.standing(HER_DX, FL, -1)
    up = ease((t - T_D - 0.38) / 0.5)
    p = person.pose(hip=stand["hip"] + (12 * (1 - up), 44 * (1 - up)), lean=70.0 - 52.0 * up, facing=-1,
                    feet={"far": dog.P(HER_DX + 14, FL), "near": dog.P(HER_DX - 22, FL)}, hands=stand["hands"],
                    head=12.0 * (1 - up), awake=1.0, smile=up, turn=0.8 - 0.25 * up, nod=28.0 - 16.0 * up,
                    look=(0.6 + 0.2 * up, 0.9 - 0.4 * up))      # her eyes on the steps all through, her face
                                                                # coming a little round to us as she straightens
    grip = {"near": dog.P(236, -4 * ink.R + drop), "far": dog.P(198, -4 * ink.R + ink.D[1] + drop)}   # the top step
    hang = {k: p["hip"] + (stand["hands"][k] - stand["hip"]) for k in grip}
    let = ease((t - T_D - 0.32) / 0.4)
    p["hands"] = {k: mix(grip[k], hang[k], let) for k in grip}
    steps = [(n, np.column_stack([q[:, 0], q[:, 1] * squash + drop]), c, d, e) for n, q, c, d, e in STEPS]
    return person.parts(p, "far") + steps + person.parts(p, "front")


def wiggle(t):
    """Her feet tip once under the blanket as he settles against them, then rest."""
    return np.sin(np.pi * np.clip((t - T_ON - 0.95) / 0.4, 0, 1))


def shapes(t):
    if t < T_C:
        return NIGHT1 + ink.dog_shapes(pose_at(t))
    if t < T_D:
        return NIGHT_C + ink.dog_shapes(pose_at(t)) + her(t)
    if t < T_D2:
        return NIGHT_D + set_down(t)
    return room(wiggle=wiggle(t)) + STEPS + ink.dog_shapes(pose_at(t))


# ---- the camera: on ones (every frame), while the drawing changes on twos ----
def cam_x(t):
    if t < T_C:
        return key(t, [(0.0, 270.0), (T_C, 246.0, "io")])
    if t < T_D:
        return 262 + 6 * (t - T_C)
    if t < T_D2:
        return 214.0 - 8 * (t - T_D)
    return key(t, [(T_D2, 70.0), (T_ON, XD + ink.OFF_X + 40, "io"), (T_ON + 0.65, XD + ink.OFF_X + 52, "io"),
                   (T_ON + 1.5, WIDE[0], "io"), (T_END, WIDE[0] - 3)])   # then back to them both: he ended alone,
    # "wanted him beside her" (his-spot cold reader, 2026-12-04)


def cam_y(t):
    if t < T_C:
        return key(t, [(0.0, -225.0), (T_C, -205.0, "io")])
    if t < T_D:
        return -150 - 4 * (t - T_C)
    if t < T_D2:
        return -300.0 - 10 * (t - T_D)
    return key(t, [(T_D2, -170.0), (T_ON, -250.0, "io"), (T_ON + 0.65, -262.0, "io"), (T_ON + 1.5, WIDE[1], "io"),
                   (T_END, WIDE[1])])


def zoom(t):
    if t < T_C:
        return key(t, [(0.0, 2.4), (T_C, 2.6, "io")])
    if t < T_D:
        return 3.55 + 0.12 * (t - T_C) / (T_D - T_C)
    if t < T_D2:
        return 2.45 + 0.08 * (t - T_D) / (T_D2 - T_D)
    return key(t, [(T_D2, 2.15), (T_ON, 2.35, "io"), (T_ON + 0.65, 2.75, "io"), (T_ON + 1.5, WIDE[2], "io"),
                   (T_END, WIDE[2] * 1.02)])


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
        caption(over, LINE, 540, size=72, alpha=min(1.0, (3.0 - t) / 0.3))
    return ink.finish(Image.alpha_composite(im, over).convert("RGB"), t)


def sound():
    s = Sound(END)
    s.pad(0.0, END, [174.6, 220.0, 261.6], vol=0.024, attack=0.4, release=1.2)
    s.tick(0.47, hz=1300, vol=0.03, decay=0.01)                 # the paw taps down
    s.thump(T_B + 0.22, hz=95, vol=0.06, decay=0.04)            # up on his feet
    for at in (T_B + 0.67, T_B + 0.87):                         # the wind-ups, claws on the floor
        s.tick(at, hz=1500, vol=0.035, decay=0.01)
    s.hiss(T_B + 1.33, T_B + 1.85, vol=0.055, smooth=14, flutter=20)   # down, with a long sigh
    s.thump(T_B + 1.7, hz=70, vol=0.12, decay=0.06)
    s.hiss(T_C + 0.2, T_C + 0.5, vol=0.03, smooth=30)           # her hand, the sheet
    s.thump(T_C + 0.79, hz=95, vol=0.08, decay=0.05)            # one tail thump
    s.thump(T_D + 0.22, hz=60, vol=0.2, decay=0.07)             # the steps set down
    last = {}
    for t in np.arange(T_D2, T_ON, 1 / 240):                    # a soft pad each time a paw lands
        for nm, ph in dog.PHASE.items():
            n = int(np.floor((hx(t) + 145.0) / 66.5 + ph))
            if nm in last and n > last[nm]:
                s.tick(t, hz=900 if "front" in nm else 700, vol=0.05, decay=0.012)
            last[nm] = n
    s.thump(T_ON + 0.38, hz=70, vol=0.3)                        # into his spot
    s.hiss(T_ON + 0.43, T_ON + 0.75, vol=0.03, smooth=12)
    s.hiss(T_ON + 0.95, T_ON + 1.3, vol=0.02, smooth=30)        # her feet under the blanket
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
    stop = pieces.gate("up-again", "his-spot", 3) + pieces.unlisted("up-again", "his-spot", used)
    if stop:
        raise SystemExit("not made: " + "; ".join(stop))
    out = HERE / "his-spot.mp4"
    render(out, END, frame, sound(), [0.3, 1.2, 2.3, 3.2, 3.9, 4.7, 6.0, 7.6, 9.2])
    problems = check(out, cuts=CUTS)
    print(problems or "check: ok")
    pieces.write_cut("up-again", "his-spot", "brand/reels/up-again/reel_his_spot.py", out, problems)
