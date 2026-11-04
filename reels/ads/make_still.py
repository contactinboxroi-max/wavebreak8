"""One still ad for the daughter necklace in Rellery's 7-month shape: promise line in a black band,
a close real photo, a strip of three facts. 1080x1920."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

REPO = Path("/home/user/wavebreak8")
OUT = Path(sys.argv[1])
F = REPO / "brand" / "fonts"
W, H = 1080, 1920

hero = Image.open(REPO / "kit images/daughter_neck_hero.png").convert("RGB")
card = Image.open(REPO / "kit images/daughter_neck_card.png").convert("RGB")

# Ground: the real hand-and-box photo, enlarged, blurred and darkened, so nothing new is drawn.
bg = hero.resize((H, H)).crop(((H - W) // 2, 0, (H - W) // 2 + W, H))
bg = ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(28))).enhance(0.55)
img = bg.copy()

# The close photo: the card and necklace, full width.
top, side = 525, 960
img.paste(card.resize((side, side), Image.LANCZOS), ((W - side) // 2, top))

d = ImageDraw.Draw(img)
serif = ImageFont.truetype(str(F / "DMSerifDisplay-Regular.ttf"), 92)
semi = ImageFont.truetype(str(F / "Inter-SemiBold.otf"), 34)

def band(lines, y):
    for line in lines:
        x0, y0, x1, y1 = d.textbbox((0, 0), line, font=serif)
        w, h = x1 - x0, y1 - y0
        pad_x, pad_y = 34, 26
        bx = (W - w) // 2 - pad_x
        d.rectangle((bx, y, bx + w + 2 * pad_x, y + h + 2 * pad_y), fill=(26, 26, 26))
        d.text(((W - w) // 2 - x0, y + pad_y - y0), line, font=serif, fill=(255, 255, 255))
        y += h + 2 * pad_y - 6
    return y

band(["To My Daughter.", "Love, Your Dad."], 255)

strip = "CARD + GIFT BOX INCLUDED  -  FREE US SHIPPING  -  30 DAY FULL REFUND"
x0, y0, x1, y1 = d.textbbox((0, 0), strip, font=semi)
while x1 - x0 > W - 180:
    semi = ImageFont.truetype(str(F / "Inter-SemiBold.otf"), semi.size - 1)
    x0, y0, x1, y1 = d.textbbox((0, 0), strip, font=semi)
w, h = x1 - x0, y1 - y0
sy = top + side + 30
d.rounded_rectangle(((W - w) // 2 - 28, sy, (W + w) // 2 + 28, sy + h + 40), radius=(h + 40) // 2, fill=(246, 243, 238))
d.text(((W - w) // 2 - x0, sy + 20 - y0), strip, font=semi, fill=(26, 26, 26))

img.save(OUT, quality=92)
print(OUT, img.size)
