"""art.py: stills of Up Again's hand drawn ink dog for the carousel cards.

    python brand/carousels/up-again/art.py                  draw every scene into art/ (only the missing ones)
    python brand/carousels/up-again/art.py --force          draw them all again
    python brand/carousels/up-again/art.py <scene> [out]    one scene to a file of your choice (a look, not kept)

The dog, the bed and the steps are the films' own (brand/reels/up-again/dog.py, ink.py, anim.py: not edited here).
A scene is a list of shapes and a camera, drawn once at 1080 by 1920 and kept in art/<scene>.png with the scene's
subject at the middle; the card maker cuts it to the picture box a card gives it. The dog and the steps are in colour,
the rest ink on paper, so a picture laid on a tinted card by multiply keeps its lines. Nothing here is AI made and
nothing here posts."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
RIG = REPO / "brand" / "reels" / "up-again"
CACHE = HERE / "art"
for p in (str(RIG), str(REPO / "brand" / "reels")):
    if p not in sys.path:
        sys.path.insert(0, p)
import dog   # noqa: E402
import ink   # noqa: E402
from anim import Camera   # noqa: E402

W, H = 1080, 1920
PAPER = (247, 244, 238)                        # the paper the rig draws on
FL = ink.FLOOR_Y                              # the floor under the dog, as the films have it
P = dog.P


def mirror(shapes, cx):
    """Shapes turned to face the other way about x = cx (the dog looking away from the steps)."""
    return [(n, np.asarray(q) * (-1, 1) + (2 * cx, 0), f, d, e) for n, q, f, d, e in shapes]


def line(x0, y0, x1, y1, name="dim"):
    return (name, np.array([(x0, y0), (x1, y1)], float), None, 1.0, True)


def floor_line(x0=-330.0, x1=330.0, y=FL):
    return [line(x0, y, x1, y, "seam")]


def planks(x0, x1, y0, y1, step=70.0):
    """A band of wood floor, seen from the front."""
    return [("throw", ink.rect(x0, y0, x1, y1), (204, 160, 118), 1.0, True)] + [
        line(x, y0, x, y1, "seam") for x in np.arange(x0 + step, x1, step)]


def tiles(x0, x1, y0, y1, step=60.0):
    """A band of tile floor, seen from the front."""
    return [("tread", ink.rect(x0, y0, x1, y1), (196, 198, 201), 1.0, True)] + [
        line(x, y0, x, y1, "seam") for x in np.arange(x0 + step, x1, step)] + [
        line(x0, (y0 + y1) / 2, x1, (y0 + y1) / 2, "seam")]


def mat(x0, x1, y=FL):
    """His floor bed: a soft red oval mat, flat on the floor."""
    return [("throw", dog.ellipse((x0 + x1) / 2, y - 2, (x1 - x0) / 2, 14, n=40), (176, 84, 74), 1.0, True)]


def standing_pose(x, **kw):
    hip = P(x, FL - dog.STAND)
    return dog.pose(hip=hip, paws=dog.standing(hip, kw.get("pitch", 0.0), FL), **kw)


def sit_pose(x, **kw):
    return dog.pose(**{**dog.sitting(x, FL), **kw})


def him(pose, at=(0, 0)):
    return ink.dog_shapes(pose, at=at)


# ---- the scenes: name -> (shapes, camera centre, zoom). The camera centre is the middle of the picture. ----

def sit_front(mouth="shut", lid=0.32, head=0.0, brow=-0.25, look=(0.0, 0.25)):
    pose = sit_pose(0.0, face="front", lid=lid, brow=brow, mouth=mouth, look=P(*look), tail=14.0,
                    head=dog.sitting(0, FL)["head"] + head)
    return floor_line(-300, 300) + him(pose), (60, -112), 2.5


def sit_front_smile():
    return sit_front(mouth="smile", lid=0.15, brow=0.0, look=(0.0, 0.0))


def sit_front_tilt():
    return sit_front(lid=0.1, head=-12.0, brow=-0.6, look=(0.3, -0.1))


def steps_look():
    """He stands at the foot of the four steps and looks up them at the bed."""
    pose = standing_pose(-215.0, head=-20.0, lid=0.25, brow=-0.3, look=P(0.7, -0.5), tail=10.0)
    return floor_line(-420, 560) + ink.bed() + ink.steps() + him(pose), (95, -170), 1.45


def steps_climb():
    """He is halfway up, a paw on the third step."""
    w = dog.walk(150.0, ink.ground, -150.0, edges=ink.EDGES)
    pose = dog.pose(**w, lid=0.2, brow=-0.15, look=P(0.7, -0.6), tail=12.0)
    return floor_line(-420, 560) + ink.bed() + ink.steps() + him(pose, at=(ink.OFF_X, 0.0)), (120, -190), 1.45


def steps_climb_wide():
    """The bed, the steps and him halfway up, seen from further back."""
    w = dog.walk(150.0, ink.ground, -150.0, edges=ink.EDGES)
    pose = dog.pose(**w, lid=0.2, brow=-0.15, look=P(0.7, -0.6), tail=12.0)
    return floor_line(-500, 700) + ink.bed() + ink.steps() + him(pose, at=(ink.OFF_X, 0.0)), (120, -200), 1.0


def bed_asleep():
    """The top of the steps, the bed, and him asleep on it."""
    lie = dog.lying(150.0, ink.TOP + 1.5 * ink.D[1])
    pose = dog.pose(**{**lie, "head": 22.0}, lid=0.95, look=P(0.5, 0.5), brow=-0.3, tail=14.0)
    return floor_line(-420, 700) + ink.bed() + ink.steps() + him(pose, at=(ink.OFF_X, 0.0)), (190, -200), 1.35


def bed_measure():
    """The bed and the steps with a bracket from the floor to the top of the mattress."""
    top = ink.TOP + ink.D[1]
    x = -190.0
    s = floor_line(-330, 640) + ink.bed() + ink.steps()
    s += [line(x, FL, x, top), line(x - 18, FL, x + 18, FL), line(x - 18, top, x + 18, top),
          line(x, FL, x - 11, FL - 22), line(x, FL, x + 11, FL - 22), line(x, top, x - 11, top + 22), line(x, top, x + 11, top + 22)]
    return s, (150, -190), 1.45


def steps_only():
    return floor_line(-260, 500) + ink.bed() + ink.steps(), (110, -170), 1.7


def steps_wood_tile():
    """The steps on wood, and on tile, the two floors the page names."""
    s = planks(-440, 130, FL, FL + 58) + tiles(130, 700, FL, FL + 58) + ink.steps()
    return s, (130, -80), 1.7


def dog_away():
    """He lies on his floor bed with his back to the steps."""
    cx = -150.0
    pose = dog.pose(**{**dog.lying(cx, FL), "head": 14.0}, lid=0.5, look=P(0.0, 0.4), brow=0.1, tail=10.0)
    s = floor_line(-640, 560) + ink.bed() + ink.steps() + mat(-470, 20) + mirror(him(pose), cx)
    return s, (-60, -170), 1.3


def backs_down():
    """He stands with his back to the steps and his head turned away."""
    cx = 40.0
    pose = standing_pose(cx, head=2.0, lid=0.45, brow=0.3, look=P(0.8, 0.5), tail=-6.0)
    return floor_line(-420, 560) + ink.bed() + ink.steps() + mirror(him(pose), cx), (140, -170), 1.45


def lift_hand():
    """He stands by the bed and a hand comes down from behind to lift him."""
    x = -40.0
    pose = standing_pose(x, head=-26.0, lid=0.25, brow=-0.5, look=P(0.4, -0.7), tail=4.0)
    belly = P(x + 50, FL - 62)
    path = [belly + (-330, -340), belly + (-215, -215), belly + (-110, -110), belly + (-30, -26)]
    arm = ink.arm(path, width=52, wrist=34, thumb=1, sleeve=0.55)
    return floor_line(-520, 480) + ink.bed(foot=-330.0) + him(pose) + arm, (80, -170), 1.5


def ramp():
    """A long ramp from the floor to the bed, and him at the foot of it. A plain slope: not our product."""
    top = ink.TOP + ink.D[1]
    x1, x0 = -110.0, -630.0
    wedge = np.array([(x0, FL), (x1, top), (x1, FL)], float)
    pose = standing_pose(x0 - 120, head=-16.0, lid=0.25, brow=-0.3, look=P(0.7, -0.4), tail=8.0)
    s = floor_line(-880, 420) + ink.bed() + [("under", wedge, (150, 140, 128), 1.0, True)] + him(pose)
    return s, (-330, -170), 1.05


def steps_sit_beside():
    """He sits beside the steps and looks up at them."""
    pose = sit_pose(-210.0, face="side", head=0.0, lid=0.3, brow=-0.2, look=P(0.7, 0.0), tail=12.0)
    return floor_line(-420, 560) + ink.bed() + ink.steps() + him(pose), (110, -170), 1.45


def sniff_steps():
    """He stands at the first step with his nose down, finding out what it is."""
    pose = standing_pose(-170.0, head=30.0, lid=0.3, brow=-0.45, look=P(0.7, 0.7), tail=6.0)
    return floor_line(-420, 560) + ink.bed() + ink.steps() + him(pose), (95, -170), 1.45


def pair_sit():
    """The steps and him sitting beside them, looking up: no bed, so it sits small in a wide picture."""
    pose = sit_pose(-190.0, face="side", head=0.0, lid=0.3, brow=-0.2, look=P(0.7, 0.0), tail=12.0)
    return floor_line(-380, 500) + ink.steps() + him(pose), (30, -110), 1.35


def pair_climb():
    """The steps and him halfway up, no bed."""
    w = dog.walk(95.0, ink.ground, -150.0, edges=ink.EDGES)
    pose = dog.pose(**w, lid=0.2, brow=-0.15, look=P(0.7, -0.6), tail=12.0)
    return floor_line(-380, 500) + ink.steps() + him(pose, at=(ink.OFF_X, 0.0)), (80, -150), 1.1


def pair_sniff():
    """The steps and him with his nose down at the first one, no bed."""
    pose = standing_pose(-170.0, head=30.0, lid=0.3, brow=-0.45, look=P(0.7, 0.7), tail=6.0)
    return floor_line(-380, 500) + ink.steps() + him(pose), (60, -110), 1.5


def steps_run():
    """The steps with a bracket along the floor under them: the 28 in they take."""
    x0, x1, y = 0.0, ink.N * ink.T, FL + 40
    s = floor_line(-300, 520) + ink.steps()
    s += [line(x0, y, x1, y), line(x0, y - 18, x0, y + 18), line(x1, y - 18, x1, y + 18),
          line(x0, y, x0 + 22, y - 11), line(x0, y, x0 + 22, y + 11), line(x1, y, x1 - 22, y - 11), line(x1, y, x1 - 22, y + 11)]
    return s, (110, -100), 1.6


SCENES = {f.__name__: f for f in (sit_front, sit_front_smile, sit_front_tilt, steps_look, steps_climb, bed_asleep,
                                  bed_measure, steps_only, steps_wood_tile, dog_away, backs_down, lift_hand, ramp,
                                  steps_sit_beside, sniff_steps, steps_climb_wide, pair_sit, pair_climb, pair_sniff, steps_run)}


def render(name):
    """The scene drawn at 1080 by 1920, its camera on the middle of the subject."""
    shapes, (cx, cy), z = SCENES[name]()
    return Image.fromarray(ink.draw(shapes, Camera(W, H, lambda t: cx, lambda t: cy, lambda t: z), 0.0, 3))


def path(name):
    return CACHE / f"{name}.png"


def get(name, force=False):
    """The scene's picture, 1080 by 1920, drawn once and kept in art/."""
    if name not in SCENES:
        raise SystemExit(f"no scene {name!r}: {', '.join(SCENES)}")
    if force or not path(name).exists():
        CACHE.mkdir(exist_ok=True)
        render(name).save(path(name))
    return level(Image.open(path(name)).convert("RGB"))


