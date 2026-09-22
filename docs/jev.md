<!-- Moved out of the root CLAUDE.md on 2026-09-22 by the ICM restructure, VERBATIM and unedited. The entry file routes; the shelf holds the content. Nothing here was rewritten, shortened or summarised. -->

## JEV: MEASURED AGAINST THE KEYWORD FILTER, AND IT DID NOT GRADUATE. (2026-09-21)
**STATUS: Jev runs inside `ctr_scout.py` as a LOGGED SECOND OPINION and decides nothing.**
The keyword filter still picks the rows. Read `jev_filter.py` before changing that.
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
