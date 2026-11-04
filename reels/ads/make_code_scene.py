"""The no-AI version of the necklace ad's opening: the store's mascot looks up at a worried cartoon
cloud raining question marks over a closed gift box. Drawn in code, 5 s, 1080x1920, 30 fps.
usage: python reels/ads/make_code_scene.py <out.mp4>"""
import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
import compose_video as V  # noqa: E402  (the mascot is drawn there)

W, H, FPS, N = 1080, 1920, 30, 150
TABLE = 1450
BOX_X, BOX_W, BOX_H = 640, 360, 290
RED, RED_DARK, GOLD = (196, 38, 46), (150, 26, 34), (226, 182, 72)
QFONT = ImageFont.truetype(str(REPO / "brand/fonts/DMSerifDisplay-Regular.ttf"), 92)


def ground():
    """Evening wall with soft warm lights, and a wooden table. Drawn once."""
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(TABLE):
        t = y / TABLE
        d.line([(0, y), (W, y)], fill=(int(78 + 130 * t), int(62 + 88 * t), int(92 + 14 * t)))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    for x, y, r in [(150, 520, 26), (300, 700, 18), (880, 480, 30), (960, 760, 20), (760, 640, 14),
                    (90, 900, 16), (1000, 1050, 22), (420, 420, 12)]:
        g.ellipse([x - r, y - r, x + r, y + r], fill=(255, 205, 120, 170))
    img.paste(glow.filter(ImageFilter.GaussianBlur(14)), (0, 0), glow.filter(ImageFilter.GaussianBlur(14)))
    for y in range(TABLE, H):
        t = (y - TABLE) / (H - TABLE)
        d.line([(0, y), (W, y)], fill=(int(128 - 40 * t), int(80 - 28 * t), int(50 - 18 * t)))
    for k in range(6):
        y = TABLE + 60 + k * 75
        d.line([(0, y), (W, y + 8)], fill=(96, 58, 36), width=3)
    d.rectangle([0, TABLE, W, TABLE + 10], fill=(160, 104, 66))
    return img


def gift(d):
    x0, x1 = BOX_X - BOX_W // 2, BOX_X + BOX_W // 2
    top = TABLE - BOX_H
    d.ellipse([x0 - 10, TABLE - 14, x1 + 10, TABLE + 22], fill=(70, 42, 28))           # shadow
    d.rectangle([x0, top + 40, x1, TABLE], fill=RED)
    d.rectangle([x1 - 60, top + 40, x1, TABLE], fill=RED_DARK)
    d.rectangle([x0 - 16, top, x1 + 16, top + 60], fill=RED)                            # lid
    d.rectangle([x1 - 44, top, x1 + 16, top + 60], fill=RED_DARK)
    d.rectangle([BOX_X - 22, top, BOX_X + 22, TABLE], fill=GOLD)                         # ribbon
    d.rectangle([x0 - 16, top + 18, x1 + 16, top + 42], fill=GOLD)
    for s in (-1, 1):                                                                    # bow
        d.ellipse([BOX_X + s * 20 - (90 if s < 0 else 0), top - 70, BOX_X + s * 20 + (0 if s < 0 else 90), top + 6],
                  outline=GOLD, width=20)
    d.ellipse([BOX_X - 24, top - 30, BOX_X + 24, top + 14], fill=GOLD)


def cloud(img, f):
    cx, cy = BOX_X, 760 + 16 * math.sin(f / 9)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    puffs = [(-150, 20, 85), (-70, -40, 110), (40, -55, 120), (140, 0, 90), (0, 40, 100), (-90, 45, 80), (100, 45, 80)]
    for dx, dy, r in puffs:                                                              # outline
        d.ellipse([cx + dx - r - 6, cy + dy - r - 6, cx + dx + r + 6, cy + dy + r + 6], fill=(150, 156, 170, 255))
    for dx, dy, r in puffs:
        d.ellipse([cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r], fill=(246, 247, 251, 255))
    blink = 66 <= f % 75 <= 70
    for ex in (-48, 48):                                                                 # worried eyes
        if blink:
            d.line([cx + ex - 14, cy, cx + ex + 14, cy], fill=(40, 40, 52), width=7)
        else:
            d.ellipse([cx + ex - 13, cy - 16, cx + ex + 13, cy + 16], fill=(40, 40, 52))
        inner, outer = (ex + 22, ex - 24) if ex < 0 else (ex - 22, ex + 24)                # worried: inner ends up
        d.line([cx + outer, cy - 32, cx + inner, cy - 50], fill=(90, 92, 108), width=7)
    d.arc([cx - 34, cy + 34, cx + 34, cy + 74], 200, 340, fill=(40, 40, 52), width=7)  # frown
    for k in range(7):                                                                   # rain
        x = cx - 150 + k * 50
        y = cy + 110 + ((f * 9 + k * 37) % 200)
        if y < TABLE - BOX_H - 90:
            d.ellipse([x - 7, y - 14, x + 7, y + 10], fill=(150, 190, 235, 230))
    for k in range(3):                                                                   # question marks
        t = ((f + k * 50) % 150) / 150
        x = cx + (-170, 30, 190)[k] + 20 * math.sin(f / 12 + k)
        y = cy - 140 - 300 * t
        a = int(255 * min(1, 5 * t) * min(1, 2.2 * (1 - t)))
        d.text((x, y), "?", font=QFONT, fill=(255, 255, 255, a), anchor="mm")
    img.alpha_composite(lay)


def frame(base, f):
    img = base.copy().convert("RGBA")
    d = ImageDraw.Draw(img)
    gift(d)
    cloud(img, f)
    face = "blink" if 100 <= f % 120 <= 104 else "open"
    look = (0.55, -0.45) if f > 40 else (0.6, 0.1)                                      # at the box, then up
    m = V._mascot_frame(f, face, look)
    m = m.crop(m.getbbox()) if m.getbbox() else m
    k = 440 / m.height
    m = m.resize((int(m.width * k), 440), Image.LANCZOS)
    img.alpha_composite(m, (30, TABLE - 440 + 10))
    return img.convert("RGB")


def main(out):
    base = ground()
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18",
                          "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for f in range(N):
        p.stdin.write(frame(base, f).tobytes())
    p.stdin.close()
    p.wait()
    print(out)


if __name__ == "__main__":
    main(sys.argv[1])
