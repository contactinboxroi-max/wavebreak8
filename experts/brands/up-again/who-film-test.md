# Who-film test for Up Again

Status: Confirmed by the owner, 2026-12-13: the win line as written below ("Keep it", after being offered 5 points with 500 reached each and choosing to keep 10 points with 100 reached each), and the six films at one a day (owner: "Yes on the 6 films at 1 a day.", to the schedule table of 2026-12-13: day 1 2026-12-15 01:00 UTC takes-her-pillow owner, day 2 first-night-up child, day 3 wont-use-steps owner, day 4 takes-her-pillow child, day 5 first-night-up owner, day 6 2026-12-20 wont-use-steps child).

Owner, 2026-12-13: "make a film test that answers the biggest problem it can. Make as many films as you need, use all the tools a professional film maker would, download them if you need to."

Written on 2026-12-13, before any film is made and before any number is read (`docs/testing.md`, step 4). The plan this file serves: `docs/who-film-test-plan-2026-12-13.md`. A change to anything below is written here and dated before the first test film posts.

## Guess

The film that speaks to the person who lives with the old dog (the owner version) and the film that speaks to a grown child whose parent lives with the old dog (the child version) will be skipped differently. We do not know which one is skipped less.

## The one change

Three drawn stories: takes-her-pillow, first-night-up and wont-use-steps. Each story is made twice, so there are six films.

The only thing that differs inside a story is who the opening words speak to.
- Version owner: the opening words speak to the person who lives with the old dog.
- Version child: the opening words speak to a grown child whose parent lives with the old dog. The parent is "mom" or "dad" (American English). One word is picked and kept in all three stories.

Only two things change: the opening line (the first words on screen, from 0 to about 2.5 seconds) and the first line of the post caption. Everything else is the same: the drawing, the sound, the timing, the cuts and the end card. A tool checks this before the films are encoded (`brand/reels/up-again/who_diff.py`), not the eye alone.

## Compared with

The other version of the same story. Each story runs both versions, so differences between stories cannot make a false winner (`docs/testing.md`, step 5).

## The number that judges it

Per story: the skip rate (`reels_skip_rate`, from `python brand_post.py status --brand=up-again`) at 24 hours after that film's own post time. It is read only when the reach is 100 or more on both versions of the story.

Two second readings are written beside each film. They are never used to decide.
- Sends plus saves per 100 people reached, the same yardstick as `experts/brands/up-again/better-films.md`.
- The number of comments holding the word DOG on that film. The caption's last line asks for it. It is a lead only, because the count will be a handful.

## Win line

A version "wins a story" when its skip rate is at least 10 points lower than the other version's skip rate, with 100 or more people reached on both versions.

The audience "wins the test" when the same version wins at least 2 of the 3 stories (both of 2, if only two stories can be read) and the other version wins none.

Anything else is "no clear winner", and it is reported as that.

## Told us nothing

- Reach under 100 on either version of a story makes that story unreadable.
- Fewer than 2 readable stories ends the test as "told us nothing". It is said as that, never softened into a small win.
- A gap under 10 points is "no difference". It is not a small win.
- A handful is a lead, never a finding. A winner is repeated in a second round with new stories before it becomes a rule (`docs/testing.md`, step 7).

The honest limit, written in now: at about 100 people reached, a skip rate can wander by about 5 points either way. So a 10 point gap on one story is weak (about 1.5 standard errors). The test relies on the same direction showing up in several stories. "No clear winner" is the likeliest result. The test is built to be cheap and honest, not to be sure.

## Order and spacing

One film a day, at one fixed UTC time. With 3 stories S1, S2 and S3 (O is the owner version, C is the child version):

- Day 1: S1-O
- Day 2: S2-C
- Day 3: S3-O
- Day 4: S1-C
- Day 5: S2-O
- Day 6: S3-C

The two versions of a story are at least 3 days apart. A near copy of a film can hurt its twin: will-she-use-teach reached 23 people against 108 for its twin. That is a guess, not a finding, and it is the reason for the spacing.

With 2 stories: day 1 S1-O, day 2 S2-C, day 4 S1-C, day 5 S2-O.

Start no earlier than the day after the owner's yes. No other Up Again film is posted within 2 hours either side of a test film.

Known imbalance: with 3 stories the owner version goes first twice and the child version goes first once.

## Read dates

Each film is read 24 hours after its own post time, with `python brand_post.py status --brand=up-again`. Each read is written into `experts/brands/up-again/results.md` as one line:

`- who-film <film>: reach N, views N, skip N%, shares N, saved N, DOG comments N, read <UTC time>`

The real dates are set when the schedule is confirmed. For now: set when the schedule is confirmed. A read taken after 24 hours is marked late, with the hours it was late, and is still used. Each read has its own calendar item with a check, because past reads have often been 1.5 to 4 days late.

## What it cannot answer

It cannot say whether anyone pays, and it cannot say who watched. No film can be tied to a page visit or an order (`docs/testing.md`, line 67). Meta gives no profile visits for one Reel. The bio link is one address for every film. The page counts visits per source tag, never per film. The buy count has no source at all.

The money counts are written beside each film as context only, and they never decide: page visits by tag (`python gift_counts.py --up-again`), profile visits and link taps. The last record: 115 page visits, 0 PayPal orders opened and 0 paid for the week 2026-12-04 to 12-10.

What the test can say: which opening stops fewer thumbs, and so which audience to aim the next films at. The next lever after this one is the offer and the price, and the Shopping read is where that starts.

## Result

Empty until the last film is read.
