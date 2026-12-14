"""never-use-them (C3 of the books test, the current way arm): the old dog everyone said would never use the steps
(2026-12-04).

The piece: experts/brands/up-again/pieces/never-use-them/ (its idea, chain and shots files). Drawn in the look the
owner picked on 2026-12-04 (ink.py), with the shared dog (dog.py), her (ink.her_head) and motion (anim.py), in his-spot's
bedroom: the bed's head end at the left, the steps against its near side.

    A  0.0   evening. He sits on the floor by the new steps, face in profile, eyeing them; he leans in and sniffs the
             bottom step. "Everyone said he'd never use them."
    B  1.9   (the same shot) he gets up backing away from them, eyes still on them, turns his back on them and lies
             down, facing away.
    C  3.6   close: a treat drops onto the second step and bounces.
       4.1   (wide again) his ear lifts and he looks up; he gets up, turns, walks to the steps, puts his front paws up on
             the first one and eats the treat off the second; then his paws come down and he sits at the foot of the
             steps, looking up them: not yet. (One treat does not do it: how fast an old dog learns them is not known,
             experts/brands/up-again/product.md, and the page promises 14 days, so no film shows it at once.)
    D  7.0   later, at night: close, she is asleep, her head on the pillow.
       7.6   he walks up all four steps by himself, onto the bed, and lies down by her feet; a slow blink, one thump
             of his tail.
    END 11.0 a buyer's own photo of the same steps, "Bed steps for small old dogs", "Link in bio", 2.4 s.

    python reel_never_use.py              the film, its sheet and the check (the piece's stages 1 to 3 must be done)
    python reel_never_use.py --at 0 3.1   stills of those moments, in the scratch folder named by OUT"""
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

OUT = Path(os.environ.get("WB8_SCRATCH", tempfile.gettempdir())) / "anim" / "never-use"
LINE = "Everyone said he'd never use them."
BED = -210.0                             # the bed's head end, at the left: its headboard just out of the first frame
XS = -158.0                              # his seat, left of the steps, his nose clear of them
HB = -230.0                              # his hips once he has backed away; he turns about the same point
XE = -84.0                               # his hips with his front paws up on the first step
XD = 278.0                               # his hips on the bed, by her feet
XF = -150.0                              # his seat at the foot of the steps, after the treat
TREAT = np.array([85.0, ink.ground(85.0)])  # on the second tread, where his nose reaches from the first
T_B, T_C, T_C2, T_D, T_D2, T_END = 1.9, 3.6, 4.1, 7.0, 7.6, 11.0
END = T_END + 2.4
T_ON = T_D2 + 1.35                       # he reaches the bed
CUTS = [T_C, T_C2, T_D, T_D2, T_END]
WIDE = (95.0, -255.0, 1.3)                # the last shot: the whole bed, her asleep and him by her feet
FL = ink.FLOOR_Y
TURN1, TURN2 = (2.65, 2.87), (4.86, 5.06)  # his two turns: away from the steps, back to them


def room(sleeper):
    return ink.backdrop() + ink.bed(sleeper=sleeper, foot=BED, head_left=True) + ink.steps()


EVENING, NIGHT = room(False), room(True)


def breath(t):
    return 0.012 * np.sin(2 * np.pi * t / 1.9)


# ---- his acting, in his own world, facing right; flip(t) says when he is drawn facing left ----
SIT = dog.sitting(XS, FL)
BACK_HIP = dog.P(HB, FL - dog.STAND)
BACK_PAWS = dog.standing(BACK_HIP, 0.0, FL)


def act_a(t):
    """Sitting, eyeing the steps; he leans in from the hips and sniffs the bottom step, then sits back."""
    lean = key(t, [(0.55, 0.0), (0.95, 1.0, "io"), (1.45, 1.0), (1.8, 0.2, "io")])
    sniff = 3.0 * np.sin(2 * np.pi * 7 * t) * (0.95 < t < 1.45)
    return dog.pose(**{**SIT, "pitch": SIT["pitch"] + 22 * lean, "head": -SIT["pitch"] - 6 + 30 * lean + sniff},
                    lid=0.32 + 0.6 * dog.blink(t, 0.3), look=dog.P(1.0, 0.3 + 0.5 * lean), brow=0.4 * (1 - lean),
                    squash=1 + breath(t), tail=40.0 + 10 * lean)


def back_pose(**kw):
    return dog.pose(**{**dict(hip=BACK_HIP, pitch=0.0, paws=BACK_PAWS, head=8.0, lid=0.4, look=dog.P(1.0, 0.4),
                              brow=0.7, tail=4.0), **kw})


