"""Two-shot gift films (the 7.5M "I think I won white elephant this year" shape, brief
experts/brands/old-man-winter/briefs/2026-11-27-mask-push.md): shot 1 the gift unwrapped, shot 2 the same gift
wrapped, one line held over both, then the real product photo (charter goal 7: a post that shows an AI-made product
ends on the real photo). 1080 x 1920, 30 a second, the store's own licensed music.

    python brand/reels/gift_two_shot.py [name ...]     render into footage/reels/<name>.mp4

Nothing here posts. The check after it: python brand/reels/machine.py check footage/reels/<name>.mp4"""
import subprocess
import sys
import tempfile
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "reels/ads/balaclava-3pack"))
from studio import font  # noqa: E402
import pieces  # noqa: E402  (stage 4 is written by the tool, experts/CONTEXT.md)

W, H, FPS = 1080, 1920, 30
STILLS = REPO / "footage/gemini/stills"
FILMS = {
    "won-white-elephant": dict(shots=[("won-masks-01.jpg", 3.5), ("won-wrapped-01.jpg", 3.5)],
                               line="I think I won white\nelephant this year",
                               real=REPO / "kit images/balaclava_3pack_hero.png", real_label="The real 3 pack",
                               track=REPO / "reels/music/mixkit-comical-2.mp3", start=30.0),
    "santa-under-20": dict(shots=[("santa-desk-01.jpg", 3.5), ("santa-wrapped-01.jpg", 3.5)],
                           line="Secret Santa said\nunder $20. I think I won.",
                           real=REPO / "cloudflare/pages/public/masks/img/big-grin.jpg", real_label="The real mask, $18",
                           track=REPO / "reels/music/mixkit-just-kidding-11.mp3", start=21.0),
}
REAL_SECONDS = 1.5
AI_LABEL = "AI-made pictures"


def fit(im):
    """Fill 1080 x 1920 from the centre."""
    k = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    return im.crop((x, y, x + W, y + H))


def line_on(im, text, top=300, size=72):
    """The held line, white with a dark edge, as phone apps draw it."""
    d = ImageDraw.Draw(im)
    f = font("Inter-SemiBold.otf", size)
    y = top
    for row in text.split("\n"):
        w = d.textlength(row, font=f)
        d.text((W / 2 - w / 2, y), row, font=f, fill="white", stroke_width=5, stroke_fill=(20, 20, 20))
        y += size + 18
    return im


def small(im, text, fill=(255, 255, 255)):
    d = ImageDraw.Draw(im)
    f = font("Inter-Regular.otf", 30)
    d.text((32, H - 70), text, font=f, fill=fill, stroke_width=2, stroke_fill=(30, 30, 30))
    return im


def real_frame(path, label):
    """The real product photo on the page's cream, its label under it."""
    im = Image.new("RGB", (W, H), (243, 233, 210))
    p = Image.open(path).convert("RGBA")
    k = min(960 / p.width, 1200 / p.height)
    p = p.resize((round(p.width * k), round(p.height * k)), Image.LANCZOS)
    im.paste(p, ((W - p.width) // 2, (H - p.height) // 2), p)
    d = ImageDraw.Draw(im)
    f = font("Inter-SemiBold.otf", 64)
    w = d.textlength(label, font=f)
    d.text((W / 2 - w / 2, H - 330), label, font=f, fill=(36, 53, 43))
    return small(im, "Real product photo", fill=(106, 100, 85))


def render(name):
    spec = FILMS[name]
    out = REPO / "footage/reels" / f"{name}.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    with tempfile.TemporaryDirectory() as tmp:
        frames, n = Path(tmp), 0
        def push(src, count, amount):
            """A slow push in, sub-pixel each frame so no two frames are alike (the machine's check)."""
            for i in range(count):
                z = 1 + amount * i / max(1, count - 1)
                cw, ch = src.width / z, src.height / z
                x0, y0 = (src.width - cw) / 2, (src.height - ch) / 2
                yield src.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))

        for file, secs in spec["shots"]:
            src = Image.open(STILLS / file).convert("RGB")
            k = max(W / src.width, H / src.height)
            cw, ch = W / k, H / k
            src = src.crop((round((src.width - cw) / 2), round((src.height - ch) / 2), round((src.width + cw) / 2), round((src.height + ch) / 2)))
            for fr in push(src, round(secs * FPS), 0.06):
                small(line_on(fr, spec["line"]), AI_LABEL).save(frames / f"{n:05d}.jpg", quality=92)
                n += 1
        real = real_frame(spec["real"], spec["real_label"])
        big = real.resize((W * 2, H * 2), Image.LANCZOS)
        for fr in push(big, round(REAL_SECONDS * FPS), 0.04):
            fr.save(frames / f"{n:05d}.jpg", quality=92)
            n += 1
        dur = n / FPS
        subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(frames / "%05d.jpg"),
                        "-ss", str(spec["start"]), "-t", f"{dur:.3f}", "-i", str(spec["track"]),
                        "-filter_complex", f"[1:a]afade=t=in:d=0.2,afade=t=out:st={dur - 0.6:.3f}:d=0.6,loudnorm=I=-21:TP=-2:LRA=7,alimiter=limit=0.8[a]",
                        "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
                        "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    said = subprocess.run([sys.executable, str(HERE / "machine.py"), "check", str(out)], capture_output=True,
                          text=True, encoding="utf-8", errors="replace").stdout.strip().splitlines()
    problems = [] if said and said[-1].startswith("passes") else [said[-1] if said else "check did not run"]
    pieces.write_cut("old-man-winter", name, "brand/reels/gift_two_shot.py", out, problems,
                     f"{dur:.2f} s, {out.stat().st_size / 1e6:.2f} MB, audio 48 kHz at -21 LUFS")
    print(out, f"{dur:.2f}s", "; ".join(problems) or "passes the check")


if __name__ == "__main__":
    for name in (sys.argv[1:] or FILMS):
        render(name)
