"""The code studio: shared tools for films drawn frame by frame on this computer, at no cost (2026-11-14).

A film is a function that returns one 1080 x 1920 picture for a time in seconds, plus a Sound made here
from sines and noise, so no film needs a paid tool or a music licence. Each brand's film lives in its
own file beside this one and calls render(). Nothing here posts anything.

    python brand/reels/<film>.py          the film and a sheet of its frames
    python brand/reels/<film>.py --sheet  only the sheet (seconds, to look before a long render)
"""
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
REPO = HERE.parent.parent
W, H, FPS, SR = 1080, 1920, 30, 44100
RNG = np.random.default_rng(8)


@lru_cache(maxsize=None)
def font(name, size):
    for root in (REPO / "brand/fonts", Path("C:/Windows/Fonts")):
        if (root / name).exists():
            return ImageFont.truetype(str(root / name), size)
    raise FileNotFoundError(name)


def fit(name, size, text, width):
    """The largest size up to `size` that keeps `text` on one line of `width`."""
    while size > 20 and font(name, size).getlength(text) > width:
        size -= 2
    return font(name, size)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def fade(t, start, stop=None, rise=0.35, fall=0.25):
    """Opacity and a small upward slide for a line that comes in at `start` and leaves at `stop`."""
    a = ease((t - start) / rise)
    if stop is not None:
        a *= 1 - ease((t - stop) / fall)
    return a, int(22 * (1 - ease((t - start) / rise)))


def layer():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def words(d, text, f, y, fill, alpha=1.0, dy=0, x=None):
    """One line, centered unless x is given."""
    if alpha <= 0:
        return
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2 if x is None else x, y + dy), text, font=f, fill=tuple(fill) + (int(255 * min(alpha, 1.0)),))


def star(d, cx, cy, r, fill):
    pts = []
    for i in range(10):
        ang = -np.pi / 2 + i * np.pi / 5
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * np.cos(ang), cy + rr * np.sin(ang)))
    d.polygon(pts, fill=fill)


def grain(page, amount=0.007):
    g = RNG.standard_normal((H // 2, W // 2, 1), dtype=np.float32) * amount
    return page + g.repeat(2, axis=0).repeat(2, axis=1)


def flatten(page, over):
    """A float picture (0 to 1) with a text layer on top, as the bytes ffmpeg wants."""
    base = Image.fromarray((np.clip(page, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    return np.asarray(Image.alpha_composite(base, over).convert("RGB"))


class Sound:
    """A sound track built from small made sounds, each added at its second."""

    def __init__(self, seconds):
        self.out = np.zeros(int(seconds * SR))

    def _add(self, at, wave):
        i = int(at * SR)
        n = min(wave.size, self.out.size - i)
        if i >= 0 and n > 0:
            self.out[i:i + n] += wave[:n]

    def tick(self, at, hz=2200.0, vol=0.07, decay=0.008):
        x = np.arange(int(0.06 * SR)) / SR
        self._add(at, (np.sin(2 * np.pi * hz * x) + 0.6 * RNG.standard_normal(x.size)) * np.exp(-x / decay) * vol)

    def thump(self, at, hz=75.0, vol=0.4, decay=0.09):
        x = np.arange(int(0.5 * SR)) / SR
        self._add(at, np.sin(2 * np.pi * hz * x * (1 + 0.8 * np.exp(-x / 0.03))) * np.exp(-x / decay) * vol)

    def bell(self, at, hz, vol=0.09, decay=0.7):
        x = np.arange(int(4 * decay * SR)) / SR
        self._add(at, (np.sin(2 * np.pi * hz * x) + 0.3 * np.sin(2 * np.pi * hz * 2.76 * x)) * np.exp(-x / decay) * vol)

    def pad(self, start, stop, notes, vol=0.03, attack=1.2, release=1.2):
        x = np.arange(int((stop - start) * SR)) / SR
        env = np.clip(x / attack, 0, 1) ** 2 * np.clip((stop - start - x) / release, 0, 1)
        wave = sum(np.sin(2 * np.pi * hz * x) + np.sin(2 * np.pi * hz * 1.003 * x) + 0.25 * np.sin(4 * np.pi * hz * x)
                   for hz in notes)
        self._add(start, wave * env * vol * (1 + 0.15 * np.sin(2 * np.pi * 0.25 * x)))

    def hiss(self, start, stop, vol=0.05, smooth=6, flutter=0.0):
        x = np.arange(int((stop - start) * SR)) / SR
        noise = np.convolve(RNG.standard_normal(x.size), np.ones(smooth) / smooth, "same")
        env = np.clip(x / 0.05, 0, 1) * np.clip((stop - start - x) / 0.08, 0, 1)
        if flutter:
            env = env * (0.55 + 0.45 * np.sin(2 * np.pi * flutter * x))
        self._add(start, noise * env * vol)

    def wave(self):
        return (self.out / max(1.0, np.abs(self.out).max() / 0.9)).astype(np.float32)


def render(mp4, seconds, frame, sound, sheet_at):
    """Draw every frame, add the sound, write the film and a sheet of eight of its frames."""
    mp4 = Path(mp4)
    mp4.parent.mkdir(parents=True, exist_ok=True)
    only_sheet = "--sheet" in sys.argv
    shots, ff, wav = {}, None, mp4.with_suffix(".wav")
    if not only_sheet:
        sf.write(wav, sound.wave(), SR)
        ff = subprocess.Popen(
            [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-pix_fmt", "yuv420p",
             "-crf", "22", "-preset", "medium", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart",
             str(mp4)], stdin=subprocess.PIPE)
    marks = {int(at * FPS): at for at in sheet_at}
    for i in (sorted(marks) if only_sheet else range(int(seconds * FPS))):
        f = frame(i / FPS)
        if ff:
            ff.stdin.write(f.tobytes())
        if i in marks:
            shots[marks[i]] = Image.fromarray(f).resize((270, 480), Image.LANCZOS)
    if ff:
        ff.stdin.close()
        ff.wait()
        wav.unlink()
    sheet = Image.new("RGB", (4 * 280 + 10, 2 * 490 + 10), "white")
    for k, at in enumerate(sheet_at):
        sheet.paste(shots[at], (10 + (k % 4) * 280, 10 + (k // 4) * 490))
    sheet.save(mp4.with_name(mp4.stem + "-sheet.jpg"), quality=88)
    peak = float(np.abs(sound.out).max())
    print(mp4.name, "sheet only" if only_sheet else f"{mp4.stat().st_size / 1e6:.2f} MB", f"| sound peak {peak:.2f}")
