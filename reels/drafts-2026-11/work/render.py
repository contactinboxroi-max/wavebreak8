"""Two DRAFT videos from real buyer photos (owner, 2026-11-02: "Both, one of each"). Nothing posts.

    python reels/drafts-2026-11/work/render.py brand     # -> reels/drafts-2026-11/brand.mp4
    python reels/drafts-2026-11/work/render.py gap       # -> reels/drafts-2026-11/gap.mp4
    python reels/drafts-2026-11/work/render.py stills    # a contact sheet of each, for review

Same method and drawing helpers as the gift page video (reels/brag-output/work/render.py).
Every photo is either our own eBay listing photo (work/ours) or a buyer's review photo of the
same item at our supplier (work/buyer, sorted by footage.py then checked by eye). work/sources.json
maps each file to where it came from. Return terms and shipping read live 2026-11-02; prices come from
listings.json at render time and are saved beside the video as <name>.prices.json (meta_post.py checks them).
"""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
import numpy as np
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
fit, plate, safe, WIDE, NARROW = g.fit, g.plate, g.safe, g.WIDE, g.NARROW
BUY, OURS = HERE / "buyer", HERE / "ours"
LABEL = "A buyer of this same item at our supplier"
LIVE = {r["key"]: r["tiers"][0]["price"] for r in
        json.loads((ROOT / "listings.json").read_text(encoding="utf-8"))["listings"]}
SHOWN = {}   # every price drawn in this render, by listing key


def price(key):
    """A listing's price as listings.json has it now, noted in SHOWN as it is drawn."""
    SHOWN[key] = f"{float(LIVE[key]):.2f}"
    return f"${SHOWN[key]}"


