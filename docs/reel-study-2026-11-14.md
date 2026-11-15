# Three Reels, studied before built (2026-11-14, night)

The owner said the first four films "feel like slop": no instant click, no wow, no tiny yeses, no feeling.
Asked what a full night on 3 Reels would look like, Claude gave a five step plan and the owner said "Yes, go".
That yes covered: the owner's Instagram saves as the taste bar, free clips and sounds from Pexels and Mixkit
with each licence written down, and the 7 Higgsfield credits. This file is the working record. Nothing here
is posted.

## What was watched, and how

| What | How it was read | What it shows |
|---|---|---|
| Glowraid's Reel (row 104 of `docs/instagram-saves.md`: 104,020 likes, 86.7K sends) | 24 frames in the built-in browser, every quarter second for the first second, then every half to one second | 17.7 s, phone footage, no voice. 0 to 4.5 s "The problem" with one emoji, small white words at the top: a boy shoots foam darts at the TV news, a mother walks in. 4.5 to 12 s "Vs...": the box on a table, opened, set up, the room lights go off. 12.5 s to the end "The solution": glowing targets in a dark hallway, the boy and his father play. The first frame is a real, odd scene. The words are two. The wow is the lights going off. |
| The neck light brand's ads (Lumos, Meta Ad Library, logged out, sorted by most seen) | The words of 14 video ads and one frame of each of the top 12 | **All 12 open on a real knitter, most on her face, wearing the light.** 28 to 205 seconds. Named knitters recommend it (a yarn shop owner, a podcaster, a book author). Claims we cannot make: "over 200,000 knitters", "90 day money back". One ad attacks "knockoff neck lights", which is what ours is. |
| Instagram's own search, "knitting humor" (earlier the same evening) | 24 posts' words, 4 posts' likes | Jokes about black yarn and "just one more row" exist; likes 7 to 501. |
| Our own records | `docs/reels-findings-2026-11-08.md` | "The one organic shape that keeps winning is The problem / The solution, real product, real hands, no voice, no pitch." Our Reels: 0 shares in 14. "The gap is not polish. It is that nobody here has the product in their hands." |

So the three Reels take Glowraid's shape exactly: a real odd scene first, two words, the product in a hand,
then the change you can see.

## The real footage on hand

| Brand | Real footage | Where |
|---|---|---|
| Evening Stitch (neck light) | The supplier's own video, 20.7 s, real hands bending the light and switching it on in a dim room (wide, with the supplier's labels on some shots). 148 buyers' photos from the supplier's reviews: a buyer wearing it at night (5, 25), a book lit by it (13), fabric and a craft mat lit by it (19, 43 to 45). No buyer video. Nobody knitting with it. | `footage/knitting-neck-light/` (not in git, like all footage) |
| Old Man Winter (masks) | 70 buyers' photos. The store's own film, 20.3 s, AI-made scenes (its ad holds 68.8 in 100 of 3 second viewers). | `footage/funny-face-balaclava-*`, `reels/ads/balaclava-3pack/` |
| Signed, Love Dad (necklace) | Another seller's clip of the pendant in a hand, 16 s. The supplier's photos of the card. | `footage/daughter-love-knot-necklace-black-card/` |

## Licences read

- **Mixkit video: not usable.** All five of its knitting clips carry the "Stock Video Restricted License",
  read on mixkit.co/license on 2026-11-14: personal projects only; not allowed in commercial projects,
  advertising or a company's social posts. Mixkit music stays usable (`reels/music/README.md`).
- **Pexels video: usable.** Free for commercial use, no credit needed; people in a clip may not be shown in a
  bad light or as if they endorse a product. So only clips where nobody can be recognised (hands, masked
  faces) are used, and each clip's id is listed where it is used.
- **Higgsfield:** 7 credits at the start, 0 at the end. Spent: 6 pictures at half a credit each (two of the
  knitter with her phone torch in her teeth, two of the same knitter under the neck light with the real light's
  photo as the model, two of six skiers in plain black) and one 4 second moving clip of the first picture, 4
  credits (model seedance_2_0_mini, 720 by 1280, no sound). Files: `brand/reels/src/`.

## The three Reels

Made by `brand/reels/reel_knit.py`, `reel_masks.py` and `reel_dad.py` on the shared tools in
`brand/reels/studio.py`. Each film says on screen what each shot is: "AI-made scene", "A real buyer's photo",
"Stock footage", "The real card".

