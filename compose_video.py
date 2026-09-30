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

import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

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
# Tall Reel (1080x1920) for Facebook and Instagram, owner-approved storyboard
# 2026-09-30: the supplier's how-to clip framed in a drawn brand scene, one
# plain walkthrough caption per step, a small original mascot (a wave with
# eyes), and pop / swish / pling sounds made here in code (no licensed audio).
# The beats ARE the storyboard: each is a duration, a window of the source clip
# (or the end card), a step number, a caption and a sound. Captions come from
# the product's record only. Run: python compose_video.py reel <job>
# ---------------------------------------------------------------------------
REEL_W, REEL_H, REEL_FPS, SR = 1080, 1920, 30, 44100
WIN_X, WIN_Y, WIN = 90, 360, 900          # the clip's framed window
FLOOR_Y = 1600
REEL_JOBS = {
    "mop_grey": {
        "src": "_reel_mop-holder.mp4", "out": "mop_grey_reel.mp4",
        "record": "mop-holder-6-colors", "steps": 5,
        # Clip 12-21s (a water bottle hung and sprayed) is never used: it reads as a
        # load and a waterproof claim, both banned by the product's record.
        "beats": [
            {"dur": 1.5, "clip": (22.0, 23.5), "cap": "Mops always falling over?", "sfx": "pop"},
            {"dur": 1.0, "clip": (1.0, 2.0), "step": 1, "cap": "Wipe the wall clean", "sfx": "swish"},
            {"dur": 1.5, "clip": (2.0, 3.5), "step": 2, "cap": "Peel the sticky pad", "sfx": "swish"},
            {"dur": 1.0, "clip": (4.0, 5.0), "step": 3, "cap": "Press it on. No bubbles.", "sfx": "pop"},
            {"dur": 2.0, "clip": (5.0, 7.0), "step": 4, "cap": "Slide the clip on", "sfx": "pop"},
            {"dur": 4.0, "clip": (8.0, 11.8), "step": 5, "cap": "Push the handle in. Done.", "sfx": "pling"},
            {"dur": 2.0, "clip": (22.0, 23.9), "cap": "No drilling. Off the floor.", "sfx": "pling"},
            {"dur": 3.0, "end": ["6 clips.", "White or grey."],
             "small": "Mop and broom not included. Smooth walls only.", "sfx": "pop"},
        ],
    },
}


def _sfx(kind):
    """A short sound as float samples: pop (falling blip), swish (noise sweep), pling (bell)."""
    if kind == "pop":
        t = np.arange(int(SR * 0.09)) / SR
        f = 900 - 6000 * t
        return 0.6 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 40)
    if kind == "swish":
        n = int(SR * 0.28)
        noise = np.convolve(np.random.default_rng(8).standard_normal(n), np.ones(12) / 12, "same")
        return 0.5 * noise * np.sin(np.pi * np.arange(n) / n) ** 2
    t = np.arange(int(SR * 0.7)) / SR
    return 0.35 * (np.sin(2 * np.pi * 1318 * t) + 0.3 * np.sin(2 * np.pi * 2637 * t)) * np.exp(-t * 6)


