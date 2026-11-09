"""The second black card necklace ads: 3 opening lines on one body, as 3 videos and 3 still pictures
(docs/next-ad-research-2026-11-09.md; owner "yes 3 lines" and "Yes, build them", 2026-11-09).

4:5 (1080x1350), because the feeds bring the clicks (meta_ad.py read, 2026-11-09: Facebook and Instagram feed
113 of 162 link clicks). Everything shown is our own listing photo `kit images/black_card_neck_hand.png`
(start_4x5.png: cropped to 1440 wide and 200 px of its own plain marble mirrored on top, no AI). The first
seconds are that photo animated by Kling (Higgsfield), checked frame by frame; the card is then read from the
real photo itself by a moving crop, so every printed word on screen is the real one (charter goal 7).
The voice is ElevenLabs Roger (owner "Roger", 2026-11-09, picked by ear from 5 samples; Liam, the first ads' voice, is
listed as a young social media voice and the hearing tool rated him 40% robotic against Roger's 21%).

    python reels/ads/make_black_card_v2.py <take.mp4> [from_second]   all 3 videos and all 3 stills
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(Path(__file__).parent))
import compose_video as C  # noqa: E402
import make_black_card_ad as M  # noqa: E402   the card's lines and the deadline

D = REPO / "reels" / "ads" / "black-card-v2"
W, H, FPS, SR = 1080, 1350, 24, 44100
START = Image.open(D / "start_4x5.png").convert("RGB")          # 1440x1800, the real photo
S = START.width / W
OPEN = ["Girl dads: the words you never say out loud.", "A letter to my daughter, in a box.",
        "I'm not good at saying it. So I put it on a card."]
NAMES = ["girl-dads", "letter", "not-good"]
BREAKS = {OPEN[0]: ["Girl dads:", "the words you never", "say out loud."], OPEN[1]: ["A letter to my daughter,", "in a box."],
          OPEN[2]: ["I'm not good at saying it.", "So I put it on a card."]}   # break at the sense, not the width
VOICE = {"id": "CwhRBWXzGAHq8TQ4Fs17", "settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.25,
                                                      "use_speaker_boost": True}}   # Roger, as in the sample heard
OPEN_JOB = {"voice": {**VOICE, "lines": OPEN}}
# The card lines read, from the first ad's paid voice files (make_black_card_ad.LINES): To my daughter; braver,
# stronger, smarter; the promise; Love, Dad. Two lines are left out to keep the ad near 20 s; every word read is on
# the card. Each line has the crop it is read over, in start_4x5 pixels (centre x, centre y, width), by eye 2026-11-09.
# Each line glides from its first crop to its second while it is read, so the camera never rests (a still
# camera reads as a slideshow, docs/ai-ads-findings-2026-11-09.md point 5).
# The paragraph's lines run 415 to 1113 px wide, so its crops stay 730 or wider: no word read is ever cut.
CARD = [(2, (668, 700, 600), (668, 690, 520)), (5, (764, 1120, 800), (764, 1080, 730)),
        (6, (764, 1150, 730), (764, 1185, 800)), (7, (830, 1230, 520), (830, 1232, 420))]
CARD_JOB = {"voice": {**VOICE, "lines": [M.LINES[i] for i, _, _ in CARD]}}
FULL = (START.width / 2, START.height / 2, START.width)
GAP = 0.3
END = 2.8


def font(size):
    return ImageFont.truetype(str(REPO / "brand" / "fonts" / "Inter-SemiBold.otf"), size)


def caption(im, text, size=60, y=46):
    """The opening line in white boxes on the plain marble at the top."""
    d = ImageDraw.Draw(im)
    f = font(size)
    for ln in BREAKS.get(text) or M.wrap(d, text, f, W - 200):
        x0, y0, x1, y1 = d.textbbox((0, 0), ln, font=f)
        d.rounded_rectangle(((W - (x1 - x0)) // 2 - 30, y - 16, (W + (x1 - x0)) // 2 + 30, y + (y1 - y0) + 26), 16,
                            fill=(255, 255, 255))
        d.text(((W - (x1 - x0)) // 2 - x0, y - y0 + 5), ln, font=f, fill=(20, 20, 20))
        y += (y1 - y0) + 52
    return im


def price_bar(im, end=False):
    d = ImageDraw.Draw(im, "RGBA")
    rows = [("$34.99", 76, (231, 196, 108)), ("Free US shipping. 30 day full refund.", 38, (255, 255, 255)),
            (f"Order by {M.ORDER_BY} for Christmas", 38, (255, 255, 255))] if end else \
        [("$34.99  |  Free US shipping  |  30 day full refund", 36, (255, 255, 255))]
    hgt = sum(s + 22 for _, s, _ in rows) + 40
    d.rectangle((0, H - hgt, W, H), fill=(14, 14, 14, 228))
    y = H - hgt + 26
    for text, size, col in rows:
        f = font(size)
        x0, y0, x1, y1 = d.textbbox((0, 0), text, font=f)
        d.text(((W - (x1 - x0)) // 2 - x0, y - y0), text, font=f, fill=col)
        y += size + 22
    return im


def view(box):
    """The real photo cropped at 4:5 around (centre x, centre y, width), scaled to the frame."""
    cx, cy, w = box
    h = w * 5 / 4
    x, y = min(max(cx - w / 2, 0), START.width - w), min(max(cy - h / 2, 0), START.height - h)
    return START.resize((W, H), Image.LANCZOS, box=(x, y, x + w, y + h))


def ease(a, b, t):
    t = t * t * (3 - 2 * t)
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def take_frames(path, a, n):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(a), "-i", str(path), "-frames:v", str(n),
                          "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return [Image.frombuffer("RGB", (W, H), raw[i:i + W * H * 3]) for i in range(0, len(raw), W * H * 3)]


def voice(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(float)
    on = np.where(np.abs(x) > 0.02 * np.abs(x).max())[0]
    return x[on[0]:on[-1]]


MUSIC = REPO / "reels" / "music" / "mixkit-wedding-01-657.mp3"   # owner "Wedding 01"; licence: reels/music/README.md


def music(seconds):
    """The track's first `seconds`, at the level the composed piano had, faded in and out. The composed piano scored
    84% "flat robotic" on hear.py and pulled Roger down in the mix; this track scores 97% "soft piano"."""
    x = voice_raw(MUSIC)[:int(seconds * SR)]
    x = np.pad(x, (0, max(0, int(seconds * SR) - len(x))))
    n = len(x)
    fade = np.minimum(1, np.arange(n) / (SR * 0.5)) * np.minimum(1, (n - np.arange(n)) / (SR * 2.0))
    return x * fade * 0.32 / (np.abs(x).max() + 1e-9)


def voice_raw(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(float)


def video(k, take, t0):
    opening = voice(C._voice_file(OPEN_JOB, k))
    card = [voice(C._voice_file(CARD_JOB, j)) for j in range(len(CARD))]
    t_open = max(3.0, len(opening) / SR + 0.6)
    frames, cues = [], [(0.25, opening)]
    # 1. The animated photo under the opening line, with the AI note.
    for im in take_frames(take, t0, int(t_open * FPS)):
        im = caption(im, OPEN[k])
        ImageDraw.Draw(im).text((24, H - 50), "AI-animated photo", font=font(28), fill=(255, 255, 255))
        frames.append(im)
    # 2. The card read from the real photo: the crop glides to each line as it is read.
    prev = FULL
    for (i, box, last), x in zip(CARD, card):
        cues.append((len(frames) / FPS + 0.15, x))
        n = int((len(x) / SR + GAP + 0.15) * FPS)
        move = min(n, int(0.7 * FPS))
        for j in range(n):
            b = ease(prev, box, j / move) if j < move else ease(box, last, (j - move) / max(1, n - move))
            frames.append(view(b))
        prev = last
    # 3. The end card on the whole real photo.
    end = price_bar(view(FULL), end=True)
    frames += [end] * int(END * FPS)
    total = len(frames) / FPS
    n = int(total * SR)
    vo = np.zeros(n)
    for at, x in cues:
        x = x * 0.75 / (np.abs(x).max() + 1e-9)
        a0 = int(at * SR)
        vo[a0:a0 + len(x)] += x[:n - a0]
    w = np.hanning(int(SR * 0.4))
    talking = np.clip(np.convolve((np.abs(vo) > 0.01).astype(float), w / w.sum(), "same") * 3, 0, 1)
    audio = np.clip(music(total)[:n] * (1 - 0.5 * talking) + vo, -1, 1)
    wav = D / "_audio.f32"
    wav.write_bytes(audio.astype(np.float32).tobytes())
    out = D / f"black-card-v2-{NAMES[k]}.mp4"
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", str(wav),
                          "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                          "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-ar", "48000", "-movflags", "+faststart",
                          "-shortest", str(out)], stdin=subprocess.PIPE)
    for im in frames:
        p.stdin.write(im.tobytes())
    p.stdin.close()
    p.wait()
    frames[int(0.6 * FPS)].save(out.with_suffix(".thumb.jpg"), quality=90)
    print(f"{out.name}: {total:.1f} s")


def still(k):
    out = D / f"black-card-v2-{NAMES[k]}.jpg"
    price_bar(caption(view(FULL), OPEN[k], size=64, y=50)).save(out, quality=92)
    print(out.name)


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv(REPO / ".env")
    print(f"voice: {C.make_voice(OPEN_JOB) + C.make_voice(CARD_JOB)} ElevenLabs characters spent")
    for k in range(3):
        still(k)
        video(k, sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 0.0)