| Brand | The story | What is real in it | What is not |
|---|---|---|---|
| Evening Stitch Co. | A knitter works navy yarn with her phone torch in her teeth. "Vs...": the box, the light in a hand, the light switched on. "The solution": the same knitter, the room dark, the switch clicks and the neck light is on. Then two buyers' photos and the name. | Five buyers' photos (16, 30, 66, 19, 25 in `footage/knitting-neck-light/`). | The knitter, before and after: AI-made, labelled. Nobody has filmed this light on a knitter for us. |
| Old Man Winter Co. | A real buyer in the moustache mask and ski goggles. "The problem": six skiers in plain black, "which one is Dave?". "Vs...": the mask on a bed. "The solution": four real buyers wearing it. Then the chairlift double take and the name. | Six buyers' photos, all with the eyes covered. | The six skiers and the chairlift clip: AI-made, labelled. |
| Signed, Love Dad | The real card. "The problem": a hand over a blank card, "Dad. Blank card. 20 minutes." "Vs...": the pendant in a palm. "The solution": the card, "Already written. Signed Love, Dad." Then the name. | Everything: the supplier's photo of the card (cropped to the card; a sliver of the ribbon shows, and the label says the ribbon is not included), another seller's clip of the same pendant, a Pexels clip of a hand and a blank card (id 13084156). | Nothing is AI-made. The hand is stock footage, labelled. |

Stock clips downloaded from Pexels to `footage/stock/` (ids 5900100, 5900102, 6972515, 35803558, 36178469,
36019048, 35518837, 6121196, 13084156, 35990833). Only 13084156 is in a film. Music: the two Mixkit tracks
already licensed in `reels/music/README.md`.

## The cold read test: five openings each, four killed

A fresh reader with no word of context saw only the first frame of each opening, as if for one second, and
said who it is for, what it is about, and how likely they would stop (0 to 10). The readers are AI models,
not buyers: this catches an opening nobody can read, it does not predict a hit.

**Round 1.** The lesson: "The problem" alone is a label, not a hook. It scored lowest in all three.

| Reel | Opening | Stop score |
|---|---|---|
| Knitting | "Every knitter has done this" on the torch clip | 7 |
| Knitting | "POV: navy yarn at 9pm" | 6 |
| Knitting | "The problem" plus "dark yarn, after dark" | 6 |
| Knitting | "The problem" | 5 |
| Knitting | "The problem" on darkened stock footage of hands | 2 |
| Masks | The chairlift face, "Wear it. Count the double takes." | 7 |
| Masks | Six skiers, "The problem", "which one is Dave?" | 6 |
| Masks | Six skiers, "Find your friend" | 5 |
| Masks | Six skiers, "Every ski trip photo ever" | 4 |
| Masks | Six skiers, "The problem" | 3 |
| Necklace | The card, "He didn't know what to write. So he didn't have to" | 7 |
| Necklace | A blank card and a pen, "Dad. Blank card. 20 minutes." | 5 |
| Necklace | Three versions on a dim clip of a woman's hand and a printed card | 3 each |

What the readers said that changed the films: a face beats a crowd (masks); the real product with a feeling
line beats a staged problem (necklace); the dim stock clips are unreadable (both killed); the "AI-made scene"
label costs trust. The label stays, smaller, because the store's rule is to say so.

**Round 2.** New openings built on those lessons, read by three new fresh readers.

