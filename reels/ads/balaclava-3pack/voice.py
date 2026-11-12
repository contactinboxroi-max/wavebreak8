"""The spoken closing line of the 3 pack film, in the character's own voice (owner, 2026-11-12: "The short line",
"The sound should fit the character", "make it sound like he's the one saying it").

The words are the approved closing line and nothing else. Each voice's take is fetched once from ElevenLabs and
kept in reels/voice/ (1 credit a character on eleven_multilingual_v2, the model compose_video.py uses), so a
re-render spends nothing. The account is on the free plan, which has no commercial licence (docs/owner-decisions.md,
2026-11-07). The key is read from the environment or .env, never printed.

    python reels/ads/balaclava-3pack/voice.py bill callum brian
"""
import os
import sys
import time
from pathlib import Path

import requests

REPO = Path(__file__).parents[3]
OUT = REPO / "reels" / "voice"
LINE = "Three faces. One for you, two for your crew."
BEFORE = "Heh heh. Got you."          # what he might have said just before: sets the mood, is not spoken
MODEL = "eleven_multilingual_v2"
# ElevenLabs' own labels, read from the account 2026-11-12. The film's man is about 60, gruff and deadpan.
VOICES = {
    "bill": ("pqHfZKP75CvOlQylNhV4", "Bill: old, American, 'wise, mature, balanced'"),
    "callum": ("N2lVS1w4EtoT3dr4eOWO", "Callum: middle aged, American, 'husky trickster'"),
    "brian": ("nPczCjzI2devNBz1zQrb", "Brian: middle aged, American, 'deep, resonant'"),
    "george": ("JBFqnCBsd6RMkjVDRZzb", "George: middle aged, British, 'warm, captivating storyteller'"),
    "roger": ("CwhRBWXzGAHq8TQ4Fs17", "Roger: middle aged, American, 'laid-back, casual' (the necklace ads' voice)"),
}
SETTINGS = {"stability": 0.4, "similarity_boost": 0.8, "style": 0.35, "use_speaker_boost": True}


def key():
    k = os.environ.get("ELEVENLABS_API_KEY")
    if not k and (REPO / ".env").exists():
        for line in (REPO / ".env").read_text(encoding="utf-8").splitlines():
            if line.startswith("ELEVENLABS_API_KEY="):
                k = line.split("=", 1)[1].strip().strip('"').strip("'")
    if not k:
        sys.exit("ELEVENLABS_API_KEY is missing")
    return k


def make(name):
    vid, what = VOICES[name]
    p = OUT / f"3pack_close_{name}.mp3"
    if p.exists():
        print(f"{name}: on file, nothing spent ({what})")
        return 0
    for attempt in range(4):
        try:
            r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}", params={"output_format": "mp3_44100_128"},
                              timeout=120, headers={"xi-api-key": key()},
                              json={"text": LINE, "model_id": MODEL, "previous_text": BEFORE, "voice_settings": SETTINGS})
            break
        except requests.RequestException as e:
            print(f"{name}: no answer ({type(e).__name__}), try {attempt + 1}")
            time.sleep(3)
    else:
        sys.exit(f"{name}: ElevenLabs could not be reached; nothing spent on this voice")
    if r.status_code != 200 or not r.headers.get("content-type", "").startswith("audio"):
        sys.exit(f"{name}: HTTP {r.status_code} {r.text[:300]}")
    OUT.mkdir(parents=True, exist_ok=True)
    p.write_bytes(r.content)
    print(f"{name}: made, {len(LINE)} characters ({what}) -> {p.name}")
    return len(LINE)


if __name__ == "__main__":
    print("characters spent:", sum(make(n) for n in sys.argv[1:]))
