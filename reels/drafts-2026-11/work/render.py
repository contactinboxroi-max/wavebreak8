"""Two DRAFT videos from real buyer photos (owner, 2026-11-02: "Both, one of each"). Nothing posts.

    python reels/drafts-2026-11/work/render.py brand     # -> reels/drafts-2026-11/brand.mp4
    python reels/drafts-2026-11/work/render.py gap       # -> reels/drafts-2026-11/gap.mp4
    python reels/drafts-2026-11/work/render.py stills    # a contact sheet of each, for review

Same method and drawing helpers as the gift page video (reels/brag-output/work/render.py).
Every photo is either our own eBay listing photo (work/ours) or a buyer's review photo of the
same item at our supplier (work/buyer, sorted by footage.py then checked by eye). work/sources.json
maps each file to where it came from. Prices, return terms and shipping read live 2026-11-02.
"""
import importlib.util
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
spec = importlib.util.spec_from_file_location("brag", ROOT / "reels" / "brag-output" / "work" / "render.py")
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)

W, H, FPS, BEAT = g.W, g.H, g.FPS, g.BEAT
DEEP, SEA, SKY, SUN, GOLD, INK, SOFT, RED, WHITE = g.DEEP, g.SEA, g.SKY, g.SUN, g.GOLD, g.INK, g.SOFT, g.RED, g.WHITE
BLACK, BOLD, SEMI = g.BLACK, g.BOLD, g.SEMI
font, text, pill, card, photo, prog, gradient, scrim = g.font, g.text, g.pill, g.card, g.photo, g.prog, g.gradient, g.scrim
BUY, OURS = HERE / "buyer", HERE / "ours"
LABEL = "A buyer of this same item at our supplier"


def bleed(c, f, lt, length, focus=(0.5, 0.5), zoom=0.06):
    c.paste(photo(f, (W, H), zoom=1.0 + zoom * lt / length, focus=focus))


def label(c, lt, y=1835, at=0.5):
    pill(c, LABEL, font(SEMI, 32), WHITE, DEEP, W / 2, y, prog(lt, at), padx=24, pady=10)


def title(c, lt, name, price, y=150, dark=True):
    a = prog(lt, 0.05)
    text(c, name, font(BLACK, 80), DEEP if dark else WHITE, W / 2, y, a, rise=int(24 * (1 - a)))
    pill(c, price, font(BOLD, 56), WHITE, RED, W / 2, y + 112, prog(lt, 0.3), padx=34, pady=10)


def pair(c, lt, ours, buyer, name, price):
    """Our listing photo, then the buyer's photo of the same item slides in beside it."""
    c.paste(gradient(SUN, SKY))
    title(c, lt, name, price)
    card(c, photo(OURS / ours, (600, 600), zoom=1.02 + 0.03 * lt / 3), (70, 420), alpha=prog(lt, 0.15))
    pill(c, "Our photo", font(SEMI, 40), DEEP, WHITE, 370, 1050, prog(lt, 0.45), padx=26, pady=12)
    p = prog(lt, 1.0, 0.45)
    if p > 0:
        card(c, photo(BUY / buyer, (560, 700)), (460 + int(260 * (1 - p)), 960), alpha=p, r=30, angle=-4)
        pill(c, "A buyer's photo", font(SEMI, 40), WHITE, DEEP, 740, 1700, prog(lt, 1.3), padx=26, pady=12)
        text(c, "same item, at our supplier", font(SEMI, 32), SOFT, 740, 1790, prog(lt, 1.45))


def duo(c, lt, a, b, name, price):
    """Two buyer photos of one product, one per half beat."""
    c.paste(gradient(SKY, SUN))
    title(c, lt, name, price)
    for i, (f, x, ang) in enumerate([(a, 60, -3), (b, 540, 3)]):
        p = prog(lt, 0.2 + i * BEAT, 0.35)
        if p > 0:
            card(c, photo(BUY / f, (480, 820)), (x, 480 + int(60 * (1 - p))), alpha=p, r=30, angle=ang)
    label(c, lt, 1460, 0.9)


