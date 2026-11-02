"""More brand videos like the first one (owner, 2026-11-02: "make more brand videos like that").

    python reels/drafts-2026-11/work/series.py voice <job> <kokoro model dir>   # record the lines
    python reels/drafts-2026-11/work/series.py stills                         # a review sheet per job
    python reels/drafts-2026-11/work/series.py <job>                          # -> reels/drafts-2026-11/<job>.mp4

Each job is a list of scenes, each with the line the voice reads over it. A scene lasts as long as
its line needs (at least 4 beats), so nothing is rushed. Same look, helpers, music and Kokoro voice
as the first brand video (render.py). Buyer photos are picked by eye, the same colour and design as
ours (work/sources.json says where each came from). Prices come from listings.json at render time.
"""
import json
import math
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import render as R  # noqa: E402

W, H, FPS, BEAT = R.W, R.H, R.FPS, R.BEAT
LIVE = {r["key"]: r["tiers"][0]["price"] for r in
        json.loads((R.ROOT / "listings.json").read_text(encoding="utf-8"))["listings"]}
KEYS = {"mani": "manicure_set_18pc_green", "wand": "windshield_wand_4pad_blue", "knife": "knife_sharpener_4stage_red",
        "remote": "remote-organizer-4", "roll": "tool_roll_14pocket_black", "pants": "pants-hanger-multilayer-white",
        "door": "door_draft_stopper_36in_black", "lights": "curtain-lights-100"}


def price(short):
    return f"${float(LIVE[KEYS[short]]):.2f}"


def hook(buyer, l1, l2):
    def f(c, lt, t):
        R.bleed(c, R.BUY / buyer, lt, 2.5)
        R.scrim(c, 0.4, 230)
        a1, a2 = R.prog(lt, 0.1), R.prog(lt, 0.9)
        R.text(c, l1, R.font(R.BLACK, 84), R.WHITE, W / 2, 1360, a1, rise=int(40 * (1 - a1)))
        R.text(c, l2, R.font(R.BLACK, 84), (253, 230, 138), W / 2, 1480, a2, rise=int(40 * (1 - a2)))
        R.label(c, lt, 1700, 1.4)
    return f


def split(short, buyer, l1, l2):
    """Opening that shows what it says: our listing photo on top, the buyer's photo below."""
    def f(c, lt, t):
        c.paste(R.gradient(R.SUN, R.SKY))
        a, b = R.prog(lt, 0.05), R.prog(lt, 0.7)
        R.card(c, R.photo(R.OURS / f"{short}.jpg", (900, 620), zoom=1.0 + 0.03 * lt / 2.5), (90, 80), alpha=a)
        R.pill(c, "Our photo", R.font(R.SEMI, 40), R.DEEP, R.WHITE, W / 2, 640, a, padx=26, pady=12)
        R.card(c, R.photo(R.BUY / buyer, (900, 620)), (90, 1080 + int(60 * (1 - b))), alpha=b)
        R.pill(c, "A buyer's photo", R.font(R.SEMI, 40), R.WHITE, R.DEEP, W / 2, 1640, b, padx=26, pady=12)
        R.text(c, "same item, at our supplier", R.font(R.SEMI, 32), R.SOFT, W / 2, 1720, R.prog(lt, 0.9))
        R.text(c, l1, R.font(R.BLACK, 76), R.DEEP, W / 2, 790, a, rise=int(24 * (1 - a)))
        R.text(c, l2, R.font(R.BLACK, 76), R.RED, W / 2, 890, b, rise=int(24 * (1 - b)))
    return f


def pair(short, buyer, name):
    return lambda c, lt, t: R.pair(c, lt, f"{short}.jpg", buyer, name, price(short))


def duo(short, a, b, name):
    return lambda c, lt, t: R.duo(c, lt, a, b, name, price(short))


def box(short, buyer, name, has, hasnt):
    """One buyer photo, then what is in the box and what is not, from the product's record."""
    def f(c, lt, t):
        c.paste(R.gradient(R.SUN, R.SKY))
        R.title(c, lt, name, price(short))
        R.card(c, R.photo(R.BUY / buyer, (760, 860)), (160, 400 + int(40 * (1 - R.prog(lt, 0.1)))), alpha=R.prog(lt, 0.1))
        a = R.prog(lt, 0.7)
        R.text(c, has, R.font(R.BOLD, 58), R.DEEP, W / 2, 1330, a, rise=int(20 * (1 - a)))
        b = R.prog(lt, 1.3)
        R.pill(c, hasnt, R.font(R.BOLD, 50), R.WHITE, R.RED, W / 2, 1440, b, padx=34, pady=14)
        R.label(c, lt, 1700, 0.6)
    return f


