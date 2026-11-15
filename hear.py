"""hear.py - let Claude hear a video or sound file on this computer, for free (owner "yes hearing tool", 2026-11-09).

Two ears, both local, nothing uploaded:
  words  faster-whisper base.en: what is said, with times.
  sound  LAION CLAP (laion/clap-htsat-unfused, github.com/LAION-AI/CLAP, CC0): how well each slice of sound matches
         plain-English descriptions ("a warm calm male voice", "soft piano music", ...), scored against each other.
Plus loudness per slice from the waveform. CLAP ranks descriptions against each other; it is not a person's ear,
and its scores are only comparable within one run.

    python hear.py <video or audio> [--slice 4] [--words] [--music] [--scene] [--start 30 --end 45]
"""
import argparse
import shutil
import subprocess
import sys

import numpy as np

SR = 48000
LABELS = ["a warm, calm male voice speaking", "an emotional male voice", "a flat robotic text-to-speech voice",
          "a female voice speaking", "soft piano music", "upbeat pop music", "dramatic orchestral music",
          "music louder than the voice", "a voice clearly over quiet background music", "silence",
          "noise or distortion"]
# For a music track with no voice (--music; owner "Yes, save and run", 2026-11-11, choosing music for the 3 pack
# film). The same limits: descriptions are ranked against each other, and it is not a person's ear.
MUSIC = ["playful comedic orchestral music", "sneaky tiptoeing comedy music", "children's cartoon music",
         "romantic wedding music", "epic dramatic film trailer music", "sad slow piano music", "upbeat pop music",
         "jazz lounge music", "calm ambient background music", "suspenseful tense music",
         "triumphant uplifting orchestral music", "silence"]


# For footage shot outdoors or made for a Reel (--scene; added 2026-11-15 for the Reel machine's clips): is it wind
# and a lift, or did a voice or music get in. The same limits as above.
SCENE = ["wind blowing", "the mechanical hum of a ski chairlift", "a person speaking", "people talking in a crowd",
         "music", "people laughing", "silence", "skis scraping on snow", "footsteps crunching in snow", "a car engine",
         "glasses clinking in a bar", "fabric or a plastic bag rustling", "a loud bang or click"]
# ffmpeg from PATH, else the copy that imageio_ffmpeg ships (this computer has no ffmpeg on PATH)
FFMPEG = shutil.which("ffmpeg") or __import__("imageio_ffmpeg").get_ffmpeg_exe()


def load(path):
    raw = subprocess.run([FFMPEG, "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def sound(x, step, labels=None, offset=0.0):
    labels = labels or LABELS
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
        inp = proc(text=labels, audio=[part], sampling_rate=SR, return_tensors="pt", padding=True)
        with torch.no_grad():
            p = model(**inp).logits_per_audio.softmax(-1)[0]
        top = sorted(zip(p.tolist(), labels), reverse=True)[:3]
        print(f"{offset + a / SR:5.1f}-{offset + (a + len(part)) / SR:5.1f}s  {db:6.1f} dB  "
              + "; ".join(f"{l} {s:.0%}" for s, l in top))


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
    ap.add_argument("--music", action="store_true", help="rank music descriptions, for a track with no voice")
    ap.add_argument("--scene", action="store_true", help="rank outdoor and room sounds, for a clip with no voice meant")
    ap.add_argument("--start", type=float, default=0.0, help="seconds in, to hear only a stretch")
    ap.add_argument("--end", type=float, default=None)
    a = ap.parse_args()
    if a.words:
        words(a.path)
    x = load(a.path)
    x = x[int(a.start * SR):int(a.end * SR) if a.end else None]
    sound(x, a.slice, MUSIC if a.music else SCENE if a.scene else None, a.start)
    sys.exit(0)
