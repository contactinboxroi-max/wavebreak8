# 3. Shots: any-spot-will-do

Every picture or clip the cut may use. The rules: `experts/CONTEXT.md`, stage 3. The whole film is drawn in code
(ink look: `brand/reels/up-again/ink.py`, the dog from `dog.py`, the motion from `anim.py`; none of the three is edited),
no AI footage and no photo except the last card. The camera is one move: a close frame on the floor bed and the bed's
head end (its right edge stays left of the steps until 2.3 s), then a pan right with him to the steps, then a wider frame
on the bed.

| Shot | File | Checked against | Seen |
|---|---|---|---|
| The whole drawn film: floor bed, bed, four steps, the dog, the words, the sound | `brand/reels/up-again/reel_any_spot_will_do.py` | The live page's steps (`cloudflare/upagain/public/dog-stairs-for-older-dogs.html`, read 2026-12-13): the drawing has four steps of 7 in by 4.5 in, 18 in to the top, 16 in wide (the rig's constants in `ink.py`), the top step level with the mattress | Stills at 0.9, 1.9, 2.8, 4.4, 5.8, 6.2, 6.7, 7.2, 7.6, 8.2 and 8.8 s were looked at. 0.9 s: head down at the floor bed, the right edge shows no step; 2.8 s: the first steps enter on the right; 4.4 and 5.8 s: paws on the second step, then on the top step and the mattress; 6.7 s: standing on the bed facing the pillow; 8.2 s: lying in the middle. At 6.2 s and 7.2 s the turns are drawn as the body narrowing (a known soft point) |
| Last card: a buyer's own photo of the same steps, "Bed steps for small old dogs", "Link in bio" (`end_card` of `reel_stubborn_dog.py`) | `cloudflare/upagain/public/img/buyer-bed-dogs.jpg` | The page's own figure for it (line 329 of the live page: "A real home photo of these same steps, taken by an owner who bought them from another store") | Opened whole: grey four step foam stairs against a bed, a blue paisley blanket on it, two small dogs lying on the bed, wood floor. It is the same photo every other Up Again film ends on |
