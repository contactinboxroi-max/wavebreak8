"""The Reel machine (owner, 2026-11-15: "find a way to make it repeatable ... a lot of videos, some similar, some
different, explore different concepts and ideas, all free and high quality. not slop"). The whole method, the
rules a film must pass and the record of what was posted: docs/reel-machine.md.

Each step is a command. Nothing here posts anything.

    python brand/reels/machine.py look <video> [a second] [x y w h]   any clip as sheets of time-stamped frames
                                                    beside it (4 a second unless told): how a new clip is watched.
                                                    With a window (x y w h in the clip's own pixels) the sheets
                                                    show only that part, large: a face, close up
    python brand/reels/machine.py scenes [--look] [name ...]   cut, clean and sharpen every scene not yet in
                                                    footage/scenes/, or only those named (--look: only a sheet
                                                    of each scene's crop, in seconds)
    python brand/reels/machine.py films [name ...]  render the films (all, or those named) into footage/reels/,
                                                    check each one, write brand/reels/<brand>/batch-<n>-sheet.jpg
    python brand/reels/machine.py check <film.mp4>  the technical check alone, picture and sound
    python brand/reels/machine.py read [name ...]   a sheet of time-stamped frames of each film (4 a second for
                                                    5 seconds, then 2 a second), for a fresh reader's cold read
    python brand/reels/machine.py selftest          every recipe can be built and every word may be said (the
                                                    product's own bans, the store's bans, no dash); films runs it first

A SCENE is one unbroken shot, cut out of a source film once: the part of the picture that fills a phone screen
(or a square of it, for the band layout), any caption strip someone else burned in left outside the crop, every
frame kept but the ones the source repeats, written 1080 x 1920 or 1080 x 1080 at 30 a second. Two free models
run on this computer's graphics card, each written out below so that only its weights come from outside (fetched
once, checked by fingerprint, loaded as numbers and never as code):
  - Real-ESRGAN sharpens a source under 1080 wide (`sharpen`), about a second a frame;
  - RIFE draws the frames between a 24 or 25 a second source's own, so the shot plays at its true speed at 30 a
    second (`smooth`). The scenes cut before 2026-11-15 evening have no `smooth`: they play a quarter faster, and
    the 27 films of that day are timed on that.
A scene can also carry its own sound (`sound`), be played backwards (`reverse`), and have a logo that a video
tool drew on a goggle strap painted out (`paint`). The scene file is kept in footage/scenes/ (not in git,
rebuilt by this command).

A FILM is a recipe: one idea, a line held on screen (over the picture, or in a white band above a square picture),
a list of scenes with their length in beats of its music, real buyers' photos where the recipe has them, and the
three real masks at the end (charter goal 7: a post that shows an AI-made product ends on the real photo; the
owner's approved ending, reels/ads/balaclava-3pack/animatic.py). Every cut lands on a beat, and the film's
strongest moment is put on the track's big hit. A recipe can ask for the line to land word by word (`words`), for
the picture to jump closer on a beat (`punch`) or freeze on one frame (`hold`), and for the masks at the end to
sit over the film's own first frame so the Reel loops without a jump (`loop`). Its sound is the track it names
(or none), each scene's own sound under it, and effects laid by rule (SFX).

After the render the film is checked (studio.check): no repeated frame, no jump that is not a planned cut, 4 to
20 seconds, under 10 MB (the limit of Instagram's web upload); and its sound: the loudness every film is set to,
no peak that could crackle, no dead silence. Nobody here can hear a film. The check measures; taste is the owner's.

Before a scene goes in SCENES, every second of it is looked at against the product's record (its honesty block and
real buyers' photos). On 2026-11-15 that dropped every seller shot of the moustache face up close (the sellers'
films give it a cigarette, ours has none) and every shot of the cigarette face (tobacco in a picture is a risk if
a Reel is ever boosted, docs/balaclava-three-faces-2026-11-09.md). A shot is also dropped when the face sits at
the very top of the picture, where the held line goes: the seller's ski shop shot went for that. The same evening
it dropped the second half of the store's own first Gemini clip: the tool drew a black rim round the mask's eye
opening, and the real one has a thin pale edge.
"""
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import urllib.request

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from studio import FPS, H, HERE, REPO, SR, W, Clip, Sound, Still, caption, check, ease, font, music, render, sequence, tag

sys.path.insert(0, str(REPO / "reels/ads/balaclava-3pack"))

FF = imageio_ffmpeg.get_ffmpeg_exe()
SCENE_DIR, FILM_DIR = REPO / "footage" / "scenes", REPO / "footage" / "reels"
MODEL = REPO / "footage" / "models" / "realesr-general-x4v3.pth"
MODEL_URL = "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-x4v3.pth"
MODEL_SHA = "8dc7edb9ac80ccdc30c3a5dca6616509367f05fbc184ad95b731f05bece96292"

# The music (licences: reels/music/README.md). Each track: its file, the length of one beat, and the second of a
# big hit that a film lands its strongest moment on. "spring" is "Happy Spring", the owner's pick for the masks,
# measured by reels/ads/balaclava-3pack/music_beats.py and animatic.py; the others by `machine.py beats <file>`.
# A film names its track (track=None: no music, only the scenes' own sound and the effects) and is cut on its beat.
TRACKS = {"spring": dict(file=REPO / "reels/music/mixkit-happy-spring-535.mp3", beat=60 / 153.75, hit=34.74),
          # The same tune placed as the first mask film placed it (reels/ads/balaclava-3pack/animatic.py): the loud
          # part runs under the double takes and the film's mark lands on the DROP to the quiet piano at 42.54 s,
          # which is where he smiles. The owner on a cut that used the plain "spring" placement, 2026-11-17: "I
          # liked the old soundtrack more".
          "spring-drop": dict(file=REPO / "reels/music/mixkit-happy-spring-535.mp3", beat=60 / 153.75, hit=42.54),
          "comical": dict(file=REPO / "reels/music/mixkit-comical-2.mp3", beat=0.4285, hit=32.99),
          "kidding": dict(file=REPO / "reels/music/mixkit-just-kidding-11.mp3", beat=0.5, hit=24.12),
          "sun": dict(file=REPO / "reels/music/mixkit-under-the-sun-859.mp3", beat=0.5, hit=32.74)}
# Sound effects (licences: reels/sfx/README.md), laid by rule: a pop when a second line lands, a boom on a punch
# or a freeze, a whoosh on each cut of a film that asks for it. A film can name more in sfx=[(beat, name, volume)].
# LEAD: how far into its file an effect is loudest (measured), so that moment lands on the picture's moment.
SFX = {p.stem: p for p in (REPO / "reels/sfx").glob("*.mp3")}
LEAD = {"whoosh": 0.71, "boom": 0.41, "shutter": 0.19}
BAND = 470      # the row where the square picture starts in the band layout; the words sit above it


def beat_of(film):
    return TRACKS[film.get("track") or "spring"]["beat"]

SELLER, OWN = HERE / "src", REPO / "reels/ads/balaclava-3pack/clips"
# Four more listing videos, found by the wider search of 2026-11-15 (docs/reel-machine.md): a gift story (G, item
# 1005013347275381), the grin among laughing friends (H, 1005013383156371), a motorcycle ride (M, 1005013393396689)
# and one real phone video of the mask worn in an office (R, 1005013338809794).
G, HH, M, R = (SELLER / f"seller-{k}.mp4" for k in "GHMR")
# Two more of the 17, looked at second by second later the same day: a mountain selfie film (K, 1005013382435065)
# and a film that opens on the mask being unpacked in the snow (P, 1005013340478949; its maker burned a caption
# into the top fifth, so every scene from it takes the part below that). Of the 17 only R is real footage: the
# rest are AI-made, show other faces, or carry another company's name (docs/reel-machine.md has the count).
K, PP = SELLER / "seller-K.mp4", SELLER / "seller-P.mp4"
# Real phone video from a chairlift, free for business use (Pexels, id 36019048; licence read 2026-11-14,
# docs/reel-study-2026-11-14.md). Nobody in it can be recognised, so nobody is shown as vouching for the mask.
LIFT = REPO / "footage/stock/pexels_36019048.mp4"
STOCK = "real stock video from Pexels (id 36019048), a phone held on a chairlift; not the store's, not a buyer's"
# One more real clip from Pexels (same licence), fetched 2026-11-15: a skier's own view of a run between pines.
# Nobody is in it. Only its first 7 seconds are kept on disk; it has no sound.
RUN = REPO / "footage/stock/pexels_36517441.mp4"
RUN_STOCK = "real stock video from Pexels (id 36517441), filmed from a skier's own eyes; not the store's, not a buyer's"
REAL_VIDEO = "real phone footage from a seller's listing video (the mask worn in an office; maker not known)"
AI_SELLER = "AI-made, from a listing video several AliExpress sellers of this mask carry (maker not known)"
AI_OWN = "AI-made by the store from its own listing photo (Kling, 2026-11-11; the owner's approved film)"
# Footage the store made itself on 2026-11-15, at no cost, in the owner's Gemini (docs/reel-machine.md, "Making
# footage"): a picture drawn from the store's own listing photo of one face, then that picture set moving, with
# the sound the scene would have. 720 by 1280 at 24 a second, so each scene is cut with smooth and sharpen.
GEM = REPO / "footage/gemini/clips"
AI_GEM = ("AI-made by the store in Google's Gemini: a picture drawn from the store's own listing photo of this face, "
          "then set moving, with sound (2026-11-15)")
BUYERS = REPO / "footage/funny-face-balaclava-3pack"
REAL = ("a buyer's own photo from our supplier's reviews of this mask, eyes covered (footage.py); the same photos the "
        "owner approved in the first posts and the Reel of 2026-11-14")

