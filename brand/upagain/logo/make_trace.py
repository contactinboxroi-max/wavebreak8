"""Trace a flat 3-colour raster logo into clean vector paths (navy, amber on a cream base circle).

Run: python -I brand/upagain/logo/make_trace.py restart/dog1_big.jpg system/dog1.svg
"""
import sys
from pathlib import Path

import numpy as np
import potrace
from PIL import Image

NAVY, CREAM, AMBER = (47, 58, 77), (246, 243, 236), (217, 160, 91)
HEX = {"navy": "#2F3A4D", "amber": "#D9A05B", "cream": "#F6F3EC"}


def trace_layer(mask, turd=40):
    pl = potrace.Bitmap(~mask).trace(turdsize=turd, alphamax=1.05, opttolerance=0.35)
    d = ""
    for c in pl:
        s = c.start_point
        d += f"M{s.x:.1f} {s.y:.1f}"
        for seg in c.segments:
            if seg.is_corner:
                d += f"L{seg.c.x:.1f} {seg.c.y:.1f}L{seg.end_point.x:.1f} {seg.end_point.y:.1f}"
            else:
                d += f"C{seg.c1.x:.1f} {seg.c1.y:.1f} {seg.c2.x:.1f} {seg.c2.y:.1f} {seg.end_point.x:.1f} {seg.end_point.y:.1f}"
        d += "Z"
    return d


def main(src, dst):
    im = Image.open(src).convert("RGB")
    w, h = im.size
    side = min(w, h)
    im = im.crop(((w - side) // 2, 0, (w - side) // 2 + side, side)).resize((1200, 1200), Image.LANCZOS)
    a = np.asarray(im).astype(int)
    pal = np.array([NAVY, AMBER, CREAM])
    idx = np.argmin(((a[:, :, None, :] - pal[None, None]) ** 2).sum(-1), axis=2)
    navy, amber = idx == 0, idx == 1
    ys, xs = np.where(navy)
    # the outer ring is the widest navy extent
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0 + y1 - y0) / 4
    pad = 8
    vb = f"{x0 - pad} {y0 - pad} {x1 - x0 + 2 * pad} {y1 - y0 + 2 * pad}"
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">'
           f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{HEX["cream"]}"/>'
           f'<path d="{trace_layer(amber)}" fill="{HEX["amber"]}" fill-rule="evenodd"/>'
           f'<path d="{trace_layer(navy)}" fill="{HEX["navy"]}" fill-rule="evenodd"/></svg>')
    Path(dst).write_text(svg, encoding="utf-8")
    print("wrote", dst, len(svg), "bytes")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
