"""Gift page video (brag-slim method). Draws every frame with PIL, makes the music with numpy,
muxes with the ffmpeg that ships in imageio_ffmpeg. Every frame is a pure function of time.

    python reels/brag-output/work/render.py            # full render -> reels/brag-output/brag.mp4
    python reels/brag-output/work/render.py --stills   # stills of every scene and transition

Its prices are typed in the scenes. reels/brag-output/brag.prices.json holds them (all five gifts, since the
"$13.90 to $39.49" range rests on every one), and meta_post.py refuses the video once one is not the price
on file. Change a price here and change it there too.
"""
import math
import subprocess
import sys
import wave
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "reels" / "brag-output"
WORK = OUT / "work"
KIT = ROOT / "kit images"
FONTS = ROOT / "brand" / "fonts"
BUYER = ROOT / "cloudflare" / "pages" / "public" / "gifts" / "img"   # the buyer review photos the gift page shows

W, H, FPS = 1080, 1920, 30
BPM = 96
BEAT = 60 / BPM                 # 0.625 s
DUR = 34 * BEAT                 # 21.25 s
N = round(DUR * FPS)

DEEP, SEA, SKY, SUN = (15, 61, 58), (17, 94, 89), (224, 242, 241), (240, 253, 250)
GOLD, INK, SOFT, RED, WHITE = (245, 158, 11), (17, 24, 39), (75, 85, 99), (159, 18, 57), (255, 255, 255)


def font(name, size, _c={}):
    k = (name, size)
    if k not in _c:
        _c[k] = ImageFont.truetype(str(FONTS / name), size)
    return _c[k]


BLACK = "InterDisplay-Black.otf"
BOLD = "InterDisplay-Bold.otf"
SEMI = "Inter-SemiBold.otf"
SERIF = "DMSerifDisplay-Regular.ttf"


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def prog(t, start, length=0.35):
    return ease((t - start) / length)


_img = {}


def photo(path, size, zoom=1.0, focus=(0.5, 0.5)):
    """Cover-crop `path` to `size`, zoomed in by `zoom` around `focus`."""
    if path not in _img:
        _img[path] = Image.open(path).convert("RGB")
    im = _img[path]
    tw, th = size
    s = max(tw / im.width, th / im.height) * zoom
    cw, ch = tw / s, th / s
    cx = clamp(focus[0] * im.width, cw / 2, im.width - cw / 2)
    cy = clamp(focus[1] * im.height, ch / 2, im.height - ch / 2)
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    return im.resize((tw, th), Image.LANCZOS, box=box)


_mask = {}


def rounded(size, r):
    k = (size, r)
    if k not in _mask:
        m = Image.new("L", size, 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), r, fill=255)
        _mask[k] = m
    return _mask[k]


_shadow = {}


def shadow(size, r):
    k = (size, r)
    if k not in _shadow:
        pad = 60
        s = Image.new("L", (size[0] + 2 * pad, size[1] + 2 * pad), 0)
        ImageDraw.Draw(s).rounded_rectangle((pad, pad + 18, pad + size[0], pad + size[1] + 18), r, fill=90)
        _shadow[k] = s.filter(ImageFilter.GaussianBlur(26))
    return _shadow[k]


def card(canvas, img, xy, alpha=1.0, r=36, angle=0.0):
    """Paste a photo with rounded corners and a soft shadow."""
    if alpha <= 0:
        return
    m = rounded(img.size, r)
    if alpha < 1:
        m = m.point(lambda v: int(v * alpha))
    sh = shadow(img.size, r)
    if alpha < 1:
        sh = sh.point(lambda v: int(v * alpha))
    if angle:
        img = img.rotate(angle, Image.BICUBIC, expand=True)
        m = m.rotate(angle, Image.BICUBIC, expand=True)
        sh = sh.rotate(angle, Image.BICUBIC, expand=True)
    x, y = int(xy[0]), int(xy[1])
    dx, dy = (sh.width - img.width) // 2, (sh.height - img.height) // 2
    canvas.paste((0, 0, 0), (x - dx, y - dy), sh)
    canvas.paste(img, (x, y), m)


