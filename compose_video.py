#!/usr/bin/env python3
"""compose_video.py - build a listing slideshow MP4 from composed kit images.

Own-asset slideshow (Ken Burns zoom + crossfade + CTA card). No filming, no
supplier footage (copyright/policy safe). Output = eBay-ready 1080x1080 H.264.

Encoder = ffmpeg bundled with imageio-ffmpeg (no system ffmpeg needed).
Frames built with Pillow/numpy. Run from project root.

    python compose_video.py            # builds Pro Dive prototype
    python compose_video.py sheet <file.mp4> [secs]   # contact sheet of any video

Every build also writes a contact sheet (_sheet_<name>.png) beside the video.
"""

import io
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import brand as B

# The active palette. ONE constant in brand.py re-skins every script that uses
# these roles, which is why they are lookups rather than tuples now.
V = B.ACTIVE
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
INTRO_SEC = 1.6
OUTRO_SEC = 2.2
BRAND = "wavebreak8"
CAP_EVERY = 5.0          # seconds each caption shows

# Per-listing supplier-composite jobs. Run: python compose_video.py supplier <key>
# Captions MUST be true to what the footage actually shows (rehab/VeRO safety).
# "src" is a file in IMGDIR (gitignored). Reuse allowed when the listing shares
# the same supplier item (e.g. family reuses the Pro Dive adult-set footage).
SUPPLIER_JOBS = {
    "pro_dive": {
        "src": "prodive_supplier.mp4",
        "out": "pro_dive_branded.mp4",
        "title": "PRO DIVE KIT",
        "trim": 22.0,
        "captions": [
            "Anti-Fog Tempered Glass",
            "GoPro Mount Included",
            "Dry-Top Snorkel Set",
            "Clear-View Guarantee",
        ],
        "outro": ["Clear-View Guarantee", "Free Tracked Shipping"],
    },
    "family": {
        # HYBRID: adult footage (Pro Dive supplier clip, item 3256804453967780)
        # then a Ken-Burns kids segment over real kids product photos. The kids
        # supplier PDP (3256807148383180) has NO video, so the kids half is shown
        # with owned/composed stills, honestly representing the 2-set bundle.
        "src": "prodive_supplier.mp4",
        "out": "family_branded.mp4",
        "title": "FAMILY SNORKEL SET",
        "trim": 12.0,          # adult footage seconds (shorter, room for kids)
        "captions": [          # over adult footage, adult-true
            "Anti-Fog Tempered Glass",
            "Dry-Top Snorkel",
            "GoPro Mount Included",
        ],
        "kids_imgs": ["kids_hero.png", "kids_value.png"],
        "kids_secs": 8.0,      # Ken-Burns kids stills
        "kids_captions": [     # over kids stills, kids-true
            "Kids Sizes Included",
            "Anti-Fog Kids Mask",
            "Dry-Top Kids Snorkel",
            "4 Fun Colors",
        ],
        "outro": ["Clear-View Guarantee", "Free Tracked Shipping"],
    },
}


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
    # Stop before the render, not after it: a long caption would print over the
    # brand name, and a fix in the job dict is cheaper than a re-read of a finished video.
    if LAND_W - (cb[2] - cb[0]) - 28 < 28 + d.textbbox((0, 0), BRAND, font=fb)[2] + 24:
        raise ValueError(f"caption too long for the lower third, shorten it: {caption!r}")
    d.text((LAND_W - (cb[2] - cb[0]) - 28, LAND_H - 70), caption,
           font=fc, fill=(255, 255, 255, 255))
    return np.asarray(im.convert("RGB"))


# ---------------------------------------------------------------------------
# Side-by-side color slideshow: left = adult set, right = kids set, one color
# pair per slide, cycling. Own/supplier stills, no motion footage. For the
# Family Bundle (adult set + kids set = the 2-pack selling point).
# ---------------------------------------------------------------------------
SPLIT_PAIRS = [          # (adult color, kids color) per slide
    ("blue", "blue"),
    ("yellow", "yellow"),
    ("black", "red"),
    ("white", "green"),
]
SPLIT_HOLD = 2.4         # seconds per slide
SPLIT_XF = 0.4           # crossfade seconds
HEADER_H = 74


