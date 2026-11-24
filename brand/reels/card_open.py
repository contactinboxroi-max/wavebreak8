"""card_open.py: a finished film with a text card put in front of it, to test a text opener against a picture opener.

Owner, 2026-11-24 ("Yes" to three tests from yuv.mehta's "fear edition" carousel, docs/instagram-saves.md): one of our
best films exactly as it posted, opened by a yellow card in his layout that names what most people give a skier, struck
out. The same film with and without the card is the test. The card is drawn here; the film is not touched.

    python brand/reels/card_open.py            make every card film below into brand/reels/<brand>/cuts/<name>.mp4

Nothing here posts. The words pass the same bans as the stills (stills.words_bad). The cut is made only once its piece
has passed stages 1 to 3 (experts/CONTEXT.md), and stage 4 is written here when the made film passes its check."""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO))
import pieces                               # noqa: E402
import stills                               # noqa: E402

W, H, FPS = 1080, 1920, 30
YELLOW, INK = (228, 192, 64), (26, 24, 20)
SERIF = REPO / "brand/fonts/DMSerifDisplay-Regular.ttf"
ITALIC = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
ARROW = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

CARDS = {"old-man-winter": [
    dict(name="card-dad", film="dad-instant", label="what most people give a skier:", struck="socks.",
         after="what he\u2019ll\nactually wear", hold=1.8),
]}


def frame(c, t):
    """The card at t seconds: the label and the struck word at once, the strike drawn from 0.5 to 0.7 s, the answer
    from 0.8 s."""
    im = Image.new("RGB", (W, H), YELLOW)
    d = ImageDraw.Draw(im)
    x = 90
    d.text((x, 640), c["label"], font=ImageFont.truetype(ITALIC, 58), fill=INK)
    big = ImageFont.truetype(str(SERIF), 210)
    d.text((x, 700), c["struck"], font=big, fill=INK)
    k = min(max((t - 0.5) / 0.2, 0), 1)
    if k:
        w = d.textlength(c["struck"], font=big)
        y = 700 + big.getbbox(c["struck"])[1] + (big.getbbox(c["struck"])[3] - big.getbbox(c["struck"])[1]) * 0.55
        d.line([(x - 10, y), (x - 10 + (w + 20) * k, y)], fill=INK, width=14)
    if t >= 0.8:
        mid = ImageFont.truetype(str(SERIF), 124)
        y = 1030
        for row in c["after"].split("\n"):
            d.text((x, y), row, font=mid, fill=INK)
            y += 140
        d.text((x + d.textlength(c["after"].split("\n")[-1] + " ", font=mid), y - 140 + 18), "↓",
               font=ImageFont.truetype(ARROW, 118), fill=INK)
    return im


def make(brand, c):
    film = REPO / "brand/reels" / brand / "films" / f"{c['film']}.mp4"
    out = REPO / "brand/reels" / brand / "cuts" / f"{c['name']}.mp4"
    out.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        n = round(c["hold"] * FPS)
        for i in range(n):
            frame(c, i / FPS).save(Path(tmp) / f"{i:04d}.png")
        card = Path(tmp) / "card.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", str(Path(tmp) / "%04d.png"),
                        "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-shortest", "-c:v", "libx264",
                        "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", str(card)], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(card), "-i", str(film), "-filter_complex",
                        "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]",
                        "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac",
                        "-movflags", "+faststart", str(out)], check=True)
    return out, film


def check(out, film, c):
    """The made film is the card plus the whole film: phone shape, its length the two added, under 10 MB."""
    def probe(p):
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height:format=duration", "-of",
                            "default=nw=1", str(p)], capture_output=True, text=True).stdout
        v = dict(x.split("=") for x in r.split())
        return int(v["width"]), int(v["height"]), float(v["duration"])
    w, h, dur = probe(out)
    want = probe(film)[2] + c["hold"]
    bad = []
    if (w, h) != (W, H):
        bad.append(f"{w} by {h}, not {W} by {H}")
    if abs(dur - want) > 0.15:
        bad.append(f"{dur:.2f} s, not {want:.2f} s")
    if out.stat().st_size > 10_000_000:
        bad.append(f"{out.stat().st_size} bytes, over 10 MB")
    return bad, f"{w} by {h}, {dur:.2f} s ({c['hold']} s card and the whole of {c['film']})"


def main():
    for brand, cards in CARDS.items():
        for c in cards:
            bad = stills.words_bad(brand, dict(line=c["label"] + "\n" + c["struck"], under=c["after"]))
            if bad:
                raise SystemExit(f"{c['name']}: " + "; ".join(bad))
            staged = pieces.gate(brand, c["name"], 3)
            if staged:
                print(f"{c['name']}: NOT CUT, its stages 1 to 3 are not done: " + "; ".join(staged))
                continue
            out, film = make(brand, c)
            bad, note = check(out, film, c)
            pieces.write_cut(brand, c["name"], "brand/reels/card_open.py", out, bad, note)
            print(out, "FAILED: " + "; ".join(bad) if bad else note)


if __name__ == "__main__":
    main()
