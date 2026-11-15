"""The Reel machine (owner, 2026-11-15: "find a way to make it repeatable ... a lot of videos, some similar, some
different, explore different concepts and ideas, all free and high quality. not slop"). The whole method, the
rules a film must pass and the record of what was posted: docs/reel-machine.md.

Three steps, each a command. Nothing here posts anything.

    python brand/reels/machine.py scenes [--look] [name ...]   cut, clean and sharpen every scene not yet in
                                                    footage/scenes/, or only those named (--look: only a sheet
                                                    of each scene's crop, in seconds)
    python brand/reels/machine.py films [name ...]  render the films (all, or those named) into footage/reels/,
                                                    check each one, write brand/reels/<brand>/batch-<n>-sheet.jpg
    python brand/reels/machine.py check <film.mp4>  the technical check alone
    python brand/reels/machine.py read [name ...]   a sheet of time-stamped frames of each film (4 a second for
                                                    5 seconds, then 2 a second), for a fresh reader's cold read
    python brand/reels/machine.py selftest          every recipe can be built and every word may be said (the
                                                    product's own bans, the store's bans, no dash); films runs it first

A SCENE is one unbroken shot, cut out of a source film once: the part of the picture that fills a phone screen
(or a square of it, for the band layout), any caption strip someone else burned in left outside the crop, every
frame kept but the ones the source repeats (a 24 a second source plays a quarter faster at 30, so no frame is
doubled; a 60 a second source gives every second frame), written 1080 x 1920 or 1080 x 1080. A small or squeezed source is sharpened by the
free Real-ESRGAN model (weights only, fetched once from its makers' GitHub release and checked by fingerprint; the
network is written out below, so no outside program runs). That costs about 5 seconds a frame on this computer's
processor, once: the scene file is kept in footage/scenes/ (not in git, rebuilt by this command).

A FILM is a recipe: one idea, a line held on screen (over the picture, or in a white band above a square picture),
a list of scenes with their length in beats of the music, real buyers' photos where the recipe has them, and the
three real masks at the end (charter goal 7: a post that shows an AI-made product ends
on the real photo; the owner's approved ending, reels/ads/balaclava-3pack/animatic.py). Every cut lands on a beat, and the film's
strongest moment is put on the track's big hit. After the render the film is checked (studio.check): no repeated
frame, no jump that is not a planned cut, 4 to 20 seconds, under 10 MB (the limit of Instagram's web upload).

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
BAND = 470      # the row where the square picture starts in the band layout; the words sit above it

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
REAL_VIDEO = "real phone footage from a seller's listing video (the mask worn in an office; maker not known)"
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
# corner while the scene is on (without one: "AI-made scene"). shape="square": keep a square of the source, for a
# square or wide film; such a scene only goes in a film set in the band layout. real: not AI-made. still: the
# source shot is one picture held (film H is nine of them), so every frame is kept and the scene is given a push.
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


def P(scene, beats, at=0.0, say=None, after=0, line=None):
    """One part of a film: a scene, its length in beats, where in the scene it starts (seconds), a second line of
    words that appears `after` that many beats, and its own held line when the film's line changes with the shot."""
    return dict(scene=scene, beats=beats, at=at, say=say, after=after, line=line)


