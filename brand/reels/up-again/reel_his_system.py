"""his-system (B2 of the books test, the books arm): the old dog who has trained his person (2026-12-06).

The piece: experts/brands/up-again/pieces/his-system/ (its idea, chain and shots files). Drawn in the look the owner
picked on 2026-12-04 (ink.py), with the shared dog (dog.py), her (person.py) and motion (anim.py), so the two arms of
the test differ only in the idea.

    A  0.0   night, inside, no window. She sits up in bed reading an open book, propped on a big pale blue pillow
             against the headboard, its near corner sticking out from behind her along the covers beside her. He sits
             on the floor at the bedside below her, chin up, the long look, grey on his snout and chin, grey brows;
             the steps stand right behind him. "He's 14 and he has a system." (on screen until the
             last card). She never looks up from her book until the end.
       0.85  a loud sigh: his chest heaves up, then all of it out, his head drops. She reads on.
       1.6   front paws up on the mattress edge, hind legs crouched, his weight on the bed, head low: pat, pat.
       2.35  both paws up, his nose stretched up at her book. Nothing.
       2.85  he gets down, looks up at her once more, looks off to the steps and turns to them by himself. The camera
             draws back to the two of them and the steps, and pans with him as he climbs.
       3.6   he walks up the steps by himself; she reads on.
    B  4.85  a cut, closer, as he arrives on the bed: from here he is drawn at 0.78, plainly smaller than her upper body
             beside her. He turns on the bed, trots back to her and takes the corner of her pillow in his teeth where
             it sticks out on the covers, well clear of her hip.
       6.05  he backs away pulling it, three tugs over 1.1 s: it comes out from behind her, tips over and is dragged
             flat across the bed well clear of her, while she reads. The camera draws back a little to hold it all.
       7.2   with nothing behind her she sinks back a little and stops.
       7.5   she lowers the open book to her lap and turns her head to him: her eyes larger and rounder, ringed in
             ink, brows high, a small flat mouth. Held to the last card, 1.25 s.
       7.6   he steps onto her pillow, a stuffed pillow lying a little askew, and lies down on it.
    END 9.0  a buyer's own photo of the same steps, "Bed steps for small old dogs", "Link in bio".

Version 3 answers a fresh reader of version 2 (2026-12-06), who did not see the pillow taken ("he walks back to her
and curls up in her lap"): the pillow is big and light behind her from frame 1, the pull takes 0.8 s and drags it
clear of her, she drops back in a beat of its own, and the end is a held two shot with nothing over his head; his
face on the bed turn is drawn whole with both ears; the sigh is in his body, no lines; her pointing arm bends at the
elbow; the camera holds her whole while he climbs; the line stays up until the last card.

Version 4 answers reader 22 on version 3 (2026-12-06), who got the system and laughed at the pillow theft: the
window is gone (night from frame 0, nothing behind the line in any frame); the pulled pillow keeps its stuffing (a lit
top, a shaded near side fat in the middle, pinched corners, laid a little askew); the book is one size and shape in
every frame and ends on her lap as a book; he begs crouched, his weight on the bed, head low; and on the bed he is
drawn smaller, cut to at 5.15 s so his size never changes inside a shot. At 0.78 on the floor his front paws reach
the 21 in mattress edge only bolt upright, which is the human stand reader 22 named, so the floor shot keeps his size.

Version 5 answers reader 26 on version 4 (2026-12-06), who read it right ("he pulls the pillow away from behind her
and lies down on it"): she no longer points him to the steps ("the system looks like hers, not his"), so she reads
on through all of it and he goes up by himself; she reacts at the end ("she has lost her backrest and doesn't react
at all, which kills the payoff"); the book is an open book in every frame ("a flat red triangle, almost a heart");
his grey muzzle is a third bigger and plainly grey, his brows grey ("his muzzle is barely grey"), drawn inside his
head's ink line so it never runs into the pillow; his turns are three quarter, his face never to us.

Version 6 answers reader 29 on version 5 (2026-12-06), who got the story ("the system is: take the stairs, then steal
her pillow") but "only got the theft on a second look": his grey is on his snout and chin only, as in the C films ("the
dog's whole face goes grey and reads like a helmet or mask"); the pillow's corner sticks out on the covers beside her
from frame 1 and he takes it there, his head well clear of her ("it reads as nuzzling her bottom, not grabbing a
pillow"); and she reacts big enough for a phone, from 7.5 s ("the woman never reacts once ... the theft has no victim
moment").

Version 7 answers reader 30 on version 6 (2026-12-06), who read it right ("ask, skip the waiting, take the stairs,
steal her spot"): the camera pans with him up the steps and frames the bed shot so his whole body keeps a clear margin
inside the frame (in v6 his head met the right edge from 4.8 to 5.7 s); the pull is 1.1 s, 0.3 s taken from the
begging, and drags the pillow out from behind her and across the bed, ending 60 px further from her ("small and quick,
I nearly missed that the pillow had moved"); her open eyes are her own ink dot, larger and rounder, ringed in a line
of her face's family with the book's warm white inside ("pasted on", "in a different style from the rest").

Kept from the C films (the brief: the arms differ only in the idea): the ink look, the same dog and the same woman,
the bed seen from its side with the headboard and mattress depth from frame 1, the real steps (ink.steps), one line
inside studio.SAFE, no voice, the sound made here, the same end card. New here, drawn in this script with the shared
helpers: her sitting up (person.py, her legs under the covers), the book, the pillow and the pull. No jump, no fall:
he stands up with his front paws on the bed's edge and gets down again on his own four feet.

    python reel_his_system.py              the film, its sheet and the check (the piece's stages 1 to 3 must be done)
    python reel_his_system.py --at 0 3.1   stills of those moments, in the scratch folder named by OUT"""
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
from anim import Camera, ease, key, mix, on, rot  # noqa: E402
from studio import FPS, H, W, Sound, caption  # noqa: E402