# brand -> scene name -> where it comes from. a, b: seconds in the source, at least two frames inside the shot.
# top: rows of the source to leave out (a burned-in caption strip). fx: where the phone-shaped window sits across
# the picture (0 left, 1 right). box: instead of top and fx, the exact window (x, y, w, h) in the source, for a
# shot that must leave something out. sharpen: run the model (small or squeezed sources only). photo: a still
# instead of a film (a real buyer's photo), shown for `seconds` with a slow push. label: the small words in the
# corner while the scene is on (without one: "AI-made scene"). shape="square": keep a square of the source, for a
# square or wide film; such a scene only goes in a film set in the band layout. real: not AI-made. still: the
# source shot is one picture held (film H is nine of them), so every frame is kept and the scene is given a push.
# width, repeats: a source its maker enlarged (a Google Vids export) is read at that width, its repeated frames
# left out. row: the first row of the square a tall scene gives to a band film (150 unless said).
SCENES = {
    "old-man-winter": {
        "lift-stare": dict(src=OWN / "shot1_kling40_t1.mp4", a=0, b=4.0, made=AI_OWN,
                           shows="chairlift selfie in the moustache mask; the woman beside him stares, wide-eyed, in the "
                                 "first 2 seconds, then leans out of the picture: use the first 5 beats only"),
        "red-light": dict(src=OWN / "shot2_kling40_t1.mp4", a=0, b=4.0, made=AI_OWN,
                          shows="the moustache mask on a motorcycle at a red light; a driver turns to stare"),
        "party": dict(src=OWN / "shot3_kling40_t1.mp4", a=0, b=4.0, made=AI_OWN,
                      shows="he walks into a party in the moustache mask with a tray of drinks; the room cracks up"),
        # The party shot again, at its true speed and with its own sound: the room laughing, which the first film
        # carried (film.py shot3=...+1.6). The owner on a cut without it, 2026-11-17: "just the group laugh missing".
        "party-laugh": dict(src=OWN / "shot3_kling40_t1.mp4", a=0, b=4.0, smooth=True, sound=True, made=AI_OWN,
                            shows="he walks into a party in the moustache mask with a tray of drinks; the room cracks up, heard"),
        "mask-off": dict(src=OWN / "shot4_kling40_t3.mp4", a=0, b=5.0, made=AI_OWN,
                         shows="he pulls the hat and the moustache mask off: the same moustache underneath"),
        # The last shot of the approved film (take 2 of shot 5, the one the owner chose): the mask and hat in his hand
        # beside his face; he frowns to about 1.5 s, then breaks into a smile from 2 s. Added 2026-11-17 for `first-a`.
        "smile": dict(src=OWN / "shot5_kling40_t2.mp4", a=0.8, b=4.0, made=AI_OWN,
                      shows="he holds the hat and the moustache mask beside his own face, frowning, then breaks into a smile"),
        "beside-face": dict(src=OWN / "shot5_kling40_t1.mp4", a=0, b=4.0, made=AI_OWN,
                            shows="he holds the moustache mask up beside his own, identical face"),
        "grin-car": dict(src=SELLER / "seller-A.mp4", a=302 / 30, b=332 / 30, top=100, sharpen=True, made=AI_SELLER,
                         shows="the toothless grin leaning out of a car window"),
        "grin-held": dict(src=SELLER / "seller-B.mp4", a=34 / 30, b=82 / 30, box=(440, 200, 280, 498), sharpen=True,
                          made=AI_SELLER,
                          shows="a gloved hand lifts the toothless grin mask into the picture in a gondola (the window "
                                "leaves out the man holding it: his moustache mask has a cigarette, ours has none)"),
        "grin-reveal": dict(src=SELLER / "seller-A.mp4", a=6 / 30, b=151 / 30, top=100, sharpen=True, made=AI_SELLER,
                            shows="chairlift selfie in the toothless grin: goggles up, then the mask pulled off"),
        # the gift story (G): phone-shaped as it is, no caption burned in. Left out: its close-up on the snowboard,
        # where the moustache mask grows an open mouth with a missing tooth that ours does not have.
        "gift-puzzled": dict(src=G, a=25 / 30, b=61 / 30, made=AI_SELLER,
                             shows="a man looks at a wrapped gift box, puzzled"),
        "gift-opens": dict(src=G, a=84 / 30, b=175 / 30, made=AI_SELLER,
                           shows="he looks into the box, bursts out laughing, pulls the moustache mask on and stares, wide-eyed; "
                                 "use the first 2 seconds only: after that the mask's printed mouth opens, which a real one cannot do"),
        "gift-board": dict(src=G, a=195 / 30, b=270 / 30, made=AI_SELLER,
                           shows="a snowboarder in the moustache mask carves down a sunny slope (the mask is small in the picture)"),
        "gift-crew": dict(src=G, a=354 / 30, b=451 / 30, made=AI_SELLER,
                          shows="six skiers on a slope, some in old man masks, laughing and high-fiving (the masks are small)"),
        # the grin among friends (H): square still pictures, 1.5 s each (measured: the frames of a shot are alike)
        "cabin-door": dict(src=HH, a=47 / 30, b=88 / 30, shape="square", still=True, label="AI-made picture", made=AI_SELLER,
                           shows="a man in the moustache mask and goggles opens the door of a Christmas cabin; the room gasps and laughs"),
        "crew-selfie": dict(src=HH, a=227 / 30, b=268 / 30, shape="square", still=True, label="AI-made picture", made=AI_SELLER,
                            shows="a selfie: the toothless grin in front, five friends behind him laughing, at a snowy party"),
        "crew-board": dict(src=HH, a=272 / 30, b=313 / 30, shape="square", still=True, label="AI-made picture", made=AI_SELLER,
                           shows="the toothless grin holding a snowboard, friends laughing behind him"),
        "crew-lodge": dict(src=HH, a=317 / 30, b=358 / 30, shape="square", still=True, label="AI-made picture", made=AI_SELLER,
                           shows="the toothless grin at a lodge table, friends with mugs laughing"),
        # the ride (M): wide, so a square of it; 24 frames a second, so it plays a quarter faster
        "grin-ride": dict(src=M, a=0.2, b=7.0, shape="square", made=AI_SELLER,
                          shows="the toothless grin riding a motorcycle down a desert road, pointing at the camera"),
        # the one real video (R): only the turn of the head, so the wearer's eyes are not in it
        "real-turn": dict(src=R, a=144 / 30, b=189 / 30, real=True, label="A seller's own video of the real mask",
                          made=REAL_VIDEO, shows="the real moustache mask on a real head, turning: grey hair is printed all round the back"),
        # the ride up (stock): real, 60 pictures a second, so every second one is kept
        "lift-ride": dict(src=LIFT, a=0.2, b=3.4, real=True, stock=True, label="Stock video", made=STOCK,
                          shows="the view from a moving chairlift: the lift line, a tower ahead, a chair passing on the way down"),
        # the unpacking (P): the mask comes in a clear bag, as a real buyer's photo of the pack shows (9aebde72...).
        # The film holds 25 pictures a second in a 30 a second file, so each shot is cut at its exact first and last
        # frame (measured: the cuts are at frames 56, 87 and 120) and loses its repeated frames.
        # (a phone-shaped window would put the bag under the held line, so these are squares, for the band layout)
        "unbox-walk": dict(src=PP, a=2 / 30, b=54 / 30, top=224, shape="square", made=AI_SELLER,
                           shows="seen from a seat in the snow: someone walks up and holds out a clear bag with the toothless grin in it"),
        "unbox-bag": dict(src=PP, a=56 / 30, b=87 / 30, top=224, shape="square", made=AI_SELLER,
                          shows="two hands open the clear bag; the toothless grin mask is inside"),
        "unbox-pull": dict(src=PP, a=87 / 30, b=120 / 30, top=224, shape="square", made=AI_SELLER,
                           shows="two hands hold the toothless grin mask up by its top: the one wide eye opening is plain to see"),
        # the mountain selfies (K): wide, so a square of each; 24 a second, so they play a quarter faster
        "stache-stare": dict(src=K, a=0.1, b=4.8, shape="square", made=AI_SELLER,
                             shows="the moustache face under ski goggles on a summit, no cigarette; the picture closes in until the goggles fill it"),
        "grin-laugh": dict(src=K, a=4.96, b=7.63, shape="square", fx=0.35, made=AI_SELLER,
                           shows="the toothless grin under goggles turns to the camera, laughing"),
        "grin-wave": dict(src=K, a=7.79, b=10.09, shape="square", fx=0.62, made=AI_SELLER,
                          shows="the toothless grin under goggles waves at the camera"),
        "grin-goggles": dict(src=K, a=10.25, b=15.0, shape="square", made=AI_SELLER,
                             shows="he lifts his goggles with both hands: young eyes in the mask's one wide opening, then the goggles go back"),
        # Old Man Winter, the grumpy local, on the lift (Gemini). 0 to 3.3 s he stares; 3.3 to 4.5 s he shakes his
        # head once. The video tool drew a goggle maker's logo on the strap during the shake (the picture it
        # started from has none): painted out. From 5.2 s he lifts his goggles and the eye opening gets a black
        # rim that the real mask does not have (real buyers' photos show a thin pale edge): that part is in no scene.
        "local": dict(src=GEM / "lift-stare-02.mp4", a=0, b=5.0, smooth=True, sharpen=0.5, sound=True,
                      paint=(340, 478, 620, 600), made=AI_GEM,
                      shows="close on the moustache face under plain black goggles, in the next seat of a chairlift in falling "
                            "snow: he stares into the camera without moving for 3.3 s, then shakes his head once and looks back"),
        # Three clips set moving in Google Vids from pictures drawn in Gemini (brand/reels/old-man-winter/shots.md).
        # A Vids export is 1080 wide with every fifth frame a repeat: read at 720, its own size, repeats left out.
        # The video tool draws a goggle maker's logo on the strap when a head turns. The owner on that,
        # 2026-11-15: "The logo if fine man". So it stays, and nothing is painted here.
        # The local at the lodge bar: 0 to 3.2 s he stares; 3.3 to 6.6 s he lifts his beer and tries to drink
        # through the mask; by 7.5 s the glass is back on the bar and he stares again.
        "bar": dict(src=GEM / "bar-stare-01.mp4", a=0, b=10.0, width=720, repeats=True, smooth=True, sharpen=0.5, sound=True,
                    made=AI_GEM,
                    shows="the moustache face under goggles at the wooden bar of a ski lodge, skiers laughing behind him: he "
                          "stares, lifts a glass of beer to the printed mouth, cannot drink, and puts it down"),
        # His buddy in the toothless grin on the same chairlift: 0 to 6 s thumbs up, nodding, head tilting; 6.2 to
        # 7.9 s he lifts his goggles (the eye opening shows its thin pale edge, as the real one has) and pulls the
        # mask off; 8 to 10 s a young man laughing, the mask in his glove.
        "grin": dict(src=GEM / "grin-lift-01.mp4", a=0, b=10.0, width=720, repeats=True, smooth=True, sharpen=0.5, sound=True,
                     made=AI_GEM,
                     shows="the toothless grin under goggles in a mustard jacket on a chairlift, thumb up, nodding; from 6.2 s "
                           "he lifts the goggles and pulls the mask off: a young man laughing"),
        # The tap on the shoulder, the shape the most seen ad for this mask opens on. Made the other way round and
        # played backwards, so that the frame with the face is the picture that was checked: the clip starts on him
        # looking back over his shoulder and he turns away. Backwards: a yellow hood from behind (0.5 s), he turns
        # (1.2 s), the grin (1.2 s). Only the first 2.95 s of the clip are used; no sound (it would run backwards).
        # 2026-11-17, for the reaction-first shape (docs/reel-craft-study-2026-11-17.md): a man in a ski rental shop
        # with no mask in the picture at all. The first frame (footage/gemini/stills/shop-back-01.jpg) shows him only
        # from behind, because neither video tool will move a picture that holds a bare face; Gemini's own video tool
        # drew the face when he turned. 0 to 1 s his back; 1 to 3 s he turns, laughing, and points past the camera;
        # 3 to 5 s doubled over, hands on knees; from 5.5 s he wipes his eye. The scene starts as he turns.
        "shop-laugh": dict(src=GEM / "shop-laugh-01.mp4", a=1.2, b=5.2, smooth=True, sharpen=0.5, sound=True,
                           made="AI-made by the store in Google's Gemini: a picture of a ski shop with a man seen from "
                                "behind, set moving by Gemini's video tool. No mask is in it.",
                           shows="a man in a navy ski jacket in a ski rental shop turns to the camera laughing, points past "
                                 "it, and doubles over with his hands on his knees"),
        # 2026-11-21, double down on peek-a (briefs/2026-11-21-double-down.md): shop-laugh's shape moved to a home at
        # Christmas, from words alone in Gemini's video tool, right the first time. 0 to 2.3 s her back, chopping;
        # 2.5 s she turns; 3 to 4 s points past the camera laughing; 4 to 5.5 s a hand over her mouth, crying with
        # laughter; 6 to 7 s doubled over the counter; 7.5 s straightens. The scene starts as she turns.
        # The same, at a front door at dawn (Gemini's video tool, words alone, second try: the first "encountered an
        # error"). Drawn wide, so the scene keeps a closer window (432 of 720 columns). 3.8 s he has turned, laughing;
        # 4.8 s points past the camera; 5.3 s drops his helmet; from 6 s doubled over. His ski bag moves from his
        # side to his back around 6 s: seen at 6 a second, left in.
        "door-laugh": dict(src=GEM / "door-laugh-01.mp4", a=3.8, b=7.8, box=(144, 90, 432, 768), smooth=True, sharpen=0.5,
                           sound=True, made="AI-made by the store in Google's Gemini, its video tool, from words alone. No mask is in it.",
                           shows="a man in black ski clothes on his snowy front step at dawn turns laughing, points past the "
                                 "camera, drops his helmet and doubles over"),
        # The same at a lift's loading station (Gemini's video tool, words alone; it came back with "I'm having a hard
        # time fulfilling your request" printed beside a finished clip). Drawn wide: the scene keeps a closer window.
        # 1.5 s he turns; 2 to 4 s laughs and points past the camera; 4.5 to 5 s leans on the rail; 6 s wipes his eyes.
        "lift-laugh": dict(src=GEM / "lift-laugh-01.mp4", a=1.6, b=5.6, box=(190, 60, 450, 800), smooth=True, sharpen=0.5,
                           sound=True, made="AI-made by the store in Google's Gemini, its video tool, from words alone. No mask is in it.",
                           shows="a lift operator in a red jacket at a chairlift's loading station turns laughing, points past "
                                 "the camera and leans on the rail"),
        "wife-laugh": dict(src=GEM / "wife-laugh-01.mp4", a=2.4, b=7.8, smooth=True, sharpen=0.5, sound=True,
                           made="AI-made by the store in Google's Gemini, its video tool, from words alone. No mask is in it.",
                           shows="a woman in a cream sweater in a kitchen at Christmas turns from the counter laughing, points "
                                 "past the camera, covers her mouth and doubles over"),
        # 2026-11-17, the double take: the bar picture (bar-stare-01.jpg) set moving again in Gemini's own video tool,
        # this time asked for a stranger and for him never to move. He sits dead still, the glass on the table, for
        # all 10 s (looked at close up, two a second: the printed face does not change). A waitress with a tray comes
        # in behind his shoulder at 1.5 s, looks at him from 2 to 4 s, and laughs with her hand over her mouth from
        # 4.5 to 8.5 s. The tool drew her; the first frame holds no bare face up close.
        "bar-waitress": dict(src=GEM / "bar-waitress-01.mp4", a=1.0, b=8.0, smooth=True, sharpen=0.5, sound=True,
                             made=AI_GEM,
                             shows="the moustache face under goggles sits dead still at a bar table, a beer on the table; a "
                                   "waitress with a tray walks in behind him, looks at him twice and bursts out laughing"),
        "tap": dict(src=GEM / "tap-turn-01.mp4", a=0, b=2.95, width=720, repeats=True, smooth=True, sharpen=0.5, reverse=True,
                    made=AI_GEM,
                    shows="from behind: a yellow hood on an empty slope, a glove on his shoulder; he turns round and it is the "
                          "toothless grin under goggles"),
        # The same clip from 8.6 s back to 2.6 s, played backwards: a young man pulls the mask on, sets his goggles,
        # then nods with his thumb up (the shape "mask pulled on" of the most seen ads, in one shot). No sound.
        "grin-on": dict(src=GEM / "grin-lift-01.mp4", a=2.6, b=8.6, width=720, repeats=True, smooth=True, sharpen=0.5,
                        reverse=True, made=AI_GEM,
                        shows="a young man on a chairlift pulls the toothless grin mask down over his face, sets his goggles, "
                              "and gives a thumbs up"),
        # The second night's clips (2026-11-16), each from a picture drawn in Gemini and set moving in Google Vids.
        # The pack as it arrives: two bare hands hold the grin mask up over a lodge table, the other two lie
        # below beside a torn clear bag. 0 to 4 s the hands shake it and stretch the eye opening wide, twice.
        # From 4.5 s the tool lays it on the moustache mask and it is gone (two masks left): in no scene. In a
        # film this scene sits in the band layout, whose square shows the hands and the grin mask.
        "unpack": dict(src=GEM / "unpack-01.mp4", a=0, b=4.0, width=720, repeats=True, smooth=True, sharpen=0.5, sound=True,
                       row=110, made=AI_GEM,
                       shows="two bare hands hold the empty toothless grin mask up over a wooden lodge table and stretch its eye "
                             "opening wide; the other two masks lie below it beside a torn clear bag"),
        # The spectacle opening (2026-11-19, the owner: "Should we try using viral hooks like the one in this video?",
        # a streetwear Reel that opens on a truck spilling boxes and hands one to an unboxing). One Gemini clip from
        # a picture of a chairlift carrying stacks of plain boxes, seen from a skier's own skis. 0 to 3.2 s the
        # nearest stack tips, the boxes fall and one slides to a stop between the ski tips. 3.2 to 8.2 s the box
        # sits and two black gloves settle on it, then open it on empty cardboard: in no scene. No mask and no
        # face in it. The scene ends on the clip's frame 84 (3.5 s), which is the first frame of `box-bridge`.
        "box-fall": dict(src=GEM / "box-lift-01.mp4", a=0, b=3.5, smooth=True, sharpen=0.5, sound=True, made=AI_GEM,
                         shows="from a skier's own skis: a chairlift carrying stacks of plain cardboard boxes; the nearest "
                               "stack tips, the boxes fall on the slope and one slides to a stop between the ski tips"),
        # The owner on the cut that went fall, flaps, grab, stretch as four shots: "I hate it. I want it
        # continuous". So the four clips are one chain, each beginning on the exact frame the one before ends on
        # (measured: the frames either side of each join differ by 2.5 to 7 in 255 on average, the grain of two
        # encodes). The bridge, Flow, 4 s: first frame the fall clip's frame 84, last frame `box-masks-01.jpg`.
        # 0.5 to 1.5 s two black gloves take the box, 1.75 to 2.5 s the flaps open on the three masks, from 3 s
        # it rests on the picture. A film cuts each clip in its resting tail, where nothing moves.
        "box-bridge": dict(src=GEM / "box-bridge-01.mp4", a=0, b=4.0, smooth=True, sharpen=0.5, sound=True, made=AI_GEM,
                           shows="two black ski gloves open the box on the snow: the three masks lie inside"),
        # The same box a moment later, flaps open, the three masks inside (the owner on the first cut, which went
        # from the flaps to the lodge table: "the mask should be inside the box what the hell and I don't like that
        # cut"). Two pictures were drawn in Gemini first, each with the listing photo attached and each looked at
        # full size against it: the three masks lying in the box (`box-masks-01.jpg`, an edit of the clip's own
        # frame at 9.4 s) and two black gloves holding the grin mask up over the box (`box-lift-grin-01.jpg`).
        # Google Flow (the owner's plan, 250 credits of its own) then made two clips that meet on the second
        # picture. Asked only to lift a mask out, with no picture of it held up, Gemini's tool had redrawn the
        # lifted mask as another face (`box-masks-01.mp4` from 1.5 s: in no scene).
        # The grab, 4 s, first frame the three masks, last frame the held mask: 0 to 0.7 s the masks lie there,
        # 0.75 to 1.75 s the gloves reach in, 2 to 2.75 s the grin mask comes up, then it is held. Looked at close
        # up, 4 a second: the three faces as they ship throughout, black sleeves.
        "box-grab": dict(src=GEM / "box-grab-01.mp4", a=0, b=4.0, smooth=True, sharpen=0.5, sound=True, made=AI_GEM,
                         shows="the open box on the snow from above, the three masks inside; two black gloves reach in "
                               "and lift the toothless grin mask up out of it"),
        # The stretch, 6 s, from the held mask: 0.4 to 0.9 s one shake, 1.25 to 1.8 s and 3 to 3.75 s the gloves
        # pull the top apart and the eye opening stretches wide, the print stretching with the fabric. Looked at
        # close up, 4 a second: the same face throughout; the two masks in the box do not change.
        "box-stretch": dict(src=GEM / "box-lift-grin-01.mp4", a=0, b=6.0, smooth=True, sharpen=0.5, sound=True,
                            made=AI_GEM,
                            shows="two black gloves hold the toothless grin mask up over the box, shake it and stretch "
                                  "its eye opening wide; the other two masks lie in the box"),
        # Owner on heli-drop and drone-drop, 2026-11-21: "Something's off about the films. Specifically the box scene.
        # It's too smooth and has wierd sounds and also it has cuts that make it not flow." Found on the films: each
        # Flow clip carried its own made-up sound (a loud engine hum that dropped to near silence at the next clip,
        # music and bangs in the drone clip), so the sound jumped at every join; at each join the picture went still
        # for 0.3 to 0.6 s and then jumped a frame. So these scenes play Flow's own 24 pictures a second with no
        # frames drawn in between (no `smooth`, a quarter quicker), carry no sound of their own, and each join is cut
        # on the pair of frames measured to match best. `box-stretch-raw` is crew-drop's stretch the same way.
        "box-stretch-raw": dict(src=GEM / "box-lift-grin-01.mp4", a=0, b=6.0, sharpen=0.5, smooth=True, sound=True, made=AI_GEM,
                                shows="two black gloves hold the toothless grin mask up over the box, shake it and stretch "
                                      "its eye opening wide; the other two masks lie in the box"),
        # crew-drop again (2026-11-21, owner "2" to more films like crew-drop, then "Yes" to the box landing already
        # open, "he just has to reveal it"): brief experts/brands/old-man-winter/briefs/2026-11-21-crew-drop-again.md.
        # One thing changed in the opening: what drops the boxes. Gemini pictures `heli-drop-01.jpg` and
        # `drone-drop-01.jpg`, both edits of crew-drop's own first picture (the run, trees and skis kept). Flow,
        # Omni 1.2 Flash, 720p, 4 s, first and last frame, 12 credits each. Every frame read.
        # heli-drop-02: first frame the helicopter, last frame `box-masks-01.jpg`. 0 to 2.6 s right: the net comes
        # down, the boxes scatter, the helicopter climbs out of frame, one box slides to the ski tips and its flaps
        # open on the three faces as they ship (frame 62 kept as `stills/heli-open-frame-62.jpg`). From 2.7 s the
        # gloves come in as warped dark shapes and a yellow patch flashes on one cuff: in no scene. (heli-drop-01,
        # 12 credits, started on the landed box instead of the helicopter: not used.)
        "heli-fall": dict(src=GEM / "heli-drop-02.mp4", a=0, b=2.6, sharpen=0.5, smooth=True, sound=True, made=AI_GEM,
                          shows="from a skier's own skis: a helicopter over the run lets down a net of cardboard boxes; they "
                                "scatter, it climbs away, one box slides to the ski tips and its flaps open on three masks"),
        # open-lift-01: first frame `heli-open-frame-62.jpg`, last frame `box-lift-grin-01.jpg` (the first frame of
        # `box-stretch`). 0.6 to 1 s two black gloves come in from the bottom, 1.5 to 2.5 s they reach in, 2.2 to 3 s
        # the grin comes up, then it is held. The flaps fold out wider as the camera comes overhead. The three faces
        # hold throughout.
        # drone-drop-01: first frame `drone-drop-01.jpg`, last frame `heli-open-frame-62.jpg`, so it meets `open-lift`
        # like the helicopter does. 0 to 1 s the drones come down the run; 1.2 to 1.5 s a second drone flies right
        # behind the first and the two overlap (they part again, each with its box); 1.5 s the box drops, the near
        # drone climbs over the camera; 2 s the box lands at the ski tips, 2.3 s its flaps open on the three faces;
        # from 3 s it rests on the picture.
        "drone-fall": dict(src=GEM / "drone-drop-01.mp4", a=0, b=4.0, sharpen=0.5, smooth=True, sound=True, made=AI_GEM,
                           shows="from a skier's own skis: delivery drones carrying boxes fly down the run; the nearest drops "
                                 "its box, which lands at the ski tips and opens on three masks"),
        # The drone clip ends with the side flaps splayed wide, not on `heli-open-frame-62` as asked, so `open-lift`
        # snapped the flaps in at the join (the jump check let it through; seen on the every-frame sheet). Its own
        # lift instead: drone-lift-01, first frame its last frame (`stills/drone-open-frame-95.jpg`), last frame
        # `box-lift-grin-01.jpg`, 12 credits. 0.8 to 1.1 s the gloves come in, 2.5 to 3.4 s the grin comes up.
        # drone-lift-02 (the same day, 12 credits): drone-lift-01 began with the box sitting still for 0.8 s before
        # the gloves, a lull the owner read as the film stopping ("same kind of problem"). This one starts on the
        # drone clip's frame 82 (`stills/drone-open-frame-82.jpg`, the box open, the camera settled) with the gloves
        # in by 0.3 s; it lifts the grin by 2.9 s. Every frame read: gloves as gloves, the three faces hold.
        "drone-lift": dict(src=GEM / "drone-lift-02.mp4", a=0, b=4.0, sharpen=0.5, smooth=True, sound=True, made=AI_GEM,
                           shows="the open box between the skis, three masks inside; two black gloves come in, reach in and "
                                 "lift the toothless grin mask up over the box"),
        "open-lift": dict(src=GEM / "open-lift-01.mp4", a=0, b=4.0, sharpen=0.5, smooth=True, sound=True, made=AI_GEM,
                          shows="the open box between the skis, three masks inside; two black gloves come in, reach in and "
                                "lift the toothless grin mask up over the box"),
        # Batch 21 (2026-11-22, brief experts/brands/old-man-winter/briefs/2026-11-22-versions-of-winners.md, film A).
        # parcel-laugh-01: Gemini's video tool, words alone, first try, 10 s. 0.5 s he looks into the parcel and
        # freezes; 1.5 to 2.2 s looks up at us; 2.5 s back into the box, smiling; 5.0 s two friends lean in; 6 to 8 s
        # all three laughing, one points into the box. The inside is never seen. Two scenes of it, the second a
        # closer window, so the cut between them reads as a punch-in and the 2 s where he only smiles is left out.
        "parcel-freeze": dict(src=GEM / "parcel-laugh-01.mp4", a=0.5, b=2.9, sharpen=0.5, sound=True,
                              made="AI-made by the store in Google's Gemini, its video tool, from words alone. No mask is in it.",
                              shows="a man in a grey sweater in a ski cabin doorway looks into an open parcel, freezes, looks up "
                                    "at us and back into the box"),
        "parcel-crew": dict(src=GEM / "parcel-laugh-01.mp4", a=4.9, b=8.0, box=(72, 150, 576, 1024), sharpen=0.5, sound=True,
                            made="AI-made by the store in Google's Gemini, its video tool, from words alone. No mask is in it.",
                            shows="two friends lean in over the parcel and all three burst out laughing, one pointing into it"),
        # parcel-lift-01: Flow, 12 credits, first frame `stills/parcel-masks-01.jpg`, last `stills/parcel-lift-01.jpg`
        # (both drawn in Flow from the listing photo). The hand reaches in 0.6 to 2 s, lifts the moustache 2.1 to
        # 2.9 s, holds. Two hands hold the box AND a third arm in the same sweater lifts: the window leaves out the
        # right 15 in 100 of the picture, where the second holding hand is, so it reads as one man's two hands.
        "parcel-lift": dict(src=GEM / "parcel-lift-01.mp4", a=0, b=4.0, box=(0, 96, 612, 1088), sharpen=0.5, made=AI_GEM,
                            shows="looking down into the open parcel, the three masks inside; a hand reaches in and lifts the "
                                  "moustache mask up toward us"),
        # chair-trio-01: Flow, 12 credits, first frame `stills/chair-trio-01.jpg` (Flow, from the listing photo: the
        # three faces as they ship, black goggles). They sit dead still; the middle one's thumb comes up at 3.1 s.
        "chair-trio": dict(src=GEM / "chair-trio-01.mp4", a=0, b=4.0, box=(40, 100, 640, 1138), sharpen=0.5, made=AI_GEM,
                           shows="three riders on a sunny chairlift in the three faces, goggles on, dead still; the middle one "
                                 "raises a thumb"),
        # Film B, second making (2026-11-22). The first cut joined two Flow clips that both started from one picture
        # (owner: "transition between these two frames is inconsistnet") and ended on the mask dragged off under the
        # chin (owner: "the way he takes the mask off is unrealistic"; the real mask cannot). Those two clips
        # (`crew-station-01`, `crew-reveal-01`) are in no scene. crew-pinch-01: Flow, 18 credits, 6 s, ONE shot from
        # `stills/wb8-crew-goggles-first-frame.jpg` (set beside the listing photo first: the three faces as they
        # ship, goggles on). He swings the chair 0 to 1.2 s, the glove comes up 1.4 s, pinches the cheek and pulls
        # the print out like cloth 2.4 to 3.2 s (frames 58 to 76, each read close up), lets go, hand back on the bar
        # 4 s. Goggles on throughout, nothing comes off.
        "crew-pinch": dict(src=GEM / "crew-pinch-01.mp4", a=0, b=6.0, sharpen=0.5, sound=True, made=AI_GEM,
                           shows="three lift operators in red jackets at a loading station at dawn, each in one face, "
                                 "goggles on; the front one pinches the cheek of his mask and the print stretches like cloth"),
        # Film C. chair-stretch-01 (Flow, 12): from the rider's own seat, gloves hold the moustache mask limp over
        # the run, shake it (0.25 to 0.6 s) and stretch it wide (0.9 to 1.3 s, 2.3 to 2.9 s); the face holds.
        "chair-stretch": dict(src=GEM / "chair-stretch-01.mp4", a=0, b=4.0, sharpen=0.5, made=AI_GEM,
                              shows="from a chairlift seat, two black gloves hold the moustache mask empty over the run, "
                                    "shake it and stretch it wide twice"),
        # ski-away-01 (Flow, 12; first frame `stills/skiers-back-01.jpg`): the three look back at us to 1.2 s, turn
        # at 1.4 to 1.9 s and ski off down the run.
        "ski-away": dict(src=GEM / "ski-away-01.mp4", a=0, b=4.0, sharpen=0.5, made=AI_GEM,
                         shows="three skiers in the three faces look back over their shoulders, turn and ski away"),
        # Film D. chair-point-01 (Gemini, words alone): he looks down at 1 s, points at 2 s, both stare open mouthed
        # 3.5 to 5 s, laugh from 5.5 s. What they see is never shown.
        "chair-point": dict(src=GEM / "chair-point-01.mp4", a=1.5, b=6.0, sharpen=0.5, sound=True,
                            made="AI-made by the store in Google's Gemini, its video tool, from words alone. No mask is in it.",
                            shows="two riders on a sunny chairlift: one looks down, points, both stare down amazed"),
        # mogul-run-01 (Flow, 12; first frame `stills/under-lift-far-01.jpg`, last `stills/under-lift-01.jpg`): from
        # the chair, a skier in green comes down the bumps, stops in a burst of snow at 2.3 to 3 s and looks up from
        # 3 s: the moustache. Drawn wide, so the scene keeps a closer window; he is inside it from 1.2 s.
        "mogul-run": dict(src=GEM / "mogul-run-01.mp4", a=1.2, b=4.0, box=(160, 180, 450, 800), sharpen=0.5, made=AI_GEM,
                          shows="from a chairlift, a skier in green comes down the bumps, stops in a burst of snow right "
                                "below and looks up: the moustache face, goggles on"),
        # The pull-back reveal (2026-11-19; the shape of a 402,000 like Reel on the owner's Explore page,
        # dtc_driven `Dd7ff4GTfoy`: a car shown in close detail, the camera pulls back, the whole car). Two pictures
        # drawn in Flow, each set beside the listing photo: the rider on a ridge (`ridge-grin-01.jpg`) and an
        # extreme close-up of the printed mouth (`ridge-mouth-01.jpg`, the same gaps, the fabric weave showing).
        # One Flow clip between them, 5 s: one steady move back, no cuts; the teeth keep their pattern all the way
        # out (looked at 8 a second); no frame jump. A clean shot that does not pretend to be a phone video.
        "ridge-pull": dict(src=GEM / "ridge-pullback-01.mp4", a=0, b=5.0, smooth=True, sharpen=0.5, sound=True, made=AI_GEM,
                           shows="an extreme close-up of the toothless grin print; the camera pulls back and it is a ski "
                                 "mask on a skier in a yellow jacket standing on a snowy ridge"),
        # 2026-11-21, double down on pull-back (the second most seen film, 439 views, 6 shares): the same shot with
        # ONE thing changed, the moustache face. Flow pictures: ridge-grin-01 edited to the moustache from its
        # listing photo, and a close-up of the printed moustache with the goggles' lower rim at the top (the first
        # try showed the listing photo's white band there and lost the hood mid-move: not used, 7 credits). Clip
        # `stache-pullback-02` (Flow, Omni 1.1 Flash, 720p, 4 s, first and last frame, 7 credits): one steady
        # move back, hood down, moustache and mouth steady (looked at 6 a second). NOT one move, owner the same hour
        # ("pull-stache has a wierd cut in it", then "it's still not fixed"): from 1.1 to 1.3 s Flow dissolves the
        # close-up into another picture (a broad moustache melts into a curled one, the jacket fades in), which 4 and
        # 6 a second sheets skipped and the jump check cannot see. Every frame read: clean from 1.35 s. The scene
        # starts at 1.4 s.
        "stache-pull": dict(src=GEM / "stache-pullback-02.mp4", a=1.4, b=4.0, smooth=True, sharpen=0.5, sound=True, made=AI_GEM,
                            shows="an extreme close-up of the white moustache print under goggles; the camera pulls back and "
                                  "it is a ski mask on a skier in a yellow jacket standing on a snowy ridge"),
        # Christmas one take (2026-11-21, experts/brands/old-man-winter/briefs/2026-11-21-three-ideas.md, idea 1): two
        # Gemini pictures from the listing photos (`footage/gemini/stills/christmas-box-01.jpg`, `christmas-sofa-01.jpg`)
        # and one Flow clip between them (Omni 1.2 Flash, 720p, 12 credits). Flow drew a cut at 1.17 s instead of one
        # move, so it is two scenes; the frames before the cut and the whip into it are left out. Faces looked at close
        # up: the prints hold, nothing melts, no printed mouth moves. Its own sound is left out: a loud swell from 1 s
        # to 2.5 s that nobody here has heard.
        "xmas-box": dict(src=GEM / "christmas-pull-01.mp4", a=0, b=1.05, smooth=True, sharpen=0.5, made=AI_GEM,
                         shows="looking down into an open cardboard gift box on a lap in red plaid pyjamas: the moustache "
                               "mask lies flat on white tissue paper, its printed face staring straight up"),
        "xmas-sofa": dict(src=GEM / "christmas-pull-01.mp4", a=1.17, b=4.0, smooth=True, sharpen=0.5, made=AI_GEM,
                          shows="a man on a sofa in red plaid pyjamas, holding the open box, wearing the toothless grin; the "
                                "camera pulls back: five people in matching pyjamas, all in the masks (two moustache, three "
                                "grin), sitting dead still in front of the Christmas tree and staring at the camera"),
        # GTA 6 launch week (2026-11-20, brief `experts/brands/old-man-winter/briefs/2026-11-20-gta-launch.md`,
        # execution A): 2013, three young friends on a chairlift, a still drawn in Flow (bare faces, so it is held,
        # not set moving); 2026, the same picture with the three masks on, set moving in Flow: the friend on the
        # left pinches the moustache mask's cheek and the print stretches with the fabric.
        # The GTA 6 film, version 4 (experts/brands/old-man-winter/briefs/2026-11-20-gta-waiter.md): pictures drawn
        # free in Google Flow from lift-2026-01 (friends' faces covered, commercial light), set moving. The stare is
        # one Veo 3.1 Fast clip (20 credits; its first 4 s are not used: he touches his face and a chair passes
        # overhead where the words go). The first cut held the phone and the empty seat as stills; the owner:
        # "Why are the first and third scenes stale?", then "Make the flow make sense. Animate it all", so both
        # were set moving in Gemini (no Flow credits). The phone shot starts as the phone lights (0.75 s in the
        # clip): the first 0.75 s held no question, so the film's first frame was setup.
        "waiter-phone": dict(src=GEM / "waiter-02.mp4", a=0.75, b=3.2, smooth=True, sharpen=0.5, sound=True,
                             made="AI-made by the store in Google's Gemini from its own Flow picture (2026-11-20)",
                             shows="a chairlift seen straight on in late sun: two friends with goggles and neck warmers; "
                                   "the moustache mask in the middle looks down, his phone lights, he looks up at the lens"),
        "waiter-stare": dict(src=GEM / "waiter-01.mp4", a=4.75, b=6.75, smooth=True, sharpen=0.5, sound=True,
                             made="AI-made by the store in Google Flow (Veo 3.1 Fast) between two of its own pictures (2026-11-20)",
                             shows="the camera pushes in on the moustache mask until the face fills the screen, staring "
                                   "straight into the lens; the printed face holds still"),
        # Owner: "I want to 'see' the person disappearing". One Veo 3.1 Fast clip (20 credits) from the wide stare
        # (a frame of waiter-02) to the empty seat; the first wording ("bursts into a cloud") failed in Flow and was
        # not charged. After 4.75 s another chair passes overhead where the words go.
        "waiter-vanish": dict(src=GEM / "waiter-04.mp4", a=0.9, b=4.5, smooth=True, sharpen=0.5, sound=True,
                              made="AI-made by the store in Google Flow (Veo 3.1 Fast) between two of its own pictures (2026-11-20)",
                              shows="wide on the lift, the moustache mask stares at the camera, then vanishes in a burst of "
                                    "snow; his skis and poles drop into the empty seat and the two friends turn to it"),
        # The GTA 6 film, version 5 (experts/brands/old-man-winter/briefs/2026-11-20-gta-v5.md, idea 2): the crew's chat
        # drawn by brand/reels/chat.py (no AI), then one plain clip of the one who skipped the trip.
        # drawn=True: a drawn clip holds still between messages on purpose, so its repeated frames are kept
        "skip-chat": dict(src=GEM / "chat-skip.mp4", a=0.0, b=4.0, label="", drawn=True, sound=True,
                          made="drawn by the store's own code (brand/reels/chat.py), 2026-11-20",
                          shows="a group chat, SKI TRIP: Mike, Jake and Dave; Dave is not coming because GTA 6 is out"),
        # One Veo 3.1 Lite clip (10 credits) from a free Flow picture made from the moustache listing photo (the first
        # draw had a black rim round the eye opening and a garbled lift ticket; both fixed before the clip). Its
        # first 2 s have a head shift and a hand move; from 2 s he sits still, the TV light moves, one real blink.
        "skip-couch": dict(src=GEM / "skip-couch-01.mp4", a=2.0, b=5.2, smooth=True, sharpen=0.5, sound=True,
                           made="AI-made by the store in Google Flow (Veo 3.1 Lite) from its own picture (2026-11-20)",
                           shows="the moustache mask on a couch in a dark room lit by a TV off screen, a controller in "
                                 "his hands, his ski jacket on and his helmet beside him, not moving"),
        "lift-2013": dict(photo=REPO / "footage/gemini/stills/lift-2013-01.jpg", seconds=1.6, label="AI-made picture",
                          made="AI-made by the store in Google Flow from words only (2026-11-20)",
                          shows="2013: three young friends in neon ski jackets on a chairlift, grinning at the camera"),
        "lift-2026": dict(src=GEM / "lift-2026-03.mp4", a=0, b=4.7, smooth=True, sharpen=0.5, sound=True, made=AI_GEM,
                          shows="the same three on the same chairlift in the same jackets, now in the grin, the moustache "
                                "and the old woman masks; the friend on the left pinches and stretches the moustache mask"),
        # A man at home in a hoodie and pyjama trousers, the grin mask and goggles on, a Christmas tree behind, an
        # open box at his feet: 0 to 6 s two thumbs up and a small proud dance, from 6.5 s his arms spread wide.
        # His head sits where the held line goes, so a film sets this scene in the band layout (rows 300 down).
        "home": dict(src=GEM / "home-01.mp4", a=0, b=10.0, width=720, repeats=True, smooth=True, sharpen=0.5, sound=True,
                     row=300, made=AI_GEM,
                     shows="a man at home in a grey hoodie and pyjama trousers wears the toothless grin mask and ski goggles, a "
                           "Christmas tree behind him: two thumbs up, a small dance, then both arms spread wide"),
        # Two friends in the moustache face and the grin take a selfie on the summit; from 2.3 s a laughing friend
        # leans in from the left. Both tools refuse to move a picture that shows a bare face (Vids: "goes
        # against our terms"; Gemini: "interests of third-party content providers"), so the picture held only
        # the two masked men and the words asked the video tool to bring her in. From 5 s the local turns his
        # head and the mask's side is drawn as a pattern the real one does not have: that part is in no scene.
        "duo": dict(src=GEM / "duo-01.mp4", a=0, b=4.8, width=720, repeats=True, smooth=True, sharpen=0.5, sound=True,
                    made=AI_GEM,
                    shows="a selfie on a summit: the moustache face up close, dead still, the toothless grin behind him with a "
                          "thumb up; a friend in a bobble hat leans in from the left and bursts out laughing"),
        # The buddy after a fall in deep powder, skis crossed behind him (made in Gemini's own video tool: 720
        # wide, 24 a second). 0 to 2.3 s: a thumb up from the snow, then he starts to lift his head. From 2.5 to
        # 5.0 s the tool closes the printed mouth and then opens it wide, which printed fabric cannot do: in no
        # scene. (Seen only in close-ups a quarter second apart, after a film had been cut on those seconds.)
        "fall": dict(src=GEM / "fall-01.mp4", a=0, b=2.3, smooth=True, sharpen=0.5, sound=True, made=AI_GEM,
                     shows="the toothless grin under goggles, face down in deep powder with his skis crossed behind him, a thumb "
                           "up; he starts to lift his head"),
        # The same fall from 7.8 s: the thumb up again, the grin as printed and steady. Between 5.3 and 7.7 s his
        # head drops into the snow and comes up, and from 6.8 s the printed grin widens as in a laugh (seen in
        # close-ups of the cut scene): in no scene.
        "fall-up": dict(src=GEM / "fall-01.mp4", a=7.8, b=10.0, smooth=True, sharpen=0.5, sound=True, made=AI_GEM,
                        shows="the same fall a few seconds on: his thumb up out of the snow again, the grin as printed"),
        # The local on the tailgate of an old pickup in an empty resort lot at dawn (Gemini's video tool). 0 to
        # 3.5 s he stares, arms crossed; 4 to 5.5 s he looks down at his wrist; 6 s he looks up; 7 to 8 s he
        # shakes his head once. The mask was looked at close, a quarter second apart: the face as it ships.
        # He is small in the clip (two cold readers: "nothing moves"), so the scene keeps a closer window of it:
        # 540 of its 720 columns, which the sharpening model then doubles.
        "lot": dict(src=GEM / "lot-01.mp4", a=0, b=10.0, box=(90, 250, 540, 960), smooth=True, sharpen=0.5, sound=True,
                    made=AI_GEM,
                    shows="the moustache face under goggles, arms crossed on the tailgate of an old pickup in an empty resort "
                          "parking lot at dawn: he stares, looks down at his wrist, looks up and shakes his head"),
        # a skier's own view (stock): 60 pictures a second, so every second one is kept
        "ski-run": dict(src=RUN, a=0.2, b=3.4, real=True, stock=True, what="ski clip", label="Stock video",
                        made=RUN_STOCK,
                        shows="seen from a skier's own eyes: blue skis running down a soft trail between snowy pines"),
        "buyer-grin": dict(photo=BUYERS / "review-photo_3256813129266143_Afe832d580ded4ca7847f82911a36c7fa4_jpg.jpg",
                           seconds=1.2, label="A real buyer's own photo", made=REAL,
                           shows="a real buyer in the toothless grin and his own ski goggles, in a kitchen"),
        "buyer-moustache": dict(photo=BUYERS / "review-photo_3256813129266143_Acf400814c4b449ddbe35523ac3ce5c12m_jpg.jpg",
                                seconds=1.2, label="A real buyer's own photo", made=REAL,
                                shows="a real buyer in the moustache mask and his own ski goggles, in a kitchen"),
        **{f"real-{k}": dict(photo=BUYERS / f"review-photo_3256813129266143_{name}_jpg.jpg", seconds=1.2, punch=True,
                             label="Real buyers' own photos", made=REAL, shows=shows)
           for k, (name, shows) in enumerate([
               ("Afe832d580ded4ca7847f82911a36c7fa4", "the toothless grin under ski goggles, in a kitchen"),
               ("A5d079aee2579400f8e548cee1151fd9bH", "the toothless grin and sunglasses, in a hallway"),
               ("Acf400814c4b449ddbe35523ac3ce5c12m", "the moustache under ski goggles, in a kitchen"),
               ("A7bed84962f434afbb844a03767de8f1d5", "the toothless grin and sunglasses, in a car"),
               ("Ab6b07bd39348439596df6da9796f8fb61", "the moustache and round sunglasses, in a kitchen"),
               ("Af8ba4127de9d43dab7ecb313452f06b3w", "the toothless grin and round sunglasses, in a kitchen"),
               ("A6ee0865e173e4ca38fb4941a280dce7eQ", "the toothless grin from the side, in a hallway"),
               ("Ad65fb8cea5e846d0b5125bbd92396c9e6", "the moustache and round sunglasses, close"),
               ("A822f646f4ab6442884293d52b2ee224eY", "the toothless grin mask laid flat on a table: what arrives"),
           ], 1)},
    },
}


# Since 2026-11-15 the sharpening model runs on the graphics card (about a second a frame, where the processor took
# five), so every scene cut from a source under 1080 wide gets it: at half strength over a plain enlargement,
# because the model alone draws edges that look painted. Sellers A and B keep the full model their films were
# made with. The scenes among these whose sources hold 24 or 25 pictures a second (the store's own shots and
# sellers G, K, M and P) still play a quarter faster than they were shot: the 27 films of 2026-11-15 are timed
# on that, so it is left alone. Every scene cut since has `smooth` and plays at its true speed.
for _name in ("lift-stare", "red-light", "party", "mask-off", "beside-face", "gift-puzzled", "gift-opens", "gift-board",
              "gift-crew", "cabin-door", "crew-selfie", "crew-board", "crew-lodge", "grin-ride", "real-turn", "unbox-walk",
              "unbox-bag", "unbox-pull", "stache-stare", "grin-laugh", "grin-wave", "grin-goggles"):
    SCENES["old-man-winter"][_name]["sharpen"] = 0.5


