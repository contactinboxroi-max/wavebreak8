"""The code studio: shared tools for the brand Reels, which are cut on this computer at no cost (2026-11-14).

A Reel is a list of parts (a clip, a still with a slow push, words in the plain style a phone app writes them),
drawn one 1080 x 1920 frame at a time and written with a sound track: a stretch of licensed music
(reels/music/README.md) plus small sounds made here. Each brand's Reel lives in its own reel_*.py beside this
file and calls sequence() and render(). Nothing here posts anything.

    python brand/reels/reel_<brand>.py            the film and a sheet of eight of its frames
    python brand/reels/reel_<brand>.py --sheet    only the sheet (seconds, to look before a long render)
"""
import re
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




def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3




def layer():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)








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


LOUD = -21.0     # the loudness a film is set to, in LUFS. Owner picked -21 by ear on 2026-11-20 (from -19, -21, -23); was -14, "too loud"


def loudness(path):
    """How loud a sound or video file is, by ffmpeg's own meter (EBU R128): (LUFS over the whole file, highest
    true peak in dBFS). A measurement, not an ear. A file that is all silence reads (-70.0, -70.0)."""
    e = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-nostats", "-i", str(path), "-vn", "-af",
                        "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8",
                       errors="replace").stderr
    if "Summary:" not in e:          # a file with no sound at all (a render from another tool): silence, not a crash
        return -70.0, -70.0
    tail = e[e.rfind("Summary:"):]
    num = lambda label: float(re.search(label + r"\s+(-?[\d.]+|-inf)", tail).group(1).replace("-inf", "-70"))
    return num(r"I:"), num(r"Peak:")


