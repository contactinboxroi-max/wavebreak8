"""A sample Reel made only with code on this computer, at no cost (draft for the owner's eye, 2026-11-14).

"The light turns on": the (AI-made) knitting picture sits in the dark, a click, the two lamps come on
and the light spreads over the stitches, then the brand's number counts up. Every frame is drawn here
with numpy, OpenCV and Pillow; the sound (a click, a soft chord, three bell notes) is made here too,
so there is no music licence to keep. Nothing is posted by this script.

The number is the one on the brand's draft page: 188 of the light's 200 newest ratings at the supplier
were 5 stars, read 2026-11-14 (docs/brands-2026-11-14.md).

Run: python brand/reels/light_on.py   (writes brand/reels/evening-stitch/light-on.mp4 and a frame sheet)
"""
import subprocess
from pathlib import Path

import cv2
import imageio_ffmpeg
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
REPO = HERE.parent.parent
PIC = REPO / "brand/drafts/evening-stitch/img/hands.jpg"
FONTS = REPO / "brand/fonts"
OUT = HERE / "evening-stitch"

W, H, FPS, SECONDS = 1080, 1920, 30, 10
PIC_Y = 250                    # top of the 1080 square picture on the tall frame
T_ON, T_CARD = 2.8, 6.6        # the click, and the start of the number card
LAMPS = [(420, 115), (678, 120)]  # the two lamp heads, in the 1080 picture
GLOW, CREAM, SOFT = (232, 163, 61), (250, 246, 238), (138, 147, 168)
NAVY_TOP, NAVY_BOTTOM = np.array([20, 27, 46]) / 255, np.array([31, 42, 68]) / 255
SHEET_AT = [0.4, 1.9, 2.84, 3.15, 4.2, 5.8, 7.4, 9.6]


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


SERIF, SANS, SANS_B = "DMSerifDisplay-Regular.ttf", "Inter-Regular.otf", "Inter-SemiBold.otf"


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def power(t):
    """How far on the lamps are: a short flicker at the click, then a smooth rise."""
    x = t - T_ON
    if x < 0:
        return 0.0
    if x < 0.07:
        return 0.55
    if x < 0.14:
        return 0.12
    return 0.12 + 0.88 * ease((x - 0.14) / 1.1)


BASE = np.asarray(Image.open(PIC).convert("RGB").resize((1080, 1080), Image.LANCZOS), dtype=np.float32) / 255
YY, XX = np.mgrid[0:1080, 0:1080].astype(np.float32)
MELT = np.clip(np.minimum(YY, 1079 - YY) / 150, 0, 1)[..., None]  # the picture fades into the page
ROWS = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
PAGE = NAVY_TOP * (1 - ROWS) + NAVY_BOTTOM * ROWS + np.zeros((H, W, 3), np.float32)
RNG = np.random.default_rng(8)
CARD_GLOW = np.exp(-((np.mgrid[0:H, 0:W][1] - W / 2) ** 2 + (np.mgrid[0:H, 0:W][0] - 380) ** 2)
                   / (2 * 520.0 ** 2)).astype(np.float32)[..., None]
MOTES = RNG.uniform([180, 160, 2, 0.15, 0], [900, 900, 5, 0.5, 6.28], (40, 5))  # x, y, size, strength, phase


def picture(t):
    """The picture at time t: slow push in, dark until the click, then lit from the two lamps outward."""
    zoom = 1 + 0.08 * min(t / T_CARD, 1)
    m = cv2.getRotationMatrix2D((540, 470), 0, zoom)
    pic = cv2.warpAffine(BASE, m, (1080, 1080), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    p = power(t)
    near = np.zeros((1080, 1080), np.float32)
    for x, y in LAMPS:
        lx, ly = m @ np.array([x, y, 1.0])
        near += np.exp(-((XX - lx) ** 2 + (YY - ly) ** 2) / (2 * 320.0 ** 2))
    near = np.clip(near, 0, 1)
    lit = (p * (near + (1 - near) * p * p))[..., None]
    grey = pic.mean(axis=2, keepdims=True)
    dark = (0.35 * pic + 0.65 * grey) * 0.15 * np.array([0.75, 0.86, 1.18], np.float32)
    out = dark + (pic - dark) * lit
    if p > 0:  # dust in the light
        layer = np.zeros((1080, 1080), np.float32)
        for x, y, size, strength, phase in MOTES:
            cx = x + 14 * np.sin(phase + t * 0.7)
            cy = (y - 16 * t) % 900 + 100
            cv2.circle(layer, (int(cx), int(cy)), int(size), float(strength), -1, cv2.LINE_AA)
        layer = cv2.GaussianBlur(layer, (0, 0), 2.2)[..., None]
        out = out + layer * lit * np.array([1.0, 0.82, 0.55], np.float32) * 0.5
    return out, p


def text(d, words, f, y, fill, alpha, dy=0, x=None):
    w = d.textlength(words, font=f)
    d.text(((W - w) / 2 if x is None else x, y + dy), words, font=f, fill=fill + (int(255 * alpha),))


def fade(t, start, stop=None, rise=0.4):
    """Opacity and a small upward slide for a line that comes in at `start` and leaves at `stop`."""
    a = ease((t - start) / rise)
    if stop is not None:
        a *= 1 - ease((t - stop) / 0.25)
    return a, int(22 * (1 - ease((t - start) / rise)))


def star(d, cx, cy, r, fill):
    pts = []
    for i in range(10):
        ang = -np.pi / 2 + i * np.pi / 5
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * np.cos(ang), cy + rr * np.sin(ang)))
    d.polygon(pts, fill=fill)


