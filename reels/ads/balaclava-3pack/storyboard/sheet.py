"""One sheet of the six storyboard shots for the owner's eye: the four AI stills (take a of each) and
the two real photos of shots 5 and 6. Words on screen are the approved lines, written under each panel.

    python reels/ads/balaclava-3pack/storyboard/sheet.py b      (the take letter; a by default)
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
TAKE = sys.argv[1] if len(sys.argv) > 1 else "a"
KIT = HERE.parents[3] / "kit images"
SHOTS = [
    ("1  chairlift  0 to 2.5 s", HERE / f"shot1_{TAKE}.png", "Wear it. Count the double takes.", True),
    ("2  red light  2.5 to 5 s", HERE / f"shot2_{TAKE}.png", "(line 1 stays)", True),
    ("3  party  5 to 7.5 s", HERE / f"shot3_{TAKE}.png", "no words", True),
    ("4  the reveal  7.5 to 10.5 s", HERE / f"shot4_{TAKE}.png", "no words", True),
    ("5  three masks  10.5 to 13 s", KIT / "balaclava_3pack_hero.png", "Three faces. One for you, two for your crew.", False),
    ("6  the offer  13 to 15 s", KIT / "balaclava_3pack_value.png", "price and refund, then back to shot 1", False),
]
W, H, PAD, TOP, BOT = 540, 960, 20, 50, 70


def font(size):
    for name in ("arialbd.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def main():
    sheet = Image.new("RGB", (3 * (W + PAD) + PAD, 2 * (H + TOP + BOT + PAD) + PAD), "white")
    d = ImageDraw.Draw(sheet)
    for i, (name, path, words, ai) in enumerate(SHOTS):
        x = PAD + (i % 3) * (W + PAD)
        y = PAD + (i // 3) * (H + TOP + BOT + PAD)
        im = Image.open(path).convert("RGB")
        im.thumbnail((W, H))
        cell = Image.new("RGB", (W, H), (235, 235, 235))
        cell.paste(im, ((W - im.width) // 2, (H - im.height) // 2))
        sheet.paste(cell, (x, y + TOP))
        d.text((x, y + 8), name + ("   AI-made" if ai else "   real photo"), font=font(26), fill="black")
        d.text((x, y + TOP + H + 14), words, font=font(22), fill=(60, 60, 60))
    out = HERE / f"storyboard_take_{TAKE}.jpg"
    sheet.save(out, quality=88)
    print(out)


if __name__ == "__main__":
    main()