| Reel | Opening | Stop score | Kept |
|---|---|---|---|
| Knitting | G: tight on her face and the phone, "Dark yarn after dark? Every knitter has done this" | 6 | **first** |
| Knitting | F: the same tight shot, "Every knitter has done this", then "watch what fixes it" | 5.5 | second |
| Knitting | D: the wide shot, "Every knitter has done this" | 5 | killed |
| Knitting | C: the wide shot, "POV: navy yarn at 9pm" | 4 | killed |
| Masks | G: a real buyer in the moustache mask and sunglasses, "POV: your dad on the ski trip" | 8 | **first** |
| Masks | H: a real buyer in the mask and goggles, "That is not his face" | 7 | second |
| Masks | F: the same buyer, "It's a ski mask. Look closer" | 6 | killed |
| Masks | E: the chairlift face (the live ad's opening) | 5 | killed |
| Masks | B: six skiers, "which one is Dave?" | 4 | killed as an opening, kept as the second beat |
| Necklace | F: the real card, "He didn't know what to write. So he didn't have to" | 7 | **first** |
| Necklace | B: a blank card and a pen, "Dad. Blank card. 20 minutes." | 6 | second |
| Necklace | G: the card, "What a dad would write" | 4 | killed |
| Necklace | H: the card, "Dads: this card is already written" | 3 | killed |

The readers' standing complaints, left as they are and said plainly: the knitter's face looks generated and
the phone sits oddly in her mouth; the necklace card reads as an ad; the labels look amateur. The real buyers
in the masks scored highest of everything, which matches the store's own finding that real people with the
product in hand are what spreads.

## The films (the masks Reel was posted on 2026-11-14 about 21:32 UTC and the necklace Reel about 21:38 UTC; the knitting Reel is not posted)

| Brand | First choice | Second choice |
|---|---|---|
| Evening Stitch Co. | `brand/reels/evening-stitch/every-knitter-G.mp4` | `every-knitter-F.mp4` |
| Old Man Winter Co. | `brand/reels/old-man-winter/ski-trip-G.mp4`, live at https://www.instagram.com/reel/DfvLbZGMqyU/ (owner: "Masks first", "Yes, post it") | `ski-trip-H.mp4` |
| Signed, Love Dad | `brand/reels/signed-love-dad/already-written-F.mp4`, live at https://www.instagram.com/reel/DfvMMaWM7N5/ (owner: "Yes, post it") | `already-written-B.mp4` |

Each has a sheet of eight frames beside it, and `brand/reels/morning-sheet.jpg` shows all three with their
scores on one picture (`python brand/reels/morning_sheet.py`). The four films of earlier the same evening (`knit_row.py`,
`grumpy_reviews.py`, `dad_lines.py` and their films) are deleted: the owner called them slop, and these replace
them. The knitting chart stays (`brand/posts/evening-stitch/chart-just-one-more-row.png`).

## The second pass (2026-11-14 about 21:50 UTC onward): what the top ads do

The owner, after the two Reels were posted: "It certainly did not take you all night." True: the three Reels
took about 45 minutes, and the study behind them was one Reel and one brand's ads. Promised was 10 to 15
winners in each crowd. This pass did the two crowds that had been skipped, in Meta's Ad Library, logged out,
US, active video ads, sorted by most seen.

**My own three films, watched at 4 frames a second for 5 seconds, then 2 a second.** The masks Reel that was
posted is still photos for 10 of its 13 seconds; the only moving shot is the chairlift. Eight stills a film,
which is how they were first checked, hid that.

**"funny ski mask": the 12 most seen ads (8 to 28 seconds). They sell this same mask.**
- 12 of 12 are real phone footage in real places: a chairlift, a ski shop, a resort. None is AI. None is a
  slideshow.
- None is "problem, then solution". They are a fast run of reveals with one line held on screen from the
  first frame to the last: "Send this to your ski buddy" (2 ads), "POV: your ski buddies show up wearing THIS"
  (1), "Tag the friend who'd wear this without hesitation" (1), "The perfect gift for a fisher" (2).
- The most seen one, 19 seconds, beat by beat: 0 to 1.5 s a hand reaches for the shoulder of someone in a
  hood, seen from behind; 1.7 s the person turns and it is the mask; 4 s a man on a chairlift pulls his on;
  8 s three men in masks on the lift. Every beat is someone turning round or pulling it on.
- One names the face: "Gap-Tooth Gary has entered the chat". Others sell on Christmas and on a hidden sale.

**"to my daughter necklace dad": 2 of the 12 most seen are card necklaces (the other 10 are story apps).**
- The most seen, 41 seconds, holds one line on screen: "Make your daughter cry for hours in just 30 seconds".
  0 to 2 s a real girl reads the card on the floor at Christmas, and by 2 s her hand is over her mouth. 3 to 5 s
  the bag and the box are opened. From 8 s the card's own words run as subtitles over the necklace in a hand,
  cut with two more daughters reading it. A logo ends it.
- The other, 60 seconds: a girl opens a light-up box, and at 20 s she is hugging her father.
- So the genre is the daughter's face, then the card's words read aloud on screen. We have no such footage,
  and "make her cry" is a promise nothing in our record supports.

**Knitting.** YouTube's most viewed videos for "neck light for knitting" are comparisons and reviews ("the
best neck lights, ranked", "don't buy a neck light until you watch this"): this crowd compares before it buys.
A YouTube search for the other two crowds returned noise and is not used.

**What it changes.** Two new cuts, both drafts, neither posted:

| Cut | What it takes from the top ads | File |
|---|---|---|
| Masks, "Send this to your ski buddy" | One line held throughout, reveals back to back, moving shots first. Ours has no real slope footage, so the moving shots are the store's own AI-made shots, labelled, between three real buyers. | `brand/reels/old-man-winter/send-this.mp4` (`reel_masks_send.py`) |
| Necklace, "Dads: try reading this out loud without stopping" | The card's words as big subtitles, one line at a time, over the real pendant, ending on the card's own "Love, Dad". No tears promised, nothing AI-made. | `brand/reels/signed-love-dad/read-it-out-loud.mp4` (`reel_dad_read.py`) |

**The plain conclusion.** In both crowds the ads that win are a real person with the real product in a real
place. For the mask that is one 3 pack (cost with freight $13.72 in `product data/own_page_masks.json`) and
twenty minutes with a phone. Nothing made on this computer replaces it.

## Whole films read by fresh readers (2026-11-14 about 22:00 UTC)

The first cold reads judged only a first frame. This time each reader saw one whole film as time-stamped frames
(4 a second for 5 seconds, then 2 a second) and gave a score for watching to the end and a score for sending it
on. Two readers a film, 12 readers in all, none with any context. They are AI models, not viewers.

| Film | Watch to the end, of 10 | Send it on, of 10 |
|---|---|---|
| Masks, the posted Reel (`ski-trip-G.mp4`) | 5 and 4 | 6 and 5 |
| Masks, "Send this to your ski buddy", first try | 5 and 5 | 6 and 6 |
| Masks, the same, rebuilt on the readers' notes (`send-this.mp4`) | 5 and 5 | 6 and 6 |
| Necklace, the posted Reel (`already-written-F.mp4`) | 4 and 3 | 3 and 2 |
| Necklace, the read-along, first try | 3 and 3 | 4 and 4 |
| Necklace, the same, rebuilt on the readers' notes (`read-it-out-loud.mp4`) | 4 and 3 | 4 and 4 |

What they agreed on:
- **The "problem" beats are dead zones.** The six skiers ("nothing happening for 2 seconds") and the stock hand
  over a blank card ("filler, off topic") are where both pairs said they would swipe. That shape came from the
  Glowraid Reel, where the problem is a real boy doing something. Ours are a still picture and a stock clip.
- **Still photos read as a different, cheaper video** next to moving shots.
- **The strongest moments are reactions and reveals**: the room laughing, the mask coming off, the gap-toothed
  grin, the card's "Love, Dad".
- **What is sold arrives too late** (the name is on the last two seconds).

What they did not agree on: one pair called the party shot the strongest opening, the next pair called it the
weakest. So single notes from these readers are noise. The scores are the steadier signal, and the scores did
not move across two rebuilds.

**Reading:** re-cutting the same material has reached its ceiling: about 5 of 10 for the masks, 3 to 4 for the
necklace. The readers keep asking for the one thing that is not in the footage: a real person putting the mask
on, a real person reading the card.

## The shot list, if one sample of each is ever bought (the owner's call)

**Owner, 2026-11-15: "No samples".** Nothing is bought; this list stays unused unless that changes.

Each list copies the beats of the most seen ads in that crowd. Twenty minutes with a phone, held upright, in
daylight, two takes of each, no talking needed. Claude cuts the clips with `brand/reels/studio.py`.

**Mask (no snow needed):**
1. The shoulder tap, 3 seconds: someone in a hood with their back to the camera; a hand taps; they turn round.
2. The pull on, 3 seconds: close on a face, the mask pulled down from the forehead, then a one second stare.
3. The group, 3 seconds: two or three people in different faces all turn to the camera at once.
4. The straight face, 2 seconds: something ordinary done in the mask, such as pouring a coffee.
5. The reaction, 3 seconds: someone seeing it for the first time. Film their laugh, not the mask.
6. The product, 2 seconds: the masks held up to the camera.

**Necklace:**
1. The box opens, 3 seconds, hands only.
2. The card is read, 5 seconds, over the reader's shoulder.
3. The pendant is lifted out on a finger and turned to the light, 3 seconds.
4. The clasp is fastened at the back of a neck, 3 seconds.
5. A hug, from behind, 3 seconds.

**Neck light:**
1. A dark room, knitting on a lap, a phone torch held in the teeth, 3 seconds.
2. The light goes round the neck and clicks on, in one take with no cut, 5 seconds.
3. Over the shoulder: dark stitches under the light, the needle moving, 4 seconds.
4. One arm of the light bent to aim it, 2 seconds.
5. Someone asleep or a TV on beside the knitter, undisturbed, 2 seconds.

Anyone whose face shows gives a written yes; sunglasses or goggles make that unnecessary for the mask.
Costs on record: the mask 3 pack $13.72 at the supplier with freight to the US
(`product data/own_page_masks.json`), a necklace sample $6.58 (`docs/reels-findings-2026-11-08.md`), the light
$12.51 landed in the US (`docs/product-hunt-2026-11-14.md`). The owner lives in Israel: freight and delivery
time to Israel were not read.

## What was not checked, and what would still lift them

- **The sound.** Claude cannot hear. The music is the owner's two approved Mixkit tracks; the clicks and the
  switch are made in code. The owner's ear decides.
- **Real viewers.** Two rounds of AI readers are not an audience. The real test is posting one and reading its
  3 second views, its watch time and its sends after 72 hours.
- **Instagram's own compression**, and how the small labels read on a phone.
- **The biggest lift is still a real person with the product.** Every one of the neck light brand's 12 most
  seen ads opens on a real knitter wearing it. Ours opens on an AI-made one. One sample filmed on a phone would
  replace both AI scenes.
- The six skiers picture and the knitter are AI-made, so each post needs Instagram's AI label switched on.
