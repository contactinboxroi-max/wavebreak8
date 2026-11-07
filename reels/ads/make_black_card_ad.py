"""The black card necklace ad (docs/meta-one-necklace-plan.md step 4; owner "Go with the people ad and a voice",
2026-11-07). The shape of the long-running competitor ads (docs/necklace-ad-breakdowns.md): AI people open it with a
caption in the dad's voice, a voice reads the whole card over the real box and card photos, $34.99 plainly at the end.
AI people never touch or wear the product (the AI wearing shot failed the match twice and was dropped); the product is
only ever the supplier's real photos, moved by Kling and checked frame by frame. Every AI people shot says so on screen.

Inputs in reels/ads/black-card/ (Higgsfield, 2026-11-07). The voice is ElevenLabs Liam through compose_video.make_voice;
with no voice on file it renders a silent draft timed from word counts.

    python reels/ads/make_black_card_ad.py [out.mp4] [--cartoon]

--cartoon swaps the four AI people clips for their 3D cartoon versions (ck1 to ck4; owner "Make both and compare",
2026-11-07), everything else the same, so the two ads differ only in the style of the people scenes.
"""
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
import compose_video as C  # noqa: E402

D = REPO / "reels" / "ads" / "black-card"
TMP = D / "_parts"
TMP.mkdir(exist_ok=True)
F = REPO / "brand" / "fonts"
W, H, FPS, SR = 1080, 1920, 24, 44100
ORDER_BY = "Dec 5"   # the store's deadline rule, 2 spare days (meta_post.order_by); owner "Change to Dec 5", 2026-11-07

LINES = ["I never know how to say it out loud.", "So I let this say it for me.", "To my daughter.",
         "Never forget that I love you forever. I hope you believe in yourself as much as I believe in you.",
         "Remember whose daughter you are. When life tries to knock you down, I will always have your back, no matter what.",
         "You are braver than you believe, stronger than you seem, smarter than you think, and loved more than you know.",
         "I can't promise to be here for the rest of your life, but I can promise to love you for the rest of mine.",
         "Love, Dad."]
JOB = {"voice": {"id": C.VOICES["liam"], "lines": LINES}}
# Per voice line: the shots under it, as (clip, from second, to second, AI people or not), sharing the line's time.
# k1 stops at 2.5 s: an AI necklace appears on her at about 2.9 s. k3 stops at 3.5 s, where her face turns sad.
SHOTS = [[("k1_daughter", 0, 2.5, True)], [("k2_hug", 0, 3.0, True)], [("k5_box_real", 0, 1.6, False)],
         [("k5_box_real", 1.6, 5.0, False)], [("k3_moved", 0, 3.5, True), ("k6_card_real", 0, 5.0, False)],
         [("k4_dad", 0, 3.4, True), ("k2_hug", 3.0, 5.0, True)], [("k5_box_real", 0, 5.0, False)],
         [("k4_dad", 3.4, 5.0, True)]]
GAP = 0.5
# Where text is never covered (owner's Ads Manager warning and preview, 2026-11-07: the opening caption was cut in the
# feed). Feeds show a 9:16 video cropped to 4:5, cutting about 285 px off the top and bottom of 1920; Reels and Stories
# lay the account name over the top 14% and the caption and Shop now button over the bottom 35%. So every word sits
# between these two lines.
SAFE_TOP, SAFE_BOTTOM = 300, 1240
PHOTO, PHOTO_TOP = 760, 290        # a square real photo on a 9:16 frame, inside the safe area
END_PHOTO, END_TOP = 600, 400      # the end card's smaller photo, between its name and its price
CARTOON = {"k1_daughter": "ck1_daughter", "k2_hug": "ck2_hug", "k3_moved": "ck3_moved", "k4_dad": "ck4_dad"}
# Shortest time on screen per line: the opening captions must read on mute, and the sign-off should land.
MIN = [2.8, 2.6, 1.6, 0, 0, 0, 0, 2.2]
END = 4.0


def font(name, size):
    return ImageFont.truetype(str(F / name), size)


def wrap(d, text, fnt, width):
    out, line = [], ""
    for w in text.split():
        t = (line + " " + w).strip()
        if d.textlength(t, font=fnt) > width and line:
            out.append(line)
            line = w
        else:
            line = t
    return out + [line]