OUT = Path(os.environ.get("WB8_SCRATCH", tempfile.gettempdir())) / "anim" / "his-system"
LINE = "He's 14 and he has a system."
P = dog.P
S = ink.S
FL = ink.FLOOR_Y
MAT = ink.TOP + 1.5 * ink.D[1]           # the mattress under him, in his lane
EDGE = ink.TOP + ink.D[1] - 3            # the mattress' near top edge, where his front paws go
BED = -250.0                             # the bed's head end, at the left: the headboard
DEP = 0.45                               # how far into the bed she sits (0 the near edge, 1 the far)
DX = 30.0                                # she sits this far out from the board: the pillow shows between

T_B, T_C, T_D = 0.85, 1.6, 2.35              # the sigh, the paw, the nose (0.3 s shorter in all than v6: the pull
T_DOWN, T_E = 2.85, 3.05                     # has it); he gets down; he looks off to the steps (nobody points)
T_T1 = (3.3, 3.55)                           # he turns round to the steps
T_W = 3.6                                    # he sets off up them
T_TOP = 4.85                                 # on the bed
T_T2 = (4.85, 5.1)                           # he turns round on the bed
T_P = 5.85                                   # his nose down to the pillow's corner
T_PULL = (6.05, 7.15)                        # the pull, three tugs over 1.1 s (v6's 0.8 s was "small and quick, I
                                             # nearly missed that the pillow had moved": reader 30)
T_FALL = 7.2                                 # she sinks back a little into nothing, and stops
T_LIE = 7.6                                  # he steps onto her pillow and lies down
T_LOOK = 7.5                                 # she lowers her book and turns her head to him, eyes wide: held to the
                                             # card (v5's look at 7.95 "did not read at sheet size": reader 29)
T_END, END = 9.0, 11.4
TC = T_TOP                                   # a cut as he arrives on the bed: from here on he is drawn smaller
CUTS = [TC, T_END]

H0 = -215.0 + DX                         # his seat, in his own world (he faces right there; drawn mirrored until T_T1)
AX1 = H0 + ink.OFF_X + dog.L * 0.45      # the line he is mirrored about while he faces left
XT = 300.0                               # his hips on the bed when he turns there
AX2 = XT + ink.OFF_X + dog.L * 0.45
XW = 752.0                               # his hips at her pillow's corner, in the mirrored world: his head clear of her hip
XB = 441.0                               # backed up with it: 60 px further on the page than v6, so the pillow
                                         # travels well clear of her
XL = 624.0                               # where he lies down on it: his nose well clear of her hand and book
K = 0.78                                 # on the bed, beside her, he is drawn this much smaller (v3 reader 22: "nearly
                                         # as big as her upper body"); the same size all through that shot


def top(x, d=DEP):
    return ink.on_top(x, d)


def drawn(x):
    """His own world's x as drawn, once he faces left on the bed."""
    return 2 * AX2 - (x + ink.OFF_X)


# ---- the room: the bed with its own pillow taken off it (hers is the big one behind her) ----
ROOM = ([s for s in ink.backdrop() if s[0] not in ("window", "sky", "moon", "bar")]    # no window: it popped in
        + [s for s in ink.bed(foot=BED, head_left=True) if s[0] != "pillow"])          # and ran into the words
STEPS = ink.steps()


# ---- his acting, in his own world: facing right; mirrored where he faces left ----
SIT = dog.sitting(H0, FL)
UP = -SIT["pitch"] - 42.0                # his chin up at her


def breath(t):
    return 0.012 * np.sin(2 * np.pi * t / 1.9)


def act_a(t):
    """Sitting at the bedside, chin up, the long look at her; a slow blink, his head tipping once."""
    lid = 0.25 + 0.75 * dog.blink(t, 0.6)
    head = UP + 3 * np.sin(np.pi * np.clip((t - 0.15) / 0.7, 0, 1))
    return dog.pose(**{**SIT, "head": head}, lid=lid, look=P(0.9, -0.9), brow=-0.8, squash=1 + breath(t), tail=40.0)


def act_b(t):
    """The sigh, in his body: a big breath in, chest and chin up, then all of it out through his cheeks, his chest
    sinking and his head dropping (three small breath lines beside him read as "a stray mark": v2's reader)."""
    p = act_a(T_B)
    inhale = ease((t - T_B) / 0.36)
    exhale = ease((t - T_B - 0.4) / 0.34)
    p["squash"] = 1 + 0.13 * inhale - 0.28 * exhale + breath(t)
    p["head"] = UP - 12 * inhale + 46 * exhale
    p["pitch"] = SIT["pitch"] - 7 * inhale + 7 * exhale
    p["mouth"] = "puff" if T_B + 0.38 < t < T_B + 0.78 else "shut"
    p["lid"] = 0.25 + 0.5 * exhale
    p["brow"] = -0.8 - 0.2 * exhale
    return p


def rear(u, both, nod=0.0):
    """Front paws on the mattress' near edge, his hind legs crouched and set back, his weight leaning onto the bed,
    his head low and his eyes up at her: a small old dog asking (bolt upright on straight hind legs, chin high, he
    read as "oddly human and not old": v3 reader 22). u 0 to 1: how far he stretches up, for her book."""
    pitch = -50.0 - 6.0 * u
    paws = {"hind_far": P(H0 - 16, FL), "hind_near": P(H0 - 4, FL),
            "front_near": P(H0 + 90 + 4 * u, EDGE),
            "front_far": P(H0 + 80 + 8 * u, EDGE) if both else P(H0 + 58, EDGE + 62)}
    return dog.pose(hip=P(H0 - 6, FL - 58 - 6 * u), pitch=pitch, paws=paws, head=-pitch + 14 - 40 * u + nod,
                    lid=0.3, look=P(0.5, -1.0), brow=-0.7, tail=8.0)


