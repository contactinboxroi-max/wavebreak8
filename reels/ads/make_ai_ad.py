"""Indirect necklace ad (third argument "drawn": the code-drawn opening, full frame, no AI note;
"full": an AI clip shown full frame, with the AI note), PetLab's shape: the hidden problem drawn (AI clip, no product), then the real
product. 1080x1920, silent, about 14 s.  usage: make_ai_ad.py <ai_clip.mp4> <out.mp4>"""
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REPO = Path("/home/user/wavebreak8")
F = REPO / "brand" / "fonts"
W, H = 1080, 1920
TMP = Path("/tmp/ai_ad_parts")
TMP.mkdir(exist_ok=True)
clip, out = sys.argv[1], sys.argv[2]
DRAWN = sys.argv[3:] == ["drawn"]
FULL = DRAWN or sys.argv[3:] == ["full"]  # "full": an AI clip that already leaves room for the words at the top
INK, PAPER = (26, 26, 26), (246, 243, 238)


def font(name, size):
    return ImageFont.truetype(str(F / name), size)


def band(d, lines, y, fnt, fg=(255, 255, 255), bg=INK):
    for line in lines:
        x0, y0, x1, y1 = d.textbbox((0, 0), line, font=fnt)
        w, h = x1 - x0, y1 - y0
        px, py = 30, 22
        d.rectangle(((W - w) // 2 - px, y, (W + w) // 2 + px, y + h + 2 * py), fill=bg)
        d.text(((W - w) // 2 - x0, y + py - y0), line, font=fnt, fill=fg)
        y += h + 2 * py - 4
    return y


def strip(d, y):
    s = "CARD + GIFT BOX INCLUDED  -  FREE US SHIPPING  -  30 DAY FULL REFUND"
    f = font("Inter-SemiBold.otf", 34)
    while d.textbbox((0, 0), s, font=f)[2] > W - 180:
        f = font("Inter-SemiBold.otf", f.size - 1)
    x0, y0, x1, y1 = d.textbbox((0, 0), s, font=f)
    w, h = x1 - x0, y1 - y0
    d.rounded_rectangle(((W - w) // 2 - 28, y, (W + w) // 2 + 28, y + h + 40), radius=(h + 40) // 2, fill=PAPER)
    d.text(((W - w) // 2 - x0, y + 20 - y0), s, font=f, fill=INK)


serif = font("DMSerifDisplay-Regular.ttf", 84)

# Overlay for the AI shot: the hook, transparent elsewhere. Small "AI-made scene" note, bottom.
ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(ov)
y = band(d, ["The sign a gift", "will disappoint:"], 150, font("DMSerifDisplay-Regular.ttf", 70))
band(d, ["the photo shows more than the box holds."], y + 12, font("DMSerifDisplay-Regular.ttf", 44), INK, PAPER)
note = font("Inter-Regular.otf", 26)
if not DRAWN:
    d.text((40, H - 330), "AI-made scene", font=note, fill=(255, 255, 255, 200))
ov.save(TMP / "ov1.png")

# Real shot: the listing's card photo on a blurred real ground, line on top.
card = Image.open(REPO / "kit images/daughter_neck_card.png").convert("RGB").resize((1000, 1000), Image.LANCZOS)
hero = Image.open(REPO / "kit images/daughter_neck_hero.png").convert("RGB")
from PIL import ImageFilter, ImageEnhance
bg = hero.resize((H, H)).crop(((H - W) // 2, 0, (H - W) // 2 + W, H))
bg = ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(28))).enhance(0.55)
f2 = bg.copy()
f2.paste(card, ((W - 1000) // 2, 520))
d = ImageDraw.Draw(f2)
band(d, ["Ours ships exactly", "what is in this photo."], 250, font("DMSerifDisplay-Regular.ttf", 76))
f2.save(TMP / "f2.png")

# End card: the still ad itself (same promise line, card photo, three facts) plus the order-by date.
f3 = bg.copy()
f3.paste(card.resize((960, 960), Image.LANCZOS), ((W - 960) // 2, 525))
d = ImageDraw.Draw(f3)
band(d, ["To My Daughter.", "Love, Your Dad."], 255, font("DMSerifDisplay-Regular.ttf", 92))
strip(d, 1515)
band(d, ["Order by Nov 21"], 1600, font("Inter-SemiBold.otf", 40), INK, (255, 214, 102))
f3.save(TMP / "f3.png")

first = (f"[0:v]fps=30,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1[a];" if FULL else
         f"[0:v]fps=30,setsar=1,split[s1][s2];[s1]scale={W}:{H},boxblur=30:2,eq=brightness=-0.12[bg];"
         f"[s2]scale=864:1536[fg];[bg][fg]overlay=108:384[a];")
vf_ai = (first +
         f"[a][1:v]overlay=0:0,trim=duration=5,setpts=PTS-STARTPTS[v0];"
         f"[2:v]scale=8*{W}:-1,zoompan=z='min(zoom+0.0009,1.12)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=150:s={W}x{H}:fps=30,setsar=1[v1];"
         f"[3:v]scale={W}:{H},fps=30,setsar=1,trim=duration=4,setpts=PTS-STARTPTS[v2];"
         f"[v0][v1][v2]concat=n=3:v=1:a=0,format=yuv420p[v]")
cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", clip, "-loop", "1", "-i", str(TMP / "ov1.png"),
       "-i", str(TMP / "f2.png"), "-loop", "1", "-t", "4", "-i", str(TMP / "f3.png"),
       "-filter_complex", vf_ai, "-map", "[v]", "-c:v", "libx264", "-crf", "20", "-preset", "medium",
       "-movflags", "+faststart", "-t", "14", out]
subprocess.run(cmd, check=True)
print(out)
