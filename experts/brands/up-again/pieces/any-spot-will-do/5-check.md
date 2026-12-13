# 5. Check: any-spot-will-do

Caption: Everyone says any spot will do. He picked the middle of the bed. The last photo is a buyer's own photo of the same steps.

(The full text as it would go to `reel_schedule.py add`, after a blank line: `#seniordog #smalldogs #olddog #dogstairs`, the four tags every Up Again film carries. The Comment DOG line is not typed: `reel_schedule.ig_caption` adds it before the tags on Instagram only, while `comment_reply.DM_LIVE_UPAGAIN` is on, and the Facebook Reel keeps the caption as written.)

Cut: `brand/reels/up-again/any-spot-will-do.mp4`, 11.40 s (9.0 s story and 2.4 s end card), 1080 x 1920, 30 fps, 7.56 MB, sound
made in the script. Made 2026-12-13 by `python brand/reels/up-again/reel_any_spot_will_do.py`. `studio.check`: ok.
No cold read was run on this cut (a builder's run does not start readers); that is for the lead.

## Source of every claim
- "He's 16": the brief's own beat 1 (P4). The age is part of the drawn story, not a fact about a real dog.
- "Everyone says any spot will do": the film's joke shape, as in bed-days, not a claim of fact. `sources.md` P4.2: "we do
  not know yet" what people say, no line. The caption repeats the same words as the joke and adds no claim.
- "He disagrees.": not in the brief's beats. It is the brief's own shape line for P4 ("what everyone says, then the dog
  disagrees") and bed-days used "She disagrees." the same way. One constant (`SAY`) removes it; it is the one word choice
  that goes beyond the beats the lead gave.
- The dog's stubborn pride and one chosen spot: `audience.md` line 44 (S16) and line 50 (S4); care as pride, lines 59 to 61
  (S1, S9, S10), via `sources.md` P4.
- The steps as drawn: four steps, 18 inches to the top, for beds up to 23 inches, for small dogs up to 25 lb: the live page
  `cloudflare/upagain/public/dog-stairs-for-older-dogs.html` (read 2026-12-13), and the rig's constants in `ink.py`. The
  film says none of these numbers; it only draws four steps.
- "Link in bio" and "Bed steps for small old dogs" and "A buyer's own photo": the end card shared with every Up Again film
  (`reel_stubborn_dog.end_card`), its photo `cloudflare/upagain/public/img/buyer-bed-dogs.jpg`, captioned on the live page as
  a real home photo of the same steps (line 329). "Link in bio" is on the last card only.
- Caption "He picked the middle of the bed": what the drawn film shows. "The last photo is a buyer's own photo of the same
  steps": the line the other Up Again films carry. No price, no promise, no health claim, no claim about how long a dog
  takes to learn the steps, no giveaway, no review or tag asked.

## Checks run
- Dashes: `chr(8212)` and `chr(8211)` are in none of the six files, the script, or the caption (Python check).
- Health words: the film and caption use none of treat, cure, prevent, heal, medicine, arthritis, spine, hip, back, pain, vet.
  No line says anything is wrong with the dog, so no "ask your vet" line is needed; none is claimed.
- Words on the frames are inside `studio.SAFE` (the check's OUTSIDE list is empty, so the check passed).
- Stage 2 product rule: the steps are not in the picture until 2.2 s (right edge of the camera at x = -50, the steps start at
  -38); no price; "Link in bio" on the last card only. The steps are in the climb (beat 3) because the brief's beat 3 is the
  climb; the brief's rule line "steps appear only as the last beat" and its beat 3 do not quite agree, and the camera is how
  this film keeps to both: the steps arrive with the climb, never as a card before it.
- The dog: one small old dog, no jump, no fall, no limp; each paw set on a tread, as the other films' climb.

## Seen
- `brand/reels/up-again/any-spot-will-do-sheet.jpg`: the check's frame sheet, eight frames at 0.5, 1.2, 1.9, 3.0, 4.2,
  5.4, 6.6 and 7.8 s. It shows: the dog at his floor bed with his head down (0.5 and 1.2 s), looking up at the bed above
  (1.9 s), walking to the steps as they enter (3.0 s), climbing (4.2 and 5.4 s), standing on the bed facing the pillow end
  (6.6 s), lying in the middle (7.8 s). Words stay inside the safe zone; "He disagrees." comes in at 2.1 s.
- Stills at 0.9, 1.9, 2.8, 4.4, 5.8, 6.2, 6.7, 7.2, 7.6, 8.2, 8.8, 8.95, 9.6 and 10.8 s, each looked at: the end card is the
  buyer's photo with "A buyer's own photo", "Bed steps for small old dogs" and "Link in bio", as in the other films.

## Guessed
- The sound: Claude cannot hear it. Its loudness and peak pass `studio.check_sound`.
- The motion between frames and how a viewer takes it: only stills and a sheet were looked at, no cold read.
- Weak points, said first: (1) the first second is a quiet dog and words, the joke turns at about 2 s. (2) The turns on the
  bed (6.2 s, 7.2 to 7.6 s) are drawn as the body narrowing, as in first-night-up, so the circle may read as a dog turning
  round twice rather than circling once; at 6.2 s the narrow body with a whole head looks briefly like a head on a stick.
  (3) The night window sits behind the first words from 3 s; the words have an outline and stay readable, but the picture is
  busier there. (4) He lies a little right of the exact middle of the bed on screen (his body is longer than the standing
  body the middle was computed from). (5) "He's 16" is shown only in words: nothing in the drawing says 16.

## Owner's look
Not yet.
