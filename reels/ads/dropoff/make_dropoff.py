"""Assemble "The drop-off" (docs/black-card-two-scripts-2026-11-09.md, Script 2) at 4:5 for the feeds.

AI shots (shots/*_t<take>.mp4, 9:16 720x1280) are scaled and centre-cropped to 1080x1350 and labelled "AI-made scene".
The card is only ever read on the real listing photo: the moving crops and Roger's recorded card lines come from
make_black_card_v2. Wedding 01 runs under everything and dips under speech; the Seedance shots keep their own
dialogue and room sound.

    python reels/ads/dropoff/make_dropoff.py [line 0-2] [--take N]     line = which approved opening line (default 0)
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import ImageDraw

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "reels" / "ads"))
import make_black_card_v2 as V  # noqa: E402

D = Path(__file__).parent
W, H, FPS, SR = V.W, V.H, V.FPS, V.SR
# (shot, seconds used from its start, keep its own sound)
PLAN = [("s1_truck", 3.0, False), ("s2_stairs", 5.0, True), ("s3_door", 5.0, True), ("s4_glovebox", 3.5, False),
        ("s5_doormat", 3.0, False), ("CARD", None, None), ("s6_reading", 4.0, False), ("s7_phone", 5.0, True)]
END = 3.0


def label(im, text=None):
    d = ImageDraw.Draw(im)
    d.text((24, H - 50), "AI-made scene", font=V.font(28), fill=(255, 255, 255))
    return V.caption(im, text) if text else im


def clip_frames(path, seconds):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-t", str(seconds), "-vf",
                          f"scale={W}:-2,crop={W}:{H},fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    from PIL import Image
    n = W * H * 3
    return [Image.frombuffer("RGB", (W, H), raw[i:i + n]) for i in range(0, len(raw) - n + 1, n)]


def clip_audio(path, seconds):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-t", str(seconds), "-f", "f32le", "-ac", "1",
                          "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(float)


def main(line=0, take=1):
    frames, speech = [], np.zeros(SR * 60)
    for name, secs, own in PLAN:
        t0 = len(frames) / FPS
        if name == "CARD":
            for (i, box, last), j in zip(V.CARD[:2], range(2)):
                x = V.voice(V.C._voice_file(V.CARD_JOB, j))
                a = int((len(frames) / FPS + 0.15) * SR)
                speech[a:a + len(x)] += x * 0.75 / (np.abs(x).max() + 1e-9)
                n = int((len(x) / SR + V.GAP + 0.15) * FPS)
                move = min(n, int(0.7 * FPS))
                prev = V.FULL if j == 0 else V.CARD[0][2]
                for k in range(n):
                    b = V.ease(prev, box, k / move) if k < move else V.ease(box, last, (k - move) / max(1, n - move))
                    frames.append(V.view(b))
            continue
        path = D / "shots" / f"{name}_t{take}.mp4"
        fr = clip_frames(path, secs)
        frames += [label(f, V.OPEN[line] if name == "s1_truck" else None) for f in fr]
        if own:
            x = clip_audio(path, secs)
            x = x * 0.75 / (np.abs(x).max() + 1e-9)   # Seedance speech came out quieter than Roger and was masked
            a = int(t0 * SR)
            speech[a:a + len(x)] += x
    frames += [V.price_bar(V.view(V.FULL), end=True)] * int(END * FPS)
    total = len(frames) / FPS
    n = int(total * SR)
    speech = speech[:n]
    w = np.hanning(int(SR * 0.4))
    talking = np.clip(np.convolve((np.abs(speech) > 0.01).astype(float), w / w.sum(), "same") * 3, 0, 1)
    audio = np.clip(V.music(total)[:n] * (1 - 0.6 * talking) + speech, -1, 1)
    wav = D / "_audio.f32"
    wav.write_bytes(audio.astype(np.float32).tobytes())
    out = D / f"dropoff-{V.NAMES[line]}.mp4"
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", str(wav),
                          "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                          "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-ar", "48000", "-movflags", "+faststart",
                          "-shortest", str(out)], stdin=subprocess.PIPE)
    for im in frames:
        p.stdin.write(im.tobytes())
    p.stdin.close()
    p.wait()
    print(f"{out.name}: {total:.1f} s")


if __name__ == "__main__":
    a = sys.argv[1:]
    take = int(a.pop(a.index("--take") + 1)) if "--take" in a else 1
    rest = [x for x in a if x != "--take"]
    main(int(rest[0]) if rest else 0, take)
