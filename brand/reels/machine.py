"""The Reel machine (owner, 2026-11-15: "find a way to make it repeatable ... a lot of videos, some similar, some
different, explore different concepts and ideas, all free and high quality. not slop"). The whole method, the
rules a film must pass and the record of what was posted: docs/reel-machine.md.

Three steps, each a command. Nothing here posts anything.

    python brand/reels/machine.py scenes [--look]   cut, clean and sharpen every scene not yet in footage/scenes/
                                                    (--look: only a sheet of each scene's crop, in seconds)
    python brand/reels/machine.py films [name ...]  render the films (all, or those named) into footage/reels/,
                                                    check each one, write brand/reels/<brand>/batch-sheet.jpg
    python brand/reels/machine.py check <film.mp4>  the technical check alone
    python brand/reels/machine.py read [name ...]   a sheet of time-stamped frames of each film (4 a second for
                                                    5 seconds, then 2 a second), for a fresh reader's cold read
    python brand/reels/machine.py selftest          every recipe can be built and every word may be said (the
                                                    product's own bans, the store's bans, no dash); films runs it first

A SCENE is one unbroken shot, cut out of a source film once: the part of the picture that fills a phone screen,
any caption strip someone else burned in left outside the crop, every frame kept (a 24 a second source plays a
quarter faster at 30, so no frame is doubled), written 1080 x 1920. A small or squeezed source is sharpened by the
free Real-ESRGAN model (weights only, fetched once from its makers' GitHub release and checked by fingerprint; the
network is written out below, so no outside program runs). That costs about 5 seconds a frame on this computer's
processor, once: the scene file is kept in footage/scenes/ (not in git, rebuilt by this command).

A FILM is a recipe: one idea, a line held on screen, a list of scenes with their length in beats of the music, two
real buyers' photos, and the three real masks at the end (charter goal 7: a post that shows an AI-made product ends
on the real photo; the owner's approved ending, reels/ads/balaclava-3pack/animatic.py). Every cut lands on a beat, and the film's
strongest moment is put on the track's big hit. After the render the film is checked (studio.check): no repeated
frame, no jump that is not a planned cut, 5 to 20 seconds, under 10 MB (the limit of Instagram's web upload).

Before a scene goes in SCENES, every second of it is looked at against the product's record (its honesty block and
real buyers' photos). On 2026-11-15 that dropped every seller shot of the moustache face up close (the sellers'
films give it a cigarette, ours has none) and every shot of the cigarette face (tobacco in a picture is a risk if
a Reel is ever boosted, docs/balaclava-three-faces-2026-11-09.md). A shot is also dropped when the face sits at
the very top of the picture, where the held line goes: the seller's ski shop shot went for that.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.request

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from studio import FPS, H, HERE, REPO, W, Clip, Sound, Still, caption, check, ease, music, render, sequence, tag

sys.path.insert(0, str(REPO / "reels/ads/balaclava-3pack"))

FF = imageio_ffmpeg.get_ffmpeg_exe()
SCENE_DIR, FILM_DIR = REPO / "footage" / "scenes", REPO / "footage" / "reels"
MODEL = REPO / "footage" / "models" / "realesr-general-x4v3.pth"
MODEL_URL = "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-x4v3.pth"
MODEL_SHA = "8dc7edb9ac80ccdc30c3a5dca6616509367f05fbc184ad95b731f05bece96292"

# The music: "Happy Spring" (reels/music/README.md has its licence), the owner's pick for the masks. Its tempo and
# its big hit were measured by reels/ads/balaclava-3pack/music_beats.py and animatic.py.
TRACK, BEAT, HIT = REPO / "reels/music/mixkit-happy-spring-535.mp3", 60 / 153.75, 34.74

SELLER, OWN = HERE / "src", REPO / "reels/ads/balaclava-3pack/clips"
AI_SELLER = "AI-made, from a listing video several AliExpress sellers of this mask carry (maker not known)"
AI_OWN = "AI-made by the store from its own listing photo (Kling, 2026-11-11; the owner's approved film)"
BUYERS = REPO / "footage/funny-face-balaclava-3pack"
REAL = ("a buyer's own photo from our supplier's reviews of this mask, eyes covered (footage.py); the same photos the "
        "owner approved in the first posts and the Reel of 2026-11-14")

# brand -> scene name -> where it comes from. a, b: seconds in the source, at least two frames inside the shot.
# top: rows of the source to leave out (a burned-in caption strip). fx: where the phone-shaped window sits across
# the picture (0 left, 1 right). box: instead of top and fx, the exact window (x, y, w, h) in the source, for a
# shot that must leave something out. sharpen: run the model (small or squeezed sources only). photo: a still
# instead of a film (a real buyer's photo), shown for `seconds` with a slow push. label: the small words in the
# corner while the scene is on (without one: "AI-made scene").
SCENES = {
    "old-man-winter": {
        "lift-stare": dict(src=OWN / "shot1_kling40_t1.mp4", a=0, b=4.0, made=AI_OWN,
                           shows="chairlift selfie in the moustache mask; the woman beside him stares, wide-eyed, in the "
                                 "first 2 seconds, then leans out of the picture: use the first 5 beats only"),
        "red-light": dict(src=OWN / "shot2_kling40_t1.mp4", a=0, b=4.0, made=AI_OWN,
                          shows="the moustache mask on a motorcycle at a red light; a driver turns to stare"),
        "party": dict(src=OWN / "shot3_kling40_t1.mp4", a=0, b=4.0, made=AI_OWN,
                      shows="he walks into a party in the moustache mask with a tray of drinks; the room cracks up"),
        "mask-off": dict(src=OWN / "shot4_kling40_t3.mp4", a=0, b=5.0, made=AI_OWN,
                         shows="he pulls the hat and the moustache mask off: the same moustache underneath"),
        "beside-face": dict(src=OWN / "shot5_kling40_t1.mp4", a=0, b=4.0, made=AI_OWN,
                            shows="he holds the moustache mask up beside his own, identical face"),
        "grin-car": dict(src=SELLER / "seller-A.mp4", a=302 / 30, b=332 / 30, top=100, sharpen=True, made=AI_SELLER,
                         shows="the toothless grin leaning out of a car window"),
        "grin-held": dict(src=SELLER / "seller-B.mp4", a=34 / 30, b=82 / 30, box=(440, 200, 280, 498), sharpen=True,
                          made=AI_SELLER,
                          shows="a gloved hand lifts the toothless grin mask into the picture in a gondola (the window "
                                "leaves out the man holding it: his moustache mask has a cigarette, ours has none)"),
        "grin-reveal": dict(src=SELLER / "seller-A.mp4", a=10 / 30, b=151 / 30, top=100, sharpen=True, made=AI_SELLER,
                            shows="chairlift selfie in the toothless grin: goggles up, then the mask pulled off"),
        "buyer-grin": dict(photo=BUYERS / "review-photo_3256813129266143_Afe832d580ded4ca7847f82911a36c7fa4_jpg.jpg",
                           seconds=1.2, label="A real buyer's own photo", made=REAL,
                           shows="a real buyer in the toothless grin and his own ski goggles, in a kitchen"),
        "buyer-moustache": dict(photo=BUYERS / "review-photo_3256813129266143_Acf400814c4b449ddbe35523ac3ce5c12m_jpg.jpg",
                                seconds=1.2, label="A real buyer's own photo", made=REAL,
                                shows="a real buyer in the moustache mask and his own ski goggles, in a kitchen"),
    },
}


def P(scene, beats, at=0.0, say=None, after=0):
    """One part of a film: a scene, its length in beats, where in the scene it starts (seconds), and a second line
    of words that appears `after` that many beats."""
    return dict(scene=scene, beats=beats, at=at, say=say, after=after)


GRIN, EYES, CRY, TREE, SHOCK = "\U0001F602", "\U0001F440", "\U0001F62D", "\U0001F384", "\U0001F633"
END = ("Three faces.", "One for you, two for your crew.")       # the owner's approved closing line
KEY = {"old-man-winter": "funny-face-balaclava-3pack"}          # brand -> the product record whose bans bind its words
# What every caption of a brand ends on: its line, that the film is AI-made (the mask page's own wording), hashtags.
TAIL = {"old-man-winter": "Grumpy old man ski masks. One for you, two for your crew.\n\n"
                          "AI-made scenes. The two buyers' photos and the three masks at the end are real.\n\n"}
TAGS = "#skimask #balaclava #skiing #snowboarding #skitrip"

REALLY = "the real thing, on real buyers"


def proof(first):
    """The two real buyers' photos that every film shows before its ending, the film's own face first."""
    other = "buyer-moustache" if first == "buyer-grin" else "buyer-grin"
    return [P(first, 2, 0, REALLY), P(other, 2, 0, REALLY)]


# brand -> the films. idea: the one thing this film tests. hit: the part (or the part and a beat inside it) that
# lands on the music's big hit. Films that differ in one thing only are a pair: say so in idea.
# Second version, after the first cold reads (docs/reel-machine.md, batch 1): every film stays in one setting (a
# ski line gets ski scenes), every film shows two real buyers before the ending, and the film that promised three
# men together and could not show them is replaced by one gag in one shot.
FILMS = {
    "old-man-winter": [
        dict(name="send-this-mask", idea="the share line; opens on the mask being pulled (pair with send-this-stare)",
             line=f"Send this to your ski buddy {GRIN}", hit=(0, 7), caption="You know exactly who this is for.",
             parts=[P("grin-reveal", 8, 1.5, "yes, it is a ski mask"), P("grin-held", 4), P("lift-stare", 4),
                    P("grin-car", 2), *proof("buyer-grin")]),
        dict(name="send-this-stare", idea="the share line; opens on a stranger's stare (pair with send-this-mask)",
             line=f"Send this to your ski buddy {GRIN}", hit=(1, 7), caption="You know exactly who this is for.",
             parts=[P("lift-stare", 4), P("grin-reveal", 8, 1.5, "yes, it is a ski mask"), P("grin-held", 4),
                    P("grin-car", 2), *proof("buyer-grin")]),
        dict(name="pov-dad", idea="a POV line: the viewer's own dad", line="POV: your dad on the ski trip", hit=1,
             caption="Your dad, every ski trip from now on.",
             parts=[P("lift-stare", 4, 0, "on the lift"), P("party", 5, 0.2, "back at the cabin"),
                    P("mask-off", 9, 0.2, f"it was a mask the whole time {SHOCK}", 5), *proof("buyer-moustache")]),
        dict(name="count", idea="a game: count along", line=f"Count the double takes {EYES}", hit=2,
             caption="Pull it on. Add your own goggles or sunglasses. Say nothing.",
             parts=[P("lift-stare", 4, 0, "that is 1"), P("red-light", 4, 0.8, "that is 2"),
                    P("party", 6, 0.2, f"lost count {GRIN}"), *proof("buyer-moustache")]),
        dict(name="not-his-face", idea="an open question, answered by one long reveal", line=f"That is not his face {EYES}",
             hit=(0, 9), caption="Look closer. It is a ski mask, with one wide opening for the eyes.",
             parts=[P("grin-reveal", 12, 0, f"it is a ski mask {GRIN}", 9), P("grin-car", 2),
                    P("grin-held", 4, 0, "3 faces in the pack"), *proof("buyer-grin")]),
        dict(name="dont-buy", idea="the Christmas gift, told as a warning", line=f"Do not buy your dad this {TREE}",
             hit=(3, 5), caption="The gift nobody sees coming. For Christmas, order by December 2.",
             tags="#skimask #giftsforhim #christmasgifts #skiing #snowboarding",
             parts=[P("party", 5, 0.2, "he wore it to the party"), P("red-light", 4, 0.8, "he wore it on the ride home"),
                    P("lift-stare", 4, 0, "he wore it up the mountain"),
                    P("mask-off", 9, 0.2, f"got it off him. nothing changed {CRY}", 5), *proof("buyer-moustache")]),
        dict(name="spot", idea="a puzzle in the first frame: two identical faces", line=f"One of these is a ski mask {EYES}",
             hit=(1, 3), caption="One of these two is printed fabric.",
             parts=[P("beside-face", 5), P("mask-off", 6, 1.0), P("grin-reveal", 8, 1.5, "so is this one"),
                    *proof("buyer-moustache")]),
        dict(name="nothing-changed", idea="one gag in one shot, short enough to loop", line="Dad finally took the mask off",
             hit=(0, 5), caption="Same face. Now with a spare.", end_beats=4,
             parts=[P("mask-off", 9, 0.2, f"nothing changed {CRY}", 5), *proof("buyer-moustache")]),
    ],
}


def probe(path):
    """Width, height and frames a second of a video file, from ffmpeg's own description of it."""
    e = subprocess.run([FF, "-i", str(path)], capture_output=True, text=True).stderr
    w, h = map(int, re.search(r"Video:.*?, (\d+)x(\d+)", e).groups())
    return w, h, float(re.search(r"([\d.]+) fps", e).group(1))


