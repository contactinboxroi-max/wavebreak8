<!-- Moved out of the root CLAUDE.md on 2026-09-22 by the ICM restructure, VERBATIM and unedited. The entry file routes; the shelf holds the content. Nothing here was rewritten, shortened or summarised. -->

## JEV: MEASURED AGAINST THE KEYWORD FILTER, AND IT DID NOT GRADUATE. (2026-09-21)
**STATUS: Jev runs inside `ctr_scout.py` as a LOGGED SECOND OPINION and decides nothing.**
The keyword filter still picks the rows. Read `jev_filter.py` before changing that.
**AMENDED 2026-09-23: FIVE scripts now run it, not one.** `sold_scout.py`, `competitor_scout.py`,
`lane_screen.py`, `lane_deep.py` and `appearance_audit.py` joined `ctr_scout.py`, each with
`--no-jev`, each still deciding nothing. Every logged row now carries `source`; rows from before
2026-09-23 have none and are all ctr_scout. Why it was widened, and the bar it had to pass first,
is at the end of the WHAT RUNS NOW paragraph below.
Jev is TypeSafe AI's `system_one` decision model (`jev-latest`, $0.042/Mtok on INPUT tokens
only, docs.typesafe.ai/models). The owner signed up and set `TYPESAFE_API_KEY` themselves,
which is the owner-only terms step the CRITICAL rules require.
**`typesafe-sdk` IS NOT A DEPENDENCY AND MUST NOT BECOME ONE, BUT IT IS NO LONGER A MANUAL
STEP EITHER.** It stays out of `requirements.txt` on purpose: Jev failed one of its three
preregistered bars, so nothing here may depend on it, and every entry point in
`jev_filter.py` returns None without it. It is installed BEST-EFFORT by
`.claude/hooks/session-start.sh` step 4, and only when `TYPESAFE_API_KEY` is set, because
without the key an install is pure waste. **That step can never fail the hook** (`set -e` is
on and the branch always exits 0): a dead pip must not cost the font aliases above it, since
a missing font silently wrecks every composed image with no error, which is a far worse
failure than losing a pilot. The hook prints `jev: ready | installed | not configured |
UNAVAILABLE`, so which of the four happened is visible at session start rather than guessed.
**The reason this is a hook and not a requirement: "install it by hand each session" is a step
nobody performs**, and the whole point of the second opinion is that its disagreement log
accumulates without anyone remembering anything.
**THE FIRST INTEGRATION WAS IN THE WRONG PLACE AND WAS DELETED THE SAME DAY.** `jev_shadow.py`
shadow-classified verify.py's promoted-bid FLAKY branch. That branch fires a handful of times a
year, so its log would have gained a line a quarter and there would never have been enough of
it to check the heuristic against. Sound shape, wrong place. **THE RULE IT COST: before wiring
a second opinion anywhere, answer how many times it will run.** The junk-title filter makes
hundreds of calls per scan, which is why Jev moved there.
**THE WIN CONDITIONS WERE WRITTEN BEFORE ANY LABELS EXISTED** (`jev_score.py`), precisely
because the promoted-bid A/B was read after the fact and produced "INCONCLUSIVE". Owner-labelled
blind sheets, built by `jev_label_sheet.py`; fixtures in `product data/jev_eval/`.
**ROUND 1, 110 labelled rows, 5 lanes: passed all three.** Disputed rows Jev 48/65 (74%) against
keywords 17/65, p=0.0001. Calibration gap +0.320. Lane median closer on 3 of 5.
**A QUESTION FAULT WAS FIXED ONCE, AND THAT MADE ROUND 1 IN-SAMPLE.** Every Jev error on
sup-accessories-set was dropping a kayak or SUP ACCESSORY as junk, and the V1 junk criterion
literally read "an accessory for an unrelated item". V2 says parts and add-ons FOR the item
named in the query DO count. Re-scored on the same labels: 82% -> 91%. **That 91% is IN-SAMPLE
and is not an estimate of anything.**
**ROUND 2, 55 rows, 6 FRESH lanes, the clean read: TWO OF THREE.** Disputed rows Jev 25/35
(71%) against keywords 10/35, p=0.0083, PASS. Calibration gap +0.425, PASS. **Lane median
FAILED: closer on 2 lanes, further on 2, tied on 2, where the bar was "closer in most".** The
preregistered rule was all three or nothing, so it did not graduate, and the rule is worth more
than the result.
**THE LANE IT LOST IS THE MOST USEFUL THING HERE AND IT IS NOT A FAULT IN JEV.** On `pool
accessories set` Jev went 3 of 11 and keywords went 8 of 11, because the query drags in
BILLIARDS gear (pool tables, cue sets, ball sets) and Jev kept it. Read literally that is
correct English: "pool accessories" really can mean billiards. Keywords won because a human had
written `must_not: ("billiard", "cue", "table")`, which encodes what Jev cannot infer from a
query string, namely that THIS store sells swimming gear. **So the two are not rivals doing one
job: the keyword lists carry store context and disambiguate the query, and Jev carries
open-ended judgment inside whatever that leaves.** That is a HYPOTHESIS off one lane. Test it on
a fresh labelled lane, never by re-tuning against the rows that produced it.
**THE PROPERTY THAT HELD ACROSS BOTH ROUNDS IS THE CONFIDENCE ORDERING.** Mean confidence where
Jev was right vs wrong: 0.81 vs 0.49 in round 1, 0.75 vs 0.33 in round 2, with the
owner's "unclear" rows landing in between both times. On the billiards lane 6 of 8 errors sat
under 0.50. A 0.50 floor flagged 22% of round-1 rows and left 98.8% accuracy above the line.
**ERROR DIRECTION, which matters more than accuracy for a lane median:** round 1 Jev kept junk
0 times and dropped 19 real rows; round 2 it kept junk 7 (nearly all billiards) and dropped 3.
Keywords kept junk 18 and 22. Keeping junk is what contaminates a median and makes a dead lane
look alive, so Jev is still much better on that axis, but "never" did not survive.
**WHAT RUNS NOW.** `ctr_scout.py` calls `jev_filter.second_opinion()` on every lane, prints one
SECOND OPINION line, and appends only the DISAGREEING rows to
`product data/jev_eval/second_opinion.jsonl`. About a cent for a full `--all` scan. `--no-jev`
turns it off. The owner chose "keep the keyword filter, replace it gradually and accordingly",
and this is the gradual part: evidence accumulates at zero labelling cost, so a later session
can score a real sample instead of re-deriving the question.
**WIDENED 2026-09-23, ON A BAR SET BEFORE THE RUN.** `sold_scout.py` went first. Bar: a verdict
for every distinct title, and at least 5 junk flags of which at least half are really off-lane by
hand. Replayed over the 333 saved Terapeak rows in `product data/sold_scout.json` (all already KEPT
by the keyword filter, so only one direction is testable there): verdicts on every distinct title
across 10 lanes, 26 junk flags, 23 judged off-lane. The 3 misses (a hammock rain fly, a
hanging-chair hammock, a hemostat set) sat at 0.03, 0.06 and 0.34. The load-bearing case: on
"waterproof phone pouch", 15 of 40 kept sold rows were bike bags, fanny packs and armbands that
really do say "waterproof", "phone" and "pouch", and dropping them moves the median **$8.79 ->
$7.49**. No keyword list catches that. Judged by one agent, not labelled by the owner, so it
licenses LOGGING, not deciding. The four Browse-side scripts followed and were run live on one
lane each. First live read worth keeping: `competitor_scout.py` on snorkel-care-kit (query "snorkel
anti fog kit") disputed 41 of 75, nearly all full snorkel SETS the keyword filter keeps for saying
"Anti-Fog", at confidence under 0.50 on 73 of 75 because the query really is ambiguous. That is a
plausible mechanism for the $39.99 vs $20.99 snorkel-care median split in
`docs/lane-spec-drift.md`, and it is a hypothesis, not a finding. `lane_spec_diff.py` stays
keyword-only ON PURPOSE: it compares two spec sets and must hold the filter constant.
**ROUND 3 (`beach-belt`, 49 rows) PRODUCED ONE LARGE FINDING AND ONE DESIGN FAULT, AND THE FAULT
IS MINE, NOT JEV'S. IT IS NOT FOLDED INTO THE RUNNING SCORE.** Rounds 1 and 2 stand as written.
**THE LANE WAS DEGENERATE AND THE LABELS SAY SO: 1 keep, 39 junk, 9 unclear.** "beach belt" is
not a lane this store could ever sell into, because every row is clothing, so "is this in lane"
had no stable meaning. **18% unclear, against 4.5% in round 1 and 13% in round 2**, is the owner
correctly reporting an ill-posed question rather than hesitating. Condition 3's median there is
computed off a single keep row and is meaningless; its "PASS" is not a result.
**THE REAL FINDING IS THE LARGEST EFFECT THIS PILOT HAS MEASURED.** On disputed rows Jev went
**28 of 28 and keywords 0 of 28** (p<0.0001), and across the whole 100-row lane the naive filter
kept **100 of 100**. It kept drive belts for Hamilton BEACH bread machines, a floral romper, a
Tiger Woods golf belt and a Lululemon belt bag. **A first-pass `must=("belt",)` with no
exclusions is not a weak filter, it is no filter**, which is worth knowing before anyone ships
another lane spec off a single must-term.
**THE CALIBRATION "FAILURE" THERE IS AN ARTEFACT AND MUST NOT BE QUOTED AS A CALIBRATION
RESULT.** The gap inverted (-0.223) because Jev's confident-wrong rows are Tommy Bahama and
Vineyard Vines braided beach belts at 0.99, 0.98 and 0.94. Those are confidently CORRECT answers
to the question Jev was asked ("would a shopper searching 'beach belt' want this") and wrong only
against store context it was never given. Same root cause as the billiards lane, opposite
direction.
**THE LESSON THAT GENERALISES AND UNDERCUTS AN ASSUMPTION IN OUR OWN METHOD: AGREEMENT BETWEEN
THE TWO FILTERS IS NOT A SAFETY SIGNAL.** The owner overruled the AGREED rows on **11 of 12
(8% correct)**, against 95% in round 1 and 100% in round 2. `jev_score.py`'s condition 3 falls
back to the shared verdict on unlabelled rows; its docstring already states that assumption
openly and already says a low rate "would mean both filters share a blind spot, which is worse
news than either losing", so the script called this case correctly and needs NO change. The
fallback holds where the two filters fail independently and collapses where they share a blind
spot, which is exactly the case where it would matter.
**SO THE RULE FOR PICKING THE NEXT PROBE LANE: it must be a lane someone could plausibly sell
into.** Otherwise "in lane" means nothing, and the labels measure the labeller's guess at the
premise instead of the filters. A query that returns 100% one unrelated category is not a hard
lane, it is a missing lane, and it cannot be scored.
**DO NOT promote Jev to the decider on the strength of the numbers above.** It failed a bar it
was given in advance. Re-run `jev_label_sheet.py --confirm` on fresh lanes and score with
`jev_score.py` if you want to revisit it, and pick those lanes by the rule in the paragraph
above rather than by how interesting the ambiguity looks.

## FIRST AGENT-INITIATED ROUTER CALL, and it argues against the task I picked. (2026-09-22)

**`route.py` had never been called by the AGENT, only by `ctr_scout.py`.** The owner's
standing instruction ("lean on it where it fits") is in the CLAUDE.md navigation map. This
is the first exercise of the path, recorded because the result is not the one that was
expected and because the file's own rule is that a passing probe proves only itself.

**THE TASK, deliberately a real one rather than a demo:** the exact job done BY HAND during
the CLAUDE.md restructure the same day. Classify all 23 section headings as RULE (must stay
in the always-loaded file), MAP (routing or identity) or FINDING (dated evidence). A `check=`
was passed requiring a verdict for every heading from the valid set, which is the only part
of the router that optimises quality rather than price.

**RESULT: `reason` -> `cheap` answered first try, deepseek/deepseek-v4-flash-0731, 203
seconds, $0.0038. It agreed with the hand classification on 15 of 23.**

**READ THE DISAGREEMENTS BEFORE CONCLUDING THE MODEL WAS WRONG, BECAUSE THE TEST WAS
PARTLY UNFAIR.** Seven of the eight were "me FINDING, model MAP", and in the actual
restructure those same sections were SPLIT: a routing pointer stayed hot and the evidence
moved to a shelf. The model saw only a heading while the hand label described the body, so
it was answering a narrower question than it was scored against. On the two genuine ones it
has a real case: "Account standing (**do not re-guess it**)" and "FEEDBACK REQUESTS HAVE NO
API. **Settled, do not re-investigate**" both carry an imperative in the heading, and the
model called them RULE for that reason.

**THE CONCLUSION IS ABOUT THE TASK, NOT THE MODEL. This was a poor router candidate and the
right move was to consider it and decline OUT LOUD.** 15 of 23 is nowhere near good enough
for a job whose failure mode is relocating a safety rule, and 203 seconds for 23 short
lines is slow enough that the hand pass was also faster. The earlier self-criticism stands
in a corrected form: the fault was never asking the question, not failing to delegate.

**WHAT IT DOES ESTABLISH, and it is worth the four-tenths of a cent:** the agent-initiated
path WORKS end to end. `ask()` returned, `check=` passed, the row landed in
`product data/route_log.jsonl` with rung, served model, latency and real cost from
OpenRouter's own usage figure. Spend for the day reached $0.0146 of the $1.00 cap. The
first real use of this path is now behind us rather than ahead.

<!-- Moved out of the root CLAUDE.md on 2026-09-24 by the second ICM restructure (docs/goal-driven-design.md, owner go 2026-09-24), VERBATIM and unedited. The entry file routes; the shelf holds the content. Nothing here was rewritten, shortened or summarised. -->

## JEV runs as a LOGGED SECOND OPINION and decides nothing.
The keyword filter still picks the rows. Jev failed one of three preregistered bars, so
nothing here may depend on it, and `typesafe-sdk` stays out of requirements.txt.
-> The three rounds, the win conditions and what the billiards lane proved: **`docs/jev.md`**.

## QUESTION V3: THE STORE AS IT IS, AND NO "DECORATIONS" IN JUNK. (2026-09-28)
**Owner: "Update Jev's instructions", after round 4 FAILED** (`product data/jev_eval/round4_prereg.md`).
Round 4's diagnosis: 25 of Jev's 27 wrong answers were wind chimes, because the V2 junk examples
named "decorations" (written when every lane was water sports gear) and the frozen store sentence
still said the store sells water sports gear. `jev_filter.py` now asks V3: "decorations" is out of
the junk examples, and `store()` sends the titles in `listings.json` on every call, so the store
description is read, not typed, and cannot go stale the way the sentence did. Every logged row
carries `question: "v3"`; rows without it were asked V2 with no store. `jev_label_sheet.py`'s
`build()` now calls `jev_filter.classify`, so a fresh sheet scores the question that runs;
`--rescore` still replays V1 or V2 as they were asked.

**ONE IN-SAMPLE RUN, ONCE, NOT RE-RUN** (raw: `product data/jev_eval/jev_v3_insample.json`),
counted rows right:

| | V2, no store | V2 + water sports sentence | V3 | Claude |
|---|---|---|---|---|
| Round 2 (48) | 40 | 44 | 45 | 45 |
| Round 3, beach belt (40) | 25 | 39 | 33 | 37 |
| Round 4 (171) | not run | 144 | 170 | 167 |

- Round 4: wind chimes 39 of 40, against 15 of 40 in the test itself. The one miss is a solar LED
  chime at 0.16. Answers under 0.5 confidence fell from 58 to 24 of 171.
- Round 2: `pool-accessories-set`, the billiards lane, 12 of 13. The broad store list did not
  bring billiards back.
- Round 3 fell 39 to 33: it kept 6 belts (4 Tommy Bahama, 1 Vans, 1 woven) and a seashell belt
  bag that the owner labelled junk, every one at confidence 0.29 or less. They count as wrong. The
  likely reason is that the store list is now broad (nail brushes, car fuses), so clothing is no
  longer plainly outside it; this file already calls that lane degenerate.
- Wrong answers, all three rounds: 11, of which 9 sat under 0.5.
**WHAT THIS IS NOT.** It is in-sample twice over: rounds 2 to 4 are the rows that exposed the fault,
and the fix was chosen knowing where it would help. Run-to-run spread on these rounds has been 4 to
10 points before. It shows the change does what it was meant to; it proves nothing about promotion.
**The test that counts:** fresh lanes, preregistered like round 4 (conditions 1 to 3 plus the
guard), scored on V3 as it runs. **NOT BEFORE 2026-11-15** (owner, 2026-09-29: no new Jev rounds
while building is stopped; Jev keeps running as a logged second opinion).
