"""A free preview of the 3 pack film: the storyboard stills cut to the music, no motion (an animatic).

The single home of the CUT TIMES. They sit on the bar lines of "Happy Spring" (Mixkit 535, owner "Yes, use D",
2026-11-11), measured with music_beats.py: about 153.75 beats a minute, a bar of four every 1.56 s, with bar
lines at 28.50, 30.06, 31.62, 33.18, 34.74 ... seconds of the track. That the bars start there is read from the
track's own events (the hit at 30.0, the big hit at 34.74, the drop at 42.54), not from a score.

VERSION 2, on the owner's three points the same evening:
  "I thought the ending beat is when he smiles": the smile now sits on the drop to the quiet piano.
  "a short narration telling about the offer (NOT in a slop way)": a spoken line over the ending, shown here as
      a caption because no voice is made yet; the words are a draft and need the owner's yes.
  "the cut to the product page feels slop. can't we make the offer part of the video like in the ORO video?":
      the white product photo and the value card are gone. The ending shows the three REAL masks, cut out of the
      real studio photo, over the party he is standing in. The store's rule still holds: a film that shows an
      AI-made product ends on that product's real photo.

What the track does, and what is put on it:
  28.50  quiet and sneaky                     1 the chairlift (the stranger's look on the hit at 30.06)
  31.62  the same, then a pause at 34.0       2 the red light (he does not move through the pause)
  34.74  a big hit                            3 the party: he walks in on it
  37.86  the full band from 38.25, to 42.54   4 the mask comes off as the band lands; the frown is held
  42.54  drops to a quiet piano               5 he smiles
  45.66  the sneaky tune comes back, quieter  6 the three real masks, and the voice

This is NOT the film: the pictures do not move. ffmpeg must be on PATH.

    python reels/ads/balaclava-3pack/animatic.py [take]         (take b by default)
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).parent
REPO = HERE.parents[2]
SB = HERE / "storyboard"
KIT = REPO / "kit images"
TRACK = REPO / "reels" / "music" / "mixkit-happy-spring-535.mp3"
TAKE = sys.argv[1] if len(sys.argv) > 1 else "b"
VERSION = "v2"
START = 28.50                       # seconds into the track where the film begins
BAR = 1.56
LINE1 = "Wear it. Count the double takes."
VOICE = "Three faces. One for you, two for your crew."        # the approved closing line, now spoken (a draft)
# (name, picture or "ending", bars, words on screen, corner label)
CUTS = [
    ("1 chairlift", SB / f"shot1_{TAKE}.png", 2, LINE1, "AI-made scenes"),
    ("2 red light", SB / f"shot2_{TAKE}.png", 2, LINE1, "AI-made scenes"),
    ("3 party", SB / f"shot3_{TAKE}.png", 2, "", "AI-made scenes"),
    ("4 the reveal, frown held", SB / f"shot4_{TAKE}.png", 3, "", "AI-made scenes"),
    ("5 he smiles", SB / f"shot4smile_{TAKE}.png", 2, "", "AI-made scenes"),
    ("6 the three real masks, voice", "ending", 2, "", "Real product photo"),
]
W, H, FPS = 1080, 1920, 30


def fill(im):
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    return im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width + W) // 2, (im.height + H) // 2))


def cut_out(path):
    """The real studio photo with its white ground made clear, from the corners inward, so the white inside of
    each eye opening stays."""
    im = Image.open(path).convert("RGB")
    key = (255, 0, 255)
    work = im.copy()
    for xy in ((0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1), (im.width // 2, 2),
               (im.width // 2, im.height // 2)):
        if sum(abs(a - 255) for a in work.getpixel(xy)) < 40:
            ImageDraw.floodfill(work, xy, key, thresh=24)
    alpha = Image.new("L", im.size, 255)
    px, ap = work.load(), alpha.load()
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y] == key:
                ap[x, y] = 0
    out = im.convert("RGBA")
    out.putalpha(alpha.filter(ImageFilter.GaussianBlur(1.2)))
    return out


def ending(caption=True):
    """The three real masks over the party. caption=True adds the draft spoken line as text, for the preview."""
    back = fill(Image.open(SB / f"shot4smile_{TAKE}.png").convert("RGB")).filter(ImageFilter.GaussianBlur(28))
    back = Image.blend(back, Image.new("RGB", (W, H), (0, 0, 0)), 0.45)
    masks = cut_out(KIT / "balaclava_3pack_hero.png").resize((1000, 1000), Image.LANCZOS)
    back.paste(masks, ((W - 1000) // 2, 420), masks)
    if not caption:
        return back
    d = ImageDraw.Draw(back)
    f = ImageFont.truetype("arialbd.ttf", 44)
    cap = f'VOICE (draft): "{VOICE}"'
    lines, cur = [], ""
    for w in cap.split():
        if d.textlength((cur + " " + w).strip(), font=f) > W - 140:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    y = 1500
    for ln in lines:
        tw = d.textlength(ln, font=f)
        d.text(((W - tw) / 2, y), ln, font=f, fill=(255, 235, 150))
        y += 62
    return back


def frame(path, words, label):
    im = ending() if path == "ending" else fill(Image.open(path).convert("RGB"))
    d = ImageDraw.Draw(im)
    if words:
        f = ImageFont.truetype("arialbd.ttf", 58)
        tw = d.textlength(words, font=f)
        d.rectangle([(W - tw) / 2 - 24, 240, (W + tw) / 2 + 24, 324], fill=(0, 0, 0))
        d.text(((W - tw) / 2, 250), words, font=f, fill="white")
    f = ImageFont.truetype("arial.ttf", 34)
    tw = d.textlength(label, font=f)
    d.rectangle([40, H - 150, 40 + tw + 28, H - 96], fill=(0, 0, 0))
    d.text((54, H - 144), label, font=f, fill="white")
    return im


def main():
    total = sum(c[2] for c in CUTS) * BAR
    t = 0.0
    print("film time   track time   shot")
    with tempfile.TemporaryDirectory() as td:
        lst = []
        for i, (name, path, bars, words, label) in enumerate(CUTS):
            dur = bars * BAR
            print(f"{t:5.2f} to {t + dur:5.2f}   {START + t:5.2f} to {START + t + dur:5.2f}   {name}")
            p = Path(td) / f"f{i}.png"
            im = frame(path, words, label)
            im.save(p)
            if path == "ending":
                im.save(SB / f"ending_mock_{TAKE}.png")
            lst += [f"file '{p.as_posix()}'", f"duration {dur:.3f}"]
            t += dur
        lst.append(lst[-2])                              # the concat reader needs the last picture twice
        (Path(td) / "list.txt").write_text("\n".join(lst) + "\n", encoding="utf-8")
        out = SB / f"animatic_take_{TAKE}_{VERSION}.mp4"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(Path(td) / "list.txt"),
                        "-ss", f"{START}", "-t", f"{total:.3f}", "-i", str(TRACK),
                        "-vf", f"fps={FPS},format=yuv420p", "-af", f"afade=t=out:st={total - 1.2:.2f}:d=1.2",
                        "-c:v", "libx264", "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.3f}", str(out)],
                       check=True)
    print(f"total {total:.2f} s -> {out}")


if __name__ == "__main__":
    main()
