"""The two real screens of the Day 1 film (experts/brands/old-man-winter/briefs/2026-11-29-show-the-work.md).

    python day-1-compose.py crop <shot with the chat> <shot with the top of the inbox>
        cuts the message bubble and the five inbox rows out of two screenshots of the brand's own Instagram
        messages (taken 2026-11-29 in the owner's Chrome, page zoomed 2.2, English with ?hl=en) and blurs every
        other account's name and picture. Writes day-1-bubble.png and day-1-row-1.png to day-1-row-5.png here.
        Nothing else in the pictures is changed. The Georgia Tech row is joined from the two screenshots: each
        shows half of it, at two scroll positions of the same list.
    python day-1-compose.py clips <folder>
        builds two short phone-shaped clips from those pictures: the message sliding up to show the link's own
        picture, and the inbox rows arriving one by one. Each drifts a little closer the whole time, so no two
        frames are the same.
"""
import pathlib
import subprocess
import sys

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
W, H, FPS, BG = 1080, 1920, 30, (17, 17, 17)
FONT = HERE.parents[2] / "fonts" / "Inter-Regular.otf"


def blur(img, boxes, r=14):
    for (x0, y0, x1, y1) in boxes:
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(img.width, x1), min(img.height, y1)
        img.paste(img.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(r)), (x0, y0))
    return img


def crop(chat, top):
    a, b = Image.open(chat).convert("RGB"), Image.open(top).convert("RGB")
    bubble = blur(a.copy(), [(1118, 4, 1330, 40), (1072, 40, 1282, 76), (1296, 76, 1446, 112)]).crop((1053, 0, 1476, 784))
    bubble.save(HERE / "day-1-bubble.png")
    # a row is 718 wide and 130 tall; in its own coordinates: the picture, the name line, the name inside the preview
    face, name = (36, 6, 152, 124), (160, 18, 612, 64)
    rows = [(b.crop((130, 580, 848, 710)), [face, name, (252, 66, 482, 104)]),               # UMass
            (None, [face, name, (252, 66, 594, 104)]),                                       # Georgia Tech, joined below
            (a.crop((130, 58, 848, 188)), [face, name, (252, 66, 594, 104)]),                # Charlotte
            (a.crop((130, 188, 848, 318)), [face, name, (160, 66, 598, 104)]),               # the one that did not arrive
            (a.crop((130, 318, 848, 448)), [face, name, (252, 66, 376, 104)])]               # Lace Up Joy
    gt = Image.new("RGB", (718, 130), "white")
    gt.paste(b.crop((130, 710, 848, 782)), (0, 0))
    gt.paste(a.crop((130, 0, 848, 58)), (0, 72))
    rows[1] = (gt, rows[1][1])
    for k, (row, boxes) in enumerate(rows, 1):
        blur(row, boxes).save(HERE / f"day-1-row-{k}.png")


def write(frames, out):
    p = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p",
                          str(out)], stdin=subprocess.PIPE)
    for f in frames:
        p.stdin.write(f.tobytes())
    p.stdin.close()
    p.wait()


def note(page, words):
    """The small honest label, under the film's own line and above the screen (the tool's corner label would
    sit on top of the screen, so these scenes carry none)."""
    d, f = ImageDraw.Draw(page), ImageFont.truetype(str(FONT), 30)
    d.text(((W - d.textlength(words, font=f)) / 2, 506), words, font=f, fill=(170, 170, 170))


def closer(page, k):
    """The page a little closer (k from 1.0 up), about a point just under the middle."""
    w, h = round(W * k), round(H * k)
    big = page.resize((w, h), Image.BICUBIC)
    x, y = (w - W) // 2, round((h - H) * 0.55)
    return big.crop((x, y, x + W, y + H))


def clips(folder, seconds=2.0):
    folder = pathlib.Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    n = round(seconds * FPS)
    # 1. the message: it starts on the words and slides up until the link's picture, a real buyer in the grin, is whole
    bubble = Image.open(HERE / "day-1-bubble.png").convert("RGB")
    bw = 840
    bubble = bubble.resize((bw, round(bubble.height * bw / bubble.width)), Image.LANCZOS)
    frames = []
    for i in range(n):
        page = Image.new("RGB", (W, H), BG)
        page.paste(bubble, ((W - bw) // 2, 580 - round(330 * i / (n - 1))))
        page.paste(BG, (0, 0, W, 560))                      # the film's own line sits up here
        note(page, "Our real message. Name covered.")
        frames.append(closer(page, 1.0 + 0.04 * i / (n - 1)))
    write(frames, folder / "dm-sent-pan.mp4")
    # 2. the inbox: five rows, each ending on our own message, arriving one by one
    rows = [Image.open(HERE / f"day-1-row-{k}.png").convert("RGB") for k in range(1, 6)]
    rw = 1000
    rows = [r.resize((rw, round(r.height * rw / r.width)), Image.LANCZOS) for r in rows]
    rh, frames = rows[0].height, []
    for i in range(n):
        page = Image.new("RGB", (W, H), BG)
        for k, row in enumerate(rows):
            t = (i - (2 + 6 * k)) / 5                       # a row takes five frames to arrive, six frames apart
            if t <= 0:
                continue
            t = min(t, 1.0)
            shown = Image.blend(Image.new("RGB", row.size, BG), row, t)
            page.paste(shown, ((W - rw) // 2, 580 + k * (rh + 10) + round(36 * (1 - t))))
        note(page, "Our real inbox. Names covered.")
        frames.append(closer(page, 1.0 + 0.04 * i / (n - 1)))
    write(frames, folder / "dm-inbox-pop.mp4")


if __name__ == "__main__":
    if sys.argv[1] == "crop":
        crop(sys.argv[2], sys.argv[3])
    else:
        clips(sys.argv[2])
    print("ok")