def act_b(t):
    """Up, backing away from the steps with his eyes on them, a turn away (drawn by flip), and down, facing away: no."""
    a, back = act_a(T_B), back_pose()
    if t < T_B + 0.55:                                        # up off his seat and back, the steps still in his eyes
        u = (t - T_B) / 0.55
        p = mix(a, back, ease(u))
        p["paws"] = dog.steps_between(a["paws"], BACK_PAWS, u)
        return p
    if t < TURN1[1]:
        return back
    lie = dog.pose(**{**dog.lying(HB, FL), "head": 24.0}, lid=0.6, look=dog.P(0.5, 0.4), brow=-0.3, tail=20.0)
    u = (t - TURN1[1]) / 0.45                                 # down, front first, with a sigh
    p = mix(back, lie, ease(u))
    p["pitch"] = back["pitch"] + (lie["pitch"] - back["pitch"]) * ease(u) + 14 * np.sin(np.pi * min(u, 1))
    p["paws"] = mix(back["paws"], lie["paws"], ease(min(u * 1.25, 1)))
    p["sit"] = ease(min(max((u - 0.3) / 0.7, 0), 1))
    p["squash"] = key(t, [(TURN1[1] + 0.3, 1.0), (TURN1[1] + 0.45, 0.92, "in"), (TURN1[1] + 0.55, 1.0, "out")]) + breath(t)
    p["mouth"] = "puff" if TURN1[1] + 0.45 < t < TURN1[1] + 0.85 else "shut"
    return p


def walk_to(t, x, t0):
    """Walking right with his hips at x (the walk counted from HB); the first 0.15 s blends his paws from standing."""
    w = dog.walk(x, ink.ground, HB, edges=ink.EDGES)
    blend = ease(min((t - t0) / 0.15, 1.0))
    if blend < 1:
        w["paws"] = mix(BACK_PAWS, w["paws"], blend)
    return w


def act_c(t):
    """Lying, facing away; his ear lifts at the treat's sound and he looks up; he gets up, turns back, walks to the
    steps, front paws up on the first one, eats the treat off the second; paws down, he sits at the foot of the steps
    and looks up them."""
    lie = act_b(T_C - 1e-3)
    if t < 4.62:                                              # the ear, then his face up toward the sound
        p = dict(lie)
        p["ear"] = -16 * dog.blink(t, T_C2 + 0.08)
        p["head"] = key(t, [(T_C2 + 0.15, 24.0), (T_C2 + 0.35, -8.0, "out")])
        p["lid"] = key(t, [(T_C2 + 0.1, 0.6), (T_C2 + 0.2, 0.15)])
        p["brow"] = 0.5
        if t > T_C2 + 0.3:                                    # his eye goes back toward the sound, his head still in
            p["look"] = dog.P(1.0, -0.3)                      # profile (turned to us, "a different, puppyish dog":
                                                              # both C3 cold readers, 2026-12-04)
        p["squash"] = 1 + breath(t)
        return p
    up = back_pose(head=4.0, lid=0.15, look=dog.P(1.0, 0.2), brow=0.5, tail=0.0)
    if t < TURN2[1]:                                          # up, still facing away until he turns
        u = min((t - 4.62) / 0.24, 1.0)
        p = mix(lie, up, ease(u))
        p["paws"] = dog.steps_between(lie["paws"], BACK_PAWS, u)
        return p
    t_walk = TURN2[1] + 0.05
    if t < 5.75:                                              # to the steps: his front paws up on the first one
        w = walk_to(t, key(t, [(t_walk, HB), (5.7, XE, "io")]), t_walk)
        return dog.pose(**w, tail=6 + 10 * np.sin(2 * np.pi * 2.2 * t), lid=0.15, look=dog.P(1.0, 0.5), brow=0.4,
                        squash=1 + breath(t))
    w = walk_to(t, XE, t_walk)
    eat = key(t, [(5.75, 0.0), (5.92, 1.0, "io"), (6.05, 1.0), (6.2, 0.0, "io")])    # down to the treat and up again
    chew = (6.05 < t < 6.3) and int(t * 12) % 2 == 0
    paws_up = dog.pose(**{**w, "head": w["head"] + 58 * eat, "neck": -55 * eat}, tail=8.0, lid=0.2,  # his neck dips
                       look=dog.P(1.0, 0.7 * eat), mouth="puff" if chew else "shut",     # so his nose reaches the
                       squash=1 + breath(t))                                              # second step
    if t < 6.25:
        return paws_up
    sit = dog.sitting(XF, FL)                                 # paws down, back, and sitting, looking up the steps
    look_up = key(t, [(6.55, 0.0), (6.85, 1.0, "out")])
    seat = dog.pose(**{**sit, "head": -sit["pitch"] + 4 - 40 * look_up}, lid=0.3 - 0.1 * look_up, tail=20.0,
                    look=dog.P(1.0, 0.2 - 0.9 * look_up), brow=0.3 - 0.6 * look_up, squash=1 + breath(t))
    a = act_c(6.25 - 1e-3)
    u = (t - 6.25) / 0.4
    p = mix(a, seat, ease(u))
    p["paws"] = dog.steps_between(a["paws"], sit["paws"], u)
    return p


