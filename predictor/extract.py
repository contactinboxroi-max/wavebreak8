"""Turn each test Reel into what a blind predictor may see, and nothing else: a sheet of frames (dense in the first
3 seconds, where viewers decide), the words said (faster-whisper base.en), the kind of sound (LAION CLAP), the caption
and the length. No handle, no counts. Models load once for the whole batch.

    python extract.py <round.json>      downloads each Reel's video from Meta's address, writes blind/<code>/,
                                        then deletes the video
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import requests
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[1] / "footage" / "predictor"
MEDIA, BLIND = ROOT / "media", ROOT / "blind"
FFMPEG = __import__("imageio_ffmpeg").get_ffmpeg_exe()
SR = 48000
SOUNDS = ["a person talking to the camera", "a voiceover narrating", "two or more people talking or arguing",
          "people laughing", "a popular song with singing", "upbeat pop or electronic music without singing",
          "dramatic or suspenseful music", "funny cartoonish sound effects", "calm background music",
          "near silence"]
HOOK = [0.0, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 2.5, 3.0]
CELL_W, CELL_H, COLS = 270, 480, 4
WORDS_S = 60


def seconds(path):
    r = subprocess.run([FFMPEG, "-i", str(path)], capture_output=True, text=True, errors="replace").stderr
    for line in r.splitlines():
        if "Duration:" in line:
            h, m, s = line.split("Duration:")[1].split(",")[0].strip().split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    raise ValueError("no duration")


def frame(path, t):
    raw = subprocess.run([FFMPEG, "-loglevel", "error", "-ss", f"{t:.3f}", "-i", str(path), "-frames:v", "1",
                          "-vf", f"scale={CELL_W}:{CELL_H}:force_original_aspect_ratio=decrease,"
                                 f"pad={CELL_W}:{CELL_H}:(ow-iw)/2:(oh-ih)/2", "-f", "image2pipe", "-vcodec", "png", "-"],
                         capture_output=True).stdout
    from io import BytesIO
    return Image.open(BytesIO(raw)).convert("RGB") if raw else Image.new("RGB", (CELL_W, CELL_H))


def sheet(path, dur, out):
    tail = [] if dur <= 3.5 else list(np.linspace(4.0, max(4.0, dur - 0.4), 7 if dur > 8 else 3))
    times = [t for t in HOOK if t < dur] + [float(t) for t in tail]
    rows = -(-len(times) // COLS)
    im = Image.new("RGB", (CELL_W * COLS, (CELL_H + 26) * rows), (16, 16, 16))
    d = ImageDraw.Draw(im)
    f = ImageFont.load_default(size=20)
    for i, t in enumerate(times):
        x, y = (i % COLS) * CELL_W, (i // COLS) * (CELL_H + 26)
        d.text((x + 6, y + 2), f"{t:.2f} s", fill=(255, 220, 120), font=f)
        im.paste(frame(path, t), (x, y + 26))
    im.save(out, quality=85)
    return times


def audio(path):
    raw = subprocess.run([FFMPEG, "-loglevel", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32)


def main():
    rnd = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    MEDIA.mkdir(parents=True, exist_ok=True)
    import torch
    from faster_whisper import WhisperModel
    from transformers import ClapModel, ClapProcessor
    whisper = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=8)
    proc = ClapProcessor.from_pretrained("laion/clap-htsat-unfused")
    clap = ClapModel.from_pretrained("laion/clap-htsat-unfused").eval()
    for item in rnd["reels"]:
        out = BLIND / item["code"]
        if (out / "info.json").exists():
            continue
        mp4 = Path(item["local"]) if item.get("local") else MEDIA / f"{item['media_id']}.mp4"
        if not mp4.exists():
            r = requests.get(item["media_url"], timeout=120)
            if r.status_code != 200 or not r.content[4:8] == b"ftyp":
                print(item["code"], "download refused or not a video:", r.status_code, flush=True)
                continue
            mp4.write_bytes(r.content)
        out.mkdir(parents=True, exist_ok=True)
        dur = seconds(mp4)
        times = sheet(mp4, dur, out / "sheet.jpg")
        x = audio(mp4)
        x16 = x[::3][:16000 * WORDS_S].copy()                    # 48 kHz to 16 kHz, first WORDS_S seconds
        segs, _ = whisper.transcribe(x16, beam_size=1, vad_filter=True)
        said = [f"{s.start:.1f}-{s.end:.1f}s {s.text.strip()}" for s in segs if s.no_speech_prob < 0.6]
        heard = []
        n = 4 * SR
        for a in range(0, min(len(x), 12 * SR), n):          # the first 12 seconds, in 4 second slices
            part = x[a:a + n]
            if len(part) < SR // 2:
                break
            db = 20 * np.log10(np.sqrt(np.mean(part ** 2)) + 1e-9)
            inp = proc(text=SOUNDS, audio=[part], sampling_rate=SR, return_tensors="pt", padding=True)
            with torch.no_grad():
                p = clap(**inp).logits_per_audio.softmax(-1)[0]
            top = sorted(zip(p.tolist(), SOUNDS), reverse=True)[:2]
            heard.append(f"{a / SR:.0f}-{(a + len(part)) / SR:.0f}s {db:.0f} dB: " + "; ".join(f"{l} {s:.0%}" for s, l in top))
        info = {"code": item["code"], "length_s": round(dur, 1), "sheet_times_s": [round(t, 2) for t in times],
                "caption": item.get("caption") or "", "words_said": said,
                "words_note": f"speech read for the first {WORDS_S} s only" if dur > WORDS_S else "", "kind_of_sound": heard}
        (out / "info.json").write_text(json.dumps(info, indent=1, ensure_ascii=False), encoding="utf-8")
        if not item.get("local"):
            mp4.unlink()      # never delete a film of our own
        print(item["code"], f"{dur:.1f}s", len(said), "lines said", flush=True)


if __name__ == "__main__":
    main()
