"""Up Again film 4, "bed-fit" (stage 4, product aware): experts/brands/up-again/briefs/2026-12-03-funnel-batch.md.
Flat cards, no AI people: a bed drawn as a plain diagram, then the supplier's own size guide photo.
Sizes are the supplier's (Petfairs size guide, shown on the live page); nothing is added to them.
Words are checked against studio.SAFE scaled to 720 wide (x 80 to 640, y 67 to 880); the script refuses any outside it.

    python brand/reels/up-again/reel_bed_fit.py        writes bed-fit.mp4 (silent, 8 s) and bed-fit-sheet.jpg"""
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

HERE = Path(__file__).parent
REPO = HERE.parent.parent.parent
IMG = REPO / "cloudflare/upagain/public/img/maker-sizes.webp"
W, H, FPS, SECS = 720, 1280, 24, 8.0
SAFE = (80, 67, 640, 880)
PAPER, INK, AMBER, GREY = (244, 239, 230), (40, 36, 32), (226, 140, 20), (150, 146, 140)
GEO = "C:/Windows/Fonts/georgiab.ttf"
SANS = "C:/Windows/Fonts/arialbd.ttf"
F = lambda p, s: ImageFont.truetype(p, s)
GUIDE = Image.open(IMG).convert("RGB").resize((560, 560))


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def words(d, lines, y, size, fill=INK, alpha=1.0, font=GEO, gap=1.22):
    for k, line in enumerate(lines):
        f = F(font, size)
        x0, y0, x1, y1 = d.textbbox((W / 2, y + k * size * gap), line, font=f, anchor="ma")
        assert x0 >= SAFE[0] and x1 <= SAFE[2] and y0 >= SAFE[1] and y1 <= SAFE[3], f"outside the safe zone: {line!r} {x0, y0, x1, y1}"
        col = tuple(int(c * alpha + PAPER[i] * (1 - alpha)) for i, c in enumerate(fill))
        d.text((W / 2, y + k * size * gap), line, font=f, fill=col, anchor="ma")


def bed(d, grow, qalpha, ruler):
    floor, top = 800, 540
    d.line([(60, floor), (660, floor)], fill=GREY, width=4)                      # the floor
    d.rounded_rectangle([160, top, 640, top + 70], 18, fill=(228, 220, 205), outline=GREY, width=3)   # the mattress
    d.rectangle([150, top + 70, 650, top + 100], fill=(120, 96, 70))               # the frame
    d.rounded_rectangle([150, top - 120, 176, top + 100], 8, fill=(120, 96, 70))   # the headboard
    d.rounded_rectangle([190, top - 44, 330, top + 4], 20, fill=(250, 247, 240), outline=GREY, width=3)   # a pillow
    for x in (170, 620):
        d.rectangle([x, top + 100, x + 16, floor], fill=(120, 96, 70))             # the legs
    x = 108
    y1 = floor - (floor - top) * ease(grow)
    d.line([(x, floor), (x, y1)], fill=AMBER, width=12)
    d.polygon([(x - 18, y1 + 26), (x + 18, y1 + 26), (x, y1 - 4)], fill=AMBER) if grow > 0.05 else None
    d.line([(x - 22, floor), (x + 22, floor)], fill=AMBER, width=6)
    if ruler:
        for k in range(0, 24, 2):                                                    # a plain ruler beside the line, no number picked
            yy = floor - k * (floor - top) / 23.0
            d.line([(x + 14, yy), (x + 30 if k % 4 == 0 else x + 24, yy)], fill=GREY, width=3)
    if qalpha > 0:
        f = F(GEO, 64)
        col = tuple(int(c * qalpha + PAPER[i] * (1 - qalpha)) for i, c in enumerate(AMBER))
        d.text((x - 34, (floor + top) / 2), "?", font=f, fill=col, anchor="rm")


def frame(t):
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    if t < 5.0:
        a = 1.0
        if t < 2.5:
            words(d, ["Before you buy", "dog stairs,", "measure this."], 120, 46)
            bed(d, min(t / 2.2, 1.0), 0.5 + 0.5 * abs(np.sin(t * 3.0)), False)
        else:
            if t < 2.8:
                a = ease((t - 2.5) / 0.3)
            words(d, ["Floor to the top", "of the mattress."], 120, 46, alpha=a)
            bed(d, 1.0, 0.0, True)
            d.text((230, 705), "__ in", font=F(GEO, 40), fill=AMBER, anchor="lm") if t > 3.6 else None
    else:
        k = ease((t - 5.0) / 0.4)
        if t < 5.4:                                                                   # a short fade from the diagram to the guide
            bed(d, 1.0, 0.0, True)
            im2 = Image.new("RGB", (W, H), PAPER); im2.paste(GUIDE, (80, 300))
            im = Image.blend(im, im2, k)
            d = ImageDraw.Draw(im)
        else:
            im.paste(GUIDE, (80, 300))
        if t < 6.8:
            words(d, ["Top step 18 in.", "Beds up to about 23 in.", "Dogs up to 25 lb."], 100, 40, alpha=min(k + 0.01, 1.0))
        else:
            veil = Image.blend(im, Image.new("RGB", (W, H), PAPER), 0.94)
            im = veil; d = ImageDraw.Draw(im)
            words(d, ["Link in bio"], 460, 56)
    return im


def main():
    out = HERE / "bed-fit.mp4"
    ff = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                           "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    shots = {}
    n = int(SECS * FPS)
    for i in range(n):
        im = frame(i / FPS)
        ff.stdin.write(np.asarray(im).tobytes())
        if i in (0, 36, 60, 100, 132, 170):
            shots[i] = im.resize((240, 427))
    ff.stdin.close(); ff.wait()
    sheet = Image.new("RGB", (240 * len(shots), 427))
    for k, im in enumerate(shots.values()):
        sheet.paste(im, (240 * k, 0))
    sheet.save(HERE / "bed-fit-sheet.jpg")
    print("wrote", out, n, "frames")


if __name__ == "__main__":
    main()