def overlay(path, top=None, sub=None, ai=False, end=False):
    """One transparent 1080x1920 layer: the dad's caption in a white box at the top, the card's words as subtitles
    low in the frame, and the AI note on every AI people shot."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if top:
        f = font("Inter-SemiBold.otf", 62)
        lines = wrap(d, top, f, W - 220)
        y = SAFE_TOP + 70
        for ln in lines:
            x0, y0, x1, y1 = d.textbbox((0, 0), ln, font=f)
            d.rounded_rectangle(((W - (x1 - x0)) // 2 - 34, y - 18, (W + (x1 - x0)) // 2 + 34, y + (y1 - y0) + 30), 18,
                                fill=(255, 255, 255, 242))
            d.text(((W - (x1 - x0)) // 2 - x0, y - y0 + 6), ln, font=f, fill=(20, 20, 20, 255))
            y += (y1 - y0) + 58
    if sub:
        f = font("Inter-SemiBold.otf", 52)
        lines = wrap(d, sub, f, W - 160)
        y = SAFE_BOTTOM - 66 * len(lines)
        for ln in lines:
            x0, y0, x1, y1 = d.textbbox((0, 0), ln, font=f)
            x = (W - (x1 - x0)) // 2 - x0
            for dx, dy in [(-3, 0), (3, 0), (0, -3), (0, 3), (-2, -2), (2, 2), (-2, 2), (2, -2)]:
                d.text((x + dx, y + dy), ln, font=f, fill=(0, 0, 0, 230))
            d.text((x, y), ln, font=f, fill=(255, 255, 255, 255))
            y += 66
    if ai:
        d.text((44, SAFE_TOP), "AI-made scene", font=font("Inter-SemiBold.otf", 32), fill=(255, 255, 255, 215))
    if end:
        # The end card: the name above the photo (END_PHOTO), the price and terms under it, all inside the safe area.
        d.rectangle((0, SAFE_TOP - 10, W, END_TOP - 12), fill=(14, 14, 14, 225))
        d.rectangle((0, END_TOP + END_PHOTO + 8, W, SAFE_BOTTOM + 14), fill=(14, 14, 14, 225))
        for text, size, col, y in [("To My Daughter necklace", 54, (255, 255, 255), SAFE_TOP + 8),
                                   ("$34.99", 84, (231, 196, 108), END_TOP + END_PHOTO + 22),
                                   ("Free US shipping. 30 day full refund.", 40, (255, 255, 255), END_TOP + END_PHOTO + 124),
                                   (f"Order by {ORDER_BY} for Christmas", 40, (255, 255, 255), END_TOP + END_PHOTO + 178)]:
            f = font("Inter-SemiBold.otf", size)
            x0, y0, x1, y1 = d.textbbox((0, 0), text, font=f)
            d.text(((W - (x1 - x0)) // 2 - x0, y - y0), text, font=f, fill=col + (255,))
    im.save(path)


def halves(text):
    """A long card line shown in two parts, split at the sentence or the comma nearest the middle."""
    if len(text.split()) < 12:
        return [text]
    cuts = [i + 1 for i, ch in enumerate(text) if ch in ".,"][:-1]
    i = min(cuts, key=lambda c: abs(c - len(text) / 2))
    return [text[:i].strip(), text[i:].strip()]


def voice_lengths():
    """Seconds per line, from the voice files when all are on file, else from word counts (a silent draft)."""
    files = [C._voice_file(JOB, i) for i in range(len(LINES))]
    if all(os.path.exists(p) for p in files):
        out = []
        for p in files:
            raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                                 capture_output=True, check=True).stdout
            x = np.frombuffer(raw, np.float32).astype(float)
            on = np.where(np.abs(x) > 0.02 * np.abs(x).max())[0]
            out.append(x[on[0]:on[-1]])
        return [len(x) / SR for x in out], out
    return [max(1.0, len(t.split()) / 2.6) for t in LINES], None


def shot(src, a, b, dur, layer, out, size=PHOTO, top=PHOTO_TOP):
    """One shot: the clip's a to b seconds stretched or cut to dur, framed 1080x1920 (a square real photo sits on a
    blurred copy of itself), the layer on top."""
    take = b - a
    speed = take / dur
    fill = f"trim={a}:{b},setpts=PTS-STARTPTS,setpts=PTS/{speed:.4f}" if speed < 1 else f"trim={a}:{a + dur},setpts=PTS-STARTPTS"
    p = D / f"{CARTOON.get(src, src) if '--cartoon' in sys.argv else src}.mp4"
    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0",
                                    str(p)], capture_output=True, text=True).stdout.split()[0].split(","))
    if w == h:
        g = (f"[0:v]{fill},split[a][b];[a]scale={H}:{H},crop={W}:{H},boxblur=30:3,eq=brightness=-0.12[bg];"
             f"[b]scale={size}:{size}[fg];[bg][fg]overlay={(W - size) // 2}:{top}[v];[v][1:v]overlay=0:0,fps={FPS}")
    else:
        g = f"[0:v]{fill},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}[v];[v][1:v]overlay=0:0,fps={FPS}"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(p), "-i", str(layer), "-filter_complex", g,
                    "-t", f"{dur:.3f}", "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", str(out)], check=True)


def music(seconds):
    """Slow, soft piano with a string pad, composed here (no licensed audio): Am F C G at 66 bpm. The first cut was
    inaudible on a phone (owner: "I hear no piano", 2026-11-07): about 15 dB under the voice and mostly below 220 Hz,
    which phone speakers barely play. Now an octave higher, with piano-like overtones, loud enough to hear on its own;
    main() dips it under the voice."""
    n = int(SR * seconds)
    out = np.zeros(n + 8 * SR)   # room for the last bar's notes to ring past the end
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    beat = 60 / 66

    def piano(f, dur=2.6):
        t = np.arange(int(SR * dur)) / SR
        tone = sum(a * np.sin(2 * np.pi * f * h * t) * np.exp(-t * (1.8 + 1.6 * h))
                   for h, a in [(1, 1.0), (2, 0.45), (3, 0.22), (4, 0.12), (5, 0.06)])
        return tone * np.minimum(1, t / 0.004)

    t0 = 0.0
    for ch in [(69, 72, 76), (65, 69, 72), (60, 64, 67), (67, 71, 74)] * 99:
        if t0 >= seconds:
            break
        tt = np.arange(int(SR * beat * 4)) / SR
        env = np.minimum(1, tt / 1.0) * np.minimum(1, (tt[-1] - tt) / 0.8 + 0.1)
        pad = sum(np.sin(2 * np.pi * hz(m) * dd * tt) + 0.3 * np.sin(4 * np.pi * hz(m) * dd * tt)
                  for m in ch for dd in (0.997, 1.003))
        i = int(t0 * SR)
        out[i:i + len(tt)] += 0.012 * pad * env
        for k, m in enumerate([ch[0] - 12, ch[2], ch[1] + 12, ch[2]]):
            note = piano(hz(m))
            j = int((t0 + k * beat) * SR)
            out[j:j + len(note)] += (0.11 if k == 0 else 0.08) * note
        t0 += 4 * beat
    out = out[:n]
    fade = np.minimum(1, np.arange(n) / (SR * 1.5)) * np.minimum(1, (n - np.arange(n)) / (SR * 2.0))
    return out * fade * 0.32 / (np.abs(out).max() + 1e-9)


def main(out):
    secs, voice = voice_lengths()
    parts, t, starts, k = [], 0.0, [], 0
    for i, line in enumerate(LINES):
        dur = max(MIN[i], secs[i] + GAP + (0.25 if i == 0 else 0))
        starts.append(t + (0.25 if i == 0 else 0))
        subs = halves(line) if i >= 2 else [None]
        shots = SHOTS[i]
        # The line's time is shared by its shots, and its subtitle halves change at the middle.
        cuts = np.linspace(0, dur, len(shots) + 1)
        for s, (src, a, b, ai) in enumerate(shots):
            mid = (cuts[s] + cuts[s + 1]) / 2
            sub = subs[0] if len(subs) == 1 else (subs[0] if mid < dur / 2 else subs[1])
            if len(subs) == 2 and len(shots) == 1:   # one shot, two halves: split the shot at the middle
                for h, piece in enumerate(subs):
                    layer = TMP / f"l{k}.png"
                    overlay(layer, sub=piece, ai=ai)
                    seg = TMP / f"s{k}.mp4"
                    aa = a + (b - a) * h / 2
                    shot(src, aa, aa + (b - a) / 2, dur / 2, layer, seg)
                    parts.append(seg)
                    k += 1
                continue
            layer = TMP / f"l{k}.png"
            overlay(layer, top=line if i < 2 else None, sub=sub, ai=ai)
            seg = TMP / f"s{k}.mp4"
            shot(src, a, b, cuts[s + 1] - cuts[s], layer, seg)
            parts.append(seg)
            k += 1
        t += dur
    layer = TMP / "end.png"
    overlay(layer, end=True)
    seg = TMP / "end.mp4"
    shot("k6_card_real", 0, 5.0, END, layer, seg, END_PHOTO, END_TOP)
    parts.append(seg)
    total = t + END
    (TMP / "list.txt").write_text("".join(f"file '{p}'\n" for p in parts))
    vid = TMP / "video.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(TMP / "list.txt"),
                    "-c", "copy", str(vid)], check=True)
    n = int(total * SR)
    audio = music(total)[:n]
    if voice:
        vo = np.zeros(n)
        for at, x in zip(starts, voice):
            x = x * 0.75 / (np.abs(x).max() + 1e-9)
            a0 = int(at * SR)
            vo[a0:a0 + len(x)] += x[:n - a0]
        # The music dips to about half while the voice speaks and comes back up between lines and at the end.
        w = np.hanning(int(SR * 0.4))
        talking = np.clip(np.convolve((np.abs(vo) > 0.01).astype(float), w / w.sum(), "same") * 3, 0, 1)
        audio = audio * (1 - 0.5 * talking) + vo
    audio = np.clip(audio, -1, 1)
    wav = TMP / "audio.f32"
    wav.write_bytes(audio.astype(np.float32).tobytes())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(vid), "-f", "f32le", "-ar", str(SR), "-ac", "1",
                    "-i", str(wav), "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-ar", "48000",
                    "-movflags", "+faststart", "-shortest", str(out)], check=True)   # stereo 48 kHz: what Meta asks for
    print(f"{out}: {total:.1f} s, {'with the voice' if voice else 'SILENT DRAFT, no voice on file'}")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(args[0] if args else str(D / "black-card-ad-draft.mp4"))