def P(scene, beats, at=0.0, say=None, after=0, line=None, hold=False, punch=None, push=0.0, gain=None, soft=False):
    """One part of a film: a scene, its length in beats, where in the scene it starts (seconds), a second line of
    words that appears `after` that many beats, and its own held line when the film's line changes with the shot.
    hold: the one frame at `at`, held for the whole part while the picture drifts closer (a freeze on the reveal).
    soft: the held frame starts at its own size instead of a twenty-fifth closer, for a freeze on the very frame the
    part before it ends on (mirror-turn, 2026-11-24: the jump read to the check as two shots joined as one).
    punch: the beat inside the part where the picture jumps a tenth closer and settles back.
    push: how much closer the picture drifts over the whole part (0.05: a twentieth), for a shot where the man
    sits still: five cold readers of 2026-11-16 said of such a shot that "nothing moves", and a shot that still
    reads to the check as a frame repeated.
    gain: the scene's own sound kept at its own loudness, moved by this many dB, instead of set to the film's level
    (a chain of clips whose sounds must keep their sizes: a helicopter loud, a glove's rustle quiet; owner,
    2026-11-21: the sounds should "fit exactly what's going on in the video")."""
    return dict(scene=scene, beats=beats, at=at, say=say, after=after, line=line, hold=hold, punch=punch, push=push,
                gain=gain, soft=soft)


GRIN, EYES, CRY, TREE, SHOCK, FISH = "\U0001F602", "\U0001F440", "\U0001F62D", "\U0001F384", "\U0001F633", "\U0001F41F"
END = ("Three faces.", "One for you, two for your crew.")       # the owner's approved closing line
KEY = {"old-man-winter": "funny-face-balaclava-3pack"}          # brand -> the product record whose bans bind its words
# What every caption of a brand ends on: its line, that the film is AI-made (the mask page's own wording), hashtags.
TAIL = {"old-man-winter": "Grumpy old man ski masks. One for you, two for your crew. Link in bio.\n\n"}
# Right after the AI line, where the doubt starts: where the real buyers' photos are (owner, 2026-11-21: "Done, it's up";
# experts/brands/old-man-winter/proof.md, doubts 1 and 2, one stop after the film)
PROOF = {"old-man-winter": "Real buyers' own photos: the REAL BUYERS highlight on our profile.\n\n"}
REAL_WITH_BUYERS = "AI-made scenes. The two buyers' photos and the three masks at the end are real.\n\n"
REAL_MASKS_ONLY = "AI-made scenes. The three masks at the end are the real ones.\n\n"   # the mask page's own wording
ALL_REAL = ("Nothing here is AI-made. Real buyers at our supplier took these photos of their own masks; "
            "the three masks at the end are the real ones.\n\n")
ALL_REAL_VIDEO = ("Nothing here is AI-made. The photos are real buyers' own, from our supplier's reviews; the clip is "
                  "a seller's own video of the mask; the three masks at the end are the real ones.\n\n")
ALL_REAL_STOCK = ("Nothing here is AI-made. The chairlift clip is stock video; the photos are real buyers' own, from "
                  "our supplier's reviews; the three masks at the end are the real ones.\n\n")
AI_WITH_STOCK = "AI-made scenes. The chairlift clip is real stock video. The three masks at the end are the real ones.\n\n"
LOCAL_END = ("Old Man Winter Co.", "One for you, two for your crew.")
# For a film where the mask never comes off: about half of the 22 cold readers of batch 6 took the printed face for
# the man's own, or for a filter, at least at first. The three real masks then land as the answer, under these words.
# The last line of every film (owner "yes all", 2026-11-23): the captions ask for the comment word, so the film does
# too, in the letters of the line above it. Until then: "Link in bio", size 46, regular. The films already
# finished had the line swapped in place (docs/owner-decisions.md, 2026-11-23).
END_ASK = "Comment MASK for the link"
# Owner, 2026-11-23: "drop the end card for good", "just the comment mask line at the end scene", in the words of
# the Reel shown that day ('Comment "TENT" if you want yours'), "and test different variations". A film made from now
# on (a batch after CARD_UNTIL) ends on its last scene with one of these over it; a recipe picks with ask="B".
# The older films keep their card unless they are among the 27 cut on 2026-11-23 (ask_cut/plan.json): 14 would
# fall under 4 seconds without it (owner: "Keep"). A recipe can force either way with card=True or card=False.
ASKS = {"A": ('Comment "MASK" if', "you want yours"), "B": ("Want one?", 'Comment "MASK"'), "C": ('Comment "MASK"', "to get yours")}
CARD_UNTIL = 22
# TikTok's copy of a film (owner "Yes ... 3", 2026-11-25): nothing answers a comment there (the link sender reads
# Instagram only), so the same film is cut with these words in the ask's place. `machine.py films <names> --tiktok`
# writes it to <brand>/tiktok/; the Instagram file is not touched.
TIKTOK_ASK = ("Want one?", "Link in bio")
TIKTOK_END_ASK = "Link in bio"
# YouTube's copy (owner "Yes 1-8", 2026-11-29): a Short has no bio and its description link cannot be tapped (YouTube,
# since 2023-08-31), so the way to the shop is the link on the channel page. `machine.py films <names> --youtube`
# writes it to <brand>/youtube/. "Link on our channel" keeps the big row inside the frame (720 px at size 76).
YOUTUBE_ASK = ("Want one?", "Link on our channel")
YOUTUBE_END_ASK = "Link on our channel page"
# The "link" copy (owner "do what you can. go", 2026-11-29): for Facebook, Threads and Pinterest, where the post itself
# carries the link (a caption link, a post link, the pin), so the film says to tap it. Instagram's "Comment MASK" is
# answered on Instagram only. `machine.py films <names> --link` writes it to <brand>/link/.
LINK_ASK = ("Want one?", "Tap the link")
LINK_END_ASK = "Tap the link to get yours"


def cut_plan(brand):
    f = HERE / brand / "ask_cut" / "plan.json"
    return {n: v for n, v in json.loads(f.read_text(encoding="utf-8")).items() if v.get("swapped_in")} if f.exists() else {}


def has_card(brand, film):
    if "card" in film:
        return bool(film["card"])
    return film["name"] not in cut_plan(brand) and (film.get("batch") or 0) <= CARD_UNTIL


def ask_of(brand, film):
    """The ask's rows for a film with no card, and whether it goes as one small low line (a white-band film, or a
    close-up where two rows would cover the mask's mouth: ask_low=True)."""
    cut = cut_plan(brand).get(film["name"], {})
    if film.get("copy"):
        return {"tiktok": TIKTOK_ASK, "youtube": YOUTUBE_ASK, "link": LINK_ASK}[film["copy"]], \
            bool(film.get("band") or film.get("ask_low") or "one line" in cut.get("layout", ""))
    rows = tuple(r.replace('"MASK"', f'"{film["word"]}"') for r in ASKS[film.get("ask") or cut.get("ask") or "A"]) \
        if film.get("word") else ASKS[film.get("ask") or cut.get("ask") or "A"]   # word: GIFT or REAL (owner "Yes", 2026-11-26)
    return rows, bool(film.get("band") or film.get("ask_low") or "one line" in cut.get("layout", ""))