# Where words stay readable on a posted Reel. Measured 2026-11-02 from the owner's screenshots of post 152
# (iPhone, 1290x2796): Instagram scales the 1080x1920 frame to the screen height, so about 52 px of each
# side is cut off; the username, caption and insights bar cover y 1590 down; the like, comment, share and
# save column covers x 929 to 992 from y 1183 to 1775; the back arrow and + sit at y 169 to 211, x 121 and
# 953. Words drawn past these lines were hard to read or cut off (owner, 2026-11-02).
SAFE_X = (90, 990)          # left and right edge for any words
SAFE_BOTTOM = 1540          # no words below this
ICONS_X, ICONS_Y = 915, 1170    # words reaching right of ICONS_X must end above ICONS_Y
TOP_Y, TOP_X = 225, (170, 910)  # words starting above TOP_Y must stay between the arrow and the +


def safe(s, box):
    """Refuse to draw words where Instagram covers or crops them. `box` is where they rest (no rise)."""
    l, t, r, b = box
    why = ("off the side" if l < SAFE_X[0] or r > SAFE_X[1] else
           "under the caption" if b > SAFE_BOTTOM else
           "under the side buttons" if r > ICONS_X and b > ICONS_Y else
           "under the top bar" if t < TOP_Y and (l < TOP_X[0] or r > TOP_X[1]) else None)
    if why:
        raise ValueError(f"{s!r} at {tuple(round(v) for v in box)} is {why} on Instagram")


