"""Cut each big-<face>.jpg out of its white background and open the eye hole, into PNGs for the picture maker.
Writes brand/drafts/old-man-winter/friend/img/<face>.png and prints the eye-hole box of each."""
import sys
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
from collections import deque

ROOT = "C:/Users/Hugil/OneDrive/Desktop/wavebreak8/"
SRC = ROOT + "cloudflare/pages/public/masks/img/big-%s.jpg"
OUT = ROOT + "brand/drafts/old-man-winter/friend/img/%s.webp"
import os
os.makedirs(os.path.dirname(OUT), exist_ok=True)


def flood(mask_ok, seeds):
    h, w = mask_ok.shape
    seen = np.zeros_like(mask_ok, dtype=bool)
    q = deque()
    for s in seeds:
        if mask_ok[s]:
            seen[s] = True
            q.append(s)
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and not seen[ny, nx] and mask_ok[ny, nx]:
                seen[ny, nx] = True
                q.append((ny, nx))
    return seen


BOXES = {"grin": (272, 276, 772, 420), "cigarette": (268, 288, 718, 442), "stern": (306, 320, 706, 462), "moustache": (250, 318, 776, 458), "laughing": (262, 310, 782, 446)}

for face in sys.argv[1:]:
    im = Image.open(SRC % face).convert("RGB")
    a = np.asarray(im).astype(int)
    h, w, _ = a.shape
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx, mn = a.max(-1), a.min(-1)
    # background: near white, flood from the border
    white = (mn > 232)
    border = [(0, x) for x in range(w)] + [(h - 1, x) for x in range(w)] + [(y, 0) for y in range(h)] + [(y, w - 1) for y in range(h)]
    bg = flood(white, border)
    # eye panel: pale and grey (low saturation), flood from the centre of the upper third band
    grey = (mn > 150) & (mx - mn < 30)
    seeds = [(y, x) for y in range(int(h * 0.25), int(h * 0.5), 4) for x in range(int(w * 0.35), int(w * 0.65), 4) if grey[y, x]][:50]
    grey[:int(h * 0.22), :] = False
    grey[int(h * 0.52):, :] = False
    eye = flood(grey, seeds) if seeds else np.zeros_like(grey)
    if face in BOXES:  # hand-set opening (shaded panels the flood cannot follow)
        x0, y0, x1, y1 = BOXES[face]
        m = Image.new('L', (w, h), 0)
        ImageDraw.Draw(m).rounded_rectangle((x0, y0, x1, y1), radius=(y1 - y0) // 2, fill=255)
        eye = np.asarray(m) > 0
    # keep only the largest sensible part (the eye panel sits in the top half)
    eye[int(h * 0.55):, :] = False
    ys, xs = np.nonzero(eye)
    alpha = np.full((h, w), 255, np.uint8)
    alpha[bg] = 0
    alpha[eye] = 0
    al = Image.fromarray(alpha).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    out = im.convert("RGBA")
    out.putalpha(al)
    # keep the full square (the face points are found on the same square), 640 wide, as WebP
    bb = (0, 0, 0, 0)
    out.resize((640, 640), Image.LANCZOS).save(OUT % face, quality=85, method=6)
    if len(xs):
        ex0, ex1, ey0, ey1 = xs.min() - bb[0], xs.max() - bb[0], ys.min() - bb[1], ys.max() - bb[1]
        print(face, "size", out.size, "eye box", ex0, ey0, ex1, ey1, "eye px", len(xs))
    else:
        print(face, "size", out.size, "NO EYE FOUND")