def act_c(t):
    """Up on his hind legs, one paw on the mattress: pat, pat."""
    a = act_b(T_C)
    b = rear(0.0, False)
    u = (t - T_C) / 0.3
    if u < 1:
        p = mix(a, b, ease(u, "back"))
        p["paws"] = mix(a["paws"], b["paws"], ease(u))
        p["sit"] = 1 - ease(u)
        return p
    pat = sum(np.sin(np.pi * np.clip((t - s) / 0.14, 0, 1)) for s in (T_C + 0.4, T_C + 0.58))
    b["paws"]["front_near"] = b["paws"]["front_near"] + P(0, -9 * pat)
    b["squash"] = 1 + breath(t)
    b["tail"] = 20 + 18 * np.sin(2 * np.pi * (t - T_C) / 0.5)
    return b


def act_d(t):
    """Both paws up, the stretch, his nose up at her book; she reads on, and he holds the look."""
    a = act_c(T_D)
    u = ease((t - T_D) / 0.3, "back")
    boop = np.sin(np.pi * np.clip((t - T_D - 0.28) / 0.16, 0, 1))
    p = rear(u, True, nod=-12 * boop)
    if t < T_D + 0.3:
        q = mix(a, p, ease((t - T_D) / 0.3))
        q["paws"] = mix(a["paws"], p["paws"], ease((t - T_D) / 0.3))
        return q
    p["hip"] = p["hip"] + (0, -5 * boop)
    p["lid"] = 0.25 + 0.75 * dog.blink(t, T_D + 0.3)
    p["look"] = P(0.4, -1.0)
    return p


def act_e(t):
    """He gets down onto his four feet and waits, looking up at her; she reads on; he looks off to the steps and turns
    round to them by himself (the turn is flip())."""
    a = act_d(T_DOWN)
    hip = P(H0, FL - dog.STAND)
    stand = dog.pose(hip=hip, pitch=0.0, paws=dog.standing(hip, 0.0, FL), head=-34.0, lid=0.3, look=P(0.6, -0.9),
                     brow=-0.6, tail=0.0)
    u = (t - T_DOWN) / 0.3
    if u < 1:
        p = mix(a, stand, ease(u))
        p["paws"] = dog.steps_between(a["paws"], stand["paws"], u)
        return p
    stand["head"] = key(t, [(T_E + 0.15, -34.0), (T_E + 0.27, -24.0, "io"), (T_T1[1], 6.0, "io")])  # off to the steps
    stand["look"] = P(0.9, key(t, [(T_E + 0.15, -0.9), (T_E + 0.27, 0.3)]))
    stand["squash"] = 1 + breath(t)
    return stand


def hx(t):
    return key(t, [(T_W, H0), (T_W + 0.15, H0 + 14, "in"), (T_TOP - 0.15, XT - 12, "lin"), (T_TOP, XT, "out")])


def act_w(t):
    """Up the steps by himself and onto the bed."""
    w = dog.walk(hx(t), ink.ground, H0, edges=ink.EDGES)
    return dog.pose(**w, tail=-6 + 12 * np.sin(2 * np.pi * 2.2 * t), lid=0.3, look=P(1.0, -0.3), squash=1 + breath(t))


def mx(t):
    return key(t, [(T_T2[1], XT), (T_T2[1] + 0.12, XT + 16, "in"), (T_P - 0.12, XW - 14, "lin"), (T_P, XW, "out")])


def act_back(t):
    """Turned round on the bed (drawn mirrored), he trots back along it to her pillow."""
    if t < T_T2[1]:
        p = act_w(T_TOP - 1e-6)
        stand = dog.pose(hip=P(XT, MAT - dog.STAND), pitch=0.0, paws=dog.standing(P(XT, MAT - dog.STAND), 0.0, MAT),
                         head=-6.0, lid=0.3, look=P(0.8, -0.2), tail=-8.0)
        u = (t - T_TOP) / 0.12
        q = mix(p, stand, ease(min(u, 1)))
        q["paws"] = dog.steps_between(p["paws"], stand["paws"], min(u, 1))
        return q
    w = dog.walk(mx(t), lambda x: MAT, XT, stride=110.0)
    w["head"] = w["head"] + 44 * ease((t - T_P + 0.55) / 0.4)    # nose down low as he comes to her pillow
    return dog.pose(**w, tail=-4 + 14 * np.sin(2 * np.pi * 3.0 * t), lid=0.3, look=P(1.0, -0.1),
                    squash=1 + breath(t))


def tug(u):
    """0 to 1 in three tugs: each a quick heave back, then a short stop."""
    k = min(np.floor(u * 3), 2)
    return (k + ease(min((u * 3 - k) / 0.7, 1.0), "out")) / 3


