# 5. Check: lift-ramp-or-steps

Cards made 2026-12-13 by `python brand/carousels/up-again/make_cards.py lift-ramp-or-steps` (output in `4-cut.md`). Redesigned the same day after the owner's "too basic and boring" (`docs/up-again-carousel-study-2026-12-13.md`): a drawn ink dog or a real photo on most cards, one title style, one idea a card, a dark card in the middle, a keep this card, a send line.

## Caption
Lifting is free, a ramp needs room, and steps need a bed of about 23 in or lower. Three ways up to the bed, and where each one goes wrong. Each card says where we read it.
Keep this one for the day you choose. Link in bio.
Which way up is your dog's?

## Source of each card's claim
- Card 1 (cover) "Lift, ramp or steps for your old dog? Three ways up to the bed, and where each one goes wrong.": live page `cloudflare/upagain/public/dog-stairs-for-older-dogs.html` lines 407 to 411 ("Your other choices, honestly": keep lifting, a ramp, other foam steps); `../../sources.md` P5.1. The one vet line of this piece is on card 6 (owner 2026-12-13: one disclaimer per carousel). The "3" is the count of options.
- Card 2 "Lifting is free." and the quote: live page line 408 ("It costs nothing, but you have to be there every time, day and night."; the card quotes the sentence up to "every time", the brief's words, and leaves off ", day and night"). "Some owners write that they lift every night": `../../audience.md` lines 29 and 30 (S6 Yahoo 2024-05-05, S4 Newsweek 2024-05-03), `../../sources.md` P5.2b. The vet line the brief put here is removed (one disclaimer per carousel, on card 6). The picture is the drawn dog and a drawn hand: no claim.
- Card 3 "A ramp is a long slope": live page line 410 ("A gentle slope instead of steps"). "way too big for a bedroom": `../../audience.md` line 87 (S3 Straight Dope, 2022-11-21), one owner, one ramp. "$100's each": `../../audience.md` line 89 (S2 MST3K, 2022-02-22), one owner's remark about ramps, not our price. Card 3 carries no health line: the owner (2026-12-13) asked for one vet line per carousel, kept on card 6.
- Card 4 "Four steps, 18 inches to the top", "beds of about 23 in", "small dogs up to 25 lb": live page line 349 and table lines 437, 438 and 442 (read 2026-12-13); `../../sources.md` A2 to A5. "Not for a taller bed": live page line 444. "if the price on the page is too much": the page has a price (`../../sources.md` A7); no figure is typed. "Link in bio": stage 3 rule of the brief, on this card only. No vet line on this card (it is on card 6). The drawn steps are the films' steps as sold (4 steps, 18 in).
- Card 5 (dark) "Some dogs ignore steps and ramps": `../../audience.md` lines 78 to 80 (S2 2022-02-22, S3 2022-11-21, S13 Mumsnet 2026-01-09). Owners' words, not a claim about our steps. No vet line on this card (it is on card 6).
- Card 6 (keep this): every line repeats a claim above: lift (card 2), ramp "a long slope, so it needs floor room" (card 3; the page line 410 says a ramp to the same height takes more floor space), steps (card 4), and the one vet line of the piece: "Back or joint trouble? Ask your vet first. A vet may point you to a ramp." (VET-C, page lines 410 and 478, `../../sources.md` section B). "Send this to the person who lifts him onto the bed every night": the send line asked for in the redesign; it states no fact (`../../audience.md` lines 29 and 30 for owners who lift).
- Card 7 "For people with an old dog. UADC for short. A tip comes with its source, or we say we do not know yet. Follow @upagaindogs.": the owner's club line and the club's promise (`../../community.md`, "Club line", owner 2026-12-13, D1); the handle `../../community.md` line 3, not re-checked on live Instagram today. "Up Again Dog Club" is drawn by the tool on the last card.
- Caption: "Lifting is free" (page line 408), "a ramp needs room" (page line 410), "steps need a bed of about 23 in or lower" (page line 349, "beds up to about 23 in"); no vet line in the caption (it is on card 6); "Link in bio": stage 3 rule.
- Not sourced, so not claimed anywhere: a rule for when a ramp beats steps for any one dog (we do not know yet).

## Checks run
Rerun 2026-12-13 after the owner's one disclaimer per carousel change (all four pieces, one log):
```
$ python brand/carousels/up-again/make_cards.py --selftest
  the real photos are named with their own labels OK
PASS
$ python brand/carousels/up-again/make_cards.py lift-ramp-or-steps
7 cards in brand\carousels\up-again\lift-ramp-or-steps
$ python pieces.py check up-again lift-ramp-or-steps
6-yes.md: the owner's words are not quoted and dated
$ python carousel_post.py post lift-ramp-or-steps   (dry run)
  six stages done: REFUSED: 6-yes.md: the owner's words are not quoted and dated
  cards pass the card check: ok
  caption present and clean: ok
NOT SENT: dry run (1 problem(s))
$ python brand/carousels/up-again/make_cards.py measure-before-you-pick
7 cards in brand\carousels\up-again\measure-before-you-pick
$ python pieces.py check up-again measure-before-you-pick
6-yes.md: the owner's words are not quoted and dated
$ python carousel_post.py post measure-before-you-pick   (dry run)
  six stages done: REFUSED: 6-yes.md: the owner's words are not quoted and dated
  cards pass the card check: ok
  caption present and clean: ok
NOT SENT: dry run (1 problem(s))
$ python brand/carousels/up-again/make_cards.py will-he-use-them
8 cards in brand\carousels\up-again\will-he-use-them
$ python pieces.py check up-again will-he-use-them
6-yes.md: the owner's words are not quoted and dated
$ python carousel_post.py post will-he-use-them   (dry run)
  six stages done: REFUSED: 6-yes.md: the owner's words are not quoted and dated
  cards pass the card check: ok
  caption present and clean: ok
NOT SENT: dry run (1 problem(s))
$ python brand/carousels/up-again/make_cards.py slide-wobble-price
6 cards in brand\carousels\up-again\slide-wobble-price
$ python pieces.py check up-again slide-wobble-price
6-yes.md: the owner's words are not quoted and dated
$ python carousel_post.py post slide-wobble-price   (dry run)
  six stages done: REFUSED: 6-yes.md: the owner's words are not quoted and dated
  cards pass the card check: ok
  caption present and clean: ok
NOT SENT: dry run (1 problem(s))
$ dash check over 22 files: 0 hits
$ banned words + disclaimer count
lift-ramp-or-steps: banned in spec [], in caption []; 'ask your vet' count spec+caption = 1; health words in caption []; caption 288 chars
measure-before-you-pick: banned in spec [], in caption []; 'ask your vet' count spec+caption = 1; health words in caption []; caption 241 chars
will-he-use-them: banned in spec [], in caption []; 'ask your vet' count spec+caption = 1; health words in caption []; caption 250 chars
slide-wobble-price: banned in spec [], in caption []; 'ask your vet' count spec+caption = 1; health words in caption []; caption 231 chars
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
