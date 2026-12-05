"""Her, the dog's person, side on, as a puppet in the look (ink.py): ink only, black hair, a knitted sweater with its
sleeves rolled (her arms are ink.arm, as in his-spot's close shot). A pose is a dict; parts(p) gives her shapes back to
front in the rig's world pixels (9.5 to the inch, y down), ready for ink.draw.

    pose(hip=..., lean=..., feet=..., hands=..., facing=...)   every number at rest but what is passed
    standing(x, floor, facing)                                  feet under her, arms hanging
    parts(p)                                                    her shapes, back to front"""
import numpy as np

import dog
import ink
from anim import rot, two_bone

S = ink.S
THIGH, SHIN, ANKLE = 17.0 * S, 16.5 * S, 3.0 * S
UPPER, FORE = 11.0 * S, 9.0 * S
TORSO = 19.0 * S                                # hip joint to the shoulder line
HEAD = 1.4                                      # her head this much bigger than in his-spot's close shot
SHOULDER = (2.0, -TORSO + 18)                   # in torso space: x forward, y up the spine (negative)


def pose(**kw):
    """lean: degrees, the torso tipped forward from upright; head: degrees, the head tipped forward on the neck;
    feet and hands: {"far", "near"} world points (the hands are her wrists); thumb: {"far", "near"} 1 or -1, the side
    of the hand its thumb is drawn on (1 for a hand pressed on a knee); awake, wince, smile, turn (0 her face to us, 1
    in profile the way she faces), nod and look as ink.her_head."""
    p = dict(hip=dog.P(0, 0), lean=0.0, facing=1, feet=None, hands=None, thumb={"far": -1, "near": -1}, head=0.0,
             awake=1.0, wince=0.0, smile=0.0, turn=0.7, nod=0.0, look=(0.0, 0.0))
    p.update(kw)
    p["hip"] = dog.P(*p["hip"])
    return p


def at(p, x, y):
    """The world point at (x, y) in her torso space (x forward, y up the spine negative): her lower back, her chest."""
    q = rot([p["hip"] + dog.P(x, y)], p["hip"], p["lean"])[0]
    if p["facing"] < 0:
        q[0] = 2 * p["hip"][0] - q[0]
    return q


def standing(x, floor, facing=1):
    hip = dog.P(x, floor - ANKLE - (THIGH + SHIN) * 0.985)
    sh = hip + SHOULDER * np.array([facing, 1])
    hang = UPPER + FORE - 10
    return dict(hip=hip, lean=0.0, facing=facing,
                feet={"far": dog.P(x - 8 * facing, floor), "near": dog.P(x + 10 * facing, floor)},
                hands={"far": sh + (-12 * facing, hang), "near": sh + (6 * facing, hang)})


def parts(p, layer="all"):
    """Her shapes, back to front: far arm, legs, sweater, neck, head, near arm. layer "far" gives the far arm alone and
    "front" the rest, so something she holds can go between them."""
    f, hip = p["facing"], p["hip"]

    def M(q):                                  # her own frame faces right: a mirror about her hip when she faces left
        q = np.array(q, float)
        if f < 0:
            q[..., 0] = 2 * hip[0] - q[..., 0]
        return q

    feet = {k: M(v) for k, v in p["feet"].items()}
    hands = {k: M(v) for k, v in p["hands"].items()}

    def T(*pts):
        return rot([hip + dog.P(x, y) for x, y in pts], hip, p["lean"])

    out = []

    def arm(side):
        sh = T((SHOULDER[0] + (-6 if side == "far" else 4), SHOULDER[1]))[0]
        w = hands[side]
        e = two_bone(sh, w, UPPER, FORE, 1.0)
        return ink.arm([sh, e, w], width=40, wrist=28, thumb=p["thumb"][side], sleeve=0.5)

    def leg(side):
        top = T((-6 if side == "far" else 6, 0))[0]
        ankle = feet[side] + (0, -ANKLE)
        knee = two_bone(top, ankle, THIGH, SHIN, -1.0)
        trousers = dog.smooth(dog._tube([top, knee, ankle], 58, 34)[::2], 4)
        shoe = dog.smooth([ankle + (-14, -8), ankle + (12, -10), ankle + (36, -2), ankle + (38, ANKLE), ankle + (-14, ANKLE)], 4)
        return [("her_leg", trousers, ink.TROUSERS, 1.0, True), ("her_shoe", shoe, ink.PAPER, 1.0, True)]

    far = arm("far")
    out += far + leg("far") + leg("near")
    sweater = T((-50, 22), (-58, -30), (-56, -96), (-46, -146), (-26, -TORSO - 4), (14, -TORSO - 2), (36, -TORSO + 16),
                (52, -128), (54, -100), (46, -62), (48, -20), (44, 24), (0, 30))      # a loose sweater, soft at the back
    out.append(("her_sweater", dog.smooth(sweater, 6), ink.SWEATER, 1.0, True))
    for x in np.linspace(-42, 36, 7):          # the rib at the hem, its lines running up
        out.append(("her_knit", T((x, 26), (x, 12)), None, 1.0, True))
    out.append(("her_knit", T((-48, 10), (44, 12)), None, 1.0, True))
    neck0 = T((10, -TORSO - 2))[0]
    tilt = p["lean"] * 0.35 + p["head"]
    h = neck0 + rot([dog.P(14, -48)], dog.P(0, 0), tilt)[0]
    out.append(("her_neck", dog.smooth(dog._tube([neck0 + (0, 8), h + (-6, 20)], 30, 26)[::2], 4), ink.SKIN, 1.0, True))
    head = ink.her_head(h, p["awake"], 1, HEAD, p["wince"], p["smile"], p["turn"], p["nod"], p["look"])
    out += [(n, rot(q, h, tilt * 0.5), c, d, e) for n, q, c, d, e in head]
    out += arm("near")
    out = out[:len(far)] if layer == "far" else out[len(far):] if layer == "front" else out
    return [(n, M(q), c, d, e) for n, q, c, d, e in out]


if __name__ == "__main__":
    # the checks: every part a real shape; standing, her feet on the floor and her head well above the bed; facing
    # left is the mirror of facing right about her hip
    st = pose(**standing(0, 0))
    ps = parts(st)
    assert all(np.isfinite(q).all() and len(q) >= 2 for _, q, *_ in ps)
    top = min(q[:, 1].min() for _, q, *_ in ps)
    assert -70 * S < top < -58 * S, top / S                         # about 5 ft 4 in, her hair on top
    a = parts(pose(**standing(100, 0, 1)))
    b = parts(pose(**standing(100, 0, -1)))
    assert all(np.allclose(qa[:, 0] - 100, 100 - qb[:, 0]) for (_, qa, *_), (_, qb, *_) in zip(a, b))
    print("person ok")
