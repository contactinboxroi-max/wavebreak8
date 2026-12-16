"""air-mattress-year (P3 of the source by stage brief, stage 2): the owner who has slept on an air mattress beside the bed.

The piece: experts/brands/up-again/pieces/air-mattress-year/ (its idea, chain and shots files); the beats:
experts/brands/up-again/briefs/2026-12-14-source-by-stage.md, "P3". Drawn in the shared look (ink.py) with the shared
dog (dog.py) and motion (anim.py), built on reel_her_back.py.

    A  0.0  night. An air mattress on the floor by the bed; she lies on it and the old dog lies beside her on it, under
            the empty bed, looking at her. "She's slept on the floor / beside him for a year."
    B  2.4  she reaches up from the mattress and draws his small blanket over his back, a hand along him.
    C  4.0  the steps stand by the bed and no mattress; he climbs all four by himself and lies down beside her in bed.
    END 6.8 a buyer's own photo of the same steps, "Bed steps for small old dogs", "Link in bio", 2.2 s.

    python reel_air_mattress_year.py              the film, its sheet and the check (the piece's stages 1 to 3 must be done)
    python reel_air_mattress_year.py --at 0 3.1   stills of those moments, in the scratch folder named by OUT"""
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
from anim import Camera, ease, key, mix, on, two_bone  # noqa: E402
from studio import FPS, H, W, Sound, caption  # noqa: E402

OUT = Path(os.environ.get("WB8_SCRATCH", tempfile.gettempdir())) / "anim" / "air-mattress-year"
LINES = ("She's slept on the floor", "beside him for a year.")
FOOT = 30.0
T_B, T_C, T_END, END = 2.4, 4.0, 6.8, 9.0
CUTS = [T_C, T_END]
XC = 250.0                               # where he lies on the bed in C
MAT = ink.TOP + 1.5 * ink.D[1]           # the bed's top under him
SH = np.array([ink.OFF_X, 0.0])          # ink.dog_shapes puts him at the middle of the steps' width

# ---- the floor: an air mattress by the bed's near side, and her on it ----
MT = -70.0                               # its top (7.4 in)
XM0, XM1 = -40.0, 720.0
XP = 548.0                               # her pillow
AIR, AIR_TOP, AIR_END = (104, 164, 176), (136, 190, 200), (84, 140, 152)
NIGHT1 = ink.backdrop() + ink.bed(foot=FOOT)
NIGHT2 = ink.backdrop() + ink.bed(sleeper=True, head=False, foot=FOOT) + ink.steps()


def mx(x, d=0.0):
    """A point on the air mattress top: x along it, d from its near edge (0) to its far edge (1)."""
    return np.array([x, MT]) + ink.D * d


def breath(t):
    return 0.012 * np.sin(2 * np.pi * t / 1.9)


def air_mattress():
    r = 12.0
    front = dog.smooth([(XM0 + r, MT), (XM1 - r, MT), (XM1, MT + r), (XM1, -r), (XM1 - r, 0), (XM0 + r, 0), (XM0, -r), (XM0, MT + r)], 4)
    out = [("lump", ink.quad((XM0, MT), (XM0, 0), ink.D * 0.9), AIR_END, 1.0, True),
           ("lump", ink.quad((XM0, MT), (XM1, MT), ink.D * 0.9), AIR_TOP, 1.0, True),
           ("lump", front, AIR, 1.0, True)]
    for x in np.linspace(XM0, XM1, 12)[1:-1]:                      # the air beams
        out.append(("fold", np.array([(x, MT + 6), (x, -6)]), None, 1.0, True))
    return out


def pillow():
    c = mx(XP, 0.6) + (0, -14)
    return [("pillow", dog.smooth([c + (-62, 12), c + (-66, -4), c + (-30, -18), c + (40, -18), c + (74, -4), c + (68, 12)], 5),
             ink.PILLOW, 1.0, True)]


