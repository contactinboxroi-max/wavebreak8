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
| 0b | before the viewer | Instagram: "who might want this?" | the people it is tried on include US owners of small old dogs, the only people who can buy | measured for two films (the owner's screenshots of the app, 2026-12-04): B "2 a.m." Iran 67%, United States 4.4%; climb-again Germany 15.2%, United Kingdom 12.9%, Netherlands 8.3%, United States 6.8%. About 6 and 7 people in the US (`results.md`, 2026-12-04). The API gives none of this at this size | **leak 3, measured on two films** |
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
  anything beyond the soun**Possible leak 1: near copies may reach almost no one (0a). Not known; corrected 2026-12-04 after the owner asked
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

he schedule, so it needs the owner's yes.

**Leak 2: silent openings (1).** Way: measure, done above. Already closed: all 8 queued films carry sound from the
start (mean -20.3 to -21.9 dB over the first 3 seconds; the loudest moment in the first half second -6.2 to -14.0 dB
on the four checked). Setting kept: sound from the first frame. Written as a lead in `carried-over.md`, on the human
sound row. No post is spent testing it now: it is a detail, and testing.md step 3 puts big levers first.

**Leak 3: the films are shown mostly to people who cannot buy (0b). Measured on two films.** Way: measure. The API
returns nothing at this size, so the owner read the app (2026-12-04, `results.md`): B "2 a.m." 67% Iran, 4.4% US;
climb-again mostly Germany, the UK and the Netherlands, 6.8% US. About 6 and 7 people in the US. Up Again ships to US
addresses only. What it means: every number from layer 1 down (the skip rates, the sound lead, B's lead) was
measured mostly on people who cannot buy, and Instagram's widening follows those first viewers.
- **The hour, a guess tested by the two reads:** B posted at 3:20 a.m. US Eastern (midday in Iran) and went mostly to
  Iran; climb-again posted at 4:03 p.m. US Eastern (evening in Europe, after midnight in Iran) and went mostly to
  Europe. The hour may move which countries, but the US stayed at 4% to 7% at both hours, so the hour alone does not
  bring the US. Two films: a lead, not a finding.
- **Next, cheapest first (testing.md step 2):** measure will-she-use (posted 8:07 p.m. US Eastern, the only one read
  so far with no AI, a product photo and English cards), the account's own Audience page in the app covers followers
  only (1 follower, "Data is currently unavailable", the owner's screenshot 2026-12-04), so each film is read on its own
  Reel's Audience tab. Then research what moves the country without ads: `research/` question q-0197
  (priority 1). No test is designed before that answer.
- A paid ad can choose the country and organic posting cannot. The owner's "no ads yet. we start organically"
  (2026-12-01) stands; this is new evidence for that choice, said once.

**Not leaks yet, still to test (already rows in `carried-over.md`):** the first picture showing the problem (3), the
old look of the dog (2, judged only), the AI look against the drawn one (4), the product in the first frame (5). Each
waits its turn behind the big levers (testing.md step 3).

## Layer 2: watched to the end
Not started.