MASK_END = ("It's a ski mask.", "One for you, two for your crew.")
GIFT_TAGS = "#skimask #giftsforhim #christmasgifts #skiing #snowboarding"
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
             parts=[P("grin-reveal", 8, 1.6, "yes, it is a ski mask"), P("grin-held", 4), P("lift-stare", 4),
                    P("grin-car", 2), *proof("buyer-grin")]),
        dict(name="send-this-stare", idea="the share line; opens on a stranger's stare (pair with send-this-mask)",
             line=f"Send this to your ski buddy {GRIN}", hit=(1, 7), caption="You know exactly who this is for.",
             parts=[P("lift-stare", 4), P("grin-reveal", 8, 1.6, "yes, it is a ski mask"), P("grin-held", 4),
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
             hit=(3, 5), caption="The gift nobody sees coming. For Christmas, order by December 5.",
             tags="#skimask #giftsforhim #christmasgifts #skiing #snowboarding",
             parts=[P("party", 5, 0.2, "he wore it to the party"), P("red-light", 4, 0.8, "he wore it on the ride home"),
                    P("lift-stare", 4, 0, "he wore it up the mountain"),
                    P("mask-off", 9, 0.2, f"got it off him. nothing changed {CRY}", 5), *proof("buyer-moustache")]),
        dict(name="spot", idea="a puzzle in the first frame: two identical faces", line=f"One of these is a ski mask {EYES}",
             hit=(1, 3), caption="One of these two is printed fabric.",
             parts=[P("beside-face", 5), P("mask-off", 6, 1.0), P("grin-reveal", 8, 1.6, "so is this one"),
                    *proof("buyer-moustache")]),
        dict(name="nothing-changed", idea="one gag in one shot, short enough to loop", line="Dad finally took the mask off",
             hit=(0, 5), caption="Same face. Now with a spare.", end_beats=4,
             parts=[P("mask-off", 9, 0.2, f"nothing changed {CRY}", 5), *proof("buyer-moustache")]),

        # Batch 2, "the local" (owner, 2026-11-15: "make the machine produce videos that are 100 times better").
        # Two rounds of readers put batch 1 at about 5 of 10 whatever the cut: it shows a mask, and a mask is not a
        # reason to send a film to a friend. These are not about the mask. Each is one joke every skier knows, told
        # on the grumpy face, 5 to 6 seconds, with the brand on the music's big hit. Three pairs share a shot and
        # differ in the joke, so the numbers can say which joke travels.
        dict(name="bar-down", batch=2, idea="a chairlift joke; her stare is the punchline (pair with dad-sleep-in)",
             line="When he drops the bar\nwithout saying a word", band=True, hit=1, end=LOCAL_END, end_beats=4,
             caption="Every chairlift has one.", parts=[P("lift-stare", 8)]),
        dict(name="dad-sleep-in", batch=2, idea="a dad joke on the same shot (pair with bar-down)",
             line="Dad when you ask\nto sleep in\non the ski trip", band=True, hit=1, end=LOCAL_END, end_beats=4,
             caption="First chair or no chair.", parts=[P("lift-stare", 8)]),
        dict(name="lodge-round", batch=2, idea="lodge prices; the tray of drinks is the joke",
             line="Dad after buying\none round at the lodge", band=True, hit=1, end=LOCAL_END, end_beats=4,
             caption="He will bring this up until April.", parts=[P("party", 8)]),
        dict(name="catfish", batch=2, idea="skier slang turned round: the face under the mask is the better one",
             line=f"Reverse goggle catfish {FISH}", band=True, hit=(0, 9), end=LOCAL_END, end_beats=4,
             caption="It is a ski mask. Look closer.", parts=[P("grin-reveal", 12)]),
        dict(name="lot-local", batch=2, idea="two faces, two moods: the powder day grin, then the local's stare",
             line="Me on a powder day", band=True, hit=2, end=LOCAL_END, end_beats=4,
             caption="Send it to the one who cuts the line.",
             parts=[P("grin-reveal", 3), P("grin-car", 2), P("lift-stare", 7, 0, line="The local I just cut\nin the lift line")]),

        # Batch 3, "the reviews": nothing AI-made. Every reader of batches 1 and 2 named the AI look, and the only
        # real pictures the store holds are buyers' own photos from the supplier's reviews (eyes covered, the faces
        # we ship). One photo alone reads as a slideshow (the owner turned photo Reels off for that on 2026-11-02),
        # so these cut on every beat and speed up, each photo landing with a push. The pair differs in the line.
        dict(name="reviews", batch=3, idea="all real: buyers' review photos, cut on the beat (pair with real-people)",
             line=f"The review photos\nfor this ski mask {CRY}", hit=5, end=LOCAL_END, end_beats=4,
             caption="Every one of these is a real buyer's own photo.",
             parts=[P("real-1", 3), P("real-2", 2), P("real-3", 2), P("real-4", 2), P("real-5", 2),
                    P("real-6", 1), P("real-7", 1), P("real-8", 1), P("real-1", 1, 0.4), P("real-9", 3, 0, "this is what arrives")]),
        dict(name="real-people", batch=3, idea="all real, the plain line (pair with reviews)",
             line="Real people bought this.\nThese are their photos.", hit=5, end=LOCAL_END, end_beats=4,
             caption="Every one of these is a real buyer's own photo.",
             parts=[P("real-1", 3), P("real-2", 2), P("real-3", 2), P("real-4", 2), P("real-5", 2),
                    P("real-6", 1), P("real-7", 1), P("real-8", 1), P("real-1", 1, 0.4), P("real-9", 3, 0, "this is what arrives")]),

        # Batch 4, from the four films above. The gift films speak to the giver ("so get him this"): told as "so I
        # got him this" they would read as a buyer's own account, which the charter does not allow over AI people. Readers of batches 2 and 3 scored them under batch 1 (send 3.7 and 4.5
        # against 4.9): the jokes sat on shots where nothing moves, and the photo films repeat one note. These use
        # footage that moves and has the two things every batch lacked: a story, and friends laughing with him.
        dict(name="gift-story", batch=4, idea="a whole story: the gift, the laugh, the trip, the crew (pair with gift-nobody)",
             line="He said 'don't get me\nanything for Christmas'", hit=(1, 3), tags=GIFT_TAGS,
             caption="So you got him this. For Christmas, order by December 5.",
             parts=[P("gift-puzzled", 2), P("gift-opens", 5, 0.1, "so get him this"),
                    P("gift-board", 4, 0.3, "he will wear it all trip"), P("gift-crew", 5, 0.6, "then the crew wants one")]),
        dict(name="gift-nobody", batch=4, idea="the same story under the mask page's own line (pair with gift-story)",
             line=f"The gift nobody\nsees coming {TREE}", hit=(1, 3), tags=GIFT_TAGS,
             caption="For Christmas, order by December 5.",
             parts=[P("gift-puzzled", 2), P("gift-opens", 5, 0.1, "so get him this"),
                    P("gift-board", 4, 0.3, "he will wear it all trip"), P("gift-crew", 5, 0.6, "then the crew wants one")]),
        dict(name="crew-laughs", batch=4, band=True, idea="the share line on the shots where his friends are laughing",
             line="Send this to the friend\nwho wears it all trip", hit=4, end=LOCAL_END, end_beats=4,
             caption="His friends were no help at all.",
             parts=[P("crew-selfie", 3), P("cabin-door", 3), P("crew-lodge", 3), P("crew-board", 3)]),
        dict(name="apres-cabin", batch=4, band=True, idea="the apres joke where it belongs: a cabin door, a room that gasps",
             line="When you forget to take\nyour ski mask off\nat apres", hit=1, end=LOCAL_END, end_beats=4,
             caption="It happens.", parts=[P("cabin-door", 3), P("crew-selfie", 3), P("crew-lodge", 3)]),
        dict(name="summer-ride", batch=4, band=True, idea="the off season joke on a shot that moves",
             line="Skiers from May\nto November", hit=1, end=LOCAL_END, end_beats=4,
             caption="Is it winter yet.", parts=[P("grin-ride", 8, 0.3, "just waiting.", 3)]),
        dict(name="reviews-turn", batch=4, idea="all real, now with the one real video: the back of the head",
             line=f"The review photos\nfor this ski mask {CRY}", hit=6, end=LOCAL_END, end_beats=4,
             caption="Every photo here is a real buyer's own.",
             parts=[P("real-1", 3), P("real-2", 2), P("real-3", 2), P("real-4", 2), P("real-6", 1), P("real-7", 1),
                    P("real-turn", 3, 0, "yes, even the back"), P("real-9", 3, 0, "this is what arrives")]),

        # Batch 5. Two readers of the store's most watched Reel gave it 5.5, 4.5 and 5.0 on average, the same as
        # every film here, and differed from each other by up to 2 points: reader scores cannot rank these films.
        # So batch 5 was built for what the readers named most often instead: the AI look, no skiing, a mask that
        # reads as a face. Real ski video opens two films (the chairlift clip), the mask is plainly a thing in a
        # hand in two (the unpacking), and it is plainly a mask on a face in two (the goggles lifted).
        # Their readers then said, two of two, that a chairlift with nobody on it is a slow first frame, so it runs
        # for two beats only; and one did not see the stare as the answer to 'last run', so the stare now speaks.
        dict(name="singles-real", batch=5, idea="all real: a real chairlift ride, then real buyers as the stranger you get",
             line="POV: you took\nthe singles line", hit=1, end=LOCAL_END, end_beats=4,
             caption="Every singles line has one. The faces are real buyers' own photos.",
             parts=[P("lift-ride", 2, 0.3), P("real-1", 3, 0, "and got paired with him"), P("real-3", 2, 0, "or with him"),
                    P("real-6", 2, 0, "or with him"), P("real-5", 2, 0, "or with him"),
                    P("real-9", 3, 0, "relax. it is a ski mask")]),
        dict(name="singles-wave", batch=5, band=True, idea="the same joke; the stranger waves, then lifts his goggles",
             line="POV: you took\nthe singles line", hit=1, end=LOCAL_END, end_beats=4,
             caption="Every singles line has one.",
             parts=[P("lift-ride", 2, 0.3), P("grin-wave", 4, 0, "and got paired with him"),
                    P("grin-goggles", 9, 0, f"relax. it is a ski mask {GRIN}", 3)]),
        dict(name="pov-wife", batch=5, band=True, idea="the unpacking, seen as the one who gets it (pair with husband)",
             line="POV: your wife got you\na new ski mask", hit=3, tags=GIFT_TAGS,
             caption="She knew exactly who it was for. For Christmas, order by December 5.",
             parts=[P("unbox-walk", 3, 0.2), P("unbox-bag", 2), P("unbox-pull", 2, 0, "3 faces in the pack"),
                    P("grin-wave", 4, 0, "so you wear it"), P("grin-car", 2, 0, "everywhere"), *proof("buyer-grin")]),
        dict(name="husband", batch=5, band=True, idea="the same shots as a warning to the one who gives it (pair with pov-wife)",
             line=f"Do not buy\nyour husband this {TREE}", hit=3, tags=GIFT_TAGS,
             caption="The gift nobody sees coming. For Christmas, order by December 5.",
             parts=[P("unbox-walk", 3, 0.2), P("unbox-bag", 2), P("unbox-pull", 2, 0, "3 faces in the pack"),
                    P("grin-wave", 4, 0, "he will not take it off"), P("grin-car", 2, 0, "all the way home"),
                    *proof("buyer-grin")]),
        dict(name="last-run", batch=5, band=True, idea="a skier's superstition, told by one long stare that closes in",
             line="When someone says\n'last run' out loud", hit=1, end=LOCAL_END, end_beats=4,
             caption="Never say it.", parts=[P("stache-stare", 9, 0.1, "who said that.", 4)]),
        dict(name="guess-age", batch=5, band=True, idea="a guessing game, answered when the goggles come up",
             line=f"Guess how old he is {EYES}", hit=(1, 3), end=LOCAL_END, end_beats=4,
             caption="Go on, guess. Then look at the eyes.",
             parts=[P("grin-laugh", 4), P("grin-goggles", 9, 0, f"it is a ski mask {GRIN}", 3)]),

        # Batch 6 (owner, 2026-11-15 evening: "make it produce 100 more times better videos ... Hold nothing back").
        # What changed is the footage: scenes the store made itself in Gemini from its own listing photos, so the
        # faces are exactly the ones that ship, in what looks like a friend's phone video, with the scene's own
        # sound. The films copy the shape of the most seen ads for this mask (docs/reel-machine.md, "The study of
        # 2026-11-15"): one joke line held from the first frame, a face in the first second, a reaction, the masks.
        # The local films are one character, Old Man Winter, the grumpy local: one stare, one line every skier knows.
        dict(name="sick-day", batch=6, idea="the local as your boss: a powder day joke to send to a workmate",
             line="POV: powder day.\nYou called in sick.", words=True, loop=True, pops=True, track="comical", hit=(0, 3),
             end=MASK_END, end_beats=4, caption="He is not mad. He is just not surprised.",
             parts=[P("local", 7, 1.9, "So did your boss.", 1, punch=3, push=0.05)]),
        dict(name="last-run-local", batch=6, idea="the same stare under the skier's superstition",
             line="When someone says\n'last run' out loud", words=True, loop=True, pops=True, track="kidding", hit=(0, 3),
             end=MASK_END, end_beats=4, caption="Never say it. He heard you.",
             parts=[P("local", 6, 1.9, "He heard that.", 1, punch=3, push=0.05)]),
        dict(name="singles-local", batch=6, idea="the singles line joke, on the seat you got",
             line="POV: you took\nthe singles line", words=True, loop=True, pops=True, track="sun", hit=(0, 3),
             end=MASK_END, end_beats=4, caption="The singles line always has one.",
             parts=[P("local", 6, 1.9, "And got paired with him.", 1, punch=3, push=0.05)]),
        dict(name="yesterday", batch=6, idea="the line every local says, on the face that would say it",
             line="Every chairlift\nhas this guy", words=True, loop=True, pops=True, hit=(0, 4),
             end=MASK_END, end_beats=4, caption="It was better yesterday. It is always better yesterday.",
             parts=[P("local", 8, 1.8, "'Should've been here yesterday.'", 1, punch=4, push=0.05)]),
        dict(name="stash", batch=6, idea="no music: only the lift's own sound, and his head shake is the answer",
             line="POV: you asked the local\nwhere the powder is", words=True, loop=True, pops=True, track=None, hit=0,
             end=MASK_END, end_beats=4, caption="He will take it to the grave.",
             parts=[P("local", 8, 1.8, "No.", 4, punch=4, push=0.05)]),

        # The second night (2026-11-16): more shots of the store's own (the lodge bar, the grin on the lift with
        # the mask coming off, the turn on the slope, the pack in two hands, a man at home, a summit selfie that
        # a laughing friend walks into, a fall in powder, the local in the lot at dawn), so the batch is not one
        # stare told six ways. The buddy (the grin) is the second character: he is the one things happen to.
        # The first cut of 13 of these was read cold. What the readers' words changed: a shot where the man sits
        # still now starts just before he moves and pushes in slowly; a film where the mask never comes off ends
        # on "It's a ski mask."; three second lines say more plainly what is going on; the reveals stop sooner
        # after the reveal; the pair film that opened on a ski run with no face in it is gone.
        dict(name="apres-sip", batch=6, idea="the apres joke as a sight gag: he tries to drink through the mask (pair with lodge-beer)",
             line="When you forget to take\nyour mask off at apres", words=True, loop=True, pops=True, track="comical", hit=(0, 5),
             end=LOCAL_END, end_beats=4, caption="It happens to the best of us.", sfx=[(10.5, "trombone", 0.5)],
             parts=[P("bar", 12, 2.4, "Every. Single. Time.", 5)]),
        dict(name="lodge-beer", batch=6, idea="the same gag under a lodge prices joke (pair with apres-sip)",
             line="He paid $14\nfor that beer", words=True, loop=True, pops=True, track="sun", hit=(0, 4),
             end=MASK_END, end_beats=4, caption="He is still working on it.", sfx=[(9, "trombone", 0.5)],
             parts=[P("bar", 10, 2.5, "He forgot about the mask.", 4)]),
        dict(name="local-seat", batch=6, idea="the local at the bar: only the stare, and how long the seat has been his",
             line="POV: you sat in\nthe local's seat", words=True, loop=True, pops=True, track="kidding", hit=(0, 1),
             end=MASK_END, end_beats=4, caption="Every lodge bar has one. Do not sit there.",
             parts=[P("bar", 6, 2.0, "His seat since 1974.", 1, punch=1, push=0.05)]),
        dict(name="caught-up", batch=6, idea="the turn on the slope, the shape the most seen ad opens on: he turns and it is the grin",
             line="POV: you finally caught up\nto your ski buddy", words=True, loop=True, pops=True, hit=(0, 3),
             end=MASK_END, end_beats=4, caption="You were gone a while.",
             parts=[P("tap", 6, 0.45, "He aged waiting for you.", 3, punch=3), P("grin", 5, 0.4)]),
        dict(name="senior", batch=6, idea="a lift ticket joke answered by the mask coming off (pair with guess-wrong)",
             line="POV: your buddy wants\nthe senior lift ticket", words=True, loop=True, pops=True, track="comical", hit=(0, 7),
             end=LOCAL_END, end_beats=4, caption="The ticket window was not fooled.",
             parts=[P("grin", 11, 4.6, "Almost had it.", 7, punch=7)]),
        dict(name="guess-wrong", batch=6, idea="the same reveal as a guessing game (pair with senior)",
             line=f"Guess how old\nmy ski buddy is {EYES}", words=True, loop=True, pops=True, track="kidding", hit=(0, 6),
             end=LOCAL_END, end_beats=4, caption="Go on, guess.",
             parts=[P("grin", 9, 4.8, "Not even close.", 6, punch=6)]),
        dict(name="forty-years", batch=6, idea="the mask going on in one shot: what the thing does, told as a how-to",
             line="How to look 40 years\nolder in 2 seconds", words=True, loop=True, pops=True, hit=(0, 6),
             end=LOCAL_END, end_beats=4, caption="Step one: pull it on. There is no step two.",
             parts=[P("grin-on", 10, 0.0, "Done.", 6, punch=6)]),
        dict(name="no-more", batch=6, band=True, idea="a couple's joke, in a living room instead of on snow (pair with gift-early)",
             line="Her: no more dumb\nski stuff this year", words=True, loop=True, pops=True, hit=(0, 2),
             end=MASK_END, end_beats=4, caption="Every house has one.", tags=GIFT_TAGS,
             parts=[P("home", 7, 5.6, "Him:", 0, punch=2)]),
        # Caption, 2026-11-21 (owner "Yes, write one"): a story told by Old Man Winter himself, the craft of the native
        # ads in Mark's swipe file (a lived feeling first, exact small details, the product late; evidence.md) without
        # their made-up buyer: the narrator is the brand's own open character, and nobody in it is said to have bought.
        dict(name="gift-early", batch=6, band=True, idea="the same shot as a Christmas gift found early (pair with no-more)",
             line="POV: he found his\nChristmas gift early", words=True, loop=True, pops=True, track="kidding", hit=(0, 2),
             end=MASK_END, end_beats=4, tags=GIFT_TAGS,
             caption=("\"Don't get me anything. I don't need anything.\"\n\n"
                      "I'm Old Man Winter. Every December I hear that sentence in a million kitchens.\n\n"
                      "Here's what I know about the man who says it.\n\n"
                      "He has worn the same ski jacket since 2009. He owns six pairs of gift socks, still in the plastic. "
                      "He reads the snow report before the news. He says \"one more run\" four times before lunch and "
                      "means it every time.\n\n"
                      "And he's telling the truth. He doesn't need anything.\n\n"
                      "But I've watched him on the hill. The kids are faster than him now. The crew that used to fill "
                      "two chairs fits on one. Somewhere along the way he stopped being the loud one on the lift and "
                      "became the one who holds everyone's gloves.\n\n"
                      "He doesn't need a thing. He needs a reason to be the loud one again.\n\n"
                      "So give him my face. A full face ski mask printed with a grumpy old man. Three faces in the pack "
                      "(the toothless grin, the big white moustache and one more), so the rest of his crew can't hide "
                      "either.\n\n"
                      "One warning, from someone who has seen it happen: if he finds it early, he will not take it off. "
                      "Hide it well.\n\n"
                      "For Christmas, order by December 2."),
             parts=[P("home", 6, 5.5, "He will not take it off.", 2, punch=2)]),
        dict(name="which-one", batch=6, idea="the pack in two hands, and a question to answer in the comments",
             line="3 faces in the pack.\nWhich one are you?", words=True, loop=True, pops=True, hit=(0, 3),
             end=LOCAL_END, end_beats=4, caption="Pick your face. Your crew gets the other two.",
             parts=[P("unpack", 7, 0.2, "Tell us in the comments.", 3)]),
        dict(name="crew-order", batch=6, idea="a story in two shots: the pack arrives, then the crew wears it and a friend cannot stop laughing",
             line="POV: you ordered ski masks\nfor the whole crew", words=True, loop=True, pops=True, hit=(1, 4),
             end=LOCAL_END, end_beats=4, caption="Nobody asked. Everybody wore one.",
             parts=[P("unpack", 6, 0.3), P("duo", 8, 1.6, "Worth it.", 4, punch=4)]),
        # Batch 10 (2026-11-19): `crew-order` again with ONE thing changed, a spectacle in front of it: the order
        # falls off a chairlift and slides to the skier's feet, gloves open the box, then the same two shots.
        # Owner, 2026-11-21 ("apply the rest of the fixes 2 4 5"): the line no longer says "ski masks" while the box is
        # still shut, which answered the question the opening asks (experts/00_bets/METHOD.md, bet 3); crew-order
        # keeps the old line.
        dict(name="crew-drop", batch=10, idea="crew-order with a spectacle opening: the order falls off a chairlift (pair with crew-order)",
             line="The crew's group order\njust landed", words=True, loop=True, pops=True, hit=(1, 6),
             end=LOCAL_END, end_beats=4, caption="Nobody asked. Everybody wore one.",
             # one unbroken shot until the crew: each part starts where the last one ended, to the frame
             parts=[P("box-fall", 8, 0.33), P("box-bridge", 8, 0.0), P("box-grab", 7, 0.6),
                    P("box-stretch", 5, 0.1), P("duo", 6, 1.6, "Worth it.", 3, punch=3)]),
        # Batch 12 (2026-11-19): the pull-back reveal, one shot, no line over it; the end card says what it is.
        dict(name="pull-back", batch=12, idea="a 402K reveal shape: the printed mouth fills the screen, the camera pulls back to the rider on a ridge",
             line="", loop=True, pops=True, hit=(0, 11), end=MASK_END, end_beats=4,
             caption="Look closer. Three faces in the pack.", parts=[P("ridge-pull", 12, 0.1)]),
        # Batch 13 (2026-11-20): GTA 6 launch week. The week's own format (2013 vs 2026) and its joke (we got old
        # waiting); the game is named only in the words, nothing of Rockstar's is shown.
        # Owner, 2026-11-20, after the first cut: the viewer must understand enough of each step to be forced to the
        # question meant ("YES. that sounds perfect" to this version): the chat says where, who, what he skips, why
        # and for how long; "Dave right now:" ties the shot to the chat; the crew keeps pinging and he does not move.
        dict(name="gta-skip", batch=13, idea="every ski crew has a Dave: he skips the first day of the season because GTA 6 is out",
             line="", quiet=True, quiet_size=84, track=None, loop=True, pops=True, hit=(1, 0),
             # the iPhone tri-tone on every message and ping (beats of 0.39 s: 0, 1.0, 1.8, 2.8, 4.4 and 5.3 s)
             sfx=[(0.0, "tritone", 0.3), (2.56, "tritone", 0.3), (4.61, "tritone", 0.3), (7.18, "tritone", 0.3),
                  (11.28, "tritone", 0.3), (13.58, "tritone", 0.3)],
             # the pings sit under the top line, one replacing the other: lower, they hid his hands or fell under Instagram's buttons (2026-11-20)
             cards=[("Mike", "DAVE", 4.4, 5.3, 310), ("Jake", "bro it's a powder day", 5.3, 7.0, 310)],
             end=("It's a ski mask.", "Tag your Dave."), end_beats=4, end_sound="skip-couch",
             caption="Every ski crew has a Dave. Tag yours.",
             tags="#gta6 #gtavi #skiing #snowboarding #skimask",
             parts=[P("skip-chat", 10, 0.0, push=0.10), P("skip-couch", 8, 0.0, line="Dave right now:")]),
        dict(name="gta-waiter", batch=13, idea="every ski crew has one: the one who waited 13 years for GTA 6 and will "
             "not wait one more lift ride", line="Every ski crew has one", quiet=True, cards=[("now", "It's out.", -0.2, 3.5, 1140)],
             track=None, sfx=[(0.0, "tritone", 0.35), (9.56, "whoosh", 0.35)], end_sound="waiter-phone", loop=True, pops=True, hit=(1, 0),
             # no "tag" ask on the card or in the caption (owner, 2026-11-21; brand/reels/old-man-winter/HOOKS.md)
             end=("It's a ski mask.", "Every crew has one."), end_beats=4,
             caption="13 years of waiting. Not one more lift ride.",
             tags="#gta6 #gtavi #skiing #snowboarding #skimask",
             parts=[P("waiter-phone", 4, 0.0), P("waiter-stare", 5, 0.0), P("waiter-vanish", 3, 0.0),
                    P("waiter-vanish", 6, 1.17, line="Every ski crew has one\nthe one who waited\n13 years for GTA 6")]),
        dict(name="gta-13", batch=13, idea="GTA 6 launch week: 2013 the young crew on the lift, 2026 the same crew aged waiting",
             line="2013:\nGTA 6 coming soon", loop=True, pops=True, hit=(1, 0), end=MASK_END, end_beats=4,
             caption="13 years on the same chairlift.",
             tags="#gta6 #gtavi #skimask #skiing #snowboarding",
             parts=[P("lift-2013", 4, 0.0), P("lift-2026", 12, 0.0, line="2026:\nGTA 6 finally came out")]),
        dict(name="act-normal", batch=6, idea="the summit selfie: two friends dead serious, a third who cannot hold it in",
             line="POV: your friends promised\nto act normal this trip", words=True, loop=True, pops=True, track="kidding", hit=(0, 4),
             end=MASK_END, end_beats=4, caption="They lasted until the first photo.",
             parts=[P("duo", 7, 1.2, "They lied.", 1, punch=4)]),
        # Batch 15 (2026-11-21, owner "Photos only for now"): where the proof goes (experts/brands/old-man-winter/proof.md).
        # proof: a separate beat of a real buyer's photo before the usual card; real: the card's studio photo swapped
        # for that buyer's photo, so the joke ends on the real thing with no extra step. Shown to the owner, not queued.
        dict(name="act-normal-proof", batch=15, idea="act-normal, then a real buyer's photo as its own beat, then the card",
             line="POV: your friends promised\nto act normal this trip", words=True, loop=True, pops=True, track="kidding", hit=(0, 4),
             end=MASK_END, end_beats=4, caption="They lasted until the first photo.",
             parts=[P("duo", 7, 1.2, "They lied.", 1, punch=4), P("buyer-moustache", 2, 0.0, line="It's a real ski mask.")]),
        dict(name="act-normal-real", batch=15, idea="act-normal ending on a real buyer's photo in place of the studio photo",
             line="POV: your friends promised\nto act normal this trip", words=True, loop=True, pops=True, track="kidding", hit=(0, 4),
             end=("It's a real ski mask.", "One for you, two for your crew."), end_photo="buyer-moustache", end_beats=4,
             caption="They lasted until the first photo.", parts=[P("duo", 7, 1.2, "They lied.", 1, punch=4)]),
        # Batch 16 (2026-11-21, owner "Yes, make it" to experts/brands/old-man-winter/briefs/2026-11-21-brings-this.md):
        # the 3.6M TikTok's shape (about ten cuts, the mask in hands first, proof in the middle, the crew last), moved to
        # promise A, cut only from scenes never posted. The one real beat is a seller's own video of the real mask.
        dict(name="brings-this", batch=16, idea="a montage: the friend who brings this, the room, the real mask, the whole crew by day 3",
             line="Every ski trip has the one\nwho brings this", words=True, loop=True, pops=True, whoosh=True, track="spring",
             hit=(8, 0), end=MASK_END, end_beats=4, caption="By day 3 it was the whole crew.",
             parts=[P("grin-held", 3, 0.42), P("gift-opens", 5, 0.4), P("party", 4, 1.0), P("grin-car", 2, 0.1),
                    P("beside-face", 4, 1.0), P("real-turn", 3, 0.2, "the real one", 0),
                    P("waiter-stare", 3, 0.5), P("fall", 3, 0.5), P("gift-crew", 5, 0.5, "by day 3, the whole crew", 1, punch=3)]),
        # Batch 17 (2026-11-21, owner "Yes, start with 1", then "Yes, go ahead"): one world from one pair of pictures.
        dict(name="no-gag-gifts", batch=17, idea="Christmas morning: a face stares up out of a gift box, then the whole family on the sofa is already in the masks",
             line="We said no gag gifts\nthis year", loop=True, pops=True, track="kidding", hit=(1, 3),
             end=MASK_END, end_beats=4, caption="The rule lasted until the first box. For Christmas, order by December 5.",
             tags=GIFT_TAGS, parts=[P("xmas-box", 2, 0.0), P("xmas-sofa", 5, 0.0)]),
        dict(name="send-buddy", batch=6, idea="the most seen ad's own line over four of the store's shots, cut on the beat",
             line=f"Send this to your ski buddy {EYES}", words=True, loop=True, pops=True, whoosh=True, hit=2,
             end=MASK_END, end_beats=4, caption="You know exactly who this is for.",
             parts=[P("tap", 5, 0.6), P("local", 3, 0.6), P("bar", 4, 4.4), P("duo", 6, 2.4)]),
        dict(name="watch-this", batch=6, idea="famous last words: a real ski run, then a thumb up out of the snow",
             line="He said 'watch this'", words=True, loop=True, pops=True, hit=1,
             end=MASK_END, end_beats=4, caption="He is fine. He would like you to know he meant to do that.",
             parts=[P("ski-run", 3, 0.6), P("fall", 5, 0.0, "We watched.", 0, punch=0)]),
        dict(name="shortcut", batch=6, idea="a story told by one cut: a real ski run through the trees, then where it ended",
             line="My buddy: 'follow me,\nI know a shortcut'", words=True, loop=True, pops=True, hit=1,
             end=MASK_END, end_beats=4, caption="He knows a lot of shortcuts.",
             parts=[P("ski-run", 4, 0.2), P("fall-up", 5, 0.0, "The shortcut:", 0, punch=0)]),
        dict(name="first-chair", batch=6, idea="the local in the empty lot at dawn: he looks at his wrist, and the line says since when (pair with dad-502)",
             line="POV: you got to the lot\nat 7 for first chair", words=True, loop=True, pops=True, track="kidding", hit=(0, 8),
             end=MASK_END, end_beats=4, caption="First chair or no chair.",
             parts=[P("lot", 10, 3.2, "He has been here since 5.", 1, punch=8, push=0.05)]),
        dict(name="dad-502", batch=6, idea="the same shot as a dad joke: the look at the wrist, the head shake (pair with first-chair)",
             line="Dad said 'we leave at 5.'\nYou, at 5:02:", words=True, loop=True, pops=True, track="sun", hit=(0, 8),
             end=MASK_END, end_beats=4, caption="He will bring this up all day.",
             parts=[P("lot", 10, 3.2, "Two whole minutes.", 8, punch=8, push=0.05)]),

        # Batch 7 (2026-11-16, the owner: "They are pretty short"): the same footage cut long, 11 to 14 seconds,
        # the shape of the big Reels read that day (docs/instagram-brand-research-2026-11.md, section 3): one
        # joke in three or four places, a new shot about every 3 seconds. Each ends on the real masks as the last
        # shot of the joke (end_shot), not on the card. Whether long beats short is not known: they go out turn
        # and turn about with the short films, and the views decide.
        dict(name="whole-crew", batch=7, idea="one joke in four places: everybody on the trip is wearing one",
             line="POV: the whole crew\nbought the ski masks", words=True, loop=True, pops=True, whoosh=True, hit=(3, 4),
             end_shot="Nobody takes them off.", end_beats=3, caption="It started as a joke. Now it is the uniform.",
             parts=[P("tap", 6, 0.45), P("local", 7, 1.9, push=0.05), P("bar", 9, 2.4),
                    P("duo", 8, 1.2, "Nobody takes them off.", 4, punch=4)]),
        dict(name="trip-days", batch=7, idea="a ski trip counted in days: he puts it on once and it stays on",
             line="Day 1 of the ski trip", words=True, loop=True, pops=True, track="kidding", hit=(3, 3),
             end_shot="Still no faces.", end_beats=3, caption="Four days in. Nobody has seen a face.",
             parts=[P("grin-on", 8, 0.0), P("local", 5, 1.9, line="Day 2", push=0.05), P("bar", 7, 2.4, line="Day 3"),
                    P("lot", 6, 3.2, "Still haven't seen a face.", 3, line="Day 4", punch=3, push=0.05)]),
        dict(name="three-faces", batch=7, idea="the pack in two hands, then each face out on the hill, then the crew",
             # Owner, 2026-11-21: the old line ("3 faces in the pack. One ski trip.") only said what the picture
             # shows; this one opens a question the trip answers (bet 3)
             line="Bought these as a joke.\nThen the ski trip started.", words=True, loop=True, pops=True, whoosh=True, hit=(3, 5),
             end_shot="Worth it.", end_beats=3, caption="Three faces in the pack. Pick yours first.",
             parts=[P("unpack", 8, 0.2), P("local", 7, 1.9, push=0.05), P("grin", 7, 0.4),
                    P("duo", 9, 1.2, "Worth it.", 5, punch=5)]),
        dict(name="local-day", batch=7, idea="a whole day with the grumpy local, told by the clock",
             line="5 AM: first in the lot", words=True, loop=True, pops=True, track="sun", hit=(2, 5),
             end_shot="It's a ski mask.", end_beats=3, caption="A full day with the local.",
             parts=[P("lot", 5, 3.3, push=0.05), P("local", 6, 1.9, line="9 AM: judging your turns", push=0.05),
                    P("bar", 9, 2.4, line="4 PM: forgot the mask\nat apres")],
             sfx=[(18, "trombone", 0.5)]),
        dict(name="started-going", batch=7, idea="how it started, how it is going: the mask goes on, then the trees, then the powder",
             line="My buddy got a new ski mask.\nHow it started:", words=True, loop=True, pops=True, hit=(2, 0),
             end_shot="It's a ski mask.", end_beats=3, caption="He says the mask was not the problem.",
             parts=[P("grin-on", 10, 0.0), P("ski-run", 5, 0.4, line="How it's going:"),
                    P("fall", 5, 0.0, line="How it's going:", punch=0), P("fall-up", 5, 0.0, line="How it's going:")]),
        dict(name="every-trip", batch=7, idea="a list every skier can finish: the four people on every trip",
             line="Every ski trip has the\n'should've been here\nyesterday' guy", words=True, loop=True, pops=True, track="comical", hit=(3, 4),
             end_shot="It's a ski mask.", end_beats=3, caption="Send it to the one from your trip.",
             parts=[P("local", 7, 1.9, push=0.05), P("lot", 6, 3.3, line="the 'here since 5' guy", push=0.05),
                    P("bar", 8, 2.4, line="the apres guy"),
                    P("duo", 8, 1.2, line="and the friends who\ncan't keep it together", punch=4)]),

        # Batch 8 (2026-11-17, the owner: "Both" to two scripts written from docs/reel-craft-study-2026-11-17.md):
        # the shape of the hits read that day. One line that says what it is, held throughout; the product in two
        # hands first; then other people reacting to it. This one is cut from scenes already made.
        dict(name="found-it", batch=8, idea="through the finder's eyes: the mask in two hands, then worn on the lift, then the room and a friend react",
             line="POV: you found the\nfunniest ski mask ever", words=True, loop=True, pops=True, whoosh=True, hit=(3, 4),
             end_shot="One for you, two for your crew.", end_beats=3, caption="Found it. Three faces in the pack.",
             parts=[P("unpack", 6, 0.2), P("grin", 8, 0.4), P("bar", 6, 0.0, push=0.05),
                    P("duo", 9, 1.2, punch=4)]),
        # The reaction first, the cause held back (the shape of the 5.9 million view cat costume Reel): a man
        # laughing at something we do not see, then what it was, then more people who cannot keep a straight face.
        dict(name="whats-funny", batch=8, idea="reaction first: a man in a ski shop doubled over laughing, then what he saw, then the crew",
             line="The perfect gift for your\nski buddy doesn't exis...", words=True, loop=True, pops=True, whoosh=True, hit=(1, 0),
             end_shot="One for you, two for your crew.", end_beats=3, caption="He has not stopped laughing. Three faces in the pack.",
             parts=[P("shop-laugh", 8, 0.0), P("tap", 6, 0.45), P("local", 6, 1.9, push=0.05),
                    P("duo", 9, 1.2, punch=4)]),
        # Batch 18 (2026-11-21, owner: "try a few ideas. queue the best ones. double down on the one's that did
        # best"): peek-a (1,163 views, skip 30.5%; the rest 144 to 439) with ONE thing changed, who laughs and where.
        # Everything else is peek-a's: about 6 s, the laugh 7 beats, the mask 5, the real masks as the last shot.
        # Brief: experts/brands/old-man-winter/briefs/2026-11-21-double-down.md.
        dict(name="wife-laugh", batch=18, band=True, idea="peek-a at home at Christmas: his wife cracks up in the kitchen, then him in the mask by the tree",
             line="POV: you showed your wife\nthe ski mask", words=True, loop=True, pops=True, whoosh=True, hit=(1, 0),
             end_shot="One for you, two for your crew.", end_beats=3, tags=GIFT_TAGS,
             caption="She is still laughing. For Christmas, order by December 5.",
             parts=[P("wife-laugh", 7, 0.0), P("home", 5, 6.0)]),
        dict(name="door-laugh", batch=18, idea="peek-a at dawn: the buddy on his front step cracks up, then the moustache on the tailgate of the ride",
             line="POV: you picked up your\nbuddy in the ski mask", words=True, loop=True, pops=True, whoosh=True, hit=(1, 0),
             end_shot="One for you, two for your crew.", end_beats=3, caption="He has not stopped laughing since the driveway.",
             parts=[P("door-laugh", 7, 0.0), P("lot", 5, 0.5, push=0.05)]),
        dict(name="lift-laugh", batch=18, idea="peek-a at the lift: the operator cracks up, then the moustache stares from the chair",
             line="POV: the lift guy saw\nyour ski mask", words=True, loop=True, pops=True, whoosh=True, hit=(1, 0),
             end_shot="One for you, two for your crew.", end_beats=3, caption="The lift line has never moved this slow.",
             # local from 1.2 s, not 1.9: from 3.3 s he turns his head and the mask's side warps (read frame by
             # frame after the owner caught pull-stache's dissolve, 2026-11-21); the part now ends at 3.15 s
             parts=[P("lift-laugh", 7, 0.0), P("local", 5, 1.2, push=0.05)]),
        # pull-back (the second most seen) with ONE thing changed, the face: the moustache instead of the grin.
        # loop=False (owner, 2026-11-21: "pull-stache has a wierd cut in it"): with loop=True the card sat over the
        # film's FIRST frame, blurred, so after the camera had pulled all the way back the picture snapped in again to
        # the moustache close-up behind the masks. Now the card sits over the last frame, the rider on the ridge.
        dict(name="pull-stache", batch=18, idea="pull-back again with the moustache face: the printed moustache fills the screen, the camera pulls back to the rider",
             line="", loop=False, pops=True, hit=(0, 5), end=MASK_END, end_beats=5,
             caption="Look closer. The moustache is one of three faces in the pack.", parts=[P("stache-pull", 6, 0.0)]),
        # Batch 19 (2026-11-21): crew-drop again with ONE thing changed in the opening, what drops the boxes, and the
        # box landing already open (owner: "he just has to reveal it"). One unbroken shot to the crew: each clip
        # starts on the frame the one before ends on. crew-drop's line, so only the picture differs.
        dict(name="heli-drop", batch=19, idea="crew-drop again: a helicopter drops the crew's order on the run and the box lands open",
             line="The crew's group order\njust landed", words=True, loop=True, pops=True, hit=(1, 0),
             end=LOCAL_END, end_beats=4, caption="The group order came in loud this year.",
             # true speed (`smooth`, as crew-drop), each join on the frames measured to match (no larger a step than
             # the clip's own): heli-fall to its last frame, open-lift 6 to 116 (most of its still start left out),
             # box-stretch-raw from 4; half beats where a join needs them, the cut to the crew on a beat. Each
             # clip's own sound at its own size (owner, 2026-11-21: "fit exactly what's going on"): the rotor and
             # the box's thud 8 dB down, the gloves' rustle as it is.
             parts=[P("heli-fall", 6, 7 / 30, gain=-8), P("open-lift", 9.5, 6 / 30, gain=0),
                    P("box-stretch-raw", 4.5, 4 / 30, gain=0),
                    P("duo", 6, 1.6, "Worth it.", 3, punch=3)]),
        dict(name="drone-drop", batch=19, idea="crew-drop again: delivery drones fly the crew's order down the run and the box lands open",
             line="The crew's group order\njust landed", words=True, loop=True, pops=True, hit=(0, 7),
             end=LOCAL_END, end_beats=4, caption="I said no gifts this year. The drones did not listen.",
             # true speed, as heli-drop (the stretches played 3 times quicker read as fast motion, owner): drone-fall
             # 9 to 102, drone-lift (drone-lift-02, which starts on that frame) 0 to 116, box-stretch-raw from 0,
             # each join measured. The drones' buzz and the box's thud 6 dB down, the gloves as they are.
             parts=[P("drone-fall", 8, 9 / 30, gain=-6), P("drone-lift", 10, 0.0, gain=0),
                    P("box-stretch-raw", 5, 0.0, gain=0),
                    P("duo", 6, 1.6, "Worth it.", 3, punch=3)]),
        # Batch 20 (2026-11-21, owner: "Yes plan, start making"): the verdict films of
        # experts/brands/old-man-winter/briefs/2026-11-21-verdict-tree.md, each heli-drop with ONE thing changed, made
        # before the first read and queued only when a read calls for one.
        # F1: the length. The drop, the faces, the gloves reaching in, then the crew: about 7 s.
        dict(name="heli-short", batch=20, idea="heli-drop cut to about 7 s: drop, faces, the crew",
             line="The crew's group order\njust landed", words=True, loop=True, pops=True, hit=(1, 0),
             end=LOCAL_END, end_beats=4, caption="The group order, express.",
             parts=[P("heli-fall", 6, 7 / 30, gain=-8), P("open-lift", 3, 6 / 30, gain=0),
                    P("duo", 6, 1.6, "Worth it.", 3, punch=3)]),
        # F2: the line names a friend type (the GTA films' crew joke, our most sent), the rest as heli-drop.
        dict(name="heli-friend", batch=20, idea="heli-drop with a line about the friend who orders for everyone",
             line="When one guy in the group chat\nsays he'll order for everyone", words=True, loop=True, pops=True,
             hit=(1, 0), end=LOCAL_END, end_beats=4, caption="He said he would handle the group order.",
             parts=[P("heli-fall", 6, 7 / 30, gain=-8), P("open-lift", 9.5, 6 / 30, gain=0),
                    P("box-stretch-raw", 4.5, 4 / 30, gain=0), P("duo", 6, 1.6, "Worth it.", 3, punch=3)]),
        # F3: the end card says what it costs and when to order, from the live mask page on 2026-11-21: the 3 pack
        # $31.99 in its sale (20% off, "Ends Monday, November 30"), order by December 2 for Christmas. Posts only
        # before the sale ends (the page goes back to $39.99 on 2026-12-01 10:00 UTC): re-read the page first.
        dict(name="heli-price", batch=20, idea="heli-drop with the price and the Christmas date on the end card",
             line="The crew's group order\njust landed", words=True, loop=True, pops=True, hit=(1, 0),
             end=("3 faces. $31.99", "20% off until Nov 30."), end_beats=5,
             caption="Three faces in the pack, 20% off until November 30. For Christmas, order by December 2.",
             parts=[P("heli-fall", 6, 7 / 30, gain=-8), P("open-lift", 9.5, 6 / 30, gain=0),
                    P("box-stretch-raw", 4.5, 4 / 30, gain=0), P("duo", 6, 1.6, "Worth it.", 3, punch=3)]),
        # F8: the faces sooner. Starts as the boxes fall from the net (heli-fall from 0.8 s), the faces at about 1.6 s.
        dict(name="heli-soon", batch=20, idea="heli-drop starting as the boxes fall, so the faces show sooner",
             line="The crew's group order\njust landed", words=True, loop=True, pops=True, hit=(1, 0),
             end=LOCAL_END, end_beats=4, caption="Straight to the good part.",
             parts=[P("heli-fall", 4.5, 24 / 30, gain=-8), P("open-lift", 9.5, 6 / 30, gain=0),
                    P("box-stretch-raw", 5, 4 / 30, gain=0), P("duo", 6, 1.6, "Worth it.", 3, punch=3)]),
        # F9: the end card's studio photo swapped for a real buyer's own photo (eyes covered, HOOKS.md), the doubt
        # "without ai no buy" (proof.md); the owner lifted "endings stay" the same evening.
        dict(name="heli-real", batch=20, idea="heli-drop ending on a real buyer's own photo of the mask",
             line="The crew's group order\njust landed", words=True, loop=True, pops=True, hit=(1, 0),
             end=("A real buyer. The real mask.", "One for you, two for your crew."), end_photo="buyer-moustache",
             end_beats=4, caption="The real one, on a real buyer. Three faces in the pack.",
             parts=[P("heli-fall", 6, 7 / 30, gain=-8), P("open-lift", 9.5, 6 / 30, gain=0),
                    P("box-stretch-raw", 4.5, 4 / 30, gain=0), P("duo", 6, 1.6, "Worth it.", 3, punch=3)]),
        # Batch 21 (2026-11-22; owner "make all of them. go"; brief 2026-11-22-versions-of-winners.md). Each film is a
        # version of a shape that already won, written as a chain of questions first.
        # A: peek-a's shape (the reaction first, the cause hidden) with a buildup: one freezes, three lose it, the
        # face comes out of the box, then the pack on the lift.
        dict(name="group-chat", batch=21, idea="the parcel: one friend freezes over it, the crew loses it, an old face comes out, the three on the lift",
             line="The group chat said\nmatching gear this year", words=True, loop=True, pops=True, hit=(2, 3),
             end_shot="One for you, two for your crew.", end_beats=3, caption="Motion passed. Nobody voted against.",
             parts=[P("parcel-freeze", 4.5, 0.0), P("parcel-crew", 6, 0.0), P("parcel-lift", 5, 0.4),
                    P("chair-trio", 4, 1.6, push=0.04)]),
        # B: the 4.8M TikTok's shape (a crew of old faces at work, the young face last), moved to the lift crew.
        dict(name="lift-crew", batch=21, idea="the lift crew is eighty today; the front one pinches his cheek and the face stretches like cloth",
             line="Who's running the lift\ntoday?", words=True, loop=False, pops=True, hit=(0, 5),
             end=MASK_END, end_beats=4, caption="Lift's running. Staff's fine. Probably.",
             parts=[P("crew-pinch", 12, 0.0, gain=0)]),
        # C: the 3.6M TikTok's and the rival's shape (the mask in hands first, the crew last), one overcast day.
        dict(name="ski-trip", batch=21, idea="from the chair: the mask in gloves, stretched wide, then the three in it look back and ski off",
             line="We need to do this\non the ski trip", words=True, loop=True, pops=True, hit=(1, 0),
             end_shot="One for you, two for your crew.", end_beats=3, caption="Group chat, this is the plan.",
             parts=[P("chair-stretch", 7, 0.0), P("ski-away", 7.5, 0.0)]),
        # D: the one new idea. Two riders on the chair spot something below (the cause hidden), then him.
        dict(name="this-guy", batch=21, idea="two riders on the chair stare at something below; a skier rips the bumps, stops under the lift and looks up: the old face",
             line="Every mountain has\nthis guy", words=True, loop=True, pops=True, hit=(1, 3),
             end=LOCAL_END, end_beats=4, caption="He was here before the lift was.",
             parts=[P("chair-point", 7, 0.0), P("mogul-run", 5.5, 0.0, push=0.04)]),
    ],
}


# Batch 9 (2026-11-17, the owner: "Post alternating films with different durations, few different concepts of
# each, and repeat them with many variations"). Three lengths, two ideas at each length, and each idea cut three
# times with ONE thing changed, the held line, so the views can say which line carried it (the big stores post
# one film again and again: docs/reel-craft-study-2026-11-17.md). No scene played backwards where the motion is
# the point and nobody drinks through a mask (the owner's two notes of that evening). `whats-funny` (batch 8) is
# the first version of the long idea "funny"; its other two versions are here.
def _nine(name, idea, line, caption, parts, hit):
    return dict(name=name, batch=9, idea=idea, line=line, words=True, loop=True, pops=True, whoosh=len(parts) > 1,
                hit=hit, end_shot="One for you, two for your crew.", end_beats=3, caption=caption, parts=parts)


