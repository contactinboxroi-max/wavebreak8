"""A group chat drawn as a clip (1080 x 1920, 30 a second, silent), for a film whose first shot is a phone screen.

Drawn here, not by a video tool: a video tool garbles writing on a screen, and drawn words cannot read as AI-made.
The look is a plain dark messaging app of our own (grey bubbles, names above), not a copy of any company's app.
The film's recipe lays the notification sound on the messages it names (machine.py, sfx).

    python brand/reels/chat.py           writes every chat below into footage/gemini/clips/<name>.mp4
"""
import subprocess

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw

from studio import FPS, H, REPO, RNG, W, caption, ease, font

# Each chat: the group's name, who is in it, its length in seconds, and its events (second, who, text); text None is
# that person typing until their next message. gta-skip: experts/brands/old-man-winter/briefs/2026-11-20-gta-v5.md.
CHATS = {
    # bed: the sound laid under the chat (file, second to start at): here the room of the one who skipped, heard faintly
    # before he is seen, so the film has no dead silence between messages
    # Owner, 2026-11-20: "I want to make sure he understands enough of what is going on so he's forced to ask himself
    # the question I want him to ask". Each message carries one fact: where they are and who is missing, that he
    # skips, what he skips, why and for how long.
    "chat-skip": dict(group="SKI TRIP \U0001F3D4️", members="Mike, Jake, Dave, you", seconds=4.0,
                      bed=(REPO / "footage/gemini/clips/skip-couch-01.mp4", 0.0), events=[
        (-0.3, "Mike", "We're at the lift.\nWhere are you Dave??"),     # already landed in the first frame
        (1.0, "Dave", "Not coming."),
        (1.8, "Mike", "It's the first day\nof the season!!"),
        (2.8, "Dave", "GTA 6 is out.\nI waited 13 years."),
    ]),
}

BUBBLE, NAME, BG = (38, 38, 40), (150, 150, 155), (0, 0, 0)
SIZE, PAD_X, PAD_Y, GAP, LEFT, TOP = 56, 34, 22, 16, 130, 150   # 2026-11-20: LEFT 130 (was 48), a tall phone cuts ~97 px
# off each side; smaller and higher (was 64 at 250) so the last message ends above y 1320, where Instagram's caption starts     # TOP: where the chat starts, so it sits mid screen
LINE = 68                                                           # from one wrapped line of a message to the next


def wrap(d, text, f, width):
    """A message broken into lines that fit the bubble: at each "\\n" first, then at spaces."""
    rows = []
    for part in text.split("\n"):
        row = ""
        for word in part.split():
            if row and d.textlength(f"{row} {word}", font=f) > width:
                rows.append(row)
                row = word
            else:
                row = f"{row} {word}".strip()
        rows.append(row)
    return rows


def frame(chat, t):
    im = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(im)
    # the header: a round group picture, the group's name and who is in it
    d.ellipse((W // 2 - 60, TOP, W // 2 + 60, TOP + 120), fill=(70, 70, 76))
    caption(im, "\U0001F3BF", TOP + 28, size=60, edge=False)
    caption(im, chat["group"], TOP + 140, size=48, edge=False)
    caption(im, chat["members"], TOP + 200, size=32, fill=NAME, name="Inter-Regular.otf", edge=False)
    d.line((0, TOP + 258, W, TOP + 258), fill=(30, 30, 32), width=2)
    y, last = TOP + 296, None
    events = chat["events"]
    for i, (at, who, text) in enumerate(events):
        if t < at:
            break
        if text is None and i + 1 < len(events) and t >= events[i + 1][0]:
            continue                                  # the typing dots end when the message lands
        k = ease((t - at) / 0.14)                     # a bubble lands a little small and settles
        if who != last:
            d.text((LEFT + 26, y), who, font=font("Inter-Regular.otf", 34), fill=NAME)
            y += 44
        f = font("Inter-SemiBold.otf", SIZE)
        rows = [] if text is None else wrap(d, text, f, W - 2 * LEFT - 2 * PAD_X - 60)
        w = 3 * 34 if text is None else max(d.textlength(r, font=f) for r in rows)
        bw, bh = w + 2 * PAD_X, SIZE + 2 * PAD_Y + LINE * (len(rows) - 1) * (text is not None)
        s = 0.85 + 0.15 * k
        x0, y0 = LEFT, y + bh * (1 - s) / 2
        d.rounded_rectangle((x0, y0, x0 + bw * s, y0 + bh * s), radius=44, fill=BUBBLE)
        if text is None:                              # three dots, one after another
            for j in range(3):
                on = 0.5 + 0.5 * abs(((t * 2.5 - j * 0.3) % 2) - 1)
                c = int(110 + 120 * on)
                cx, cy = x0 + PAD_X + 17 + j * 34, y0 + bh * s / 2
                d.ellipse((cx - 10, cy - 10, cx + 10, cy + 10), fill=(c, c, c))
        elif k > 0.35:
            for j, row in enumerate(rows):
                d.text((x0 + PAD_X, y0 + PAD_Y - 6 + j * LINE), row, font=f, fill=(245, 245, 245))
        y += bh + GAP
        last = who
    # a light grain, new every frame: a still screen then never repeats a frame, and it reads as filmed, not flat
    px = np.asarray(im.convert("RGB"), dtype=np.int16)
    px += RNG.integers(-4, 5, size=px.shape[:2], dtype=np.int16)[..., None]
    return Image.fromarray(np.clip(px, 0, 255).astype(np.uint8))


def write(name):
    chat = CHATS[name]
    out = REPO / "footage" / "gemini" / "clips" / f"{name}.mp4"
    bed, at = chat["bed"]
    enc = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt",
                            "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-ss", str(at), "-i", str(bed),
                            "-map", "0:v", "-map", "1:a", "-shortest", "-c:v", "libx264", "-crf", "12",
                            "-pix_fmt", "yuv420p", "-c:a", "aac", str(out)], stdin=subprocess.PIPE)
    for i in range(round(chat["seconds"] * FPS)):
        enc.stdin.write(frame(chat, i / FPS).tobytes())
    enc.stdin.close()
    enc.wait()
    print(out)


if __name__ == "__main__":
    for name in CHATS:
        write(name)
