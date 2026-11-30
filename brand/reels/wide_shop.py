"""wide_shop.py: the one wide (16:9) video on the brand's YouTube channel that a Short's "Related video" link opens.

Why it exists (owner, 2026-11-30): a Short cannot carry a link a viewer can tap, in its description or its comments
(YouTube Help, "Sharing links with your audiences"). It can point to another video on the same channel, and a normal
video's description can hold a link that opens the shop. So every Short points here, and this video's description
holds the shop link. About 68,000 Shorts views had brought 3 page visits before it.

    python brand/reels/wide_shop.py            writes footage/reels/old-man-winter/wide-shop.mp4 and a frame sheet

Left: scenes already posted (the dad pulling the face on, the stare, the face stretched from the box, the crew), tagged
AI-made. Right, three panels: the real product photo, real buyers' own photos, the prices from the page's own record.
Prices are read from product data/own_page_masks.json at run time, never typed here.
"""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
import imageio_ffmpeg  # noqa: E402

FF = imageio_ffmpeg.get_ffmpeg_exe()
W, H = 1920, 1080
PAPER, DEEP, RED, INK, SOFT = "#FAF7F0", "#24352B", "#C4551F", "#1F2A24", "#6B6A60"   # the mask page's own colours
IMG = REPO / "cloudflare/pages/public/masks/img"
SCENES = REPO / "footage/scenes/old-man-winter"
LEFT = ["dad-on", "dad-thermo", "box-stretch", "duo"]          # 17.87 s in all
FILM_W, FILM_X = 608, 96
PANEL_X, PANEL_W = 800, 1024
CUTS = (6.0, 12.0)                                              # the panel changes at these seconds
LENGTH = 17.8                                                   # seconds: the four left scenes end to end


def font(name, size):
    return ImageFont.truetype(str(HERE.parent / "fonts" / name), size)


def centred(d, y, text, f, fill):
    w = d.textlength(text, font=f)
    d.text((PANEL_X + (PANEL_W - w) / 2, y), text, font=f, fill=fill)


def base():
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    d.text((PANEL_X, 56), "OLD MAN WINTER CO.", font=font("Inter-SemiBold.otf", 30), fill=SOFT)
    return im, d


def fit(path, box_w, box_h):
    im = Image.open(path).convert("RGB")
    s = min(box_w / im.width, box_h / im.height)
    return im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)


def panels(out):
    facts = json.loads((REPO / "product data/own_page_masks.json").read_text(encoding="utf-8"))
    one, three = facts["offers"]["1"]["price"], facts["offers"]["3"]["price"]
    big, mid, small = font("ArchivoBlack-Regular.ttf", 104), font("InterDisplay-Bold.otf", 58), font("Inter-Regular.otf", 34)
    # 1: what it is, on the real product photo
    im, d = base()
    centred(d, 150, "It's a ski mask.", big, DEEP)
    p = fit(IMG / "pack3.jpg", PANEL_W, 420)
    im.paste(p, (PANEL_X + (PANEL_W - p.width) // 2, 330))
    centred(d, 790, "Three faces in the pack.", mid, INK)
    centred(d, 880, "Real product photo", small, SOFT)
    im.save(out / "panel-1.png")
    # 2: real buyers' own photos
    im, d = base()
    centred(d, 130, "Real buyers' own photos", mid, DEEP)
    p = fit(IMG / "buyers.jpg", PANEL_W, 760)
    im.paste(p, (PANEL_X + (PANEL_W - p.width) // 2, 230))
    im.save(out / "panel-2.png")
    # 3: the prices of the page's own record, and where the link is
    im, d = base()
    centred(d, 170, f"1 mask ${float(one):.2f}", big, DEEP)
    centred(d, 310, f"3 pack ${float(three):.2f}", big, DEEP)
    centred(d, 480, "Free US shipping · 30 day refund", mid, INK)
    bw, bh, by = 860, 150, 660
    bx = PANEL_X + (PANEL_W - bw) // 2
    d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=28, fill=RED)
    t, f = "Shop: link in the description", font("InterDisplay-Bold.otf", 54)
    d.text((bx + (bw - d.textlength(t, font=f)) / 2, by + 40), t, font=f, fill="white")
    im.save(out / "panel-3.png")
    return [out / f"panel-{i}.png" for i in (1, 2, 3)]


def build():
    out = REPO / "footage/reels/old-man-winter"
    work = out / "wide-shop-work"
    work.mkdir(parents=True, exist_ok=True)
    p1, p2, p3 = panels(work)
    tag = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(tag).text((FILM_X + 16, H - 60), "AI-made scenes", font=font("Inter-SemiBold.otf", 28), fill="white",
                             stroke_width=3, stroke_fill="black")
    tag.save(work / "tag.png")
    ins = []
    for s in LEFT:
        ins += ["-i", str(SCENES / f"{s}.mp4")]
    n = len(LEFT)
    # an eighth larger and cut from the top: the bottom strip, where Gemini leaves its star on the crew scene (at about
    # nine tenths of the height), is out
    cat = "".join(f"[{i}:v]scale=686:1220,crop={FILM_W}:{H}:39:0,setsar=1,fps=30[v{i}];" for i in range(n)) \
        + "".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[film];"
    a, b = CUTS
    graph = (cat
             # the panels are whole pictures, so the film goes over them, and the tag over the film
             + f"[{n}:v][{n + 1}:v]overlay=0:0:enable='between(t,{a},{b})'[x1];"
             + f"[x1][{n + 2}:v]overlay=0:0:enable='gte(t,{b})'[x2];"
             + f"[x2][film]overlay={FILM_X}:0[x3];"
             + f"[x3][{n + 3}:v]overlay=0:0[out]")
    film = out / "wide-shop.mp4"
    cmd = [FF, "-loglevel", "error", "-y", *ins, "-loop", "1", "-i", str(p1), "-loop", "1", "-i", str(p2), "-loop", "1", "-i",
           str(p3), "-loop", "1", "-i", str(work / "tag.png"), "-stream_loop", "-1", "-i", str(out / "im-84.mp4"),
           # the looping pictures and tune never end by themselves: the length is stated (the left film's own)
           "-filter_complex", graph, "-map", "[out]", "-map", f"{n + 4}:a", "-t", f"{LENGTH}", "-c:v", "libx264", "-crf", "18",
           "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "160k", str(film)]
    subprocess.run(cmd, check=True)
    sheet = out / "wide-shop-sheet.jpg"
    subprocess.run([FF, "-loglevel", "error", "-y", "-i", str(film), "-vf", "fps=1/2,scale=640:-1,tile=3x3", "-frames:v", "1",
                    "-q:v", "4", str(sheet)], check=True)
    print(film, f"{film.stat().st_size / 1e6:.2f} MB")
    print(sheet)


if __name__ == "__main__":
    sys.exit(build())