_IDEAS = {
    # short, about 5.5 s: one shot, the waitress looks and cracks up
    "wait": ("short: he sits dead still at the bar; the waitress looks at him and cracks up",
             ("She did her best.", "She was not ready for this.", "She lasted about a second."), lambda: [P("bar-waitress", 11, 1.2, punch=6)], (0, 6),
             ["POV: you wore the ski mask\nto apres", "Don't show this to\nyour ski buddy", "She really tried\nnot to laugh"]),
    # short, about 6 s: the laugh first, then what he saw
    "peek": ("short: a man in a ski shop doubled over laughing, then the hood turns and it is the mask",
             ("He is still laughing.", "He came in for goggles.", "The ski shop has not recovered."), lambda: [P("shop-laugh", 7, 0.0), P("tap", 5, 0.45)], (1, 0),
             ["POV: your buddy tried on\nthe ski mask", "The perfect gift for a\nskier doesn't exis...", "Don't let a skier\nsee this"]),
    # medium, about 8 s: the whole double take at the bar in one shot
    "apres": ("medium: the whole double take in one shot; she walks in, looks twice, loses it",
              ("He ordered. She lost it.", "Table for one grump.", "Two seconds. That is all she had."), lambda: [P("bar-waitress", 17, 0.2, punch=9)], (0, 9),
              ["POV: he kept the ski mask\non at apres", "Don't let your ski crew\nsee this", "She lasted two seconds"]),
    # medium, about 8.5 s: the laugh, the reveal, then the stare
    "buddy": ("medium: the laugh in the ski shop, the hood turns, then the grumpy one stares from the next seat",
              ("He found it first.", "He saw it first. He called dibs.", "Never send your buddy shopping alone."), lambda: [P("shop-laugh", 8, 0.0), P("tap", 6, 0.45), P("local", 5, 1.9, push=0.05)], (1, 0),
              ["What your buddy saw\nin the ski shop", "Don't show this to\nyour ski crew", "POV: your buddy found the\nfunniest ski mask ever"]),
    # long, about 12.5 s: the liked film (whats-funny) with two more lines
    "funny": ("long: reaction first; the laugh in the ski shop, what he saw, the stare, a friend who cannot keep it together",
              ("He has not stopped laughing. Three faces in the pack.", "He still has not stopped laughing.", "Sent him to the ski shop alone. Big mistake."),
              lambda: [P("shop-laugh", 8, 0.0), P("tap", 6, 0.45), P("local", 6, 1.9, push=0.05), P("duo", 9, 1.2, punch=4)], (1, 0),
              [None, "Don't let your ski buddy\nsee this", "POV: you sent your buddy\nto the ski shop alone"]),
    # long, about 12.5 s: the mask, then two people in two places who crack up
    "face": ("long: the hood turns, the waitress loses it at the bar, a friend loses it on the summit",
             ("A full day of this.", "Nobody kept a straight face all day.", "Every lift. Every lodge. All day."),
             lambda: [P("tap", 6, 0.45), P("bar-waitress", 14, 1.0, punch=7), P("duo", 9, 1.2, punch=4)], (1, 7),
             ["POV: you wore the ski mask\nall day", "Nobody could keep\na straight face", "The perfect gift for your\nski crew doesn't exis..."]),
    # long, about 13 s: the store's first film (owner "It's perfect", 2026-11-12; the cheapest click of the three mask
    # ads and the Wavebreak8 account's most watched Reel), cut shorter from its own five shots: he never reacts,
    # three sets of people do, then the mask comes off and he smiles. The full 20 s film goes out as `first-film`,
    # the approved file itself (brand_post.PREBUILT), not a recipe.
    "first": ("long: the first film cut to 13 s; three double takes, the mask comes off, the smile",
              ("Count the double takes.", "He never says a word.", "Count the double takes, again."),
              lambda: [P("lift-stare", 5, 0), P("red-light", 5, 0.8), P("party-laugh", 7, 0.2), P("mask-off", 7, 0.2, punch=5),
                       P("smile", 6, 0.0)], (4, 3),
              ["Wear it.\nCount the double takes.", "POV: you wore the ski mask\neverywhere", None]),
}
NINE = [f"{k}-{'abc'[i]}" for i in range(3) for k in _IDEAS if _IDEAS[k][4][i]]     # in posting order, by version
for _k, (_idea, _cap, _parts, _hit, _lines) in _IDEAS.items():
    # each version its own caption (2026-11-21: three versions sharing one caption meant the second could never post,
    # the poster refusing a caption already live)
    FILMS["old-man-winter"] += [_nine(f"{_k}-{'abc'[_i]}", f"{_idea} (version {'abc'[_i]}: the line)", _l, _cap[_i], _parts(), _hit)
                                for _i, _l in enumerate(_lines) if _l]
# Batch 14 (2026-11-20, owner "Yes both" to two hooks from markbuildsbrands' carousel, docs/instagram-saves.md
# p/Df8YYzoEeiu): the "wait" idea again (wait-a, the most seen Reel so far), one thing changed each time.
# wait-if: a Gary Halbert if-then qualifier names who it is for (compare with wait-a and wait-b). No measured
# reference was found for this shape; it is tested because it costs one line.
# wait-bleep: wait-c's line with a curse in it, bleeped in the first second (compare with wait-c). Reference: Dollar
# Shave Club, "Our Blades Are F***ing Great" (YouTube, March 2012), about 28 million views by 2023, bleeped word.
_w = _IDEAS["wait"]
FILMS["old-man-winter"] += [
    {**_nine("wait-if", f"{_w[0]} (batch 14: the if-then qualifier)", "Skiers: if you go to\napres, don't wear this",
             _w[1], _w[2](), _w[3]), "batch": 14},
    {**_nine("wait-bleep", f"{_w[0]} (batch 14: a bleeped curse, pair with wait-c)", "She tried so f***ing hard\nnot to laugh",
             _w[1], _w[2](), _w[3]), "batch": 14, "sfx": [(0.6, "bleep", 0.35)]},
]
# Batch 22 (2026-11-22; owner "All three"; brief experts/brands/old-man-winter/briefs/2026-11-22-research-shapes.md,
# idea 2; research/findings/2026-11-22-q-0001.md): the skull cap trend's line ("How dudes act 0.01 seconds after
# putting on a skull cap", 229M views over 531 videos by Virlo) moved to dads. No clip sound and no smooth (memory of
# 2026-11-21: chained AI clips read "too smooth, weird sounds").
# dad-instant-01: Gemini's video tool, first frame `stills/dad-instant-02.jpg` (drawn from the grin listing photo, the
# eye opening fixed to an open hole). 0 s he holds the mask up; 0.5 to 1.25 s pulls it on, the fabric stretching;
# 2.4 to 3.5 s puts his glasses on; the printed mouth holds. From 4 s the side view gives the print a real open mouth
# and shows his hair down the side of the hood: those seconds are in no scene.
# dad-instant-02: Flow (Omni 1.2 Flash, 24 credits, 8 s), first frame `stills/dad-instant-04.jpg` (the rim fixed to
# run all round, after the real buyers' photos). He taps the thermostat 1.25 to 2.75 s, turns to us 4.75 to 5.5 s and
# holds the look; the rim holds and the printed mouth stays still (read 4 a second, close up).
SCENES["old-man-winter"].update({
    # dad-instant-03 (the remake, 2026-11-22 evening, after the owner on dad-instant-01: "That is not how you put a
    # mask"): Gemini's video tool, 10 s, first frame `stills/dad-instant-06.jpg` (from behind, the neck opening over the
    # top of his head, the face on the far side). He pulls it straight down 0 to 1.75 s and tugs the neck 2 to 2.4 s.
    # From 2.75 s, turned round, the mask has become his own bald face, no print, no eye opening: in no scene.
    "dad-on": dict(src=GEM / "dad-instant-03.mp4", a=0.0, b=2.4, sharpen=0.5, made=AI_GEM,
                   shows="a dad seen from behind in his kitchen pulls the grin mask down over his head by its neck opening"),
    "dad-thermo": dict(src=GEM / "dad-instant-02.mp4", a=1.0, b=7.5, sharpen=0.5,
                       made="AI-made by the store in Google's Flow: a picture drawn from the store's own listing photo of this face, then set moving",
                       shows="bent over, hands behind his back, he turns the thermostat down, then turns and stares at us"),
})
# same-face-01: Flow (Omni 1.2 Flash, 24 credits, 8 s), first frame `stills/same-face-01.jpg` (Gemini, from the grin
# listing photo: an office white elephant table, three opened boxes with the same face, everyone shown from the chest
# down). She shakes the held mask 0 to 1 s; other hands lift the same face from the next boxes 1.25 to 3.75 s (quick,
# crumpled); three identical faces held side by side 4 to 8 s, the printed teeth the same in every frame (read 4 a
# second, close up). One mask stays in the middle box, as in the first frame. Idea 1 of the same brief
# (research/findings/2026-11-22-q-0002.md), after "White elephant, but the boss bought all the gifts", 4.8M plays.
# same-face-02 (the remake, 2026-11-22 evening, after the owner on same-face-01: "the mask just transitions from her to
# him", "3 hands of the same person holding the masks"): Gemini's video tool, 10 s, the same first frame. She keeps
# her one mask throughout. 1 to 3 s: two people both reach into the middle box and two masks come out of a box that
# held one; that part is in no scene. From 3.25 s three people, one mask each, own sleeves (beige cardigan, black
# sleeve, a man's bare hand), the three faces still and the teeth as printed (read 4 a second, close up). The left
# holder also has red nails, like the centre woman: said to the owner, not passed. The middle box sits empty from
# 2.5 s and a mask reappears in it at 6.75 s, so the scene ends at 6.5 s.
SCENES["old-man-winter"]["same-face"] = dict(
    src=GEM / "same-face-02.mp4", a=3.25, b=6.5, sharpen=0.5, made=AI_GEM,
    shows="an office white elephant table: three coworkers each hold up the same printed face from their own gift box")
FILMS["old-man-winter"].append(
    dict(name="same-face", batch=22, idea="white elephant, but every gift is the same face",
         line="White elephant, but every\ngift is the same face", words=True, loop=False, pops=True,
         track="comical", hit=(0, 1), end=END, end_beats=4, caption="Nobody stole anything. Nobody could.",
         parts=[P("same-face", 6, 0.0)]))
# who-got-it-01: Flow (Omni 1.2 Flash, 24 credits, 8 s), first frame `stills/who-got-it-01.jpg` (Gemini, from the grin
# listing photo: a family white elephant circle, the open box with the face in it, everyone chest down). The box is
# snatched across the circle 0 to 2.9 s (a visible grab at 0.9 s, a reach back at 2.4 s); from 3 s up to five hands
# reach into the box from every side, not matched to people (owner, same day, on another clip: "3 hands of the same
# person"), so the scene ends at 2.9 s. From 4.5 s the lifted mask turns into a white cloth with
# a different face, painted eyes and no eye opening: those seconds are in no scene.
# who-got-it-02: Flow (Omni 1.2 Flash, 12 credits, 4 s), first frame `stills/who-got-it-03.jpg` (redrawn once so the
# print, the forehead seam and the pale rim read as the real mask). Grandpa, arms crossed, nods once 1.25 to 2.5 s;
# the printed mouth and the rim hold (read 4 a second, close up). Idea 3 of the same brief
# (research/findings/2026-11-22-q-0002.md), after "Who got my white elephant gift?", 15.4M plays.
SCENES["old-man-winter"].update({
    "aisle": dict(src=GEM / "aisle-stare-01.mp4", a=0.0, b=6.0, sharpen=0.5,
                  made="AI-made by the store in Google's Flow: a picture drawn from the store's own listing photo of this face, then set moving",
                  shows="a ski shop aisle: a shopper takes goggles, looks at the man in the old face, looks again and laughs behind his hand; the old man flexes his gloves"),
    "wg-snatch": dict(src=GEM / "who-got-it-01.mp4", a=0.0, b=2.9, sharpen=0.5,
                      made="AI-made by the store in Google's Flow: a picture drawn from the store's own listing photo of this face, then set moving",
                      shows="a family white elephant circle: the open box with the old face in it is snatched from hand to hand"),
    "wg-grandpa": dict(src=GEM / "who-got-it-02.mp4", a=0.0, b=4.0, sharpen=0.5,
                       made="AI-made by the store in Google's Flow: a picture drawn from the store's own listing photo of this face, then set moving",
                       shows="grandpa by the tree in the mask, arms crossed, gives one satisfied nod"),
})
FILMS["old-man-winter"].append(
    dict(name="who-got-it", batch=22, idea="who got our white elephant gift? the grandpa, wearing it",
         line="Who got our white\nelephant gift?", words=True, loop=False, pops=True,
         track="comical", hit=(1, 0), end=END, end_beats=3,
         caption="Nobody was brave enough to steal it back.",
         parts=[P("wg-snatch", 5, 0.0), P("wg-grandpa", 6, 0.0)]))
FILMS["old-man-winter"].append(
    dict(name="dad-instant", batch=22, idea="the skull cap trend moved to dads: the mask goes on and he is ninety at once",
         line="How dads act 0.01 seconds\nafter putting on the old face", words=True, loop=False, pops=True,
         track="comical", hit=(1, 0), end=END, end_beats=3, caption="The thermostat is not up for discussion.",
         parts=[P("dad-on", 4, 0.0), P("dad-thermo", 12, 0.0)]))
# Batch 23 (2026-11-23; owner "Batch plus Story", then "Yes, start"; brief
# experts/brands/old-man-winter/briefs/2026-11-23-seven-reels.md, F1 F4 F5 F2): lines proven in other niches, or a
# gift told from the giver's side, over footage that already travelled. No new footage, no credits. Each is the
# source film with its line changed (and its caption, which the poster needs unique); no end card (CARD_UNTIL), the
# ask over the last scene, the three wordings spread across them.
FILMS["old-man-winter"] += [
    dict(name="im-84", batch=23, idea="ksltos's 'I'm (age). Not (age)' on dad-instant's footage: 34 the moment before the face goes on",
         line="I'm 34.", words=False, loop=False, pops=True, track="comical", hit=(1, 0), ask="B",
         caption="34 on paper. 84 at the thermostat.",
         parts=[P("dad-on", 4, 0.0, line="I'm 34."), P("dad-thermo", 12, 0.0, line="I'm 34.\nNot 84.")]),
    dict(name="dont-send", batch=23, idea="kantonstampley's 'do not send this to a (person)' on crew-drop's footage",
         line="Do not send this\nto your ski crew", words=True, loop=True, pops=True, hit=(1, 6), ask="A",
         caption="You were warned. Now the whole crew is eighty.",
         parts=[P("box-fall", 8, 0.33), P("box-bridge", 8, 0.0), P("box-grab", 7, 0.6),
                P("box-stretch", 5, 0.1), P("duo", 6, 1.6, punch=3)]),
    dict(name="giver-wins", batch=23, idea="yipeng_4's gift rule, the giver as the hero, on who-got-it's footage",
         line="When you bring the gift\nnobody can top", words=True, loop=False, pops=True, track="comical", hit=(1, 0),
         ask="C", tags=GIFT_TAGS, caption="Bring it once. Win the white elephant for good.",
         parts=[P("wg-snatch", 5, 0.0), P("wg-grandpa", 6, 0.0)]),
    dict(name="wtf-is", batch=23, idea="ksltos's 'wtf is (item)' over peek's ski shop footage",
         line="wtf is this", words=True, loop=True, pops=True, whoosh=True, hit=(1, 0), ask="A",
         caption="Nobody in the ski shop is okay.",
         parts=[P("shop-laugh", 7, 0.0), P("tap", 5, 0.45)]),
    # F3 on pull-back's reveal, not on peek's footage a fifth time (dusan_here: one picture with new lines is one idea)
    dict(name="didnt-know", batch=23, idea="yipeng_4's 'sell the why I didn't know this existed' over pull-back's reveal",
         line="Why did nobody tell me\nthese existed", words=True, loop=True, pops=True, hit=(0, 11), ask="B",
         caption="Every ski trip until now was missing something.", parts=[P("ridge-pull", 12, 0.1)]),
    # F7, new footage (owner "You have my go", 2026-11-23): picture aisle-stare-02 (Gemini, from the moustache listing
    # photo, redrawn once: the first drew the face as his own, side on, with bare-faced shoppers behind), clip
    # aisle-stare-01 (Flow, Omni 1.2 Flash, 18 credits). No clip sound, no smooth (owner, 2026-11-21).
    dict(name="aisle-stare", batch=23, idea="kantonstampley's 'shocked in store' in a ski shop: a shopper's double take, the old face does not react",
         line="Ski shop on a Saturday", words=True, loop=False, pops=True, track="comical", hit=(0, 6), ask="B",
         caption="He only came in for gloves.", parts=[P("aisle", 11, 0.0)]),     # 4.8 s: the 24 a second clip at 30
    dict(name="life-with", batch=23, idea="ksltos's 'Life with a (person)' over ski-trip's footage",
         line="Life with a ski buddy\nwho owns this mask", words=True, loop=True, pops=True, hit=(1, 0), ask="C",
         caption="He packs it before the skis.", parts=[P("chair-stretch", 7, 0.0), P("ski-away", 7.5, 0.0)]),
]
# Batch 24 (2026-11-24; owner "Yes both"; brief experts/brands/old-man-winter/briefs/2026-11-24-copy-and-stoppers.md,
# part 1): new lines on the three opening pictures that carry every film over 800 views. Each is its source film
# (dad-instant, wtf-is, dont-send) with only the line and the caption changed; no end card, the ask over the last
# scene, the three wordings spread. Written in a cloud session, NOT YET CUT: the scenes are on the laptop. The
# second scene of the dad-on films is dad-instant's thermostat; the laptop session may swap it and says so in 3-shots.
_DAD = dict(words=True, loop=False, pops=True, track="comical", hit=(1, 0))
_SHOP = dict(words=True, loop=True, pops=True, whoosh=True, hit=(1, 0))
_BOX = dict(words=True, loop=True, pops=True, hit=(1, 6))
FILMS["old-man-winter"] += [
    dict(name="day-five", batch=24, idea="the plain to changed cut as a ski trip: day 1 the dad, day 5 the old face",
         line="Day 1 of the ski trip\nvs day 5", ask="A", caption="Five days of powder. Forty years of mileage.",
         parts=[P("dad-on", 4, 0.0), P("dad-thermo", 12, 0.0)], **_DAD),
    dict(name="one-more-run", batch=24, idea="the skier's 'one more run' as the cause of the old face",
         line="Me after 'just one\nmore run'", ask="B", caption="It is never just one more run.",
         parts=[P("dad-on", 4, 0.0), P("dad-thermo", 12, 0.0)], **_DAD),
    dict(name="not-old", batch=24, idea="a dialogue meme: the kids say he is not old, he proves them wrong",
         line="My kids: 'Dad, you're\nnot old.' Me:", ask="C", caption="They will not say it again.",
         parts=[P("dad-on", 4, 0.0), P("dad-thermo", 12, 0.0)], **_DAD),
    dict(name="turning-40", batch=24, idea="a 40th birthday as the age jump",
         line="Turning 40 like:", ask="A", caption="40 on the cake. 80 on the face.",
         parts=[P("dad-on", 4, 0.0), P("dad-thermo", 12, 0.0)], **_DAD),
    dict(name="normal-one", batch=24, idea="the wife who buys it: she asked for a normal ski mask",
         line="My wife: 'just get a\nnormal ski mask'", ask="B", caption="He did not get a normal ski mask.",
         parts=[P("shop-laugh", 7, 0.0), P("tap", 5, 0.45)], **_SHOP),
    dict(name="not-ready", batch=24, idea="an open loop: the ski shop was not ready, the hood turns",
         line="Nobody in the ski shop\nwas ready for this", ask="C", caption="The ski shop needed a minute.",
         parts=[P("shop-laugh", 7, 0.0), P("tap", 5, 0.45)], **_SHOP),
    dict(name="santa-crew", batch=24, idea="Secret Santa for the whole crew in one box, in the season",
         line="Secret Santa for the\nski crew: done", ask="A", tags=GIFT_TAGS, caption="One box. The whole ski crew sorted.",
         parts=[P("box-fall", 8, 0.33), P("box-bridge", 8, 0.0), P("box-grab", 7, 0.6),
                P("box-stretch", 5, 0.1), P("duo", 6, 1.6, punch=3)], **_BOX),
    dict(name="pov-ordered", batch=24, idea="POV: you are the one who ordered for the crew",
         line="POV: you ordered for\nthe whole ski crew", ask="B", caption="You ordered for everyone. Nobody said no.",
         parts=[P("box-fall", 8, 0.33), P("box-bridge", 8, 0.0), P("box-grab", 7, 0.6),
                P("box-stretch", 5, 0.1), P("duo", 6, 1.6, punch=3)], **_BOX),
    dict(name="no-matching", batch=24, idea="a dialogue meme: the group chat said no matching gear",
         line="Group chat: 'nobody buy\nmatching gear.' Me:", ask="C", caption="The group chat lost the vote.",
         parts=[P("box-fall", 8, 0.33), P("box-bridge", 8, 0.0), P("box-grab", 7, 0.6),
                P("box-stretch", 5, 0.1), P("duo", 6, 1.6, punch=3)], **_BOX),
]
# Batch 24, part 2 (the same brief): two new opening pictures that start on a person, under lines that already
# worked. Made on the laptop 2026-11-24. Gemini's video tool answered "at full capacity" twice, so both clips are
# Flow (Omni 1.2 Flash, 720p, 6 s, 18 credits each; 48 before, 12 after). No clip sound, no smooth (owner, 2026-11-21).
# mirror-turn-01: first frame `stills/mirror-turn-01.jpg` (Gemini, from the grin listing photo; set beside it at full
# size: the forehead seam, the spots, the stubble, the gap teeth). He faces us 0 to 0.5 s, turns to the car 0.5 to
# 1.3 s, a glove on the goggles 1.5 to 2.7 s. From 2.75 s he lifts the goggles and the face under them reads as a bare,
# laughing profile with no rim round the eye opening (every frame read, close up): in no scene. Played backwards.
# line-pull, remade 2026-11-24 on the owner's "the person puts the mask on a mask" and "make him turn around at the
# end". line-pull-03 (Gemini video, free, from `stills/line-pull-03a.jpg`: a bare head, the hood held above it): his
# brown hair shows while he lifts the hood 0.2 to 1.2 s, one pull down 1.3 to 2.3 s, hands down by 3.0 s; the red
# skier's glove at his mouth from 5.8 s (every frame read close up). line-pull-02, the first try, was dropped: the
# hood went on, came off and went on again with a white band under its edge (1.4 to 1.8 s). line-pull-04-turn (Flow,
# 4 s from first and last frames, 12 credits, the last ones until 2026-12-21): first frame line-pull-03 at 6.25 s,
# last frame `stills/line-pull-04-turn2.jpg` (Gemini, from that frame and the grin listing photo, redrawn once: the
# first drew the eye opening as a white panel and gloves on bare hands). He turns 0.5 to 2.1 s, faces us from 2.2 s.
SCENES["old-man-winter"].update({
    # The whole clip since the owner's "you can use a bare face" (2026-11-24, on the rough cut that froze on the face).
    "mirror": dict(src=GEM / "mirror-turn-01.mp4", a=0.0, b=6.0, sharpen=0.5, reverse=True,
                   made="AI-made by the store in Google's Flow: a picture drawn from the store's own listing photo of this face, then set moving",
                   shows="a ski resort parking lot: a skier at his car fixes his goggles, then turns round to us: the toothless grin under goggles"),
    # b=6.25: the turn clip's first frame. No smooth, so a quarter fast, and the frames the clip repeats are left out
    # (135 of 141 kept): the part starts 0.2 s in so its last frame is the scene's last
    "lift-pull": dict(src=GEM / "line-pull-03.mp4", a=0.36, b=6.25, sharpen=0.5,
                      made="AI-made by the store in Google's Gemini: a picture drawn from the store's own listing photo of this face, then set moving",
                      shows="a lift line from behind: a man pulls the printed hood down over his bare head; the skier facing him covers his mouth"),
    "lift-turn": dict(src=GEM / "line-pull-04-turn.mp4", a=1 / 24, b=4.0, sharpen=0.5,
                      made="AI-made by the store in Google's Flow: between two pictures drawn from the store's own listing photo of this face",
                      shows="the man in the printed hood turns round to us in the lift line: the toothless grin; the skier behind him covers his mouth"),
})
FILMS["old-man-winter"] += [
    dict(name="mirror-turn", batch=24, idea="im-84's line on a new first picture: a skier at his car turns round, the old face",
         line="I'm 34.", words=False, loop=False, pops=True, track="comical", hit=(0, 9), ask="B",
         caption="34 in the parking lot. 84 on the first chair.",
         parts=[P("mirror", 11, 0.0, say="Not 84.", after=9)]),
    dict(name="line-pull", batch=24, idea="dad-instant's line on a new first picture: the pull on in a lift line, a stranger's reaction",
         line="How dads act 0.01 seconds\nafter putting on the old face", words=True, loop=False, pops=True,
         track="comical", hit=(1, 3), ask="A", caption="The lift line went very quiet.",
         parts=[P("lift-pull", 10, 0.2), P("lift-turn", 6, 0.0)]),
]
# Batch 25 (2026-11-24; owner "Yes" to test 1 from yuv.mehta's "fear edition" carousel, docs/instagram-saves.md):
# the line opens on what is lost (the boring gift, the boring mask, the same photos) and the picture that already
# travels closes it with the face. Each is its batch 24 sibling with only the line and the caption changed. Written in
# a cloud session, NOT YET CUT: the scenes are on the laptop.
FILMS["old-man-winter"] += [
    dict(name="socks-again", batch=25, idea="the loss: the third Christmas of socks; the box lands and the crew is the fix",
         line="Socks again.\nThree Christmases in a row.", ask="A", tags=GIFT_TAGS, caption="This year he opens a face.",
         parts=[P("box-fall", 8, 0.33), P("box-bridge", 8, 0.0), P("box-grab", 7, 0.6),
                P("box-stretch", 5, 0.1), P("duo", 6, 1.6, punch=3)], **_BOX),
    dict(name="since-2009", batch=25, idea="the loss: the same black ski mask for years; the old face goes on",
         line="Same black ski mask\nsince 2009", ask="B", caption="Retired the black one. Finally.",
         parts=[P("dad-on", 4, 0.0), P("dad-thermo", 12, 0.0)], **_DAD),
    dict(name="same-photos", batch=25, idea="the loss: every ski photo of the crew looks the same; the laugh in the shop",
         line="Your crew's ski photos\nall look the same", ask="C", caption="Not this year.",
         parts=[P("shop-laugh", 7, 0.0), P("tap", 5, 0.45)], **_SHOP),
]
# Batch 26 (2026-11-24; owner "Yes all" to four tests from the classic books, research/findings/2026-11-24-q-0052.md
# to q-0054): each one change on a film that already travelled. Written in a cloud session, NOT YET CUT.
FILMS["old-man-winter"] += [
    # Kahneman, peak and end: dont-send (13.3 s, 1,317 views) without its two middle scenes, the same line. The box
    # shots were one unbroken take; the laptop may keep box-bridge if the jump reads as a mistake, and says so. It did
    # (2026-11-24, the cut read at 6 a second): from box-fall straight to box-stretch the closed box turned at once into
    # a wider open one with the grin in the gloves, on other skis. So box-bridge stays in; only box-grab is out.
    dict(name="send-short", batch=26, idea="dont-send cut to the drop and the crew: the middle out, the peak and the end kept",
         line="Do not send this\nto your ski crew", ask="A", caption="Short warning. Same crew.",
         parts=[P("box-fall", 8, 0.33), P("box-bridge", 8, 0.0), P("box-stretch", 5, 0.1), P("duo", 6, 1.6, punch=3)], **_BOX),
    # Positioning: the name in the line, on dad-instant's picture.
    dict(name="old-man-name", batch=26, idea="dad-instant's line with the brand's name: he becomes Old Man Winter",
         line="How dads act 0.01 seconds\nafter becoming Old Man Winter", ask="B",
         caption="Old Man Winter has the thermostat now.",
         parts=[P("dad-on", 4, 0.0), P("dad-thermo", 12, 0.0)], **_DAD),
    # Made to Stick, the curiosity gap: a question the hood's turn answers, on peek's picture.
    dict(name="laughing-at", batch=26, idea="a gap the picture opens and the mask closes: what is he laughing at",
         line="What is he\nlaughing at?", ask="C", caption="The ski shop found out.",
         parts=[P("shop-laugh", 7, 0.0), P("tap", 5, 0.45)], **_SHOP),
]
# Batch 29 (2026-11-26, owner "Yes" to both tests of the day, docs/owner-decisions.md): one comment word for each kind
# of film, so a stranger's interest traces to the kind that drew it (comment_reply.DM_WORDS, the link's own tag).
# GIFT: the four lines of experts/brands/old-man-winter/briefs/2026-11-26-gift-buyer-angle.md, the first line speaking
# to the person who buys the gift (angle="buyer"). REAL: three batch 26 films on the proven pictures with one beat of a
# real buyer's own photo before the ask (experts/brands/old-man-winter/proof.md, "Photos only for now"). Written in a
# cloud session, NOT YET CUT: the scenes are on the laptop.
FILMS["old-man-winter"] += [
    dict(name="gift-asked", batch=29, angle="buyer", word="GIFT", idea="the gift buyer's angle on dad-on: he sends this to his wife",
         line="My wife asked what I want for\nChristmas so I sent her this", ask="A",
         caption="My wife asked what I want for Christmas so I sent her this",
         parts=[P("dad-on", 4, 0.0), P("dad-thermo", 12, 0.0)], **_DAD),
    dict(name="gift-lied", batch=29, angle="buyer", word="GIFT", idea="the gift buyer's angle on dad-on: he said he needs nothing",
         line="Told my wife I don't need\nanything this Christmas", ask="A",
         caption="Told my wife I don't need anything this Christmas",
         parts=[P("dad-on", 4, 0.0), P("dad-thermo", 12, 0.0)], **_DAD),
    dict(name="gift-list", batch=29, angle="buyer", word="GIFT", idea="the gift buyer's angle on shop-laugh: one thing on his list",
         line="My Christmas list this year\nhas one thing on it", ask="A",
         caption="My Christmas list this year has one thing on it",
         parts=[P("shop-laugh", 7, 0.0), P("tap", 5, 0.45)], **_SHOP),
    dict(name="gift-crew", batch=29, angle="buyer", word="GIFT", idea="the gift buyer's angle on box-fall: he does Christmas for the crew",
         line="I'm doing Christmas for the\nwhole ski crew this year", ask="A",
         caption="I'm doing Christmas for the whole ski crew this year",
         parts=[P("box-fall", 8, 0.33), P("box-bridge", 8, 0.0), P("box-stretch", 5, 0.1), P("duo", 6, 1.6, punch=3)], **_BOX),
]
FILMS["old-man-winter"] += [
    dict(f, name=f["name"] + "-real", batch=29, word="REAL", idea=f["name"] + " with a real buyer's photo before the ask",
         parts=f["parts"] + [P("buyer-moustache", 2, 0.0, line="It's a real ski mask.")])
    for f in FILMS["old-man-winter"] if f["name"] in ("send-short", "old-man-name", "laughing-at")
]
# Batch 27 (numbered 25 on the laptop before batches 25 and 26 came from the cloud; owner, 2026-11-24: "I want some variations of the boxes film. same boxes, same lift, same flow, different
# durations, box opening, sound."): crew-drop's line on its own chain, one thing changed in each. The fall, the bridge,
# the grab and the stretch stay one unbroken shot: each join is cut in a clip's resting tail (the bridge rests from
# 3.0 s, the grab until 0.7 s and from 2.75 s, the stretch until 0.4 s), so a part can end or start anywhere in those.
_CREW = dict(_BOX, line="The crew's group order\njust landed", ask="A")
FILMS["old-man-winter"] += [
    # durations: the chain as crew-drop, the stretch and the crew shorter or longer
    dict(name="box-tight", batch=27, idea="crew-drop cut short: one shake of the mask, a glimpse of the crew",
         caption="The whole crew, sorted in one drop.",
         parts=[P("box-fall", 8, 0.33), P("box-bridge", 8, 0.0), P("box-grab", 6, 0.6),
                P("box-stretch", 2, 0.1), P("duo", 3, 1.6, punch=1)], **_CREW),
    dict(name="box-long", batch=27, idea="crew-drop cut long: both stretches of the mask, the crew longer",
         caption="One box off the lift. Three new faces.",
         parts=[P("box-fall", 8, 0.33), P("box-bridge", 8, 0.0), P("box-grab", 7, 0.6),
                P("box-stretch", 10, 0.1), P("duo", 6, 1.6, punch=3)], **_CREW),
    # the box opening: a punch and a ding as the flaps open, or a longer look at the three faces in the box
    dict(name="box-pop", batch=27, idea="crew-drop with the opening marked: the picture jumps closer and a ding as the flaps open",
         caption="Delivered by chairlift.", sfx=[(13, "ding", 0.4)],
         parts=[P("box-fall", 8, 0.33), P("box-bridge", 8, 0.0, punch=5), P("box-grab", 7, 0.6),
                P("box-stretch", 5, 0.1), P("duo", 6, 1.6, punch=3)], **_CREW),
    # (a push on the bridge left it a sixteenth closer than the grab's first frame: the check caught the jump)
    dict(name="box-peek", batch=27, idea="crew-drop with a longer look into the open box: both resting tails, about a second more",
         caption="Open it on the slope. Regret nothing.",
         parts=[P("box-fall", 8, 0.33), P("box-bridge", 9, 0.0), P("box-grab", 8, 0.21),
                P("box-stretch", 5, 0.1), P("duo", 6, 1.6, punch=3)], **_CREW),
    # the sound: crew-drop's chain on each of the other three tunes, the parts refitted to the tune's beat
    dict(name="box-comical", batch=27, idea="crew-drop on the comical tune",
         caption="First chair, first delivery.", track="comical",
         parts=[P("box-fall", 8, 0.02), P("box-bridge", 7, 0.0), P("box-grab", 6, 0.6),
                P("box-stretch", 5, 0.1), P("duo", 5, 1.6, punch=2)], **dict(_CREW, hit=(1, 5))),
    dict(name="box-kidding", batch=27, idea="crew-drop on the just kidding tune",
         caption="The crew's order took the scenic route.", track="kidding",
         parts=[P("box-fall", 6, 0.45), P("box-bridge", 6, 0.0), P("box-grab", 6, 0.6),
                P("box-stretch", 4, 0.1), P("duo", 5, 1.6, punch=2)], **dict(_CREW, hit=(1, 4))),
    dict(name="box-sun", batch=27, idea="crew-drop on the under the sun tune",
         caption="Three faces. One box. Zero patience.", track="sun",
         parts=[P("box-fall", 6, 0.45), P("box-bridge", 6, 0.0), P("box-grab", 6, 0.6),
                P("box-stretch", 4, 0.1), P("duo", 5, 1.6, punch=2)], **dict(_CREW, hit=(1, 4))),
]
# Batch 28 (owner "All eight" and "yes 1 and 2", 2026-11-24; brief experts/brands/old-man-winter/briefs/
# 2026-11-24-steal-formats.md): eight reels' formats moved into our world. Each reference's own sound is a track
# (downloaded on the owner's yes, footage/steal/audio/, not in git), its hit the second in that sound where our film
# starts, on 0.1 s beats, so the film sits on the reference's own timing. A cut with someone else's sound is a
# rough cut for the owner; posted, it goes up bare from the app with "Use audio" on the reference (owner, 2026-11-20).
STEAL = REPO / "footage/steal/audio"
for _code, _key, _from in (("DgGPiTdtxKO", "ref-paths", 0.0), ("DfZLB0xyibY", "ref-forklift", 0.0),
                           ("DdPT58SOFeK", "ref-both", 4.6), ("DdpRkkJxtJJ", "ref-surprise", 5.8),
                           ("DgBRUo9SHgU", "ref-mandy", 0.0), ("DdXH9PSPTQ5", "ref-hot", 6.6),
                           ("Df7ucEqO4w0", "ref-dopamine", 0.0)):
    TRACKS[_key] = dict(file=STEAL / f"{_code}.wav", beat=0.1, hit=_from)