def hx(t):
    return key(t, [(T_D2, XE), (T_D2 + 0.12, XE + 10, "in"), (T_ON - 0.18, XD - 14, "lin"), (T_ON, XD, "out")])


def act_d(t):
    """At night: up the four steps by himself, onto the bed, and down by her feet; a slow blink, one thump of his
    tail."""
    on_bed = ink.ground(XD) - dog.STAND
    if t < T_ON:
        w = dog.walk(hx(t), ink.ground, HB, edges=ink.EDGES)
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
    if t < T_D:
        return act_c(t)
    return act_d(min(t, T_END - 1e-3))


def flip(t):
    """1 facing right, -1 facing left; through zero in each turn, the way a cut-out dog turns on paper."""
    if t < TURN1[0] or t >= TURN2[1]:
        return 1.0
    if t < TURN1[1]:
        return float(np.cos(np.pi * ease((t - TURN1[0]) / (TURN1[1] - TURN1[0]))))
    if t < TURN2[0]:
        return -1.0
    return -float(np.cos(np.pi * ease((t - TURN2[0]) / (TURN2[1] - TURN2[0]))))


# the moments his face swaps between side and front, mid-turn and as he looks up and gets up again
SWAPS = [T_C2 + 0.3, 4.62] + [t for t in np.arange(0, T_END, 1 / 120)
                              if (abs(flip(t)) < 0.45) != (abs(flip(t - 1 / 120)) < 0.45)]
pose_at = dog.performer(acting, T_END, cuts=[T_C2, T_D2], swaps=SWAPS)


def him(t):
    p = pose_at(t)
    s = flip(t)
    if abs(s) < 0.45:
        p["face"] = "front"                                   # mid-turn he faces us for a moment
    shapes = ink.dog_shapes(p)
    if s == 1.0:
        return shapes
    cx = p["hip"][0] + ink.OFF_X + dog.L * 0.45               # he turns about the middle of his body
    return [(n, np.column_stack([cx + (q[:, 0] - cx) * s, q[:, 1]]), c, d, e) for n, q, c, d, e in shapes]


def treat(t):
    """A small biscuit dropped onto the second step: it falls in, bounces once and rests, until he eats it."""
    if t < T_C + 0.12 or t > 5.98:
        return []
    y = key(t, [(T_C + 0.12, -160.0), (T_C + 0.3, 0.0, "in"), (T_C + 0.38, -9.0, "out"), (T_C + 0.46, 0.0, "in")])
    c = TREAT + (0, y - 6)
    bone = [c + (-10, -3), c + (-14, -7), c + (-8, -9), c + (-5, -5), c + (5, -5), c + (8, -9), c + (14, -7), c + (10, -3),
            c + (14, 1), c + (8, 3), c + (5, -1), c + (-5, -1), c + (-8, 3), c + (-14, 1)]
    return [("tag", dog.smooth(bone, 4), (178, 128, 80), 1.0, True)]


def shapes(t):
    if t < T_C:
        return EVENING + him(t)
    if t < T_C2:
        return EVENING + treat(t)
    if t < T_D:
        return EVENING + treat(t) + him(t)
    if t < T_D2:
        return NIGHT                                          # her, asleep; he is not in this shot
    return NIGHT + him(t)


# ---- the camera: on ones (every frame), while the drawing changes on twos ----
def cam_x(t):
    if t < T_C:
        return key(t, [(0.0, -40.0), (T_B, -50.0), (2.2, -55.0), (3.3, -190.0, "io")])
    if t < T_C2:
        return 85.0
    if t < T_D:
        return key(t, [(T_C2, -185.0), (4.9, -185.0), (5.8, 20.0, "io"), (6.3, 20.0), (6.8, -20.0, "io")])
    if t < T_D2:
        return key(t, [(T_D, -232.0), (T_D2, -226.0)])        # close on her face
    return key(t, [(T_D2, 45.0), (T_D2 + 0.2, 55.0, "in"), (T_ON, 290.0, "io"), (T_ON + 0.65, 300.0, "io"),
                   (T_ON + 1.5, WIDE[0], "io"), (T_END, WIDE[0] - 3)])   # then back to them both: he ended alone, her
    # out of the shot, "the snuggle is never shown" (C3 cold readers, 2026-12-04)


