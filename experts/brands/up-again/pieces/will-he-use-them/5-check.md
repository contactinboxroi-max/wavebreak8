# 5. Check: will-he-use-them

Cards made 2026-12-13 by `python brand/carousels/up-again/make_cards.py will-he-use-them` (output in `4-cut.md`). Redesigned the same day after the owner's "too basic and boring": the drawn dog on most cards, one owner's words a card, a dark card for the honest line, a keep this card and a send line.

## Caption
"She just won't do it." Owners write that about old dogs and steps. Swipe for what they wrote and what we do not know. We do not know a way that works every time. If he seems afraid or hurting, stop.
Link in bio. Has yours taken to steps, or not yet?

## Source of every claim (one line per card)
- Card 1 (cover) "Will an old dog use steps? A doubt owners repeat. Here is what they wrote, and what we do not know.": `../../audience.md` line 91 (its Reasoning line: "won't use them" is the doubt most repeated, read from four quotes on lines 78 to 80, not a count); `../../sources.md` P7.1a. Card source line: "owners' posts and pet articles, read 2026-12-02".
- Card 2 "She just won't do it.": `../../audience.md` line 78, S2 (MST3K forum, 2022-02-22: "No matter what we try, she just won't do it."), shortened to the part after the comma, `../../sources.md` P7.2a. "Is that your dog?" is a question.
- Card 3 "He just eats them, backs down, and jumps.": `../../audience.md` line 78, S3 (Straight Dope forum, 2022-11-21), quoted as written; `../../sources.md` P7.2b. The picture is a drawn dog standing with his back to the steps: no claim.
- Card 4 "A dog who hopped up for years may not know what stairs are for. One commenter wrote that. We do not know if it is why.": `../../audience.md` lines 81 to 82, S1 (Newsweek, 2021-11-29, quoting a commenter), a paraphrase of one commenter's guess; `../../sources.md` P7.3. No vet line on this card (it is on card 7).
- Card 5 (dark) "We do not know a way that works every time.": our own honest line, `../../sources.md` P7.4a (the page's lines 475 and 487 support it: "Some dogs need a few days"; "Some dogs walk straight up"). "If he seems afraid or hurting, stop.": our own safety line (the vet part is moved to card 7); the page's care line at line 478 says the same in other words.
- Card 6 "14 days to try them at home. If your dog is not going up on its own, full refund. Keep the steps.": the live page line 366 (`class="promise"`), word for word; the card splits it into a title (the first sentence) and a line (the rest), in order, nothing added. The page puts a check mark before it, not copied. Once only, on this card. No price on any card or in the caption. The picture is the drawn dog asleep on the bed above the steps: no claim.
- Card 7 (keep this) repeats the page's figures (beds about 23 in, small dogs up to 25 lb, 14 days) and the one vet line of the piece: "Afraid or hurting? Stop, and ask your vet how he should get on and off the bed." (VET-A and VET-B in one line, `../../sources.md` section B). "Send this to someone whose dog will not use steps": the send line; it states no fact.
- Card 8 "UADC for short. A tip comes with its source, or we say we do not know yet. Link in bio.": the club line and promise, owner 2026-12-13, D1 (`../../community.md`). "Link in bio" on the last card: the brief's stage 4 rule. WE DO NOT KNOW YET what the bio link shows today (`../../sources.md` P7.5, P3.4); the lead checks before posting.
- Caption: "She just won't do it." is card 2's quote; "we do not know a way that works every time" and "if he seems afraid or hurting, stop" are card 5; no price, no promise line, no health claim, no tag, review, comment word or giveaway.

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
`brand/carousels/up-again/will-he-use-them/sheet.jpg` and every card at full size or in a 600 px montage, 2026-12-13: nothing cut off, nothing under 30 px.

## Guessed
- Whether the doubt on card 1 is the one a buyer of our steps holds: the audience words are owners of other steps (audience.md).
- Whether the dark card 5 lands as the honest turn or as bleak.
- Whether the bio link goes to the page today.
- Whether cards 2 and 3 are a send ("that is my dog") as the dog studies suggest; the drawn dog is not a follower's dog and is not shown as one.

## Departs from the brief
- The brief's first-step snack method from the page is not on any card: the tool bans one of its words. Dropped; the lead decides.
- The brief's one card 4 (the honest line and the promise) is now two cards, 5 and 6, so each has one idea.
- The vet line is now one only, on card 7 (owner 2026-12-13: one disclaimer per carousel); card 4 has none.

## Owner's look
Not yet.