def act_p(t):
    """At her pillow: his head down to its corner where it sticks out on the covers beside her, well clear of her
    hip (v5's grab at her hip "reads as nuzzling her bottom": reader 29), three tugs back with it in his teeth, he lets go,
    looks up as she drops back, then steps onto it and lies down."""
    stand = act_back(T_P - 1e-6)
    hip = P(XW, MAT - dog.STAND)
    reach = dog.pose(hip=hip + (14, 6), pitch=20.0, paws=dog.standing(hip, 0.0, MAT), head=64.0, lid=0.3,
                     look=P(1, 0.4), tail=14.0, squash=0.96)                  # nose down to the corner on the covers
    if t < T_PULL[0]:
        u = (t - T_P) / (T_PULL[0] - T_P)
        p = mix(stand, reach, ease(u))
        p["paws"] = dog.steps_between(stand["paws"], reach["paws"], u)
        return p
    if t < T_PULL[1] + 0.12:
        u = min((t - T_PULL[0]) / (T_PULL[1] - T_PULL[0]), 1.0)
        g = tug(u)
        k = min(np.floor(u * 3), 2)
        heave = np.sin(np.pi * np.clip((u * 3 - k) / 0.7, 0, 1))       # each tug: his rear sinks and his head yanks
        w = dog.walk(XW - (XW - XB) * g, lambda x: MAT, XW, stride=70.0)
        p = dog.pose(hip=w["hip"] + (14, 8 + 8 * heave), pitch=14.0 - 6 * heave, paws=w["paws"],
                     head=50.0 - 12 * heave, lid=0.45, look=P(1, 0.4), tail=18.0 + 14 * heave, squash=0.95)
        p = mix(reach, p, ease(min(u / 0.12, 1.0)))
        if t > T_PULL[1]:                                              # lets go: his head up
            v = ease((t - T_PULL[1]) / 0.12)
            p["head"] = p["head"] - 30 * v
            p["pitch"] = p["pitch"] * (1 - v)
        return p
    hb = P(XB, MAT - dog.STAND)
    stand2 = dog.pose(hip=hb, pitch=0.0, paws=dog.standing(hb, 0.0, MAT), head=8.0, lid=0.3, look=P(1, -0.3),
                      tail=20.0 + 10 * np.sin(2 * np.pi * 2.5 * t), squash=1 + breath(t))
    if t < T_LIE:
        a = act_p(T_PULL[1] + 0.12 - 1e-6)
        u = (t - T_PULL[1] - 0.12) / 0.2
        p = mix(a, stand2, ease(min(u, 1)))
        p["paws"] = dog.steps_between(a["paws"], stand2["paws"], min(u, 1))
        return p
    t1 = T_LIE + 0.4                                                    # steps forward onto it, then down
    if t < t1:
        w = dog.walk(key(t, [(T_LIE, XB), (t1, XL, "io")]), lambda x: MAT, XB, stride=70.0)
        w["head"] = w["head"] + 8.0 + 14 * ease((t - T_LIE) / 0.4)
        return dog.pose(**w, lid=0.3, look=P(1, 0.2), tail=20.0, squash=1 + breath(t))
    a = act_p(t1 - 1e-6)
    lie = dog.pose(**{**dog.lying(XL, MAT - PILLOW_TOP / K), "head": 26.0}, lid=1.0, tail=30.0, mouth="smile")
    u = (t - t1) / 0.34
    p = mix(a, lie, ease(u, "back") if u < 1 else 1.0)
    p["paws"] = mix(a["paws"], lie["paws"], ease(min(u, 1), "out"))
    p["sit"] = ease(min(max((u - 0.3) / 0.7, 0), 1))
    p["squash"] = key(t, [(t1, 0.97), (t1 + 0.34, 0.86, "in"), (t1 + 0.44, 1.03, "out"), (t1 + 0.6, 1.0)]) + breath(t)
    p["lid"] = key(t, [(t1 + 0.25, 0.45), (t1 + 0.5, 1.0)])
    p["mouth"] = "smile" if t > t1 + 0.55 else "shut"
    p["tail"] = 30 - 30 * dog.blink(t, t1 + 0.7)
    return p


def acting(t):
    if t < T_B:
        return act_a(t)
    if t < T_C:
        return act_b(t)
    if t < T_D:
        return act_c(t)
    if t < T_DOWN:
        return act_d(t)
    if t < T_W:
        return act_e(t)
    if t < T_TOP:
        return act_w(t)
    if t < T_P:
        return act_back(t)
    return act_p(min(t, T_END - 1e-3))


def flip(t):
    """-1 facing left (mirrored), 1 facing right; through zero in each turn, the way a cut-out dog turns on paper."""
    if t < T_T1[0]:
        return -1.0
    if t < T_T1[1]:
        return -float(np.cos(np.pi * ease((t - T_T1[0]) / (T_T1[1] - T_T1[0]))))
    if t < T_T2[0]:
        return 1.0
    if t < T_T2[1]:
        return float(np.cos(np.pi * ease((t - T_T2[0]) / (T_T2[1] - T_T2[0]))))
    return -1.0


SWAPS = [t for t in np.arange(0, T_END, 1 / 120) if (abs(flip(t)) < 0.45) != (abs(flip(t - 1 / 120)) < 0.45)]
PILLOW_TOP = 30.0                        # the pillow lying flat: how far its top stands above the mattress
pose_at = dog.performer(acting, T_END, swaps=SWAPS)


O2 = P(XT + ink.OFF_X, MAT)                # on the bed he is drawn smaller about this point: his hips, on the mattress


def shrink(q, t):
    """After the cut onto the bed: his points drawn K times smaller about O2, so his paws stay on the mattress."""
    return q if t < TC else O2 + K * (np.asarray(q, float) - O2)


def him(t):
    return [(n, shrink(q, t), c, d, e) for n, q, c, d, e in _him(t)]


GREY = (184, 186, 190)                   # his muzzle, plainly grey at phone size (v4's cream read as "barely grey")
GREY_BROW = (198, 200, 204)              # and his brows