def render(mp4, seconds, frame, sound, sheet_at):
    """Draw every frame, add the sound, write the film and a sheet of eight of its frames. The sound is set to
    LOUD by one fixed gain (no pumping), with a limiter that holds the peaks near -2 dB (the AAC coding then adds up to a decibel)."""
    mp4 = Path(mp4)
    OUTSIDE.clear()                  # filled by caption() and tag() while the frames are drawn; check() reads it
    mp4.parent.mkdir(parents=True, exist_ok=True)
    only_sheet = "--sheet" in sys.argv
    shots, ff, wav = {}, None, mp4.with_suffix(".wav")
    rate = min(8000, int(64000 / seconds))
    if not only_sheet:
        sf.write(wav, sound.wave(), SR)
        gain = min(30.0, LOUD - loudness(wav)[0])          # a film with no sound at all is not turned up into hiss
        ff = subprocess.Popen(
            [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-pix_fmt", "yuv420p",
             # the best picture that still fits Instagram's web upload (10 MB): the rate cap gives about 8 MB of video
             "-crf", "18", "-maxrate", f"{rate}k", "-bufsize", f"{2 * rate}k", "-preset", "medium",
             "-af", f"volume={gain:.2f}dB,alimiter=limit=0.78:level=disabled:attack=2:release=60",
             "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(mp4)], stdin=subprocess.PIPE)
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
        # The AAC coding can push a peak past the limiter's ceiling (one film of 49 came out at -0.6 dB). If the
        # film's own meter reads over -1 dB, the sound alone is coded again with the ceiling lowered by that much;
        # the picture is copied, not drawn again.
        limit = 0.78
        for _ in range(3):
            peak = loudness(mp4)[1]
            if peak <= -1.0:
                break
            limit *= 10 ** (-(peak + 1.3) / 20)
            fixed = mp4.with_suffix(".fixed.mp4")
            subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-i", str(mp4), "-i", str(wav),
                            "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                            "-af", f"volume={gain:.2f}dB,alimiter=limit={limit:.3f}:level=disabled:attack=2:release=60",
                            "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(fixed)], check=True)
            fixed.replace(mp4)
        wav.unlink()
    sheet = Image.new("RGB", (4 * 280 + 10, 2 * 490 + 10), "white")
    for k, at in enumerate(sheet_at):
        sheet.paste(shots[at], (10 + (k % 4) * 280, 10 + (k // 4) * 490))
    sheet.save(mp4.with_name(mp4.stem + "-sheet.jpg"), quality=88)
    peak = float(np.abs(sound.out).max())
    print(mp4.name, "sheet only" if only_sheet else f"{mp4.stat().st_size / 1e6:.2f} MB", f"| sound peak {peak:.2f}")


def check(mp4, cuts=None):
    """The technical check a film must pass before anyone looks at it: a list of problems, empty when it passes.
    Written after the owner saw "blips" in a film (2026-11-15): a frame repeated after a cut, and a tenth of a
    second of the wrong shot at a cut. cuts: the planned cut times in seconds; a jump anywhere else is a problem."""
    mp4 = Path(mp4)
    raw = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-loglevel", "error", "-i", str(mp4), "-vf", "scale=180:320",
                          "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 320, 180).astype(np.int16)
    d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))        # d[i - 1]: how much frame i differs from the one before
    seconds, mb, out = len(fr) / FPS, mp4.stat().st_size / 1e6, []
    still = [i + 1 for i, x in enumerate(d) if x < 0.05]
    if still:
        out.append(f"{len(still)} repeated frame(s), first at {still[0] / FPS:.2f} s")
    # ponytail: one fixed threshold, set on the mask films (cuts measured 60 to 89, the fastest move inside a shot 40);
    # a film with wilder motion may need the neighbouring frames compared instead
    jumps = [(i + 1) / FPS for i, x in enumerate(d) if x > 48]
    if cuts is None:
        out += [f"two jumps {b - a:.2f} s apart at {a:.2f} s: a shot too short to see" for a, b in zip(jumps, jumps[1:]) if b - a < 0.2]
    else:
        out += [f"a jump at {j:.2f} s that is not a planned cut" for j in jumps if all(abs(j - c) > 1.5 / FPS for c in cuts)]
        # A planned cut between two shots that look like ONE shot (owner on lift-crew, 2026-11-22: "transition between
        # these two frames is inconsistnet": two clips made from the same first picture, cut together, so the hut
        # stayed and a man behind jumped from bent over to standing). Such a cut steps too little to be a cut (24.9
        # there; real cuts 51 to 122) and far more than the motion round it, with the picture alike on both sides
        # (0.78 there; real cuts under 0.7, a punch-in to a closer window 0.52). A seamless join steps like its
        # neighbours and passes.
        for c in cuts:
            i = round(c * FPS)
            if 1 <= i < len(fr):
                near = np.concatenate([d[max(0, i - 9):i - 1], d[i:i + 8]])
                a, b = fr[i - 1] - fr[i - 1].mean(), fr[i] - fr[i].mean()
                alike = float((a * b).sum() / np.sqrt(float((a * a).sum()) * float((b * b).sum()) + 1e-9))
                if len(near) and 12 < d[i - 1] <= 48 and d[i - 1] > 4 * np.median(near) and alike > 0.7:
                    out.append(f"the cut at {c:.2f} s joins two shots that look like one shot and the picture jumps "
                               f"(step {d[i - 1]:.0f}, alike {alike:.2f}): make it one clip, or a plain cut to another view")
    if not 4 <= seconds <= 20:
        out.append(f"{seconds:.1f} s long (4 to 20 wanted)")
    if mb >= 10:
        out.append(f"{mb:.2f} MB (Instagram's web upload takes under 10)")
    if OUTSIDE:
        out.append("words outside the safe zone (studio.SAFE): " + "; ".join(sorted(OUTSIDE)[:4]))
    return out + check_sound(mp4)


def check_sound(mp4):
    """The sound's part of the check, added 2026-11-15 because nobody here can hear a film: a list of problems,
    empty when it passes. It measures; it does not judge taste. Loudness within 2 of LOUD, peaks under -1 dB (a
    louder peak can crackle once Instagram re-encodes it), and no half second of dead silence inside the film."""
    lufs, peak = loudness(mp4)
    out = []
    if abs(lufs - LOUD) > 2:
        out.append(f"sound at {lufs:.1f} LUFS ({LOUD:.0f} wanted, within 2)")
    if peak > -1.0:
        out.append(f"sound peaks at {peak:.1f} dB (under -1 wanted): it may crackle")
    raw = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-loglevel", "error", "-i", str(mp4), "-vn", "-ac", "1", "-ar",
                          "8000", "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    step = 800                                               # a tenth of a second
    quiet = [np.sqrt(np.mean(x[i:i + step] ** 2)) < 1e-4 for i in range(0, len(x) - step - 4000, step)]  # the fade at the very end may be silent
    run = best = 0
    for q in quiet:
        run = run + 1 if q else 0
        best = max(best, run)
    if best >= 5:
        out.append(f"{best / 10:.1f} s of dead silence inside the film")
    return out


# ---- cutting real footage (added the same night): clips, stills, captions in Instagram's own plain style ----

EMOJI = "seguiemj.ttf"   # Windows' own emoji font, drawn in color


class Clip:
    """A stretch of a video file as 1080 x 1920 frames, read through ffmpeg as the film is drawn.
    fx, fy say where the 9:16 window sits on a wider or taller picture (0 to 1), zoom tightens it,
    look is an optional ffmpeg colour filter (for example a dim evening grade)."""

    def __init__(self, path, start=0.0, fx=0.5, fy=0.5, zoom=1.0, look="", speed=1.0):
        self.path, self.start, self.speed = str(path), start, speed
        w = f"min(iw,ih*9/16)/{zoom}"
        self.vf = (f"crop=w='{w}':h='{w}*16/9':x='(iw-ow)*{fx}':y='(ih-oh)*{fy}',scale={W}:{H},"
                   + (f"setpts=PTS/{speed}," if speed != 1.0 else "") + (look + "," if look else "") + f"fps={FPS}")
        self.pipe, self.index, self.last = None, 0, None

    def _open(self, index):
        if self.pipe:
            self.pipe.kill()
        self.pipe = subprocess.Popen(
            # The seek lands a thousandth of a second early and frames pass through untouched: a seek rounded to just
            # past a frame made ffmpeg start one frame late and fill the gap by repeating it, a stutter after a cut.
            [imageio_ffmpeg.get_ffmpeg_exe(), "-loglevel", "error",
             "-ss", f"{max(0.0, self.start + index / FPS * self.speed - 0.001):.4f}", "-i", self.path, "-vf", self.vf,
             "-an", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.index = index

    def at(self, t):
        want = int(round(t * FPS))
        if self.pipe is None or want < self.index:
            self._open(want)
        while self.index <= want:
            raw = self.pipe.stdout.read(W * H * 3)
            if len(raw) < W * H * 3:
                break          # past the end of the file: hold the last frame
            self.last = np.frombuffer(raw, np.uint8).reshape(H, W, 3)
            self.index += 1
        return self.last


class Still:
    """A picture as a moving shot: a slow push from zoom z0 to z1 around a point (0 to 1 of the picture)."""

    def __init__(self, path, z0=1.0, z1=1.08, cx=0.5, cy=0.5, seconds=3.0, box=None, zx=None, zy=None):
        im = Image.open(path).convert("RGB")
        if box:
            im = im.crop(box)
        s = max(W / im.width, H / im.height)
        im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
        left, top = int((im.width - W) * cx), int((im.height - H) * cy)
        self.im = np.asarray(im.crop((left, top, left + W, top + H)))
        self.z0, self.z1, self.seconds = z0, z1, seconds
        self.cx, self.cy = (cx if zx is None else zx), (cy if zy is None else zy)   # the point the push closes in on

    def at(self, t):
        import cv2
        z = self.z0 + (self.z1 - self.z0) * min(max(t / self.seconds, 0), 1)
        m = cv2.getRotationMatrix2D((W * self.cx, H * self.cy), 0, z)
        return cv2.warpAffine(self.im, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def _runs(text):
    """Split a caption into plain words and emoji, because they need different fonts."""
    out, cur, emo = [], "", None
    for ch in text:
        e = ord(ch) > 0x2190 and ch not in "\u2018\u2019\u201c\u201d"
        if emo is None or e == emo:
            cur += ch
        else:
            out.append((cur, emo))
            cur = ch
        emo = e
    return out + [(cur, emo)] if cur else out


# Where words can be read on a phone (left, top, right, bottom), measured on the owner's screenshots of gta-skip,
# 2026-11-20: a tall phone fills its screen with the film and cuts about 97 px off each side; Instagram's back
# arrow covers the top corners; from about y 1350 down, the "Add a thought" bubble, the account name and the
# caption cover the film. Every word a film draws must sit inside; render() lists any that do not.
SAFE = (120, 100, W - 120, 1320)    # top 100: Instagram covers only the corners up there (back arrow, +)
OUTSIDE = set()


def _note(text, x0, y0, x1, y1):
    if x0 < SAFE[0] or y0 < SAFE[1] or x1 > SAFE[2] or y1 > SAFE[3]:
        OUTSIDE.add(f"{text.strip()[:30]!r} at y {round(y0)}")


def caption(over, text, y, size=64, fill=(255, 255, 255), name="Inter-SemiBold.otf", alpha=1.0, x=None, edge=True, upto=None):
    """Words the way a phone app writes them on a video: white, a soft dark edge, emoji in color. edge=False draws
    the words alone, for dark words on a plain light band. upto: draw only that many words (an emoji counts as
    one), each in the place it has in the whole line, so a line can land word by word without moving."""
    d = ImageDraw.Draw(over)
    while True:
        runs = [(s, font(EMOJI if e else name, int(size * 0.92) if e else size), e) for s, e in _runs(text)]
        total = sum(d.textlength(s, font=f) for s, f, _ in runs)
        if total <= SAFE[2] - SAFE[0] or size <= 30:
            break
        size -= 2
    px = (W - total) / 2 if x is None else x
    if alpha > 0 and text.strip():
        _note(text, px, y, px + total, y + size * 1.15)
    a = int(255 * min(max(alpha, 0), 1))
    seen = 0
    for run, f, e in runs:
        for s in [run] if e else re.findall(r"\S+|\s+", run):
            seen += not s.isspace()
            if upto is not None and seen > upto:
                pass
            elif e:
                d.text((px, y + size * 0.06), s, font=f, embedded_color=True)
            elif not edge:
                d.text((px, y), s, font=f, fill=tuple(fill) + (a,))
            else:
                w = max(4, size // 11)         # a firm dark edge, so white words read on snow and on paper alike
                d.text((px, y + 3), s, font=f, fill=(0, 0, 0, int(a * 0.5)), stroke_width=w + 2, stroke_fill=(0, 0, 0, int(a * 0.28)))
                d.text((px, y), s, font=f, fill=tuple(fill) + (a,), stroke_width=w, stroke_fill=(0, 0, 0, int(a * 0.82)))
            px += d.textlength(s, font=f)


def tag(over, text, y=1280, x=SAFE[0], size=30):
    """A small honest label in the corner: what kind of footage this is. It sits at the foot of the safe zone."""
    d = ImageDraw.Draw(over)
    f = font("Inter-Regular.otf", size - 4)
    _note(text, x, y, x + d.textlength(text, font=f), y + size)
    d.text((x, y), text, font=f, fill=(255, 255, 255, 215), stroke_width=2, stroke_fill=(0, 0, 0, 150))


def music(sound, path, at=0.0, start=0.0, seconds=None, vol=0.5, fade_in=0.3, fade_out=1.5, level=None):
    """Lay a stretch of a sound file under the made sounds: music (licences: reels/music/README.md), a sound
    effect (reels/sfx/README.md) or a scene's own sound. level: instead of vol, how loud the stretch should sit,
    as its average level in dB (music about -20, a scene's own wind and voices about -27 under music)."""
    seconds = seconds or (sound.out.size / SR - at)
    raw = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-loglevel", "error", "-ss", str(start), "-t", str(seconds),
                          "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64)
    if level is not None:
        vol = min(40.0, 10 ** (level / 20) / (np.sqrt(np.mean(x ** 2)) + 1e-9))    # a silent stretch is not turned into hiss
    t = np.arange(x.size) / SR
    x = x * np.clip(t / fade_in, 0, 1) * np.clip((x.size / SR - t) / fade_out, 0, 1) * vol
    sound._add(at, x)


def sequence(parts):
    """A film as a list of (seconds, draw) parts. draw(local_t, over) returns the picture and may write on `over`.
    Returns the frame function, each part's start time, and the total length."""
    starts, total = [], 0.0
    for seconds, _ in parts:
        starts.append(total)
        total += seconds

    def frame(t):
        k = max(i for i, s in enumerate(starts) if s <= t + 1e-6)
        over, _ = layer()
        pic = parts[k][1](t - starts[k], over)
        return flatten(pic if pic.dtype != np.uint8 else pic.astype(np.float32) / 255, over)

    return frame, starts, total
