"""reels_watch.py: read what the owner's saved Instagram reels say, on this computer, for free.

Takes an unpacked Instagram "Saved" export, downloads each reel's audio with yt-dlp (no cookies, no
login), transcribes it with faster-whisper's base.en model and deletes the audio. Text lands in
footage/saved_reels/<code>.txt, which git ignores: a transcript is someone else's words, so only
our own notes on it go in the repo (docs/instagram-saves.md).

Instagram's terms forbid scripted downloads, so each run needs the owner's yes for that export
(first yes: 2026-11-06, "Yes, audio download"). A reel Instagram hides from logged-out viewers lands
in failed.txt. Never pass cookies to get it; read those by eye in a signed-in browser instead.

Usage (safe to re-run, skips reels already done; unpack the export in its own empty folder):
    python -I reels_watch.py <unpacked export folder>
"""
import re
import subprocess
import sys
import time
from pathlib import Path

OUT = Path(__file__).resolve().parent / "footage" / "saved_reels"
AUDIO = OUT / "audio"


def reel_codes(export):
    """Every /reel/ link in the export's saved files, in the export's order, without repeats."""
    saved = Path(export) / "your_instagram_activity" / "saved"
    codes = {}
    for name in ("saved_posts.html", "saved_collections.html"):
        text = (saved / name).read_text(encoding="utf-8", errors="replace")
        codes.update(dict.fromkeys(re.findall(r"instagram\.com/reel/([\w-]+)", text)))
    return list(codes)


def download(code):
    """The reel's audio file, or None and the reason yt-dlp gave."""
    r = subprocess.run(
        ["yt-dlp", "--no-cookies", "--no-playlist", "--no-progress", "--no-update", "-f", "ba/w",
         "-o", f"{code}.%(ext)s", f"https://www.instagram.com/reel/{code}/"],
        cwd=AUDIO, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180,
    )
    found = list(AUDIO.glob(f"{code}.*"))
    if found:
        return found[0], ""
    errors = [line for line in r.stderr.splitlines() if "ERROR" in line]
    return None, errors[-1][:160] if errors else "no file"


def main():
    from faster_whisper import WhisperModel

    AUDIO.mkdir(parents=True, exist_ok=True)
    model = WhisperModel("base.en", device="cpu", compute_type="int8")
    failed = []
    for code in reel_codes(sys.argv[1]):
        target = OUT / f"{code}.txt"
        if target.exists():
            continue
        audio, why = download(code)
        if not audio:
            failed.append(f"{code} {why}")
            print("FAILED", code, why, flush=True)
            continue
        segments, info = model.transcribe(str(audio), vad_filter=True, beam_size=1)
        lines = [f"[{int(s.start):>3}s] {s.text.strip()}" for s in segments]
        target.write_text(f"# {code} {info.duration:.0f}s\n" + "\n".join(lines) + "\n", encoding="utf-8")
        audio.unlink()
        print("done", code, f"{info.duration:.0f}s", flush=True)
        time.sleep(4)  # slow on purpose, one reel at a time
    (OUT / "failed.txt").write_text("\n".join(failed) + "\n", encoding="utf-8")
    print(f"{len(failed)} failed, see {OUT / 'failed.txt'}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main()