def old(shapes):
    """His grey: on his snout and chin only, the muzzle's own shape as in the C films, the tan left round his eyes and
    over his head; a plain cool grey, and his brows grey too (v4: "his muzzle is barely grey": reader 26). v5 drew it
    a third bigger, up to his eye: "the dog's whole face goes grey and reads like a helmet or mask" (reader 29)."""
    return [(n, q, GREY if n == "dog_muzzle" else GREY_BROW if n == "dog_brow" else c, d, e) for n, q, c, d, e in shapes]


def _him(t):
    """His shapes, mirrored about the middle of his body while he faces left. Mid-turn he is squeezed toward his
    middle, no narrower than half, and flips side within the turn: a three quarter turn, never his face to us (v4's
    front face in each turn was flagged: reader 26)."""
    p = pose_at(t)
    s = flip(t)
    shapes = old(ink.dog_shapes(p))
    if s == 1.0:
        return shapes
    cx = AX1 if t < T_T1[1] else AX2
    k = (1.0 if s >= 0 else -1.0) * max(abs(s), 0.5)
    return [(n, np.column_stack([cx + (q[:, 0] - cx) * k, q[:, 1]]), c, d, e) for n, q, c, d, e in shapes]


def mouth_at(t):
    """His mouth on the page, as drawn (mirrored): the pillow's corner rides in it while he pulls."""
    p = pose_at(t)
    m = dog.pivot(p) + rot([P(74, -4)], P(0, 0), p["pitch"] + p["head"])[0]
    return shrink(P(drawn(m[0]), m[1]), t)


# ---- her: sitting up in bed against her pillow, her legs under the covers ----
HIP = top(BED + 62 + DX) + (0, -22)      # on the page: her hip joint, a little above the mattress she sits on
BOOK0 = HIP + P(50.0, -86.0)             # the open book's spine, its foot, as she reads
LAPO = HIP + P(30.0, -4.0)                # lowered onto her lap, still open, to look at him
BW, BH = 52.0, 70.0                      # each half of the open book: how wide, how tall
BOOK_RED, SPINE, PAGES = (156, 58, 50), (118, 40, 36), (250, 246, 236)
TEXT = (200, 193, 184)                   # the lines of print on its pages
CASE = (196, 212, 236)                   # her pillowcase, pale blue: white on the white headboard it did not show
SIDE = (146, 166, 204)                   # its near side in shade, once it lies down: fat in the middle
LIT = (222, 232, 248)                    # the light on its stuffed top


def book_at(t):
    """The open book: where the foot of its spine sits and how far it leans back (degrees). She reads it all the time
    he begs, climbs and takes her pillow; she sinks back a little with it once the pillow is gone, then lowers it to
    her lap to look at him. Open, one size and shape in every frame (v4 drew it from 4.5 s as "a flat red triangle,
    almost a heart": reader 26)."""
    sink = ease((t - T_FALL) / 0.3, "io")
    low = ease((t - T_LOOK) / 0.25, "io")
    c = mix(BOOK0 + P(-10.0, 2.0) * sink, LAPO, low)
    tilt = -14.0 - 4.0 * sink
    return c, tilt + (-34.0 - tilt) * low


def book(c, tilt):
    """An open hardback, the two halves of its pages to us in a shallow V: the red cover round them, the spine at the
    foot of the fold, a page block each side with lines of print (shut and turned, v4's book read as a triangle)."""
    def R(pts):
        return np.array(rot([c + P(x, y) for x, y in pts], c, tilt))
    us = np.linspace(0, 1, 9)
    out = [("her_book", R([(0, 7), (BW + 5, -3), (BW + 5, -BH - 12), (0, -BH - 3), (-BW - 5, -BH - 12), (-BW - 5, -3)]),
            BOOK_RED, 1.0, True),
           ("her_spine", R([(-6, 9), (6, 9), (4, -1), (-4, -1)]), SPINE, 1.0, True)]
    for sx in (-1, 1):
        top = [(sx * BW * u, -BH - 6 * u - 5 * np.sin(np.pi * u)) for u in us]
        low = [(sx * BW * u, -1 - 6 * u - 3 * np.sin(np.pi * u)) for u in us[::-1]]
        out.append(("her_pages", R(top + low), PAGES, 1.0, True))
        out.append(("her_leaf", R([(sx * (BW - 4), -10), (sx * (BW - 4), -BH - 8)]), None, 1.0, True))   # its edge
        for v in (0.26, 0.4, 0.54, 0.68):                   # print
            row = [(sx * BW * u, -1 - 6 * u - 3 * np.sin(np.pi * u) - v * (BH - 1 + 2 * np.sin(np.pi * u)))
                   for u in np.linspace(0.14, 0.78, 6)]
            out.append(("her_text", R(row + [(x, y + 2.4) for x, y in row[::-1]]), TEXT, 1.0, False))
    out.append(("her_gutter", R([(0, -1), (0, -BH - 1)]), None, 1.0, True))
    return out


def puffy(c, bulge):
    """A pillow's outline from its four corners, clockwise: each side bowed out, the corners left as small points."""
    c = np.array(c, float)
    mid = c.mean(axis=0)
    pts = []
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]
        d = b - a
        n = P(-d[1], d[0]) / (np.hypot(*d) + 1e-6)
        if np.dot(n, (a + b) / 2 - mid) < 0:
            n = -n
        for u in np.linspace(0, 1, 10)[:-1]:
            pts.append(a + d * u + n * bulge * np.sin(np.pi * u) ** 0.7)
    return np.array(pts)


