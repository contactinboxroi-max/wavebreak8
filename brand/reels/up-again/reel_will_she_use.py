"""Up Again film 3, "will-she-use" (stage 3, solution aware): experts/brands/up-again/briefs/2026-12-03-funnel-batch.md.
The supplier's own photo of the 4 step steps with the first three days plan on cards (the plan is the live page's: thanks.html).
No AI dog: the AI climb clip showed 3 tiers, the real steps have 4, so it is not used. The payoff is the plan itself, not a claimed result.
Words are checked against studio.SAFE scaled to 720 wide (x 80 to 640, y 67 to 880).

    python brand/reels/up-again/reel_will_she_use.py        writes will-she-use.mp4 (silent) and will-she-use-sheet.jpg"""
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

HERE = Path(__file__).parent
REPO = HERE.parent.parent.parent
IMG = REPO / "cloudflare/upagain/public/img/steps-grey.jpg"
W, H, FPS, SECS = 720, 1280, 24, 8.5
SAFE = (80, 67, 640, 880)
PAPER, INK, AMBER = (244, 239, 230), (40, 36, 32), (226, 140, 20)
GEO = "C:/Windows/Fonts/georgiab.ttf"
F = lambda p, s: ImageFont.truetype(p, s)
PHOTO = Image.open(IMG).convert("RGB").resize((560, 560))
OX, OY, K = 80, 330, 560 / 640


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def words(d, lines, y, size, alpha=1.0, fill=INK):
    for k, line in enumerate(lines):
        f = F(GEO, size)
        x0, y0, x1, y1 = d.textbbox((W / 2, y + k * size * 1.22), line, font=f, anchor="ma")
        assert x0 >= SAFE[0] and x1 <= SAFE[2] and y0 >= SAFE[1] and y1 <= SAFE[3], f"outside the safe zone: {line!r} {x0, y0, x1, y1}"
        col = tuple(int(c * alpha + PAPER[i] * (1 - alpha)) for i, c in enumerate(fill))
        d.text((W / 2, y + k * size * 1.22), line, font=f, fill=col, anchor="ma")


def marker(d, n, x, y, alpha=1.0):
    px, py = OX + x * K, OY + y * K
    col = tuple(int(c * alpha + 255 * (1 - alpha)) for c in AMBER)
    d.ellipse([px - 26, py - 26, px + 26, py + 26], fill=col, outline=(255, 255, 255), width=4)
    d.text((px, py), str(n), font=F(GEO, 34), fill=(255, 255, 255), anchor="mm")


def frame(t):
    im = Image.new("RGB", (W, H), PAPER)
    im.paste(PHOTO, (OX, OY))
    d = ImageDraw.Draw(im)
    if t < 2.4:
        words(d, ["Old dog won't use", "the steps?", "A 3 day plan."], 110, 44)
    elif t < 4.2:
        a = ease((t - 2.4) / 0.25)
        words(d, ["Treat on step 1"], 160, 52, alpha=a)
        marker(d, 1, 200, 418, a)
    elif t < 6.0:
        a = ease((t - 4.2) / 0.25)
        words(d, ["Then step 2"], 160, 52, alpha=a)
        marker(d, 1, 200, 418, 1.0)
        marker(d, 2, 275, 312, a)
    elif t < 7.3:
        a = ease((t - 6.0) / 0.25)
        words(d, ["Short tries,", "a few times a day."], 130, 48, alpha=a)
    else:
        veil = Image.blend(im, Image.new("RGB", (W, H), PAPER), 0.94)
        im = veil; d = ImageDraw.Draw(im)
        words(d, ["Short and happy", "beats long and pushy."], 330, 44)
        words(d, ["Link in bio"], 560, 54)
    return im


def main():
    out = HERE / "will-she-use.mp4"
    ff = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                           "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    n = int(SECS * FPS); shots = []
    for i in range(n):
        im = frame(i / FPS)
        ff.stdin.write(np.asarray(im).tobytes())
        if i in (0, 70, 120, 165, 190):
            shots.append(im.resize((240, 427)))
    ff.stdin.close(); ff.wait()
    sheet = Image.new("RGB", (240 * len(shots), 427))
    for k, im in enumerate(shots):
        sheet.paste(im, (240 * k, 0))
    sheet.save(HERE / "will-she-use-sheet.jpg")
    print("wrote", out, n, "frames")


if __name__ == "__main__":
    main()