# ---------------- BRAND: what wavebreak8 is, told with buyers' photos ----------------

def b_hook(c, lt, t):
    bleed(c, BUY / "gap-19.jpg", lt, 2.5, focus=(0.5, 0.45))
    scrim(c, 0.4, 230)
    a1, a2 = prog(lt, 0.1), prog(lt, 0.9)
    text(c, "These aren't our photos.", font(BLACK, 84), WHITE, W / 2, 1360, a1, rise=int(40 * (1 - a1)))
    text(c, "Our buyers took them.", font(BLACK, 84), (253, 230, 138), W / 2, 1480, a2, rise=int(40 * (1 - a2)))
    label(c, lt, 1700, 1.4)


def b_gap(c, lt, t):
    pair(c, lt, "gap.jpg", "gap-14.jpg", "Car seat gap filler", "$12.99")


def b_mirror(c, lt, t):
    duo(c, lt, "mirror-25.jpg", "mirror-18.jpg", "Bike mirror, 2 pack", "$13.99")


def b_bowl(c, lt, t):
    duo(c, lt, "catbowl-31.jpg", "catbowl-35.jpg", "Raised cat bowl", "$13.80")


def b_closet(c, lt, t):
    duo(c, lt, "closet-1.jpg", "closet-11.jpg", "5 tier closet hanger", "$18.75")


def b_more(c, lt, t):
    c.paste(gradient(SUN, SKY))
    a = prog(lt, 0.05)
    text(c, "Real homes. Real cars.", font(BLACK, 78), DEEP, W / 2, 150, a, rise=int(24 * (1 - a)))
    tiles = [("cap-0.jpg", 70, 380, -4), ("angel-1.jpg", 560, 380, 3), ("gap-39.jpg", 70, 1000, 3), ("mirror-11.jpg", 560, 1000, -3)]
    for i, (f, x, y, ang) in enumerate(tiles):
        p = prog(lt, 0.15 + i * BEAT / 2, 0.3)
        if p > 0:
            card(c, photo(BUY / f, (450, 560)), (x, y + int(40 * (1 - p))), alpha=p, r=28, angle=ang)
    label(c, lt, 1700, 1.5)


def b_honest(c, lt, t):
    c.paste(gradient(DEEP, (10, 42, 40)))
    a = prog(lt, 0.05)
    text(c, "We also say", font(BLACK, 92), WHITE, W / 2, 360, a, rise=int(24 * (1 - a)))
    text(c, "what it isn't.", font(BLACK, 92), (253, 230, 138), W / 2, 480, a, rise=int(24 * (1 - a)))
    lines = ["Gap filler: not a phone holder.", "Cap case: caps not included.", "Sizes: the supplier's. We say so."]
    for i, s in enumerate(lines):
        p = prog(lt, 0.6 + i * 0.55)
        text(c, s, font(BOLD, 56), WHITE, W / 2, 760 + i * 150, p, rise=int(24 * (1 - p)))


