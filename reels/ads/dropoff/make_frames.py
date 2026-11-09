"""Start pictures for "The drop-off" (docs/black-card-two-scripts-2026-11-09.md, Script 2; owner "Real people first",
cast "Dad 4, Daughter 2", 2026-11-09). Each shot is made with Grok Imagine 2 (Higgsfield) from both character sheets,
which kept the faces where Soul 2's image-to-image did not. One style line on every prompt keeps one look across shots.

    python reels/ads/dropoff/make_frames.py [shot ...]      2 options per shot, about $0.07 each (free estimate first)

The product rule (charter goal 7, product file): in AI shots the box is small and plain black, never opened on camera
and never with readable words; the card is only read on the real listing photo.
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
import higgsfield_video as HV  # noqa: E402

D = Path(__file__).parent
STYLE = ("Vertical 9:16 frame. Looks like a still from a small American indie film shot on a phone: natural mixed light, "
         "soft film grain, shallow depth of field, muted true-to-life colors, real skin texture with pores, not retouched, "
         "ordinary lived-in places. No text, no logos, no lettering anywhere. ")
MAN = "The man is exactly the man in the reference (same face, stubble, tan cap, navy flannel shirt). "
WOMAN = "The young woman is exactly the woman in the reference (same face, freckles, claw clip, silver hoops, plain grey hoodie). "
BOTH = ("The man is exactly the man in the first reference (same face, stubble, tan cap, navy flannel shirt); the young woman is "
        "exactly the woman in the second reference (same face, freckles, claw clip, silver hoops, plain grey hoodie). ")
# Who is in each shot. Given both sheets, Grok put both people in every shot (2026-11-09), so a one-person shot gets one
# sheet and says the other person is not there.
WHO = {"f1_truck": "dad", "f2_stairs": "both", "f3_door": "both", "f4_glovebox": "dad", "f5_doormat": "dad",
       "f6_reading": "girl", "f7_phone": "dad"}
SHOTS = {
    "f1_truck": "Close-up through the driver's open window: the man sits in his parked old pickup truck at dusk outside a "
                "three-story brick apartment building, engine off, both hands resting on the steering wheel, looking ahead, "
                "not leaving. Warm streetlight on one side of his face.",
    "f2_stairs": "Inside a narrow apartment stairwell with worn carpet: the man carries a large cardboard moving box up the "
                 "stairs, slightly out of breath; the young woman stands two steps above him reaching for the box, smiling.",
    "f3_door": "An apartment hallway, evening: the young woman stands in her open doorway, half-unpacked boxes behind her; the "
               "man stands in the hallway facing her, one hand rubbing the back of his neck, about to say something.",
    "f4_glovebox": "Inside the pickup truck at dusk, close-up from the passenger seat: the man's hand opens the glovebox; inside "
                   "lies one small plain black square gift box. His face in soft focus behind, thoughtful.",
    "f5_doormat": "The apartment hallway: a small plain black square gift box sits alone on the doormat in front of a closed "
                  "apartment door; further down the hallway the man walks away toward the stairs, seen from behind.",
    "f6_reading": "Close-up of the young woman standing in her doorway, looking down at a small black card she holds in both "
                  "hands, the card's back toward the camera so nothing on it can be read; her eyes are filling with tears, "
                  "lips pressed together. Warm hallway light.",
    "f7_phone": "Inside the parked pickup truck at night: a phone lights up and buzzes on the passenger seat; the man glances at "
                "it and begins to smile, close-up, dashboard glow on his face.",
}


def main(names):
    HV._key()
    import higgsfield_client as hf
    dad = hf.upload_file(str(D / "sheets" / "dad_sheet_grok.png"))
    girl = hf.upload_file(str(D / "sheets" / "daughter_sheet_grok.png"))
    cast = {"dad": ([dad], MAN + "He is alone; nobody else is in the shot. "),
            "girl": ([girl], WOMAN + "She is alone; nobody else is in the shot. "),
            "both": ([dad, girl], BOTH)}
    out = D / "frames"
    out.mkdir(exist_ok=True)
    for name in names or SHOTS:
        refs, who = cast[WHO[name]]
        for k in (1, 2):
            HV.run("xai/grok-imagine-image-2.0", {"prompt": STYLE + who + SHOTS[name], "image_urls": refs},
                   str(out / f"{name}_{k}.png"), max_usd=0.1)


if __name__ == "__main__":
    main(sys.argv[1:])