def cover(t):
    """Her small blanket, over her from her feet to her chest: the covers' top along the middle of the mattress."""
    a, b = XP - 560.0, XP - 150.0
    u = np.linspace(0, 1, 30)
    prof = np.interp(u, [0, .1, .35, .6, .8, 1], [3, 4, 4.5, 7, 8, 7.5])
    ridge = np.array([mx(x, 0.55) + (0, -h * ink.S) for x, h in zip(a + u * (b - a), prof * (1 + 0.5 * breath(t) * 4))])
    base = np.array([mx(x, 0.3) for x in np.linspace(b, a, 8)])
    return [("throw", np.vstack([ridge, base]), ink.THROW, 1.0, True),
            ("fold", np.array([mx(b - 4, 0.7) + (0, -50), mx(b + 2, 0.3) + (0, -6)]), None, 1.0, True)]


def her_head_at():
    return mx(XP - 8, 0.55) + (0, -48)


def her_a(t):
    """Her, awake, on her back on the mattress, her face turned a little to us, her eyes up at him; she smiles when
    she reaches for him."""
    h = her_head_at()
    gaze = key(t, [(0.0, 0.0), (0.6, 1.0, "out")])
    smile = key(t, [(0.0, 0.0), (T_B, 0.0), (3.1, 1.0, "io")])
    a, b = XP - 160, XP - 44
    top = [mx(x, 0.55) + (0, -44 + 8 * ((x - a) / (b - a)) ** 2) for x in np.linspace(a, b, 7)]
    low = [mx(x, 0.55) + (0, 0) for x in np.linspace(b, a, 4)]
    out = [("her_torso", dog.smooth(top + low, 4), ink.SWEATER, 1.0, True)]
    blink = dog.blink(t, 1.55)
    out += ink.her_head(h, 1.0 - 0.95 * blink, 1, 1.0, 0.0, smile, 0.3, 4.0, (-0.9 * gaze, -0.15 * gaze))
    return out


# ---- A and B: he lies beside her on the air mattress, looking at her ----
XA = 160.0                               # where he lies on the air mattress in A and B
LY = dog.lying(XA, MT)


def act_a(t):
    """Lying beside her on the air mattress, eyes on her; a slow blink, one tail thump; as she covers him his
    eyes grow heavy and his head settles."""
    cosy = key(t, [(T_B, 0.0), (3.6, 1.0, "io")])
    head = 22.0 + 3 * np.sin(2 * np.pi * t / 2.6) - 6 * cosy
    p = dog.pose(**{**LY, "head": head, "neck": -20.0},
                 lid=0.42 + 0.35 * cosy + 0.55 * dog.blink(t, 1.2), look=dog.P(0.3, 1.0), brow=-0.8,
                 squash=1 + breath(t), tail=26.0 - 24 * dog.blink(t, 2.0) + 0 * t)
    return p


def throw_on_dog(t, p):
    """His small blanket, laid over his back as her hand goes along him, rump to shoulder."""
    reach = key(t, [(2.75, 0.0), (3.55, 1.0, "io")])
    if reach <= 0.01:
        return []
    B = dog._body(p)
    xe = -36 + (84 + 36) * reach
    xs = np.linspace(-36, xe, 8)
    top = [B((x, float(np.interp(x, [-36, -28, 8, 52, 98], [-6, -34, -43, -38, -45]))))[0] for x in xs]
    low = [B((x, float(np.interp(x, [-36, 0, 60, 100], [4, 40, 40, 34]) + 3 * np.sin(x / 11))))[0] for x in xs[::-1]]
    pts = np.array(top + low, float) + SH
    out = [("throw", dog.smooth(pts, 5), ink.THROW, 1.0, True)]
    for k, x in enumerate((-4, 36, 72)):
        if x < xe - 8:
            out.append(("fold", np.array([B((x, -40 + 3 * k))[0] + SH, B((x + 4, 30))[0] + SH]), None, 1.0, True))
    return out