def cam_y(t):
    if t < T_C:
        return key(t, [(0.0, -200.0), (T_C, -190.0, "io")])
    if t < T_C2:
        return -110.0
    if t < T_D:
        return key(t, [(T_C2, -190.0), (6.3, -175.0, "io")])
    if t < T_D2:
        return -300.0
    return key(t, [(T_D2, -200.0), (T_ON, -290.0, "io"), (T_ON + 0.65, -293.0), (T_ON + 1.5, WIDE[1], "io"), (T_END, WIDE[1])])


def zoom(t):
    if t < T_C:
        return key(t, [(0.0, 2.4), (T_B, 2.5, "io"), (3.3, 2.4, "io")])
    if t < T_C2:
        return 5.0 + 0.2 * (t - T_C) / (T_C2 - T_C)
    if t < T_D:
        return key(t, [(T_C2, 2.4), (5.8, 2.6, "io"), (6.3, 2.6), (6.8, 2.25, "io")])
    if t < T_D2:
        return key(t, [(T_D, 4.4), (T_D2, 4.6)])
    return key(t, [(T_D2, 2.3), (T_ON + 0.65, 2.42, "io"), (T_ON + 1.5, WIDE[2], "io"), (T_END, WIDE[2] * 1.02)])


CAM = Camera(W, H, cam_x, cam_y, zoom)


def frame(t):
    if t >= T_END:
        from reel_stubborn_dog import end_card
        return ink.finish(end_card(t - T_END), t)
    k = int(round(on(t, 2) * FPS))                              # a new drawing every second frame, never one from
    td = max(on(t, 2), max([0.0] + [c for c in CUTS if c <= t]))  # before a cut
    im = Image.fromarray(ink.draw(shapes(td), CAM, t, k)).convert("RGBA")
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if t < 3.3:
        caption(over, LINE, 520, size=68, alpha=min(1.0, (3.3 - t) / 0.3))
    return ink.finish(Image.alpha_composite(im, over).convert("RGB"), t)


def sound():
    s = Sound(END)
    s.pad(0.0, END, [174.6, 220.0, 261.6], vol=0.024, attack=0.4, release=1.2)
    for at in np.arange(0.95, 1.45, 0.14):                      # sniffs
        s.hiss(at, at + 0.06, vol=0.03, smooth=8)
    s.thump(T_B + 0.15, hz=95, vol=0.05, decay=0.04)            # up
    for at in (T_B + 0.25, T_B + 0.42):                         # backing away, claws on the floor
        s.tick(at, hz=1400, vol=0.03, decay=0.01)
    s.thump(TURN1[1] + 0.4, hz=70, vol=0.1, decay=0.06)         # down, a long sigh
    s.hiss(TURN1[1] + 0.45, TURN1[1] + 0.95, vol=0.05, smooth=14, flutter=20)
    s.tick(T_C + 0.3, hz=900, vol=0.06, decay=0.02)             # the treat lands, and bounces
    s.tick(T_C + 0.46, hz=1000, vol=0.03, decay=0.015)
    for at in np.arange(5.15, 5.7, 0.16):                       # paws to the steps
        s.tick(at, hz=800, vol=0.045, decay=0.012)
    for at in (6.08, 6.16, 6.24):                               # crunch
        s.tick(at, hz=2200, vol=0.035, decay=0.008)
    s.thump(6.55, hz=90, vol=0.045, decay=0.04)                 # paws down, he sits
    for at in np.arange(T_D2 + 0.15, T_ON, 0.17):               # up the steps, soft on the foam
        s.tick(at, hz=700, vol=0.04, decay=0.012)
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
    stop = pieces.gate("up-again", "never-use-them", 3) + pieces.unlisted("up-again", "never-use-them", used)
    if stop:
        raise SystemExit("not made: " + "; ".join(stop))
    out = HERE / "never-use-them.mp4"
    render(out, END, frame, sound(), [0.3, 1.2, 2.2, 3.1, 3.8, 4.5, 5.4, 6.0, 6.8, 7.3, 8.3, 9.6, 11.4])
    problems = check(out, cuts=CUTS)
    print(problems or "check: ok")
    pieces.write_cut("up-again", "never-use-them", "brand/reels/up-again/reel_never_use.py", out, problems)
