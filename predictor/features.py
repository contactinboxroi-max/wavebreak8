"""Measure each Reel of the learning set with no judge at all, for the learn-from-results predictor (owner "Yes",
2026-11-28). Per Reel, from Meta's own video address (downloaded, measured, deleted):
  length; cuts per second in the first 20 s; motion in the first second; a face in the first half second and its
  size; brightness and colour of the first frame; words said (first 30 s), words in the first 3 s, words per
  second; the kind of sound in 0-4 s and 4-8 s; loudness of the first 3 s.
Writes feat/<code>.json, and blind/<code>/info.json (caption and words, for jev_ask.py) when there is none.

    python features.py [--shard i/n]
"""
import json
import subprocess
import sys
from io import BytesIO
from pathlib import Path

import cv2
import numpy as np
import requests
from PIL import Image

ROOT = Path(__file__).resolve().parents[1] / "footage" / "predictor"
FFMPEG = __import__("imageio_ffmpeg").get_ffmpeg_exe()
SOUNDS = ["a person talking to the camera", "a voiceover narrating", "two or more people talking or arguing",
          "people laughing", "a popular song with singing", "upbeat pop or electronic music without singing",
          "dramatic or suspenseful music", "funny cartoonish sound effects", "calm background music", "near silence"]
FACES = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")


def seconds(path):
    r = subprocess.run([FFMPEG, "-i", str(path)], capture_output=True, text=True, errors="replace").stderr
    for line in r.splitlines():
        if "Duration:" in line:
            h, m, s = line.split("Duration:")[1].split(",")[0].strip().split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    raise ValueError("no duration")


def frame(path, t, w=270, h=480):
    raw = subprocess.run([FFMPEG, "-loglevel", "error", "-ss", f"{t:.3f}", "-i", str(path), "-frames:v", "1",
                          "-vf", f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2",
                          "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    return np.array(Image.open(BytesIO(raw)).convert("RGB")) if raw else np.zeros((h, w, 3), np.uint8)


def cuts(path, upto):
    r = subprocess.run([FFMPEG, "-t", f"{upto:.2f}", "-i", str(path), "-vf", "scale=160:-2,select='gt(scene,0.3)',showinfo",
                        "-an", "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr
    return r.count("pts_time:") / max(1.0, upto)


def pcm(path, sr, secs):
    raw = subprocess.run([FFMPEG, "-loglevel", "error", "-t", str(secs), "-i", str(path), "-f", "f32le", "-ac", "1",
                          "-ar", str(sr), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def face(img):
    g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    f = FACES.detectMultiScale(g, scaleFactor=1.1, minNeighbors=5, minSize=(24, 24))
    return max((w * h for x, y, w, h in f), default=0) / (g.shape[0] * g.shape[1])


def main():
    shard = next((a.split("/") for a in sys.argv if "/" in a and a[0].isdigit()), ["0", "1"])
    i, n = int(shard[0]), int(shard[1])
    rnd = json.loads((ROOT / "rounds" / "learn.json").read_text(encoding="utf-8"))
    (ROOT / "feat").mkdir(exist_ok=True)
    media = ROOT / f"media{i}"
    media.mkdir(exist_ok=True)
    import torch
    from faster_whisper import WhisperModel
    from transformers import ClapModel, ClapProcessor
    whisper = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=3)
    proc = ClapProcessor.from_pretrained("laion/clap-htsat-unfused")
    clap = ClapModel.from_pretrained("laion/clap-htsat-unfused").eval()
    torch.set_num_threads(3)
    for k, item in enumerate(rnd["reels"]):
        if k % n != i:
            continue
        code = item["code"]
        out = ROOT / "feat" / f"{code}.json"
        if out.exists():
            continue
        mp4 = media / f"{item['media_id']}.mp4"
        try:
            r = requests.get(item["media_url"], timeout=120)
            if r.status_code != 200 or r.content[4:8] != b"ftyp":
                print(code, "no video:", r.status_code, flush=True)
                continue
            mp4.write_bytes(r.content)
            dur = seconds(mp4)
            f0, f05, f1 = frame(mp4, 0.0), frame(mp4, min(0.5, dur / 3)), frame(mp4, min(1.0, dur / 2))
            g = [cv2.cvtColor(x, cv2.COLOR_RGB2GRAY).astype(np.float32) for x in (f0, f05, f1)]
            hsv = cv2.cvtColor(f0, cv2.COLOR_RGB2HSV)
            a16 = pcm(mp4, 16000, 30)
            segs, _ = whisper.transcribe(a16, beam_size=1, vad_filter=True) if len(a16) > 8000 else ([], None)
            segs = [s for s in segs if s.no_speech_prob < 0.6]
            said = [f"{s.start:.1f}-{s.end:.1f}s {s.text.strip()}" for s in segs]
            nwords = sum(len(s.text.split()) for s in segs)
            heard = []
            a48 = pcm(mp4, 48000, 8)
            for a in range(0, len(a48), 4 * 48000):
                part = a48[a:a + 4 * 48000]
                if len(part) < 24000:
                    break
                inp = proc(text=SOUNDS, audio=[part], sampling_rate=48000, return_tensors="pt", padding=True)
                with torch.no_grad():
                    p = clap(**inp).logits_per_audio.softmax(-1)[0]
                heard.append(SOUNDS[int(p.argmax())])
            first3 = a48[:3 * 48000]
            feat = {
                "length_s": round(dur, 2),
                "cuts_per_s": round(cuts(mp4, min(20.0, dur)), 3),
                "motion_first_s": round(float(np.mean(np.abs(g[1] - g[0])) + np.mean(np.abs(g[2] - g[1]))) / 2, 2),
                "face_frac": round(max(face(f0), face(f05)), 4),
                "brightness": round(float(hsv[..., 2].mean()), 1),
                "saturation": round(float(hsv[..., 1].mean()), 1),
                "words_30s": nwords,
                "words_per_s": round(nwords / max(1.0, min(dur, 30.0)), 2),
                "words_first_3s": sum(len(s.text.split()) for s in segs if s.start < 3),
                "sound_0_4": heard[0] if heard else "none",
                "sound_4_8": heard[1] if len(heard) > 1 else "none",
                "loud_first_3s": round(float(20 * np.log10(np.sqrt(np.mean(first3 ** 2)) + 1e-9)), 1) if len(first3) else -90,
            }
            out.write_text(json.dumps(feat), encoding="utf-8")
            info = ROOT / "blind" / code / "info.json"
            if not info.exists():
                info.parent.mkdir(parents=True, exist_ok=True)
                info.write_text(json.dumps({"code": code, "length_s": round(dur, 1), "caption": item.get("caption") or "",
                                            "words_said": said, "words_note": "speech read for the first 30 s only"},
                                           ensure_ascii=False), encoding="utf-8")
            print(code, f"{dur:.0f}s", feat["cuts_per_s"], feat["face_frac"], nwords, flush=True)
        except Exception as e:
            print(code, "failed:", str(e)[:120], flush=True)
        finally:
            mp4.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
