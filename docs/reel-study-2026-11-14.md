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
