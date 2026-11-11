"""A free preview of the 3 pack film: the storyboard stills cut to the music, no motion (an animatic).

The single home of the CUT TIMES (owner "Yes, use D", 2026-11-11). They sit on the bar lines of "Happy Spring"
(Mixkit 535), measured with music_beats.py: about 153.75 beats a minute, a bar of four every 1.56 s, with bar
lines at 28.50, 30.06, 31.62, 33.18, 34.74 ... 42.54 seconds of the track. That the bars start there is read from
the track's own events (the hit at 30.0, the big hit at 34.74, the drop at 42.54), not from a score.

What the track does, and what is put on it:
  28.50  quiet and sneaky                     shot 1, the chairlift (the stranger's look on the hit at 30.06)
  31.62  the same, then a pause at 34.0       shot 2, the red light (he does not move through the pause)
  34.74  a big hit                            shot 3, the party walks in on it
  37.86  the full band from 38.25             shot 4, the mask comes off as the band lands
  40.98  the loudest bar                      shot 5, the three masks (real photo)
  42.54  drops to a quiet piano               shot 6, the offer (real photo)

This is NOT the film: the pictures do not move. It exists so the owner can judge the cuts and the music together
before any paid clip. ffmpeg must be on PATH.

    python reels/ads/balaclava-3pack/animatic.py [take]         (take b by default)
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
REPO = HERE.parents[2]
SB = HERE / "storyboard"
KIT = REPO / "kit images"
TRACK = REPO / "reels" / "music" / "mixkit-happy-spring-535.mp3"
TAKE = sys.argv[1] if len(sys.argv) > 1 else "b"
START = 28.50                       # seconds into the track where the film begins
BAR = 1.56
LINE1 = "Wear it. Count the double takes."
LINE2 = "Three faces. One for you, two for your crew."
# (name, picture, bars, words on screen, AI-made)
CUTS = [
    ("1 chairlift", SB / f"shot1_{TAKE}.png", 2, LINE1, True),
    ("2 red light", SB / f"shot2_{TAKE}.png", 2, LINE1, True),
    ("3 party", SB / f"shot3_{TAKE}.png", 2, "", True),
    ("4 the reveal", SB / f"shot4_{TAKE}.png", 2, "", True),
    ("5 three masks", KIT / "balaclava_3pack_hero.png", 1, LINE2, False),
    ("6 the offer", KIT / "balaclava_3pack_value.png", 1.6, LINE2, False),
]
W, H, FPS = 1080, 1920, 30


def frame(path, words, ai):
    im = Image.open(path).convert("RGB")
    if ai:                                              # a tall still: fill the frame
        s = max(W / im.width, H / im.height)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width + W) // 2, (im.height + H) // 2))
    else:                                               # a square real photo: whole, on white
        c = Image.new("RGB", (W, H), "white")
        im = im.resize((W, W), Image.LANCZOS)
        c.paste(im, (0, (H - W) // 2))
        im = c
    d = ImageDraw.Draw(im)
    if words:
        f = ImageFont.truetype("arialbd.ttf", 58)
        lines, cur = [], ""
        for w in words.split():
            if d.textlength((cur + " " + w).strip(), font=f) > W - 160:
                lines.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        lines.append(cur)
        y = 250
        for ln in lines:
            tw = d.textlength(ln, font=f)
            d.rectangle([(W - tw) / 2 - 24, y - 10, (W + tw) / 2 + 24, y + 74], fill=(0, 0, 0))
            d.text(((W - tw) / 2, y), ln, font=f, fill="white")
            y += 92
    if ai:
        f = ImageFont.truetype("arial.ttf", 34)
        d.rectangle([40, H - 150, 330, H - 96], fill=(0, 0, 0))
        d.text((54, H - 144), "AI-made scenes", font=f, fill="white")
    return im


def main():
    total = sum(c[2] for c in CUTS) * BAR
    t = 0.0
    print("film time   track time   shot")
    with tempfile.TemporaryDirectory() as td:
        lst = []
        for i, (name, path, bars, words, ai) in enumerate(CUTS):
            dur = bars * BAR
            print(f"{t:5.2f} to {t + dur:5.2f}   {START + t:5.2f} to {START + t + dur:5.2f}   {name}")
            p = Path(td) / f"f{i}.png"
            frame(path, words, ai).save(p)
            lst += [f"file '{p.as_posix()}'", f"duration {dur:.3f}"]
            t += dur
        lst.append(lst[-2])                              # the concat reader needs the last picture twice
        (Path(td) / "list.txt").write_text("\n".join(lst) + "\n", encoding="utf-8")
        out = SB / f"animatic_take_{TAKE}.mp4"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(Path(td) / "list.txt"),
                        "-ss", f"{START}", "-t", f"{total:.3f}", "-i", str(TRACK),
                        "-vf", f"fps={FPS},format=yuv420p", "-af", f"afade=t=out:st={total - 1.2:.2f}:d=1.2",
                        "-c:v", "libx264", "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.3f}", str(out)],
                       check=True)
    print(f"total {total:.2f} s -> {out}")


if __name__ == "__main__":
    main()
