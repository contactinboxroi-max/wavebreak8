# 5. Check: lift-ramp-or-steps

Cards made 2026-12-13 by `python brand/carousels/up-again/make_cards.py lift-ramp-or-steps` (output in `4-cut.md`). Redesigned the same day after the owner's "too basic and boring" (`docs/up-again-carousel-study-2026-12-13.md`): a drawn ink dog or a real photo on most cards, one title style, one idea a card, a dark card in the middle, a keep this card, a send line.

## Caption
Lifting is free, a ramp needs room, and steps need a bed of about 23 in or lower. Three ways up to the bed, and where each one goes wrong. Each card says where we read it.
Keep this one for the day you choose. Which way up is your dog's?
Back or joint trouble? Ask your vet first. Link in bio.

## Source of each card's claim
- Card 1 (cover) "Lift, ramp or steps for your old dog? Three ways up to the bed, and where each one goes wrong.": live page `cloudflare/upagain/public/dog-stairs-for-older-dogs.html` lines 407 to 411 ("Your other choices, honestly": keep lifting, a ramp, other foam steps); `../../sources.md` P5.1. The vet line (it names a ramp, so VET-C): `../../sources.md` section B (page line 410, line 478). The "3" is the count of options.
- Card 2 "Lifting is free." and the quote: live page line 408 ("It costs nothing, but you have to be there every time, day and night."; the card quotes the sentence up to "every time", the brief's words, and leaves off ", day and night"). "Some owners write that they lift every night": `../../audience.md` lines 29 and 30 (S6 Yahoo 2024-05-05, S4 Newsweek 2024-05-03), `../../sources.md` P5.2b. "Ask your vet how your own dog should get on and off the bed": the brief's own line (VET-A family, `../../sources.md` P5.2e). The picture is the drawn dog and a drawn hand: no claim.
- Card 3 "A ramp is a long slope": live page line 410 ("A gentle slope instead of steps"). "way too big for a bedroom": `../../audience.md` line 87 (S3 Straight Dope, 2022-11-21), one owner, one ramp. "$100's each": `../../audience.md` line 89 (S2 MST3K, 2022-02-22), one owner's remark about ramps, not our price. "Back or joint trouble? Ask your vet first. A vet may point you to a ramp.": VET-C (page lines 410 and 478, `../../sources.md` section B). The drawn ramp is a plain slope, not a product.
- Card 4 "Four steps, 18 inches to the top", "beds of about 23 in", "small dogs up to 25 lb": live page line 349 and table lines 437, 438 and 442 (read 2026-12-13); `../../sources.md` A2 to A5. "Not for a taller bed": live page line 444. "if the price on the page is too much": the page has a price (`../../sources.md` A7); no figure is typed. "Link in bio": stage 3 rule of the brief, on this card only. "Not sure what suits your dog? Ask your vet.": VET-A. The drawn steps are the films' steps as sold (4 steps, 18 in).
- Card 5 (dark) "Some dogs ignore steps and ramps": `../../audience.md` lines 78 to 80 (S2 2022-02-22, S3 2022-11-21, S13 Mumsnet 2026-01-09). Owners' words, not a claim about our steps. "Not sure what your dog should do? Ask your vet." VET-A; the ramp line VET-C.
- Card 6 (keep this): every line repeats a claim above: lift (card 2), ramp "a long slope, so it needs floor room" (card 3; the page line 410 says a ramp to the same height takes more floor space), steps (card 4), the VET-C line. "Send this to the person who lifts him onto the bed every night": the send line asked for in the redesign; it states no fact (`../../audience.md` lines 29 and 30 for owners who lift).
- Card 7 "For people with an old dog. UADC for short. A tip comes with its source, or we say we do not know yet. Follow @upagaindogs.": the owner's club line and the club's promise (`../../community.md`, "Club line", owner 2026-12-13, D1); the handle `../../community.md` line 3, not re-checked on live Instagram today. "Up Again Dog Club" is drawn by the tool on the last card.
- Caption: "Lifting is free" (page line 408), "a ramp needs room" (page line 410), "steps need a bed of about 23 in or lower" (page line 349, "beds up to about 23 in"); "Ask your vet first": VET-C; "Link in bio": stage 3 rule.
- Not sourced, so not claimed anywhere: a rule for when a ramp beats steps for any one dog (we do not know yet).

## Checks run
```
$ python brand/carousels/up-again/make_cards.py --selftest
  a banned word in a line is refused OK
  a health word with no 'ask your vet' is refused OK
  a title too long for the card is refused OK
  a keep card with no items is refused OK
  a designed card with no title is refused OK
  no word is under 30 px OK
  the real photos are named with their own labels OK
PASS
$ python brand/carousels/up-again/make_cards.py lift-ramp-or-steps
wrote experts/brands/up-again/pieces/lift-ramp-or-steps/4-cut.md
7 cards in brand/carousels/up-again/lift-ramp-or-steps
$ python pieces.py check up-again lift-ramp-or-steps
6-yes.md: the owner's words are not quoted and dated
$ python carousel_post.py post lift-ramp-or-steps   (dry run)
  caption:
Lifting is free, a ramp needs room, and steps need a bed of about 23 in or lower. Three ways up to the bed, and where each one goes wrong, with where we read it.
Keep this one for the day you choose. Which way up is your dog's?
Back or joint trouble? Ask your vet first. Link in bio.
  yes: Would you send this to a friend?
  SOCIAL_POST dial is auto: ok
  six stages done: REFUSED: 6-yes.md: the owner's words are not quoted and dated
  6-yes.md holds a yes: ok
  cards pass the card check: ok
  caption present and clean: ok
  daily limit and gap: ok
  not posted before: ok
  addresses are not checked in a dry run; --commit checks each one first
NOT SENT: dry run (1 problem(s))
$ python brand/carousels/up-again/make_cards.py measure-before-you-pick
wrote experts/brands/up-again/pieces/measure-before-you-pick/4-cut.md
7 cards in brand/carousels/up-again/measure-before-you-pick
$ python pieces.py check up-again measure-before-you-pick
6-yes.md: the owner's words are not quoted and dated
$ python carousel_post.py post measure-before-you-pick   (dry run)
  caption:
Measure before you pick dog steps. Four things: the bed, the room, the floor and the dog.
Ours suit beds up to about 23 in, take about 28 by 16 in of floor, stay put on wood and tile, and are for small dogs up to 25 lb. Not sure what suits yours? Ask your vet.
How high is your bed?
  yes: Would you send this to a friend?
  SOCIAL_POST dial is auto: ok
  six stages done: REFUSED: 6-yes.md: the owner's words are not quoted and dated
  6-yes.md holds a yes: ok
  cards pass the card check: ok
  caption present and clean: ok
  daily limit and gap: ok
  not posted before: ok
  addresses are not checked in a dry run; --commit checks each one first
NOT SENT: dry run (1 problem(s))
$ python brand/carousels/up-again/make_cards.py will-he-use-them
wrote experts/brands/up-again/pieces/will-he-use-them/4-cut.md
8 cards in brand/carousels/up-again/will-he-use-them
$ python pieces.py check up-again will-he-use-them
6-yes.md: the owner's words are not quoted and dated
$ python carousel_post.py post will-he-use-them   (dry run)
CAROUSEL will-he-use-them for @upagaindogs: 8 cards (DRY RUN, nothing is sent)
  caption:
"She just won't do it." Owners write that about old dogs and steps, so here is what they wrote, and what we do not know. We do not know a way that works every time. If he seems afraid or hurting, stop and ask your vet.
Has yours taken to steps, or not yet? Link in bio.
  yes: Would you send this to a friend?
  SOCIAL_POST dial is auto: ok
  six stages done: REFUSED: 6-yes.md: the owner's words are not quoted and dated
  6-yes.md holds a yes: ok
  cards pass the card check: ok
  caption present and clean: ok
  daily limit and gap: ok
  not posted before: ok
  addresses are not checked in a dry run; --commit checks each one first
NOT SENT: dry run (1 problem(s))
$ python brand/carousels/up-again/make_cards.py slide-wobble-price
wrote experts/brands/up-again/pieces/slide-wobble-price/4-cut.md
6 cards in brand/carousels/up-again/slide-wobble-price
$ python pieces.py check up-again slide-wobble-price
6-yes.md: the owner's words are not quoted and dated
$ python carousel_post.py post slide-wobble-price   (dry run)
  caption:
Do dog steps slide, wobble or cost too much? Three doubts owners wrote down, and a plain answer to each, with where it came from.
Ours stay put on wood and tile and are for small dogs up to 25 lb. Not sure what suits your dog? Ask your vet.
Which doubt is yours? Link in bio.
  yes: Would you send this to a friend?
  SOCIAL_POST dial is auto: ok
  six stages done: REFUSED: 6-yes.md: the owner's words are not quoted and dated
  6-yes.md holds a yes: ok
  cards pass the card check: ok
  caption present and clean: ok
  daily limit and gap: ok
  not posted before: ok
  addresses are not checked in a dry run; --commit checks each one first
NOT SENT: dry run (1 problem(s))
$ dash check (chr(8212), chr(8211)) over art.py, make_cards.py, the 4 spec.json, the 4 sets of stage files
22 files, 0 dash hits
$ banned words (cure, treat, prevent, heal, medicine, arthritis, spine, hip, back injury) over each spec.json and caption
no hits in any spec or caption; captions are 283, 282, 269 and 275 characters
```


## Seen
`brand/carousels/up-again/lift-ramp-or-steps/sheet.jpg` and every card at full size or in a 600 px montage, 2026-12-13 (stills): nothing cut off, nothing under 30 px, the source small at the foot of cards 1 to 5, the last card has none.

## Guessed
- Whether the drawn dog is enough, or a real buyer photo belongs on card 4: not decided. No real photo is used here.
- Card 2's picture (a hand coming in from behind the dog) is a stretch: it reads as "lifted", not as "lifts every night".
- Whether "Keep this" earns a save and the send line a send: not known.
- Card 5 is a dark card with no picture, to break the rhythm; whether it reads as a break or as a different brand is a guess.

## Owner's look
Not yet.
