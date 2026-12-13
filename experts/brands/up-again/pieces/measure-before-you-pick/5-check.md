# 5. Check: measure-before-you-pick

Cards made 2026-12-13 by `python brand/carousels/up-again/make_cards.py measure-before-you-pick` (output in `4-cut.md`). Redesigned the same day after the owner's "too basic and boring": a drawn picture on each card, a big number card in the middle, a keep this card and a send line.

## Caption
Measure before you pick dog steps. Four things: the bed, the room, the floor and the dog.
Ours suit beds up to about 23 in, take about 28 by 16 in of floor, stay put on wood and tile, and are for small dogs up to 25 lb.
How high is your bed?

## Source of each claim (facts copied from the live page `cloudflare/upagain/public/dog-stairs-for-older-dogs.html` on 2026-12-13)
- Card 1 (cover) "Measure 4 things before you pick steps for an old dog: the bed, the room, the floor and the dog": the four are our own list; `../../sources.md` P6.1, STATUS OWN WORDS. The brief's "or a ramp" is left off so the cover does not name a ramp.
- Card 2 "Floor to the top of the mattress. Ours suit beds up to about 23 in.": page lines 385 and 489 (measure floor to mattress top), 349 and 385 ("beds up to about 23 in"), `../../sources.md` A4. A height rule for other brands: not stated, we do not know yet (P6.2c). The bracket in the picture only shows where to measure; it carries no figure.
- Card 3 (the big number) "about 28 by 16 in": page line 440 ("Footprint about 28 x 16 in"), `../../sources.md` A8. "A ramp to the same height takes more": page line 410 ("A ramp to the same height takes more floor space"). No ramp size is given anywhere, none claimed. No vet line on this card (the one vet line of the piece is on card 6). The bracket under the drawn steps is the run of the four steps; the 16 in is not drawn.
- Card 4 "A non slip bottom, so the steps stay put on wood and tile": page line 421, word for word, `../../sources.md` A6. Nothing is said about a dog's feet. The picture shows the steps on a wood strip and a tile strip.
- Card 5 "Small dogs, up to 25 lb. That is who ours are for.": page lines 349 and 442, `../../sources.md` A5 (the 25 lb limit is the owner's, 2026-12-01). The vet line is on card 6 only: "Not sure what suits your dog's body? Ask your vet." (VET-A, `../../sources.md` section B).
- Card 6 (keep this) repeats cards 2 to 5. "Send this to someone who is about to buy dog steps": the send line of the redesign; it states no fact.
- Card 7 "Want to ask more? UADC for short. A tip comes with its source, or we say we do not know yet. Follow @upagaindogs.": the owner's club line and the club's promise, 2026-12-13, `../../community.md` "Club line"; the handle `../../community.md` line 3, not re-checked on live Instagram today (no network). "Up Again Dog Club" is drawn by the tool.
- Caption: the four things are from the cards; the figures are the page's (lines 349, 421, 440, 442); no vet line in the caption (one disclaimer per carousel, on card 6). No link line (the brief leaves "Link in bio" out of P6 on purpose), no price, no promise, no tag or review asked.

## Departures from the brief
- Card 1 leaves out "or a ramp" (brief line 133), so the cards that name a ramp are card 3 and card 6's neighbour text only in card 3; card 3 has no vet line now (owner 2026-12-13: one disclaimer per carousel, on card 6).
- The brief's "One owner's dog lost footing on a stair" (audience.md line 83, S12) is not used: a fear story from one owner; the floor card claims only that the steps stay put.
- "about 23 in" and "small dogs up to 25 lb" are the page's words (`../../sources.md` P6.2b and P6.5a).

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
`brand/carousels/up-again/measure-before-you-pick/sheet.jpg` and every card at full size or in a 600 px montage, 2026-12-13: nothing cut off, nothing under 30 px.

## Guessed
- The bed card's bracket runs to the mattress top of a drawn 21 in bed, and the card says "up to about 23 in": the page's figure is a limit, the drawing is one bed.
- Whether the big "about 28 by 16 in" reads as the break in rhythm or as a spec sheet.
- Whether "Follow @upagaindogs" is the handle as it is live today.

## Owner's look
Not yet.
