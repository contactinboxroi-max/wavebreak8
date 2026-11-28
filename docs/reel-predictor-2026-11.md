# Reel predictor: the blind test, 2026-11-27 to 2026-11-28

Asked by the owner (2026-11-27): "test many reels from my feed on blind and adjust the predicter until it can
accurately predict a wide variety of videos with a high likelihood of success". Downloads approved: "Yes begin".

## The answer in one line
One question, judged blind, beats every fuller judgement: **would a viewer think of one particular person and send
this Reel to them?** On creators it had never seen, it picked the more viewed of two Reels from the same creator
about **65% of the time (80 pairs)**. A coin flip gets 50%. That is useful for choosing between our own ideas; it is
not accurate enough (75% was the bar) to promise views.

## How the test worked
- **Feed:** the store account's Reels feed in Chrome (@oldmanwinterco; no personal account is signed in on this
  computer). 104 creators read; median 19,126 followers (123 to 3.85 million). Marketing, comedy, skiing, music,
  magic, cooking, cars, brands. 9 creators were personal accounts Meta will not read.
- **Real numbers:** Meta's business discovery (our own key) gives every public creator's Reels with exact views. Each
  Reel is measured against its own creator's normal (the median of their Reels posted 7 to 120 days before), so
  account size drops out and what is left is the film.
- **Blind:** fresh AI judges saw only a sheet of frames (dense in the first 3 seconds), the words said, the kind of
  sound, the caption and the length. No names, no numbers. 4 Reels per creator, judged as a set.
- **Measure:** two Reels from the same creator where one had at least 2 times the other's views: did the judge pick
  the bigger one? Rounds of 15 creators; rules written down before each fresh round (`footage/predictor/
  preregistered.md`); a final round of 10 creators untouched until the end.
- **Known gaps:** Meta withholds the video of some Reels (likely licensed music). Their performance was the same as
  the rest (median 1.00 times normal both; 28% against 30% reaching 2 times), so leaving them out did not bias the
  test. Speech read in English, first 60 seconds.

## Results
| Round | What judged | Picked the bigger Reel |
|---|---|---|
| 1 (15 creators) | full judgement (hook, hold, send, replay, comments) | 61% of 62 pairs |
| 1 | no method at all | 60% |
| 2 (15, fresh) | my first adjustment (v1) | 55% of 66 |
| 2 | full judgement again | 53% |
| 1 and 2 | the Send score alone, inside the full judgement | 69% and 69% (ties left out) |
| 3 (15, fresh) | rule found on rounds 1 and 2: Send, ties to the longer Reel | 60% of 40, NOT confirmed |
| 3 | a judge asked only the Send question (v2) | 62% |
| final (10, untouched) | the Send-only judge, frozen | **68% of 40** |

- On the final round its top pick per creator was the real top Reel 5 times in 10 (chance 2.5), and Reels it rated
  4 or 5 for Send reached 2 times normal 6 times in 13 (46%), against 28% for all Reels.
- What did NOT predict: the first frame's stopping power, replay and loops, asking for comments, questions, how
  fresh a Reel is for its account (the creator's usual formula often made the biggest hits), length (65% on round
  3, then 42% on the final: luck), caption length, hashtags, posting time (52% to 58% over 1,329 Reels).
- The biggest hits were the creator's own formula at its strongest, or a moment people send to a named person.

## On our own films: it does NOT work
The same frozen judge on 40 of our posted Reels (sets of 4, measured against our median of 165.5 views): **43% of
23 pairs**, worse than a coin flip. It rated 19 of the 40 films 4 or 5 for Send; 16 of those 19 drew under 230 views.
Our films all name a person in their words ("send this to your ski crew"), so the judge rates them alike; what
separated our hits was the opening footage (dad-on, box-fall, the shop laugh: `experts/brands/old-man-winter/
results.md`, 2026-11-24 and the forward check of 2026-11-27). 23 pairs is small, but nothing here says the judge
helps us.

## Learning from results instead of rules: it does NOT work (2026-11-28)
The owner asked whether a judge could learn from results (and use Jev). Built and tested once, rules written
first (`predictor/preregistered.md`): 829 Reels from 58 creators, each measured with no judge (length, cuts per
second, motion and a face in the first second, brightness, colour, speech speed, words in the first 3 s, talk or
music, loudness, caption, posting time, the creator's recent run, hours since their last post) plus Jev's answers
on the words (sendable, for anyone, payoff, funny / useful / moved; about $0.05 in all). A model learned the weights
on 33 creators and was tested on 25 it never saw: **52.8% of 1,431 pairs, and 51.2% on the 80 pairs where the Send
judge got 65%.** A coin flip. Whatever makes one Reel beat its creator's others is not in these measurements or in
the words alone; only a judge looking at the film itself showed any signal.

## What it is for
- On other creators' Reels it is a filter that is right about 2 times in 3, not a forecast of views. On ours it has
  not shown it helps, so it does not decide what we make.
- Before posting, our one working sign is still the opening picture: films on an opening that already travelled were
  pushed 3 times in 11, films on new openings 0 times in 10 (2026-11-24 to 27).
- After posting, the real judge is the views at 3 hours (99% of pairs in our own history).
- Files: tools and methods in `predictor/` (the frozen judge: `predictor/methods/v2.md`), data in
  `footage/predictor/` (not in GitHub; it holds other creators' numbers and frames).
