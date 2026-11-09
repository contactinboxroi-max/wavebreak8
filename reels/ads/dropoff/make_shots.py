"""Animate the chosen start pictures of "The drop-off" (frames/, picked 2026-11-09). Silent shots on Kling 3 Pro
($0.560 per 5 s, sound off); spoken shots on Seedance 2.5 image-to-video at 720p with its own audio (about $2.31 per 5 s),
because it lip-syncs. Voices are described the same way in every prompt so they stay the same (PJ Ace's tip), and
"no music" keeps the score ours (Wedding 01). Every take's price is checked free first (higgsfield_video.run).

    python reels/ads/dropoff/make_shots.py [shot ...] [--take N]
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
import higgsfield_video as HV  # noqa: E402

D = Path(__file__).parent
DAD_VOICE = "the man's voice: quiet, low, slightly gravelly American man in his mid-50s, a little awkward"
GIRL_VOICE = "the young woman's voice: warm, light American woman in her early 20s, gently teasing"
LOOK = ("Realistic, handheld phone camera with a slow gentle drift, natural motion, small real movements, no sudden "
        "changes, faces stay exactly the same as in the picture, nothing new appears, no text. ")
KLING = "kling-video/v3.0/pro/image-to-video"
SEED = "bytedance/seedance-2.5/image-to-video"
SHOTS = {
    "s1_truck": (KLING, "f1_truck_1", LOOK + "The man sits still at the wheel of his parked truck, engine off, breathing, "
                 "his thumbs move a little on the wheel, he looks up at the building and back down. Very slow push in."),
    "s2_stairs": (SEED, "f2_stairs_1", LOOK + "The man carries the cardboard box up two steps, a little out of breath. The "
                  "young woman behind him laughs softly and says: \"Dad, I've got it.\" He keeps going. "
                  f"{GIRL_VOICE}. Sound of footsteps on carpeted stairs, no music."),
    "s3_door": (SEED, "f3_door_2", LOOK + "In the hallway the man rubs the back of his neck and says quietly: \"Call if you "
                "need anything.\" The young woman smiles and answers: \"I'll be fine, Dad.\" "
                f"{DAD_VOICE}; {GIRL_VOICE}. Quiet hallway room tone, no music."),
    "s4_glovebox": (KLING, "f4_glovebox_1", LOOK + "The man slowly lifts the glovebox lid fully open and looks at the small "
                    "black box inside, then reaches toward it. The box stays exactly as it is."),
    "s5_doormat": (KLING, "f5_doormat_2", LOOK + "The small black box rests still on the doormat. Down the hallway the man "
                   "walks away toward the stairs at a normal pace and turns the corner. Static camera."),
    "s6_reading": (KLING, "f6_reading_1", LOOK + "The young woman reads the card in her hands; her eyes fill with tears, she "
                   "blinks, presses her lips together and lets out a small breath. The card's back stays toward the camera."),
    "s7_phone": (SEED, "f7_phone_1", LOOK + "The phone on the seat buzzes and lights up. The man picks it up, smiles, holds "
                 f"it to his ear and says softly: \"Hey, kiddo.\" {DAD_VOICE}. Quiet truck cab, phone buzz, no music."),
}


def main(names, take=1):
    out = D / "shots"
    out.mkdir(exist_ok=True)
    for name in names or SHOTS:
        model, frame, prompt = SHOTS[name]
        args = {"prompt": prompt, "duration": 5}
        if model == SEED:
            args.update(resolution="720p", aspect_ratio="9:16", generate_audio=True)
            cap = 2.6
        else:
            args.update(sound="off")
            cap = 0.7
        HV.run(model, args, str(out / f"{name}_t{take}.mp4"), image=str(D / "frames" / f"{frame}.png"), max_usd=cap)


if __name__ == "__main__":
    a = sys.argv[1:]
    take = int(a[a.index("--take") + 1]) if "--take" in a else 1
    main([x for x in a if not x.startswith("--") and not x.isdigit()], take)