def frame(t):
    pic, p = picture(min(t, T_CARD + 0.6))
    page = PAGE * (0.25 + 0.75 * p)
    page[PIC_Y:PIC_Y + 1080] = page[PIC_Y:PIC_Y + 1080] * (1 - MELT) + pic * MELT
    card = ease((t - T_CARD) / 0.5)
    if card > 0:  # cross to the number card: the page, with the lamps' warmth still at the top
        warm = PAGE + CARD_GLOW * np.array([0.20, 0.12, 0.02], np.float32)
        page = page * (1 - card) + warm * card
    grain = RNG.standard_normal((H // 2, W // 2, 1), dtype=np.float32) * 0.008  # light film grain
    page = page + grain.repeat(2, axis=0).repeat(2, axis=1)
    im = Image.fromarray((np.clip(page, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(over)

    if t < T_ON:  # in the dark: the hook, readable from the first frame
        a, dy = fade(t, -0.3)
        text(d, "Dark yarn.", font(SERIF, 124), 620, CREAM, a, dy)
        text(d, "Dim room.", font(SERIF, 124), 770, CREAM, a, dy)
        a, dy = fade(t, 1.2)
        text(d, "Where did that stitch go?", font(SANS, 54), 990, SOFT, a, dy)
    if T_ON + 0.5 < t < T_CARD + 0.5:  # in the light: the answer
        a, dy = fade(t, T_ON + 0.6, T_CARD)
        text(d, "There it is.", font(SERIF, 104), 1340, GLOW, a, dy)
        a, dy = fade(t, T_ON + 1.5, T_CARD)
        text(d, "A small light you wear round your neck.", font(SANS, 46), 1472, CREAM, a, dy)
    if t < T_CARD + 0.5:
        text(d, "AI-made picture", font(SANS, 28), 196, SOFT, 0.8 * (1 - card), x=60)
    if card > 0:
        x = t - T_CARD - 0.4
        n = int(round(188 * ease(x / 1.1)))
        a, dy = fade(t, T_CARD + 0.3)
        text(d, str(n), font(SERIF, 380), 420, GLOW, a, dy)
        a, dy = fade(t, T_CARD + 0.9)
        text(d, "of this light's 200 newest", font(SERIF, 72), 880, CREAM, a, dy)
        text(d, "buyer ratings are 5 stars.", font(SERIF, 72), 970, CREAM, a, dy)
        for i in range(5):
            a, _ = fade(t, T_CARD + 1.5 + i * 0.12, rise=0.25)
            if a > 0:
                star(d, W / 2 + (i - 2) * 96, 1150, 36 * (0.6 + 0.4 * a), GLOW + (int(255 * a),))
        a, dy = fade(t, T_CARD + 2.2)
        text(d, "Evening Stitch Co.", font(SERIF, 66), 1300, CREAM, a, dy)
        text(d, "Ratings from this light's buyers at our supplier, read November 14, 2026.",
             font(SANS, 28), 1410, SOFT, a, dy)
    return np.asarray(Image.alpha_composite(im, over).convert("RGB"))


def sound():
    """A click, a soft chord that swells as the light spreads, three bell notes on the number."""
    sr = 44100
    t = np.arange(SECONDS * sr) / sr
    out = np.convolve(RNG.standard_normal(t.size), np.ones(60) / 60, "same") * 0.012  # the quiet room
    x = t - T_ON
    click = (RNG.standard_normal(t.size) * 0.5 + np.sin(2 * np.pi * 1900 * x)) * np.exp(-np.maximum(x, 0) / 0.006)
    out += np.where(x >= 0, click, 0) * 0.35
    swell = np.clip((x - 0.05) / 1.3, 0, 1) ** 2 * np.clip((SECONDS - t) / 1.2, 0, 1)
    for hz in (146.83, 220.0, 293.66, 369.99):  # D, A, D, F sharp
        tone = np.sin(2 * np.pi * hz * t) + np.sin(2 * np.pi * hz * 1.003 * t) + 0.25 * np.sin(2 * np.pi * hz * 2 * t)
        out += tone * swell * 0.035 * (1 + 0.15 * np.sin(2 * np.pi * 0.25 * t))
    for at, hz in ((T_CARD + 0.4, 739.99), (T_CARD + 0.8, 880.0), (T_CARD + 1.2, 1174.66)):
        y = t - at
        bell = (np.sin(2 * np.pi * hz * y) + 0.3 * np.sin(2 * np.pi * hz * 2.76 * y)) * np.exp(-np.maximum(y, 0) / 0.7)
        out += np.where(y >= 0, bell, 0) * 0.09
    return (out / max(1.0, np.abs(out).max() / 0.9)).astype(np.float32), sr


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    wav, mp4 = OUT / "light-on.wav", OUT / "light-on.mp4"
    audio, sr = sound()
    sf.write(wav, audio, sr)
    ff = subprocess.Popen(
        [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-pix_fmt", "yuv420p",
         "-crf", "23", "-preset", "medium", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart",
         str(mp4)], stdin=subprocess.PIPE)
    shots = {}
    for i in range(SECONDS * FPS):
        f = frame(i / FPS)
        ff.stdin.write(f.tobytes())
        for at in SHEET_AT:
            if i == int(at * FPS):
                shots[at] = Image.fromarray(f).resize((270, 480), Image.LANCZOS)
    ff.stdin.close()
    ff.wait()
    wav.unlink()
    sheet = Image.new("RGB", (4 * 280 + 10, 2 * 490 + 10), "white")
    for k, at in enumerate(SHEET_AT):
        sheet.paste(shots[at], (10 + (k % 4) * 280, 10 + (k // 4) * 490))
    sheet.save(OUT / "light-on-sheet.jpg", quality=88)
    print(mp4, round(mp4.stat().st_size / 1e6, 2), "MB")


if __name__ == "__main__":
    main()
