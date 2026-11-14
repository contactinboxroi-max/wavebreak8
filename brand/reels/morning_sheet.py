"""One picture for the owner's morning: for each of the three Reels, the two openings that survived the cold
read (with their scores) beside eight frames of the first choice. Reads the files the reel_*.py scripts wrote.

    python brand/reels/morning_sheet.py     writes brand/reels/morning-sheet.jpg
"""
from PIL import Image, ImageDraw

from studio import HERE, font

ROWS = [   # folder, title, (opening letter, film file stem, cold read score, its words) first and second
    ("old-man-winter", "Old Man Winter Co.", ("G", "ski-trip-G", 8, "POV: your dad on the ski trip"),
     ("H", "ski-trip-H", 7, "That is not his face")),
    ("evening-stitch", "Evening Stitch Co.", ("G", "every-knitter-G", 6, "Dark yarn after dark?"),
     ("F", "every-knitter-F", 5.5, "Every knitter has done this")),
    ("signed-love-dad", "Signed, Love Dad", ("F", "already-written-F", 7, "He didn't know what to write"),
     ("B", "already-written-B", 6, "Dad. Blank card. 20 minutes.")),
]
W, ROW = 1180, 600
sheet = Image.new("RGB", (W, ROW * len(ROWS) + 20), "white")
d = ImageDraw.Draw(sheet)
big, small = font("Inter-SemiBold.otf", 30), font("Inter-Regular.otf", 20)
for r, (folder, title, first, second) in enumerate(ROWS):
    y = 10 + r * ROW
    d.text((14, y + 6), title, font=big, fill=(20, 20, 20))
    for k, (letter, stem, score, said) in enumerate((first, second)):
        x = 14 + k * 250
        im = Image.open(HERE / folder / f"opening-{letter}.jpg").resize((236, 420), Image.LANCZOS)
        sheet.paste(im, (x, y + 52))
        d.text((x, y + 478), ("First choice" if k == 0 else "Second choice") + f": {score} of 10", font=small, fill=(20, 20, 20))
        d.text((x, y + 504), said, font=font("Inter-Regular.otf", 15), fill=(90, 90, 90))
        d.text((x, y + 526), stem + ".mp4", font=font("Inter-Regular.otf", 15), fill=(90, 90, 90))
    frames = Image.open(HERE / folder / f"{first[1]}-sheet.jpg")
    frames = frames.resize((650, int(frames.height * 650 / frames.width)), Image.LANCZOS)
    sheet.paste(frames, (520, y + 6))
    d.line((0, y + ROW - 8, W, y + ROW - 8), fill=(220, 220, 220), width=2)
out = HERE / "morning-sheet.jpg"
sheet.save(out, quality=86)
print(out, sheet.size)