def arm_a(t):
    """Her near arm, out of the covers: up to his hip, then along his back to his shoulder, then back down."""
    p = pose_at(t)
    B = dog._body(p)
    sh = mx(XP - 110, 0.2) + (0, -34)
    reach = key(t, [(2.75, 0.0), (3.55, 1.0, "io")])
    up = key(t, [(2.4, 0.0), (2.95, 1.0, "out")])
    if up <= 0.02:
        return []
    pat = 5.0 * np.sin(2 * np.pi * (t - 3.55) / 0.5) * key(t, [(3.55, 0.0), (3.65, 1.0)]) if t > 3.55 else 0.0
    hand = B((-10 + 108 * reach, 44))[0] + SH + (0, pat)
    rest = sh + (-40, -6)
    w = mix(rest, hand, up)
    e = two_bone(sh, w, 10.5 * ink.S, 8.5 * ink.S, 1.0)
    return ink.arm([sh, e, w], width=38, wrist=26, thumb=1, sleeve=0.5)


def acting(t):
    return act_a(t)


# ---- C: the next night; the steps by the bed, she in it; he climbs by himself ----
def hx(t):
    return key(t, [(T_C + 0.1, -125.0), (T_C + 0.25, -112.0, "in"), (5.85, XC - 14, "lin"), (6.05, XC, "out")])


def act_c(t):
    on_bed = MAT - dog.STAND
    if t < 6.05:
        w = dog.walk(hx(t), ink.ground, -125.0, edges=ink.EDGES)
        return dog.pose(**w, tail=-10 + 14 * np.sin(2 * np.pi * 2.2 * t), lid=0.3, look=dog.P(1.0, -0.4), squash=1 + breath(t))
    stand = dog.pose(hip=dog.P(XC, on_bed), pitch=0.0, paws=dog.standing((XC, on_bed), 0.0, MAT), tail=-12.0, lid=0.35,
                     look=dog.P(1.0, -0.2))
    a = act_c(6.05 - 1e-6)
    if t < 6.18:
        p = mix(a, stand, ease((t - 6.05) / 0.13))
        p["paws"] = dog.steps_between(a["paws"], stand["paws"], (t - 6.05) / 0.13)
        return p
    b = dog.pose(**{**dog.lying(XC - 6, MAT), "head": 24.0}, lid=0.45, tail=34.0, look=dog.P(1.0, -0.6))
    u = (t - 6.18) / 0.25
    p = mix(stand, b, ease(u, "back") if u < 1 else 1.0)
    p["paws"] = mix(stand["paws"], b["paws"], ease(min(u, 1), "out"))
    p["squash"] = key(t, [(6.18, 1.04), (6.4, 0.88, "in"), (6.5, 1.02, "out"), (6.65, 1.0)]) + breath(t)
    p["mouth"] = "smile" if t > 6.5 else "shut"
    return p


def her_c(t):
    """In bed, lying back on her pillow, her hands behind her head; she smiles as he lies down beside her."""
    h = ink.HER_HEAD(FOOT)
    smile = key(t, [(6.25, 0.0), (6.6, 1.0, "io")])
    gaze = key(t, [(5.6, 0.0), (5.9, 1.0, "out")])
    turn = key(t, [(6.05, 0.12), (6.45, 0.55, "io")])
    a, b = FOOT + ink.LEN - 148, FOOT + ink.LEN - 96
    top = [ink.on_top(x, 0.55) + (0, -46 + 10 * ((x - a) / (b - a)) ** 2) for x in np.linspace(a, b, 7)]
    low = [ink.on_top(x, 0.55) + (0, 4) for x in np.linspace(b, a, 4)]
    out = [("her_torso", dog.smooth(top + low, 4), ink.SWEATER, 1.0, True)]
    for sh, el, w in (((24, 34), (56, -26), (2, -22)), ((-26, 36), (-60, -24), (-4, -20))):
        out += ink.arm([h + sh, h + el, h + w], width=30, wrist=22, thumb=1, sleeve=0.55)
    return out + ink.her_head(h, 1.0, -1, 1.0, 0.0, smile, turn, 6.0 * gaze, (-0.9 * gaze, -0.3 + 0.4 * gaze))


