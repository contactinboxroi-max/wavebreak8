"""Up Again "climb-again" (stage 2 to stage 3 in one film): experts/brands/up-again/pieces/climb-again/.
The old dog tries for the bed and fails (stage 2, the problem), then walks up the steps by himself (stage 3, a fix
exists). No price, no promise, no end card: the step down from bedtime-climb, which skipped to stage 5 ("too salesy",
owner 2026-12-01). Two versions that differ only in the opening shot (owner 2026-12-02: "2 or 3 different opening
shots"). All footage made in the owner's Gemini on 2026-12-02 (footage/upagain/climb-again/, not in git), labelled.
No clip sound (memory: ai-clip-sound-and-smoothing); music: Mixkit "Wedding 01" (reels/music/README.md).

    python brand/reels/up-again/reel_climb_again.py a|b          the film and a sheet of eight frames
    python brand/reels/up-again/reel_climb_again.py a|b --sheet  only the sheet"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from studio import REPO, Clip, Sound, caption, check, music, render, sequence, tag  # noqa: E402
sys.path.insert(0, str(REPO))
import pieces  # noqa: E402

HERE = Path(__file__).parent
SRC = REPO / "footage/upagain/climb-again"
SPEED = 1.3                     # Gemini motion reads slow; night-pain was sped up at the owner's "why it feels slow motion?"

# (clip, start s, seconds of source used) for each opening; seconds of film = source / SPEED
OPENINGS = {
    "a": ("jump1.mp4", 0.0, 9.6, "He used to just jump."),        # looks up, jumps, front paws catch, slides down, sits
    "b": ("runup1.mp4", 2.7, 7.2, "Every night, he still tries."),  # from frame 64: walks to the bed, jumps, falls back
}
CLIMB = ("climb1.mp4", 0.0, 6.9)    # frames 0 to 165: up all four steps, the same dog, nose to her hand
BED = SRC / "bed1.mp4"              # optional: from climb1 frame 160, onto the bed and lies down (used only if it passed)


def part(path, start, src_seconds, line=None):
    c = Clip(SRC / path, start=start, speed=SPEED)

    def draw(t, over):
        if line:
            caption(over, line, 200, size=66)
        tag(over, "AI-made scene")
        return c.at(t)
    return src_seconds / SPEED, draw


def film(key):
    path, start, secs, line = OPENINGS[key]
    used = [path, CLIMB[0]] + (["bed1.mp4"] if BED.exists() else [])
    stop = pieces.gate("up-again", "climb-again", 3) + pieces.unlisted("up-again", "climb-again", used)
    if stop:
        sys.exit("not cut: " + "; ".join(stop))
    parts = [part(path, start, secs, line), part(*CLIMB)]
    if BED.exists():
        parts.append(part("bed1.mp4", 0.2, 5.5))
    frame, starts, total = sequence(parts)
    sound = Sound(total)
    music(sound, REPO / "reels/music/mixkit-wedding-01-657.mp3", start=1.6, seconds=total, level=-20, fade_out=2.0)
    out = HERE / f"climb-again-{key}.mp4"
    render(out, total, frame, sound, [total * k / 8 for k in range(8)])
    if "--sheet" not in sys.argv:
        problems = check(out, cuts=starts[1:])
        print(problems or "check passes")
        pieces.write_cut("up-again", "climb-again", "brand/reels/up-again/reel_climb_again.py", out, problems,
                         note="versions a and b differ only in the opening shot")


if __name__ == "__main__":
    film(sys.argv[1])
