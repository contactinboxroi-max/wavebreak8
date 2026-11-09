# What makes an AI ad look professional and sell, and what is wrong with ours (2026-11-09)

The owner asked: study how to make converting AI ads on Higgsfield that look professional, from long YouTube
videos and from proven AI ads (realistic, cartoon, static, some in the saved reels), and find out if our ads
are wrong. These are findings, not authorization. Every change named here needs its own yes, and the running
ads are not touched by this file.

## The plain answer
- **Yes, our two necklace ads are wrong in three ways, and none of them is the AI faces.** The real-looking
  people look real. What looks cheap is the product: a square supplier photo floating on a blurred copy of
  itself for about half the ad. What loses people is the opening: a girl reacting to nothing we can see. And
  the cartoon ad is the real ad with cartoon skin, not a cartoon ad.
- **The cartoon idea is working anyway.** Read today: 44.1 link clicks per 100 people who watched 3 seconds,
  against 15.7 for the real-looking one, and 0.41 shekels a click against 0.56. So the next version should
  be a better cartoon, not a better copy of the people ad.
- **Clicks are not sales.** Neither number here is a sale. The sales read was not re-done for this file.

## How far this can be trusted
- **Read in full: 10 long YouTube videos, about 33,000 words of captions**, chosen by title and views from 6
  searches (72 results): Higgsfield's own 35 minute and 28 minute workflows, Mark Builds Brands (Higgsfield),
  Davie Fogarty (Higgsfield, sponsored), Fraser Cottrell of Fraggle (ad scripts, and a Pixar style ad), TEEJ
  (Pixar style ads), Speel (500 tested hooks), James Sugden (static ads), Youri van Hofwegen (AI UGC). Two more
  (Higgsfield's "$1,000,000 ad", Alex Cooper on statics) gave no captions and were not read.
- Captions were fetched as text with `yt-dlp --write-auto-subs --skip-download`, one video at a time, no
  audio. They are machine-made, so names can be wrong. Transcripts are not kept in the repo; this file is in
  Claude's own words.
- **Every sales figure in these videos is the creator's own.** Most sell a course, a skill file, an agency or
  the tool itself, and Higgsfield made two of the videos. They are good on craft; their results cannot be
  checked.
- Saved reels: the transcripts already in `footage/saved_reels/` (rows 85, 116, 125, 129) and the verdicts in
  `docs/instagram-saves.md`. Meta's Ad Library was read logged out in the built-in browser today.
- Our ads: both videos watched frame by frame (one frame a second, four a second in the first 3 seconds).
  Live numbers from `python meta_ad.py read 120252146124420383` at about 07:15 UTC today. Re-read before
  quoting.
- Judged by Claude, not `route.py`: a judgment with no checkable right answer.

## Our numbers, read today (campaign on since 2026-11-07, shekels)
| | Real-looking people | Cartoon people |
|---|---|---|
| Spend, impressions | 32.2, 1013 | 38.84, 807 |
| Link clicks, per click | 57, 0.564912 | 94, 0.413191 |
| Watched 3 seconds ("hook"), share of impressions | 364, 35.9% | 213, 26.4% |
| Watched to the end ("hold"), share of 3 second viewers | 29, 8.0% | 27, 12.7% |
| Average watch, of 36.88 s | 5.0 s | 5.0 s |
| Link clicks per 100 three-second viewers | 15.7 | 44.1 |
Since the 2026-11-08 read the real-looking ad's hook rose from 32.1% to 35.9% and its hold from 7.0% to
8.0%; the cartoon's hold fell from 15.7% to 12.7% and its clicks per 100 viewers rose from 39.1 to 44.1.

## What "good" looks like: what the videos agree on
Where three or more sources say the same thing, it is listed here. Who said it is in brackets.
1. **The hook is mostly words.** The first 3 to 5 seconds decide the ad, and the copy is most of the hook
   (Mark: "70 to 80%"), then the picture that stops the scroll, then the sound. The words should speak to
   the buyer's own situation or promise what happens (Fraser, Speel, Mark).
2. **A high hook with a low hold means the hook is not about the rest of the ad.** Fraser's rule, from his
   own accounts: people stop for the opening, then find the ad is about something else and leave.
3. **One story shape, told in beats.** Setup, problem, choice, resolution (Higgsfield 28 min), or villain
   against hero: the old way is the villain, the product the hero, then proof, then where to buy (Fraser,
   Cool Breath's running ad, every cartoon ad in the saves). One script line is one or two clips (Mark).
4. **One look for the whole ad.** A "style prefix" (light, lens, colour) glued to every shot's prompt, so a
   kitchen shot and a product shot look like the same film (Higgsfield 35 min, saves row 94). Mixed looks
   read as cheap.
5. **The camera moves from the first frame.** A still camera on a still subject reads as a slideshow
   (Higgsfield 35 min). The product gets its own hero shots: a slow push in, a close-up, light moving across
   it, cut on action (Higgsfield 35 min, Davie).
6. **The product must match what ships.** Feed the model the real product from several angles (a "product
   sheet") and say in the prompt what may not change; check every frame and drop any that drift (Davie,
   Youri, Higgsfield, Sugden). This is our 2026-11-04 rule already.
7. **Real skin, not plastic.** Ask for blemishes, moles and texture; avoid repeated edits that soften the
   face; plain grey reference sheets keep a face the same across shots (Davie, Youri, Higgsfield).
8. **The finished ad is the best few seconds of many takes.** Higgsfield's commercial used 9 generations for
   one 15 second scene. Cheap draft renders first, the full quality only for the takes that make the edit.
9. **Cartoon ads that work are talking characters with a joke and a fight.** In every proven or viral
   example the characters speak, lip-synced, with a comic premise, and the product arrives late as the
   answer: Cool Breath's toothbrush, mouthwash and mint confess why they fail, then the spray speaks (running
   since Jan 23, 2026, the only one here proven by a long run); Franky Shaw's family quiz and museum
   (`DcG3ukdxDSu`, `DcRrXjsRyig`, 69,579 likes, no ad results shown); TEEJ's aliens; Fraser's talking brain
   and muscle. The brand behind Franky's and TEEJ's minerals ads, Menerals, shows about 300 results in the
   Ad Library, nearly all started Oct 27 to Nov 5, 2026: busy, not yet proven. Craft notes: room tone under
   AI voices, voices overlapping across cuts, subtitles, a "POV" line on top (Fraser).
10. **Statics find the message, video scales it.** Image ads are the cheapest way to test which message
    wins before paying for video (Mark, Sugden). Offer statics (price, date, refund) work on people who have
    already seen the product, not as the first ad (Sugden).

## Our ads against that: what is wrong, most costly first
**1. The opening does not say who it is for or what it is.** Seconds 0 to 2.5: an AI girl at a kitchen
counter, smiling and teary, and the words "I never know how to say it out loud." There is no gift, no box,
no dad and no daughter on screen until 2.5 s, and the product first appears at about 5 s. The real-looking
ad's numbers fit Fraser's rule exactly: the best hook of the two (35.9%) and the worst hold (8.0%). The
proven competitor opening (Bencartz, running since Aug 13, 2025, `docs/necklace-ad-breakdowns.md`) names
the buyer's outcome in its first words and has the box in hand by 2.5 to 5.5 s. The line we use is a good
belief (the plan's belief 1, "he is buying the words") but it is the second line of a hook, not the first.

**2. The product looks like a catalogue, not a commercial.** In both ads the necklace is the supplier's
square photo placed on a blurred, enlarged copy of itself, moved slightly by Kling, for about half the
running time, and the card's words are too small to read at feed size. The people shots are phone-style
real life (or Pixar style); the product shots are a flat e-commerce image. Two looks in one ad (point 4),
and a near still image (point 5). This is the one thing that most makes the ads look unprofessional.

**3. The people and the product never meet, so the story has no link.** All 6 long-running competitor
ads show a hand opening the box. Ours never does: the ad's maker chose to keep AI people off the product
after the AI wearing shot failed the match twice (`make_black_card_ad.py`). **Corrected the same day (owner):
this was a choice, not a rule.** Charter goal 7 has allowed AI people to hold or wear a product since
2026-11-07 (owner "Yes, with your limits"): it must look like the real product at a glance, printed words come
only from the real photo, and the ad ends on the real photo. So the fix is an AI hand opening the box, held
to those limits, or real hands on a real sample ($6.58, 9 to 14 days).

**4. The cartoon ad is a skin, not a format.** It is the same script, the same shot list and the same
narrator as the real-looking ad, with the four people clips drawn in 3D (`make_black_card_ad.py --cartoon`).
Its characters do not speak. Point 9 says the cartoon ads that work are talking characters with a joke. It
already wins on clicks per viewer; a real cartoon version is the biggest untested step.

**5. It is long and slow for how it is watched.** 36.88 seconds, average watch 5.0 s on both, and shots of
one still photo held 3 to 5 seconds. Both ads get more link clicks than full plays, so the first 5 seconds
and the text above the video do the selling.

## What is right and should stay
- Real-looking AI people that pass as real (no plastic look), and the "AI-made scene" label on every AI shot.
- A voice reading the whole card: all 6 long-running competitor ads do it.
- The price, the refund and the Dec 5 date at the end, no fake discount, no invented review count.
- Men 35 to 64 in the US: the European reach data of the competitors points there.
- Words kept inside the safe area of every placement.

## What to make next, if the owner says yes (smallest first)
None of these runs, costs or changes anything without a yes. The current plan reads the ads on Nov 10 and
Nov 14 (`docs/meta-one-necklace-plan.md`); a new creative sends an ad back to review and needs the AI label
re-ticked (the 7.5 hour gap of 2026-11-07).
1. **A new first 3 seconds on the real-looking ad, the body kept.** Open on the box (the real photo, moved
   full frame, not floating) with words to the dad that name the moment, for example "Girl dads: the words
   you never say out loud." Then the girl. One variable: the opening. Read on hook and hold after about 500
   impressions. Copy needs the owner's yes.
2. **Product hero shots made properly, inside the 2026-11-04 rule.** From the real listing photos: a full
   frame 9:16 version (no blurred copy behind it), a slow push in on the knot, light moving across the stone,
   a close-up where the card's words can be read. Same light and colour as the people shots. Every frame
   checked against the product file; any clip that changes the necklace is dropped.
3. **A real cartoon ad: the old gift confesses, then the card speaks** (Cool Breath's shape, saves row 85,
   already rated A). For example a store greeting card admits it says "Happy birthday" and gets thrown out by
   Tuesday, a gift card admits it means "I didn't know what to get you", then the black card reads its own
   words, Love, Dad. Nothing claimed that the record does not show. Script and characters need the owner's yes.
4. **Three static image ads to find the message first**: the card's own words, the "girl dad" call-out, and
   the Christmas date with the refund. Mark's and Sugden's cheapest test, and our photo ad drew clicks at
   about 10 cents before (`docs/mark-videos-findings-2026-11-07.md`).
5. **A hand opening the box**, AI within goal 7's limits or real hands on a $6.58 sample (point 3).

## Higgsfield itself
**Corrected the same day (owner):** Higgsfield is in use. Its API has run since 2026-11-04 (owner "Done", $10
prepaid, `higgsfield_video.py`), and it made the people clips of both running ads on 2026-11-07. The "held to
2026-11-15" line in `docs/marketing/meta.md` was stale and is fixed. Every craft point above can be done in it;
the gap is direction and editing, not the model.

## Do not copy
- Fake testimonials and "my boyfriend has used it for 2 weeks" hooks (Speel's hooks 1 to 3 as AI people
  speaking as buyers): AI as a real buyer is banned (goal 7).
- An AI necklace that differs from the real one (gold, extra stones, another box) or AI-written card
  words: goal 7 allows AI people holding or wearing it only within its limits.
- Invented counts ("trusted by 50,000"), fake discounts, "selling out" with no date, a fake doctor or expert.
- Pushing a buyer into grief on purpose to sell to him (Mark findings, "Not for us").