def save_prices(out):
    """<video>.prices.json beside the video: the prices it shows. meta_post.py refuses to post the video
    once any of them is not the item's price on file (a price change after a render, 2026-11-02)."""
    out.with_suffix(".prices.json").write_text(json.dumps(SHOWN, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def bleed(c, f, lt, length, focus=(0.5, 0.5), zoom=0.06):
    c.paste(photo(f, (W, H), zoom=1.0 + zoom * lt / length, focus=focus))


def label(c, lt, y=1420, at=0.5):
    pill(c, LABEL, font(SEMI, 32), WHITE, DEEP, W / 2, y, prog(lt, at), padx=24, pady=10)


def title(c, lt, name, price, y=240, dark=True):
    a = prog(lt, 0.05)
    text(c, name, fit(name, BLACK, 80, WIDE), DEEP if dark else WHITE, W / 2, y, a, rise=int(24 * (1 - a)))
    pill(c, price, font(BOLD, 56), WHITE, RED, W / 2, y + 100, prog(lt, 0.3), padx=34, pady=10)


def hook_lines(c, lt, l1, l2, size=84):
    """The opening's two lines on a dark plate, then the buyer label, all clear of Instagram's caption."""
    a1, a2 = prog(lt, 0.1), prog(lt, 0.9)
    f = font(BLACK, min(fit(l1, BLACK, size, NARROW).size, fit(l2, BLACK, size, NARROW).size))
    plate(c, (60, 1120, W - 60, 1500))
    text(c, l1, f, WHITE, W / 2, 1170, a1, rise=int(40 * (1 - a1)))
    text(c, l2, f, (253, 230, 138), W / 2, 1170 + int(f.size * 1.3), a2, rise=int(40 * (1 - a2)))
    label(c, lt, 1420, 1.4)


def pair(c, lt, ours, buyer, name, price):
    """Our listing photo, then the buyer's photo of the same item slides in beside it."""
    c.paste(gradient(SUN, SKY))
    title(c, lt, name, price)
    card(c, photo(OURS / ours, (560, 560), zoom=1.02 + 0.03 * lt / 3), (70, 470), alpha=prog(lt, 0.15))
    pill(c, "Our photo", font(SEMI, 40), DEEP, WHITE, 350, 1050, prog(lt, 0.45), padx=26, pady=12)
    p = prog(lt, 1.0, 0.45)
    if p > 0:
        card(c, photo(BUY / buyer, (470, 550)), (500 + int(260 * (1 - p)), 760), alpha=p, r=30, angle=-4)
        pill(c, "A buyer's photo", font(SEMI, 40), WHITE, DEEP, 700, 1360, prog(lt, 1.3), padx=26, pady=12)
        text(c, "same item, at our supplier", font(SEMI, 32), SOFT, 690, 1440, prog(lt, 1.45))


def duo(c, lt, a, b, name, price):
    """Two buyer photos of one product, one per half beat."""
    c.paste(gradient(SKY, SUN))
    title(c, lt, name, price)
    for i, (f, x, ang) in enumerate([(a, 60, -3), (b, 540, 3)]):
        p = prog(lt, 0.2 + i * BEAT, 0.35)
        if p > 0:
            card(c, photo(BUY / f, (480, 820)), (x, 470 + int(60 * (1 - p))), alpha=p, r=30, angle=ang)
    label(c, lt, 1420, 0.9)


# ---------------- BRAND: what wavebreak8 is, told with buyers' photos ----------------

def b_hook(c, lt, t):
    bleed(c, BUY / "gap-19.jpg", lt, 2.5, focus=(0.5, 0.45))
    scrim(c, 0.4, 230)
    hook_lines(c, lt, "These aren't our photos.", "Our buyers took them.")


def b_gap(c, lt, t):
    pair(c, lt, "gap.jpg", "gap-14.jpg", "Car seat gap filler", price("car_seat_gap_filler_2pc_black"))


def b_mirror(c, lt, t):
    duo(c, lt, "mirror-25.jpg", "mirror-18.jpg", "Bike mirror, 2 pack", price("bike_mirror_2pack_black"))


def b_bowl(c, lt, t):
    duo(c, lt, "catbowl-31.jpg", "catbowl-35.jpg", "Raised cat bowl", price("cat-bowl-tilted-steel-stand"))


def b_closet(c, lt, t):
    duo(c, lt, "closet-1.jpg", "closet-11.jpg", "5 tier closet hanger", price("closet-hanger-5tier-black"))


def b_more(c, lt, t):
    c.paste(gradient(SUN, SKY))
    a = prog(lt, 0.05)
    text(c, "Real homes. Real cars.", font(BLACK, 78), DEEP, W / 2, 240, a, rise=int(24 * (1 - a)))
    tiles = [("cap-0.jpg", 90, 370, -4), ("angel-1.jpg", 540, 370, 3), ("gap-39.jpg", 90, 860, 3), ("mirror-11.jpg", 540, 860, -3)]
    for i, (f, x, y, ang) in enumerate(tiles):
        p = prog(lt, 0.15 + i * BEAT / 2, 0.3)
        if p > 0:
            card(c, photo(BUY / f, (420, 460)), (x, y + int(40 * (1 - p))), alpha=p, r=28, angle=ang)
    label(c, lt, 1420, 1.5)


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
        y, x0 = 470 + i * 200, 90 + int(-40 * (1 - p))
        layer = Image.new("RGBA", c.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        safe(s, d.textbbox((90 + 116, y + 42), s, font=font(BOLD, 58), anchor="lm"))
        if p > 0:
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


BRAND = [(0, 4, b_hook), (4, 11, b_gap), (11, 15, b_mirror), (15, 19, b_bowl), (19, 23, b_closet),
         (23, 27, b_more), (27, 34, b_honest), (34, 41, b_promise), (41, 47, b_outro)]   # sized to the voice


# ---------------- GAP: one product Reel, the car seat gap filler ----------------

def p_hook(c, lt, t):
    bleed(c, BUY / "gap-14.jpg", lt, 2.5, focus=(0.5, 0.5), zoom=0.08)
    scrim(c, 0.4, 230)
    hook_lines(c, lt, "Keys and coins keep", "falling down the gap?", 88)


def p_what(c, lt, t):
    c.paste(gradient(SUN, SKY))
    card(c, photo(OURS / "gap.jpg", (800, 800), zoom=1.0 + 0.04 * lt / 2.5), (140, 240), alpha=prog(lt, 0.1))
    pill(c, "Our photo", font(SEMI, 40), DEEP, WHITE, W / 2, 1010, prog(lt, 0.3), padx=26, pady=12)
    a = prog(lt, 0.6)
    text(c, "2 strips in the pack", fit("2 strips in the pack", BLACK, 80, NARROW), DEEP, W / 2, 1180, a, rise=int(24 * (1 - a)))
    text(c, "40.9 cm (16.1 in) long", font(SEMI, 56), SOFT, W / 2, 1300, prog(lt, 1.1))


CARS = ["gap-13.jpg", "gap-22.jpg", "gap-39.jpg", "gap-40.jpg"]


def p_cars(c, lt, t):
    i = min(int(lt / (2 * BEAT)), len(CARS) - 1)
    bleed(c, BUY / CARS[i], lt - i * 2 * BEAT, 2 * BEAT, focus=(0.5, 0.55), zoom=0.08)
    scrim(c, 0.55, 220)
    plate(c, (60, 1080, W - 60, 1500))
    f = fit("Push it into the gap", BLACK, 80, NARROW)
    text(c, "Push it into the gap", f, WHITE, W / 2, 1110, prog(lt, 0.1))
    text(c, "by hand", f, (253, 230, 138), W / 2, 1110 + int(f.size * 1.3), prog(lt, 0.4))
    text(c, f"Buyer photo {i + 1} of {len(CARS)}", font(SEMI, 34), WHITE, W / 2, 1340, prog(lt, 0.6))
    label(c, lt, 1420, 0.6)


def p_slot(c, lt, t):
    bleed(c, BUY / "gap-35.jpg", lt, 2.5, focus=(0.5, 0.5))
    scrim(c, 0.5, 225)
    plate(c, (60, 1120, W - 60, 1500))
    a = prog(lt, 0.1)
    f = fit("Keys, coins and cards", BLACK, 80, NARROW)
    text(c, "Keys, coins and cards", f, WHITE, W / 2, 1170, a, rise=int(24 * (1 - a)))
    text(c, "rest in the strip", f, (253, 230, 138), W / 2, 1170 + int(f.size * 1.3), prog(lt, 0.5))
    label(c, lt, 1420, 0.8)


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
    pill(c, price("car_seat_gap_filler_2pc_black"), font(BOLD, 84), WHITE, RED, W / 2, 1000, prog(lt, 0.6), padx=44, pady=14)
    text(c, "Free US shipping  ·  30 day returns", font(SEMI, 44), SEA, W / 2, 1200, prog(lt, 0.9))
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


# The brand video's voiceover, one line per scene, read as the store (never as a buyer), saying only
# what the scenes show and the product records allow. A line's audio goes in voice/brand_NN.wav;
# with every line on file the render mixes them in and lowers the music under the voice.
VO = {"brand": ["These aren't our photos. Our buyers took them.",
                "Our photo of the car seat gap filler. And a buyer's photo of the same one.",
                "Bike mirrors, on buyers' bikes.",
                "A raised cat bowl, in a buyer's home.",
                "A five tier closet hanger, full of shirts.",
                "Real homes. Real cars.",
                "We also say what it isn't. Not a phone holder. Caps not included.",
                "Free US shipping. Thirty day returns, and we pay the return label.",
                "wavebreak8. What you see is what ships."]}
SR = g.SR


def happy_music(scenes, dur):
    """Bright C major pop at 96 BPM (owner, 2026-11-02: "maybe switch to a happier music"):
    C G Am F, a bouncing eighth-note pluck, glockenspiel hook, kick on 1 and 3, claps on 2 and 4,
    offbeat hats, and a sparkle on each cut. Made here with numpy, no outside track."""
    n = int(dur * SR) + SR
    out = np.zeros(n)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)

    def add(s0, v):
        s0 = int(s0 * SR)
        e = min(n, s0 + len(v))
        if e > s0:
            out[s0:e] += v[: e - s0]

    def tone(f, secs, decay, harm=(1, 0.5, 0.25)):
        t = np.arange(int(secs * SR)) / SR
        v = sum(a * np.sin(2 * np.pi * f * (k + 1) * t) for k, a in enumerate(harm))
        return v * np.exp(-t * decay) * np.minimum(1, t / 0.004)

    chords = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]    # C G Am F
    bar = 4 * BEAT
    for b in range(int(dur / bar) + 1):
        ch = chords[b % 4]
        for e in range(8):                                    # eighth-note pluck, up and down the chord
            m = ch[[0, 1, 2, 1, 0, 1, 2, 1][e]] + 12
            add(b * bar + e * BEAT / 2, 0.06 * tone(hz(m), 0.4, 9))
        for e in range(8):                                    # bass, bouncing root and octave
            m = ch[0] - 24 + (12 if e % 2 else 0)
            add(b * bar + e * BEAT / 2, 0.09 * tone(hz(m), 0.28, 10, (1, 0.3)))
    hook = [76, 79, 81, 79, 76, 74, 72, 74, 76, 79, 84, 83, 81, 79, 76, 79]
    for k in range(int(dur / (BEAT / 2))):
        if k % 16 in (1, 5, 9, 13) or (k // 16) % 2:          # the hook plays on every other bar pair
            continue
        add(k * BEAT / 2, 0.05 * tone(hz(hook[k % 16]), 1.0, 5, (1, 0, 0.35, 0, 0.12)))
    rng = np.random.default_rng(8)
    for k in range(int(dur / BEAT)):
        s = k * BEAT
        t = np.arange(int(0.3 * SR)) / SR
        if k % 2 == 0:
            ph = 2 * np.pi * np.cumsum(55 + 90 * np.exp(-t * 35)) / SR
            add(s, 0.25 * np.sin(ph) * np.exp(-t * 12))
        else:
            cl = rng.standard_normal(int(0.12 * SR)) * np.exp(-np.arange(int(0.12 * SR)) / SR * 38)
            add(s, 0.06 * np.diff(cl, prepend=0))
            add(s + 0.012, 0.04 * np.diff(cl, prepend=0))
        hat = np.diff(rng.standard_normal(int(0.04 * SR) + 1)) * np.exp(-np.arange(int(0.04 * SR)) / SR * 90)
        add(s + BEAT / 2, 0.035 * hat)
    for b0, _, _ in scenes[1:]:
        add(b0 * BEAT, 0.03 * sum(tone(hz(m), 0.9, 5, (1,)) for m in (84, 88, 91, 96)))
    return out[: int(dur * SR)]


def voice(name, n):
    """(voice samples, music level) when every line of VO[name] is on file, else None."""
    files = [HERE / "voice" / f"{name}_{i:02d}.wav" for i in range(len(VO.get(name, [])))]
    if not files or not all(f.exists() for f in files):
        return None
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    vo, mask, free = np.zeros(n), np.zeros(n), 0.0
    for (b0, _, _), f in zip(JOBS[name], files):
        raw = subprocess.run([ff, "-loglevel", "error", "-i", str(f), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                             capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.float32).astype(float)
        on = np.where(np.abs(x) > 0.02 * np.abs(x).max())[0]
        x = x[on[0]:on[-1] + SR // 10] * 0.8 / (np.abs(x).max() + 1e-9)
        at = max(b0 * BEAT + 0.15, free)
        a0 = int(at * SR)
        x = x[: max(0, n - a0)]
        vo[a0:a0 + len(x)] += x
        mask[a0:a0 + len(x)] = 1
        free = at + len(x) / SR + 0.12
        if at > b0 * BEAT + 0.6:
            print(f"line {f.stem} starts {at - b0 * BEAT:.2f} s into its scene")
    w = np.hanning(int(SR * 0.3))
    mask = np.clip(np.convolve(mask, w / w.sum(), "same"), 0, 1)
    return vo, 1 - 0.65 * mask


def write_audio(name, scenes, dur):
    import wave
    n = int(dur * SR)
    mix = happy_music(scenes, dur)
    v = voice(name, n)
    if v:
        mix = mix * v[1] + v[0]
    fl = int(1.2 * SR)
    mix[-fl:] *= np.linspace(1, 0, fl)
    mix = np.tanh(mix * 1.4) / np.tanh(1.4)
    mix *= 0.89 / np.max(np.abs(mix))
    pcm = (mix * 32767).astype("<i2")
    p = HERE / f"{name}_audio.wav"
    with wave.open(str(p), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(np.stack([pcm, pcm], axis=1).tobytes())
    print("voice:", "mixed in" if v else "none on file")
    return p


def render(name):
    scenes = JOBS[name]
    dur = scenes[-1][1] * BEAT
    n = round(dur * FPS)
    if name == "gap":                                  # the approved cut keeps its music
        g.DUR, g.SCENES, g.WORK = dur, scenes, HERE   # music() reads these: length, cut whooshes, where to write
        wav = g.music()
    else:
        wav = write_audio(name, scenes, dur)
    out = HERE.parent / f"{name}.mp4"
    SHOWN.clear()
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
    save_prices(out)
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


def record(name, model_dir, who="af_heart", speed=1.1):
    """Read every VO line with Kokoro (owner "use Kokoro", 2026-11-02): an open voice model under the
    Apache 2.0 licence that runs on this machine, free. The model files (about 350 MB) stay outside the
    repo: kokoro-v1.0.onnx and voices-v1.0.bin from github.com/thewh1teagle/kokoro-onnx releases."""
    import soundfile
    from kokoro_onnx import Kokoro
    k = Kokoro(str(Path(model_dir) / "kokoro-v1.0.onnx"), str(Path(model_dir) / "voices-v1.0.bin"))
    (HERE / "voice").mkdir(exist_ok=True)
    for i, line in enumerate(VO[name]):
        samples, rate = k.create(line.replace("wavebreak8", "wave break eight"), voice=who, speed=speed, lang="en-us")
        soundfile.write(HERE / "voice" / f"{name}_{i:02d}.wav", samples, rate)
        print(f"{i:02d} {len(samples) / rate:.2f} s  {line}")


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "stills"
    if arg == "voice":      # python render.py voice brand <model dir>
        record(sys.argv[2], sys.argv[3])
    else:
        stills() if arg == "stills" else render(arg)