WIDE, NARROW = SAFE_X[1] - SAFE_X[0], 2 * (ICONS_X - W // 2) - 10   # line widths above and below ICONS_Y


def fit(s, name, size, maxw):
    """The largest font up to `size` that keeps `s` within `maxw` pixels."""
    while size > 28 and font(name, size).getlength(s) > maxw:
        size -= 2
    return font(name, size)


def text(canvas, s, f, color, cx, y, alpha=1.0, rise=0, anchor="mt"):
    safe(s, ImageDraw.Draw(canvas).textbbox((cx, y), s, font=f, anchor=anchor))
    if alpha <= 0:
        return
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((cx, y + rise), s, font=f, fill=color + (int(255 * alpha),), anchor=anchor)
    canvas.paste(layer, (0, 0), layer)


def pill(canvas, s, f, fg, bg, cx, y, alpha=1.0, padx=34, pady=18):
    d = ImageDraw.Draw(canvas)
    l, t, r, b = d.textbbox((0, 0), s, font=f)
    w, h = r - l + 2 * padx, b - t + 2 * pady
    safe(s, (cx - w / 2, y, cx + w / 2, y + h))
    if alpha <= 0:
        return
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.rounded_rectangle((cx - w / 2, y, cx + w / 2, y + h), h / 2, fill=bg + (int(255 * alpha),))
    ld.text((cx, y + pady - t), s, font=f, fill=fg + (int(255 * alpha),), anchor="ma")
    canvas.paste(layer, (0, 0), layer)


def gradient(top, bottom, _c={}):
    k = (top, bottom)
    if k not in _c:
        a = np.linspace(0, 1, H)[:, None, None]
        arr = (np.array(top)[None, None] * (1 - a) + np.array(bottom)[None, None] * a)
        _c[k] = Image.fromarray(np.repeat(arr, W, axis=1).astype("uint8"))
    return _c[k].copy()


def scrim(canvas, start_frac=0.45, strength=200):
    a = np.clip((np.linspace(0, 1, H) - start_frac) / (1 - start_frac), 0, 1) ** 1.4 * strength
    m = Image.fromarray(np.repeat(a[:, None], W, axis=1).astype("uint8"))
    canvas.paste((8, 30, 28), (0, 0), m)


# ---------- scenes: (start beat, end beat, draw(canvas, local t, global t)) ----------

def s_hook(c, lt, t):
    c.paste(photo(KIT / "daughter_neck_hand.png", (W, 1180), zoom=1.0 + 0.06 * lt / 2.5, focus=(0.5, 0.45)), (0, 0))
    band = Image.new("RGB", (W, H - 1080), DEEP)
    fade = Image.fromarray(np.repeat(np.clip(np.linspace(0, 2.2, H - 1080), 0, 1)[:, None] * 255, W, axis=1).astype("uint8"))
    c.paste(band, (0, 1080), fade)
    a1, a2 = prog(lt, 0.15), prog(lt, 0.75)
    text(c, "What you see", font(BLACK, 92), WHITE, W / 2, 1185, a1, rise=int(40 * (1 - a1)))
    text(c, "is what she opens.", font(BLACK, 80), (253, 230, 138), W / 2, 1300, a2, rise=int(40 * (1 - a2)))
    text(c, "wavebreak8", font(SEMI, 40), WHITE, W / 2, 1430, prog(lt, 1.2) * 0.85)


GRID = [("daughter_neck_hero.png", (0.5, 0.5)), ("vintage_oval_watch_gold_wrist.png", (0.5, 0.5)),
        ("led_rose_hero.png", (0.5, 0.55)), ("gold_oval_dainty_watch_roman_hero.png", (0.5, 0.5)),
        ("heart_bracelet_hero.png", (0.5, 0.5))]


def s_reveal(c, lt, t):
    c.paste(gradient(SKY, SUN))
    a = prog(lt, 0.05)
    text(c, "5 Christmas gifts", font(BLACK, 96), DEEP, W / 2, 240, a, rise=int(30 * (1 - a)))
    text(c, "for her", font(BLACK, 96), RED, W / 2, 350, a, rise=int(30 * (1 - a)))
    S, gap = 290, 22
    x3, x2 = (W - 3 * S - 2 * gap) // 2, (W - 2 * S - gap) // 2
    pos = [(x3, 520), (x3 + S + gap, 520), (x3 + 2 * (S + gap), 520), (x2, 840), (x2 + S + gap, 840)]
    for i, ((f, foc), (x, y)) in enumerate(zip(GRID, pos)):
        p = prog(lt, 0.35 + i * BEAT / 2, 0.3)
        if p <= 0:
            continue
        size = int(S * (0.85 + 0.15 * p))
        off = (S - size) // 2
        card(c, photo(KIT / f, (size, size), focus=foc), (x + off, y + off + int(30 * (1 - p))), alpha=p, r=26)
    pill(c, "$13.90 to $39.49", font(BOLD, 64), WHITE, DEEP, W / 2, 1230, prog(lt, 1.95), padx=40, pady=14)


def s_necklace(c, lt, t):
    c.paste(gradient(SUN, SKY))
    a = prog(lt, 0.05)
    text(c, "To My Daughter necklace", font(BLACK, 72), DEEP, W / 2, 240, a, rise=int(24 * (1 - a)))
    pill(c, "$34.99", font(BOLD, 56), WHITE, RED, W / 2, 340, prog(lt, 0.3), padx=34, pady=10)
    ours = photo(KIT / "daughter_neck_hero.png", (560, 560), zoom=1.02 + 0.03 * lt / 3.75)
    card(c, ours, (70, 470), alpha=prog(lt, 0.15))
    pill(c, "Our photo", font(SEMI, 40), DEEP, WHITE, 350, 1050, prog(lt, 0.45), padx=26, pady=12)
    p = prog(lt, 1.25, 0.45)
    if p > 0:
        buyer = photo(BUYER / "review-necklace.jpg", (470, 550), focus=(0.5, 0.42))
        card(c, buyer, (500 + int(260 * (1 - p)), 760), alpha=p, r=30, angle=-4)
        pill(c, "A buyer's photo", font(SEMI, 40), WHITE, DEEP, 700, 1360, prog(lt, 1.55), padx=26, pady=12)
        text(c, "at our supplier, US, Sep 2026", font(SEMI, 32), SOFT, 680, 1440, prog(lt, 1.7))


def s_watch(c, lt, t):
    c.paste(gradient(SKY, SUN))
    a = prog(lt, 0.05)
    text(c, "Gold tone oval watch", font(BLACK, 80), DEEP, W / 2, 240, a, rise=int(24 * (1 - a)))
    pill(c, "$39.49", font(BOLD, 56), WHITE, RED, W / 2, 340, prog(lt, 0.3), padx=34, pady=10)
    b = photo(BUYER / "review-watch-1.jpg", (700, 700), zoom=1.05 + 0.06 * lt / 3.75, focus=(0.5, 0.5))
    card(c, b, ((W - 700) // 2, 460), alpha=prog(lt, 0.12))
    q = prog(lt, 0.7, 0.4)
    text(c, "“Lightweight and fits", font(SERIF, 72), INK, W / 2, 1210, q, rise=int(20 * (1 - q)))
    text(c, "my wrist perfectly.”", font(SERIF, 72), INK, W / 2, 1300, q, rise=int(20 * (1 - q)))
    text(c, "A buyer of this same watch at our supplier, US", font(SEMI, 32), SOFT, W / 2, 1420, prog(lt, 1.1))
    text(c, "4.9 stars from 66 ratings there", font(SEMI, 32), SOFT, W / 2, 1468, prog(lt, 1.2))


def plate(c, box, alpha=0.62):
    """A soft dark plate under words on a busy photo."""
    m = Image.new("L", c.size, 0)
    ImageDraw.Draw(m).rounded_rectangle(box, 48, fill=int(255 * alpha))
    c.paste((8, 30, 28), (0, 0), m.filter(ImageFilter.GaussianBlur(30)))


def s_rose(c, lt, t):
    c.paste(photo(KIT / "led_rose_bloom.png", (W, H), zoom=1.0 + 0.07 * lt / 2.5, focus=(0.5, 0.45)))
    scrim(c, 0.35, 225)
    plate(c, (70, 820, W - 70, 1380))
    lines = [("Lights up.", WHITE), ("Batteries not included.", WHITE), ("We say so.", (253, 230, 138))]
    for i, (s, col) in enumerate(lines):
        p = prog(lt, 0.1 + i * 0.5)
        text(c, s, font(BLACK, 78), col, W / 2, 860 + i * 110, p, rise=int(30 * (1 - p)))
    pill(c, "Light up rose dome  $27.49", font(BOLD, 46), DEEP, WHITE, W / 2, 1230, prog(lt, 0.6), padx=34, pady=14)


def s_promise(c, lt, t):
    c.paste(gradient(DEEP, (10, 42, 40)))
    items = ["Free tracked US shipping", "30 day full refund", "eBay Money Back Guarantee"]
    for i, s in enumerate(items):
        p = prog(lt, 0.1 + i * 0.47)
        y = 560 + i * 220
        x0 = 90 + int(-40 * (1 - p))
        layer = Image.new("RGBA", c.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        safe(s, d.textbbox((90 + 116, y + 42), s, font=font(BOLD, 58), anchor="lm"))
        if p > 0:
            d.ellipse((x0, y, x0 + 84, y + 84), fill=GOLD + (int(255 * p),))
            d.line((x0 + 22, y + 44, x0 + 37, y + 59, x0 + 63, y + 28), fill=DEEP + (int(255 * p),), width=10, joint="curve")
            d.text((x0 + 116, y + 42), s, font=font(BOLD, 58), fill=WHITE + (int(255 * p),), anchor="lm")
            c.paste(layer, (0, 0), layer)


def s_outro(c, lt, t):
    c.paste(gradient(SKY, SUN))
    trio = [("daughter_neck_hero.png", -6, 110), ("led_rose_hero.png", 0, 375), ("vintage_oval_watch_gold_wrist.png", 6, 640)]
    for i, (f, ang, x) in enumerate(trio):
        p = prog(lt, 0.05 + i * 0.12)
        card(c, photo(KIT / f, (330, 330)), (x, 260 + int(40 * (1 - p)) + (0 if i == 1 else 40)), alpha=p, r=28, angle=ang)
    a = prog(lt, 0.45)
    text(c, "Order by Nov 21", font(BLACK, 112), DEEP, W / 2, 760, a, rise=int(30 * (1 - a)))
    text(c, "for the best chance", font(SEMI, 56), SOFT, W / 2, 900, prog(lt, 0.7))
    text(c, "before Christmas", font(SEMI, 56), SOFT, W / 2, 970, prog(lt, 0.7))
    pill(c, "wavebreak8.pages.dev/gifts", font(BOLD, 56), WHITE, DEEP, W / 2, 1070, prog(lt, 1.1), padx=40, pady=20)
    text(c, "Free tracked US shipping  ·  30 day full refund", font(SEMI, 32), SEA, W / 2, 1240, prog(lt, 1.4))


SCENES = [(0, 4, s_hook), (4, 8, s_reveal), (8, 14, s_necklace), (14, 20, s_watch),
          (20, 24, s_rose), (24, 28, s_promise), (28, 34, s_outro)]


def frame(t):
    c = Image.new("RGB", (W, H), SUN)
    for b0, b1, fn in SCENES:
        if b0 * BEAT <= t < b1 * BEAT or (fn is s_outro and t >= b0 * BEAT):
            fn(c, t - b0 * BEAT, t)
            # a 4 frame dip in from white on each cut keeps the cut soft but clean
            d = t - b0 * BEAT
            if b0 > 0 and d < 4 / FPS:
                c = Image.blend(Image.new("RGB", (W, H), SUN), c, d / (4 / FPS))
            break
    return c


# ---------- music ----------

SR = 44100


def music():
    n = int(DUR * SR) + SR
    tt = np.arange(n) / SR
    out = np.zeros(n)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    chords = [[57, 60, 64], [53, 57, 60], [48, 55, 60, 64], [55, 59, 62], [57, 60, 64], [53, 57, 60],
              [48, 55, 60, 64], [55, 59, 62], [48, 55, 60, 64]]
    bar = 4 * BEAT
    for i, ch in enumerate(chords):
        s0, s1 = int(i * bar * SR), int(min((i + 1) * bar, DUR + 0.6) * SR)
        if s0 >= n:
            break
        seg = tt[s0:s1] - tt[s0]
        env = np.minimum(1, seg / 0.35) * np.minimum(1, (seg[-1] - seg + 0.01) / 0.3)
        for m in ch:
            f = hz(m)
            out[s0:s1] += 0.045 * env * (np.sin(2 * np.pi * f * seg) + 0.3 * np.sin(2 * np.pi * 2 * f * seg + 0.4))
    bell_notes = [76, 72, 69, 72, 77, 76, 72, 69, 76, 72, 67, 72, 74, 71, 67, 71] * 3
    for k in range(int(DUR / (BEAT / 2))):
        if k % 2 and k % 4 != 3:
            continue
        m = bell_notes[k % len(bell_notes)]
        s0 = int(k * BEAT / 2 * SR)
        seg = np.arange(int(1.6 * SR)) / SR
        f = hz(m)
        v = (np.sin(2 * np.pi * f * seg) + 0.35 * np.sin(2 * np.pi * 2.76 * f * seg) + 0.12 * np.sin(2 * np.pi * 5.4 * f * seg))
        v *= np.exp(-seg * 3.2) * 0.07
        e = min(n, s0 + len(v))
        out[s0:e] += v[: e - s0]
    for k in range(4, int(DUR / BEAT)):
        s0 = int(k * BEAT * SR)
        seg = np.arange(int(0.35 * SR)) / SR
        ph = 2 * np.pi * np.cumsum(50 + 70 * np.exp(-seg * 30)) / SR
        kick = np.sin(ph) * np.exp(-seg * 11) * 0.22
        e = min(n, s0 + len(kick))
        out[s0:e] += kick[: e - s0]
        s1 = int((k + 0.5) * BEAT * SR)
        rng = np.random.default_rng(k)
        sh = np.diff(rng.standard_normal(int(0.08 * SR) + 1)) * np.exp(-np.arange(int(0.08 * SR)) / SR * 45) * 0.025
        e = min(n, s1 + len(sh))
        out[s1:e] += sh[: e - s1]
    for b0, _, _ in SCENES[1:]:
        s0 = int(b0 * BEAT * SR)
        seg = np.arange(int(1.2 * SR)) / SR
        sw = sum(np.sin(2 * np.pi * hz(m) * seg) for m in (84, 88, 91)) * np.exp(-seg * 4) * 0.03
        e = min(n, s0 + len(sw))
        out[s0:e] += sw[: e - s0]
    out = out[: int(DUR * SR)]
    fade = np.ones_like(out)
    fl = int(1.2 * SR)
    fade[-fl:] = np.linspace(1, 0, fl)
    out *= fade
    out = np.tanh(out * 1.4) / np.tanh(1.4)
    out *= 0.89 / np.max(np.abs(out))
    pcm = (out * 32767).astype("<i2")
    stereo = np.stack([pcm, pcm], axis=1)
    p = WORK / "music.wav"
    with wave.open(str(p), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(stereo.tobytes())
    return p


def render():
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    wav = music()
    poster_t = 2.3
    poster = frame(poster_t)
    poster.save(OUT / "brag.jpg", quality=90)
    silent = WORK / "video.mp4"
    proc = subprocess.Popen([ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                             "-pix_fmt", "yuv420p", str(silent)], stdin=subprocess.PIPE)
    for i in range(N):
        im = poster if i == 0 else frame(i / FPS)
        proc.stdin.write(im.tobytes())
        if i % 60 == 0:
            print(f"frame {i}/{N}", flush=True)
    proc.stdin.close()
    proc.wait()
    subprocess.run([ff, "-y", "-loglevel", "error", "-i", str(silent), "-i", str(wav), "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(OUT / "brag.mp4")], check=True)
    print("done", OUT / "brag.mp4")


def stills():
    d = WORK / "stills"
    d.mkdir(exist_ok=True)
    times = []
    for b0, b1, _ in SCENES:
        times += [b0 * BEAT + 2 / FPS, b0 * BEAT + 0.3, (b1 * BEAT) - 0.05]
    for t in times:
        frame(min(t, DUR - 1 / FPS)).resize((360, 640)).save(d / f"t{t:05.2f}.jpg", quality=80)
    print(len(times), "stills in", d)


if __name__ == "__main__":
    stills() if "--stills" in sys.argv else render()