def lines(t1, t2, rows):
    def f(c, lt, t):
        c.paste(R.gradient(R.DEEP, (10, 42, 40)))
        a = R.prog(lt, 0.05)
        R.text(c, t1, R.font(R.BLACK, 92), R.WHITE, W / 2, 360, a, rise=int(24 * (1 - a)))
        R.text(c, t2, R.font(R.BLACK, 92), (253, 230, 138), W / 2, 480, a, rise=int(24 * (1 - a)))
        for i, s in enumerate(rows):
            p = R.prog(lt, 0.6 + i * 0.55)
            R.text(c, s, R.font(R.BOLD, 56), R.WHITE, W / 2, 760 + i * 150, p, rise=int(24 * (1 - p)))
    return f


def outro(trio):
    def f(c, lt, t):
        c.paste(R.gradient(R.SKY, R.SUN))
        for i, (fn, ang, x) in enumerate(zip(trio, (-6, 0, 6), (110, 375, 640))):
            p = R.prog(lt, 0.05 + i * 0.12)
            R.card(c, R.photo(R.BUY / fn, (330, 420)), (x, 300 + int(40 * (1 - p)) + (0 if i == 1 else 40)),
                   alpha=p, r=28, angle=ang)
        a = R.prog(lt, 0.45)
        R.text(c, "wavebreak8", R.font(R.BLACK, 120), R.DEEP, W / 2, 900, a, rise=int(30 * (1 - a)))
        R.text(c, "What you see is what ships.", R.font(R.SEMI, 58), R.SEA, W / 2, 1060, R.prog(lt, 0.8))
        R.pill(c, "On eBay: wavebreak8", R.font(R.BOLD, 58), R.WHITE, R.DEEP, W / 2, 1250, R.prog(lt, 1.2), padx=40, pady=22)
    return f


PROMISE = (R.b_promise, "Free US shipping. Thirty day returns, and we pay the return label.")
END = "wavebreak8. What you see is what ships."

JOBS = {
    # 1. Our listing photo beside a buyer's photo of the same item.
    "theirs": [
        (split("knife", "knife-3.jpg", "Our photo. A buyer's photo.", "Same item."), "Our photo. A buyer's photo. Same item."),
        (pair("mani", "mani-32.jpg", "18 piece manicure set"), "Our eighteen piece manicure set. And a buyer's, from our supplier."),
        (pair("wand", "wand-34.jpg", "Windshield cleaning wand"), "Our windshield wand. And one in a buyer's car."),
        (pair("knife", "knife-20.jpg", "4 stage knife sharpener"), "Our knife sharpener. And a buyer's, in use."),
        (pair("remote", "remote-33.jpg", "Remote holder, ivory"), "Our remote holder. And a buyer's, full of remotes."),
        (lines("We also say", "what it isn't.", ["Manicure set: not a salon kit.", "Sharpener: not electric.",
                                                  "Remote holder: remotes not included."]),
         "And we say what they aren't. Not a salon kit. Not electric. Remotes not included."),
        PROMISE,
        (outro(["mani-25.jpg", "remote-31.jpg", "knife-46.jpg"]), END)],
    # 2. Exactly what is in the box, and what is not, each line from the product's record.
    "inbox": [
        (hook("roll-22.jpg", "Exactly what's in the box.", "And what isn't."), "Here's exactly what's in the box. And what isn't."),
        (box("wand", "wand-19.jpg", "Windshield cleaning wand", "In the box: 1 wand and 4 pads", "No cleaning spray"),
         "The windshield wand. One wand and four pads. No cleaning spray."),
        (box("roll", "roll-43.jpg", "14 pocket wrench roll", "An empty roll with 14 pockets", "Wrenches not included"),
         "The tool roll. Fourteen pockets, empty. Wrenches not included."),
        (box("pants", "pants-12.jpg", "Pants hanger, white", "In the pack: 1 pants hanger", "7 bars, one pair on each"),
         "The pants hanger. One hanger, seven bars."),
        (box("door", "door-45.jpg", "Under door draft stopper", "One stopper, 36.6 in long", "Measure your door first"),
         "The draft stopper. One stopper. Measure your door first."),
        (box("lights", "lights-27.jpg", "100 LED curtain lights", "100 LEDs and a remote", "Remote battery not included"),
         "The curtain lights. A hundred LEDs and a remote. Remote battery not included."),
        PROMISE,
        (outro(["wand-25.jpg", "roll-17.jpg", "pants-19.jpg"]), END)],
    # 3. No studio: buyers' photos of the items at home.
    "homes": [
        (hook("lights-5.jpg", "No studio. No models.", "Just buyers' homes."), "No studio. No models. Just buyers' homes."),
        (duo("lights", "lights-3.jpg", "lights-16.jpg", "Curtain lights, warm white"), "Curtain lights, on buyers' walls."),
        (duo("pants", "pants-2.jpg", "pants-13.jpg", "Pants hanger, 7 bars"), "A pants hanger, seven pairs on one."),
        (duo("remote", "remote-31.jpg", "remote-45.jpg", "Remote holder, ivory"), "A remote holder, on buyers' tables."),
        (duo("knife", "knife-46.jpg", "knife-38.jpg", "4 stage knife sharpener"), "A knife sharpener, in buyers' kitchens."),
        (duo("door", "door-46.jpg", "door-45.jpg", "Under door draft stopper"), "A draft stopper, under a buyer's door."),
        PROMISE,
        (outro(["lights-3.jpg", "pants-19.jpg", "remote-43.jpg"]), END)],
}


