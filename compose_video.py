#!/usr/bin/env python3
"""compose_video.py - build a listing slideshow MP4 from composed kit images.

Own-asset slideshow (Ken Burns zoom + crossfade + CTA card). No filming, no
supplier footage (copyright/policy safe). Output = eBay-ready 1080x1080 H.264.

Encoder = ffmpeg bundled with imageio-ffmpeg (no system ffmpeg needed).
Frames built with Pillow/numpy. Run from project root.

    python compose_video.py            # builds Pro Dive prototype
"""

import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
import imageio.v2 as imageio

SIZE = 1080
FPS = 30
HOLD = 3.2          # seconds each slide is on screen (incl. its zoom)
XFADE = 0.5         # crossfade seconds between slides
ZOOM_START = 1.00
ZOOM_END = 1.08     # slow push-in

HERE = os.path.dirname(os.path.abspath(__file__))
IMGDIR = os.path.join(HERE, "kit images")

# Pro Dive prototype slide list (order matters).
PRO_DIVE = [
    "kit_hero.png",     # Complete tier contents
    "kit_value.png",    # value stack
    "mask_hero.png",    # Mask tier contents
    "mask_value.png",   # mask value
]
CTA_LINES = ["wavebreak8", "Clear-View Guarantee", "Free Tracked Shipping"]


def load_font(size, bold=True):
    for name in (["arialbd.ttf", "segoeuib.ttf", "calibrib.ttf"] if bold
                 else ["arial.ttf", "segoeui.ttf"]):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def fit_square(path):
    """Load image, center-crop to square, resize to SIZE."""
    im = Image.open(path).convert("RGB")
    w, h = im.size
    s = min(w, h)
    im = im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s))
    return im.resize((SIZE, SIZE), Image.LANCZOS)


def ken_burns_frames(im, n):
    """Yield n frames zooming ZOOM_START -> ZOOM_END (center-anchored)."""
    base = np.asarray(im)
    for i in range(n):
        t = i / max(n - 1, 1)
        z = ZOOM_START + (ZOOM_END - ZOOM_START) * t
        cw = int(SIZE / z)
        off = (SIZE - cw) // 2
        crop = base[off:off + cw, off:off + cw]
        frame = Image.fromarray(crop).resize((SIZE, SIZE), Image.LANCZOS)
        yield np.asarray(frame)


def cta_frame():
    im = Image.new("RGB", (SIZE, SIZE), (14, 32, 48))  # deep dive-blue
    d = ImageDraw.Draw(im)
    fonts = [load_font(96), load_font(60), load_font(52)]
    y = SIZE // 2 - 150
    for line, f in zip(CTA_LINES, fonts):
        bb = d.textbbox((0, 0), line, font=f)
        w = bb[2] - bb[0]
        d.text(((SIZE - w) // 2, y), line, font=f, fill=(255, 255, 255))
        y += (bb[3] - bb[1]) + 60
    return np.asarray(im)


def blend(a, b, t):
    return (a.astype(np.float32) * (1 - t) + b.astype(np.float32) * t).astype(np.uint8)


def build(slides, out_path):
    hold_n = int(HOLD * FPS)
    xfade_n = int(XFADE * FPS)

    # Pre-render each slide's ken-burns sequence.
    seqs = []
    for name in slides:
        p = os.path.join(IMGDIR, name)
        if not os.path.exists(p):
            print(f"  MISSING {name}, skip")
            continue
        seqs.append(list(ken_burns_frames(fit_square(p), hold_n)))
    seqs.append([cta_frame()] * hold_n)  # CTA card

    writer = imageio.get_writer(out_path, fps=FPS, codec="libx264",
                                quality=8, macro_block_size=8,
                                ffmpeg_params=["-pix_fmt", "yuv420p"])
    prev_tail = None
    for si, seq in enumerate(seqs):
        if prev_tail is not None:
            for k in range(xfade_n):
                writer.append_data(blend(prev_tail, seq[k], k / xfade_n))
            body = seq[xfade_n:]
        else:
            body = seq
        for fr in body:
            writer.append_data(fr)
        prev_tail = seq[-1]
    writer.close()


def main():
    out = os.path.join(IMGDIR, "pro_dive_video.mp4")
    build(PRO_DIVE, out)
    sz = os.path.getsize(out) / 1e6
    dur = (len(PRO_DIVE) + 1) * HOLD - len(PRO_DIVE) * XFADE
    print(f"WROTE {out}")
    print(f"  {SIZE}x{SIZE}  ~{dur:.1f}s  {sz:.1f} MB  H.264/yuv420p")


if __name__ == "__main__":
    main()
