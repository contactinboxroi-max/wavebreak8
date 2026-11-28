# Rules fixed before round 3 was judged (2026-11-28)

Measure: same-account pairs where one Reel had at least 2x the other's views; ties count half.

Found on rounds 1 and 2 (in sample, so they prove nothing yet):
- v0 holistic times_normal: 61% (r1), 53% (r2)
- v0 Send score alone: 63%, 62%
- v0 Send score, ties broken by the longer Reel: 70%, 68% (69% of 128 pairs)
- length alone (longer wins): 59% over both
- v1 holistic (my first adjustment): 55% on r2, worse than hoped

To be tested on round 3 (fresh creators, never looked at):
1. v0 Send, then length (the candidate).
2. v2 Send rank alone (a judge asked only the Send question, strict ranks).
3. v2 Send score, then length.
4. v0 holistic, as the reference.
The candidate counts as confirmed only if it reaches 65% or more on round 3.

## Round 3 results (fresh creators; 40 pairs)
- v0 Send, then length (the candidate): 60%. NOT confirmed (bar was 65%).
- v2 Send rank alone: 62%. v2 Send, then length: 62%.
- v0 holistic: 52%. Length alone (longer wins): 65%.
- Two judges' Send averaged: 61%; with length 60%.
Stop rule met: two fresh rounds without a gain of 3 points over round 1 (61%).

## Frozen for the final round (10 untouched creators), written before it is judged
Predictor: one v2 Send judge per set; rank by its Send score, ties to the longer Reel.
Also reported beside it: v2 strict rank, and length alone (no judge).

## Final round result (10 untouched creators, 40 pairs), the frozen rule
- v2 Send, then length: 68%. v2 strict rank: 68%. Top pick right 5 of 10 (chance 2.5).
- Send rated 4 or 5: 6 of 13 reached 2x normal (46%), base rate 11 of 40 (28%).
- Length alone: 42% (it was luck: 65% on round 3).
Fresh total for the Send-only judge (round 3 + final): about 65% of 80 pairs. Useful (65%) reached; accurate (75%) not.

# Learn-from-results predictor (owner "Yes", 2026-11-28), rules written before any fitting
- Learning set: up to 16 settled Reels with video per creator, 95 creators (`learnset.py`): 829 Reels.
- Train: creators NOT in rounds r3 or final (453 Reels). Test: the 25 creators of r3 and final (376 Reels).
  Nothing about the test creators is used to choose features, weights or settings.
- Target: log(views / the creator's normal). Model: ridge regression on standardised features; its one setting
  (the penalty) chosen by 5-fold cross-validation over TRAIN creators only.
- Features, fixed now: measured (length, cuts per second, motion in the first second, face in the first half
  second and its size, brightness, colour, words per second, words in the first 3 s, no speech, talk or music in
  0-4 s, loudness of the first 3 s); caption (length, hashtags, question mark, emoji); posting time (12 to 20 UTC,
  weekend); the creator's run (median of their previous 5 Reels against normal; hours since their previous post);
  Jev on the words (send, for anyone, payoff, funny / useful / moved).
  Not used: the Reel's age (older Reels have had longer to collect views, which is not known for a new film).
- Measured ONCE on test: (a) all same-creator pairs where one had 2x the other's views; (b) the exact 80 pairs the
  Send judge scored in r3 and final (it got 65%).
- Pass: (b) 70% or more AND (a) 65% or more. Any change after the test run needs fresh creators to count.

## Learn-from-results result (2026-11-28, run once)
- Cross-validated on train creators: 50.8% to 51.7% at every penalty (2,052 pairs). Every weight near zero.
- TEST, 375 Reels from 25 held-out creators: (a) 52.8% of 1,431 pairs; (b) 51.2% of the Send judge's 80 pairs
  (the judge got 65%). FAILED both bars. Measured features, caption, timing, the creator's run and Jev's answers on
  the words carry no usable signal about which of a creator's Reels wins.
