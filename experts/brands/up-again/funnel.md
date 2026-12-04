# Up Again: the viewer's path, layer by layer

Owner, 2026-12-04: "I want to peel the onion layer by layer. Find all the micro thoughts and tiny yeses, undeniable
conditions that have to be met in order for the person to take the next step in the funnel. Find potential leaks, and
fix according to testing.md. Start with the first layer."

The one home for this walk. Each layer lists the viewer's small thoughts in order, the condition each one needs, what
our films show, the leaks, and the fix by `../../../docs/testing.md`, naming which of its four ways was used (measure,
compute, judge, test). Film numbers live in `results.md`; tests and settings in `carried-over.md`.

## The layers
Counts for 2026-12-01 to 2026-12-04: Meta's account numbers, read 2026-12-04, and the page's own count.
1. **Shown, then stopped:** Instagram puts a film in front of someone, who stays past the first 3 seconds. 564
   reached; skip rate 38.3% to 73.3%.
2. **Watched:** stays to the end. Average watch 4.3 to 7.8 s.
3. **Moved:** sends, saves, comments, follows. 0 sends, 0 saves, 0 comments on 9 films; 1 follower.
4. **Curious:** opens the profile. 3 visits, about 4 for each 1,000 views (the mask brand's rate too).
5. **Taps the bio link:** 2.
6. **Believes the page** (the nine beliefs, `../../../docs/upagain-necessary-beliefs-2026-12-01.md`): 10 visits not
   ours since 2026-12-03, when the page began counting.
7. **Buys:** buy tap, PayPal, paid. 0.
8. **Keeps it:** delivery, the dog uses them, no refund. None yet.

## Layer 1: the first three seconds
**Judged on:** reach for each film (was it shown at all), then skip rate, which Instagram defines as the share of
views that left in the first 3 seconds (`../../../research/findings/2026-11-30-q-0133.md`). Skip rate is verified as
the number that decides whether Instagram pushes a film (`carried-over.md`, section 1).

**Read for this walk (2026-12-04, about 10:15 UTC):** the 9 posted films, downloaded from Instagram, and the 8 queued
films in `brand/reels/up-again/`. Frames at 0, 0.5, 1, 1.5, 2 and 3 seconds; loudness in half second steps (ffmpeg);
first frames looked at by Claude at phone width (390 px). Claude cannot hear the films: loudness is measured, what
the sound is comes from each piece's `5-check.md`.

### The viewer's small yeses, in order
| # | Moment | The thought (the tiny yes) | The condition it needs | What our films show | Status |
|---|---|---|---|---|---|
| 0a | before the viewer | Instagram: "is this new, and fit to show?" | an original film, not a near copy of one already posted (Instagram's own rule: of identical posts only the original is recommended, `../../04_platforms/METHOD.md`, Reuse) | 6 films reached 30 to 129 people. 3 reached 2 to 14: c-her-hand and e-he-waits (posted 30 minutes apart, each starting from the same still as an earlier film) and will-she-use-teach, the same film as will-she-use with only the words changed: 14 reached against 106 (13%) | **possible leak 1, one case; the cause is not known** |
| 0b | before the viewer | Instagram: "who might want this?" | the people it is tried on include US adults who own a small old dog, the only people who can buy | measured for three films (the owner's screenshots of the app, 2026-12-04, `results.md`): B "2 a.m." Iran 67%, US 4.4%; climb-again mostly Europe, US 6.8%, ages 45 to 64 50.8%; will-she-use US 43.3% but ages 13 to 17 52.8% and under 25 77.2%. None reached many US adults. The API gives none of this at this size | **leak 3, measured on three films** |
| 1 | 0 to 0.5 s | "Something moved. I heard something." | sound and motion from the first moment | the 3 films with almost no sound in their first 1.5 s (loudest moment -28.5 to -23.4 dB) skipped 58.6%, 62.3% and 58.9%; the 3 with a clear sound by 1.5 s (loudest -3.2, -2.8 and -1.1 dB) skipped 42.1%, 38.3% and 47.6% | **leak 2, closed for the queue** |
| 2 | 0.3 to 1 s | "That's a dog like mine: small, and old." | a small dog that looks old at a glance | judged: the AI terrier has no grey muzzle and stands alert, so it reads as a dog, not an old dog; only the words give the age ("14 years", "He's 15") | lead, judged only |
| 3 | 0.3 to 1.5 s | "Something is wrong, and I know that feeling." | the first picture shows the problem: the dog down, the person up | B "2 a.m." is the one first frame that shows it (the dog asleep on the floor on her slippers, she asleep in the bed): the lowest skip, 38.3%. Four films open on one other picture, a woman smiling down at a dog looking up, which reads as a sweet moment, not a problem | open (the opening picture row in `carried-over.md`); cannot be split from sound yet |
| 4 | 0 to 1.5 s | "It's real", or "it's openly a drawing" | no uncanny AI look | 7 films are photo-real AI with Meta's label; the 6 drawn films from 2026-12-04 are openly drawings. Strangers under the mask films wrote "Straight AI slop" (`../old-man-winter/results.md`, 2026-11-26) | open; the labels are honesty and never tested |
| 5 | 0 to 1.5 s | "This isn't an ad." | the product is not the first thing seen | will-she-use opens on the product photo (47.6%); all 6 drawn films show the steps beside the dog in the first frame | open, untested |
| 6 | 0.5 to 3 s | "I can read it, and I want the answer." | words big enough to read at phone size in the time shown, clear of Instagram's buttons, leaving a question open | all readable at 390 px; the smallest is stopped-asking's second line, "He stopped asking to come up." All inside studio.SAFE (`studio.check`) | no leak found |
| 7 | 3 s | "I'll give it a few more seconds." | 0a to 6 met | the skip rate itself | |

### What these numbers can and cannot say (computed 2026-12-04)
- **Silent against sound:** 319 views at 60.3% skip against 455 views at 42.0%, a gap far beyond chance. But the
  silent three share one opening picture and one look, while the sound three differ in picture, words and format.
  The one fair pair is climb-again against A: the same opening picture. A (no sound, a small serif "Every night.")
  skipped 58.9%; climb-again (music from the first frame, a larger "He used to just jump.") 42.1%, also beyond chance
  (95%). Sound and words changed together, so this is a lead, not a finding (testing.md step 7).
- **The smallest gap these counts can show:** at about 120 views a film, two films' skip rates must differ by about
  12.6 points before the gap is beyond chance (95%). To see a real 10 point gap 8 times in 10 takes about 381 views an
  arm, about 3 films an arm at today's reach. The opening words test's win line (10 points, written before the data)
  sits inside that noise, so a gap of 10 to 12.6 points there is a lead, not a finding.
- **B against climb-again** (38.3% against 42.1%) is within chance: whether B's picture (the problem shown) adds
  anything beyond the sound cannot be told yet.

### Leaks and fixes
**Possible leak 1: near copies may reach almost no one (0a). Not known; corrected 2026-12-04 after the owner asked
"How do you know?".** Way: measure, on the owner's date. What is measured: will-she-use-teach reached 14 people against
its original's 106 (Meta, read about 10:10 UTC and again about 11:00 UTC, unchanged; 7 and 9 hours after posting),
and it is the same film with only the opening words changed (frames compared). What is not known is why. Three
explanations fit the one case: Instagram held it back as a copy; its own first viewers swiped away more (73.3% of 16
views) and Instagram widens only a film its first viewers stay with, which is the very thing the words test measures;
or posting two hours after another film (c-her-hand and e-he-waits reached 2 and 3 people without being copies, posted
30 minutes apart). Instagram's published rule covers identical posts, and these differ in their words, so it does not
settle it. The owner's rule (2026-12-04, calendar `up-again-read-opening-words`: "Ok. Leave as is", then check on
2026-12-06 at 24 hours how many people the copies reached, "and if very few, stopping copies") is the right way to
know: the queued copies (lights-out today 17:00 UTC, bed-fit-mine, lights-out-plan, lights-out-proud) add three more
cases by then. lights-out against stubborn-dog: the same caption (checked word for word) and, to the eye, the same
picture and words in the first 3 seconds (the drawn lines wobble differently, so not identical pixels), different
from 3 s to 13 s, and the same last 2 seconds. An earlier version of this file proposed holding the four copies; that
is withdrawn, since it would remove the cases that answer the question.

**Leak 2: silent openings (1).** Way: measure, done above. Already closed: all 8 queued films carry sound from the
start (mean -20.3 to -21.9 dB over the first 3 seconds; the loudest moment in the first half second -6.2 to -14.0 dB
on the four checked). Setting kept: sound from the first frame. Written as a lead in `carried-over.md`, on the human
sound row. No post is spent testing it now: it is a detail, and testing.md step 3 puts big levers first.

**Leak 3: the films reach people who cannot or will not buy (0b). Measured on three films.** Way: measure. The API
returns nothing at this size, so the owner read each Reel's Audience tab in the app (2026-12-04, `results.md`):
- B "2 a.m." (posted 3:20 a.m. US Eastern, AI scene): 67% Iran, 4.4% US; mostly ages 25 to 44.
- climb-again (4:03 p.m. US Eastern, AI scene): mostly Germany, the UK and the Netherlands, 6.8% US; 45 to 64: 50.8%.
- will-she-use (8:07 p.m. US Eastern, product photo and text cards, no AI): 43.3% US, but 13 to 17: 52.8%, and 77.2%
  under 25.

Up Again ships to US addresses only, and a $69 purchase by PayPal is an adult's. Each film went to a different crowd,
and none to many US adults. Why is not known: the hour, the look (AI scene against product cards) and the words all
changed between them. The account's own Audience page covers followers only (1 follower, "Data is currently
unavailable", the owner's screenshot 2026-12-04), so each film is read on its own Reel's Audience tab, in the app only.

What it does to the tests: every skip rate so far was measured on a crowd that differs from film to film, so a
difference between two films may be the crowd, not the film (testing.md step 5 asks that the rest stay the same).
The opening words and feeling reads (2026-12-06 and 07) compare films whose crowds are not known, so a gap there
says little about the films themselves.

Can the API give this? No (tried 2026-12-04, owner: "Can't you get this data from the API key?"). Per Reel, Meta
allows no country or age split at all: its error lists the only splits allowed, "follow_type, surface_type,
action_type, story_navigation_action_type". For the whole account it offers country, age and gender, but only for
"this_week" and "this_month" since version 20 (the other timeframes are refused), and both return no data for this
account, and for the mask account too. So each film's crowd is in the app only.

Fix, cheapest first (testing.md step 2):
1. ~~Read each film's Country and Age tabs at its 24 hour read~~ **withdrawn the same day** (owner: "What problem
   will that solve? And how do you know?"). It solves only a reading problem, not mistaking a crowd for a film; it
   puts no buyer in front of a film. That the crowd changes the skip rate is reasoning, not measured; and with three
   films on three crowds it would most likely show only that no two films are comparable, which is already known.
   Not worth the owner's screenshots.
2. **Research,** aimed at the real problem (measured on three films: no film reached many US adults): what decides
   the country and age of a new account's Reel audience, and what moves it without ads. `research/` question q-0197
   (priority 1). Not known whether it finds anything: earlier platform questions here often ended with no public
   source (view to profile visit, 2026-11-23; Trial Reels reach, 2026-11-24; the AI label's effect, q-0070). Any lever
   it names is still a guess until tried, and reading a try needs the app.
   **Answered 2026-12-04** (`../../../research/findings/2026-12-04-q-0197.md`): Meta names no country or age rule for
   a Reel's first viewers; it says they are matched by interest (people who engaged with similar Reels), so the film's
   look picks the first crowd and no organic setting picks the country. Two documented controls, neither measured for
   reach by anyone: a collab post with a US account (shown to that account's followers; needs a partner who accepts)
   and the account's minimum age (removes viewers under it; brings no one in). Location tag, hour, hashtags and Trial
   Reels: no source that they move the country. Both controls are the owner's to decide (outreach; an account setting).
   Collab: owner, 2026-12-04, "No" to finding partner accounts. Minimum age: not yet decided.
   **Owner, 2026-12-04: "Yes" to screenshots of who the drawn look reaches** (stubborn-dog and lights-out, Country
   and Age tabs at 24 hours; calendar `up-again-drawn-crowd`, 2026-12-05, with its bar written before the data).
   This differs from fix 1: it reads which look reaches buyers, the lever q-0197 left, not skip rates.
3. A paid ad chooses the country and age, a feature of Meta's ad tool; organic posting cannot. The owner's "no ads
   yet. we start organically" (2026-12-01) stands; said once here, not proposed.

**Not leaks yet, still to test (already rows in `carried-over.md`):** the first picture showing the problem (3), the
old look of the dog (2, judged only), the AI look against the drawn one (4), the product in the first frame (5). Each
waits its turn behind the big levers (testing.md step 3).

## Layer 2: watched to the end
**Judged on:** how much of the film the people who stayed past 3 seconds watched. Meta gives average watch time for
all views and the skip rate; the stayers' share is computed (testing.md: compute). The skippers watched 0 to 3 s each,
so the stayers' average lies between two bounds; over 100% means they watched it again. `python brand_post.py status`
prints it for every film since 2026-12-04 ("past 3 s: X% to Y% of it"). Why it matters: Instagram names average watch
time among its top signals (`../../../research/findings/2026-11-30-q-0133.md`); on 39 mask Reels, average watch
seconds ranked a pushed film above one that was not 68% of the time, weaker than skip rate's 83% (`carried-over.md`,
section 1).

**Read for this walk (2026-12-04, about 11:00 UTC):** Meta's numbers for the 9 posted films; frames every 0.5 s of the
6 with over 100 views and of two queued drawn films (stubborn-dog, stopped-asking); shot changes found by ffmpeg; the
card words and timings of will-she-use from its script (`brand/reels/up-again/reel_will_she_use.py`).

### What was measured (computed 2026-12-04)
| Film | Length | Watched, all views | Stayers past 3 s watched |
|---|---|---|---|
| B "2 a.m." (one shot) | 6.0 s | 85% | 108% to 139% |
| A "every night" (one shot) | 6.8 s | 72% | 111% to 175% |
| night-pain back (41 views) | 10.3 s | 66% | 118% to 159% |
| night-pain floor | 10.9 s | 50% | 89% to 135% |
| climb-again | 12.7 s | 62% | 90% to 107% |
| will-she-use (product cards) | 9.8 s | 48% | 63% to 91% |

will-she-use-teach (17 views), c-her-hand and e-he-waits (3 each): too few to read. Lengths of the five films posted by
hand were measured on the Reels downloaded from Instagram (no repo file), the rest on the repo file.

**What it says:** on 5 of these 6 films, the people who got past 3 seconds watched to the end or near it (worst case
89% to 118%), and on the two one-shot films of 6 to 7 seconds they watched it again. So for these films the viewer
is lost in the first 3 seconds (38.3% to 62.3% left there), not after. The one exception is will-she-use, the film of
product cards: even in the best case its stayers left with about 1 to 3.6 seconds still to play.

**What it cannot say:** it is an average: a few who watch twice can hide many who left halfway. One film's exception
cannot be split from its causes: will-she-use differs in everything (no dog, product from the first frame, fast
cards, a sales card at the end). And it says nothing yet about the 15 s drawn films now queued, the first this long.

### The viewer's small yeses, in order (3 s to the end)
| # | Moment | The thought (the tiny yes) | The condition it needs | What our films show | Status |
|---|---|---|---|---|---|
| 8 | 3 s on | "I still don't know how this ends." | the first words leave a question the next shots keep open | "2 a.m. Again." (what happens?), "He used to just jump." (and now?), "He's 15. He does not accept help." (so how does he get up?). will-she-use answers its own question in its words at 1 s ("A 3 day plan.") and spends the rest listing the plan | judged only |
| 9 | every few seconds | "Something new is happening." | a new picture, move or line before attention runs out | the longest stretch with nothing new: climb-again 3.5 to 7.4 s (the dog sits and looks up), floor about 3.5 to 6.5 s; the drawn films change at least every 2.5 s, then end on a still card for 2.5 s. climb-again's stayers still watched 90% to 107% | no leak found |
| 10 | as words show | "I can read this in time." | words held long enough. Netflix's limit for adult subtitles: up to 20 characters a second (its English timed text style guide, read 2026-12-04) | the AI films hold one short line the whole film (2 to 3 a second); the drawn films 12 to 14; will-she-use 18.6 (its opening, 41 characters in 2.2 s) and 17.2 (31 in 1.8 s; 25.6 counting the Day pills) | close to the limit on will-she-use only; a lead |
| 11 | when the product shows | "This is turning into an ad." | the product comes as the answer to the dog's problem; the sales card last and short | B, A, back and floor show no product and no sales card; climb-again brings the steps at 7.5 s as the answer and has no sales card; will-she-use is the product from the first frame and ends on 2.6 s of "A buyer's own photo" and "Link in bio"; all 8 queued films end on 2.5 s of the same card | **possible leak 4**, one film |
| 12 | the last beat | "Aww. That's what I hoped." | the last beat answers the question with a feeling | climb-again: he climbs up to her; B: she strokes him; floor: he lies on the floor, no answer; the drawn films: he sleeps on the bed, then the card | judged only |
| 13 | the end | "Again." | the end runs back into the start | B and A (one shot, 6 to 7 s): watched again (above) | measured on two films |

### Leaks and fixes
**Possible leak 4: the sales card at the end (11). One film; the cause is not known.** Way: measure, on reads already
on the calendar. will-she-use is the only posted film with the card and the only one whose stayers left before the
end, but it differs in everything else too. It matters now because all 8 queued films end on the card, from 12.5 s of
15 s on the drawn ones, and it is where the film asks for the link (layer 5: 2 link taps so far). Written before
their data, on the calendar read of 2026-12-06 (`up-again-read-opening-words`): a drawn film whose best case reads
under 83% of the film (12.5 of 15 s) lost its stayers at or before the card; a worst case of 90% or more means they
watched it; between, told us nothing. No new film and no screenshot: `status` already prints it.

**Not a leak on these counts:** stretches of up to 4 s with nothing new (9), the end of a short one-shot film (13).
**Still to test, already rows in `carried-over.md`:** length (the drawn films are 15 s, against 6 to 13 s measured);
"Link in bio" on the last card only. Each waits its turn behind the big levers (testing.md step 3).

**Follow it down (testing.md step 8):** watching to the end has brought no sends, saves or comments on any of the 9
films, B included, whose stayers watched it more than once. So between here and a sale, the next leak to open is
layer 3.

## Layer 3: moved (sends, saves, comments, follows)
**Judged on:** sends and saves for each 100 reached (`../../../social/CLAUDE.md`; Instagram names sends per reach
among its top signals, `../../../research/findings/2026-11-30-q-0133.md`); comments and follows beside them. Meta gives
shares, saves, likes and comments per Reel; follows only for the account.

**Read for this walk (2026-12-04, about 11:00 UTC):** Meta's numbers for the 9 posted films (`brand_post.py status`).
What old dog owners do under the niche's big posts is already read, not read again: `evidence.md` (11 references with
their share counts) and `../../../research/findings/2026-12-02-q-0196.md` (976 comments on 5 posts).

### What was measured
- **All 9 films:** 606 reached, 797 views, 16 likes, 0 shares, 0 saves, 0 comments; 1 follower for the account. About
  400 people stayed past 3 seconds (views times one minus the skip rate) and, by layer 2, mostly watched to the end.
- **Likes for each 100 reached:** A 5.5 (6 of 109), climb-again 2.8, B 0.8, floor 0.9, will-she-use 0.9; back 10 (3 of
  30). Too few to tell films apart.
- **Is zero a leak at this size? Computed:** at our own mask account's rate (0.24 sends and saves for each 100 reached,
  q-0133) 606 reached would bring about 1.5, and none happens 23% of the time: zero is ordinary for us. At the large
  brand average (1.05 for each 100) it would bring about 6.4, and none happens 0.17% of the time: we are below that
  beyond chance. To tell 0.24 from 1.05 between two kinds of film takes about 1,530 reached on each side (95%, 8 times
  in 10), about 15 films a side at today's reach. So this layer is read pooled over many films, never film by film.
- **The niche's big posts (`evidence.md`, E1 to E10):** shares for each 1,000 views 0.9 to 33.8, middle 5.6. These were
  picked for their views, so they are the winners, not a bar. None is recorded there as AI-made. Under 5 of them (q-0196)
  82% of comments are a feeling or the owner's own dog's story, 3% tag someone, 7% name a fix.

### The viewer's small yeses, in order
| # | Moment | The thought (the tiny yes) | The condition it needs | What our films show | Status |
|---|---|---|---|---|---|
| 14 | during | "That's my dog", or "that's Mom's dog." | the viewer has, or knows, a small old dog, and sees one doing a thing they know | the crowd: B 67% Iran, will-she-use 52.8% aged 13 to 17 (layer 1, leak 3); the dog: the AI terrier does not look old at a glance (layer 1, row 2); the moments (2 a.m., the failed jump, sleeping on the floor) are ones owners describe in `audience.md` | rests on leak 3 |
| 15 | the end | "Aww", or a laugh. | the last beat pays the feeling off | the AI films end tender with the problem still there: she lifts him up (A, back), strokes him at the bedside (B), or he lies alone on the floor (floor); climb-again ends on him climbing up by himself; the drawn films on a laugh ("His idea, obviously."). Corrected 2026-12-04 after looking at A and back frame by frame | open: the feeling test (still-jumps, stopped-asking against the pride films, read 2026-12-07) |
| 16 | after | "Someone should see this." | a person comes to mind, and sending it costs nothing socially | 3% of comments under the big posts tag someone (q-0196); a sent film says something about the sender | judged only |
| 17 | after | "Sending this doesn't make me look like I'm forwarding an ad, or AI." | no sales card, nothing that reads as fake | 7 films carry Meta's AI label; will-she-use and all 8 queued films end on "Link in bio"; under the AI mask films strangers wrote "Straight AI slop" (`../old-man-winter/results.md`, 2026-11-26) | lead, not measured here |
| 18 | after | "I'll need this later." (save) | something useful to come back to | only will-she-use (the 3 day plan) offers it: 0 saves of 106 reached | one film |
| 19 | after | "Mine does that too." (comment) | room for the owner's own story | the captions ask for it ("Where does your old dog sleep now?"): 0 comments | judged only |
| 20 | after | "I want more of these." (follow) | a promise of what comes next | `promise.md` lists candidates, none measured; 1 follower | open |

### Leaks and fixes
**No leak can be shown in this layer yet.** Zero is what our own past rate predicts at 606 reached (23%), and a film by
film read needs about 15 films a side. Way: compute, done above. What this layer does show: every condition here
rests on layer 1's leak 3 (the right crowd); a viewer with no old dog has no one to send it to and no story to tell.

**Fix, cheapest first (testing.md step 2):**
1. Measure, pooled: `status` already prints "sent+kept/100" for each film. The first send or save on any film is
   written in `results.md` as a lead, with its crowd. The feeling test (read 2026-12-07) adds the sends and saves of
   each feeling's films together beside its skip rate; at today's reach that says little, and it is said so. That
   read was on no calendar; added 2026-12-04 (`up-again-read-feeling`, 2026-12-07).
2. Biggest lever first (step 3): who sees the films (leak 3) and the feeling (the queued test) come before any part of
   a film aimed at sends.
3. **A lead, not proposed:** the niche's big posts are owners' own clips, none recorded as AI-made, and their comments
   are owners' own dog stories; ours are AI or drawn. Footage found online is the owner's first choice
   (`carried-over.md`, section 2), but reposting others' clips loses reach (`../../04_platforms/METHOD.md`, Reuse), so
   a real film needs footage with the rights to post it. Said once here.

**Follow it down (testing.md step 8):** 3 profile visits and 2 bio link taps came without a single send, save or
comment, so some viewers skip this layer and go straight to the profile. Layer 4 is next.

## Layer 4: curious (opens the profile)
**Judged on:** profile visits for each 1,000 views. Meta gives profile visits for the account by day only, never for
one Reel (`../../../docs/testing.md`), so a film cannot be judged on this alone.

**Read for this walk (2026-12-04, about 11:30 UTC):** Meta's account numbers by day; the page's own count by source
(`python gift_counts.py --up-again`); the captions in `product data/reel_schedule.json`. Already worked out, not again:
how many views it takes to see a change in profile visits (`../../../research/findings/2026-11-23-q-0039.md`), and the
mask brand's comment word (`carried-over.md`, section 1, corrected today).

### What was measured
| Meta's day | Views | Reached | Profile visits | Bio link taps |
|---|---|---|---|---|
| 2026-12-01 | 144 | 115 | 0 | 0 |
| 2026-12-02 | 482 | 341 | 3 | 2 |
| 2026-12-03 | 145 | 121 | 0 | 0 |
| 2026-12-04 (so far) | 1 | 1 | 0 | 0 |

- **3 visits for 772 views, 3.9 for each 1,000, all on one day.** Whether any were the owner's own other accounts on the
  day the account was set up is not known. The mask brand had 5.4 for each 1,000 (55 on 10,177 views, 2026-11-16 to
  11-23) and 2.1 (15 on 7,027, 11-23 to 11-25): at those rates 772 views bring about 2 to 4, so 3 is ordinary.
- **Since the page began counting (2026-12-03), Instagram sent it 0 visits;** the 10 counted came from Facebook (8)
  and elsewhere (2).
- **Can a change be seen here? Computed in q-0039:** a doubling of profile visits needs about 4,300 views a side; at
  today's 150 to 480 views a day that is 9 to 29 days a side. Only a large change shows, and slowly.

### The viewer's small yeses, in order
| # | Moment | The thought (the tiny yes) | The condition it needs | What our films show | Status |
|---|---|---|---|---|---|
| 21 | the end | "Where do I get those?" | the steps are seen working, so there is a thing to look for | 4 of the 6 films read (B, A, floor, back) show no steps at all; climb-again shows them from 7.5 s, will-she-use from the first frame; all 8 queued films show them | lead, judged: the first films gave a viewer nothing to look for |
| 22 | the end | "I need that, now." | a small old dog at home who cannot get up, in the US | layer 1, leak 3: most viewers so far were outside the US or under 25 | rests on leak 3 |
| 23 | the end | "There's more where this came from." | a face, a dog or a series the viewer would want again | no recurring dog yet (`carried-over.md`, "Not carried over"); the drawn films share one dog from 2026-12-04 | open |
| 24 | the end | "I know where to tap." | an ask that says where: "Link in bio", the account name | Instagram shows the name under every Reel; "Link in bio" only on will-she-use's last card and on all 8 queued; no caption says where to buy | open (the "Link in bio" row in `carried-over.md`) |

### Leaks and fixes
**No leak can be shown in this layer yet.** 3 visits on 772 views sits inside our past rates, and only a doubling
could be seen, in weeks. Way: compute, done above.

**A lead (21):** the first films showed no steps, so even a viewer who felt the problem had nothing to look for. From
2026-12-04 every film shows the steps and ends on "Link in bio". That is many changes at once, so it is a lead, never a
test: the weekly count (calendar `up-again-weekly-count`, 2026-12-10) compares profile visits for each 1,000 views
against 2026-12-01 to 03 (3 on 772).

**A path around this layer, already tried on the masks:** a comment word answered with the link by message skips the
profile. It works on the key (`carried-over.md`, section 1, corrected today), but no stranger commented the word in
its first two and a half days on the masks, and Up Again has no comments at all (layer 3). Not proposed.

## Layer 5: taps the bio link
**Judged on:** bio link taps for each profile visit (Meta's account numbers by day), then the page's visits tagged
`ig` (`python gift_counts.py --up-again`, since 2026-12-03).

**Read for this walk (2026-12-04, about 11:40 UTC):** the profile from Meta (name, bio, link, counts), the 9 grid
covers and the profile picture downloaded from Meta and laid out 3 across in the grid's shape; the Facebook Page's
fields.

### What was measured
- **3 profile visits, 2 bio link taps, both on 2026-12-02;** none since. Whether they were the owner's own on the day
  the account was set up is not known. The mask brand: 73 visits, 9 taps. Nothing can be computed on 3 visits.
- **The profile today:** name "Up Again | Dog Stairs for Bed"; bio "Bed steps for small old dogs (up to 25 lb)" / "Your
  dog uses them within 14 days, or your money back. Keep the steps." / "Does your bed fit? Check below"; link
  https://upagaindogs.pages.dev; 1 follower, 9 posts; the picture is the words "Up Again" on navy, no dog.
- **The Facebook Page's link now reads https://upagaindogs.pages.dev/** (calendar `up-again-facebook-link`, already marked done).
  Facebook sent the page 8 of its 10 counted visits; Instagram 0.

### The viewer's small yeses, in order (on the profile)
| # | Moment | The thought (the tiny yes) | The condition it needs | What our profile shows | Status |
|---|---|---|---|---|---|
| 25 | first second | "This account is about my problem." | name, picture and first bio line say old dog and bed steps | the name and first line say it; the picture is the brand's words, no dog | no leak found, judged |
| 26 | the grid | "There's more like this, and it's about steps." | covers that read in the grid and show the steps working | the grid shows each cover's middle in a 3:4 shape since early 2025 (trade reports: Social Media Today, Kapwing; checked 2026-12-04, not Instagram's own page). Laid out that way, the top line of words is cut on 7 of 9 covers; 7 of 9 are the same AI woman, dog and bed, none with steps; 2 show the steps alone on a dark card | **lead, judged** |
| 27 | the counts | "Other people trust this." | some proof: followers, comments, buyers | 1 follower, 0 comments; the one buyer's photo is inside the films only | open; never bought (root `CLAUDE.md`); grows only with the layers above |
| 28 | the bio | "There's a reason to tap now." | the bio promises something on the other side | the fit check ("Does your bed fit? Check below") and the 14 day promise | no leak found, judged; the promise itself is never tested (`carried-over.md`, section 2) |
| 29 | the link | "This link looks safe." | an address that looks like a real shop | upagaindogs.pages.dev, a free host's address, not a .com | lead, judged; a domain costs money, so the owner's |
| 30 | the link | tap | the link is visible | it is, under the bio | no leak |

### Leaks and fixes
**No leak can be shown in this layer yet:** 3 visits, 2 taps, none since 2026-12-02. Way: measure, done above.

**Judged leads, not proposed now:** the grid (26) and the address (29) are seen only by people who open the profile,
3 so far, so neither is a big lever yet (testing.md step 3). When the profile gets visitors in numbers (layer 4), the
grid is judged first: a cover for each film with the words inside the grid's 3:4 middle (the posting API takes a
cover picture), or the grid crop set by hand in the app.

