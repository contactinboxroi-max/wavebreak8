"""hear.py - let Claude hear a video or sound file on this computer, for free (owner "yes hearing tool", 2026-11-09).

Two ears, both local, nothing uploaded:
  words  faster-whisper base.en: what is said, with times.
  sound  LAION CLAP (laion/clap-htsat-unfused, github.com/LAION-AI/CLAP, CC0): how well each slice of sound matches
         plain-English descriptions ("a warm calm male voice", "soft piano music", ...), scored against each other.
Plus loudness per slice from the waveform. CLAP ranks descriptions against each other; it is not a person's ear,
and its scores are only comparable within one run.

    python hear.py <video or audio> [--slice 4] [--words]
"""
import argparse
import subprocess
import sys

import numpy as np

SR = 48000
LABELS = ["a warm, calm male voice speaking", "an emotional male voice", "a flat robotic text-to-speech voice",
          "a female voice speaking", "soft piano music", "upbeat pop music", "dramatic orchestral music",
          "music louder than the voice", "a voice clearly over quiet background music", "silence",
          "noise or distortion"]


def load(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def sound(x, step):
    import torch
    from transformers import ClapModel, ClapProcessor
    proc = ClapProcessor.from_pretrained("laion/clap-htsat-unfused")
    model = ClapModel.from_pretrained("laion/clap-htsat-unfused").eval()
    n = int(step * SR)
    for a in range(0, len(x), n):
        part = x[a:a + n]
        if len(part) < SR // 2:
            break
        db = 20 * np.log10(np.sqrt(np.mean(part ** 2)) + 1e-9)
        inp = proc(text=LABELS, audio=[part], sampling_rate=SR, return_tensors="pt", padding=True)
        with torch.no_grad():
            p = model(**inp).logits_per_audio.softmax(-1)[0]
        top = sorted(zip(p.tolist(), LABELS), reverse=True)[:3]
        print(f"{a / SR:5.1f}-{(a + len(part)) / SR:5.1f}s  {db:6.1f} dB  " + "; ".join(f"{l} {s:.0%}" for s, l in top))


def words(path):
    from faster_whisper import WhisperModel
    segs, _ = WhisperModel("base.en", device="cpu", compute_type="int8").transcribe(path)
    for s in segs:
        print(f"{s.start:5.1f}-{s.end:5.1f}s  {s.text.strip()}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--slice", type=float, default=4.0)
    ap.add_argument("--words", action="store_true")
    a = ap.parse_args()
    if a.words:
        words(a.path)
    sound(load(a.path), a.slice)
    sys.exit(0)