_STILL = "AI-made by the store in Google's Gemini: a picture drawn from the store's own listing photo of this face (2026-11-24)"
_STILLS = REPO / "footage/gemini/stills"
SCENES["old-man-winter"].update({
    "lift-blue": dict(src=REPO / "footage/stock/pexels_36178469.mp4", a=0.5, b=3.7, real=True, stock=True,
                      what="chairlift clip", label="Stock video",
                      made="real stock video from Pexels (id 36178469), a chairlift on a bluebird day; not the store's",
                      shows="orange chairs on a chairlift under a deep blue sky over a bright piste"),
    # the stretch close up (Mark's "car crash effect"): crew-drop's stretch, a window on the mask and the gloves
    "stretch-close": dict(src=GEM / "box-lift-grin-01.mp4", a=0.9, b=4.0, box=(200, 180, 360, 640), smooth=True,
                          sharpen=0.5, made=AI_GEM,
                          shows="close up: two black gloves pull the toothless grin mask out of shape, its eye opening stretched wide"),
    "kh-lift": dict(photo=_STILLS / "knows-hot-lift.jpg", seconds=1.8, label="AI-made picture", made=_STILL,
                    shows="on a chairlift, the grin mask stares into the lens, dead calm"),
    "kh-tub": dict(photo=_STILLS / "knows-hot-tub.jpg", seconds=1.8, label="AI-made picture", made=_STILL,
                   shows="in a steaming hot tub at a ski lodge, the grin mask stares into the lens, arms spread"),
    "kh-bar": dict(photo=_STILLS / "knows-hot-bar.jpg", seconds=1.8, label="AI-made picture", made=_STILL,
                   shows="at the apres bar, a beer, the grin mask stares into the lens over his shoulder"),
    "ib-bowed": dict(photo=_STILLS / "im-both-bowed.jpg", seconds=6.0, label="AI-made picture", made=_STILL,
                     shows="on a lift station roof at dusk, a man in the grin mask, head bowed: the seam and the spots"),
    "ib-up": dict(photo=_STILLS / "im-both-up-close.jpg", seconds=2.4, label="AI-made picture", made=_STILL,
                  shows="the same man lifts his head: the grin, dead serious, a hero's stare"),
    "ib-crouch": dict(photo=_STILLS / "im-both-crouch.jpg", seconds=2.4, label="AI-made picture", made=_STILL,
                      shows="the same man in a superhero landing crouch on the snowy roof, staring into the lens"),
    "ins-empty": dict(photo=_STILLS / "instructor-empty.jpg", seconds=6.6, label="AI-made picture",
                      made="AI-made by the store in Google's Gemini from words only (2026-11-24)",
                      shows="a ski school locker room, an empty doorway at the end, snow outside"),
    "ins-in": dict(photo=_STILLS / "instructor-in.jpg", seconds=1.2, label="AI-made picture", made=_STILL,
                   shows="the same room: a man in the grin mask stands in the doorway"),
    "ins-close": dict(photo=_STILLS / "instructor-close.jpg", seconds=2.2, label="AI-made picture", made=_STILL,
                      shows="the same man close up in the same room, the grin, a proud stare"),
    "tut-flip": dict(photo=_STILLS / "tutorial-flip.jpg", seconds=1.8, punch=True, label="AI-made picture", made=_STILL,
                     shows="a skier upside down in a backflip off a kicker against a blue sky, in the grin mask"),
})
_REF = dict(words=False, loop=False, pops=False, hit=(0, 0))
# the quotes pile up one at a time, as in the reference: four parts on the same still, each starting where the last
# ended, so the picture runs on unbroken and only the words change
_Q = ["“Omg the new instructor!”", "“Everyone says he's so hot”", "“That has to be him”",
      "“Yup that's definitely him”"]
FILMS["old-man-winter"] += [
    # 1. Mark's car crash effect: the stretch close up under the reviewed ad's own line, then dad wears it
    dict(name="car-crash", batch=28, idea="Mark's car crash hook: the grin pulled out of shape, the ad's line, then dad in it",
         line="Look what this fake face\ndid to my dad", words=True, loop=False, pops=True, track="comical", hit=(1, 0),
         ask="A", caption="He has not taken it off since.",
         parts=[P("stretch-close", 5, 0.4), P("dad-on", 4, 0.0), P("dad-thermo", 10, 0.0)]),
    # 2. our half of the paths stitch: the one who ran off is the old face (shop-laugh's turn, then the lift)
    # made whole on 2026-11-24 (owner: "find a way to do this yourself"): the Remix needs the app, so the paths
    # cartoon became our own words, the "My friends: ... Me:" shape, over the same turn
    dict(name="paths", batch=28, idea="the paths joke in our own words: the friends took careers, he took the old face",
         line="My friends: doctor,\nengineer, consultant.\nMe:", track="ref-paths", ask="A",
         caption="He took the other path.\n\nSound: @diegjjjj",
         parts=[P("tap", 29, 0.0), P("grin", 20, 0.4)], **_REF),
    # 3. the tutorial: a stunt under the word tutorial, then the real put on at home
    dict(name="mask-tutorial", batch=28, idea="a tutorial label over a backflip, then the real put on",
         line="how to put on a ski mask:", track="ref-forklift", ask="A", caption="Step one is optional.\n\nSound: @wreckitbar",
         parts=[P("tut-flip", 16, 0.0), P("dad-on", 19, 0.0), P("dad-thermo", 34, 0.0)], **_REF),
    # 4. "I'm both": the reference's own voice asks the question, the old face answers it
    dict(name="im-both", batch=28, idea="earnest hero posing in the old face, the reference's voice, I'm both",
         line="34 or 84?", track="ref-both", ask="A", caption="Both. Obviously.\n\nSound: @spiderboy522", music=-18,
         parts=[P("ib-bowed", 58, 0.0), P("ib-up", 23, 0.0, say="I'm both.", after=4), P("ib-crouch", 23, 0.0)],
         **_REF),
    # 5. our half of the surprise stitch: the trend's line on line-pull
    dict(name="surprise-line", batch=28, idea="our half of the surprise stitch: the lift line gets the new face",
         line="Surprising the lift line\nwith my new face", track="ref-surprise", ask="A",
         caption="They were not ready.\n\nSound: @ogchuckmundy", parts=[P("lift-pull", 43, 0.2), P("lift-turn", 26, 0.0)], **_REF),
    # 6. the build up: quotes stack over an empty doorway, the old face walks in
    dict(name="new-instructor", batch=28, idea="quotes build up a hot new instructor; the old face is him",
         line=_Q[0], track="ref-mandy", ask="A", caption="Lessons start at 9.\n\nSound: @twitch.tverniethehuncho",
         parts=[P("ins-empty", 14, 0.0, line=_Q[0]), P("ins-empty", 15, 1.4, line="\n".join(_Q[:2])),
                P("ins-empty", 15, 2.9, line="\n".join(_Q[:3])), P("ins-empty", 20, 4.4, line="\n".join(_Q)),
                P("ins-in", 11, 0.0, line="\n".join(_Q)), P("ins-close", 21, 0.0, line="\n".join(_Q))], **_REF),
    # 7. our half of the hot and knows it stitch: three deadpan stares
    # made whole the same way: the stitched complaint became our own line, her voice left out of the sound
    dict(name="knows-hot", batch=28, idea="the complaint as our own line, then the old face sure he is the hot one",
         line="She said the worst men are\nthe hot ones who know it", track="ref-hot", ask="A",
         caption="Some of us were born like this.\n\nSound: @gustavburton",
         parts=[P("kh-lift", 15, 0.0), P("kh-tub", 15, 0.0), P("kh-bar", 15, 0.0)], **_REF),
    # 8. fake vs real dopamine: the best ski day is fake, the crew in the faces is real
    dict(name="dopamine", batch=28, idea="the flip: a perfect ski day is fake dopamine, the crew in the faces is real",
         line="Fake dopamine 🤢", track="ref-dopamine", ask="A", real_note="AI-made scene at the end. The three ski clips before it are real stock video.\n\n", caption="Science.\n\nSound: @orellryan",
         parts=[P("lift-blue", 15, 0.4), P("ski-run", 14, 0.3), P("lift-ride", 14, 0.4),
                P("duo", 47, 0.0, line="Real dopamine 😍")], **_REF),
]
for _f in FILMS["old-man-winter"]:      # the first film's cut keeps the first film's sound: its tune as it was placed, no pops, no whoosh
    if _f["name"].startswith("first-"):
        _f.update(track="spring-drop", pops=False, whoosh=False, nat=-17)      # nat: the room's laughter, loud enough to hear over the tune


# F8 of the brief 2026-11-23-seven-reels (owner "You have my go", 2026-11-23), made 2026-11-25 once Gemini's video tool
# answered: kantonstampley's "checkout line" at the lift ticket window. One unbroken shot, 0 to 7.7 s of the clip (the
# card, her look from one face to the other, the passes slid out, picked up), the 24 a second clip at 30. No clip
# sound, no smooth (owner, 2026-11-21). Two faces, not three: the cigarette face stays out of shots.
SCENES["old-man-winter"]["ticket"] = dict(
    src=GEM / "ticket-window-01.mp4", a=0.0, b=7.7, sharpen=0.5,
    made="AI-made by the store in Google's Gemini: a picture drawn from the store's own listing photos of these two faces, then set moving",
    shows="a lift ticket window from behind the attendant: a man in the moustache face slides a card under the glass, "
          "the grin waits behind him; she looks from one to the other and slides two passes out")
FILMS["old-man-winter"].append(
    dict(name="ticket-window", batch=23, idea="kantonstampley's 'checkout line' at the lift ticket window: two old faces ask for the senior price and get it",
         line="Two seniors' passes, please", words=True, loop=False, pops=True, track="comical", hit=(0, 8), ask="B", ask_low=True,
         caption="She didn't ask for ID. I'm 41 and that hurt a little.",
         # one shot in two parts that meet on the same frame (129), so the ask waits for the last 1.7 s and sits as one
         # low line under the counter: as one part it came in at 2 s over the passes
         parts=[P("ticket", 10, 0.0), P("ticket", 4, 4.3)]))

# The opening study (docs/opening-study-2026-11.md; owner "Make all 3", 2026-11-28): three films, one per source of
# new openings. Shots and what was seen in each: experts/brands/old-man-winter/pieces/study-*/3-shots.md. Every clip
# is a Veo clip at 24 a second played at 30, no clip sound, no smooth (owner, 2026-11-21). Each ends on the real masks
# (charter goal 7: a post that shows an AI-made product ends on its real photo), the end_shot form of 2026-11-16.
_FLOW_LITE = "AI-made by the store in Google Flow (Veo 3.1 Lite) from its own Gemini picture (2026-11-28)"
SCENES["old-man-winter"].update({
    # A, beats 1 to 4. The man faces away in the first three, so no mask is in them.
    "a-pess": dict(src=GEM / "study-a-pessimist-01.mp4", a=1.2, b=6.0, sharpen=0.5, made=_FLOW_LITE,
                   shows="night kitchen, a man at the table seen from behind turns his phone face down and drops his "
                         "forehead onto his arms"),
    "a-boots": dict(src=GEM / "study-a-boots-01.mp4", a=0.0, b=3.0, box=(270, 340, 400, 712), sharpen=0.5, made=_FLOW_LITE,
                    shows="closer, the same man from behind stamps his foot into a ski boot on the kitchen chair (from "
                          "3.5 s of the clip he walks off and leaves the boot behind: left out)"),
    "a-wife": dict(src=GEM / "study-a-wife-01.mp4", a=0.0, b=1.55, box=(320, 300, 400, 712), sharpen=0.5, made=_FLOW_LITE,
                   shows="close on his shoulder: a woman's hand pulls the phone out of his hand (from 1.75 s of the clip the phone vanishes "
                         "from her hand: left out)"),
    # The window keeps him from the knees up: in the full picture the face is a seventh of the width. Only the first
    # second of the clip: at 1.25 s the printed gap-toothed grin turns into a full set of white teeth.
    "a-mask": dict(src=GEM / "study-a-mask-03.mp4", a=0.0, b=1.0, box=(240, 60, 480, 854), sharpen=0.5,
                   made=_FLOW_LITE,
                   shows="the same kitchen, the man faces us in the grin mask, his own eyes in the eye opening, ski "
                         "boots on, and starts to lift a thermos in a small toast"),
    # B, one shot: the mask is already on at 0 s, the phone on the edge lights at 1.5 s, he looks at it 2 to 3.5 s,
    # back to the camera from 4 s.
    "b-tub": dict(src=GEM / "study-b-tub-01.mp4", a=0.0, b=8.5, sharpen=0.5,
                  made="AI-made by the store in Google's Gemini: a picture drawn from the store's own listing photo of "
                       "this face, then set moving (2026-11-28)",
                  shows="dusk, a ski condo hot tub in the snow: the grin mask settles it at the neck, his phone on the "
                        "edge lights up, he looks at it and grins back at us; a blue ice pack beside the phone"),
})
# Second wording (owner, 2026-11-28/29: "I only found C funny", then of A and B: "Can't we make it so that everyone
# can understand? Or at least our target audience?"). Same shots, new words: A becomes the "every trip has these
# four" list ending on the dad up since 4 (C's joke, the one the owner laughed at); B becomes a plain "me at 34
# when..." line. The first wording ("1 inch of new snow." / Pessimist, Optimist, My wife, Me since 40; and "4:15.
# The crew is still out there. I'm in the hot tub with ice on my left knee.") needed explaining.
# Third wording (owner "Yes", 2026-11-29, to the four fixes the cold reads of that day led to): A and B end on the
# grin's own photo (the face he wore), A drops the wife (not read), A and B say "ski mask" as the face appears (no
# reader saw a mask before the end), and B's crew asks "One more run?" (not every viewer knows "last chair") and he
# answers "Hard pass." (his grin read as "yes, let's go").
_THREE = "Every ski trip\nhas these three:"
FILMS["old-man-winter"] += [
    dict(name="study-a-snow-report", batch=29, idea="opening study, source A: clebmoran's label list (5.3M) moved to the "
         "people on every ski trip; the last is the dad up since 4, in his old man ski mask", line=f"{_THREE}\nThe hungover one",
         quiet=True, quiet_size=56, words=False, end_kit="balaclava_3pack_grin.png",
         pops=True, track="comical", hit=(2, 0), card=True, loop=True, end_shot="It's a ski mask.", end_beats=3,
         caption="Every trip has a dad who's been up since 4.",
         parts=[P("a-pess", 8, 0.0, line=f"{_THREE}\nThe hungover one"), P("a-boots", 5.5, 0.0, line=f"{_THREE}\nThe keen one"),
                P("a-mask", 1.6, 0.0, line=f"{_THREE}\nThe dad who's been up since 4,\nin his old man ski mask"),
                P("a-mask", 5, 0.70, line=f"{_THREE}\nThe dad who's been up since 4,\nin his old man ski mask", hold=True, soft=True)]),
    dict(name="study-b-hot-tub", batch=29, idea="opening study, source B: our proven age joke on a new first scene, a "
         "ski condo hot tub at dusk", line="Me at 34 in my old man\nski mask when the crew\ntexts 'one more run?'",
         words=False, loop=False, pops=True, track="comical", hit=(0, 5), card=True, end_shot="It's a ski mask.",
         end_beats=3, caption="The knee voted. The knee won.", end_kit="balaclava_3pack_grin.png",
         cards=[("Ski crew", "One more run?", 1.2, 4.8, 640)],
         parts=[P("b-tub", 15, 0.0, say="Hard pass.", after=7)]),
]
# C: two Gemini videos (2026-11-28) from the owner-approved car picture and the door picture.
_GEM_C = "AI-made by the store in Google's Gemini: a picture drawn from the store's own listing photo of this face, then set moving (2026-11-28)"
SCENES["old-man-winter"].update({
    "c-car": dict(src=GEM / "study-c-car-01.mp4", a=0.0, b=8.0, sharpen=0.5, made=_GEM_C,
                  shows="before dawn, the moustache mask at the wheel of a car with skis on the roof, lit by the "
                        "dashboard; the snow brightens as the headlights come on, he looks toward the house, then "
                        "lifts his right hand and taps the dashboard; his left hand stays on the wheel"),
    "c-door": dict(src=GEM / "study-c-door-01.mp4", a=0.0, b=3.0, sharpen=0.5,
                   made="AI-made by the store in Google's Gemini from its own picture (2026-11-28)",
                   shows="a teenager in helmet, goggles and gaiter hops down the step of a lit front door with skis and "
                         "poles in both arms (after 8.5 s of the clip a second pair of skis appears: left out)"),
})
FILMS["old-man-winter"].append(
    dict(name="study-c-dad-530", batch=29, idea="opening study, source C: built to be sent to one person, the dad who "
         "has everyone in the car at 5:30", line="My dad has had us in the car\nby 5:30 for every ski trip\nsince 1998.",
         quiet=True, quiet_size=56, words=False, loop=False, pops=True, track="comical", hit=(2, 2), card=True,
         end_shot="It's a ski mask.", end_beats=3, caption="Send this to whoever was always last to the car.",
         parts=[P("c-car", 7.5, 0.0), P("c-door", 5.5, 0.0), P("c-car", 5.8, 3.2)]))

# lift-unbox (brief experts/brands/old-man-winter/briefs/2026-11-29-lift-unbox.md, owner "yes" 2026-11-29): one cut,
# two lines. Every frame of each part read before it went in (pieces/lift-unbox-boys/3-shots.md). The tear stops at
# 4.96 s of its clip: from 5.00 s the mailer shows a patterned cloth, not the three faces. The faces are the still
# until their clip is made. Veo clips at 24 a second played at 30, no clip sound, no smooth (owner, 2026-11-21).
_GEM_LU = "AI-made by the store in Google's Gemini: a picture drawn from the store's own listing photo of these faces, then set moving (2026-11-29)"
SCENES["old-man-winter"].update({
    "lu-tear": dict(src=GEM / "lift-unbox-mailer-01.mp4", a=1.83, b=4.96, sharpen=0.5,
                    made="AI-made by the store in Google's Gemini from its own picture (2026-11-29)",
                    shows="from his own eyes on a chairlift over his knees: two black gloves hold a plain gray mailer "
                          "up, tear a strip off its top and pull it open (before 1.75 s of the clip the scene jumps "
                          "and from 5.00 s a patterned cloth shows inside: both left out)"),
    # a cut in on the three faces (box: a 9:16 window of the picture): the whole picture is the tear's own view,
    # and the check read that join as one shot that jumps
    # Moving since 2026-11-29 evening (owner "fix", on "the middle shot is a still picture"): the picture set moving
    # in Gemini, the same 9:16 window of it. Every frame 1.33 to 5.29 s read close up: three masks, two black gloves,
    # the prints unchanged; the gloves lift and shake the masks once, 2.00 to 2.50 s.
    "lu-faces": dict(src=GEM / "lift-unbox-faces-01.mp4", a=1.5, b=4.8, box=(156, 282, 450, 800), sharpen=0.5, made=_GEM_LU,
                     shows="the same knees and skis: the three faces, moustache, toothless grin and cigarette, held up "
                           "in two gloves and shaken once, the torn mailer by his leg"),
    "lu-buddy": dict(src=GEM / "lift-unbox-buddy-02.mp4", a=3.25, b=7.9, sharpen=0.5, made=_GEM_LU,
                     shows="side on, two men on the chair: he wears the moustache face under clear goggles and looks "
                           "ahead; his buddy in red looks at him, points at his face, turns away hunched, looks back"),
})
_LU = dict(batch=30, quiet=True, quiet_size=56, words=False, loop=False, pops=True, track="comical", hit=(2, 2),
           card=True, end_shot="It's a ski mask.", end_beats=3)
FILMS["old-man-winter"] += [
    dict(name="lift-unbox-boys", idea="EdgeLit's parcel opened on the lift, moved: the boys said wait till chair 4",
         line="the boys said don't open it\ntill we're on chair 4", caption="We were on chair 3.",
         parts=[P("lu-tear", 5.8, 0.0), P("lu-faces", 6, 0.0), P("lu-buddy", 8.4, 0.0, line="\n")], **_LU),
    dict(name="lift-unbox-wife", idea="EdgeLit's parcel opened on the lift, moved: his wife packed it",
         line="my wife packed this\nin my ski bag and said\ndon't open it on the lift",
         caption="I opened it on the lift.",
         parts=[P("lu-tear", 5.8, 0.0), P("lu-faces", 6, 0.0), P("lu-buddy", 8.4, 0.0, line="\n")], **_LU),
]

# Batch 31 (2026-11-29, experts/brands/old-man-winter/briefs/2026-11-29-show-the-work.md; owner "2. Yes" to showing
# the work with true numbers, then "yes" to the Day 1 idea): the hand selling as a film. The two screens are real:
# one screenshot of the brand's own Instagram messages, taken 2026-11-29 in the owner's Chrome, every other account's
# name and picture blurred, nothing else changed. The numbers in the lines were true when the screenshot was taken
# (5 messages sent, 1 refused by the receiver's settings, 0 replies about an hour later) and are read again on the
# day the film posts. No new footage, no credits. The first cuts held each screen still for 2.6 s; the owner, shown
# them: "Can you make them better?" So the screens now move (built by old-man-winter/stills/day-1-compose.py from
# the same screenshots: the message slides up to the link's picture, the inbox rows arrive one by one), each for
# 1.7 s, and cut a (a wide chairlift opening, the face small) is gone. b: one room, one man, from the first frame
# with his own face in his hand. c: the same man pulls the mask off first, and ends on his smile.
_DM = "a real screenshot of the store's own Instagram messages (2026-11-29), other accounts' names and pictures blurred"
_D1_CLIPS = REPO / "footage/day-1"
SCENES["old-man-winter"].update({
    "dm-sent-pan": dict(src=_D1_CLIPS / "dm-sent-pan.mp4", a=0, b=2.0, real=True,
                        label="", made=_DM,   # the clip carries its own label, above the screen
                        shows="the message the store sent a ski club slides up: the blue bubble, then the link's picture of a real buyer in the grin"),
    "dm-inbox-pop": dict(src=_D1_CLIPS / "dm-inbox-pop.mp4", a=0, b=2.0, real=True,
                         label="", made=_DM,
                         shows="five rows of the store's inbox arrive one by one, each ending on the store's own message: nobody has written back"),
})
_D1 = dict(batch=31, words=False, loop=False, pops=True, track="comical", ask="A",
           caption="Day 1. I messaged five ski crews. Nobody wrote back yet.",
           # the tool's own line for a real scene among AI ones names a seller's video; here the real part is the screens
           real_note="AI-made scenes. The two screens are real screenshots of our own messages, names covered.\n\n")