**Follow it down (testing.md step 8):** Instagram has sent the page no counted visit; Facebook sent 8. Layer 6 reads
the page itself.

## Layer 6: believes the page
**Judged on:** buy taps for each page visit (the page's own count, `python gift_counts.py --up-again`; it counts
visits, buy taps, payments and non-US buyers, and nothing in between, so where on the page a visitor stops is not
known). What the buyer must believe is already written, not worked out again: the nine beliefs
(`../../../docs/upagain-necessary-beliefs-2026-12-01.md`) and the check of every part
(`../../../docs/upagain-lander-check-2026-12-01.md`).

**Read for this walk (2026-12-04, about 12:00 UTC):** the live page at iPhone 13 size (390 by 664), screen by screen,
opened with `?src=test` so the count leaves it out; its load measured from this machine (not a phone's network). The
owner sent a Reel the same day (nick_saraev, "5 Claude plugins for 10x Better UI Designs": "Most AI websites look the
same. You can spot them from a mile away."), read through Instagram's embed; it is one input for row 38.

### What was measured
- **10 visits from strangers since 2026-12-03 (8 from Facebook, 2 elsewhere, 0 from Instagram), 0 buy taps.** At even
  5 buy taps for each 100 visits, 10 visits bring 0.5, and none happens 6 times in 10: no leak can be shown.
- **Load:** the largest picture drawn at 0.66 s, the page loaded at 1.7 s, 19 files, about 1.0 MB. No leak found.

### The visitor's small yeses, in order
| # | Moment | The thought (the tiny yes) | The condition it needs | What the page shows | Status |
|---|---|---|---|---|---|
| 31 | first screen | "This is about my old dog and the bed." | the first screen says it in a picture and a line | the banner (free US shipping, ships from the USA, 3 to 8 days), "For dogs who have been with you a long time", a dog climbing the steps to a smiling owner, "Your old dog, back on the bed. On its own." | no leak found, judged |
| 32 | first two screens | "My dog will actually use them." (belief 1) | a promise and a plan for a shy dog | "Your dog uses them within 14 days, or your money back. Keep the steps."; the first three days plan; "Some dogs need a few days" | answered (beliefs doc) |
| 33 | second screen on | "They reach my bed; they suit my dog." (3, 4) | the height and weight limits, and how to check | the ten second check, the size table, "small dogs up to 25 lb" | answered |
| 34 | lower | "They won't tip and hurt my dog." (2) | the top piece shown firm | "non slip bottom"; "zip them fully and check the top is firm" | weak (beliefs doc) |
| 35 | the price | "Worth $69, not $30 to $40 on Amazon." (5) | the edge over Amazon said first | $89 struck, "Launch price: $69 for the first 50 families"; the 994 ratings are "sold elsewhere under another name", which a visitor can search for, and the same unit sells at $36.99 there | weak (beliefs doc) |
| 36 | the price | "It arrives soon, before Christmas." (6) | a date | "3 to 8 days", "Order by December 14 for Christmas" | answered |
| 37 | lower | "This shop is real; I'll get my money back." (7) | a real business, a way to pay that protects the buyer | PayPal and card, the policies page; "a small shop run by one person", a personal Gmail address, a free host's address (layer 5); no reviews of its own yet | weak: grows only with sales (beliefs doc) |
| 38 | throughout | "This is real, not made up." | nothing that reads as fake | judged: the layout has none of the usual signs of an AI-made site (no gradients, glowing cards or emoji; plain type, a warm palette). The first and largest picture is AI-made (the owner's Gemini, 2026-12-01) and carries no label, the same woman as in the AI films; the other photos are labelled "A buyer's own photo" or "Maker's photo". Owner, 2026-12-01: "Keep it" | judged; the owner's decision stands |
| 39 | any screen | "OK, I'll get them." | the buy button always in reach | "GET THEM" stays at the bottom of every screen; PayPal, Pay Later and card in the buy box | no leak |

### Leaks and fixes
**No leak can be shown in this layer yet:** 10 visits, 0 buy taps, and no count of where on the page a visitor
leaves. Way: measure, done above. The page's own test is already written: the price, from paid order 51
(`../../../docs/testing.md`, the Up Again page row).

**The weak beliefs are known and written** (2, 5, 7: `../../../docs/upagain-necessary-beliefs-2026-12-01.md`); not
worked out again here.

**The Reel's point (38):** where the page could read as made up is its first picture, not its layout, and that picture
is the owner's choice. A new design could not be judged on 10 visits, so it is not proposed. Its five plugins were not
checked for whether they exist or are safe; adding one would be the owner's yes.

**Said once, for the owner (38):** `carried-over.md`, section 2, says AI-made pictures are never offered as proof. The
unlabelled first picture shows a dog climbing the steps, at the top of a page whose commonest worry is "my dog won't
use them" (belief 1). The owner kept it on 2026-12-01, before that line was written on 2026-12-03. Asked again
2026-12-04 whether to label it: "No" (`../../../docs/owner-decisions.md`). It stays unlabelled.

**The owner's second Reel (bryanwbowman, `../../../docs/instagram-saves.md`, 2026-12-04):** a store's conversion as
three decisions, each with its own bar. Ours has two after the visit (buy tap, then payment), and the counter
already splits them; his bars are his say-so. Read when there are buy taps.

**Follow it down (testing.md step 8):** no buy tap yet, so layers 7 and 8 have nothing to read.

## Layers 7 and 8: buys, keeps it
Not started: 0 buy taps, 0 payments.
