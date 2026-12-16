# 5. Check: air-mattress-year

Cut: brand/reels/up-again/air-mattress-year.mp4, 9.00 s, 1080 x 1920, 30 fps (drawn on twos, the camera on ones), 7.85 MB,
sound made in the script (`sound()`). Made 2026-12-13 by `python brand/reels/up-again/reel_air_mattress_year.py`.
studio.check: ok (empty list of problems; see 4-cut.md).

Caption: She slept on the floor beside him for a year. Then he climbed up by himself. The last card is a buyer's own photo of the same steps. Link in bio.

#seniordog #smalldogs #olddog #dogstairs

The caption has no "Comment DOG": the Up Again captions in product data/reel_schedule.json (47 entries read 2026-12-13) do not hold the DOG_ASK line either; reel_schedule.ig_caption adds "Comment DOG and we will message you the link." itself when comment_reply.DM_LIVE_UPAGAIN is True (it is True at line 241 of comment_reply.py). So the Instagram caption will end on that line before the hashtags without my adding it.

## Every claim and its source
- "She's slept on the floor beside him for a year." (on screen and caption): an owner who sleeps by the old dog: ../../audience.md line 37 (S8, "I slept on an air mattress right beside them", no date shown) and line 38 (S10, iHeartDogs 2024-09-06); ../../sources.md P3.1, P3.2. "For a year" is our own drawn story, not a quote (sources.md P3.1b, OWN WORDS).
- She tucks the blanket round them both (a blanket over her and over his back): the same lines, sources.md P3.2. No claim in it.
- He climbs the four steps by himself and lies down beside her: ../../product.md lines 28 to 31; sources.md P3.3. The drawing shows 4 steps as built, no tilt, no jump, no fall, no limp; no claim about how long a dog takes to learn them.
- The steps: four wide steps, 18 inches to the top, beds up to about 23 in, small dogs up to 25 lb: the live page cloudflare/upagain/public/dog-stairs-for-older-dogs.html, read 2026-12-13 (lines 33, 349, 444). The film types none of these figures; the drawn mattress is 21 in.
- "A buyer's own photo", "Bed steps for small old dogs", "Link in bio": reel_stubborn_dog.end_card with cloudflare/upagain/public/img/buyer-bed-dogs.jpg, the card her-back and bed-days end on. The live page (line 329) calls it a real home photo of these steps taken by an owner who bought them from another store.
- No price, no promise, no health or vet claim, no "ask your vet" line needed: nothing in the film or caption names a back, joint, pain, hip or illness.

## Checks run
- Dashes: chr(8212) and chr(8211) absent from the script and all six stage files (Python check, 2026-12-13).
- Words inside studio.SAFE: the render's OUTSIDE list was empty (the check's "words outside the safe zone" line is absent).
- Banned words (treat, cure, prevent, heal, medicine, arthritis, spine, hip) absent from the film's words and the caption.
- Stage 1 to 3 gate: `python pieces.py check up-again air-mattress-year` passed them before the cut was made.

## Seen
- `brand/reels/up-again/air-mattress-year-sheet.jpg`: the check's sheet, 8 frames (0.3, 1.2, 2.2, 3.0, 3.8, 4.8, 5.8 and 6.6 s), read 2026-12-13: she lies on a teal air mattress under an orange blanket, he lies beside her on the mattress under the empty bed, looking at her (opening changed 2026-12-16 at the owner's choice, sheet re-read); her arm comes up and the orange blanket spreads over his back; then the steps and no mattress, he walks up four, steps onto the bed and lies down beside her while she lies back with her hands behind her head. Words in the safe zone, over the first four frames.
- End card, stills at 6.9, 8.0 and 8.9 s: the buyer's photo whole, "A buyer's own photo" above, "Bed steps for small old dogs", and "Link in bio" from 8.0 s, inside the safe zone.

## Guessed
- The sound: Claude cannot hear it.
- The motion between the frames of the sheet, and the cut at 4.0 s from the floor to the next night, were not watched as a clip.
- Opening changed 2026-12-16 (owner chose "Fix P3 opening"): he now lies on the floor beside her, so the empty bed above says why she is down there and the climb is the change.
- No cold reader has seen this film yet (her-back's cold reads said the dog looks "spry" and the end card goes dead; the same rig carries those weak points).

## Owner's look
Not yet.