def _mascot(frame_i, arm, blink):
    """The store's mascot: a small wave with a curling crest, foam and eyes. Original shapes
    only. arm is 'point' (towards the clip above) or 'wave' (waving at the end)."""
    teal, deep, ink = B.rgb(B.col("teal", V)), B.rgb(B.col("deep", V)), B.rgb(B.col("ink", V))
    im = Image.new("RGBA", (340, 340), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Crest: a spiral from the body's top-left, curling forward over the head to a tip.
    th = np.linspace(np.pi * 0.95, np.pi * 2.35, 40)
    outer = [(150 + 105 * np.cos(t) * (1 - 0.18 * (t - th[0])), 150 - 95 * np.sin(t) * (1 - 0.18 * (t - th[0])))
             for t in th]
    inner = [(150 + 55 * np.cos(t) * (1 - 0.25 * (t - th[0])), 165 - 45 * np.sin(t) * (1 - 0.25 * (t - th[0])))
             for t in th[::-1]]
    d.polygon(outer + inner, fill=teal, outline=deep, width=6)
    d.ellipse([40, 130, 300, 320], fill=teal, outline=deep, width=6)         # body
    for x in range(70, 280, 34):                                             # foam along the top
        y = 150 + 0.004 * (x - 170) ** 2
        d.ellipse([x - 17, y - 17, x + 17, y + 17], fill=(255, 255, 255), outline=deep, width=3)
    ang = 1.0 if arm == "point" else 0.6 + 0.7 * np.sin(frame_i / 3.0)
    sx, sy = 285, 235
    ex, ey = sx + 55 * np.cos(ang), sy - 55 * np.sin(ang)
    d.line([(sx, sy), (ex, ey)], fill=deep, width=30)
    d.line([(sx, sy), (ex, ey)], fill=teal, width=20)
    d.ellipse([ex - 16, ey - 16, ex + 16, ey + 16], fill=teal, outline=deep, width=5)  # hand
    for eye in (135, 205):                                                    # eyes
        if blink:
            d.line([(eye - 20, 222), (eye + 20, 222)], fill=ink, width=6)
        else:
            d.ellipse([eye - 22, 196, eye + 22, 250], fill=(255, 255, 255), outline=deep, width=4)
            d.ellipse([eye - 2, 204, eye + 18, 228], fill=ink)
    d.arc([140, 240, 210, 292], 20, 160, fill=ink, width=6)                   # smile
    return im


def _fit_lines(d, text, max_w, start, max_h, floor=48):
    """Split a caption into at most 2 lines at the largest display size that fits the band
    in width AND height (the first render let a second line hang below the band)."""
    words = text.split()
    for size in range(start, floor - 1, -4):
        f = B.display(size)
        # one line first, then two-line splits from the most even to the least
        cuts = [len(words)] + sorted(range(1, len(words)), key=lambda c: abs(
            d.textlength(" ".join(words[:c]), font=f) - d.textlength(" ".join(words[c:]), font=f)))
        for cut in cuts:
            lines = [" ".join(words[:cut])] + ([" ".join(words[cut:])] if cut < len(words) else [])
            if all(d.textlength(l, font=f) <= max_w for l in lines) and size * 1.05 * len(lines) <= max_h:
                return f, lines
    return B.display(floor), [text]


def _reel_scene(job, price):
    """The static scene: the brand band, a tiled wall, the floor and the wordmark."""
    c = Image.new("RGB", (REEL_W, REEL_H), B.col("sky", V))
    d = ImageDraw.Draw(c)
    for x in range(0, REEL_W, 120):
        d.line([(x, 300), (x, FLOOR_Y)], fill=B.col("sun", V), width=4)
    for y in range(300, FLOOR_Y, 120):
        d.line([(0, y), (REEL_W, y)], fill=B.col("sun", V), width=4)
    d.rectangle([0, 0, REEL_W, 300], fill=B.col("deep", V))
    d.rectangle([0, FLOOR_Y, REEL_W, REEL_H], fill=B.col("sea", V))
    d.line([(0, FLOOR_Y), (REEL_W, FLOOR_Y)], fill=B.col("deep", V), width=8)
    d.text((REEL_W - 40 - d.textlength("wavebreak8", font=B.text(44, True)), REEL_H - 110),
           "wavebreak8", font=B.text(44, True), fill=B.col("on_dark", V))
    shadow = Image.new("RGBA", (WIN + 28, WIN + 28), (0, 0, 0, 70))
    c.paste(shadow, (WIN_X - 4, WIN_Y + 14), shadow)
    d.rounded_rectangle([WIN_X - 14, WIN_Y - 14, WIN_X + WIN + 14, WIN_Y + WIN + 14], 36,
                        fill=B.col("surface", V))
    return c


def _band(beat, steps):
    """The caption band for one beat: the step counter, then the caption."""
    im = Image.new("RGBA", (REEL_W, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    top = 40
    if beat.get("step"):
        B.draw_text(d, REEL_W / 2, top, f"STEP {beat['step']} OF {steps}", B.text(40, True),
                    B.col("gold", V), 0.08, "center")
        top = 100
    f, lines = _fit_lines(d, beat.get("cap", ""), REEL_W - 100, 96 if top == 100 else 110, 300 - top - 40)
    lh = f.size * 1.05
    y = top + (300 - top - 20 - lh * len(lines)) / 2
    for l in lines:
        B.draw_text(d, REEL_W / 2, y, l, f, B.col("on_dark", V), -0.01, "center")
        y += lh
    return im


def _end_card(beat, price):
    """The end card inside the window: both colours, the facts, the price, the link."""
    card = Image.new("RGB", (WIN, WIN), B.col("surface", V))
    d = ImageDraw.Draw(card)
    hero = Image.open(os.path.join(IMGDIR, "mop_colors_hero.png")).convert("RGB").resize((340, 340), Image.LANCZOS)
    card.paste(hero, ((WIN - 340) // 2, 26))
    y = 390
    for l in beat["end"]:
        B.draw_text(d, WIN / 2, y, l, B.display(80), B.col("deep", V), -0.01, "center")
        y += 88
    B.draw_text(d, WIN / 2, y + 4, f"${price} on eBay", B.display(88), B.col("gold", V), -0.01, "center")
    B.draw_text(d, WIN / 2, y + 130, beat["small"], B.text(34), B.col("ink_soft", V), 0, "center")
    d.rounded_rectangle([WIN / 2 - 150, y + 196, WIN / 2 + 150, y + 266], 35, fill=B.col("deep", V))
    B.draw_text(d, WIN / 2, y + 208, "Link in bio", B.text(40, True), B.col("on_dark", V), 0, "center")
    return card


def build_reel(job):
    """Render the Reel: frames, then the sounds on each beat, joined by ffmpeg into one MP4."""
    import json, subprocess, wave
    import imageio_ffmpeg
    rec = json.load(open(os.path.join(HERE, "product data", "products", job["record"] + ".json")))
    prices = {x["price"] for x in rec["variants"]["options"]} if rec.get("variants") else {rec["money"]["price"]}
    if len(prices) != 1:
        sys.exit(f"the end card shows one price; the record has {sorted(prices)}")
    price = prices.pop()
    scene = _reel_scene(job, price)
    mask = Image.new("L", (WIN, WIN), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, WIN, WIN], 26, fill=255)
    reader = imageio.get_reader(os.path.join(IMGDIR, job["src"]))
    sfps = reader.get_meta_data().get("fps", 25) or 25
    last = reader.count_frames() - 1
    silent = os.path.join(IMGDIR, "_" + job["out"])
    writer = imageio.get_writer(silent, fps=REEL_FPS, codec="libx264", quality=8,
                                macro_block_size=8, ffmpeg_params=["-pix_fmt", "yuv420p"])
    audio = np.zeros(int(SR * (sum(b["dur"] for b in job["beats"]) + 1)))
    fi = 0
    for beat in job["beats"]:
        n = int(round(beat["dur"] * REEL_FPS))
        s = _sfx(beat["sfx"])
        a0 = int(fi / REEL_FPS * SR)
        audio[a0:a0 + len(s)] += s
        band = _band(beat, job["steps"])
        end = _end_card(beat, price) if beat.get("end") else None
        for k in range(n):
            c = scene.copy()
            if end is None:
                c0, c1 = beat["clip"]
                t = c0 + (c1 - c0) * k / max(n - 1, 1)
                fr = Image.fromarray(reader.get_data(min(int(t * sfps), last))).convert("RGB")
                c.paste(fr.resize((WIN, WIN), Image.LANCZOS), (WIN_X, WIN_Y), mask)
            else:
                c.paste(end, (WIN_X, WIN_Y), mask)
            pop = 1.0 + 0.12 * max(0, 1 - k / 5)                   # the caption pops in
            b = band if pop == 1.0 else band.resize((int(REEL_W * pop), int(300 * pop)), Image.LANCZOS)
            c.paste(b, ((REEL_W - b.width) // 2, (300 - b.height) // 2), b)
            grow = min(1.0, fi / 8) if fi < 8 else 1.0             # the mascot pops in once
            hop = 18 * max(0, 1 - k / 6) * np.sin(np.pi * min(k, 6) / 6)
            m = _mascot(fi, "wave" if end is not None else "point", fi % 75 in (0, 1, 2))
            if grow < 1.0:
                m = m.resize((max(1, int(340 * grow)), max(1, int(340 * grow))), Image.LANCZOS)
            bob = 6 * np.sin(fi / 7.0)
            c.paste(m, (int(70 + (340 - m.width) / 2), int(FLOOR_Y + 30 - m.height - hop + bob)), m)
            if beat.get("step"):                                    # progress dots
                dd = ImageDraw.Draw(c)
                for i in range(job["steps"]):
                    x = 560 + i * 80
                    fill = B.col("gold", V) if i < beat["step"] else B.col("surface", V)
                    dd.ellipse([x, 1400, x + 44, 1444], fill=fill, outline=B.col("deep", V), width=5)
            writer.append_data(np.asarray(c))
            fi += 1
    writer.close()
    reader.close()
    wav = os.path.join(IMGDIR, "_" + job["out"].replace(".mp4", ".wav"))
    pcm = (np.clip(audio[:int(fi / REEL_FPS * SR)], -1, 1) * 32000).astype(np.int16)
    with wave.open(wav, "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(SR), w.writeframes(pcm.tobytes())
    out = os.path.join(IMGDIR, job["out"])
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-i", silent, "-i", wav,
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-shortest",
                    "-movflags", "+faststart", out], check=True)
    return out, fi / REEL_FPS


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