# the pillow's four corners (clockwise: top far, top near, bottom near, bottom far), upright behind her, half out,
# and lying flat on the bed to her side; the bottom near corner is the one he takes in his teeth
UPRIGHT = [HIP + P(-138, -206), HIP + P(-10, -200), None, HIP + P(-104, 28)]
TONGUE = HIP + P(38.0, 0.0)              # behind her lower front: where the corner's top edge comes out from behind her
HALF = [HIP + P(25, -90), HIP + P(140, -92), None, HIP + P(45, 30)]   # half way: out from behind her, tipped
DRAG = 60.0                              # where it ends, this much further from her than in v6
FLAT = [P(-180 + DRAG, MAT - 66), P(-8 + DRAG, MAT - 74), P(40 + DRAG, MAT - 30), P(-138 + DRAG, MAT - 24)]   # its
                                         # top face, a little askew
THICK = 30.0                              # the lying pillow's near side, how tall it stands


_TIP = []


def tip():
    """The pillow's near corner, sticking out from behind her along the covers beside her, from frame 1: where his
    mouth closes on it."""
    if not _TIP:
        _TIP.append(mouth_at(T_PULL[0]))
    return _TIP[0]


def pillow_corners(t):
    u = (t - T_PULL[0]) / (T_PULL[1] - T_PULL[0])
    g = tug(min(max(u, 0.0), 1.0))
    c_up = tip()
    up = UPRIGHT[:2] + [c_up] + UPRIGHT[3:]
    half = HALF[:2] + [mix(c_up, FLAT[2], 0.5)] + HALF[3:]
    if g < 0.5:
        cs = [mix(a, b, ease(g / 0.5, "io")) for a, b in zip(up, half)]
    else:
        cs = [mix(a, b, ease((g - 0.5) / 0.5, "io")) for a, b in zip(half, FLAT)]
    grip = 1.0 - ease((t - T_PULL[1]) / 0.12)
    if t > T_PULL[0] - 0.02 and grip > 0:
        cs[2] = mix(cs[2], mouth_at(t), grip)
    if t > T_LIE + 0.4:                                     # he lies on it: it squashes under him
        sq = ease((t - T_LIE - 0.4) / 0.3)
        cs = [c + P(0, v * sq) for c, v in zip(cs, (8.0, 10.0, 6.0, 6.0))]
    return cs, g


def pillow(t):
    """Her pillow: big, pale blue, plainly a pillow, upright behind her back from the first frame; pulled out from
    behind her by its corner and down flat beside her, clear of her lap."""
    cs, g = pillow_corners(t)
    bulge = 22.0 - 12.0 * g
    th = THICK * ease(g) - 6.0 * ease((t - T_LIE - 0.4) / 0.3)          # lying down it shows its near side
    side = []
    if th > 1:
        # its near side as a crescent, fat in the middle and gone at the two corners: a stuffed pillow seen from a
        # little above (an even band under it read as "a pale blue puddle or a dog bed": v3 reader 22)
        a, b = np.asarray(cs[3], float), np.asarray(cs[2], float)
        d = b - a
        n = P(-d[1], d[0]) / (np.hypot(*d) + 1e-6)
        if np.dot(n, (a + b) / 2 - np.mean(cs, axis=0)) < 0:
            n = -n
        us = np.linspace(0, 1, 16)
        edge = [a + d * u + n * bulge * np.sin(np.pi * u) ** 0.7 for u in us]
        low = [e + P(0, th * np.sin(np.pi * u) ** 0.8) for e, u in zip(edge, us)]
        side = [("her_pillow_side", dog.smooth(np.array(edge + low[::-1]), 1), SIDE, 1.0, True)]
    out = dog.smooth(puffy(cs, bulge), 1)                   # smoothed once only: the four corners stay pointed
    mid = np.mean(cs, axis=0)
    lit = [("her_pillow_lit", dog.smooth(puffy([mid + (c - mid) * 0.62 + P(0, -2) for c in cs], bulge * 0.6), 2), LIT,
            1.0, False)] if g > 0.3 else []             # the light on its stuffed top
    creases = []
    for i in range(4):                                      # two short pinch lines in from each corner
        v = mid - cs[i]
        for ang in (-14.0, 14.0):
            w = rot([v], P(0, 0), ang)[0]
            creases.append(("crease", np.array([cs[i] + w * 0.08, cs[i] + w * 0.24]), None, 1.0, True))
    dent = [mix(mix(cs[0], cs[3], 0.5), mix(cs[1], cs[2], 0.5), v) for v in (0.42, 0.5, 0.58)]
    shapes = side + [("her_pillow", out, CASE, 1.0, True)] + lit + creases + [("crease", np.array(dent), None, 1.0, True)]
    return tucked(shapes, cs[2], g)


def tucked(shapes, c, g):
    """Until he pulls, only the corner's end shows beside her: a pointed tongue of pillow coming out from behind her
    lower front along the covers, its top edge a soft curve from her to the point; the rest of its near edge stays
    behind her. As he heaves, that edge rises up her front and the pillow comes out whole."""
    from shapely.geometry import LineString, Polygon, box
    v = ease(g / 0.35)
    if v >= 1.0:
        return shapes
    a = TONGUE + P(0, -320.0 * v)
    d = c - a
    n = P(d[1], -d[0]) / (np.hypot(*d) + 1e-6)
    if n[1] > 0:
        n = -n
    edge = [a + d * u + n * 9.0 * np.sin(np.pi * u) for u in np.linspace(0, 1, 12)]
    cut = Polygon(edge + [c + P(600, 0), c + P(600, -900), P(a[0], c[1] - 900)]).buffer(0)
    keep = box(-3000, -3000, 3000, 3000).difference(cut)
    out = []
    for n_, q, col, dd, e in shapes:
        q = np.asarray(q, float)
        if col is None and len(q) <= 3:                         # a crease: a line
            g_ = LineString(q).intersection(keep)
            parts = [g_] if g_.geom_type == "LineString" else list(getattr(g_, "geoms", []))
            for p_ in parts:
                if p_.geom_type == "LineString" and p_.length > 2.0:
                    out.append((n_, np.asarray(p_.coords, float), col, dd, e))
            continue
        g_ = Polygon(q).buffer(0).intersection(keep)
        polys = [g_] if g_.geom_type == "Polygon" else [x for x in getattr(g_, "geoms", []) if x.geom_type == "Polygon"]
        for p_ in polys:
            if p_.area > 4.0:
                out.append((n_, np.asarray(p_.exterior.coords, float)[:-1], col, dd, e))
    return out