def b_promise(c, lt, t):
    c.paste(gradient(DEEP, (10, 42, 40)))
    items = ["Free US shipping", "30 day returns", "We pay the return label", "eBay Money Back Guarantee"]
    for i, s in enumerate(items):
        p = prog(lt, 0.1 + i * 0.4)
        y, x0 = 560 + i * 210, 90 + int(-40 * (1 - p))
        if p > 0:
            layer = Image.new("RGBA", c.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(layer)
            d.ellipse((x0, y, x0 + 84, y + 84), fill=GOLD + (int(255 * p),))
            d.line((x0 + 22, y + 44, x0 + 37, y + 59, x0 + 63, y + 28), fill=DEEP + (int(255 * p),), width=10, joint="curve")
            d.text((x0 + 116, y + 42), s, font=font(BOLD, 58), fill=WHITE + (int(255 * p),), anchor="lm")
            c.paste(layer, (0, 0), layer)


def b_outro(c, lt, t):
    c.paste(gradient(SKY, SUN))
    trio = [("gap-22.jpg", -6, 110), ("catbowl-31.jpg", 0, 375), ("closet-2.jpg", 6, 640)]
    for i, (f, ang, x) in enumerate(trio):
        p = prog(lt, 0.05 + i * 0.12)
        card(c, photo(BUY / f, (330, 420)), (x, 300 + int(40 * (1 - p)) + (0 if i == 1 else 40)), alpha=p, r=28, angle=ang)
    a = prog(lt, 0.45)
    text(c, "wavebreak8", font(BLACK, 120), DEEP, W / 2, 900, a, rise=int(30 * (1 - a)))
    text(c, "What you see is what ships.", font(SEMI, 58), SEA, W / 2, 1060, prog(lt, 0.8))
    pill(c, "On eBay: wavebreak8", font(BOLD, 58), WHITE, DEEP, W / 2, 1250, prog(lt, 1.2), padx=40, pady=22)


BRAND = [(0, 4, b_hook), (4, 10, b_gap), (10, 14, b_mirror), (14, 18, b_bowl), (18, 22, b_closet),
         (22, 26, b_more), (26, 32, b_honest), (32, 36, b_promise), (36, 42, b_outro)]


# ---------------- GAP: one product Reel, the car seat gap filler ----------------

def p_hook(c, lt, t):
    bleed(c, BUY / "gap-14.jpg", lt, 2.5, focus=(0.5, 0.5), zoom=0.08)
    scrim(c, 0.4, 230)
    a1, a2 = prog(lt, 0.1), prog(lt, 0.9)
    text(c, "Keys and coins keep", font(BLACK, 88), WHITE, W / 2, 1330, a1, rise=int(40 * (1 - a1)))
    text(c, "falling down the gap?", font(BLACK, 88), (253, 230, 138), W / 2, 1450, a2, rise=int(40 * (1 - a2)))
    label(c, lt, 1700, 1.4)


def p_what(c, lt, t):
    c.paste(gradient(SUN, SKY))
    card(c, photo(OURS / "gap.jpg", (900, 900), zoom=1.0 + 0.04 * lt / 2.5), (90, 330), alpha=prog(lt, 0.1))
    pill(c, "Our photo", font(SEMI, 40), DEEP, WHITE, W / 2, 1270, prog(lt, 0.3), padx=26, pady=12)
    a = prog(lt, 0.6)
    text(c, "2 strips in the pack", font(BLACK, 80), DEEP, W / 2, 1420, a, rise=int(24 * (1 - a)))
    text(c, "40.9 cm (16.1 in) long", font(SEMI, 56), SOFT, W / 2, 1540, prog(lt, 1.1))


CARS = ["gap-13.jpg", "gap-22.jpg", "gap-39.jpg", "gap-40.jpg"]


def p_cars(c, lt, t):
    i = min(int(lt / (2 * BEAT)), len(CARS) - 1)
    bleed(c, BUY / CARS[i], lt - i * 2 * BEAT, 2 * BEAT, focus=(0.5, 0.55), zoom=0.08)
    scrim(c, 0.55, 220)
    text(c, "Push it into the gap", font(BLACK, 80), WHITE, W / 2, 1420, prog(lt, 0.1))
    text(c, "by hand", font(BLACK, 80), (253, 230, 138), W / 2, 1530, prog(lt, 0.4))
    text(c, f"Buyer photo {i + 1} of {len(CARS)}", font(SEMI, 34), WHITE, W / 2, 1680, prog(lt, 0.6))
    label(c, lt, 1760, 0.6)


def p_slot(c, lt, t):
    bleed(c, BUY / "gap-35.jpg", lt, 2.5, focus=(0.5, 0.5))
    scrim(c, 0.5, 225)
    a = prog(lt, 0.1)
    text(c, "Keys, coins and cards", font(BLACK, 80), WHITE, W / 2, 1400, a, rise=int(24 * (1 - a)))
    text(c, "rest in the strip", font(BLACK, 80), (253, 230, 138), W / 2, 1510, prog(lt, 0.5))
    label(c, lt, 1700, 0.8)


def p_honest(c, lt, t):
    c.paste(gradient(DEEP, (10, 42, 40)))
    lines = [("Not a phone holder.", WHITE, 92), ("Gap width varies.", WHITE, 72),
             ("Check your car's gap", (253, 230, 138), 72), ("before you buy.", (253, 230, 138), 72)]
    for i, (s, col, sz) in enumerate(lines):
        p = prog(lt, 0.1 + i * 0.45)
        text(c, s, font(BLACK, sz), col, W / 2, 560 + i * 170 + (60 if i else 0), p, rise=int(24 * (1 - p)))


def p_outro(c, lt, t):
    c.paste(gradient(SKY, SUN))
    for i, (f, ang, x) in enumerate([("gap-19.jpg", -5, 120), ("gap-29.jpg", 0, 380), ("gap-0.jpg", 5, 640)]):
        p = prog(lt, 0.05 + i * 0.12)
        card(c, photo(BUY / f, (320, 420)), (x, 280 + int(40 * (1 - p)) + (0 if i == 1 else 40)), alpha=p, r=28, angle=ang)
    a = prog(lt, 0.4)
    text(c, "Car seat gap filler, 2 pack", font(BLACK, 72), DEEP, W / 2, 880, a, rise=int(24 * (1 - a)))
    pill(c, "$12.99", font(BOLD, 84), WHITE, RED, W / 2, 1000, prog(lt, 0.6), padx=44, pady=14)
    text(c, "Free US shipping  ·  30 day returns", font(SEMI, 46), SEA, W / 2, 1200, prog(lt, 0.9))
    pill(c, "On eBay: wavebreak8", font(BOLD, 58), WHITE, DEEP, W / 2, 1340, prog(lt, 1.2), padx=40, pady=22)


GAP = [(0, 4, p_hook), (4, 8, p_what), (8, 16, p_cars), (16, 20, p_slot), (20, 25, p_honest), (25, 32, p_outro)]

JOBS = {"brand": BRAND, "gap": GAP}


def frame(scenes, t):
    c = Image.new("RGB", (W, H), SUN)
    for b0, b1, fn in scenes:
        if b0 * BEAT <= t < b1 * BEAT or (fn is scenes[-1][2] and t >= b0 * BEAT):
            fn(c, t - b0 * BEAT, t)
            d = t - b0 * BEAT
            if b0 > 0 and d < 4 / FPS:
                c = Image.blend(Image.new("RGB", (W, H), SUN), c, d / (4 / FPS))
            break
    return c


def render(name):
    scenes = JOBS[name]
    dur = scenes[-1][1] * BEAT
    n = round(dur * FPS)
    g.DUR, g.SCENES, g.WORK = dur, scenes, HERE      # music() reads these: length, cut whooshes, where to write
    wav = g.music()
    out = HERE.parent / f"{name}.mp4"
    frame(scenes, 1.8).save(HERE.parent / f"{name}.jpg", quality=90)
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    silent = HERE / f"{name}_video.mp4"
    proc = subprocess.Popen([ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                             "-pix_fmt", "yuv420p", str(silent)], stdin=subprocess.PIPE)
    for i in range(n):
        proc.stdin.write(frame(scenes, i / FPS).tobytes())
    proc.stdin.close()
    proc.wait()
    subprocess.run([ff, "-y", "-loglevel", "error", "-i", str(silent), "-i", str(wav), "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    silent.unlink()
    wav.unlink()
    print("done", out, f"{dur:.2f} s")


def stills():
    for name, scenes in JOBS.items():
        times = [(b0 + (b1 - b0) * 0.8) * BEAT for b0, b1, _ in scenes]
        if name == "gap":
            times[2:3] = [(8 + k * 2 + 1.6) * BEAT for k in range(4)]
        T = [frame(scenes, t).resize((270, 480)) for t in times]
        sheet = Image.new("RGB", (270 * min(len(T), 6), 480 * ((len(T) + 5) // 6)), "white")
        for i, im in enumerate(T):
            sheet.paste(im, ((i % 6) * 270, (i // 6) * 480))
        sheet.save(HERE / f"{name}_sheet.jpg", quality=82)
        print(HERE / f"{name}_sheet.jpg")


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "stills"
    stills() if arg == "stills" else render(arg)