def level(im):
    """The picture lightened so its paper is exactly the card's paper (the rig's grain tints it a shade darker)."""
    a = np.asarray(im, np.float32)
    edge = np.concatenate([a[:40].reshape(-1, 3), a[:, :24].reshape(-1, 3), a[:, -24:].reshape(-1, 3)])
    edge = edge[edge.min(1) > 225]
    k = np.array(PAPER, np.float32) / np.median(edge, axis=0) if len(edge) else 1.0
    return Image.fromarray(np.clip(a * k, 0, 255).astype(np.uint8))


def fade(n, k):
    """A ramp 0 to 1 over k values, then 1 to n - k, then 1 to 0 over the last k."""
    m = np.ones(n, np.float32)
    k = min(k, n // 2)
    m[:k] = np.linspace(0, 1, k, dtype=np.float32)
    m[n - k:] = np.linspace(1, 0, k, dtype=np.float32)
    return m


def crop(im, box_w, box_h, dy=0, zoom=1.0, feather=44):
    """The picture as a box_w by box_h band of paper: the scene shrunk or grown by `zoom` about its middle (dy moves it
    down), and its edges faded into the paper so it has no hard border."""
    if zoom != 1.0:
        im = im.resize((round(im.width * zoom), round(im.height * zoom)), Image.LANCZOS)
    m = np.ones((im.height, im.width), np.float32)
    if im.width < box_w:                                  # narrower than the box: its sides fade too
        m *= fade(im.width, 150)[None, :]
    if im.height < box_h:
        m *= fade(im.height, 150)[:, None]
    out = Image.new("RGB", (box_w, box_h), PAPER)
    out.paste(im, ((box_w - im.width) // 2, (box_h - im.height) // 2 + dy), Image.fromarray((m * 255).astype(np.uint8)))
    e = np.ones((box_h, box_w), np.float32) * fade(box_h, feather)[:, None]
    a = np.asarray(out, np.float32) * e[..., None] + np.array(PAPER, np.float32) * (1 - e[..., None])
    return Image.fromarray(a.astype(np.uint8))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--force"]
    force = "--force" in sys.argv
    if args:
        out = Path(args[1]) if len(args) > 1 else path(args[0])
        out.parent.mkdir(parents=True, exist_ok=True)
        render(args[0]).save(out)
        print(out)
    else:
        for n in SCENES:
            had = path(n).exists()
            get(n, force)
            print(f"{n}: {'kept' if had and not force else 'drawn'}")
