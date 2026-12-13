# 5. Check: slide-wobble-price

Cards made 2026-12-13 by `python brand/carousels/up-again/make_cards.py slide-wobble-price` (output in `4-cut.md`). Redesigned the same day after the owner's "too basic and boring": a drawn picture on the doubts, a big price card in the middle, a real product photo on it, a keep this card and a send line.

## Caption
Do dog steps slide, wobble or cost too much? Three doubts owners wrote down, and a plain answer to each, with where it came from.
Ours stay put on wood and tile and are for small dogs up to 25 lb. Link in bio.
Which doubt is yours?

## Source of every claim, one line per card
- Card 1 (cover): the three doubts (slide, wobble, price) are in `experts/brands/up-again/audience.md` lines 83 to 89 (S12 reader letter 2023-12-18, S14 Whole Dog Journal 2017 updated 2020-04-30, S3 forum 2022-11-21, S2 forum 2022-02-22); sources.md P8.1. The "3" is the count of doubts.
- Card 2 "Owners worry about footing. Ours has a non slip bottom, so the steps stay put on wood and tile.": the page line 421, word for word in the second sentence (sources.md A6, P8.2b); "owners worry about footing" is audience.md line 83 (S12, S14); No vet line on this card (it is on card 5). Nothing is said about a dog's feet or that a dog cannot slip.
- Card 3 "One owner's plastic ramps and steps would bend at 40 lb. Rated for 75, the owner wrote.": audience.md line 85 (S3, Straight Dope forum, 2022-11-21; the owner wrote "ramps/steps that would bend from her 40lbs despite being rated for 75lbs"); "small dogs up to 25 lb" is live page lines 349 and 442 (sources.md A5); "A test rating for the foam? We do not know yet." is sources.md P8.3c (the supplier states no weight limit, page comment lines 656 to 657; we hold no test). No vet line on this card (it is on card 5).
- Card 4 (the big price) "$69. One set of ours. $119 for two sets.": the live page read 2026-12-13, lines 356 and 357 (also 341, 367); "ramps are $100's each" is audience.md line 89 (S2, 2022-02-22, a 2022 remark). The photo is the page's own product photo `cloudflare/upagain/public/img/steps-grey.jpg` (the grey steps as sold), with no label because it is ours. A price test may move the one set figure (`product data/brand_ab.json`, up-again-price-89-2026-12); the card is made and valid only for the day the page shows $69. No vet line on this card.
- Card 5 (keep this) repeats cards 2, 3 and 4: non slip for wood and tile, small dogs up to 25 lb, $69 for one set. "Send this to someone comparing dog steps": the send line; it states no fact. The same price caveat as card 4.
- Card 6 "UADC for short. A tip comes with its source, or we say we do not know yet. Link in bio.": the club line and promise, owner 2026-12-13, `community.md`; "Link in bio" is allowed on the last card by the brief's stage 4 rule.
- Caption: "small dogs up to 25 lb" and no vet line (one disclaimer per carousel, on card 5); "stay put on wood and tile" is the page line 421; no price figure in the caption (it can go stale), no promise line, no discount, no health claim, no "Comment DOG", no tag or review asked.
- Left out on purpose: "Step shape" (audience.md line 88; whether any step tilts is not known, sources.md A9, P8.5a). The page's promise line (stage 4 allows it once) is not on any card: the brief's P8 does not use it.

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
`brand/carousels/up-again/slide-wobble-price/sheet.jpg` and every card at full size or in a 600 px montage, 2026-12-13: nothing cut off, nothing under 30 px.

## Guessed
- Whether the drawn dog on cards 1 and 3 reads as "wobble"; it is the dog climbing, not a test of the steps.
- Whether a small product photo on a sand card does anything for the price card.
- Whether "we do not know yet" reads as honest or as a weak spot; whether the cards earn a send or a save.

## Owner's look
Not yet.
