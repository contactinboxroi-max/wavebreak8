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


# ---------------------------------------------------------------------------
# Supplier-clip composite: branded intro -> supplier footage w/ persistent
# lower-third -> CTA outro. Landscape, matches source dims. Own-brand overlay
# on licensed-risk supplier footage (owner accepted the IP risk).
# ---------------------------------------------------------------------------
LAND_W, LAND_H = 1280, 720
SUP_TRIM = 22.0          # seconds of supplier footage to keep
INTRO_SEC = 1.6
OUTRO_SEC = 2.2
BRAND = "wavebreak8"
INTRO_TITLE = "PRO DIVE KIT"
CAPTIONS = [             # rotating lower-third, MUST be true to product
    "Anti-Fog Tempered Glass",
    "GoPro Mount Included",
    "Dry-Top Snorkel Set",
    "Clear-View Guarantee",
]
CAP_EVERY = 5.0          # seconds each caption shows


def card_landscape(lines, sizes, bg=(14, 32, 48)):
    im = Image.new("RGB", (LAND_W, LAND_H), bg)
    d = ImageDraw.Draw(im)
    fonts = [load_font(s) for s in sizes]
    h = sum((d.textbbox((0, 0), l, font=f)[3] + 40) for l, f in zip(lines, fonts))
    y = (LAND_H - h) // 2
    for l, f in zip(lines, fonts):
        bb = d.textbbox((0, 0), l, font=f)
        d.text(((LAND_W - (bb[2] - bb[0])) // 2, y), l, font=f, fill=(255, 255, 255))
        y += (bb[3] - bb[1]) + 40
    return np.asarray(im)


def overlay_lower_third(frame_arr, caption):
    im = Image.fromarray(frame_arr).convert("RGB")
    if im.size != (LAND_W, LAND_H):
        im = im.resize((LAND_W, LAND_H), Image.LANCZOS)
    band = Image.new("RGBA", (LAND_W, 96), (10, 24, 38, 200))
    im = im.convert("RGBA")
    im.alpha_composite(band, (0, LAND_H - 96))
    d = ImageDraw.Draw(im)
    fb = load_font(40)
    fc = load_font(34, bold=False)
    d.text((28, LAND_H - 74), BRAND, font=fb, fill=(94, 214, 255, 255))
    cb = d.textbbox((0, 0), caption, font=fc)
    d.text((LAND_W - (cb[2] - cb[0]) - 28, LAND_H - 70), caption,
           font=fc, fill=(255, 255, 255, 255))
    return np.asarray(im.convert("RGB"))


def build_supplier(src, out_path):
    reader = imageio.get_reader(src)
    meta = reader.get_meta_data()
    fps = int(round(meta.get("fps", 25)))
    writer = imageio.get_writer(out_path, fps=fps, codec="libx264",
                                quality=8, macro_block_size=8,
                                ffmpeg_params=["-pix_fmt", "yuv420p"])
    # intro
    intro = card_landscape([BRAND, INTRO_TITLE], [64, 88])
    for _ in range(int(INTRO_SEC * fps)):
        writer.append_data(intro)
    # supplier footage w/ rotating lower-third
    max_frames = int(SUP_TRIM * fps)
    for i, fr in enumerate(reader):
        if i >= max_frames:
            break
        cap = CAPTIONS[int((i / fps) // CAP_EVERY) % len(CAPTIONS)]
        writer.append_data(overlay_lower_third(fr, cap))
    reader.close()
    # outro
    outro = card_landscape(["Clear-View Guarantee",
                            "Free Tracked Shipping"], [70, 54])
    for _ in range(int(OUTRO_SEC * fps)):
        writer.append_data(outro)
    writer.close()


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "slideshow"
    if mode == "supplier":
        src = os.path.join(IMGDIR, "prodive_supplier.mp4")
        out = os.path.join(IMGDIR, "pro_dive_branded.mp4")
        build_supplier(src, out)
        dur = INTRO_SEC + SUP_TRIM + OUTRO_SEC
        print(f"WROTE {out}")
        print(f"  {LAND_W}x{LAND_H}  ~{dur:.1f}s  "
              f"{os.path.getsize(out)/1e6:.1f} MB  H.264/yuv420p")
    else:
        out = os.path.join(IMGDIR, "pro_dive_video.mp4")
        build(PRO_DIVE, out)
        dur = (len(PRO_DIVE) + 1) * HOLD - len(PRO_DIVE) * XFADE
        print(f"WROTE {out}")
        print(f"  {SIZE}x{SIZE}  ~{dur:.1f}s  "
              f"{os.path.getsize(out)/1e6:.1f} MB  H.264/yuv420p")


if __name__ == "__main__":
    main()