GRIN, EYES, CRY, TREE, SHOCK, FISH = "\U0001F602", "\U0001F440", "\U0001F62D", "\U0001F384", "\U0001F633", "\U0001F41F"
END = ("Three faces.", "One for you, two for your crew.")       # the owner's approved closing line
KEY = {"old-man-winter": "funny-face-balaclava-3pack"}          # brand -> the product record whose bans bind its words
# What every caption of a brand ends on: its line, that the film is AI-made (the mask page's own wording), hashtags.
TAIL = {"old-man-winter": "Grumpy old man ski masks. One for you, two for your crew.\n\n"}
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
             hit=(3, 5), caption="The gift nobody sees coming. For Christmas, order by December 2.",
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
             caption="So you got him this. For Christmas, order by December 2.",
             parts=[P("gift-puzzled", 2), P("gift-opens", 5, 0.1, "so get him this"),
                    P("gift-board", 4, 0.3, "he will wear it all trip"), P("gift-crew", 5, 0.6, "then the crew wants one")]),
        dict(name="gift-nobody", batch=4, idea="the same story under the mask page's own line (pair with gift-story)",
             line=f"The gift nobody\nsees coming {TREE}", hit=(1, 3), tags=GIFT_TAGS,
             caption="For Christmas, order by December 2.",
             parts=[P("gift-puzzled", 2), P("gift-opens", 5, 0.1, "so get him this"),
                    P("gift-board", 4, 0.3, "he will wear it all trip"), P("gift-crew", 5, 0.6, "then the crew wants one")]),
        dict(name="crew-laughs", batch=4, band=True, idea="the share line on the shots where his friends are laughing",
             line="Send this to the friend\nwho wears it all trip", hit=4, end=LOCAL_END, end_beats=4,
             caption="You know exactly who this is for.",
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
             caption="The gift nobody sees coming. For Christmas, order by December 2.",
             parts=[P("unbox-walk", 3, 0.2), P("unbox-bag", 2), P("unbox-pull", 2, 0, "3 faces in the pack"),
                    P("grin-wave", 4, 0, "so you wear it"), P("grin-car", 2, 0, "everywhere"), *proof("buyer-grin")]),
        dict(name="husband", batch=5, band=True, idea="the same shots as a warning to the one who gives it (pair with pov-wife)",
             line=f"Do not buy\nyour husband this {TREE}", hit=3, tags=GIFT_TAGS,
             caption="The gift nobody sees coming. For Christmas, order by December 2.",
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
    if spec.get("shape") == "square":
        w = h = min(iw, ih - top) // 2 * 2
    else:
        w = min(iw, (ih - top) * 9 // 16) // 2 * 2
        h = min(ih - top, w * 16 // 9) // 2 * 2
    return w, h, int((iw - w) * spec.get("fx", 0.5)), top + (ih - top - h) // 2, fps


def frames(spec, only=None):
    """The scene's frames as arrays, cropped to its window. only: a list of frame numbers to read (for --look)."""
    w, h, x, y, fps = window(spec)
    n = round((spec["b"] - spec["a"]) * fps)
    step = 2 if fps > 45 else 1             # a 60 a second source gives every second picture
    for k in (only if only is not None else [0]):
        raw = subprocess.Popen([FF, "-loglevel", "error", "-ss", f"{max(0.0, spec['a'] + k * step / fps - 0.001):.4f}",
                                "-i", str(spec["src"]), "-frames:v", "1" if only is not None else str(n),
                                "-vf", f"crop={w}:{h}:{x}:{y}", "-fps_mode", "passthrough", "-f", "rawvideo",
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
    net.eval()

    def run(img):
        with torch.no_grad():
            x = torch.from_numpy(img.copy()).permute(2, 0, 1).float().div(255).unsqueeze(0)
            return net(x).clamp(0, 1).squeeze(0).permute(1, 2, 0).mul(255).round().byte().numpy()
    return run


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


def cut_scenes(look=False, only=()):
    """Write every scene that is missing or whose recipe changed (only: just those named). look: only a sheet of
    crops, nothing slow."""
    sharp = None
    for brand, scenes in SCENES.items():
        tiles = []
        for name, spec in scenes.items():
            if only and name not in only:
                continue
            out = scene_file(brand, name)
            stamp = json.dumps({k: str(v) for k, v in spec.items()}, sort_keys=True)
            if "photo" in spec:
                fps, n = FPS, round(spec["seconds"] * FPS)
                still = Still(spec["photo"], 1.02, 1.09, 0.5, 0.42, spec["seconds"])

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
            done, last = 0, None
            for f in shots():
                # a frame the source repeats would show as a stutter: leave it out (seller A repeats three; the gift
                # film is 24 pictures a second in a 30 a second file, so it loses one in five and plays a fifth faster)
                moving = "photo" not in spec and not spec.get("still")
                if moving and last is not None and np.abs(f.astype(np.int16) - last).mean() < 0.4:
                    continue
                last = f.astype(np.int16)
                f = f if "photo" in spec else to_screen(sharp(f), False) if spec.get("sharpen") else to_screen(f, True)
                if spec.get("still"):               # one picture held: land large, settle, then drift in
                    import cv2
                    z = 1.0 + 0.10 * (1 - ease(done / FPS / 0.2)) + 0.05 * done / n
                    m = cv2.getRotationMatrix2D((f.shape[1] / 2, f.shape[0] * 0.45), 0, z)
                    f = cv2.warpAffine(f, m, (f.shape[1], f.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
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
    last = Image.fromarray(last_clip.at(last_t))
    if film.get("band"):                  # only the picture, not the white band, behind the masks
        last = last.crop((0, BAND, W, BAND + W)).resize((H, H), Image.LANCZOS).crop(((H - W) // 2, 0, (H + W) // 2, H))
    back = last.filter(ImageFilter.GaussianBlur(28))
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
        # A scene file is already the screen's size at 30 a second, so it is read as it is. The reader's own rate
        # filter drops the last frame of a file read from its start (measured: 35 of 36), and a part that needs
        # that frame would then hold the one before it: a repeated frame, which the check caught in singles-real.
        clip.vf = "null"
        if film.get("band"):
            # a square picture under the words: a square scene gives all of itself, a tall scene its rows 150 to
            # 1230, a buyer's photo its rows 420 to 1500 (the face sits lower in those, and its mouth must be in)
            spec = SCENES[brand][p["scene"]]
            cut = "" if spec.get("shape") == "square" else f"crop={W}:{W}:0:{420 if 'photo' in spec else 150},"
            clip.vf = f"{cut}pad={W}:{H}:0:{BAND}:white"

        def draw(t, over, clip=clip, p=p, label=SCENES[brand][p["scene"]].get("label", "AI-made scene")):
            rows = (p["line"] or film["line"]).split("\n")
            if film.get("band"):
                # the words sit in a white band above a square picture, as a meme page sets it: large, never on a face.
                # A film with a second line anywhere keeps that row free in every part, so the held line never jumps.
                y = BAND - 34 - 96 * (len(rows) + any(q["say"] for q in film["parts"]))
                for i, row in enumerate(rows + ([p["say"]] if p["say"] and t >= p["after"] * BEAT else [])):
                    caption(over, row, y + 96 * i, size=76, fill=(20, 20, 20), name="InterDisplay-Bold.otf", edge=False)
                tag(over, label, y=BAND + W - 60)
                return clip.at(t)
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
    scenes = [SCENES[brand][p["scene"]] for p in film["parts"]]
    photos, stock = [bool(s.get("photo")) for s in scenes], any(s.get("stock") for s in scenes)
    if all(s.get("photo") or s.get("real") for s in scenes):
        real = ALL_REAL_STOCK if stock else ALL_REAL_VIDEO if any(s.get("real") for s in scenes) else ALL_REAL
    else:
        assert not (stock and any(photos)), f"{film['name']}: no caption ending yet for stock video, AI scenes and photos together"
        real = AI_WITH_STOCK if stock else REAL_WITH_BUYERS if any(photos) else REAL_MASKS_ONLY
    return f"{film['caption']}\n\n{TAIL[brand]}{real}{film.get('tags', TAGS)}"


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
            seconds = (sum(p["beats"] for p in f["parts"]) + f.get("end_beats", 5)) * BEAT
            if not 4 <= seconds <= 20:
                bad.append(f"{f['name']}: {seconds:.1f} s long (4 to 20 wanted)")
            bad += [f"{f['name']}: no scene named {p['scene']}" for p in f["parts"] if p["scene"] not in SCENES[brand]]
            bad += [f"{f['name']}: {p['scene']} is square, so the film must be set in the band layout" for p in f["parts"]
                    if SCENES[brand].get(p["scene"], {}).get("shape") == "square" and not f.get("band")]
            lines = [f["line"], *(p["line"] for p in f["parts"] if p["line"])]
            most = 25 if f.get("band") else 30
            if max(len(row) for line in lines for row in line.split("\n")) > most:
                bad.append(f"{f['name']}: a row of the held line is over {most} letters, so it would be drawn small")
            if f.get("band") and max(line.count("\n") + 1 for line in lines) + any(p["say"] for p in f["parts"]) > 3:
                bad.append(f"{f['name']}: more than three rows of words do not fit in the band")
            for text in [*lines, *f.get("end", END), caption_of(brand, f), *(p["say"] for p in f["parts"] if p["say"])]:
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
        for batch in sorted({film.get("batch", 1) for film, _, _ in rows}):
            batch_sheet(brand, batch, [r for r in rows if r[0].get("batch", 1) == batch])


def batch_sheet(brand, batch, rows):
    """One picture of a whole batch for the owner's eye: six frames of each film, its line and its check."""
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
        cut_scenes(look="--look" in sys.argv, only=[a for a in sys.argv[2:] if not a.startswith("--")])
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