def vfile(job, i):
    return HERE / "voice" / f"{job}_{i:02d}.wav"


def vlen(f):
    raw = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-loglevel", "error", "-i", str(f), "-f", "f32le", "-ac", "1",
                          "-ar", "22050", "-"], capture_output=True, check=True).stdout
    import numpy as np
    x = np.abs(np.frombuffer(raw, np.float32))
    on = np.where(x > 0.02 * x.max())[0]
    return (on[-1] - on[0]) / 22050


def scenes(job):
    """(start beat, end beat, draw) per scene, each long enough for its line plus a breath."""
    out, b = [], 0
    for i, (fn, _) in enumerate(JOBS[job]):
        f = vfile(job, i)
        need = max(4, math.ceil((vlen(f) + 0.55) / BEAT)) if f.exists() else 4
        out.append((b, b + need, fn))
        b += need
    return out


def render(job):
    sc = scenes(job)
    R.JOBS[job], R.VO[job] = sc, [v for _, v in JOBS[job]]       # R.voice() and R.write_audio() read these
    dur = sc[-1][1] * BEAT
    wav = R.write_audio(job, sc, dur)
    out = HERE.parent / f"{job}.mp4"
    R.frame(sc, 1.8).save(HERE.parent / f"{job}.jpg", quality=90)
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    silent = HERE / f"{job}_video.mp4"
    proc = subprocess.Popen([ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                             "-pix_fmt", "yuv420p", str(silent)], stdin=subprocess.PIPE)
    for i in range(round(dur * FPS)):
        proc.stdin.write(R.frame(sc, i / FPS).tobytes())
    proc.stdin.close()
    proc.wait()
    subprocess.run([ff, "-y", "-loglevel", "error", "-i", str(silent), "-i", str(wav), "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    silent.unlink()
    wav.unlink()
    print("done", out, f"{dur:.2f} s")


def stills():
    for job in JOBS:
        sc = scenes(job)
        T = [R.frame(sc, (b1 - 0.4) * BEAT).resize((270, 480)) for b0, b1, _ in sc]
        sheet = Image.new("RGB", (270 * 4, 480 * ((len(T) + 3) // 4)), "white")
        for i, im in enumerate(T):
            sheet.paste(im, ((i % 4) * 270, (i // 4) * 480))
        sheet.save(HERE / f"{job}_sheet.jpg", quality=82)
        print(HERE / f"{job}_sheet.jpg")


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "stills"
    if arg == "voice":
        R.VO[sys.argv[2]] = [v for _, v in JOBS[sys.argv[2]]]
        R.record(sys.argv[2], sys.argv[3])
    elif arg == "stills":
        stills()
    else:
        render(arg)
