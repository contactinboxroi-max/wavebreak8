"""Turn the white gift box in writes_a.png and opens_a.png black, with code, at no cost.

Why: Claude's prompt asked for a white box and the box that ships is black (the supplier's option reads "Silver
black box"). Owner, 2026-11-13: "Can't you just color them with code?" Each box is outlined by hand (the corner
points below, read off the picture) and darkened inside the outline; her two thumbs, which lie in front of the box,
are outlined too and left alone, and strongly colored pixels at the edge (red paper, wood) keep their color. The shading of the box is kept, so its faces and edges
still read. Run from the repo root:
    python reels/ads/own-page/page/recolor_box.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).parent
BOXES = {
    "writes": [(348, 800), (516, 779), (609, 820), (610, 850), (606, 916), (426, 942), (353, 895), (347, 837)],
    "opens": [(435, 243), (694, 325), (693, 346), (594, 600), (585, 649), (324, 609), (324, 500), (315, 496), (315, 480)],
}
# What lies in front of a box and must keep its color: her two thumbs and the fingers under the box. Inside these
# outlines only skin colored pixels are kept; the pale box between them is still darkened.
KEEP = {
    "opens": [[(555, 500), (580, 497), (600, 512), (618, 545), (625, 590), (585, 602), (565, 570), (549, 535)],
              [(318, 545), (345, 542), (354, 557), (353, 582), (335, 601), (318, 601)],
              [(340, 610), (445, 624), (445, 700), (340, 700)]],
}

GATE = {"writes": 0.78, "opens": 0.50}      # the saturation above which a pixel is never darkened


def soft(size, polys, blur, shrink=0):
    m = Image.new("L", size, 0)
    for poly in polys:
        ImageDraw.Draw(m).polygon(poly, fill=255)
    if shrink:      # the hand-drawn outlines run a few pixels wide of the fingers
        m = m.filter(ImageFilter.MinFilter(shrink))
    return np.asarray(m.filter(ImageFilter.GaussianBlur(blur))).astype(np.float32) / 255


def recolor(name):
    im = Image.open(HERE / f"{name}_a.png").convert("RGB")
    a = np.asarray(im).astype(np.float32) / 255
    v, lo = a.max(axis=2), a.min(axis=2)
    s = np.where(v > 0, (v - lo) / np.maximum(v, 1e-6), 0)
    gate = np.clip((GATE[name] - s) / 0.10, 0, 1)      # strong color (red paper) at the outline's edge is left alone
    skin = np.clip((s - 0.12) / 0.06, 0, 1)
    m = soft(im.size, [BOXES[name]], 1.0) * gate * (1 - soft(im.size, KEEP.get(name, []), 1.5, shrink=9) * skin)
    m = m[..., None]
    grey = a.mean(axis=2, keepdims=True)
    dark = (grey ** 1.6) * 0.22 * np.array([1.0, 0.98, 0.96], dtype=np.float32)      # matte black, faintly warm, shading kept
    out = a * (1 - m) + dark * m
    Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(HERE / f"{name}_black.png")
    print(f"{name}_black.png", f"{float(m.mean()) * 100:.1f}% of the picture recolored")


if __name__ == "__main__":
    for n in BOXES:
        recolor(n)