def _panel(canvas, img_path, label, x0, crop_top=0.0):
    """Paste a square product image + label into the panel starting at x0 (width 640).
    crop_top removes a top fraction first (adult swatches carry a top-left supplier
    watermark that a ~13% top crop cleanly removes)."""
    d = ImageDraw.Draw(canvas)
    pw = 640
    box = 470
    im = Image.open(img_path).convert("RGB")
    if crop_top:
        w, h = im.size
        im = im.crop((0, int(h * crop_top), w, h))
    im = im.resize((box, box), Image.LANCZOS)
    ix = x0 + (pw - box) // 2
    iy = HEADER_H + (LAND_H - HEADER_H - box - 70) // 2
    canvas.paste(im, (ix, iy))
    f = load_font(38)
    bb = d.textbbox((0, 0), label, font=f)
    d.text((x0 + (pw - (bb[2] - bb[0])) // 2, iy + box + 16), label,
           font=f, fill=(255, 255, 255))


def split_frame(a_color, k_color):
    im = Image.new("RGB", (LAND_W, LAND_H), (14, 32, 48))
    d = ImageDraw.Draw(im)
    # header band
    d.rectangle([0, 0, LAND_W, HEADER_H], fill=(10, 24, 38))
    fb = load_font(40)
    d.text((28, 16), BRAND, font=fb, fill=(94, 214, 255))
    ft = load_font(34)
    t = "FAMILY SNORKEL SET"
    tb = d.textbbox((0, 0), t, font=ft)
    d.text((LAND_W - (tb[2] - tb[0]) - 28, 20), t, font=ft, fill=(255, 255, 255))
    # panels
    base = os.path.join(IMGDIR, "_colorslides")
    _panel(im, os.path.join(base, f"adult_{a_color}.jpg"),
           f"ADULT - {a_color.capitalize()}", 0, crop_top=0.13)
    _panel(im, os.path.join(base, f"kids_{k_color}.jpg"),
           f"KIDS - {k_color.capitalize()}", LAND_W // 2)
    # center divider
    d.line([(LAND_W // 2, HEADER_H + 10), (LAND_W // 2, LAND_H - 10)],
           fill=(60, 90, 115), width=2)
    return np.asarray(im)


def build_split(out_path):
    hold_n = int(SPLIT_HOLD * FPS)
    xf_n = int(SPLIT_XF * FPS)
    seqs = [[split_frame(a, k)] * hold_n for a, k in SPLIT_PAIRS]
    intro = card_landscape([BRAND, "FAMILY SNORKEL SET"], [64, 88])
    outro = card_landscape(["Clear-View Guarantee", "Free Tracked Shipping"], [70, 54])
    all_seqs = [[intro] * int(INTRO_SEC * FPS)] + seqs + [[outro] * int(OUTRO_SEC * FPS)]
    writer = imageio.get_writer(out_path, fps=FPS, codec="libx264",
                                quality=8, macro_block_size=8,
                                ffmpeg_params=["-pix_fmt", "yuv420p"])
    prev_tail = None
    for seq in all_seqs:
        if prev_tail is not None:
            for k in range(xf_n):
                writer.append_data(blend(prev_tail, seq[k], k / xf_n))
            body = seq[xf_n:]
        else:
            body = seq
        for fr in body:
            writer.append_data(fr)
        prev_tail = seq[-1]
    writer.close()
    dur = INTRO_SEC + len(SPLIT_PAIRS) * SPLIT_HOLD + OUTRO_SEC
    return out_path, dur


# ---------------------------------------------------------------------------
# Single-product color slideshow: one centered product image per slide, cycling
# color. For single-line multi-color listings (Kids). Driven by COLOR_JOBS.
# ---------------------------------------------------------------------------
COLOR_JOBS = {
    "kids": {
        "out": "kids_branded.mp4",
        "title": "KIDS SNORKEL SET",
        "slides": [          # (label, file in _colorslides/, crop_top)
            ("Green", "kids_green.jpg", 0.0),
            ("Yellow", "kids_yellow.jpg", 0.0),
            ("Red", "kids_red.jpg", 0.0),
            ("Blue", "kids_blue.jpg", 0.0),
        ],
        "outro": ["Clear-View Guarantee", "Free Tracked Shipping"],
    },
}


def _header(d, title):
    d.rectangle([0, 0, LAND_W, HEADER_H], fill=(10, 24, 38))
    d.text((28, 16), BRAND, font=load_font(40), fill=(94, 214, 255))
    ft = load_font(34)
    tb = d.textbbox((0, 0), title, font=ft)
    d.text((LAND_W - (tb[2] - tb[0]) - 28, 20), title, font=ft, fill=(255, 255, 255))


def color_frame(title, label, fname, crop_top):
    im = Image.new("RGB", (LAND_W, LAND_H), (14, 32, 48))
    d = ImageDraw.Draw(im)
    _header(d, title)
    box = 500
    src = Image.open(os.path.join(IMGDIR, "_colorslides", fname)).convert("RGB")
    if crop_top:
        w, h = src.size
        src = src.crop((0, int(h * crop_top), w, h))
    src = src.resize((box, box), Image.LANCZOS)
    ix = (LAND_W - box) // 2
    iy = HEADER_H + (LAND_H - HEADER_H - box - 70) // 2
    im.paste(src, (ix, iy))
    fl = load_font(46)
    lb = d.textbbox((0, 0), label, font=fl)
    d.text(((LAND_W - (lb[2] - lb[0])) // 2, iy + box + 14), label,
           font=fl, fill=(255, 255, 255))
    return np.asarray(im)


def build_colors(job):
    out_path = os.path.join(IMGDIR, job["out"])
    hold_n = int(SPLIT_HOLD * FPS)
    xf_n = int(SPLIT_XF * FPS)
    seqs = [[color_frame(job["title"], lab, fn, ct)] * hold_n
            for lab, fn, ct in job["slides"]]
    intro = card_landscape([BRAND, job["title"]], [64, 88])
    outro = card_landscape(job["outro"], [70, 54])
    all_seqs = [[intro] * int(INTRO_SEC * FPS)] + seqs + [[outro] * int(OUTRO_SEC * FPS)]
    writer = imageio.get_writer(out_path, fps=FPS, codec="libx264",
                                quality=8, macro_block_size=8,
                                ffmpeg_params=["-pix_fmt", "yuv420p"])
    prev_tail = None
    for seq in all_seqs:
        if prev_tail is not None:
            for k in range(xf_n):
                writer.append_data(blend(prev_tail, seq[k], k / xf_n))
            body = seq[xf_n:]
        else:
            body = seq
        for fr in body:
            writer.append_data(fr)
        prev_tail = seq[-1]
    writer.close()
    dur = INTRO_SEC + len(job["slides"]) * SPLIT_HOLD + OUTRO_SEC
    return out_path, dur


# ---------------------------------------------------------------------------
# Stills slideshow: Ken-Burns over already-composed square images (self-branded
# hero/workflow/value cards), pillarboxed, crossfade, brand intro + outro.
# For single-SKU listings with no supplier video (Beach, Dive Nav, Snorkel Care).
# ---------------------------------------------------------------------------
STILL_HOLD = 2.8         # seconds per still (incl. its zoom)
STILLS_JOBS = {
    "beach": {
        "out": "beach_branded.mp4",
        "title": "BEACH DRY SET",
        "imgs": ["beach3_hero.png", "beach3_workflow.png", "beach3_fits.png"],
        "outro": ["Stay-Dry Guarantee", "Free Tracked Shipping"],
    },
    "pool_swim": {
        "out": "pool_swim_branded.mp4",
        "title": "SWIM TRAINING KIT",
        "imgs": ["pool_swim_hero.png", "pool_swim_value.png"],
        "outro": ["Clear-View Guarantee", "Free Tracked Shipping"],
    },
    "adventure_drybag": {
        "out": "adventure_drybag_branded.mp4",
        "title": "ADVENTURE DRY BAG KIT",
        "imgs": ["adv_drybag_hero.png", "adv_drybag_value.png"],
        "outro": ["Adventure-Dry Guarantee", "Free Tracked Shipping"],
    },
    # swim_buoy MOVED to HYBRID_JOBS (real pouch demo clip + buoy/whistle stills).
    # Rebuilt 2026-07-26 as own-composed stills (eBay moderation stripped the
    # supplier-footage versions). Reuse each listing's own hero/value composites.
    "pro_dive": {
        "out": "pro_dive_branded.mp4",
        "title": "PRO DIVE KIT",
        "imgs": ["kit_hero.png", "kit_value.png", "mask_hero.png", "mask_value.png"],
        "outro": ["Clear-View Guarantee", "Free Tracked Shipping"],
    },
    "kids": {
        "out": "kids_branded.mp4",
        "title": "KIDS SNORKEL SET",
        "imgs": ["kids_hero.png", "kids_value.png"],
        "outro": ["Clear-View Guarantee", "Free Tracked Shipping"],
    },
    "family": {
        "out": "family_branded.mp4",
        "title": "FAMILY SNORKEL BUNDLE",
        "imgs": ["family_hero.png", "family_value.png"],
        "outro": ["Clear-View Guarantee", "Free Tracked Shipping"],
    },
    "dive_nav": {
        "out": "dive_nav_branded.mp4",
        "title": "DIVE NAVIGATION KIT",
        "imgs": ["dive_nav_hero.png", "dive_nav_value.png"],
        "outro": ["30-Day Money-Back", "Free Tracked Shipping"],
    },
    "snorkel_care": {
        "out": "care_branded.mp4",
        "title": "SNORKEL CARE KIT",
        "imgs": ["care_hero.png", "care_value.png"],
        "outro": ["Clear-View Guarantee", "Free Tracked Shipping"],
    },
}


def build_stills(job):
    out_path = os.path.join(IMGDIR, job["out"])
    hold_n = int(STILL_HOLD * FPS)
    xf_n = int(SPLIT_XF * FPS)
    seqs = [list(kb_landscape(os.path.join(IMGDIR, n), hold_n)) for n in job["imgs"]]
    intro = card_landscape([BRAND, job["title"]], [64, 88])
    outro = card_landscape(job["outro"], [70, 54])
    all_seqs = [[intro] * int(INTRO_SEC * FPS)] + seqs + [[outro] * int(OUTRO_SEC * FPS)]
    writer = imageio.get_writer(out_path, fps=FPS, codec="libx264",
                                quality=8, macro_block_size=8,
                                ffmpeg_params=["-pix_fmt", "yuv420p"])
    prev_tail = None
    for seq in all_seqs:
        if prev_tail is not None:
            for k in range(xf_n):
                writer.append_data(blend(prev_tail, seq[k], k / xf_n))
            body = seq[xf_n:]
        else:
            body = seq
        for fr in body:
            writer.append_data(fr)
        prev_tail = seq[-1]
    writer.close()
    dur = INTRO_SEC + len(job["imgs"]) * STILL_HOLD + OUTRO_SEC
    return out_path, dur


# ---------------------------------------------------------------------------
# Showcase: item-by-item Ken-Burns over REAL PRODUCT PHOTOS (not marketing
# cards). Each item gets 1-3 of its own photos (different angles), a branded
# lower-third naming it, wrapped in brand intro + guarantee outro. This is the
# "hybrid" style the owner asked for: own-composed intro/outro + real item
# footage, showing the buyer the actual gear instead of a slide deck.
# Photos are curated supplier crops kept local in `kit images` (gitignored).
# ---------------------------------------------------------------------------
SHOW_PER = 2.4           # seconds per photo (incl. its zoom)
SHOWCASE_JOBS = {
    # 4 Piece Angler Tool Kit. Pans the CLEANED single-tool exports written by
    # compose_fishing_tool_images.py (_fishv_*.png), never the raw supplier
    # frames: the raw pliers shot carries four colourways we do not ship, the
    # raw gripper detail shots are a branded "Fish Grip" variant we do not ship,
    # the raw scissors hero is watermarked PROBEROS, and the raw zinger hero is
    # a 4PCS pack. One beat per tool, four beats, matching the honest count.
    "fishing_tool": {
        "out": "fishing_tool_branded.mp4",
        "title": "4 PIECE ANGLER TOOL KIT",
        "items": [
            {"cap": "Lip Gripper - control the fish", "imgs": ["_fishv_gripper.png"]},
            {"cap": "Stainless Pliers - back the hook out", "imgs": ["_fishv_pliers.png"]},
            {"cap": "Braid Scissors - cuts PE line", "imgs": ["_fishv_scissors.png"]},
            {"cap": "Zinger Retractor - nothing lost overboard", "imgs": ["_fishv_zinger.png"]},
        ],
        "outro": ["Tackle-Ready Guarantee", "4 real tools. Free Tracked Shipping"],
    },
    "snorkel_care": {
        "out": "care_branded.mp4",
        "title": "SNORKEL CARE KIT",
        "items": [
            {"cap": "Anti-Fog Spray 20ml", "imgs": ["_care_c1.jpg", "_af0.jpg"]},
            {"cap": "Silicone Mouthpiece (Blue)", "imgs": ["_mpblue1.jpg", "_mpblue2.jpg"]},
            {"cap": "Snorkel Strap Keeper", "imgs": ["_care_c4.jpg", "_care_c0.jpg"]},
        ],
        "outro": ["Clear-View Guarantee", "Free Tracked Shipping"],
    },
    # No supplier motion footage for these three -> showcase REAL product photos
    # (Ken-Burns, item-by-item) instead of the old marketing-card slideshow.
    # _pd_*.jpg = adult dive-set photos, watermark cropped (base 3256804453967780,
    # shared by Pro Dive + Family adult). _colorslides/kids_*.jpg = clean kids sets.
    "pro_dive": {
        "out": "pro_dive_branded.mp4",
        "title": "PRO DIVE KIT",
        # every kit component gets its own beat so the buyer sees all 5 pieces,
        # not just the mask. _pdg3 (antifog 20ml) + _pdg2 (mesh) are clean live
        # gallery raws; _pd_* / _pdg5c are full-set shots (watermark cropped).
        "items": [
            {"cap": "Anti-Fog Tempered Glass Mask", "imgs": ["_pd_black.jpg", "_pd_blue.jpg"]},
            {"cap": "Dry-Top Snorkel + GoPro Mount", "imgs": ["_pdg5c.jpg"]},
            {"cap": "Anti-Fog Spray 20ml", "imgs": ["_pdg3.jpg"]},
            {"cap": "Mesh Carry Bag", "imgs": ["_pdg2.jpg"]},
            {"cap": "4 Colors Available", "imgs": ["_pd_white.jpg", "_pd_yellow.jpg"]},
        ],
        "outro": ["Clear-View Guarantee", "Free Tracked Shipping"],
    },
    "kids": {
        "out": "kids_branded.mp4",
        "title": "KIDS SNORKEL SET",
        "items": [
            {"cap": "Youth-Fit Mask + Snorkel (Green)", "imgs": ["_colorslides/kids_green.jpg"]},
            {"cap": "Youth-Fit Mask + Snorkel (Yellow)", "imgs": ["_colorslides/kids_yellow.jpg"]},
            {"cap": "Youth-Fit Mask + Snorkel (Red)", "imgs": ["_colorslides/kids_red.jpg"]},
            {"cap": "Youth-Fit Mask + Snorkel (Blue)", "imgs": ["_colorslides/kids_blue.jpg"]},
        ],
        "outro": ["Clear-View Guarantee", "Free Tracked Shipping"],
    },
    "family": {
        "out": "family_branded.mp4",
        "title": "FAMILY SNORKEL BUNDLE",
        "items": [
            {"cap": "Adult Dive Set", "imgs": ["_pd_blue.jpg", "_pd_black.jpg"]},
            {"cap": "Kids Snorkel Set", "imgs": ["_colorslides/kids_blue.jpg", "_colorslides/kids_red.jpg"]},
        ],
        "outro": ["Clear-View Guarantee", "Free Tracked Shipping"],
    },
    # Dive Light Kit: no sourceable/reusable motion clip for a dive torch or strobe
    # -> SHOWCASE over REAL component photos (strip-safe own-asset per docs/video.md
    # DEFAULT RULE). _dive_primary_* = torch (underwater + product + lanyard),
    # _dive_strobe_* = water-activated clip-on beacon.
    "dive_light": {
        "out": "dive_light_branded.mp4",
        "title": "DIVE LIGHT KIT",
        "items": [
            {"cap": "IP68 100M Rechargeable Dive Torch", "imgs": ["_dive_primary_1.jpg", "_dive_primary_3.jpg"]},
            {"cap": "18650 Battery + Wrist Hand-Rope", "imgs": ["_dive_primary_2.jpg", "_dive_primary_4.jpg"]},
            {"cap": "Water-Activated Safety Strobe", "imgs": ["_dive_strobe_1.jpg", "_dive_strobe_3.jpg"]},
        ],
        "outro": ["Bright-Dive Guarantee", "Free Tracked Shipping"],
    },
    # Strip-safe rebuilds (2026-07-28). The HYBRID versions of these three reused
    # the scraped _cruise_pouch_supplier.mp4 motion clip -> eBay moderation pulled
    # the whole video ~24h after attach. Pure own-photo Ken-Burns showcase survives.
    # Shared Cruise floating pouch shown via clean crop _beach_pouch_c.jpg.
    "kayak_deck_bag": {
        "out": "kayak_deck_bag_branded.mp4",
        "title": "KAYAK DECK BAG KIT",
        "items": [
            {"cap": "Mesh Deck Bag, Bungee-Mounted", "imgs": ["_kayak_deckbag_1.jpg", "_kayak_deckbag_main.jpg"]},
            {"cap": "Fits Any Kayak or SUP Deck", "imgs": ["_kayak_deckbag_2.jpg", "_kayak_deckbag_marina.jpg"]},
            {"cap": "Floating Waterproof Phone Pouch", "imgs": ["_beach_pouch_c.jpg"]},
        ],
        "outro": ["Deck-Ready Guarantee", "Free Tracked Shipping"],
    },
    "scuba_gear_bag": {
        "out": "scuba_gear_bag_branded.mp4",
        "title": "SCUBA GEAR BAG KIT",
        "items": [
            {"cap": "Mesh Dive Gear Duffle, Drains + Dries", "imgs": ["_scuba_bag_c.jpg", "_scuba_bag_a.jpg"]},
            {"cap": "Floating Waterproof Phone Pouch", "imgs": ["_beach_pouch_c.jpg"]},
            {"cap": "Mask Anti-Fog, Clear First Dive", "imgs": ["_scuba_antifog.jpg"]},
        ],
        "outro": ["Dive-Ready Guarantee", "Free Tracked Shipping"],
    },
    # surf_changing_mat: no sourceable motion clip for the mat -> SHOWCASE over REAL
    # component photos (strip-safe own-asset per docs/video.md DEFAULT RULE). Mat photos
    # _surfmat_0 (dual form: flat mat + carry bag), _surfmat_1 (flat mat w/ 70cm dims),
    # _surfmat_2 (cinched carry bag). Shared Cruise floating pouch shown via clean crop
    # _beach_pouch_c.jpg. Blue-camo one-size mat, honest changing-mat framing.
    # Beach Dry Set v4. The v3 video (beach_branded.mp4, MOTION) is ORPHANED and must
    # NOT be reused: v3's third layer was a pink card pouch and v4 ships a black PVC
    # waist pack, so that footage shows a part that does not ship. Own-photo showcase,
    # strip-safe, no supplier motion clip.
    #
    # BAG STILLS COME FROM compose_beach_v4_images.py (_b4v_*.jpg), never the raw
    # supplier photo: that photo is printed '6L' and this listing sells 6L, 12L and 24L
    # off it, so the size badge has to be stamped on. Same stamp function as the gallery,
    # so video and gallery cannot drift into showing a buyer a different size.
    #
    # ONE composed card (beach4_sizes.png) earns its beat because size IS the variation
    # axis and the reason v4 exists. Everything else is a real component photo, so this
    # is item-showcase-led, not the marketing-card slideshow the owner rejected.
    # Deliberately NO dedicated 24L beat even though 24L is the fattest tier (36.9%):
    # one video plays on all three variation pages, so it stays size-neutral and lets
    # the ladder card present the choice evenly.
    "beach_v4": {
        "out": "beach4_branded.mp4",
        "title": "BEACH DRY SET",
        "items": [
            {"cap": "Roll-Top Dry Bag - 6L, 12L or 24L", "imgs": ["_b4v_bag.jpg"]},
            {"cap": "Same 3-Layer Set at Every Size", "imgs": ["_b4v_sizes.png"]},
            {"cap": "Floating Waterproof Phone Pouch", "imgs": ["_beach_pouch_c.jpg"]},
            {"cap": "PVC Waist Pack, Clear Front Window", "imgs": ["_b4v_waist.jpg"]},
        ],
        "outro": ["Stay-Dry Guarantee", "Free Tracked Shipping"],
    },
    "surf_changing_mat": {
        "out": "surf_changing_mat_branded.mp4",
        "title": "SURF CHANGING MAT KIT",
        "items": [
            {"cap": "Stand-On Wetsuit Changing Mat, 70cm", "imgs": ["_surfmat_0.jpg", "_surfmat_1.jpg"]},
            {"cap": "Drawstrings Into a Carry Bag", "imgs": ["_surfmat_2.jpg"]},
            {"cap": "Floating Waterproof Phone Pouch", "imgs": ["_beach_pouch_c.jpg"]},
        ],
        "outro": ["Change-Dry Guarantee", "Free Tracked Shipping"],
    },
}


def build_showcase(job):
    out_path = os.path.join(IMGDIR, job["out"])
    fps = FPS
    per = int(SHOW_PER * fps)
    xf_n = int(SPLIT_XF * fps)
    # one Ken-Burns seq per photo, tagged with its item caption
    seqs = []
    for item in job["items"]:
        for name in item["imgs"]:
            p = os.path.join(IMGDIR, name)
            if not os.path.exists(p):
                print(f"  MISSING {name}, skip")
                continue
            # gentle zoom (1.05) keeps multi-piece set shots fully in frame
            frames = [overlay_lower_third(fr, item["cap"])
                      for fr in kb_landscape(p, per, z1=1.05)]
            seqs.append(frames)
    intro = card_landscape([BRAND, job["title"]], [64, 88])
    outro = card_landscape(job["outro"], [70, 54])
    all_seqs = ([[intro] * int(INTRO_SEC * fps)] + seqs
                + [[outro] * int(OUTRO_SEC * fps)])
    writer = imageio.get_writer(out_path, fps=fps, codec="libx264",
                                quality=8, macro_block_size=8,
                                ffmpeg_params=["-pix_fmt", "yuv420p"])
    prev_tail = None
    for seq in all_seqs:
        if prev_tail is not None:
            for k in range(xf_n):
                writer.append_data(blend(prev_tail, seq[k], k / xf_n))
            body = seq[xf_n:]
        else:
            body = seq
        for fr in body:
            writer.append_data(fr)
        prev_tail = seq[-1]
    writer.close()
    # No crossfade subtraction: a crossfade overwrites the first frames of the
    # next beat, it does not overlap two beats (330 frames counted, 2026-09-30).
    dur = INTRO_SEC + (len(all_seqs) - 2) * SHOW_PER + OUTRO_SEC
    return out_path, dur


def kb_landscape(img_path, n, z0=1.0, z1=1.08):
    """Yield n landscape frames: square img pillarboxed on dive-blue, slow zoom.

    Uses a SUB-PIXEL float crop box (PIL resize `box=` arg) instead of integer
    numpy slicing. Integer crop offsets snap to whole pixels and jump non-
    monotonically as the zoom ramps -> the crop window jitters +-1px per frame,
    which reads as a visible shake. Float box sampling is smooth = no shake."""
    base = Image.new("RGB", (LAND_W, LAND_H), (14, 32, 48))
    im = Image.open(img_path).convert("RGB").resize((LAND_H, LAND_H), Image.LANCZOS)
    base.paste(im, ((LAND_W - LAND_H) // 2, 0))
    for i in range(n):
        t = i / max(n - 1, 1)
        z = z0 + (z1 - z0) * t
        cw, ch = LAND_W / z, LAND_H / z            # float crop size
        left = (LAND_W - cw) / 2.0                 # float, subpixel-centered
        top = (LAND_H - ch) / 2.0
        box = (left, top, left + cw, top + ch)
        yield np.asarray(base.resize((LAND_W, LAND_H), Image.LANCZOS, box=box))


def build_hybrid(job):
    """Adult supplier footage then a Ken-Burns kids-stills segment. For bundles
    whose kids half has no supplier video (family)."""
    src = os.path.join(IMGDIR, job["src"])
    out_path = os.path.join(IMGDIR, job["out"])
    reader = imageio.get_reader(src)
    fps = int(round(reader.get_meta_data().get("fps", 25)))
    writer = imageio.get_writer(out_path, fps=fps, codec="libx264",
                                quality=8, macro_block_size=8,
                                ffmpeg_params=["-pix_fmt", "yuv420p"])
    # intro
    intro = card_landscape([BRAND, job["title"]], [64, 88])
    for _ in range(int(INTRO_SEC * fps)):
        writer.append_data(intro)
    # adult footage w/ rotating lower-third
    caps = job["captions"]
    max_frames = int(job["trim"] * fps)
    for i, fr in enumerate(reader):
        if i >= max_frames:
            break
        cap = caps[int((i / fps) // CAP_EVERY) % len(caps)]
        writer.append_data(overlay_lower_third(fr, cap))
    reader.close()
    # kids Ken-Burns segment over composed stills
    kcaps = job["kids_captions"]
    imgs = job["kids_imgs"]
    total = int(job["kids_secs"] * fps)
    per = max(total // len(imgs), 1)
    fi = 0
    for name in imgs:
        for fr in kb_landscape(os.path.join(IMGDIR, name), per):
            cap = kcaps[int((fi / fps) // CAP_EVERY) % len(kcaps)]
            writer.append_data(overlay_lower_third(fr, cap))
            fi += 1
    # outro
    outro = card_landscape(job["outro"], [70, 54])
    for _ in range(int(OUTRO_SEC * fps)):
        writer.append_data(outro)
    writer.close()
    return out_path, INTRO_SEC + job["trim"] + job["kids_secs"] + OUTRO_SEC


# ---------------------------------------------------------------------------
# Per-listing hybrid: ONE product has real supplier footage, the rest are
# Ken-Burns stills. For single-SKU kits whose hero component has an alt-seller
# demo clip but the smaller components are stills-only (Beach Dry Set:
# dry-bag dunk-test footage + pouch/card stills).
# ---------------------------------------------------------------------------
HYBRID_JOBS = {
    # dive_light: the TORCH has a real supplier demo clip (diver lighting a reef +
    # swimming with the lit torch underwater, landscape 1280x720 native = LAND size,
    # no pillarbox). Scraped from the torch PDP runParams (video.aliexpress-media,
    # 5000257462016.mp4) WITHOUT a gallery-click - the video URL sits in page source.
    # Two windows of that clip = two motion beats. The STROBE PDP has no video ->
    # Ken-Burns real strobe photo (now subpixel-smooth, no shake). Motion beat may
    # get moderation-stripped ~24h -> falls back to the strobe still + showcase.
    "dive_light": {
        "out": "dive_light_branded.mp4",
        "title": "DIVE LIGHT KIT",
        "clips": [
            {"src": "_dive_torch_supplier.mp4", "start": 3.0, "dur": 6.0,
             "cap": "IP68 100M Dive Torch", "portrait": False},
            {"src": "_dive_torch_supplier.mp4", "start": 11.0, "dur": 7.0,
             "cap": "Bright Beam, Real Waterproof Rating", "portrait": False},
        ],
        "stills": [
            ("_dive_strobe_1.jpg", "Water-Activated Safety Strobe"),
        ],
        "still_secs": 3.4,
        "outro": ["Bright-Dive Guarantee", "Free Tracked Shipping"],
    },
    # swim_buoy: the kit's floating phone pouch IS the Cruise pouch (reused
    # component 1005006863830681) -> reuse its real dunk/seal demo clip for a
    # genuine motion beat. The buoy + whistle have no sourceable clip (buoy PDP
    # 3256807159301515 has no video; browser read-tier blocks the gallery-click
    # that lazy-loads video on alt-seller PDPs) -> Ken-Burns real product photos.
    # Motion clip may get stripped by eBay moderation ~24h; stills survive.
    "swim_buoy": {
        "out": "swim_buoy_branded.mp4",
        "title": "OPEN WATER SWIM BUOY KIT",
        "clips": [
            {"src": "_cruise_pouch_supplier.mp4", "start": 2.5, "dur": 7.0,
             "cap": "Floating Phone Pouch", "portrait": False},
        ],
        "stills": [
            ("_swim_buoy_buoy.jpg", "Hi-Vis Tow Float + Waist Belt"),
            ("_swim_buoy_whistle.jpg", "Emergency Safety Whistle"),
        ],
        "still_secs": 3.4,
        "outro": ["Safe-Swim Guarantee", "Free Tracked Shipping"],
    },
    # kayak_deck_bag: the kit's floating phone pouch IS the Cruise pouch (reused
    # component 1005006863830681) -> reuse its real dunk/seal demo clip for a genuine
    # motion beat. The mesh deck bag has no sourceable clip (own PDP 3256812583154471
    # has no video; read-tier browser blocks the alt-seller gallery-click) -> Ken-Burns
    # real in-use photos (bag on a kayak bow + on a SUP deck). Subpixel-smooth per the
    # 2026-07-27 shake fix. Motion clip may get stripped ~24h; the stills survive.
    "kayak_deck_bag": {
        "out": "kayak_deck_bag_branded.mp4",
        "title": "KAYAK DECK BAG KIT",
        "clips": [
            {"src": "_cruise_pouch_supplier.mp4", "start": 2.5, "dur": 7.0,
             "cap": "Floating Waterproof Phone Pouch", "portrait": False},
        ],
        "stills": [
            ("_kayak_deckbag_1.jpg", "Mesh Deck Bag, Bungee-Mounted"),
            ("_kayak_deckbag_2.jpg", "Fits Any Kayak or SUP Deck"),
        ],
        "still_secs": 3.4,
        "outro": ["Deck-Ready Guarantee", "Free Tracked Shipping"],
    },
    # scuba_gear_bag: the kit's floating phone pouch IS the Cruise pouch (reused
    # component 1005006863830681) -> reuse its real dunk/seal demo clip for a genuine
    # motion beat. The mesh gear duffle has no sourceable clip (PDP 3256810429518521
    # has no video; read-tier browser blocks the gallery-click) -> Ken-Burns real
    # in-use photo (gear-loaded duffle carried at the beach) + the anti-fog bottle.
    # Subpixel-smooth per the 2026-07-27 shake fix. Motion clip may strip ~24h; stills survive.
    "scuba_gear_bag": {
        "out": "scuba_gear_bag_branded.mp4",
        "title": "SCUBA GEAR BAG KIT",
        "clips": [
            {"src": "_cruise_pouch_supplier.mp4", "start": 2.5, "dur": 7.0,
             "cap": "Floating Waterproof Phone Pouch", "portrait": False},
        ],
        "stills": [
            ("_scuba_bag_c.jpg", "Mesh Dive Gear Duffle, Drains + Dries"),
            ("_scuba_antifog.jpg", "Mask Anti-Fog, Clear First Dive"),
        ],
        "still_secs": 3.4,
        "outro": ["Dive-Ready Guarantee", "Free Tracked Shipping"],
    },
    "beach": {
        "src": "_beach_bag_supplier.mp4",   # portrait dunk-test clip (alt seller)
        "out": "beach_branded.mp4",
        "title": "BEACH DRY SET",
        "clip_start": 24.0,                  # seconds into src to begin
        "clip_dur": 7.0,                     # seconds of footage to keep
        "clip_cap": "12L Roll-Top Dry Bag",
        "stills": [
            # clean product crops from the live gallery raw photos (the old
            # _beach_pouch/_beach_card were text-heavy supplier collages).
            ("_beach_pouch_c.jpg", "Floating Phone Pouch"),
            ("_beach_card_c.jpg", "Cash + Card Pouch"),
        ],
        "still_secs": 3.2,
        "outro": ["Stay-Dry Guarantee", "Free Tracked Shipping"],
    },
    # dive_nav uses "clips" (multi-clip path) not stills: all 3 components have
    # real supplier footage (compass own-supplier landscape; slate + coil lanyard
    # alt-seller KEEP DIVING portrait clips). Routed to build_multiclip in main().
    "dive_nav": {
        "out": "dive_nav_branded.mp4",
        "title": "DIVE NAVIGATION KIT",
        "clips": [
            {"src": "_divenav_compass_supplier.mp4", "start": 22.0, "dur": 7.0,
             "cap": "Luminous Wrist Compass", "portrait": False},
            {"src": "_divenav_lanyard_supplier.mp4", "start": 17.0, "dur": 7.0,
             "cap": "Quick-Release Gear Lanyard", "portrait": True, "crop_top": 0.12},
        ],
        # slate clip carried a KEEP DIVING logo printed ON the product (uncroppable
        # without cutting the slate) -> use the clean white-bg product still instead.
        "stills": [("_divenav_slate.jpg", "Underwater Writing Slate")],
        "still_secs": 3.2,
        "outro": ["Clear-View Guarantee", "Free Tracked Shipping"],
    },
    # snorkel_care: clips + stills mix. Antifog + mouthpiece have alt-seller
    # demo clips (both portrait); the strap keeper has no clip anywhere -> still.
    # mouthpiece clip carries cycling burnt-in Chinese promo captions in the
    # bottom band -> crop_bottom 0.2 removes them (our lower-third covers rest).
    "snorkel_care": {
        "out": "care_branded.mp4",
        "title": "SNORKEL CARE KIT",
        "clips": [
            {"src": "_care_antifog_supplier.mp4", "start": 4.0, "dur": 7.0,
             "cap": "Anti-Fog Spray", "portrait": True},
            {"src": "_care_mp2.mp4", "start": 2.0, "dur": 7.0,
             "cap": "Silicone Mouthpiece", "portrait": True, "crop_bottom": 0.20},
        ],
        "stills": [("_care_keeper.jpg", "Snorkel Strap Keeper")],
        "still_secs": 3.2,
        "outro": ["Clear-View Guarantee", "Free Tracked Shipping"],
    },
    # cruise: 2 alt-seller demo clips (floating pouch dunk/seal by pool =
    # landscape; magnetic hooks holding key+umbrella on a white wall = portrait)
    # + 3 Ken-Burns stills for the RFID wallet / lanyard / badge reel (no clips
    # exist for those). Neither clip is our reorder link -> function demo only,
    # same IP/VeRO caveat class as Pro Dive / Beach. Pouch clip has burnt-in
    # Chinese promo captions only in its later swim segment (t>15) -> we window
    # t2.5-9.5 (clean seal+hold). Hooks clip clean throughout its t3.5-9 window.
    "cruise": {
        "out": "cruise_branded.mp4",
        "title": "CRUISE ESSENTIALS KIT",
        "clips": [
            {"src": "_cruise_pouch_supplier.mp4", "start": 2.5, "dur": 7.0,
             "cap": "Floating Waterproof Pouch", "portrait": False},
            {"src": "_cruise_hooks_supplier.mp4", "start": 3.5, "dur": 5.5,
             "cap": "Heavy-Duty Magnetic Hooks", "portrait": True},
        ],
        "stills": [
            ("_cruise_rfid.jpg", "RFID Passport Wallet"),
            ("_cruise_lanyard.jpg", "Cruise Lanyard + Card Holder"),
            ("_cruise_badge.jpg", "Retractable Badge Reel"),
        ],
        "still_secs": 3.0,
        "outro": ["Smooth-Sailing Guarantee", "Free Tracked Shipping"],
    },
}


def build_multiclip(job):
    """Hybrid where each component has real supplier footage. Stitches N clips
    (each with own start/dur/caption/portrait flag) between a brand intro and
    guarantee outro, then optional Ken-Burns stills (job['stills']) for any
    component that has no clip. Output normalized to 30fps + LAND size."""
    out_path = os.path.join(IMGDIR, job["out"])
    fps = 30
    writer = imageio.get_writer(out_path, fps=fps, codec="libx264",
                                quality=8, macro_block_size=8,
                                ffmpeg_params=["-pix_fmt", "yuv420p"])
    intro = card_landscape([BRAND, job["title"]], [64, 88])
    for _ in range(int(INTRO_SEC * fps)):
        writer.append_data(intro)
    total = 0.0
    for clip in job["clips"]:
        reader = imageio.get_reader(os.path.join(IMGDIR, clip["src"]))
        sfps = reader.get_meta_data().get("fps", 30) or 30
        portrait = clip.get("portrait", True)
        crop_b = clip.get("crop_bottom", 0.0)   # drop bottom fraction (burnt-in captions)
        crop_t = clip.get("crop_top", 0.0)      # drop top fraction (supplier logo/watermark)
        nframes = int(clip["dur"] * fps)
        for k in range(nframes):
            t = clip["start"] + k / fps
            fr = reader.get_data(int(round(t * sfps)))
            if crop_t > 0:
                fr = fr[int(fr.shape[0] * crop_t):, :, :]
            if crop_b > 0:
                fr = fr[: int(fr.shape[0] * (1 - crop_b)), :, :]
            frame = pillarbox_portrait(fr) if portrait else fr
            writer.append_data(overlay_lower_third(frame, clip["cap"]))
        reader.close()
        total += clip["dur"]
    still_secs = job.get("still_secs", STILL_HOLD)
    per = int(still_secs * fps)
    for name, cap in job.get("stills", []):
        for fr in kb_landscape(os.path.join(IMGDIR, name), per):
            writer.append_data(overlay_lower_third(fr, cap))
        total += still_secs
    outro = card_landscape(job["outro"], [70, 54])
    for _ in range(int(OUTRO_SEC * fps)):
        writer.append_data(outro)
    writer.close()
    return out_path, INTRO_SEC + total + OUTRO_SEC


def pillarbox_portrait(frame_arr):
    """Fit a portrait frame into LAND_W x LAND_H on dive-blue, no stretch."""
    im = Image.fromarray(frame_arr).convert("RGB")
    w, h = im.size
    nw = int(round(w * (LAND_H / h)))
    im = im.resize((nw, LAND_H), Image.LANCZOS)
    base = Image.new("RGB", (LAND_W, LAND_H), (14, 32, 48))
    base.paste(im, ((LAND_W - nw) // 2, 0))
    return np.asarray(base)


def build_beach_hybrid(job):
    src = os.path.join(IMGDIR, job["src"])
    out_path = os.path.join(IMGDIR, job["out"])
    reader = imageio.get_reader(src)
    fps = int(round(reader.get_meta_data().get("fps", 30)))
    writer = imageio.get_writer(out_path, fps=fps, codec="libx264",
                                quality=8, macro_block_size=8,
                                ffmpeg_params=["-pix_fmt", "yuv420p"])
    # intro
    intro = card_landscape([BRAND, job["title"]], [64, 88])
    for _ in range(int(INTRO_SEC * fps)):
        writer.append_data(intro)
    # hero supplier clip segment (portrait -> pillarbox) w/ lower-third
    start_f = int(job["clip_start"] * fps)
    end_f = start_f + int(job["clip_dur"] * fps)
    portrait = job.get("portrait", True)
    for i, fr in enumerate(reader):
        if i < start_f:
            continue
        if i >= end_f:
            break
        frame = pillarbox_portrait(fr) if portrait else fr
        writer.append_data(overlay_lower_third(frame, job["clip_cap"]))
    reader.close()
    # remaining components: Ken-Burns stills w/ lower-third
    per = int(job["still_secs"] * fps)
    for name, cap in job["stills"]:
        for fr in kb_landscape(os.path.join(IMGDIR, name), per):
            writer.append_data(overlay_lower_third(fr, cap))
    # outro
    outro = card_landscape(job["outro"], [70, 54])
    for _ in range(int(OUTRO_SEC * fps)):
        writer.append_data(outro)
    writer.close()
    dur = (INTRO_SEC + job["clip_dur"]
           + len(job["stills"]) * job["still_secs"] + OUTRO_SEC)
    return out_path, dur


def build_supplier(job):
    src = os.path.join(IMGDIR, job["src"])
    out_path = os.path.join(IMGDIR, job["out"])
    trim = job["trim"]
    captions = job["captions"]
    reader = imageio.get_reader(src)
    meta = reader.get_meta_data()
    fps = int(round(meta.get("fps", 25)))
    writer = imageio.get_writer(out_path, fps=fps, codec="libx264",
                                quality=8, macro_block_size=8,
                                ffmpeg_params=["-pix_fmt", "yuv420p"])
    # intro
    intro = card_landscape([BRAND, job["title"]], [64, 88])
    for _ in range(int(INTRO_SEC * fps)):
        writer.append_data(intro)
    # supplier footage w/ rotating lower-third
    max_frames = int(trim * fps)
    for i, fr in enumerate(reader):
        if i >= max_frames:
            break
        cap = captions[int((i / fps) // CAP_EVERY) % len(captions)]
        writer.append_data(overlay_lower_third(fr, cap))
    reader.close()
    # outro
    outro = card_landscape(job["outro"], [70, 54])
    for _ in range(int(OUTRO_SEC * fps)):
        writer.append_data(outro)
    writer.close()
    return out_path, INTRO_SEC + trim + OUTRO_SEC


# ---------------------------------------------------------------------------
# Tall Reel (1080x1920) for Facebook and Instagram. Owner-approved storyboard
# 2026-09-30, rebuilt the same day on the owner's notes (the mascot must read as
# a wave, steps were too quick, the mascot should SAY the captions, more depth).
# The supplier's how-to clip sits in a drawn brand scene; the store's mascot, a
# the store's sun over three 3D wavy lines with a face between them (original),
# moves to each step's action and says the step in a speech
# bubble that types itself out while its mouth moves; pop / swish / pling and
# soft talk blips are generated in code (no licensed audio). The beats ARE the
# storyboard: duration, a window of the source clip (or the end card), a step
# number, what the mascot says and a sound. Everything said comes from the
# product's record. Run: python compose_video.py reel <job>
# ---------------------------------------------------------------------------
REEL_W, REEL_H, REEL_FPS, SR = 1080, 1920, 30, 44100
WIN_X, WIN_Y, WIN = 90, 290, 900               # the clip's framed window
FLOOR_Y = 1650
MASCOT_T, MASCOT_PAD = 330, 70                  # the mascot's design size, and room for the glow
MASCOT_SCALE = 1.3                              # drawn size on screen (the first test read too small)
REEL_LUFS = -15                                 # loudness: Instagram served the first Reel at -14.9
REEL_JOBS = {
    # The first Reel made for an eBay listing first (owner 2026-10-01): fishing-pliers-colors,
    # from the supplier's clip of the BLUE pliers (a colour the listing sells). The end card's
    # button says what to do on eBay, not "Link in bio".
    # Never used: 0-5.9s (a fish lifted by the pliers: a lip-grip use the record does not
    # claim), every window with the supplier's Chinese caption tags (6-7.9s, 10.25-10.5s, 12.25-23.9s,
    # 25.75-26.75s; checked on a 4-frames-a-second sheet)
    # and the knot tying (17-24s). Line, hooks and lure are props and the end card says so.
    "pliers_blue": {
        "src": "_reel_pliers-blue.mp4", "out": "pliers_blue_reel.mp4",
        "record": "fishing-pliers-colors", "steps": 3, "hero": "pliers_colors_hero.png",
        "beats": [
            {"dur": 2.6, "clip": (8.0, 9.9), "say": "One tool for the fiddly jobs?", "sfx": "pop",
             "at": (250, 1405), "look": (540, 700)},
            {"dur": 2.8, "clip": (10.8, 12.0), "step": 1, "zoom": 1.3, "ya": 1.0, "say": "Snip braid right at the jaw.",
             "sfx": "glide", "at": (830, 1405), "look": (600, 650)},
            {"dur": 2.8, "clip": (24.0, 25.5), "step": 2, "zoom": 1.3, "ya": 1.0, "say": "Trim the tag end clean.",
             "sfx": "glide", "at": (260, 1425), "look": (700, 800)},
            {"dur": 2.8, "clip": (27.0, 28.2), "step": 3, "zoom": 1.3, "ya": 1.0, "say": "Open a split ring with the tip.",
             "sfx": "glide", "at": (830, 1395), "look": (500, 700)},
            {"dur": 2.6, "clip": (8.0, 9.9), "say": "Stainless steel. Fits a pocket!", "sfx": "pling",
             "at": (250, 1410), "look": (540, 750), "hops": 3},
            {"dur": 4.0, "end": ["1 pair of pliers.", "Black or blue."],
             "small": "Line, hooks and lures not included.",
             "say": "Pick black or blue!", "sfx": "pling", "at": (250, 1410),
             "look": (540, 900), "rock": True, "cta": "Pick a colour"},
        ],
    },
    "mop_grey": {
        "src": "_reel_mop-holder.mp4", "out": "mop_grey_reel.mp4",
        "record": "mop-holder-6-colors", "steps": 5, "hero": "mop_colors_hero.png",
        # Clip 12-21s (a water bottle hung and sprayed) is never used: it reads as a
        # load and a waterproof claim, both banned by the product's record.
        # "at" is where the mascot's centre goes; "look" is the point on screen it looks at,
        # read off the clip's contact sheet (where the hand, pad or handle is in each window).
        "beats": [
            {"dur": 2.6, "clip": (22.0, 23.9), "say": "Mops always falling over?", "sfx": "pop",
             "at": (250, 1405), "look": (540, 700)},
            {"dur": 2.6, "clip": (0.8, 2.0), "step": 1, "say": "Wipe the wall clean.", "sfx": "glide",
             "at": (830, 1405), "look": (680, 560)},
            {"dur": 2.6, "clip": (2.0, 3.8), "step": 2, "say": "Peel off the sticky pad.", "sfx": "glide",
             "at": (260, 1425), "look": (560, 900)},
            {"dur": 2.6, "clip": (3.9, 5.0), "step": 3, "say": "Press it on. No bubbles!", "sfx": "glide",
             "at": (830, 1395), "look": (420, 760)},
            {"dur": 2.6, "clip": (5.0, 6.9), "step": 4, "say": "Slide the clip onto the pad.", "sfx": "glide",
             "at": (270, 1405), "look": (600, 740)},
            {"dur": 3.2, "clip": (8.0, 11.8), "step": 5, "say": "Push the handle in. Done!", "sfx": "glide",
             "at": (820, 1405), "look": (560, 700)},
            {"dur": 2.6, "clip": (22.0, 23.9), "say": "No drilling. Mops off the floor!", "sfx": "pling",
             "at": (250, 1410), "look": (540, 800), "hops": 3},
            {"dur": 4.0, "end": ["6 clips.", "White or grey."],
             "small": "Mop and broom not included. Smooth walls only.",
             "say": "Pick white or grey. Link in bio!", "sfx": "pling", "at": (250, 1410),
             "look": (540, 900), "rock": True},
        ],
    },    # The eBay copy of mop_grey (owner 2026-10-01): the same beats, the end card's button and line
    # say what to do on eBay instead of "Link in bio".
    "mop_grey_ebay": {
        "src": "_reel_mop-holder.mp4", "out": "mop_grey_ebay_reel.mp4",
        "record": "mop-holder-6-colors", "steps": 5, "hero": "mop_colors_hero.png",
        # Clip 12-21s (a water bottle hung and sprayed) is never used: it reads as a
        # load and a waterproof claim, both banned by the product's record.
        # "at" is where the mascot's centre goes; "look" is the point on screen it looks at,
        # read off the clip's contact sheet (where the hand, pad or handle is in each window).
        "beats": [
            {"dur": 2.6, "clip": (22.0, 23.9), "say": "Mops always falling over?", "sfx": "pop",
             "at": (250, 1405), "look": (540, 700)},
            {"dur": 2.6, "clip": (0.8, 2.0), "step": 1, "say": "Wipe the wall clean.", "sfx": "glide",
             "at": (830, 1405), "look": (680, 560)},
            {"dur": 2.6, "clip": (2.0, 3.8), "step": 2, "say": "Peel off the sticky pad.", "sfx": "glide",
             "at": (260, 1425), "look": (560, 900)},
            {"dur": 2.6, "clip": (3.9, 5.0), "step": 3, "say": "Press it on. No bubbles!", "sfx": "glide",
             "at": (830, 1395), "look": (420, 760)},
            {"dur": 2.6, "clip": (5.0, 6.9), "step": 4, "say": "Slide the clip onto the pad.", "sfx": "glide",
             "at": (270, 1405), "look": (600, 740)},
            {"dur": 3.2, "clip": (8.0, 11.8), "step": 5, "say": "Push the handle in. Done!", "sfx": "glide",
             "at": (820, 1405), "look": (560, 700)},
            {"dur": 2.6, "clip": (22.0, 23.9), "say": "No drilling. Mops off the floor!", "sfx": "pling",
             "at": (250, 1410), "look": (540, 800), "hops": 3},
            {"dur": 4.0, "end": ["6 clips.", "White or grey."],
             "small": "Mop and broom not included. Smooth walls only.",
             "say": "Pick white or grey!", "sfx": "pling", "at": (250, 1410),
             "look": (540, 900), "rock": True, "cta": "Pick a colour"},
        ],
    },
    "closet_black": {
        "src": "_reel_closet-hanger.mp4", "out": "closet_black_reel.mp4",
        "record": "closet-hanger-5tier-black", "steps": 3,
        # The end card crops the listing's second photo to what ships (the first shows 2 racks).
        "hero": ("closet_hanger_value.png", (27, 379, 827, 1179)),
        # Never used: 1.9-3.4s (the supplier's red X and tick graphics), 6.6-9.4s (a version
        # with orange clips, not what ships), 14.7-17.4s (foam close-ups: the record claims no
        # material) and every shot with more than one rack (the pack is 1 hook and 5 hangers).
        "beats": [
            {"dur": 2.6, "clip": (0.05, 1.82), "say": "Closet rod packed full?", "sfx": "pop",
             "at": (250, 1405), "look": (390, 600)},
            {"dur": 2.6, "clip": (21.5, 22.22), "say": "One hook, five hangers!", "sfx": "glide",
             "at": (830, 1405), "look": (500, 800)},
            {"dur": 3.0, "clip": (23.4, 26.4), "step": 1, "say": "Slide a shirt onto each hanger.",
             "sfx": "glide", "at": (260, 1425), "look": (715, 890)},
            {"dur": 2.6, "clip": (26.4, 28.3), "step": 2, "say": "Fill all five, bottom to top.",
             "sfx": "glide", "at": (830, 1395), "look": (600, 520)},
            {"dur": 2.6, "clip": (29.68, 30.75), "step": 3, "say": "Hang the hook on the rod. Done!",
             "sfx": "glide", "at": (270, 1405), "look": (650, 380)},
            {"dur": 2.6, "clip": (30.8, 32.75), "say": "Five shirts in the space of one!", "sfx": "pling",
             "at": (820, 1405), "look": (540, 750), "hops": 3},
            {"dur": 4.0, "end": ["1 hook, 5 hangers.", "In black."], "small": "Clothes not included.",
             "say": "Free up your closet. Link in bio!", "sfx": "pling", "at": (250, 1410),
             "look": (540, 900), "rock": True},
        ],
    },
}
# The Meta copy of pliers_blue (owner 2026-10-02, "yes make the reels"): the same beats, the end
# card says "Link in bio" instead of an eBay button, as mop_grey does.
REEL_JOBS["pliers_blue_meta"] = dict(REEL_JOBS["pliers_blue"], out="pliers_blue_meta_reel.mp4", beats=[
    *REEL_JOBS["pliers_blue"]["beats"][:-1],
    {k: v for k, v in REEL_JOBS["pliers_blue"]["beats"][-1].items() if k != "cta"}
    | {"say": "Pick black or blue. Link in bio!"}])
# Full-screen Instagram copies (owner 2026-10-02, "Yes to all"): the footage fills the screen with
# the words on it, the mascot only on the end card, and the first second shows the fix done.
# Step 1 uses 0.1-1.15s, where the cloth is on the wall the whole time (0.8-2.0s is mostly bare wall).
# Its opening words are Hooksmith option 3 (owner 2026-10-03, "yes option 3"); mop_grey keeps its own.
REEL_JOBS["mop_grey_full"] = dict(REEL_JOBS["mop_grey"], out="mop_grey_full_reel.mp4", full=True,
                                  beats=[dict(REEL_JOBS["mop_grey"]["beats"][0],
                                              say="You don't need a drill to hang a mop"),
                                         dict(REEL_JOBS["mop_grey"]["beats"][1], clip=(0.1, 1.15)),
                                         *REEL_JOBS["mop_grey"]["beats"][2:]])
# Its opening words are Hooksmith option 1 (owner 2026-10-03, "yes option 1"): the first line names
# the viewer and the second finishes the sentence. closet_black keeps its own words.
REEL_JOBS["closet_black_full"] = dict(REEL_JOBS["closet_black"], out="closet_black_full_reel.mp4", full=True,
                                      beats=[dict(REEL_JOBS["closet_black"]["beats"][0], clip=(30.8, 32.75),
                                                  say="If your closet rod is packed hanger to hanger"),
                                             dict(REEL_JOBS["closet_black"]["beats"][1],
                                                  say="one hook, five hangers, one spot on the rod"),
                                             *REEL_JOBS["closet_black"]["beats"][2:]])


# travel-underwear-bag-yellow (owner 2026-10-05, "Yes 1 and 2"): the eBay copy first, from the
# supplier's clip of the yellow bag. Never used: 0-2.9s (a blue bag beside it, another colour),
# 15.4-18.9s (water drops wiped off: a water resistance claim the record does not make) and
# 21.3s on (black). Checked on a sheet every half second of 3-15.5s and every second of the rest.
REEL_JOBS["bag_yellow"] = {
    "src": "_reel_underwear-bag.mp4", "out": "bag_yellow_reel.mp4",
    "record": "travel-underwear-bag-yellow", "steps": 3, "hero": "underwear_bag_open.png",
    "beats": [
        {"dur": 2.6, "clip": (4.0, 4.9), "say": "Bras and socks all over your case?", "sfx": "pop",
         "at": (250, 1405), "look": (540, 700)},
        {"dur": 2.6, "clip": (5.0, 7.4), "say": "A row of elastic pockets inside.", "sfx": "glide",
         "at": (830, 1405), "look": (520, 760)},
        {"dur": 3.0, "clip": (7.5, 11.4), "step": 1, "say": "Roll socks into the pockets.", "sfx": "glide",
         "at": (260, 1425), "look": (600, 700)},
        {"dur": 2.6, "clip": (11.5, 13.4), "step": 2, "say": "Bras go in the middle.", "sfx": "glide",
         "at": (830, 1395), "look": (540, 800)},
        {"dur": 2.6, "clip": (13.5, 15.2), "step": 3, "say": "Zip it shut. Done!", "sfx": "glide",
         "at": (270, 1405), "look": (600, 600)},
        {"dur": 2.6, "clip": (19.3, 21.0), "say": "All in one bag, into the case!", "sfx": "pling",
         "at": (820, 1405), "look": (540, 750), "hops": 3},
        {"dur": 4.0, "end": ["1 bag.", "Lemon yellow."], "small": "Bras, socks and underwear not included.",
         "say": "One bag for the lot!", "sfx": "pling", "at": (250, 1410),
         "look": (540, 900), "rock": True, "cta": "Buy it now"},
    ],
}
# Its full-screen Instagram copy: the same beats, the end card says "Link in bio".
REEL_JOBS["bag_yellow_full"] = dict(REEL_JOBS["bag_yellow"], out="bag_yellow_full_reel.mp4", full=True, beats=[
    *REEL_JOBS["bag_yellow"]["beats"][:-1],
    {k: v for k, v in REEL_JOBS["bag_yellow"]["beats"][-1].items() if k != "cta"}
    | {"say": "One bag for the lot. Link in bio!"}])


# cap-carrier-case-black (owner 2026-10-07, "Yes 1 and 2"): the eBay copy first, from the
# supplier's clip. Used only 0-9.9s: the black case with air holes held by its handle, then the
# supplier's size drawing. Never used: 10-14.9s (a shoulder strap the record does not back),
# 15-19.9s (the "rice letters" option), 20-24.9s (camouflage), 25-30s (caps that do not ship).
REEL_JOBS["cap_black"] = {
    "src": "_reel_cap-carrier.mp4", "out": "cap_black_reel.mp4",
    "record": "cap-carrier-case-black", "steps": 0, "hero": "cap_carrier_hero.png",
    "beats": [
        {"dur": 2.6, "clip": (0.0, 2.4), "say": "Caps crushed in your suitcase?", "sfx": "pop",
         "at": (250, 1405), "look": (540, 700)},
        {"dur": 2.6, "clip": (2.5, 4.9), "say": "A hard shell, carried by the handle.", "sfx": "glide",
         "at": (830, 1405), "look": (520, 760)},
        {"dur": 3.0, "clip": (5.0, 7.4), "say": "About 13 x 10 x 5 inches.", "sfx": "glide",
         "at": (260, 1425), "look": (600, 700)},
        {"dur": 2.6, "clip": (7.5, 9.9), "say": "Zips shut, air holes on the front.", "sfx": "glide",
         "at": (830, 1395), "look": (540, 800)},
        {"dur": 4.0, "end": ["1 case.", "Black, air holes."], "small": "Caps not included.",
         "say": "Keep your caps in shape!", "sfx": "pling", "at": (250, 1410),
         "look": (540, 900), "rock": True, "cta": "Buy it now"},
    ],
}
# Its full-screen Instagram copy: the same beats, the end card says "Link in bio".
REEL_JOBS["cap_black_full"] = dict(REEL_JOBS["cap_black"], out="cap_black_full_reel.mp4", full=True, beats=[
    *REEL_JOBS["cap_black"]["beats"][:-1],
    {k: v for k, v in REEL_JOBS["cap_black"]["beats"][-1].items() if k != "cta"}
    | {"say": "Keep your caps in shape. Link in bio!"}])


# Second full-screen cuts (owner "Yes all", 2026-10-14: Reels first): the same footage and steps
# under a new opening line, so each post also tests its first two seconds. The bag and the
# closet open on the finished result, as the mop already does.
REEL_JOBS["mop_grey_full2"] = dict(REEL_JOBS["mop_grey_full"], out="mop_grey_full2_reel.mp4", beats=[
    dict(REEL_JOBS["mop_grey_full"]["beats"][0], say="Six mop clips, and you won't need a drill"),
    *REEL_JOBS["mop_grey_full"]["beats"][1:]])
REEL_JOBS["closet_black_full2"] = dict(REEL_JOBS["closet_black_full"], out="closet_black_full2_reel.mp4", beats=[
    dict(REEL_JOBS["closet_black_full"]["beats"][0], say="Five shirts. One spot on the rod."),
    REEL_JOBS["closet_black"]["beats"][1], *REEL_JOBS["closet_black_full"]["beats"][2:]])
REEL_JOBS["bag_yellow_full2"] = dict(REEL_JOBS["bag_yellow_full"], out="bag_yellow_full2_reel.mp4", beats=[
    dict(REEL_JOBS["bag_yellow_full"]["beats"][5], say="Socks and bras, packed in one bag", sfx="pop", hops=0),
    *REEL_JOBS["bag_yellow_full"]["beats"][1:]])
# Third full-screen cuts (2026-10-25): the second cuts reached 109 to 124 accounts each and no Reel
# went out after 2026-10-18, so carousels reaching 0 to 4 filled every slot. The same approved
# footage and steps under a third opening line; the owner watches each before it is scheduled.
# The owner found the slow motion choppy (2026-10-25): earlier cuts stretch most windows to 0.28x
# to 0.75x by blending frames. These play every window at real speed, each beat as long as its
# window, and a window under MIN_BEAT holds its last frame so the words can still be read. The mop
# and closet clips repeat frames themselves, so those two read a smoothed copy (_smooth_src).
MIN_BEAT = 1.4


def _realtime(beats):
    return [b if "clip" not in b else
            dict(b, realtime=True, dur=round(max(b["clip"][1] - b["clip"][0], MIN_BEAT), 2)) for b in beats]


REEL_JOBS["mop_grey_full3"] = dict(REEL_JOBS["mop_grey_full2"], out="mop_grey_full3_reel.mp4", smooth=True, beats=_realtime([
    dict(REEL_JOBS["mop_grey_full2"]["beats"][0], say="Stop tripping over the mop"),
    *REEL_JOBS["mop_grey_full2"]["beats"][1:]]))
REEL_JOBS["closet_black_full3"] = dict(REEL_JOBS["closet_black_full2"], out="closet_black_full3_reel.mp4", smooth=True, beats=_realtime([
    dict(REEL_JOBS["closet_black_full2"]["beats"][0], say="Out of closet space? Watch this."),
    *REEL_JOBS["closet_black_full2"]["beats"][1:]]))
# fishing-pliers-colors joins the posted products (owner "Yes 1 to 4", 2026-10-25): its first
# full-screen cut, the approved pliers_blue windows at real speed, opening on the buyer it is for.
REEL_JOBS["pliers_blue_full"] = dict(REEL_JOBS["pliers_blue_meta"], out="pliers_blue_full_reel.mp4", full=True,
                                     smooth=True, beats=_realtime([
    dict(REEL_JOBS["pliers_blue_meta"]["beats"][0], say="Fishing? One tool for the small jobs."),
    *REEL_JOBS["pliers_blue_meta"]["beats"][1:]]))
REEL_JOBS["bag_yellow_full3"] = dict(REEL_JOBS["bag_yellow_full2"], out="bag_yellow_full3_reel.mp4", beats=_realtime([
    dict(REEL_JOBS["bag_yellow_full2"]["beats"][0], say="Packing for a trip? Start here."),
    *REEL_JOBS["bag_yellow_full2"]["beats"][1:]]))
# Fourth cuts (2026-10-28, owner "Yes 1 to 4" of 2026-10-25: each product at most once in 7 days, in
# fresh words): the same approved windows at real speed under a new opening line. The pliers cut's
# fifth beat no longer says "Stainless steel" (the listing's copy dropped it 2026-10-28: the supplier
# spec says ABS), and "Fits a pocket" goes with it; it recaps the three jobs shown instead.
REEL_JOBS["closet_black_full4"] = dict(REEL_JOBS["closet_black_full3"], out="closet_black_full4_reel.mp4", beats=[
    dict(REEL_JOBS["closet_black_full3"]["beats"][0], say="Five shirts. One spot on the rod."),
    *REEL_JOBS["closet_black_full3"]["beats"][1:]])
REEL_JOBS["bag_yellow_full4"] = dict(REEL_JOBS["bag_yellow_full3"], out="bag_yellow_full4_reel.mp4", beats=[
    dict(REEL_JOBS["bag_yellow_full3"]["beats"][0], say="Socks and bras, all in one bag."),
    *REEL_JOBS["bag_yellow_full3"]["beats"][1:]])
REEL_JOBS["pliers_blue_full2"] = dict(REEL_JOBS["pliers_blue_full"], out="pliers_blue_full2_reel.mp4", beats=[
    dict(REEL_JOBS["pliers_blue_full"]["beats"][0], say="The pliers for small fishing jobs."),
    *REEL_JOBS["pliers_blue_full"]["beats"][1:4],
    dict(REEL_JOBS["pliers_blue_full"]["beats"][4], say="Snip, trim, open rings."),
    REEL_JOBS["pliers_blue_full"]["beats"][5]])
# The first photo Reel (owner "yes photo Reels", 2026-11-02): funny-face-balaclava-grin, the store's
# best seller, which has no supplier clip. Only its two plain photos (1 and 2: the toothless grin, the
# option we buy); photos 3 to 5 are text cards. Words keep to its record: polyester, one size fits
# most adults, no goggles (banned there: wool, fleece, thermal, windproof, waterproof, the moustache
# face). No Halloween wording (T2, docs/feedback-batch.md).
REEL_JOBS["balaclava_grin_photos"] = {
    "src": "_photos_balaclava-grin.mp4", "photos": ("960018509670", (1, 2, 1, 2)),
    "out": "balaclava_grin_photos_reel.mp4", "full": True, "tall": True,
    "record": "funny-face-balaclava-grin", "steps": 0, "hero": "funny_balaclava_hero.png",
    "beats": _realtime([
        {"clip": (0.0, 2.9), "say": "Want a ski mask that gets a laugh?", "sfx": "pop",
         "at": (250, 1405), "look": (540, 700)},
        {"clip": (3.0, 5.9), "say": "A full face toothless grin print.", "sfx": "glide",
         "at": (830, 1405), "look": (540, 800)},
        {"clip": (6.0, 8.9), "say": "Stretchy polyester. Fits most adults.", "sfx": "glide",
         "at": (260, 1425), "look": (540, 800)},
        {"clip": (9.0, 11.9), "say": "Head, face and neck, all covered.", "sfx": "pling",
         "at": (820, 1405), "look": (540, 750), "hops": 3},
        {"dur": 4.0, "end": ["1 balaclava.", "Toothless grin face."],
         "small": "No goggles. One size fits most adults.",
         "say": "Get the grin. Link in bio!", "sfx": "pling", "at": (250, 1410),
         "look": (540, 900), "rock": True},
    ]),
}

# steering-wheel-cover-38cm-grey (owner "Yes 1 to 3", 2026-11-01: a Reel for a product that sold):
# the supplier's 21.1 s clip of the dark grey cover alone, leaning on a wall (product file,
# supplierVideo, watched 2026-10-03). Only the windows with the whole cover in frame are used
# (0 to 2.9 s, 10 to 11.6 s, 19 to 21 s); 4 to 9 s and 12 to 17 s cut its left side off. No step
# badges: the clip shows no fitting. Words keep to the record: dark grey, suede, round wheels 37 to
# 38 cm, measure first, 1 cover (banned there: universal, black, breathable, durable and more).
REEL_JOBS["steering_grey_full"] = {
    "src": "_reel_steering-grey.mp4", "out": "steering_grey_full_reel.mp4", "full": True, "tall": True,
    "record": "steering-wheel-cover-38cm-grey", "steps": 0, "hero": "steering_wheel_cover_hero.png",
    "beats": _realtime([
        {"clip": (0.0, 2.9), "say": "Steering wheel looking tired?", "sfx": "pop",
         "at": (250, 1405), "look": (540, 700)},
        {"clip": (10.0, 11.6), "say": "A soft dark grey suede cover.", "sfx": "glide",
         "at": (830, 1405), "look": (540, 800)},
        {"clip": (19.0, 21.0), "say": "For round wheels, 37 to 38 cm.", "sfx": "glide",
         "at": (260, 1425), "look": (540, 800)},
        {"clip": (1.0, 2.9), "say": "Measure your wheel first!", "sfx": "pling",
         "at": (820, 1405), "look": (540, 750), "hops": 3},
        {"dur": 4.0, "end": ["1 cover.", "Dark grey, 38 cm."],
         "small": "Fits round wheels 37 to 38 cm. Not a steering wheel.",
         "say": "Measure first. Link in bio!", "sfx": "pling", "at": (250, 1410),
         "look": (540, 900), "rock": True},
    ]),
}

# The first voiced cuts (owner "All three", 2026-10-25, docs/marketing/meta.md rule 7i): bag_yellow_full3
# with an AI voice reading one line per beat, as the store and never as a buyer, only what the product
# record shows. Three voices were cut side by side and the owner chose Liam ("I like Liam for this one",
# 2026-10-25); the other two cuts are in git history. The talk blips go, the music ducks under the
# voice. Each line is fetched once (python compose_video.py voice <job>) and kept in reels/voice/, so a
# re-render spends no credits. ElevenLabs' free plan has no commercial licence: posting needs a paid plan.
BAG_VOICE = ["Packing for a trip?", "A row of elastic pockets inside.",
             "Roll your socks and underwear into the pockets.", "Bras go in the middle.", "Then zip it shut.",
             "One bag, into your case.", "One bag, lemon yellow. Clothes not included. Link in bio."]
VOICES = {"liam": "TX3LPaxmHKxFdv7VOQHJ"}
for _n, _id in VOICES.items():
    REEL_JOBS[f"bag_yellow_voice_{_n}"] = dict(REEL_JOBS["bag_yellow_full3"], out=f"bag_yellow_voice_{_n}_reel.mp4",
                                               voice={"id": _id, "lines": BAG_VOICE})
VOICE_MODEL = "eleven_multilingual_v2"   # 1 credit a character; v3 is not used, a beta is outside the licence
VOICE_LEAD = 0.15                        # seconds into its beat each line starts
VOICE_DUCK = 0.35                        # music and effects under the voice


def _voice_file(job, i):
    import hashlib
    v = job["voice"]
    h = hashlib.sha1(f"{v['id']}|{VOICE_MODEL}|{v['lines'][i]}".encode()).hexdigest()[:8]
    return os.path.join(HERE, "reels", "voice", f"{i:02d}_{h}.mp3")


def make_voice(job):
    """Fetch every line not already on file from ElevenLabs. This is the only step that spends
    credits (one per character). Neighbouring lines go as context so the take sounds joined."""
    import requests
    lines, spent = job["voice"]["lines"], 0
    for i, text in enumerate(lines):
        p = _voice_file(job, i)
        if os.path.exists(p):
            continue
        r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{job['voice']['id']}",
                          params={"output_format": "mp3_44100_128"}, timeout=120,
                          headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"]},
                          json={"text": text, "model_id": VOICE_MODEL,
                                "previous_text": " ".join(lines[:i]) or None,
                                "next_text": " ".join(lines[i + 1:]) or None})
        if r.status_code != 200 or not r.headers.get("content-type", "").startswith("audio"):
            sys.exit(f"ElevenLabs line {i}: HTTP {r.status_code} {r.text[:300]}")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "wb").write(r.content)
        spent += len(text)
    return spent


def _tight_pauses(x, keep=0.3):
    """Shorten every pause inside a line to at most `keep` seconds (a Reel line is read fast; some
    voices leave nearly a second between sentences), cutting from the middle of each pause."""
    hop = SR // 50
    loud = np.abs(x[:len(x) // hop * hop]).reshape(-1, hop).max(1) > 0.02 * np.abs(x).max()
    out, i, k = [], 0, int(keep * SR / hop)
    while i < len(loud):
        j = i
        while j < len(loud) and loud[j] == loud[i]:
            j += 1
        seg = x[i * hop:j * hop]
        if not loud[i] and j - i > k:
            seg = np.concatenate([seg[:k * hop // 2], seg[-(k * hop // 2):]])
        out.append(seg)
        i = j
    return np.concatenate(out + [x[len(loud) * hop:]])


def _voice_track(job, n):
    """(voice samples, duck envelope) n samples long: each line, its silent edges trimmed, at its
    beat's start plus VOICE_LEAD, or just after the line before when that one runs long. Also returns
    the notes on lines that start late and the second the voice ends. Stops when a line is missing."""
    import subprocess
    import imageio_ffmpeg
    vo, mask, t, late, free = np.zeros(n), np.zeros(n), 0.0, [], 0.0
    starts = []
    for b in job["beats"]:
        starts.append(t + VOICE_LEAD)
        t += b["dur"]
    for i, at in enumerate(starts):
        p = _voice_file(job, i)
        if not os.path.exists(p):
            sys.exit(f"line {i} has no voice on file: run python compose_video.py voice <job> first")
        raw = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-loglevel", "error", "-i", p, "-f", "f32le",
                              "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.float32).astype(float)
        on = np.where(np.abs(x) > 0.02 * np.abs(x).max())[0]
        x = x[max(on[0] - SR // 50, 0):on[-1] + SR // 10]
        x = _tight_pauses(x)
        x *= 0.7 / (np.abs(x).max() + 1e-9)
        at = max(at, free)
        a0 = int(at * SR)
        free = at + len(x) / SR + 0.12
        if at > starts[i] + 0.3:
            late.append(f"line {i} starts {at - starts[i]:.2f}s after its beat")
        x = x[:n - a0]
        vo[a0:a0 + len(x)] += x
        mask[a0:a0 + len(x)] = 1
    w = np.hanning(int(SR * 0.3))
    mask = np.clip(np.convolve(mask, w / w.sum(), "same"), 0, 1)
    return vo, 1 - (1 - VOICE_DUCK) * mask, late, free


def _fit_voice(job):
    """The job with its end card held long enough for the voice to finish 0.4s before the end."""
    total = sum(b["dur"] for b in job["beats"])
    need = _voice_track(job, int(SR * (total + 10)))[3] + 0.4 - total
    if need <= 0:
        return job
    return dict(job, beats=[*job["beats"][:-1], dict(job["beats"][-1], dur=round(job["beats"][-1]["dur"] + need, 2))])


def _ease_back(t):
    """0..1 with a small overshoot: the springy settle used for every pop-in."""
    t = min(max(t, 0.0), 1.0)
    return 1 + 2.70158 * (t - 1) ** 3 + 1.70158 * (t - 1) ** 2


def _sfx(kind, pitch=1.0):
    """A short sound as float samples: pop, glide, pling, or blip (the mascot talking)."""
    if kind == "pop":
        t = np.arange(int(SR * 0.09)) / SR
        return 0.55 * np.sin(2 * np.pi * np.cumsum(900 - 6000 * t) / SR) * np.exp(-t * 40)
    if kind == "glide":
        # a soft rising "wooo" with a gentle wobble, then two little bubbles: the mascot
        # gliding in like a wave (owner: the old noise swish sounded like scrubbing)
        t = np.arange(int(SR * 0.55)) / SR
        f = 330 + 260 * (t / t[-1]) ** 0.7 + 22 * np.sin(2 * np.pi * 7 * t)
        env = np.sin(np.pi * t / t[-1]) ** 1.5
        tone = 0.22 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env
        for at, fb in ((0.36, 900), (0.45, 1200)):
            b = np.arange(int(SR * 0.06)) / SR
            i = int(at * SR)
            tone[i:i + len(b)] += 0.08 * np.sin(2 * np.pi * np.cumsum(fb + 3000 * b) / SR) * np.exp(-b * 50)
        return tone
    if kind == "blip":
        t = np.arange(int(SR * 0.035)) / SR
        return 0.07 * np.sin(2 * np.pi * 1450 * pitch * t) * np.sin(np.pi * t / t[-1])
    t = np.arange(int(SR * 0.8)) / SR
    return 0.3 * (np.sin(2 * np.pi * 1318 * pitch * t) + 0.3 * np.sin(2 * np.pi * 2637 * pitch * t)) * np.exp(-t * 5)


def _music(seconds):
    """Soft, happy background music, composed here (no licensed audio): C G Am F at 100 bpm,
    a marimba-like arpeggio, a warm pad and a light bass, faded in and out. Kept quiet so the
    talk blips and effects stay on top."""
    n = int(SR * seconds)
    out = np.zeros(n + SR)
    beat = 60 / 100
    chords = [(60, 64, 67), (55, 59, 62), (57, 60, 64), (53, 57, 60)]        # C G Am F
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)

    def add(sig, at):
        i = int(at * SR)
        if i >= len(out):
            return
        j = min(len(out), i + len(sig))
        out[i:j] += sig[:j - i]

    def mallet(m, amp, dur=0.9):
        t = np.arange(int(SR * dur)) / SR
        f = hz(m)
        return amp * (np.sin(2 * np.pi * f * t) * np.exp(-t * 5)
                      + 0.2 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 22))

    bar, t0 = 0, 0.0
    while t0 < seconds:
        ch = chords[bar % 4]
        tt = np.arange(int(SR * beat * 4)) / SR                                # pad: the whole bar
        env = np.minimum(1, tt / 0.6) * np.minimum(1, (tt[-1] - tt) / 0.5 + 0.2)
        pad = sum(np.sin(2 * np.pi * hz(m - 12) * d * tt) for m in ch for d in (0.997, 1.003))
        add(0.018 * pad * env, t0)
        add(mallet(ch[0] - 24, 0.12, 1.4), t0)                                # bass on 1 and 3
        add(mallet(ch[0] - 24, 0.08, 1.2), t0 + 2 * beat)
        pattern = [ch[0], ch[1], ch[2], ch[1] + 12, ch[2], ch[1], ch[0] + 12, ch[2]]
        for i, m in enumerate(pattern):                                         # eighth-note arpeggio
            add(mallet(m, 0.06 if i % 2 else 0.08), t0 + i * beat / 2)
        bar += 1
        t0 += 4 * beat
    out = out[:n]
    out *= 0.16 / (np.abs(out).max() + 1e-9)
    fade = np.ones(n)
    fi_, fo = int(SR * 0.8), int(SR * 1.6)
    fade[:fi_] = np.linspace(0, 1, fi_)
    fade[-fo:] = np.linspace(1, 0, fo)
    return out * fade


def _bez(p0, p1, p2, p3, n=24):
    t = np.linspace(0, 1, n)[:, None]
    P = [np.array(q, float) for q in (p0, p1, p2, p3)]
    return list(map(tuple, (1 - t) ** 3 * P[0] + 3 * (1 - t) ** 2 * t * P[1] + 3 * (1 - t) * t ** 2 * P[2] + t ** 3 * P[3]))


_LIGHT = np.array([-0.45, -0.65, 0.62]) / np.linalg.norm([-0.45, -0.65, 0.62])
_HALF = (_LIGHT + [0, 0, 1.0]) / np.linalg.norm(_LIGHT + [0, 0, 1.0])
_MCACHE = {}


def _tube(pts, radius, rgb, n):
    """An RGBA layer (n x n) of a lit 3D tube along pts: each pixel's distance to the line
    gives a surface normal, shaded with a top-left light, a soft floor of ambient light and a
    specular shine."""
    P = np.array(pts, float)
    x0, y0 = np.floor(P.min(0) - radius - 2).astype(int).clip(0)
    x1, y1 = np.ceil(P.max(0) + radius + 2).astype(int).clip(max=n)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(float)
    Q = np.stack([xx.ravel(), yy.ravel()], 1)
    A, D = P[:-1], P[1:] - P[:-1]
    t = np.clip(((Q[:, None, :] - A[None]) * D[None]).sum(2) / (D ** 2).sum(1)[None], 0, 1)
    dv = Q[:, None, :] - (A[None] + t[..., None] * D[None])
    dist = np.hypot(dv[..., 0], dv[..., 1])
    k = dist.argmin(1)
    ar = np.arange(len(Q))
    d = dist[ar, k]
    nrm = np.concatenate([dv[ar, k] / radius, np.sqrt(np.clip(1 - (d / radius) ** 2, 0, 1))[:, None]], 1)
    col = np.array(rgb, float)[None] * (0.38 + 0.72 * np.clip(nrm @ _LIGHT, 0, 1)[:, None]) \
        + 255 * 0.55 * (np.clip(nrm @ _HALF, 0, 1) ** 40)[:, None]
    alpha = np.clip(radius - d + 0.5, 0, 1) * 255
    out = np.zeros((n, n, 4), np.uint8)
    out[y0:y1, x0:x1] = np.concatenate([np.clip(col, 0, 255), alpha[:, None]], 1) \
        .reshape(y1 - y0, x1 - x0, 4).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def _mascot_frame(fi, face, look=(0.0, 0.0)):
    """The store's mascot (owner's design, 2026-09-30): the sun from the store's profile picture
    on top, then three stacked wavy lines drawn as lit 3D tubes that ripple all the time (each
    a beat behind the one above), with the face between the top two waves riding the ripple.
    Original shapes. face is open, blink or talk; look is a direction for the pupils. Returns
    an RGBA image MASCOT_T + 2 x MASCOT_PAD square; the design sits in the middle."""
    S, T, P = 2, MASCOT_T, MASCOT_PAD
    n = (T + 2 * P) * S
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    cx, cy, r = (165 + P) * S, (52 + P) * S, 30 * S
    q = int(round(6 * np.sin(fi / 8.0)))                  # the glow pulses; 13 cached steps
    if ("glow", q) not in _MCACHE:
        g = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        gr = r * 2.3 * (1 + 0.08 * q / 6)
        ImageDraw.Draw(g).ellipse([cx - gr, cy - gr, cx + gr, cy + gr], fill=B.rgba(B.col("gold", V), 150))
        _MCACHE[("glow", q)] = g.filter(ImageFilter.GaussianBlur(r * 0.9))
    im.alpha_composite(_MCACHE[("glow", q)])
    if "disc" not in _MCACHE:
        dsc = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        dd = ImageDraw.Draw(dsc)
        dd.ellipse([cx - r - 3 * S, cy - r - 3 * S, cx + r + 3 * S, cy + r + 3 * S], fill=(120, 110, 60, 200))
        dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=B.rgba(B.col("sun", V), 255))
        _MCACHE["disc"] = dsc.filter(ImageFilter.GaussianBlur(1.5 * S))
    im.alpha_composite(_MCACHE["disc"])
    lines = ((122, 70, 260, "teal", 12), (250, 40, 290, "sea", 13), (298, 14, 316, "deep", 15))
    wave = lambda j, x: lines[j][0] + lines[j][4] * np.sin(2 * np.pi * x / 118 - fi * 0.16 - j * 0.9)
    for j, (y, xa, xb, role, amp) in enumerate(lines):
        tb = _tube([((x + P) * S, (wave(j, x) + P) * S) for x in np.linspace(xa, xb, 40)],
                   11 * S, B.rgb(B.col(role, V)), n)
        sh = tb.split()[3].filter(ImageFilter.GaussianBlur(6 * S)).point(lambda a: a * 0.35)
        layer = Image.new("RGBA", (n, n), B.col("deep", V))
        layer.putalpha(sh)
        im.alpha_composite(layer, (5 * S, 9 * S))
        im.alpha_composite(tb)
    d = ImageDraw.Draw(im)
    bob = 0.5 * ((wave(0, 165) - 122) + (wave(1, 165) - 250))
    lx, ly = look
    ink, deep = B.col("ink", V), B.col("deep", V)
    Z = lambda v: (v + P) * S
    for ex in (140, 190):
        ey = 170 + bob
        if face == "blink":
            d.arc([Z(ex - 15), Z(ey - 6), Z(ex + 15), Z(ey + 14)], 200, 340, fill=ink, width=5 * S)
            continue
        for rr, shade in ((15, 225), (12, 238), (9, 250)):
            d.ellipse([Z(ex - rr), Z(ey - rr * 1.26), Z(ex + rr), Z(ey + rr * 1.26)], fill=(shade, shade, shade + 3))
        d.ellipse([Z(ex - 15), Z(ey - 19), Z(ex + 15), Z(ey + 19)], outline=deep, width=3 * S)
        px, py = ex + 2 + 5 * lx, ey + 6 * ly
        d.ellipse([Z(px - 7), Z(py - 9), Z(px + 7), Z(py + 9)], fill=ink)
        d.ellipse([Z(px - 4), Z(py - 6), Z(px + 1), Z(py - 1)], fill=(255, 255, 255))
    for chx in (114, 216):
        d.ellipse([Z(chx - 12), Z(190 + bob), Z(chx + 12), Z(202 + bob)], fill=(244, 114, 182, 110))
    my = 205 + bob
    if face == "talk":
        d.ellipse([Z(153), Z(my - 8), Z(177), Z(my + 14)], fill=deep)
        d.ellipse([Z(159), Z(my + 3), Z(171), Z(my + 13)], fill=(244, 114, 182))
    else:
        d.arc([Z(148), Z(my - 12), Z(182), Z(my + 10)], 20, 160, fill=ink, width=5 * S)
    return im.resize((T + 2 * P, T + 2 * P), Image.LANCZOS)


_SHADOW_FLOOR = []


def _soft_shadow(size, radius, blur, alpha):
    """A blurred rounded-rectangle shadow, as an L mask padded by 2 x blur."""
    w, h = size
    m = Image.new("L", (w + 4 * blur, h + 4 * blur), 0)
    ImageDraw.Draw(m).rounded_rectangle([2 * blur, 2 * blur, 2 * blur + w, 2 * blur + h], radius, fill=alpha)
    return m.filter(ImageFilter.GaussianBlur(blur))


def _reel_scene():
    """The static scene: a gradient wall of bevelled tiles, a soft vignette, the band with a
    wavy lower edge, the floor with a lit edge and the wordmark, and the window's shadow and
    frame."""
    rgbc = lambda r: np.array(B.rgb(B.col(r, V)), float)
    y = np.linspace(0, 1, REEL_H)[:, None, None]
    wall = rgbc("sky") * (1 - 0.35 * y) + (rgbc("sky") * 0.75 + rgbc("sky2") * 0.25) * 0.35 * y
    wall = wall * np.ones((1, REEL_W, 1))
    yy, xx = np.mgrid[0:REEL_H, 0:REEL_W]
    vig = 1 - 0.10 * np.clip(np.hypot((xx - REEL_W / 2) / REEL_W, (yy - REEL_H / 2) / REEL_H) * 2.2 - 0.4, 0, 1)
    c = Image.fromarray((wall * vig[..., None]).astype(np.uint8))
    d = ImageDraw.Draw(c)
    grout, bevel = B.col("sun", V), tuple(int(v) for v in rgbc("sky") * 0.86 + rgbc("sea") * 0.14)
    for x in range(-20, REEL_W, 135):
        d.line([(x + 3, 0), (x + 3, FLOOR_Y)], fill=bevel, width=2)
        d.line([(x, 0), (x, FLOOR_Y)], fill=grout, width=4)
    for yv in range(250, FLOOR_Y, 135):
        d.line([(0, yv + 3), (REEL_W, yv + 3)], fill=bevel, width=2)
        d.line([(0, yv), (REEL_W, yv)], fill=grout, width=4)
    band = [(x, 232 + 12 * np.sin(x / 70)) for x in range(0, REEL_W + 10, 10)]
    d.polygon([(0, 0), (REEL_W, 0)] + band[::-1][:1] + band[::-1], fill=B.col("deep", V))
    d.line(band, fill=B.col("teal", V), width=5)
    fy = np.linspace(0, 1, REEL_H - FLOOR_Y)[:, None, None]
    floor = (rgbc("sea") * (1 - fy) + rgbc("deep") * fy) * np.ones((1, REEL_W, 1))
    c.paste(Image.fromarray(floor.astype(np.uint8)), (0, FLOOR_Y))
    d.line([(0, FLOOR_Y + 3), (REEL_W, FLOOR_Y + 3)], fill=B.col("teal", V), width=6)
    d.line([(0, FLOOR_Y), (REEL_W, FLOOR_Y)], fill=B.col("deep", V), width=3)
    B.draw_text(d, REEL_W - 40, REEL_H - 100, "wavebreak8", B.text(42, True), B.col("on_dark", V), 0.02, "right")
    sh = _soft_shadow((WIN + 32, WIN + 32), 48, 22, 110)
    c.paste(Image.new("RGB", sh.size, B.col("deep", V)), (WIN_X - 16 - 44, WIN_Y - 16 - 44 + 22), sh)
    fr = Image.new("L", ((WIN + 32) * 2, (WIN + 32) * 2), 0)
    ImageDraw.Draw(fr).rounded_rectangle([0, 0, (WIN + 32) * 2 - 1, (WIN + 32) * 2 - 1], 96, fill=255)
    fr = fr.resize((WIN + 32, WIN + 32), Image.LANCZOS)
    c.paste(Image.new("RGB", fr.size, B.col("surface", V)), (WIN_X - 16, WIN_Y - 16), fr)
    d.rounded_rectangle([WIN_X - 5, WIN_Y - 5, WIN_X + WIN + 5, WIN_Y + WIN + 5], 36,
                        outline=B.col("sky2", V), width=3)
    return c


def _band_frame(c, beat, steps, k, prev_step):
    """The top band: the step counter and five dots (a dot pops as it fills), or the wordmark."""
    d = ImageDraw.Draw(c)
    st = beat.get("step")
    if not st:
        B.draw_text(d, REEL_W / 2, 62, "wavebreak8", B.display(96), B.col("on_dark", V), 0.01, "center")
        return
    B.draw_text(d, REEL_W / 2, 40, f"STEP {st} OF {steps}", B.display(76), B.col("on_dark", V), 0.03, "center")
    gap, r0 = 74, 20
    x0 = REEL_W / 2 - gap * (steps - 1) / 2
    for i in range(steps):
        r = r0
        if i == st - 1 and st != prev_step:
            r = r0 * _ease_back(k / 9)
        filled = i < st - 1 or (i == st - 1 and r > 1)
        x = x0 + i * gap
        d.ellipse([x - r0, 172 - r0, x + r0, 172 + r0], outline=B.col("sky2", V), width=4)
        if filled:
            d.ellipse([x - r, 172 - r, x + r, 172 + r], fill=B.col("gold", V))


def _bubble_parts(text, at):
    """The speech bubble for one beat, beside the mascot at `at` (its centre), on the side with
    room, its tail pointing at the mouth. Drawn at 2x; the text is laid out once so the
    typewriter never reflows. Returns the pieces _draw_bubble needs, in screen pixels."""
    w, h, M, S = 570, 230, 200, 2
    mouth = (at[0], at[1] + 40 * MASCOT_SCALE)
    right = at[0] < REEL_W / 2
    x0 = at[0] + 205 if right else at[0] - 205 - w
    x0 = int(min(max(x0, 24), REEL_W - 24 - w))
    y0 = int(min(max(at[1] - 170, WIN_Y + WIN + 30), FLOOR_Y + 60 - h))
    tip = (mouth[0] + (75 if right else -75) - x0, mouth[1] - y0)
    ex = 0 if right else w                                   # the edge the tail leaves from
    big = Image.new("RGBA", ((w + 2 * M) * S, (h + 2 * M) * S), (0, 0, 0, 0))
    bd = ImageDraw.Draw(big)
    Zp = lambda pts: [((x + M) * S, (y + M) * S) for x, y in pts]
    ty0, ty1 = min(max(tip[1] - 70, 30), h - 90), min(max(tip[1] - 10, 90), h - 30)
    sgn = 1 if right else -1
    bd.polygon(Zp([(ex + 14 * sgn, ty0), (ex + 14 * sgn, ty1), tip]), fill=B.col("deep", V))
    bd.rounded_rectangle([M * S, M * S, (M + w) * S, (M + h) * S], 56 * S, fill=B.col("deep", V))
    bd.polygon(Zp([(ex + 22 * sgn, ty0 + 7), (ex + 22 * sgn, ty1 - 7),
                   (tip[0] + 14 * sgn, tip[1] - 6)]), fill=B.col("surface", V))
    bd.rounded_rectangle([(M + 6) * S, (M + 6) * S, (M + w - 6) * S, (M + h - 6) * S], 50 * S,
                         fill=B.col("surface", V))
    bubble = big.resize((w + 2 * M, h + 2 * M), Image.LANCZOS)
    shadow = bubble.split()[3].point(lambda a: a * 0.35).filter(ImageFilter.GaussianBlur(14))
    probe = ImageDraw.Draw(Image.new("L", (1, 1)))
    for size in range(60, 36, -2):
        f = B.text(size, bold=True)
        lines, cur = [], ""
        for word in text.split():
            trial = (cur + " " + word).strip()
            if probe.textlength(trial, font=f) <= w - 90:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
        if len(lines) <= 3 and size * 1.25 * len(lines) <= h - 50:
            break
    return {"img": bubble, "shadow": shadow, "font": f, "lines": lines, "M": M, "w": w, "h": h,
            "origin": (x0 - M, y0 - M), "anchor": (tip[0] + M, tip[1] + M)}


def _draw_bubble(c, bp, k, chars):
    """Paste the bubble with a springy pop anchored at its tail, and the first `chars` letters."""
    if k < 0:
        return
    img = bp["img"].copy()
    d = ImageDraw.Draw(img)
    f, lines, M = bp["font"], bp["lines"], bp["M"]
    lh = f.size * 1.25
    ty = M + (bp["h"] - lh * len(lines)) / 2
    left = chars
    for l in lines:
        d.text((M + 45, ty), l[:max(0, left)], font=f, fill=B.col("ink", V))
        left -= len(l) + 1
        ty += lh
    s = max(0.05, _ease_back(k / 9))
    ax, ay = bp["anchor"]
    gx, gy = bp["origin"][0] + ax, bp["origin"][1] + ay
    sh = bp["shadow"]
    if s != 1.0:
        img = img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.LANCZOS)
        sh = sh.resize(img.size, Image.LANCZOS)
    px, py = int(gx - ax * s), int(gy - ay * s)
    c.paste(Image.new("RGB", sh.size, B.col("deep", V)), (px, py + 12), sh)
    c.paste(img, (px, py), img)


def _end_card(beat, price, k, n, hero):
    """The end card inside the window, built up line by line: one of the listing's photos (hero:
    a file, or a file and a square crop box), the facts, the price with a gold underline that
    draws itself, the small print, a pulsing link button."""
    card = Image.new("RGB", (WIN, WIN), B.col("surface", V))
    d = ImageDraw.Draw(card)
    hs = int(330 * _ease_back(k / 10))
    if hs > 4:
        name, box = (hero, None) if isinstance(hero, str) else hero
        img = Image.open(os.path.join(IMGDIR, name)).convert("RGB")
        img = (img.crop(box) if box else img).resize((hs, hs), Image.LANCZOS)
        card.paste(img, ((WIN - hs) // 2, 30 + (330 - hs) // 2))
    y = 386
    for i, l in enumerate(beat["end"]):
        if k >= 8 + 6 * i:
            B.draw_text(d, WIN / 2, y, l, B.display(78), B.col("deep", V), -0.01, "center")
        y += 86
    if k >= 20:
        t = f"${price} on eBay"
        B.draw_text(d, WIN / 2, y, t, B.display(90), B.col("gold", V), -0.01, "center")
        tw = d.textlength(t, font=B.display(90)) * min(1.0, (k - 20) / 10)
        d.rounded_rectangle([WIN / 2 - tw / 2, y + 104, WIN / 2 + tw / 2, y + 112], 4, fill=B.col("gold", V))
    if k >= 28:
        B.draw_text(d, WIN / 2, y + 134, beat["small"], B.text(32), B.col("ink_soft", V), 0, "center")
    if k >= 34:
        pulse = 1 + 0.04 * np.sin((k - 34) / 4.0)
        pw, ph = 330 * pulse, 78 * pulse
        cy = y + 232
        d.rounded_rectangle([WIN / 2 - pw / 2, cy - ph / 2, WIN / 2 + pw / 2, cy + ph / 2], ph / 2,
                            fill=B.col("deep", V))
        B.draw_text(d, WIN / 2, cy - 26, beat.get("cta", "Link in bio"), B.text(44, True), B.col("on_dark", V), 0, "center")
    return card


FULL_SIDE = 1440     # a square clip's size in a full-screen Reel: a 1920-tall crop of a 640-pixel
                     # source is 3 times enlarged and blurry, and cuts more of the product off


def _full_frame(fr, zoom, ya, tall=False):
    """A full-screen Reel frame: the clip as large as it stays sharp, its sides trimmed, and its
    own blurred, darkened copy filling the bands above and below. tall (a job's "tall": True): the
    clip is already 9:16, so the whole frame fills the screen with nothing trimmed (a square crop
    of a tall clip cut the steering wheel cover's sides off, 2026-11-01)."""
    if tall:
        sw, sh = fr.width / zoom, fr.height / zoom
        x0, y0 = (fr.width - sw) / 2, (fr.height - sh) * ya
        return fr.resize((REEL_W, REEL_H), Image.LANCZOS, box=(x0, y0, x0 + sw, y0 + sh))
    s = REEL_H / fr.height
    bg = fr.resize((max(1, int(fr.width * s / 10)), REEL_H // 10), Image.BILINEAR)
    bg = bg.filter(ImageFilter.GaussianBlur(4)).resize((int(fr.width * s), REEL_H), Image.BILINEAR)
    x = (bg.width - REEL_W) // 2
    bg = bg.crop((x, 0, x + REEL_W, REEL_H)).point(lambda v: int(v * 0.55))
    sw = fr.width / zoom
    top = (fr.height - sw) * ya
    im = fr.resize((FULL_SIDE, FULL_SIDE), Image.LANCZOS, box=((fr.width - sw) / 2, top, (fr.width + sw) / 2, top + sw))
    x = (FULL_SIDE - REEL_W) // 2
    bg.paste(im.crop((x, 0, x + REEL_W, FULL_SIDE)), (0, (REEL_H - FULL_SIDE) // 2))
    return bg


def _full_words(c, beat, steps):
    """The beat's words on the footage, whole from its first frame so the hook reads at once, on
    a dark plate inside Instagram's safe area (clear of the top bar, the caption and the side
    buttons); the step count near the top."""
    lay = Image.new("RGBA", c.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    d = ImageDraw.Draw(c)
    deep = B.rgb(B.col("deep", V))
    for size in range(72, 46, -2):
        f = B.text(size, bold=True)
        lines, cur = [], ""
        for word in beat["say"].split():
            trial = (cur + " " + word).strip()
            if d.textlength(trial, font=f) <= 820:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
        if len(lines) <= 2:
            break
    lh = f.size * 1.25
    h = lh * len(lines) + 56
    y0 = 1390 - h / 2
    w = max(d.textlength(l, font=f) for l in lines) + 90
    ld.rounded_rectangle([REEL_W / 2 - w / 2, y0, REEL_W / 2 + w / 2, y0 + h], 40, fill=(*deep, 215))
    if beat.get("step"):
        t = f"STEP {beat['step']} OF {steps}"
        tw = d.textlength(t, font=B.display(60)) + 70
        ld.rounded_rectangle([REEL_W / 2 - tw / 2, 270, REEL_W / 2 + tw / 2, 370], 34, fill=(*deep, 215))
    c.paste(lay, (0, 0), lay)
    if beat.get("step"):
        B.draw_text(d, REEL_W / 2, 280, f"STEP {beat['step']} OF {steps}", B.display(60), B.col("gold", V), 0.03, "center")
    y = y0 + 28
    for l in lines:
        B.draw_text(d, REEL_W / 2, y, l, f, B.col("on_dark", V), 0, "center")
        y += lh


def _photo_src(job):
    """A photo Reel's footage (owner "yes photo Reels", 2026-11-02, goal 7): the listing's OWN eBay
    photos, never AI-made or stock, each held PHOTO_SECS seconds with a slow push in, on a 9:16
    frame whose top and bottom bands are the same photo blurred and darkened. Written once to
    kit images/<src>; the job then reads it like a supplier clip ("tall": True), so its windows
    are photo i at i*PHOTO_SECS to (i+1)*PHOTO_SECS. job["photos"]: (eBay item id, photo numbers)."""
    import re, xml.etree.ElementTree as ET
    import requests
    import active_listings as A
    import list as L
    out = os.path.join(IMGDIR, job["src"])
    if os.path.exists(out):
        return
    item, picks = job["photos"]
    root = ET.fromstring(A.trading("GetItem", L.mint_access_token(),
                                   f"<ItemID>{item}</ItemID><DetailLevel>ReturnAll</DetailLevel>"))
    urls = [re.sub(r"\$_\d+\.\w+(\?.*)?$", "$_57.JPG", u.text)
            for u in root.iter("{urn:ebay:apis:eBLBaseComponents}PictureURL")]
    w = imageio.get_writer(out, fps=REEL_FPS, codec="libx264", quality=9, macro_block_size=8)
    for n in picks:
        im = Image.open(io.BytesIO(requests.get(urls[n - 1], timeout=60).content)).convert("RGB")
        bg = im.resize((REEL_H, REEL_H)).filter(ImageFilter.GaussianBlur(30)).point(lambda v: int(v * 0.55))
        bg = bg.crop(((REEL_H - REEL_W) // 2, 0, (REEL_H + REEL_W) // 2, REEL_H))
        frames = int(PHOTO_SECS * REEL_FPS)
        for k in range(frames):
            z = 1.0 + 0.08 * k / frames
            side = int(REEL_W * z)
            f = bg.copy()
            ph = im.resize((side, side), Image.LANCZOS)
            f.paste(ph, ((REEL_W - side) // 2, (REEL_H - side) // 2))
            w.append_data(np.asarray(f))
    w.close()


PHOTO_SECS = 3.0


def _smooth_src(name):
    """The supplier clip with its repeated frames dropped and the gaps filled by motion-compensated
    in-between frames, at 30 fps on the clip's own timeline, so clip windows keep their seconds.
    The mop and closet clips repeat 1 frame in 4 to 1 in 2 unevenly, which played choppy (owner,
    2026-10-25); the bag clip repeats none and needs none of this."""
    import subprocess
    import imageio_ffmpeg
    out = os.path.join(IMGDIR, os.path.splitext(name)[0] + "_smooth.mp4")
    if not os.path.exists(out):
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-loglevel", "error", "-y", "-i", os.path.join(IMGDIR, name),
                        "-vf", "mpdecimate,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1",
                        "-an", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", out], check=True)
    return out


def build_reel(job):
    """Render the Reel: frames, then every sound at its frame, joined by ffmpeg into one MP4."""
    import json, subprocess, wave
    import imageio_ffmpeg
    if job.get("voice"):
        job = _fit_voice(job)
    rec = json.load(open(os.path.join(HERE, "product data", "products", job["record"] + ".json")))
    prices = {x["price"] for x in rec["variants"]["options"]} if rec.get("variants") else {rec["money"]["price"]}
    if len(prices) != 1:
        sys.exit(f"the end card shows one price; the record has {sorted(prices)}")
    price = prices.pop()
    scene = _reel_scene()
    if not _SHADOW_FLOOR:
        sh = Image.new("L", (460, 60), 0)
        ImageDraw.Draw(sh).ellipse([30, 18, 430, 42], fill=90)
        _SHADOW_FLOOR.append(sh.filter(ImageFilter.GaussianBlur(9)))
    mask = Image.new("L", (WIN * 2, WIN * 2), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, WIN * 2 - 1, WIN * 2 - 1], 64, fill=255)
    mask = mask.resize((WIN, WIN), Image.LANCZOS)
    if job.get("photos"):
        _photo_src(job)
    reader = imageio.get_reader(_smooth_src(job["src"]) if job.get("smooth") else os.path.join(IMGDIR, job["src"]))
    sfps = reader.get_meta_data().get("fps", 25) or 25
    last = reader.count_frames() - 1
    cache = {}

    def src(i):
        i = min(max(i, 0), last)
        if i not in cache:
            if len(cache) > 8:
                cache.clear()
            cache[i] = Image.fromarray(reader.get_data(i)).convert("RGB")
        return cache[i]

    rng = np.random.default_rng(3)
    motes = [(rng.uniform(30, REEL_W - 30), rng.uniform(0, 1), rng.uniform(5, 14), rng.uniform(0.6, 1.4))
             for _ in range(18)]
    silent = os.path.join(IMGDIR, "_" + job["out"])
    # quality 8 is crf 10, near lossless: cheap for flat drawn frames, about 25 MB for 20 seconds of
    # full-screen footage. Full Reels use crf 22 (quality 5.5); Instagram re-encodes every upload.
    writer = imageio.get_writer(silent, fps=REEL_FPS, codec="libx264", quality=5.5 if job.get("full") else 8,
                                macro_block_size=8, ffmpeg_params=["-pix_fmt", "yuv420p"])
    audio = np.zeros(int(SR * (sum(b["dur"] for b in job["beats"]) + 2)))

    def play(kind, frame, pitch=1.0):
        s = _sfx(kind, pitch)
        a0 = int(frame / REEL_FPS * SR)
        audio[a0:a0 + len(s)] += s

    def clip_frame(beat, k, n):
        c0, c1 = beat["clip"]
        if beat.get("realtime"):                        # 1x, nearest frame, then hold the last one
            return src(int(round(min(c0 + k / REEL_FPS, c1) * sfps)))
        t = c0 + (c1 - c0) * k / max(n - 1, 1)
        f = t * sfps
        i0 = int(f)
        a = f - i0
        return Image.blend(src(i0), src(i0 + 1), a) if a > 0.05 else src(i0)

    full, prev_full = job.get("full"), None
    fi, prev_win, prev_step = 0, None, None
    pos = np.array([job["beats"][0]["at"][0], REEL_H + 260.0])   # rises from below the frame
    ARRIVE = 14                                                    # frames to reach a new spot
    for bi, beat in enumerate(job["beats"]):
        n = int(round(beat["dur"] * REEL_FPS))
        bare = full and not beat.get("end")             # full screen: footage and words only
        if bare:                                        # the mascot waits below, for the end card
            pos = np.array([beat["at"][0], REEL_H + 260.0])
        start, target = pos.copy(), np.array(beat["at"], float)
        if bi:
            play(beat["sfx"] if beat["sfx"] != "pling" else "glide", fi)
        play("pop", fi + (0 if bare else ARRIVE), 1.0)
        if beat["sfx"] == "pling":
            play("pling", fi + ARRIVE + 10, 1.0 if bi < len(job["beats"]) - 1 else 1.26)
        bp = _bubble_parts(beat["say"], beat["at"])
        total = len(beat["say"])
        for k in range(n):
            if bare:                                    # fade the footage only, so no old words show
                foot = _full_frame(clip_frame(beat, k, n), beat.get("zoom", 1.0) + 0.06 * k / n, beat.get("ya", 0.5),
                                   job.get("tall", False))
                if prev_full is not None and k < 7:
                    foot = Image.blend(prev_full, foot, k / 7)
                c = foot.copy()
                _full_words(c, beat, job["steps"])
                writer.append_data(np.asarray(c))
                fi += 1
                continue
            c = scene.copy()
            d = ImageDraw.Draw(c)
            for mx, my0, mr, sp in motes:                       # bubbles drifting up the wall
                yv = 260 + ((my0 * (FLOOR_Y - 260)) - fi * sp * 1.6) % (FLOOR_Y - 260)
                xv = mx + 10 * np.sin(fi / 20 + mx)
                d.ellipse([xv - mr, yv - mr, xv + mr, yv + mr], outline=B.col("surface", V), width=3)
            _band_frame(c, beat, job["steps"], k, prev_step)
            if beat.get("end"):
                win = _end_card(beat, price, k, n, job["hero"])
            else:
                fr = clip_frame(beat, k, n)
                z = beat.get("zoom", 1.0) + 0.06 * k / n       # slow push-in
                sw = fr.width / z
                # "ya" anchors the crop vertically: 1.0 keeps the bottom and drops the top strip,
                # where a supplier's caption tags sit (pliers_blue, 2026-10-01).
                top = (fr.height - sw) * beat.get("ya", 0.5)
                box = ((fr.width - sw) / 2, top, (fr.width + sw) / 2, top + sw)
                win = fr.resize((WIN, WIN), Image.LANCZOS, box=box)
            if prev_win is not None and k < 7:                  # crossfade from the last beat
                win = Image.blend(prev_win, win, k / 7)
            c.paste(win, (WIN_X, WIN_Y), mask)
            # the mascot glides to its spot (eased), then floats; hops when it lands
            u = min(1.0, k / ARRIVE)
            e = u * u * (3 - 2 * u)
            prev_pos = pos.copy()
            pos = start + (target - start) * e
            hop = 0.0
            if k >= ARRIVE:
                kk = k - ARRIVE
                hops = beat.get("hops", 1)
                if kk < 10 * hops:
                    hop = 30 * abs(np.sin(np.pi * kk / 10))
            float_y = 8 * np.sin(fi / 11.0)
            vel = (pos - prev_pos)[0]
            lean = float(np.clip(-vel * 0.5, -12, 12))
            if beat.get("rock"):
                lean += 6 * np.sin(fi / 5.0)
            lv = np.array(beat["look"], float) - pos
            look = tuple(lv / (np.linalg.norm(lv) + 1e-6))
            chars = int(max(0, k - ARRIVE - 4) * 1.25)
            typing = k >= ARRIVE + 4 and chars < total
            if typing and not job.get("voice") and chars % 3 == 0 and int(max(0, k - ARRIVE - 5) * 1.25) != chars:
                play("blip", fi, 1.0 + 0.08 * ((chars // 3) % 3))
            face = "talk" if typing and (k // 3) % 2 == 0 else ("blink" if fi % 84 in (0, 1, 2, 3) else "open")
            mb = _mascot_frame(fi, face, look)
            sq = 0.05 * np.sin(np.pi * min(1, hop / 30)) if hop else 0.0
            mb = mb.resize((int(mb.width * MASCOT_SCALE * (1 - sq)), int(mb.height * MASCOT_SCALE * (1 + sq))),
                           Image.LANCZOS)
            if abs(lean) > 0.3:
                mb = mb.rotate(lean, resample=Image.BICUBIC, expand=True)
            cx, cy = pos[0], pos[1] - hop + float_y
            bottom = cy + 166 * MASCOT_SCALE                    # the lowest wave, above the floor
            gap = max(0.0, FLOOR_Y - bottom)
            if gap < 700:
                sh0 = _SHADOW_FLOOR[0]
                sc = max(0.35, 1 - gap / 500)
                shs = sh0.resize((max(2, int(sh0.width * sc)), sh0.height), Image.LANCZOS)
                shs = shs.point(lambda v: v * sc)
                c.paste(Image.new("RGB", shs.size, B.col("deep", V)), (int(cx - shs.width / 2), FLOOR_Y - 30), shs)
            c.paste(mb, (int(cx - mb.width / 2), int(cy - mb.height / 2)), mb)
            _draw_bubble(c, bp, k - ARRIVE, chars)
            if full and prev_full is not None and k < 7:  # from the last footage into the end card
                c = Image.blend(prev_full, c, k / 7)
            writer.append_data(np.asarray(c))
            fi += 1
        if bare:
            prev_full = foot
        else:
            prev_win, prev_full = win, None
        prev_step = beat.get("step")
    writer.close()
    reader.close()
    wav = os.path.join(IMGDIR, "_" + job["out"].replace(".mp4", ".wav"))
    audio = audio[:int(fi / REEL_FPS * SR)]
    audio += _music(len(audio) / SR)[:len(audio)]
    if job.get("voice"):
        vo, duck, late, _ = _voice_track(job, len(audio))
        audio = audio * duck + vo
        for m in late:
            print("VOICE", m)
    pcm = (np.clip(audio, -1, 1) * 32000).astype(np.int16)
    with wave.open(wav, "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(SR), w.writeframes(pcm.tobytes())
    out = os.path.join(IMGDIR, job["out"])
    _mux(silent, wav, out)
    return out, fi / REEL_FPS


def _mux(silent, wav, out):
    """Join the silent video and the sound into the Reel, the sound raised by one fixed gain to
    REEL_LUFS (the mix and its fades stay as they are) with a limiter holding the few loud
    clicks under -1.5 dB. The first mix measured -24.7 LUFS, too quiet on a phone speaker
    (owner, 2026-09-30: "There's no sound")."""
    import json, subprocess
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    meas = subprocess.run([ff, "-hide_banner", "-i", wav, "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                          capture_output=True, text=True, check=True).stderr
    lufs = float(json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])["input_i"])
    subprocess.run([ff, "-y", "-loglevel", "error", "-i", silent, "-i", wav,
                    "-af", f"volume={REEL_LUFS - lufs:.2f}dB,alimiter=limit=0.841:attack=5:release=50:level=disabled",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-shortest",
                    "-movflags", "+faststart", out], check=True)


# ---------------------------------------------------------------------------
# Contact sheet (the animators' "pencil test"): one timestamped frame per
# second of an MP4, tiled on one PNG. Claude checks video only as still
# frames, so this is the check between the render and the owner's watch: read
# the sheet for a caption cut off at an edge, text over text, a supplier
# watermark, a black or frozen stretch, or a beat showing something the
# product's record does not. Fix the job, re-render, re-read, then hand over.
# Run it on a RAW supplier clip too: the timestamps are how a HYBRID_JOBS
# clip's start/dur window gets picked without guessing.
# Source: Jake Van Clief's five-stage video pipeline (YouTube EhWlGingCl0).
# ---------------------------------------------------------------------------
SHEET_EVERY = 1.0        # seconds between sampled frames
SHEET_COLS = 4
SHEET_TILE_W = 400


def contact_sheet(mp4_path, every=SHEET_EVERY):
    reader = imageio.get_reader(mp4_path)
    fps = reader.get_meta_data().get("fps", 30) or 30
    step = max(int(round(every * fps)), 1)
    label_font = load_font(22)
    tiles, i, fr = [], -1, None

    def tile(frame, sec):
        im = Image.fromarray(frame).convert("RGB")
        im = im.resize((SHEET_TILE_W, round(im.height * SHEET_TILE_W / im.width)),
                       Image.LANCZOS)
        out = Image.new("RGB", (im.width, im.height + 30), (14, 32, 48))
        out.paste(im, (0, 0))
        ImageDraw.Draw(out).text((8, im.height + 3), f"{sec:.1f}s",
                                 font=label_font, fill=(255, 255, 255))
        return out

    for i, fr in enumerate(reader):
        if i % step == 0:
            tiles.append(tile(fr, i / fps))
    reader.close()
    if fr is None:
        raise ValueError(f"no frames in {mp4_path}")
    if i % step:                      # the last frame (the outro card) always shows
        tiles.append(tile(fr, i / fps))
    tw, th = tiles[0].size
    rows = -(-len(tiles) // SHEET_COLS)
    sheet = Image.new("RGB", (SHEET_COLS * tw, rows * th), (0, 0, 0))
    for n, t in enumerate(tiles):
        sheet.paste(t, ((n % SHEET_COLS) * tw, (n // SHEET_COLS) * th))
    stem = os.path.splitext(os.path.basename(mp4_path))[0]
    # "_" prefix: kit images/_* is gitignored, so sheets never get committed.
    out = os.path.join(os.path.dirname(os.path.abspath(mp4_path)), f"_sheet_{stem}.png")
    sheet.save(out)
    return out


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "slideshow"
    if mode == "sheet":
        if len(sys.argv) < 3:
            sys.exit("usage: python compose_video.py sheet <file.mp4> [seconds between frames]")
        src = sys.argv[2] if os.path.exists(sys.argv[2]) else os.path.join(IMGDIR, sys.argv[2])
        every = float(sys.argv[3]) if len(sys.argv) > 3 else SHEET_EVERY
        print(f"SHEET {contact_sheet(src, every)}")
        return
    if mode == "voice":
        key = sys.argv[2] if len(sys.argv) > 2 else ""
        if not REEL_JOBS.get(key, {}).get("voice"):
            sys.exit(f"'{key}' is not a voiced reel. voiced: {', '.join(k for k, j in REEL_JOBS.items() if j.get('voice'))}")
        print(f"SPENT {make_voice(REEL_JOBS[key])} ElevenLabs characters on {key}")
        return
    if mode == "reel":
        key = sys.argv[2] if len(sys.argv) > 2 else "mop_grey"
        if key not in REEL_JOBS:
            sys.exit(f"unknown reel '{key}'. known: {', '.join(REEL_JOBS)}")
        out, dur = build_reel(REEL_JOBS[key])
        print(f"WROTE {out}\n  {REEL_W}x{REEL_H}  {dur:.1f}s  {os.path.getsize(out)/1e6:.1f} MB  H.264 + AAC")
        print(f"SHEET {contact_sheet(out, 0.5)}  (read it before the owner watches)")
        return
    if mode == "split":
        out = os.path.join(IMGDIR, "family_branded.mp4")
        out, dur = build_split(out)
        print(f"WROTE {out}")
        print(f"  {LAND_W}x{LAND_H}  ~{dur:.1f}s  "
              f"{os.path.getsize(out)/1e6:.1f} MB  H.264/yuv420p")
    elif mode == "colors":
        key = sys.argv[2] if len(sys.argv) > 2 else "kids"
        if key not in COLOR_JOBS:
            print(f"unknown job '{key}'. known: {', '.join(COLOR_JOBS)}")
            sys.exit(1)
        out, dur = build_colors(COLOR_JOBS[key])
        print(f"WROTE {out}")
        print(f"  {LAND_W}x{LAND_H}  ~{dur:.1f}s  "
              f"{os.path.getsize(out)/1e6:.1f} MB  H.264/yuv420p")
    elif mode == "hybrid":
        key = sys.argv[2] if len(sys.argv) > 2 else "beach"
        if key not in HYBRID_JOBS:
            print(f"unknown job '{key}'. known: {', '.join(HYBRID_JOBS)}")
            sys.exit(1)
        job = HYBRID_JOBS[key]
        out, dur = (build_multiclip(job) if "clips" in job
                    else build_beach_hybrid(job))
        print(f"WROTE {out}")
        print(f"  {LAND_W}x{LAND_H}  ~{dur:.1f}s  "
              f"{os.path.getsize(out)/1e6:.1f} MB  H.264/yuv420p")
    elif mode == "showcase":
        key = sys.argv[2] if len(sys.argv) > 2 else "snorkel_care"
        if key not in SHOWCASE_JOBS:
            print(f"unknown job '{key}'. known: {', '.join(SHOWCASE_JOBS)}")
            sys.exit(1)
        out, dur = build_showcase(SHOWCASE_JOBS[key])
        print(f"WROTE {out}")
        print(f"  {LAND_W}x{LAND_H}  ~{dur:.1f}s  "
              f"{os.path.getsize(out)/1e6:.1f} MB  H.264/yuv420p")
    elif mode == "stills":
        key = sys.argv[2] if len(sys.argv) > 2 else "beach"
        if key not in STILLS_JOBS:
            print(f"unknown job '{key}'. known: {', '.join(STILLS_JOBS)}")
            sys.exit(1)
        out, dur = build_stills(STILLS_JOBS[key])
        print(f"WROTE {out}")
        print(f"  {LAND_W}x{LAND_H}  ~{dur:.1f}s  "
              f"{os.path.getsize(out)/1e6:.1f} MB  H.264/yuv420p")
    elif mode == "supplier":
        key = sys.argv[2] if len(sys.argv) > 2 else "pro_dive"
        if key not in SUPPLIER_JOBS:
            print(f"unknown job '{key}'. known: {', '.join(SUPPLIER_JOBS)}")
            sys.exit(1)
        job = SUPPLIER_JOBS[key]
        out, dur = (build_hybrid(job) if "kids_imgs" in job
                    else build_supplier(job))
        print(f"WROTE {out}")
        print(f"  {LAND_W}x{LAND_H}  ~{dur:.1f}s  "
              f"{os.path.getsize(out)/1e6:.1f} MB  H.264/yuv420p")
    else:
        out = os.path.join(IMGDIR, "pro_dive_video.mp4")
        build(PRO_DIVE, out)
        dur = (len(PRO_DIVE) + 1) * HOLD
        print(f"WROTE {out}")
        print(f"  {SIZE}x{SIZE}  ~{dur:.1f}s  "
              f"{os.path.getsize(out)/1e6:.1f} MB  H.264/yuv420p")
    print(f"SHEET {contact_sheet(out)}  (read it before the owner watches)")


if __name__ == "__main__":
    main()