def legs():
    """Her legs under the covers, from her waist to her toes, the covers pulled up over her lap."""
    a, b = BED + 50 + DX, BED + 62 + 300
    xs = np.linspace(a, b, 40)
    h = np.interp((xs - a) / (b - a), [0, 0.1, 0.2, 0.45, 0.58, 0.82, 0.95, 1.0], [10.0, 9.0, 6.5, 5.0, 5.5, 4.0, 3.5, 3.0])
    ridge = np.array([top(x, DEP + 0.04) + (0, -v * S) for x, v in zip(xs, h)])
    base = np.array([top(x, DEP - 0.22) for x in np.linspace(b, a, 8)])
    return ([("lump", np.vstack([ridge, base]), ink.LUMP, 1.0, False), ("lump_top", dog.spline(ridge, per=2), None, 1.0, True)]
            + ink.feet(b + 20))


def her_pose(t):
    """Reading, propped on her pillow, and she never looks up: not at the stare, the sigh, the paw or his nose (v4
    had her point him to the steps, so "the system looks like hers, not his": reader 26). He climbs, comes back and
    takes her pillow, and she reads on; with it gone she sinks back a little into nothing and stops; then she lowers
    the book and looks at him on her pillow, flat, eyebrows up: "really?" (v4: "she has lost her backrest and doesn't
    react at all, which kills the payoff")."""
    c, tilt = book_at(t)
    lean = key(t, [(0.0, -6.0), (T_FALL, -6.0), (T_FALL + 0.3, -13.5, "in"), (T_FALL + 0.4, -12.5, "out")])
    grip_far = c + rot([P(-BW * 0.3, -BH * 0.42)], P(0, 0), tilt)[0]    # behind the book and her body
    grip_near = c + rot([P(BW - 16, -BH * 0.46)], P(0, 0), tilt)[0]
    look = ease((t - T_LOOK) / 0.25, "io")
    return person.pose(hip=HIP, lean=lean, facing=1, feet={"far": HIP + (170, 0), "near": HIP + (180, 0)},
                       hands={"far": grip_far, "near": grip_near}, thumb={"far": -1, "near": 1}, head=0.0, awake=1.0,
                       smile=-0.333 * look, turn=0.62 - TURN * look, nod=20.0 - NOD * look,
                       look=(0.5 + 0.5 * look, 0.9 - 0.4 * look))


TURN, NOD = 0.4, 6.0                     # her head turns from the book round toward him and us: both eyes seen
BROW_UP = 12.0                           # how far her brows go up as she looks at him: under her hairline
RING = "her_knit"                        # the weight of line round each open eye (ink.draw: the knit's, 2.2)


def wide(shapes, v):
    """Her eyes as he takes her place: her own eye, the same dark ink dot, drawn larger and rounder, with an ink ring
    round it in the line of her face and the warm white of the book's pages inside, set wholly inside her face; her
    brows high; her mouth a small flat line. v6 drew pure white discs with her outline's heavy ring and big pupils at
    their rims: "pasted on", "in a different style from the rest" (reader 30). v from 0 (reading) to 1."""
    if v <= 0:
        return shapes
    from shapely.geometry import Point, Polygon
    face = next((Polygon(q).buffer(-3.0) for n, q, *_ in shapes if n == "her_face"), None)
    mid = np.asarray(face.centroid.coords[0]) if face is not None else None
    out = []
    for n, q, c, d, e in shapes:
        q = np.asarray(q, float)
        if n == "her_eye":
            m = q.mean(axis=0)
            h = (q[:, 1].max() - q[:, 1].min()) / 2
            r = h * (1.0 + 0.55 * v)
            o = m + P(0, -0.15 * r * v)
            for _ in range(20):                  # set back inside her outline, as ink.her_head sets back the near eye
                if face is None or face.contains(Point(*o).buffer(r * 1.08)):
                    break
                o = o + (mid - o) / (np.hypot(*(mid - o)) + 1e-6) * 0.8
            white = dog.ellipse(o[0], o[1], r * 0.94, r * 1.06, n=20)
            out.append(("her_eye", white, PAGES, d, False))
            out.append((RING, np.vstack([white, white[:1]]), None, d, True))
            out.append((n, dog.ellipse(o[0] + 0.2 * r * v, o[1] + 0.12 * r * v, h * 0.78, h * 0.8, n=14), c, d, e))
        elif n == "her_lid":
            out.append((n, q + P(0, -BROW_UP * v), c, d, e))
        elif n == "her_lash":                    # her mouth: shorter, flat
            m = q.mean(axis=0)
            out.append((n, m + (q - m) * (1.0 - 0.45 * v), c, d, e))
        else:
            out.append((n, q, c, d, e))
    return out


def her(t):
    """Her and her pillow, back to front: her legs under the covers, the pillow (behind her back, over the covers),
    her far arm, her body and head, the book, her near arm."""
    p = her_pose(t)
    far = person.parts(p, "far")
    front = [s for s in person.parts(p, "front") if s[0] not in ("her_leg", "her_shoe")]
    n = len(ink.arm([P(0, 0), P(1, 1), P(2, 2)]))
    torso, near_arm = front[:-n], front[-n:]
    torso = wide(torso, ease((t - T_LOOK) / 0.25, "io"))
    c, tilt = book_at(t)
    return legs() + pillow(t) + far + torso + book(c, tilt) + near_arm