FILMS["old-man-winter"] += [
    dict(name="day-1-b", idea="drinkagapeenergy's Day 1 of building, moved: the old man sells his own face to ski crews, the count is real; it opens on him beside his own face",
         line="Day 1 of selling\nmy own face to ski crews", hit=(3, 2),
         parts=[P("beside-face", 4, 0.0), P("dm-sent-pan", 4, 0.0, line="Messaged 5 ski crews."),
                P("dm-inbox-pop", 4, 0.0, line="Replies so far: 0\nOne didn't even go through."),
                P("beside-face", 3, 1.7, line="10 crews this winter.\nWho is crew 1?"),
                P("beside-face", 4, 3.0, line="10 crews this winter.\nWho is crew 1?", hold=True, soft=True)], **_D1),
    dict(name="day-1-c", idea="the same film opening on an action: he pulls the mask off and it is his own face; it ends on his smile",
         line="Day 1 of selling\nmy own face to ski crews", hit=(0, 3),
         parts=[P("mask-off", 5, 0.7), P("dm-sent-pan", 4, 0.0, line="Messaged 5 ski crews."),
                P("dm-inbox-pop", 4, 0.0, line="Replies so far: 0\nOne didn't even go through."),
                P("smile", 5, 0.3, line="10 crews this winter.\nWho is crew 1?"),
                P("smile", 3, 2.43, line="10 crews this winter.\nWho is crew 1?", hold=True, soft=True)], **_D1),
]
# Batch 32 (2026-11-29; owner, asked "new films, or repost the best ones?": "both. make a smart integration to what we
# currently do"; brief experts/brands/old-man-winter/briefs/2026-11-29-winner-lines.md): new lines over the three
# opening scenes behind all 11 films past 1,000 views. Each is its source film (im-84, wtf-is, dont-send) with only
# the line and the caption changed, as batches 23 to 25; no credits. Each line is a caption template from ksltos's
# template Reels, read 2026-11-29 (the example's views as printed on his screen, in the brief).
_DAD2 = dict(batch=32, words=False, loop=False, pops=True, track="comical", hit=(1, 0))
_SHOP2 = dict(_SHOP, batch=32)
_BOX2 = dict(_BOX, batch=32)


def _dad2(name, idea, first, then, ask, caption):
    """A dad-on film whose line grows at the cut, as im-84: `first` over the pull on, `first` and `then` after it."""
    return dict(name=name, idea=idea, line=first, ask=ask, caption=caption,
                parts=[P("dad-on", 4, 0.0, line=first), P("dad-thermo", 12, 0.0, line=first + "\n" + then if then else first)],
                **_DAD2)


def _box2(name, idea, line, ask, caption, **more):
    return dict(name=name, idea=idea, line=line, ask=ask, caption=caption,
                parts=[P("box-fall", 8, 0.33), P("box-bridge", 8, 0.0), P("box-grab", 7, 0.6),
                       P("box-stretch", 5, 0.1), P("duo", 6, 1.6, punch=3)], **dict(_BOX2, **more))


def _shop2(name, idea, line, ask, caption):
    return dict(name=name, idea=idea, line=line, ask=ask, caption=caption,
                parts=[P("shop-laugh", 7, 0.0), P("tap", 5, 0.45)], **_SHOP2)


FILMS["old-man-winter"] += [
    _dad2("love-never", "'I said I love (action). I never said I am good at (action)' as an age admission",
          "I said I love skiing.", "I never said I'm still 25.", "A", "My knees filed a complaint on day one."),
    _dad2("stop-asking", "'Please stop asking me about (thing). I am a mermaid' with 84 as the answer",
          "Please stop asking me\nabout my knees.", "I am 84.", "B", "My knees are not up for discussion either."),
    _dad2("no-enemies", "'I have no enemies. Yes I do. (Thing)': the dad's one enemy is whoever touched the thermostat",
          "I have no enemies.", "Yes I do. Whoever touched\nthe thermostat.", "C", "I know it was one of you."),
    _dad2("born-old", "'Maybe I was just born to (action)?' as the old guy of the ski trip",
          "Maybe I was just born to be\nthe old guy on the ski trip?", "", "A", "Every crew needs one. I volunteered."),
    _dad2("keep-up", "'I'm just trying to (action) VS (thing)': keeping up with the 20 year olds against his back",
          "I'm just trying to keep up\nwith the 20 year olds", "VS my back", "B", "My back did not sign up for this trip."),
    _dad2("trip-needs", "'Basic human needs: 1. water 2. oxygen 3. (item)' as a ski trip list at his age",
          "Ski trip needs at my age:\n1. ibuprofen 2. first chair\n3. bed by 9", "", "C",
          "I was asleep before the hot tub filled up."),
    _dad2("not-the-problem", "'When money isn't the problem anymore. But (things) are' with the black diamonds and his knees",
          "When the black diamonds\naren't the problem anymore.", "But my knees are.", "A",
          "I can still ski it. I just can't stand up after."),
    _shop2("cant-take", "'Send this to someone you wanna go on a (item) date with' as the buddy you can't take anywhere",
           "Send this to the buddy\nyou can't take anywhere", "B", "We only went in for wax."),
    _shop2("happy-place", "'Don't rush me. This is my (place)' said for the buddy in the ski shop",
           "Don't rush my buddy.\nThis is his happy place.", "C", "I waited forty minutes. He bought one thing."),
    _shop2("designer-crazy", "'When the (person) goes crazy' with the one who designed the ski mask",
           "When the ski mask\ndesigner goes crazy", "A", "I did not see this coming."),
    _shop2("pop-in", "'Let's try this (place). The (place):' as popping into the ski shop with a buddy",
           "'Let's just pop into\nthe ski shop.' My buddy:", "B", "I should have waited in the car."),
    _shop2("no-goggles", "'No I don't want (thing)': he came for goggles and wants something else",
           "No I don't want\nnew goggles", "C", "I only needed goggles."),
    _shop2("world-of", "'In the world of (thing). (People):' as $300 ski jackets against the buddy",
           "In a world of $300\nski jackets. My buddy:", "A", "My buddy has his priorities straight."),
    _box2("love-language", "'The best love language' as a group order for the ski crew",
          "The best love language:\na group order for the crew", "B", "I never say it. I just order for everyone."),
    _box2("soul-craves", "'The life my soul craves' as the guys trip",
          "The guys trip\nmy soul craves", "C", "I ski with the same crew every year. New faces this time."),
    _box2("crew-ordered", "'What are they filming?!' as what the ski crew ordered",
          "What did the\nski crew order?!", "A", "I was not in that group chat. Now I know why."),
    _box2("obsessed-crew", "'why are you so obsessed with (item)?' asked about the ski crew",
          "'Why are you so obsessed\nwith your ski crew?'", "B", "My wife asks me this every December."),
    _box2("wont-make-happy", "'(Action) won't make you happy' as a group order for the crew",
          "'A group order won't\nmake the crew happy'", "C", "I have never seen my crew happier."),
    _box2("planner-crazy", "'When the (person) goes crazy' with the guy who plans the ski trip",
          "When the guy who plans\nthe ski trip goes crazy", "A", "I plan the trip. This year I planned more."),
]