def acting_all(t):
    if t < T_C:
        return act_a(t)
    return act_c(min(t, T_END - 1e-3))


pose_at = dog.performer(acting_all, T_END, cuts=[T_C])


def shapes(t):
    if t < T_C:
        p = pose_at(t)
        return (NIGHT1 + air_mattress() + pillow() + cover(t) + her_a(t) + ink.dog_shapes(p) + throw_on_dog(t, p)
                + arm_a(t))
    return NIGHT2 + her_c(t) + ink.dog_shapes(pose_at(t))


# ---- the camera: on ones, while the drawing changes on twos ----
def cam_x(t):
    if t < T_C:
        return key(t, [(0.0, 335.0), (T_B, 338.0, "io"), (T_C, 325.0, "io")])
    return key(t, [(T_C, 70.0), (5.7, 350.0, "io"), (T_END, 430.0)])


def cam_y(t):
    if t < T_C:
        return key(t, [(0.0, -215.0), (T_B, -215.0), (T_C, -225.0, "io")])
    return key(t, [(T_C, -200.0), (5.7, -300.0, "io"), (T_END, -315.0)])


def zoom(t):
    if t < T_C:
        return key(t, [(0.0, 1.95), (T_B, 1.98, "io"), (T_C, 2.15, "io")])
    return key(t, [(T_C, 2.2), (5.7, 2.25, "io"), (T_END, 2.35, "io")])


CAM = Camera(W, H, cam_x, cam_y, zoom)


def frame(t):
    if t >= T_END:
        from reel_stubborn_dog import end_card
        return ink.finish(end_card(t - T_END), t)
    k = int(round(on(t, 2) * FPS))
    td = max(on(t, 2), max([0.0] + [c for c in CUTS if c <= t]))
    im = Image.fromarray(ink.draw(shapes(td), CAM, t, k)).convert("RGBA")
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if t < 3.3:
        a = min(1.0, (3.3 - t) / 0.3)
        caption(over, LINES[0], 300, size=72, alpha=a)
        caption(over, LINES[1], 386, size=72, alpha=a)
    return ink.finish(Image.alpha_composite(im, over).convert("RGB"), t)


def sound():
    s = Sound(END)
    s.pad(0.0, END, [174.6, 220.0, 261.6], vol=0.024, attack=0.4, release=1.2)
    s.hiss(0.9, 1.4, vol=0.025, smooth=30)                      # her breath
    s.thump(1.6, hz=80, vol=0.05, decay=0.05)                   # his tail
    s.hiss(2.5, 3.0, vol=0.05, smooth=18)                       # her arm in the covers
    s.hiss(3.0, 3.6, vol=0.05, smooth=14, flutter=12)           # the blanket drawn over him
    last = {}
    for t in np.arange(T_C, 6.05, 1 / 240):
        for nm, ph in dog.PHASE.items():
            n = int(np.floor((hx(t) + 125.0) / 66.5 + ph))
            if nm in last and n > last[nm]:
                s.tick(t, hz=900 if "front" in nm else 700, vol=0.05, decay=0.012)
            last[nm] = n
    s.thump(6.4, hz=70, vol=0.25)                               # down beside her
    s.bell(T_END + 0.6, 783.99, vol=0.06, decay=0.8)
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
    stop = pieces.gate("up-again", "air-mattress-year", 3) + pieces.unlisted("up-again", "air-mattress-year", used)
    if stop:
        raise SystemExit("not made: " + "; ".join(stop))
    out = HERE / "air-mattress-year.mp4"
    render(out, END, frame, sound(), [0.3, 1.2, 2.2, 3.0, 3.8, 4.8, 5.8, 6.6])
    problems = check(out, cuts=CUTS)
    print(problems or "check: ok")
    pieces.write_cut("up-again", "air-mattress-year", "brand/reels/up-again/reel_air_mattress_year.py", out, problems)