def shapes(t):
    return ROOM + her(t) + STEPS + him(t)


# ---- the camera: on ones (every frame), while the drawing changes on twos ----
# close on the two of them; drawn back to hold her, him and the steps whole while he climbs (a sliver of her face at
# the frame's edge read as cut off: v2's reader); in again for the pillow, and held on the two of them at the end
def cam_x(t):
    if t < TC:
        return key(t, [(0.0, -128.0), (T_DOWN, -134.0, "io"), (T_E + 0.5, -10.0, "io"), (TC, 85.0, "io")])
    return key(t, [(TC, 72.0), (T_T2[1] + 0.2, 50.0, "io"), (T_P - 0.1, -100.0, "io"), (T_PULL[1], -20.0, "io"),
                   (T_LIE + 0.15, -20.0), (T_END, -90.0, "io")])


def cam_y(t):
    if t < TC:
        return key(t, [(0.0, -403.0), (T_DOWN, -398.0, "io"), (T_E + 0.5, -330.0, "io"), (TC, -334.0, "io")])
    return key(t, [(TC, -362.0), (T_T2[1] + 0.2, -364.0), (T_P - 0.1, -386.0, "io"), (T_END, -390.0, "io")])


def zoom(t):
    if t < TC:
        return key(t, [(0.0, 1.75), (T_DOWN, 1.8, "io"), (T_E + 0.5, 1.15, "io"), (TC, 1.12, "io")])
    return key(t, [(TC, 1.24), (T_T2[1] + 0.2, 1.28), (T_P - 0.1, 1.68, "io"), (T_PULL[1], 1.46, "io"),
                   (T_LIE + 0.15, 1.46), (T_END, 1.72, "io")])


CAM = Camera(W, H, cam_x, cam_y, zoom)


def frame(t):
    if t >= T_END:
        from reel_stubborn_dog import end_card
        return ink.finish(end_card(t - T_END), t)
    k = int(round(on(t, 2) * FPS))                              # a new drawing every second frame
    td = max(on(t, 2), max([0.0] + [c for c in CUTS if c <= t]))
    im = Image.fromarray(ink.draw(shapes(td), CAM, t, k)).convert("RGBA")
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    caption(over, LINE, 540, size=72)                           # up until the last card
    return ink.finish(Image.alpha_composite(im, over).convert("RGB"), t)


def sound():
    s = Sound(END)
    s.pad(0.0, END, [174.6, 220.0, 261.6], vol=0.024, attack=0.4, release=1.2)
    s.hiss(0.7, 0.83, vol=0.025, smooth=40)                     # a page turns
    s.hiss(T_B + 0.02, T_B + 0.36, vol=0.04, smooth=24)         # the breath in
    s.hiss(T_B + 0.4, T_B + 0.75, vol=0.17, smooth=9, flutter=24)    # the sigh, out through his cheeks: the loud one
    for at in (T_C + 0.25, T_C + 0.48, T_C + 0.66):             # the paw on the mattress: up, pat, pat
        s.thump(at, hz=120, vol=0.07, decay=0.03)
    s.thump(T_DOWN + 0.28, hz=95, vol=0.08, decay=0.04)         # down on his four feet
    last = {}
    for t in np.arange(T_W, T_TOP, 1 / 240):                    # a soft pad each time a paw lands on a step
        for nm, ph in dog.PHASE.items():
            n = int(np.floor((hx(t) - H0) / 66.5 + ph))
            if nm in last and n > last[nm]:
                s.tick(t, hz=900 if "front" in nm else 700, vol=0.05, decay=0.012)
            last[nm] = n
    last = {}
    for t in np.arange(T_T2[1], T_P, 1 / 240):                  # softer on the covers
        for nm, ph in dog.PHASE.items():
            n = int(np.floor((mx(t) - XT) / 96.0 + ph))
            if nm in last and n > last[nm]:
                s.thump(t, hz=140, vol=0.03, decay=0.02)
            last[nm] = n
    span = T_PULL[1] - T_PULL[0]
    for k in range(3):                                          # three tugs: the pillow drags over the covers
        a = T_PULL[0] + span * k / 3
        s.hiss(a, a + span * 0.7 / 3, vol=0.07, smooth=14)
    s.thump(T_PULL[1] + 0.02, hz=80, vol=0.1, decay=0.05)       # it drops flat
    s.thump(T_FALL + 0.3, hz=90, vol=0.07, decay=0.05)          # she sinks back a little, onto nothing
    s.hiss(T_LOOK, T_LOOK + 0.22, vol=0.025, smooth=30)         # the book comes down to her lap
    s.thump(T_LIE + 0.62, hz=70, vol=0.26)                      # he flops onto her pillow
    s.hiss(T_LIE + 0.75, T_LIE + 1.2, vol=0.03, smooth=12)      # a small contented breath out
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
    stop = pieces.gate("up-again", "his-system", 3) + pieces.unlisted("up-again", "his-system", used)
    if stop:
        raise SystemExit("not made: " + "; ".join(stop))
    out = HERE / "his-system.mp4"
    render(out, END, frame, sound(), [0.3, 1.3, 2.2, 2.9, 3.6, 4.4, 5.3, 6.5, 7.0, 7.4, 8.2, 8.8, 9.6])
    problems = check(out, cuts=CUTS)
    print(problems or "check: ok")
    pieces.write_cut("up-again", "his-system", "brand/reels/up-again/reel_his_system.py", out, problems)