# Batch 33 (2026-11-29 evening; owner "Yes" to "Shall I cut the seven?"; brief experts/brands/old-man-winter/briefs/
# 2026-11-29-winner-lines-2.md): seven more lines on the same three openings, for YouTube at 4 a day (its six Shorts
# past 1,000 views all open on these scenes). The same cuts as batch 32; the templates are from 8 more of ksltos's
# Reels, read the same evening.
_B33 = dict(batch=33)
FILMS["old-man-winter"] += [dict(f, **_B33) for f in [
    _dad2("old-guy-is-you", "'How life feels when the red flag is you' as the guys trip when the old guy is you",
          "How the guys trip feels", "when the old guy is you", "A", "I was asleep first three nights in a row."),
    _dad2("no-filter", "'No (thing) needed' as no filter: this is just 44",
          "No filter needed.", "This is just 44.", "B", "I checked twice. It is just my face now."),
    _dad2("little-hobby", "'Oh so (action) is your little hobby?' answered with the year he started",
          "'Oh so skiing is your\nlittle hobby?'", "Since 1998.", "C", "I have had the same boots since 2011."),
    _dad2("cops-knees", "'Can you call the cops on the (thing)?' with his own knees",
          "Can you call the cops on", "your own knees?", "A", "My knees quit at 2 pm on day one."),
    _box2("kidnap-crew", "'How to kidnap me:' as how to kidnap a ski crew: the box is the bait",
          "How to kidnap\na ski crew:", "B", "It took my crew four seconds to open it."),
    _box2("crew-not-chat", "'Be a traveler, not a tourist' as a crew, not a group chat",
          "Be a crew,\nnot a group chat", "C", "We talked about this trip for three years. This year we booked it."),
    _shop2("inner-voice", "'My inner voice when I see the (thing)' as the buddy saying just try it on",
           "My inner voice when my buddy\nsays 'just try it on':", "A", "I told him not to. He tried it on anyway."),
]]
# Batch 34 (2026-11-30; owner "Yes write brief", then "Yes"; brief experts/brands/old-man-winter/briefs/
# 2026-11-30-grandpa-chat.md): one film, a test of the views ceiling (research/findings/2026-11-30-q-0134.md). im-84's
# cut with one change: his buddies are in the first line, the idea of the film people sent most (gta-skip).
FILMS["old-man-winter"] += [dict(
    _dad2("grandpa-chat", "every ski crew has one: the buddy they call grandpa, told by him, on im-84's cut",
          "My buddies call me\ngrandpa.", "I'm 34. Not 84.", "B", "They are not wrong."), batch=34)]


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
    if spec.get("shape") == "square":
        w = h = min(iw, ih - top) // 2 * 2
    else:
        w = min(iw, (ih - top) * 9 // 16) // 2 * 2
        h = min(ih - top, w * 16 // 9) // 2 * 2
    return w, h, int((iw - w) * spec.get("fx", 0.5)), top + (ih - top - h) // 2, fps


def frames(spec, only=None):
    """The scene's frames as arrays, cropped to its window. only: a list of frame numbers to read (for --look)."""
    w, h, x, y, fps = window(spec)
    cut = f"crop={w}:{h}:{x}:{y}"
    if spec.get("width"):                   # a source its maker enlarged (a Vids export) is read at its own size
        w, h = spec["width"], round(h * spec["width"] / w / 2) * 2
        cut += f",scale={w}:{h}"
    n = round((spec["b"] - spec["a"]) * fps)
    step = 2 if fps > 45 else 1             # a 60 a second source gives every second picture
    for k in (only if only is not None else [0]):
        raw = subprocess.Popen([FF, "-loglevel", "error", "-ss", f"{max(0.0, spec['a'] + k * step / fps - 0.001):.4f}",
                                "-i", str(spec["src"]), "-frames:v", "1" if only is not None else str(n),
                                "-vf", cut, "-fps_mode", "passthrough", "-f", "rawvideo",
                                "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        i = 0
        while True:
            buf = raw.stdout.read(w * h * 3)
            if len(buf) < w * h * 3:
                break
            if i % step == 0:
                yield np.frombuffer(buf, np.uint8).reshape(h, w, 3)
            i += 1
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
    dev = device()
    net.eval().to(dev)

    def run(img):
        with torch.no_grad():
            x = torch.from_numpy(img.copy()).to(dev).permute(2, 0, 1).float().div(255).unsqueeze(0)
            return net(x).clamp(0, 1).squeeze(0).permute(1, 2, 0).mul(255).round().byte().cpu().numpy()
    return run


def device():
    """The graphics card when torch can use it (since 2026-11-15: the cu126 build, the last that keeps this GTX
    1050 Ti; torch.cuda.get_arch_list() must name sm_61), else the processor. Whole numbers stay 32 bit: this card
    has no fast 16 bit mode."""
    import torch
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


RIFE = REPO / "footage" / "models" / "rife-v4.26-flownet.pkl"
RIFE_URL = "https://huggingface.co/hzwer/RIFE/resolve/main/RIFEv4.26_0921.zip"     # its author's own page
RIFE_SHA = "45c7f74156704769dc9f85cfcaf8552e1e926f9399dcfa3a553dee88fac6f53f"      # of flownet.pkl inside the zip


def smoother():
    """The RIFE frame interpolation network, version 4.26 (IFNet_HDv3 from github.com/hzwer/Practical-RIFE, MIT
    licence, copyright 2021 hzwer), written out here so only its weights come from outside. Returns a function:
    two neighbouring frames and a point between them (0 to 1) in, the picture at that point out. It gives a 24 or
    25 a second source true 30 a second motion, where the tool used to play such a source a quarter faster."""
    import io
    import zipfile
    import torch
    import torch.nn as nn
    import torch.nn.functional as F
    if not RIFE.exists():
        RIFE.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(RIFE_URL, timeout=120).read())) as z:
            RIFE.write_bytes(z.read("RIFEv4.26_0921/flownet.pkl"))
    if hashlib.sha256(RIFE.read_bytes()).hexdigest() != RIFE_SHA:
        raise SystemExit(f"{RIFE} is not the file this code was written for: delete it and run again")

    def conv(i, o, stride):
        return nn.Sequential(nn.Conv2d(i, o, 3, stride, 1), nn.LeakyReLU(0.2, True))

    class Head(nn.Module):
        def __init__(self):
            super().__init__()
            self.cnn0, self.cnn1, self.cnn2 = nn.Conv2d(3, 16, 3, 2, 1), nn.Conv2d(16, 16, 3, 1, 1), nn.Conv2d(16, 16, 3, 1, 1)
            self.cnn3, self.relu = nn.ConvTranspose2d(16, 4, 4, 2, 1), nn.LeakyReLU(0.2, True)

        def forward(self, x):
            return self.cnn3(self.relu(self.cnn2(self.relu(self.cnn1(self.relu(self.cnn0(x)))))))

    class ResConv(nn.Module):
        def __init__(self, c):
            super().__init__()
            self.conv, self.beta, self.relu = nn.Conv2d(c, c, 3, 1, 1), nn.Parameter(torch.ones((1, c, 1, 1))), nn.LeakyReLU(0.2, True)

        def forward(self, x):
            return self.relu(self.conv(x) * self.beta + x)

    class Block(nn.Module):
        def __init__(self, i, c):
            super().__init__()
            self.conv0 = nn.Sequential(conv(i, c // 2, 2), conv(c // 2, c, 2))
            self.convblock = nn.Sequential(*[ResConv(c) for _ in range(8)])
            self.lastconv = nn.Sequential(nn.ConvTranspose2d(c, 4 * 13, 4, 2, 1), nn.PixelShuffle(2))

        def forward(self, x, flow, scale):
            x = F.interpolate(x, scale_factor=1 / scale, mode="bilinear", align_corners=False)
            if flow is not None:
                x = torch.cat((x, F.interpolate(flow, scale_factor=1 / scale, mode="bilinear", align_corners=False) / scale), 1)
            tmp = F.interpolate(self.lastconv(self.convblock(self.conv0(x))), scale_factor=scale, mode="bilinear", align_corners=False)
            return tmp[:, :4] * scale, tmp[:, 4:5], tmp[:, 5:]

    def warp(img, flow):
        h, w = flow.shape[2:]
        gx = torch.linspace(-1, 1, w, device=flow.device).view(1, 1, 1, w).expand(flow.shape[0], -1, h, -1)
        gy = torch.linspace(-1, 1, h, device=flow.device).view(1, 1, h, 1).expand(flow.shape[0], -1, -1, w)
        f = torch.cat([flow[:, 0:1] / ((w - 1) / 2), flow[:, 1:2] / ((h - 1) / 2)], 1)
        return F.grid_sample(img, (torch.cat([gx, gy], 1) + f).permute(0, 2, 3, 1), mode="bilinear", padding_mode="border", align_corners=True)

    class Net(nn.Module):
        def __init__(self):
            super().__init__()
            self.block0 = Block(7 + 8, 192)
            self.block1, self.block2, self.block3, self.block4 = (Block(8 + 4 + 8 + 8, c) for c in (128, 96, 64, 32))
            self.encode = Head()

        def forward(self, a, b, t):
            step = a[:, :1] * 0 + t
            f0, f1 = self.encode(a), self.encode(b)
            flow = mask = feat = None
            wa, wb = a, b
            for block, scale in zip((self.block0, self.block1, self.block2, self.block3, self.block4), (16, 8, 4, 2, 1)):
                if flow is None:
                    flow, mask, feat = block(torch.cat((a, b, f0, f1, step), 1), None, scale)
                else:
                    more, mask, feat = block(torch.cat((wa, wb, warp(f0, flow[:, :2]), warp(f1, flow[:, 2:4]), step, mask, feat), 1), flow, scale)
                    flow = flow + more
                wa, wb = warp(a, flow[:, :2]), warp(b, flow[:, 2:4])
            m = torch.sigmoid(mask)
            return wa * m + wb * (1 - m)

    net, dev = Net(), device()
    state = torch.load(RIFE, map_location="cpu", weights_only=True)    # weights_only: a tensor file, never code
    # the file also holds two parts used only in training (teacher, caltime): every part named here must load
    net.load_state_dict({k[7:]: v for k, v in state.items() if k.split(".")[1] not in ("teacher", "caltime")}, strict=True)
    net.eval().to(dev)

    def mid(a, b, t):
        h, w = a.shape[:2]
        ph, pw = -h % 128, -w % 128                    # the network wants sides that divide by 128
        with torch.no_grad():
            x, y = (F.pad(torch.from_numpy(f.copy()).to(dev).permute(2, 0, 1).float().div(255).unsqueeze(0), (0, pw, 0, ph))
                    for f in (a, b))
            return net(x, y, t)[0, :, :h, :w].clamp(0, 1).permute(1, 2, 0).mul(255).round().byte().cpu().numpy()
    return mid


def retime(shots, rate, to=FPS, mid=None):
    """Frames filmed at `rate` a second as frames at `to` a second, at the true speed: a frame that falls between
    two source frames is drawn by the interpolation network. Yields frames."""
    shots = list(shots)
    for k in range(int((len(shots) - 1) * to / rate) + 1):
        pos = k * rate / to
        i, t = int(pos + 1e-6), pos - int(pos + 1e-6)
        yield shots[i] if t < 0.02 or i + 1 >= len(shots) else mid(shots[i], shots[i + 1], t)


def to_screen(img, plain):
    """A frame 1080 wide (1920 tall, or 1080 for a square scene). plain: an ordinary enlargement with a light
    sharpen (clean sources)."""
    import cv2
    tall = W if img.shape[0] == img.shape[1] else H
    if img.shape[:2] == (tall, W):          # already the size of the screen (the stock clip): leave it alone
        return img
    out = cv2.resize(img, (W, tall), interpolation=cv2.INTER_LANCZOS4 if plain else cv2.INTER_AREA)
    if plain:
        out = cv2.addWeighted(out, 1.4, cv2.GaussianBlur(out, (0, 0), 1.2), -0.4, 0)
    return out


def scene_file(brand, name):
    return SCENE_DIR / brand / f"{name}.mp4"


# Gemini's visible mark: a white four point star laid at about 30% over every clip its app made, in the same place
# of the 1080 x 1920 scene (centre about 900, 1740). Instagram shows watermarked Reels less (experts/00_bets/METHOD.md,
# bet 4). Owner, 2026-11-21 ("apply the rest of the fixes 2 4 5"): the films take it out. The star's own strength,
# pixel by pixel, was measured on the dark duo clip (sparkle-alpha.png, 255 = fully white); taking it out is the
# blend run backwards, and the star's thin rim, where the sharpening left a halo, is filled from round it. Google's
# invisible mark and our own "AI-made scene" label and caption stay. The owner can turn the mark off for new clips
# in Gemini's own settings (Media Watermark, August 2026).
SPARK_BOX = (840, 1680, 960, 1800)


def spark_alpha():
    if not hasattr(spark_alpha, "a"):
        spark_alpha.a = np.asarray(Image.open(HERE / "sparkle-alpha.png"), np.float32) / 255
    return spark_alpha.a


# The scenes the star was seen in, frame by frame, 2026-11-21. A list and not a detector: by brightness or by shape a
# detector also picked box-stretch and real-9 (a real product photo), which have no star, and taking out a star that
# is not there draws a dark one. Clips made after the owner turns the mark off have none; one made before joins here.
SPARKED = {"bar", "duo", "grin", "grin-on", "home", "tap", "unpack"}


def unspark(pic):
    """The picture with Gemini's star taken out (see SPARK_BOX)."""
    import cv2
    a = spark_alpha()
    x0, y0, x1, y1 = SPARK_BOX
    out = pic.copy()
    box = np.clip((out[y0:y1, x0:x1].astype(np.float32) - a[..., None] * 255) / np.maximum(1 - a[..., None], 0.05), 0, 255)
    inner = cv2.erode((a > 0.22 * 0.96).astype(np.uint8), np.ones((3, 3), np.uint8))
    rim = cv2.dilate((a > 0.005).astype(np.uint8), np.ones((7, 7), np.uint8)) & (1 - inner)
    out[y0:y1, x0:x1] = cv2.inpaint(box.astype(np.uint8), rim, 3, cv2.INPAINT_TELEA)
    return out


def unmark(f, box, shade=(0, 75), reach=48):
    """A frame with a pale mark on a goggle strap painted out, inside the window box (x0, y0, x1, y1) of the frame.
    Why: the video tool draws a goggle maker's logo on the strap when a head turns, though the picture it started
    from has none, and another company's mark may not ride in a business's post. A pixel is part of the mark when
    it is pale and has the strap's own shade (grey levels `shade`, no colour: not dark wood, not skin) within
    `reach` rows both above and below it; so hair, sky or a window beside the strap are left alone, and they are
    never painted over even where they touch the mark. Keep the window off the lens and off the brows: a short
    highlight boxed in by the goggle frame would go too. Looked at frame by frame on the chairlift and the bar
    clips, 2026-11-15."""
    import cv2
    x0, y0, x1, y1 = box
    part = np.ascontiguousarray(f[y0:y1, x0:x1])
    gray = cv2.cvtColor(part, cv2.COLOR_RGB2GRAY)
    spread = part.max(axis=2).astype(np.int16) - part.min(axis=2)
    strap = ((gray >= shade[0]) & (gray < shade[1]) & (spread < 30)).astype(np.uint8)
    line = np.ones((reach + 1, 1), np.uint8)
    boxed = (cv2.dilate(strap, line, anchor=(0, reach)) > 0) & (cv2.dilate(strap, line, anchor=(0, 0)) > 0)
    pale = (gray > 130) & (spread < 45)
    n, lab, stats, _ = cv2.connectedComponentsWithStats((pale & boxed).astype(np.uint8), connectivity=8)
    mark = np.zeros(gray.shape, np.uint8)
    for k in range(1, n):
        x, y, w, h, area = stats[k]
        if 20 < area < 6000 and w <= 140 and h <= 70:
            mark[lab == k] = 1
    if not mark.any():
        return f
    mark = cv2.dilate(mark, np.ones((5, 5), np.uint8)) & ~(pale & (mark == 0)).astype(np.uint8)
    out = f.copy()
    out[y0:y1, x0:x1] = cv2.inpaint(part, mark, 4, cv2.INPAINT_TELEA)
    return out


def unique(shots):
    """The frames of a shot without the ones its source repeats."""
    last = None
    for f in shots:
        if last is None or np.abs(f.astype(np.int16) - last).mean() >= 0.4:
            last = f.astype(np.int16)
            yield f


def cut_scenes(look=False, only=()):
    """Write every scene that is missing or whose recipe changed (only: just those named). look: only a sheet of
    crops, nothing slow."""
    import cv2
    sharp = mid = None
    for brand, scenes in SCENES.items():
        tiles = []
        for name, spec in scenes.items():
            if only and name not in only:
                continue
            out = scene_file(brand, name)
            stamp = json.dumps({k: str(v) for k, v in spec.items()}, sort_keys=True)
            if "photo" in spec:
                fps, n = FPS, round(spec["seconds"] * FPS)
                still = Still(spec["photo"], 1.02, 1.09, 0.5, 0.42, spec["seconds"], box=spec.get("box"))

                def shots(only=None, still=still, spec=spec, n=n):
                    for k in (only if only is not None else range(n)):
                        if spec.get("punch"):       # lands large and settles in a fifth of a second, then drifts
                            still.z0 = still.z1 = 1.05 + 0.16 * (1 - ease(k / FPS / 0.2)) + 0.04 * k / FPS
                        yield still.at(0 if spec.get("punch") else k / FPS)
            else:
                fps = round(window(spec)[4])
                n = round((spec["b"] - spec["a"]) * fps) // (2 if fps > 45 else 1)
                shots = lambda only=None, spec=spec: frames(spec, only=only)
            if look:
                tiles.append((name, [f if "photo" in spec else to_screen(f, True) for f in shots([0, n // 2, n - 1])]))
                continue
            note = out.with_suffix(".json")
            if out.exists() and note.exists() and json.loads(note.read_text())["stamp"] == stamp:
                continue
            assert fps in (24, 30, 60), f"{name}: {fps} frames a second"   # ponytail: 24, 30 and 60 (halved) only
            if spec.get("sharpen") and sharp is None:
                sharp = sharpener()
            out.parent.mkdir(parents=True, exist_ok=True)
            tall = W if spec.get("shape") == "square" else H
            enc = subprocess.Popen([FF, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{tall}",
                                    "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "medium",
                                    "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
            moving = "photo" not in spec and not spec.get("still")
            seq = shots()
            if moving and not spec.get("drawn") and (not spec.get("smooth") or spec.get("repeats")):
                # a frame the source repeats would show as a stutter: leave it out (seller A repeats three; the gift
                # film is 24 pictures a second in a 30 a second file, so it loses one in five)
                seq = unique(seq)
            if spec.get("smooth"):
                # true speed: the source's own pictures, turned round if the recipe plays the shot backwards, then
                # drawn at 30 a second by the interpolation network. Without `smooth` a 24 a second source plays a
                # quarter faster, which is how the 27 films of 2026-11-15 were timed: their scenes stay that way.
                raw = list(seq)
                rate = fps / (2 if fps > 45 else 1) * len(raw) / n
                mid = mid or smoother()
                if spec.get("paint"):
                    raw = [unmark(f, spec["paint"], spec.get("shade", (0, 75))) for f in raw]
                if spec.get("reverse"):
                    raw.reverse()
                seq = retime(raw, rate, FPS, mid) if abs(rate - FPS) > 0.5 else raw
            elif spec.get("reverse"):            # backwards at the source's own pictures, a quarter fast as above
                seq = list(seq)[::-1]
            done = 0
            for f in seq:
                if "photo" not in spec:
                    k = spec.get("sharpen")      # True: the model's picture; a number: that share of it over a plain enlargement
                    big = to_screen(sharp(f), False) if k else None
                    f = big if k is True else cv2.addWeighted(to_screen(f, True), 1 - k, big, k, 0) if k else to_screen(f, True)
                if spec.get("still"):               # one picture held: land large, settle, then drift in
                    z = 1.0 + 0.10 * (1 - ease(done / FPS / 0.2)) + 0.05 * done / n
                    m = cv2.getRotationMatrix2D((f.shape[1] / 2, f.shape[0] * 0.45), 0, z)
                    f = cv2.warpAffine(f, m, (f.shape[1], f.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
                enc.stdin.write(f.tobytes())
                done += 1
                if done % 10 == 0:
                    print(f"  {name}: {done} frames", flush=True)
            enc.stdin.close()
            enc.wait()
            sound = bool(spec.get("sound")) and not spec.get("reverse")
            if sound:       # the shot's own sound (wind, a lift, a room), cut to the same seconds, for the film to lay under it
                subprocess.run([FF, "-y", "-loglevel", "error", "-ss", f"{spec['a']:.4f}", "-t", f"{spec['b'] - spec['a']:.4f}", "-i",
                                str(spec["src"]), "-vn", "-ac", "1", "-ar", str(SR), str(out.with_suffix(".wav"))], check=True)
            note.write_text(json.dumps({"stamp": stamp, "frames": done, "seconds": round(done / FPS, 3), "sound": sound}))
            print(f"{brand}/{name}: {done} frames, {done / FPS:.2f} s" + (" (sharpened)" if spec.get("sharpen") else "")
                  + (" (true speed)" if spec.get("smooth") else "") + (" (with its sound)" if sound else ""), flush=True)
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
    scene, pushing in slowly. Returns a function: the picture at a second. pops=True: the three masks land one
    after another in the first half second, each a fifth large and settling, because two cold readers of
    2026-11-15 called the card "abrupt" and "static"; from then on it is the same card."""
    import cv2
    from animatic import KIT, cut_out
    if film.get("end_photo"):
        # A real buyer's own photo in place of the studio photo (experts/brands/old-man-winter/proof.md, doubt 1: the
        # joke ends on the real thing; owner 2026-11-21, "Photos only for now"). It fills the screen, top kept: the face.
        ph = Image.open(SCENES[brand][film["end_photo"]]["photo"]).convert("RGB")
        k = max(W / ph.width, H / ph.height)
        ph = ph.resize((round(ph.width * k), round(ph.height * k)), Image.LANCZOS)
        ph = ph.crop(((ph.width - W) // 2, 0, (ph.width - W) // 2 + W, H))
        path = FILM_DIR / brand / f"{film['name']}-end.png"
        ph.save(path)
        return Still(path, 1.0, 1.05, 0.5, 0.42, 2.4).at
    last = last_clip.at(last_t)
    last = Image.fromarray(unspark(last) if getattr(last_clip, "spark", False) else last)
    if film.get("band"):                  # only the picture, not the white band, behind the masks
        last = last.crop((0, BAND, W, BAND + W)).resize((H, H), Image.LANCZOS).crop(((H - W) // 2, 0, (H + W) // 2, H))
    back = last.filter(ImageFilter.GaussianBlur(28))
    back = Image.blend(back, Image.new("RGB", (W, H), (0, 0, 0)), 0.45)
    # end_kit: one face's own studio photo in place of the three, for a film whose man wore that face (a cold reader
    # of 2026-11-29: the three opened on the moustache while he had worn the grin, "an extra beat" to match them)
    masks = cut_out(KIT / film.get("end_kit", "balaclava_3pack_hero.png")).resize((760, 760), Image.LANCZOS)
    x0, y0 = (W - 760) // 2, 250        # 760 at 250 (1000 at 360 until 2026-11-20): the words under it must clear Instagram's own buttons
    whole = back.copy()
    whole.paste(masks, (x0, y0), masks)
    path = FILM_DIR / brand / f"{film['name']}-end.png"
    whole.save(path)
    still = Still(path, 1.0, 1.05, 0.5, 0.42, 2.4)
    if not film.get("pops"):
        return still.at
    # the three masks as three pieces: the largest three patches of the cut-out, the top one first, then left to right
    n, lab, stats, _ = cv2.connectedComponentsWithStats((np.asarray(masks)[..., 3] > 60).astype(np.uint8))
    three = sorted(sorted(range(1, n), key=lambda k: -stats[k][4])[:ends(film)], key=lambda k: (stats[k][1] > 150, stats[k][0]))
    pieces = [(masks.crop((x, y, x + w, y + h)), x0 + x, y0 + y) for x, y, w, h, _ in (stats[k] for k in three)]

    def at(t):
        if t >= POP * (ends(film) - 1) + 0.16:
            return still.at(t)
        im = back.copy()
        for i, (piece, x, y) in enumerate(pieces):
            k = (t - POP * i) / 0.16
            if k > 0:
                z = 1 + 0.22 * (1 - ease(k))
                big = piece.resize((round(piece.width * z), round(piece.height * z)), Image.LANCZOS)
                im.paste(big, (x - (big.width - piece.width) // 2, y - (big.height - piece.height) // 2), big)
        m = cv2.getRotationMatrix2D((W * 0.5, H * 0.42), 0, 1.0 + 0.05 * t / 2.4)      # the same slow push as the card
        return cv2.warpAffine(np.asarray(im), m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return at


POP = 0.2       # seconds between the three masks landing at the end of a film with pops=True


def ends(film):
    """How many masks land at the end: one when the film ends on a single face's photo (end_kit)."""
    return 1 if film.get("end_kit") else 3


def quiet_words(over, rows, y=170, size=58):
    """Small clean words over a soft shade at the top, for a film made to look like a commercial (owner,
    2026-11-20: "I want it to look super high end"): one size, no hard edge round each letter. The first cut at 50
    and a lighter shade read faint on a pale sky."""
    shade = Image.new("L", (1, 520))
    shade.putdata([int(175 * (1 - k / 520) ** 1.4) for k in range(520)])
    top = Image.new("RGBA", (W, 520), (0, 0, 0, 255))
    top.putalpha(shade.resize((W, 520)))
    over.alpha_composite(top)
    words = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for i, row in enumerate(rows):
        caption(words, row, y + round(size * 1.3) * i, size=size, fill=(0, 0, 0), edge=False)
    over.alpha_composite(Image.merge("RGBA", (*words.split()[:3], words.split()[3].point(lambda a: a * 0.8)))
                         .filter(ImageFilter.GaussianBlur(5)))
    for i, row in enumerate(rows):
        caption(over, row, y + round(size * 1.3) * i, size=size, edge=False)


def phone_card(over, label, text, k, y=1140):
    """A plain phone notification drawn sharp by the machine (a video tool garbles writing on a screen): no app
    name, no logo; the small grey label above the words ("now", or who sent it). k from 0 to 1 is how far it has
    come in."""
    k = ease(k)
    if k <= 0:
        return
    cw, ch = max(640, round(ImageDraw.Draw(over).textlength(text, font=font("Inter-SemiBold.otf", 60))) + 110), 170
    x0, y0 = (W - cw) // 2, round(y + 40 * (1 - k))
    card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle((x0, y0 + 12, x0 + cw, y0 + ch + 12), 44, fill=(0, 0, 0, round(70 * k)))
    card = card.filter(ImageFilter.GaussianBlur(18))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle((x0, y0, x0 + cw, y0 + ch), 44, fill=(250, 250, 250, round(240 * k)))
    over.alpha_composite(card)
    caption(over, label, y0 + 30, size=34, fill=(130, 130, 130), name="Inter-Regular.otf", x=x0 + 52, edge=False, alpha=k)
    caption(over, text, y0 + 76, size=60, fill=(15, 15, 15), x=x0 + 52, edge=False, alpha=k)


def zoomed(pic, z, band):
    """The picture a little closer, around the face (band: only the square under the words)."""
    import cv2
    pic = pic.copy()
    part = pic[BAND:BAND + W] if band else pic
    h, w = part.shape[:2]
    part[:] = cv2.warpAffine(part, cv2.getRotationMatrix2D((w / 2, h * 0.42), 0, z), (w, h), flags=cv2.INTER_LINEAR,
                             borderMode=cv2.BORDER_REFLECT)
    return pic


def build(brand, film):
    """A film's frame function, its cut times, its length and where its music starts, with every cut on a beat;
    then the scenes' own sounds to lay under it (second in the film, file, second in the file, length) and its
    sound effects (second, name, volume)."""
    beat = beat_of(film)
    mark, parts, nat, fx, first = [0], [], [], [], None
    for p in film["parts"]:
        mark.append(mark[-1] + p["beats"])
    card = has_card(brand, film)
    if card:
        mark.append(mark[-1] + film.get("end_beats", 5))
    edge = [round(b * beat * FPS) for b in mark]                 # each cut as a whole frame
    # no card: the ask comes in with the last scene, at least 1.5 seconds before the end, never in the first third
    ask_from = max(min(edge[-2], edge[-1] - 45), edge[-1] // 3) / FPS
    for k, p in enumerate(film["parts"]):
        note = json.loads(scene_file(brand, p["scene"]).with_suffix(".json").read_text())
        start, n, t0 = round(p["at"] * FPS), edge[k + 1] - edge[k], edge[k] / FPS
        assert start + (1 if p["hold"] else n) <= note["frames"], \
            f"{film['name']}: {p['scene']} has {note['frames']} frames, the part wants {start} to {start + n}"
        if note.get("sound") and not p["hold"]:
            nat.append((t0, scene_file(brand, p["scene"]).with_suffix(".wav"), start / FPS, n / FPS, p.get("gain")))
        if k and film.get("whoosh"):
            fx.append((t0, "whoosh", 0.22))
        if p["say"]:
            fx.append((t0 + p["after"] * beat, "pop", 0.30))
        if p["hold"] or p["punch"] is not None:
            fx.append((t0 + (p["punch"] or 0) * beat, "boom", 0.55))
        clip = Clip(scene_file(brand, p["scene"]), start=start / FPS)
        # A scene file is already the screen's size at 30 a second, so it is read as it is. The reader's own rate
        # filter drops the last frame of a file read from its start (measured: 35 of 36), and a part that needs
        # that frame would then hold the one before it: a repeated frame, which the check caught in singles-real.
        clip.vf = "null"
        if film.get("band"):
            # a square picture under the words: a square scene gives all of itself, a tall scene its rows 150 to
            # 1230, a buyer's photo its rows 420 to 1500 (the face sits lower in those, and its mouth must be in)
            spec = SCENES[brand][p["scene"]]
            cut = "" if spec.get("shape") == "square" else f"crop={W}:{W}:0:{420 if 'photo' in spec else spec.get('row', 150)},"
            clip.vf = f"{cut}pad={W}:{H}:0:{BAND}:white"
        first = first or clip
        # the band layout's square stops above the star, so only a full frame picture needs it taken out
        spark = clip.spark = not film.get("band") and p["scene"] in SPARKED

        def draw(t, over, clip=clip, p=p, t0=t0, n=n, label=SCENES[brand][p["scene"]].get("label", "AI-made scene"), spark=spark):
            pic, z = clip.at(0 if p["hold"] else t), 1.0
            if spark:
                pic = unspark(pic)
            if p["hold"]:                 # a held frame drifts closer, so the freeze is never one frame repeated
                z = (1.0 if p["soft"] else 1.04) + 0.06 * t * FPS / n
            elif p["push"]:
                z += p["push"] * t * FPS / n
            if p["punch"] is not None and t >= p["punch"] * beat:
                z += 0.10 * math.exp(-(t - p["punch"] * beat) / 0.16)
            if z != 1.0:
                pic = zoomed(pic, z, film.get("band"))
            rows = (p["line"] or film["line"]).split("\n")
            # words=True: a second line lands word by word from its beat. The held line is whole from the very first
            # frame: landing it word by word left a first frame that read "POV: powder" (a cold reader, 2026-11-15).
            said = p["say"] and t >= p["after"] * beat and (1 + int((t - p["after"] * beat) / 0.08) if film.get("words") else 99)
            if film.get("band"):
                # the words sit in a white band above a square picture, as a meme page sets it: large, never on a face.
                # A film with a second line anywhere keeps that row free in every part, so the held line never jumps.
                y = BAND - 34 - 96 * (len(rows) + any(q["say"] for q in film["parts"]))
                for i, row in enumerate(rows):
                    caption(over, row, y + 96 * i, size=76, fill=(20, 20, 20), name="InterDisplay-Bold.otf", edge=False)
                if said:
                    caption(over, p["say"], y + 96 * len(rows), size=76, fill=(20, 20, 20), name="InterDisplay-Bold.otf", edge=False, upto=said)
                tag(over, label)
                return pic
            # phone notifications: (label, words, second in the film it comes in, second it leaves, row on screen)
            for who, text, cin, cout, cy in film.get("cards", []):
                phone_card(over, who, text, min((t0 + t - cin) / 0.18, (cout - t0 - t) / 0.12), cy)
            if film.get("quiet"):
                if any(rows):                 # a part with no words (a drawn phone screen) gets no shade either
                    quiet_words(over, rows, size=film.get("quiet_size", 58))
                tag(over, label)
                return pic
            for i, row in enumerate(rows):
                caption(over, row, 250 + 86 * i, size=66)
            if said:
                caption(over, p["say"], 262 + 86 * len(rows), size=62, upto=said)
            tag(over, label)
            return pic
        if not card:
            def draw(t, over, inner=draw, t0=t0):
                pic = inner(t, over)
                a = ease((t0 + t - ask_from) / 0.15)
                if a > 0:
                    rows, low = ask_of(brand, film)
                    if low:
                        caption(over, " ".join(rows), 1240, size=58, alpha=a)
                    else:
                        for i, row in enumerate(rows):
                            caption(over, row, 1120 + 92 * i, size=76, alpha=a)
                return pic
        parts.append((n / FPS, draw))
    if card:
        # loop=True: the masks at the end sit over the film's own first frame, blurred, so when the Reel starts again the
        # picture behind them comes into focus instead of jumping. The last frame is still the real product photo.
        still = ending(brand, film, first if film.get("loop") else clip, 0 if film.get("loop") or p["hold"] else (n - 1) / FPS)
        top, bottom = film.get("end", END)
        END_ASK = {"tiktok": TIKTOK_END_ASK, "youtube": YOUTUBE_END_ASK, "link": LINK_END_ASK}.get(film.get("copy")) \
            or globals()["END_ASK"].replace("MASK", film.get("word") or "MASK")

        def end(t, over):
            if film.get("end_photo"):
                # the words go where the held line sits, above the buyer's head: lower, they covered his face
                k = ease(t / 0.12)
                caption(over, top, 250, size=84, alpha=k)
                caption(over, bottom, 350, size=60, alpha=k)
                caption(over, END_ASK, 1206, size=62, alpha=k)
                tag(over, "A real buyer's own photo")
                return still(t)
            if film.get("end_shot"):
                # Owner, 2026-11-16 ("yes 3"): the real masks as the last shot of the joke, about a second, no brand
                # name and no selling line, with the punchline still on screen. The big Reels read that day never
                # end on a card, and our own readers said the card "reads as an ad". The real photo stays (goal 7).
                caption(over, film["end_shot"], 1060, size=84, alpha=ease(t / 0.12))
                caption(over, END_ASK, 1152, size=62, alpha=ease(t / 0.12))
                tag(over, "Real product photo")
                return still(t)
            masks = film.get("pops") and not film.get("end_photo")
            k = ease((t - (POP * (ends(film) - 1) + 0.1 if masks else 0)) / 0.12)     # the words wait for the last mask
            caption(over, top, 1030, size=84, alpha=k)
            caption(over, bottom, 1128, size=60, alpha=k)
            caption(over, END_ASK, 1206, size=62, alpha=k)
            tag(over, "A real buyer's own photo" if film.get("end_photo") else "Real product photo")
            return still(t)
        parts.append(((edge[-1] - edge[-2]) / FPS, end))
        if film.get("pops") and not film.get("end_photo"):
            fx += [(edge[-2] / FPS + POP * i, "pop", 0.22) for i in range(ends(film))]
        if nat and (film.get("track", "spring") is None or film.get("bare")):      # no music: the last scene's own sound carries on under the masks
            # end_sound names another scene for it, when the last one's sound holds an event (gta-waiter: the snow burst
            # would play a second time under the masks)
            bed = scene_file(brand, film["end_sound"]).with_suffix(".wav") if film.get("end_sound") else nat[-1][1]
            nat.append((edge[-2] / FPS, bed, 0.0, (edge[-1] - edge[-2]) / FPS, None))
    frame, starts, total = sequence(parts)
    hit = film["hit"] if isinstance(film["hit"], tuple) else (film["hit"], 0)
    fx += [(b * beat, name, vol) for b, name, vol in film.get("sfx", [])]
    return frame, starts, total, TRACKS[film.get("track") or "spring"]["hit"] - (mark[hit[0]] + hit[1]) * beat, nat, fx


def no_card(text):
    """The same words with the end card's masks taken out of the honesty line."""
    for a, b in ((" and the three masks at the end are real.", " are real."), ("; the three masks at the end are the real ones.", "."),
                 (" The three masks at the end are the real ones.", "")):
        text = text.replace(a, b)
    return text


def caption_of(brand, film):
    """The words that go under the post."""
    if not has_card(brand, film):
        return no_card(_caption_of(brand, film))
    return _caption_of(brand, film)


def _caption_of(brand, film):
    # a still is a buyer's photo only when it is not labelled an AI-made picture (2026-11-24: im-both, all Gemini
    # stills, came out "Nothing here is AI-made. Real buyers ... took these photos")
    scenes = [dict(s, photo=None) if s.get("label") == "AI-made picture" else s
              for s in (SCENES[brand][p["scene"]] for p in film["parts"])]
    photos, stock = sum(bool(s.get("photo")) for s in scenes), any(s.get("stock") for s in scenes)
    if all(s.get("photo") or s.get("real") for s in scenes):
        real = ALL_REAL_STOCK if stock else ALL_REAL_VIDEO if any(s.get("real") for s in scenes) else ALL_REAL
    elif stock and photos:
        real = "AI-made scenes. The chairlift clip is real stock video, the buyers' photos are real, and the three masks at the end are the real ones.\n\n"
    else:
        real = AI_WITH_STOCK if stock else REAL_WITH_BUYERS if photos == 2 else REAL_WITH_BUYERS.replace("two ", "") if photos else REAL_MASKS_ONLY
    if film.get("end_photo"):
        real = "AI-made scenes. The last picture is a real buyer's own photo of this mask.\n\n"
    if not all(s.get("photo") or s.get("real") for s in scenes) and any(s.get("real") and not s.get("stock") for s in scenes):
        real = real.replace("AI-made scenes.", "AI-made scenes, and one seller's own video of the real mask.")     # real-turn among AI scenes
    # a stock scene says what it is (what="ski clip"); without that it is the chairlift ride
    what = next((s.get("what", "chairlift clip") for s in scenes if s.get("stock")), "chairlift clip")
    if film.get("end_kit"):     # one face's photo at the end, not the three
        real = real.replace("The three masks at the end are the real ones.", "The mask at the end is the real one.")
    real = film.get("real_note") or real.replace("chairlift clip", what)     # a film with more than one stock clip says so
    return f"{film['caption']}\n\n{TAIL[brand]}{real}{PROOF.get(brand, '')}{film.get('tags', TAGS)}"


def selftest():
    """Problems with the recipes, as a list (empty: none). Every scene a film names exists, every film is 4 to 20
    seconds, and every word on screen or under the post passes the product's own bans and the store's."""
    sys.path.insert(0, str(REPO))
    import autonomy
    bad = []
    for brand, films in FILMS.items():
        record = json.loads((REPO / "product data/products" / f"{KEY[brand]}.json").read_text(encoding="utf-8"))
        if len({f["name"] for f in films}) != len(films):
            bad.append(f"{brand}: two films share a name")
        for f in films:
            if f.get("track", "spring") not in (None, *TRACKS):
                bad.append(f"{f['name']}: no track named {f['track']}")
                continue
            seconds = (sum(p["beats"] for p in f["parts"]) + (f.get("end_beats", 5) if has_card(brand, f) else 0)) * beat_of(f)
            if not 4 <= seconds <= 20:
                bad.append(f"{f['name']}: {seconds:.1f} s long (4 to 20 wanted)")
            # a sound effect the rules will reach for must be on disk, or the film would be quietly missing it
            want = {name for _, name, _ in f.get("sfx", [])} | ({"whoosh"} if f.get("whoosh") else set()) | \
                   ({"pop"} if f.get("pops") or any(p["say"] for p in f["parts"]) else set()) | \
                   ({"boom"} if any(p["hold"] or p["punch"] is not None for p in f["parts"]) else set())
            bad += [f"{f['name']}: no sound effect named {name} in reels/sfx" for name in sorted(want - set(SFX))]
            bad += [f"{f['name']}: no scene named {p['scene']}" for p in f["parts"] if p["scene"] not in SCENES[brand]]
            bad += [f"{f['name']}: {p['scene']} is square, so the film must be set in the band layout" for p in f["parts"]
                    if SCENES[brand].get(p["scene"], {}).get("shape") == "square" and not f.get("band")]
            lines = [f["line"], *(p["line"] for p in f["parts"] if p["line"])]
            most = 25 if f.get("band") else 30
            if max(len(row) for line in lines for row in line.split("\n")) > most:
                bad.append(f"{f['name']}: a row of the held line is over {most} letters, so it would be drawn small")
            if f.get("band") and max(line.count("\n") + 1 for line in lines) + any(p["say"] for p in f["parts"]) > 3:
                bad.append(f"{f['name']}: more than three rows of words do not fit in the band")
            for text in [*lines, *f.get("end", END), f.get("end_shot", ""), caption_of(brand, f), *(p["say"] for p in f["parts"] if p["say"])]:
                low = text.lower()
                bad += [f"{f['name']}: {w!r} is banned for this product" for w in record["honesty"]["banned"] if w.lower() in low]
                bad += [f"{f['name']}: {pat!r} is banned ({why})" for pat, why in autonomy.copy_violations(text, KEY[brand])
                        if pat != "repeated line"]
                bad += [f"{f['name']}: a dash in {text!r}" for dash in ("\u2013", "\u2014") if dash in text]
    return bad


def stage_tool():
    """pieces.py at the repo root: the piece stages (experts/CONTEXT.md)."""
    sys.path.insert(0, str(REPO))
    import pieces as p
    return p


def staged_problems(brand, film):
    """A film made after 2026-11-22 is cut only once its piece has passed stages 1 to 3 (experts/CONTEXT.md) and
    every shot it uses is listed in its 3-shots.md. Films made before are in before-stages.txt and cut as they are."""
    p = stage_tool()
    used = [SCENES[brand][x["scene"]].get("src") or SCENES[brand][x["scene"]].get("photo") for x in film["parts"]]
    return p.gate(brand, film["name"], 3) + p.unlisted(brand, film["name"], [u for u in used if u])


def make_films(only, bare=False, copy=None):
    """bare: the film with no music, only its scenes' own sound and the effects, cut on the same beat, written to
    <brand>/bare/ for a trending sound to be added in the Instagram or TikTok app (owner, 2026-11-20)."""
    problems = selftest()
    if problems:
        raise SystemExit("\n".join(problems))
    for brand, films in FILMS.items():
        rows = []
        (FILM_DIR / brand / ("bare" if bare else "")).mkdir(parents=True, exist_ok=True)
        for film in films:
            if bare:
                if film["name"] in only:
                    film = dict(film, bare=True)
                    mp4 = FILM_DIR / brand / "bare" / f"{film['name']}.mp4"
                    frame, starts, total, music_from, nat, fx = build(brand, film)
                    sound = Sound(total)
                    for at, wav, off, secs, gain in nat:
                        music(sound, wav, at=at, start=off, seconds=secs, fade_in=0.04, fade_out=0.10,
                              **(dict(vol=10 ** (gain / 20)) if gain is not None else dict(level=-21)))
                    for at, name, vol in fx:
                        music(sound, SFX[name], at=max(0.0, at - LEAD.get(name, 0)), vol=vol, fade_in=0.001, fade_out=0.03)
                    render(mp4, total, frame, sound, [round(0.1 + k * (total - 0.4) / 7, 2) for k in range(8)])
                    problems = check(mp4, cuts=starts[1:])
                    print("  " + ("; ".join(problems) if problems else "passes the check"), flush=True)
                continue
            mp4 = FILM_DIR / brand / f"{film['name']}.mp4"
            if copy:                        # TikTok's or YouTube's copy: the same cut and mix, the ask's words changed,
                if film["name"] not in only:    # its own folder
                    continue
                film = dict(film, copy=copy)
                (FILM_DIR / brand / copy).mkdir(exist_ok=True)
                mp4 = FILM_DIR / brand / copy / f"{film['name']}.mp4"
            if not only or film["name"] in only:
                staged = staged_problems(brand, film)
                if staged:
                    print(f"{film['name']}: NOT CUT, its stages 1 to 3 are not done (experts/CONTEXT.md): "
                          + "; ".join(staged), flush=True)
                    continue
                frame, starts, total, music_from, nat, fx = build(brand, film)
                sound, track = Sound(total), film.get("track", "spring")
                # The mix, by numbers (nobody here can hear it): music at an average of -23 dB (-20 until the owner found the films too loud, 2026-11-20); a scene's own sound 4
                # under it, or at -21 when the film has no music; effects by their volume. render() then sets the
                # whole film to the same loudness.
                if track:
                    music(sound, TRACKS[track]["file"], start=music_from, fade_in=0.15, fade_out=1.0, level=film.get("music", -23))
                for at, wav, off, secs, gain in nat:
                    music(sound, wav, at=at, start=off, seconds=secs, fade_in=0.04, fade_out=0.10,
                          **(dict(vol=10 ** (gain / 20)) if gain is not None else dict(level=film.get("nat", -27 if track else -21))))
                for at, name, vol in fx:
                    music(sound, SFX[name], at=max(0.0, at - LEAD.get(name, 0)), vol=vol, fade_in=0.001, fade_out=0.03)
                marks = sorted({0.1, *(s + 0.3 for s in starts[1:]), total - 0.3})
                while len(marks) < 8:                                   # eight frames a sheet: add the widest gap's middle
                    gap = max(range(len(marks) - 1), key=lambda i: marks[i + 1] - marks[i])
                    marks.insert(gap + 1, round((marks[gap] + marks[gap + 1]) / 2, 2))
                render(mp4, total, frame, sound, marks[:8])
                problems = check(mp4, cuts=starts[1:])
                print("  " + ("; ".join(problems) if problems else "passes the check"), flush=True)
                if copy:
                    continue
                mp4.with_suffix(".check.json").write_text(json.dumps({"problems": problems, "seconds": round(total, 2),
                                                                      "mb": round(mp4.stat().st_size / 1e6, 2)}))
                stage_tool().write_cut(brand, film["name"], "brand/reels/machine.py", mp4, problems,
                                   f"{total:.2f} s, {mp4.stat().st_size / 1e6:.2f} MB")
            if mp4.exists() and mp4.with_suffix(".check.json").exists():   # not a film another run is still writing
                rows.append((film, mp4, json.loads(mp4.with_suffix(".check.json").read_text())))
        for batch in sorted({film.get("batch", 1) for film, _, _ in rows}):
            batch_sheet(brand, batch, [r for r in rows if r[0].get("batch", 1) == batch])


def batch_sheet(brand, batch, rows):
    """One picture of a whole batch for the owner's eye: six frames of each film, its line and its check."""
    tw, th, pad = 216, 384, 6
    sheet = Image.new("RGB", (6 * (tw + pad) + 470, len(rows) * (th + 34) + pad), "white")
    d = ImageDraw.Draw(sheet)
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
        said = " / ".join([film["line"], *(p["line"] for p in film["parts"] if p["line"])]).replace("\n", " ")
        words = [said.encode("ascii", "ignore").decode().strip(), "", "Tests: " + film["idea"]]
        for i, line in enumerate(wrap(d, "\n".join(words), font("Inter-Regular.otf", 22), 440)):
            d.text((x, y + 30 + i * 30), line, font=font("Inter-Regular.otf", 22), fill="black")
    out = HERE / brand / f"batch-{batch}-sheet.jpg"
    sheet.save(out, quality=86)
    print(out)


def read_sheets(only):
    """What a cold reader gets: the film as time-stamped frames, nothing else. A reader is an AI model with no word of
    context, so this catches a film nobody can follow; it does not predict a hit (docs/reel-study-2026-11-14.md)."""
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


def look(path, rate=4.0, x=None, y=0, bw=0, bh=0, cols=8, tw=200):
    """Any video file as sheets of time-stamped frames, written beside it: how a new clip is watched frame by
    frame before a second of it goes into a scene. Prints the file's size, rate and whether it carries sound.
    x, y, bw, bh: only that window of the picture, drawn large (sheets named -close-). Why: on 2026-11-16 the fall
    clip closed and then opened the mask's printed mouth, and on the whole-frame sheets the face was too small
    to show it. Every new clip's faces are now looked at this way, a quarter second apart."""
    path = REPO / path if not os.path.isabs(path) else type(REPO)(path)
    e = subprocess.run([FF, "-i", str(path)], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    print("\n".join(line.strip() for line in e.splitlines() if re.search(r"Duration|Stream", line)))
    w, h = map(int, re.search(r"Video:.*?, (\d+)x(\d+)", e).groups())
    hh, mm, ss = re.search(r"Duration: (\d+):(\d+):([\d.]+)", e).groups()
    cut = ""
    if x is not None:
        cut, w, h, tw = f"crop={int(bw)}:{int(bh)}:{int(x)}:{int(y)},", bw, bh, 256
    seconds, th = int(hh) * 3600 + int(mm) * 60 + float(ss), round(tw * h / w)
    times = [k / rate for k in range(int(seconds * rate) + 1) if k / rate < seconds - 0.02]
    for s in range(0, len(times), cols * 4):
        part = times[s:s + cols * 4]
        sheet = Image.new("RGB", (cols * (tw + 4) + 4, -(-len(part) // cols) * (th + 22) + 4), "white")
        d = ImageDraw.Draw(sheet)
        for i, at in enumerate(part):
            raw = subprocess.run([FF, "-loglevel", "error", "-ss", f"{at:.3f}", "-i", str(path), "-frames:v", "1", "-vf",
                                  f"{cut}scale={tw}:{th}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            if len(raw) == tw * th * 3:
                px, py = 4 + (i % cols) * (tw + 4), 4 + (i // cols) * (th + 22)
                sheet.paste(Image.frombytes("RGB", (tw, th), raw), (px, py + 20))
                d.text((px + 2, py), f"{at:.2f}", font=font("Inter-SemiBold.otf", 16), fill="black")
        out = path.with_name(f"{path.stem}-{'close' if cut else 'look'}-{s // (cols * 4) + 1}.jpg")
        sheet.save(out, quality=82)
        print(out)


if __name__ == "__main__":
    verb = sys.argv[1] if len(sys.argv) > 1 else ""
    if verb == "look":
        look(sys.argv[2], *map(float, sys.argv[3:8]))
    elif verb == "scenes":
        cut_scenes(look="--look" in sys.argv, only=[a for a in sys.argv[2:] if not a.startswith("--")])
    elif verb == "films":
        make_films([a for a in sys.argv[2:] if not a.startswith("--")], bare="--bare" in sys.argv,
                   copy=next((c for c in ("tiktok", "youtube", "link") if "--" + c in sys.argv), None))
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