def window(spec):
    """The phone-shaped part of the source that the scene keeps: (w, h, x, y, source fps)."""
    iw, ih, fps = probe(spec["src"])
    if "box" in spec:
        x, y, w, h = spec["box"]
        return w, h, x, y, fps
    top = spec.get("top", 0)
    w = min(iw, (ih - top) * 9 // 16) // 2 * 2
    h = min(ih - top, w * 16 // 9) // 2 * 2
    return w, h, int((iw - w) * spec.get("fx", 0.5)), top + (ih - top - h) // 2, fps


def frames(spec, only=None):
    """The scene's frames as arrays, cropped to its window. only: a list of frame numbers to read (for --look)."""
    w, h, x, y, fps = window(spec)
    n = round((spec["b"] - spec["a"]) * fps)
    for k in (only if only is not None else [0]):
        raw = subprocess.Popen([FF, "-loglevel", "error", "-ss", f"{max(0.0, spec['a'] + k / fps - 0.001):.4f}",
                                "-i", str(spec["src"]), "-frames:v", "1" if only is not None else str(n),
                                "-vf", f"crop={w}:{h}:{x}:{y}", "-fps_mode", "passthrough", "-f", "rawvideo",
                                "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        while True:
            buf = raw.stdout.read(w * h * 3)
            if len(buf) < w * h * 3:
                break
            yield np.frombuffer(buf, np.uint8).reshape(h, w, 3)
        raw.wait()


def sharpener():
    """The small Real-ESRGAN network (SRVGGNetCompact, BSD-3, github.com/xinntao/Real-ESRGAN), written out here so
    only its weights come from outside. Returns a function: a frame in, the frame four times larger out."""
    import torch
    import torch.nn as nn
    import torch.nn.functional as F
    if not MODEL.exists():
        MODEL.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(MODEL_URL, MODEL)
    if hashlib.sha256(MODEL.read_bytes()).hexdigest() != MODEL_SHA:
        raise SystemExit(f"{MODEL} is not the file this code was written for: delete it and run again")

    class Compact(nn.Module):
        def __init__(self, feat=64, convs=32, up=4):
            super().__init__()
            body = [nn.Conv2d(3, feat, 3, 1, 1), nn.PReLU(num_parameters=feat)]
            for _ in range(convs):
                body += [nn.Conv2d(feat, feat, 3, 1, 1), nn.PReLU(num_parameters=feat)]
            self.body = nn.ModuleList(body + [nn.Conv2d(feat, 3 * up * up, 3, 1, 1)])
            self.upsampler, self.up = nn.PixelShuffle(up), up

        def forward(self, x):
            out = x
            for layer in self.body:
                out = layer(out)
            return self.upsampler(out) + F.interpolate(x, scale_factor=self.up, mode="nearest")

    torch.set_num_threads(os.cpu_count() or 4)
    net = Compact()
    state = torch.load(MODEL, map_location="cpu", weights_only=True)   # weights_only: a tensor file, never code
    net.load_state_dict(state.get("params_ema") or state.get("params") or state, strict=True)
    net.eval()

    def run(img):
        with torch.no_grad():
            x = torch.from_numpy(img.copy()).permute(2, 0, 1).float().div(255).unsqueeze(0)
            return net(x).clamp(0, 1).squeeze(0).permute(1, 2, 0).mul(255).round().byte().numpy()
    return run


def to_screen(img, plain):
    """A frame at 1080 x 1920. plain: an ordinary enlargement with a light sharpen (clean sources)."""
    import cv2
    out = cv2.resize(img, (W, H), interpolation=cv2.INTER_LANCZOS4 if plain else cv2.INTER_AREA)
    if plain:
        out = cv2.addWeighted(out, 1.4, cv2.GaussianBlur(out, (0, 0), 1.2), -0.4, 0)
    return out


def scene_file(brand, name):
    return SCENE_DIR / brand / f"{name}.mp4"


def cut_scenes(look=False):
    """Write every scene that is missing or whose recipe changed. look: only a sheet of crops, nothing slow."""
    sharp = None
    for brand, scenes in SCENES.items():
        tiles = []
        for name, spec in scenes.items():
            out = scene_file(brand, name)
            stamp = json.dumps({k: str(v) for k, v in spec.items()}, sort_keys=True)
            if "photo" in spec:
                fps, n = FPS, round(spec["seconds"] * FPS)
                still = Still(spec["photo"], 1.02, 1.09, 0.5, 0.42, spec["seconds"])
                shots = lambda only=None: (still.at(k / FPS) for k in (only if only is not None else range(n)))
            else:
                fps = window(spec)[4]
                n = round((spec["b"] - spec["a"]) * fps)
                shots = lambda only=None, spec=spec: frames(spec, only=only)
            if look:
                tiles.append((name, [f if "photo" in spec else to_screen(f, True) for f in shots([0, n // 2, n - 1])]))
                continue
            note = out.with_suffix(".json")
            if out.exists() and note.exists() and json.loads(note.read_text())["stamp"] == stamp:
                continue
            assert fps in (24, 30), f"{name}: {fps} frames a second"   # ponytail: 24 and 30 only; 60 would play slow
            if spec.get("sharpen") and sharp is None:
                sharp = sharpener()
            out.parent.mkdir(parents=True, exist_ok=True)
            enc = subprocess.Popen([FF, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                    "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "medium",
                                    "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
            done = 0
            for f in shots():
                f = f if "photo" in spec else to_screen(sharp(f), False) if spec.get("sharpen") else to_screen(f, True)
                enc.stdin.write(f.tobytes())
                done += 1
                if done % 10 == 0:
                    print(f"  {name}: {done} of {n} frames", flush=True)
            enc.stdin.close()
            enc.wait()
            note.write_text(json.dumps({"stamp": stamp, "frames": done, "seconds": round(done / FPS, 3)}))
            print(f"{brand}/{name}: {done} frames, {done / FPS:.2f} s" + (" (sharpened)" if spec.get("sharpen") else ""), flush=True)
        if look:
            sheet = Image.new("RGB", (3 * 274 + 6, len(tiles) * 500 + 6), "white")
            d = ImageDraw.Draw(sheet)
            for r, (name, shots) in enumerate(tiles):
                for c, f in enumerate(shots):
                    sheet.paste(Image.fromarray(f).resize((270, 480), Image.LANCZOS), (6 + c * 274, 20 + r * 500))
                d.text((8, 6 + r * 500), name, fill="black")
            sheet.save(HERE / brand / "scenes-look.jpg", quality=85)
            print(HERE / brand / "scenes-look.jpg")


def ending(brand, film, last_clip, last_t):
    """The owner's approved ending: the three real masks, cut out of the real studio photo, over the blurred last
    scene. Returns a Still that pushes in slowly."""
    from animatic import KIT, cut_out
    back = Image.fromarray(last_clip.at(last_t)).filter(ImageFilter.GaussianBlur(28))
    back = Image.blend(back, Image.new("RGB", (W, H), (0, 0, 0)), 0.45)
    masks = cut_out(KIT / "balaclava_3pack_hero.png").resize((1000, 1000), Image.LANCZOS)
    back.paste(masks, ((W - 1000) // 2, 360), masks)
    path = FILM_DIR / brand / f"{film['name']}-end.png"
    back.save(path)
    return Still(path, 1.0, 1.05, 0.5, 0.42, 2.4)


def build(brand, film):
    """A film's frame function, its cut times and its length, with every cut on a beat."""
    mark, parts = [0], []
    for p in film["parts"]:
        mark.append(mark[-1] + p["beats"])
    mark.append(mark[-1] + film.get("end_beats", 5))
    edge = [round(b * BEAT * FPS) for b in mark]                 # each cut as a whole frame
    for k, p in enumerate(film["parts"]):
        have = json.loads(scene_file(brand, p["scene"]).with_suffix(".json").read_text())["frames"]
        start, n = round(p["at"] * FPS), edge[k + 1] - edge[k]
        assert start + n <= have, f"{film['name']}: {p['scene']} has {have} frames, the part wants {start} to {start + n}"
        clip = Clip(scene_file(brand, p["scene"]), start=start / FPS)

        def draw(t, over, clip=clip, p=p, label=SCENES[brand][p["scene"]].get("label", "AI-made scene")):
            rows = film["line"].split("\n")
            for i, row in enumerate(rows):
                caption(over, row, 250 + 86 * i, size=66)
            if p["say"] and t >= p["after"] * BEAT:
                caption(over, p["say"], 262 + 86 * len(rows), size=62)
            tag(over, label)
            return clip.at(t)
        parts.append((n / FPS, draw))
    still = ending(brand, film, clip, (n - 1) / FPS)
    top, bottom = film.get("end", END)

    def end(t, over):
        k = ease(t / 0.12)
        caption(over, top, 1400, size=84, alpha=k)
        caption(over, bottom, 1508, size=60, alpha=k)
        caption(over, "Link in bio", 1604, size=46, name="Inter-Regular.otf", alpha=k)
        tag(over, "Real product photo", y=1700)
        return still.at(t)
    parts.append(((edge[-1] - edge[-2]) / FPS, end))
    frame, starts, total = sequence(parts)
    hit = film["hit"] if isinstance(film["hit"], tuple) else (film["hit"], 0)
    return frame, starts, total, HIT - (mark[hit[0]] + hit[1]) * BEAT


def caption_of(brand, film):
    """The words that go under the post."""
    return f"{film['caption']}\n\n{TAIL[brand]}{film.get('tags', TAGS)}"


def selftest():
    """Problems with the recipes, as a list (empty: none). Every scene a film names exists, every film is 5 to 20
    seconds, and every word on screen or under the post passes the product's own bans and the store's."""
    sys.path.insert(0, str(REPO))
    import autonomy
    bad = []
    for brand, films in FILMS.items():
        record = json.loads((REPO / "product data/products" / f"{KEY[brand]}.json").read_text(encoding="utf-8"))
        if len({f["name"] for f in films}) != len(films):
            bad.append(f"{brand}: two films share a name")
        for f in films:
            seconds = (sum(p["beats"] for p in f["parts"]) + f.get("end_beats", 5)) * BEAT
            if not 5 <= seconds <= 20:
                bad.append(f"{f['name']}: {seconds:.1f} s long (5 to 20 wanted)")
            bad += [f"{f['name']}: no scene named {p['scene']}" for p in f["parts"] if p["scene"] not in SCENES[brand]]
            if max(map(len, f["line"].split("\n"))) > 30:
                bad.append(f"{f['name']}: a row of the held line is over 30 letters, so it would be drawn small")
            for text in [f["line"], *f.get("end", END), caption_of(brand, f), *(p["say"] for p in f["parts"] if p["say"])]:
                low = text.lower()
                bad += [f"{f['name']}: {w!r} is banned for this product" for w in record["honesty"]["banned"] if w.lower() in low]
                bad += [f"{f['name']}: {pat!r} is banned ({why})" for pat, why in autonomy.copy_violations(text, KEY[brand])
                        if pat != "repeated line"]
                bad += [f"{f['name']}: a dash in {text!r}" for dash in ("\u2013", "\u2014") if dash in text]
    return bad


def make_films(only):
    problems = selftest()
    if problems:
        raise SystemExit("\n".join(problems))
    for brand, films in FILMS.items():
        rows = []
        (FILM_DIR / brand).mkdir(parents=True, exist_ok=True)
        for film in films:
            mp4 = FILM_DIR / brand / f"{film['name']}.mp4"
            if not only or film["name"] in only:
                frame, starts, total, music_from = build(brand, film)
                sound = Sound(total)
                music(sound, TRACK, start=music_from, vol=0.8, fade_in=0.15, fade_out=1.0)
                marks = sorted({0.1, *(s + 0.3 for s in starts[1:]), total - 0.3})
                while len(marks) < 8:                                   # eight frames a sheet: add the widest gap's middle
                    gap = max(range(len(marks) - 1), key=lambda i: marks[i + 1] - marks[i])
                    marks.insert(gap + 1, round((marks[gap] + marks[gap + 1]) / 2, 2))
                render(mp4, total, frame, sound, marks[:8])
                problems = check(mp4, cuts=starts[1:])
                print("  " + ("; ".join(problems) if problems else "passes the check"), flush=True)
                mp4.with_suffix(".check.json").write_text(json.dumps({"problems": problems, "seconds": round(total, 2),
                                                                      "mb": round(mp4.stat().st_size / 1e6, 2)}))
            if mp4.exists():
                rows.append((film, mp4, json.loads(mp4.with_suffix(".check.json").read_text())))
        batch_sheet(brand, rows)


def batch_sheet(brand, rows):
    """One picture of the whole batch for the owner's eye: six frames of each film, its line and its check."""
    tw, th, pad = 216, 384, 6
    sheet = Image.new("RGB", (6 * (tw + pad) + 470, len(rows) * (th + 34) + pad), "white")
    d = ImageDraw.Draw(sheet)
    from studio import font
    for r, (film, mp4, res) in enumerate(rows):
        y = pad + r * (th + 34)
        for c in range(6):
            t = 0.1 if c == 0 else res["seconds"] * c / 5 - 0.25
            raw = subprocess.run([FF, "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(mp4), "-frames:v", "1", "-vf",
                                  f"scale={tw}:{th}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            sheet.paste(Image.frombytes("RGB", (tw, th), raw), (pad + c * (tw + pad), y + 26))
        d.text((pad, y), f"{r + 1}. {film['name']}   {res['seconds']} s, {res['mb']} MB   "
               + ("CHECK: " + "; ".join(res["problems"]) if res["problems"] else "passes the check"),
               font=font("Inter-SemiBold.otf", 20), fill="black" if not res["problems"] else (200, 0, 0))
        x = 6 * (tw + pad) + 14
        words = [film["line"].encode("ascii", "ignore").decode().strip(), "", "Tests: " + film["idea"]]
        for i, line in enumerate(wrap(d, "\n".join(words), font("Inter-Regular.otf", 22), 440)):
            d.text((x, y + 30 + i * 30), line, font=font("Inter-Regular.otf", 22), fill="black")
    out = HERE / brand / "batch-sheet.jpg"
    sheet.save(out, quality=86)
    print(out)


def read_sheets(only):
    """What a cold reader gets: the film as time-stamped frames, nothing else. A reader is an AI model with no word of
    context, so this catches a film nobody can follow; it does not predict a hit (docs/reel-study-2026-11-14.md)."""
    from studio import font
    for brand, films in FILMS.items():
        for film in films:
            mp4 = FILM_DIR / brand / f"{film['name']}.mp4"
            if not mp4.exists() or (only and film["name"] not in only):
                continue
            seconds = json.loads(mp4.with_suffix(".check.json").read_text())["seconds"]
            times = [k / 4 for k in range(20)] + [5 + k / 2 for k in range(int((seconds - 5) * 2))]
            times = [x for x in times if x < seconds - 0.05]
            tw, th, cols = 225, 400, 8
            sheet = Image.new("RGB", (cols * (tw + 4) + 4, -(-len(times) // cols) * (th + 26) + 4), "white")
            d = ImageDraw.Draw(sheet)
            for i, at in enumerate(times):
                raw = subprocess.run([FF, "-loglevel", "error", "-ss", f"{at:.2f}", "-i", str(mp4), "-frames:v", "1", "-vf",
                                      f"scale={tw}:{th}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
                x, y = 4 + (i % cols) * (tw + 4), 4 + (i // cols) * (th + 26)
                sheet.paste(Image.frombytes("RGB", (tw, th), raw), (x, y + 22))
                d.text((x + 2, y), f"{at:.2f} s", font=font("Inter-SemiBold.otf", 18), fill="black")
            out = mp4.with_name(mp4.stem + "-read.jpg")
            sheet.save(out, quality=84)
            print(out)


def wrap(d, text, f, width):
    out = []
    for para in text.split("\n"):
        cur = ""
        for w in para.split():
            if d.textlength((cur + " " + w).strip(), font=f) > width:
                out.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        out.append(cur)
    return out


if __name__ == "__main__":
    verb = sys.argv[1] if len(sys.argv) > 1 else ""
    if verb == "scenes":
        cut_scenes(look="--look" in sys.argv)
    elif verb == "films":
        make_films(sys.argv[2:])
    elif verb == "read":
        read_sheets(sys.argv[2:])
    elif verb == "selftest":
        problems = selftest()
        print("\n".join(problems) or f"selftest passes: {sum(map(len, FILMS.values()))} films, {sum(map(len, SCENES.values()))} scenes")
        sys.exit(1 if problems else 0)
    elif verb == "check":
        problems = check(sys.argv[2])
        print("\n".join(problems) or "passes: no repeated frame, no stray jump, length and size in range")
        sys.exit(1 if problems else 0)
    else:
        print(__doc__)
