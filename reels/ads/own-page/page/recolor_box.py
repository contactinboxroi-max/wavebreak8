"""Turn the white gift box in writes_a.png and opens_a.png black, with code, at no cost.

Why: Claude's prompt asked for a white box and the box that ships is black (the supplier's option reads "Silver
black box"). Owner, 2026-11-13: "Can't you just color them with code?", then, of the first try on opens, "looks
edited" and "I believe you can fix it. Find a way".

What the first try got wrong, and what this one does:
  1. It painted one flat, cold black. A black box in a sunlit room is dark warm grey with lighter edges, so here
     the box's own light and shade are kept and mapped into the dark tones the rest of the picture already has
     (TONE), with a little film grain so it does not look smoother than the picture around it.
  2. Her thumbs were outlined by hand, which left a pale fringe. Here skin is told from cardboard by color: skin
     is much redder than it is green, pale cardboard is not (measured on the picture: 0.05 to 0.07 on the box,
     0.30 and more on her fingers). Her two thumbs are traced at high zoom instead (THUMBS): see the note there.
  3. opens showed bare legs. opens_black.png is cut to a square around the box and her hands (CROP), which
     leaves only a strip of knee at the edge.
Each box is still outlined by hand (the corner points below, read off the picture). Run from the repo root:
    python reels/ads/own-page/page/recolor_box.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).parent
BOXES = {
    "writes": [(348, 800), (516, 779), (609, 820), (610, 850), (606, 916), (426, 942), (353, 895), (347, 837)],
    "opens": [(435, 243), (694, 325), (693, 346), (652, 440), (638, 468), (630, 484), (625, 500), (621, 520), (619, 540),
              (618, 548), (604, 560), (594, 600), (590, 628), (574, 643), (344, 616.5), (321.5, 585), (328.5, 570),
              (328.5, 504), (315, 498), (315, 480)],
}
# (darkest, lightest) tone of the black box, as a share of white, and its tint. opens is in sunlight.
TONE = {"writes": (0.075, 0.21, (1.05, 0.98, 0.92)), "opens": (0.085, 0.27, (1.05, 0.98, 0.93))}
CROP = {"opens": (292, 110, 880, 698)}
# From the sunlit corner of the box to its far corner, and how much lighter the sunlit corner is (opens: sun from the top left).
SUN = {"opens": ((400, 250), (600, 640), 0.07)}
# Her two thumbs (opens), traced at 8 and 10 times size on the original picture: they lie in front of the box and
# are never darkened. Traced, not guessed from color: a thumbnail is as pale as cardboard, and the cardboard
# beside a thumb picks up the skin's warmth, so color alone left specks on the nail and slivers beside it.
THUMBS = [[(558, 499), (563, 498.5), (570, 498.5), (575, 500), (583, 507), (590, 514), (597, 521), (603, 527), (608, 532),
           (612, 538), (616, 545), (621, 553), (626, 561), (636, 574), (636, 604), (583, 604), (581, 596), (581, 584),
           (579, 574), (573, 565), (566, 556), (559, 548), (554, 540), (550, 530), (548.5, 520), (548, 510), (552, 502)],
          [(320, 540.5), (330, 542.5), (340, 543.5), (346, 546), (349.5, 551), (350.5, 557), (349, 562), (345, 567),
           (340, 571.5), (335, 576), (331, 580), (329.5, 584), (323, 584.5), (300, 584.5), (300, 541)]]


def outline(size, polys, grow, blur=0.9):
    """The polygons as a soft mask. Drawn at 4 times size and brought down, so a corner point can sit between pixels."""
    big = Image.new("L", (size[0] * 4, size[1] * 4), 0)
    for poly in (polys if isinstance(polys[0], list) else [polys]):
        ImageDraw.Draw(big).polygon([(x * 4, y * 4) for x, y in poly], fill=255)
    m = big.resize(size, Image.BOX)
    if grow:      # a hand-drawn outline runs a pixel or two inside the real edge
        m = m.filter(ImageFilter.MaxFilter(grow))
    return np.asarray(m.filter(ImageFilter.GaussianBlur(blur))).astype(np.float32) / 255


def recolor(name):
    im = Image.open(HERE / f"{name}_a.png").convert("RGB")
    a = np.asarray(im).astype(np.float32) / 255
    v, lo = a.max(axis=2), a.min(axis=2)
    if name == "opens":
        red = (a[..., 0] - a[..., 1]) / np.maximum(v, 1e-6)
        # Not skin, not red paper. There is no brightness test: one let the blanket's texture switch the edge on and
        # off, which drew a dotted outline. The outline now carries one even, thin dark rim, like a box's own edge.
        # Color is only asked at the rim of the outline, where skin or red paper may lie under it. Well inside the
        # outline everything is box (the thumbs are cut out below), so cardboard warmed by her hand is not left pale.
        inner = Image.fromarray((outline(im.size, BOXES[name], 0, blur=0) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(5))
        inner = np.asarray(inner.filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32) / 255
        keep = np.maximum(inner, np.clip((0.27 - red) / 0.05, 0, 1)) * (1 - outline(im.size, THUMBS, 0, blur=0.6))
        grow = 5
    else:
        s = (v - lo) / np.maximum(v, 1e-6)
        keep = np.clip((0.78 - s) / 0.10, 0, 1)      # not the red paper roll in front of the box
        grow = 0
    m = outline(im.size, BOXES[name], grow) * keep
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32) / 255
    grey = a.mean(axis=2)
    inside = grey[m > 0.6]
    p5, p95 = np.percentile(inside, 5), np.percentile(inside, 95)
    dark, light, tint = TONE[name]
    t = np.clip((grey - p5) / max(p95 - p5, 1e-6), -0.6, 1.5)
    rng = np.random.default_rng(8)
    tone = dark + (light - dark) * t + rng.normal(0, 0.003, grey.shape)
    if name in SUN:      # a matte black lid in sunlight is a little lighter toward the sun
        (x0, y0), (x1, y1), gain = SUN[name]
        yy, xx = np.mgrid[0:grey.shape[0], 0:grey.shape[1]].astype(np.float32)
        along = ((xx - x0) * (x1 - x0) + (yy - y0) * (y1 - y0)) / float((x1 - x0) ** 2 + (y1 - y0) ** 2)
        tone = tone + gain * (1 - np.clip(along, 0, 1))
    black = tone[..., None] * np.array(tint, dtype=np.float32)
    out = a * (1 - m[..., None]) + black * m[..., None]
    res = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))
    if name in CROP:
        res = res.crop(CROP[name]).resize((880, 880), Image.LANCZOS)
    res.save(HERE / f"{name}_black.png")
    print(f"{name}_black.png", res.size, f"{float(m.mean()) * 100:.1f}% of the picture recolored")


if __name__ == "__main__":
    for n in BOXES:
        recolor(n)
