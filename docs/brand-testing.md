# What can be tested, and what cannot

Written 2026-09-19, on the owner's instruction that store design, the niche, the listings,
the rules and the promise should all be tested and tweaked according to findings.

**That instruction is right, and this document is about where it is POSSIBLE.** The store
has already paid once for testing something unreadable: the promoted-bid A/B ran six weeks
on five listings at 2 to 7 impressions per listing per day, was read 24 days late, and its
verdict had to be INCONCLUSIVE. Nothing was learned from it, and the margin it spent was
real. The lesson was not "do not test", it was "check whether the surface CAN answer the
question before spending six weeks on it".

So this document splits every question into three buckets: **testable**, **measurable**, and
**a judgment call**. Only the first is an experiment.

---

## 1. The three buckets

| Bucket | What it means | How the answer is obtained | Cost |
|---|---|---|---|
| **Testable** | The surface reports per-item metrics, so two variants can be compared | Run an experiment, register it in `product data/brand_ab.json` first | Weeks |
| **Measurable** | The answer exists in data that can simply be read | Read it (`lane_screen.py`, `sold_scout.py`, `verify.py`, Terapeak) | Minutes |
| **Judgment** | No metric separates the options | Look at them side by side, pick, and write down why | Minutes |

**The common mistake is treating a judgment call as a test.** A test on an unreadable
surface produces a number, and a number feels like evidence even when it is noise. That is
how the promoted A/B wasted six weeks.

---

## 2. The arithmetic, once, so it does not have to be re-argued

The vendored `.claude/skills/ab-testing/references/sample-size-guide.md` gives the numbers.
At a **1% baseline**, detecting a **50% lift** (1% to 1.5%) needs about **6,000
impressions per arm**. Detecting a 10% lift needs about 150,000 per arm.

The whole store does about **4,400 impressions a month** (measured 2026-09-15, and that
counts the promoted half too). So:

| Design | Impressions per arm | Verdict |
|---|---|---|
| 9/9 listing split, one month | ~2,200 | **Underpowered by about 3x**, before allowing for the arms being different products |
| 9/9 listing split, three months | ~6,600 | Marginal, and the arms would have drifted for other reasons |
| 16/16, one month | ~2,750 each at best | Same problem |

**And this is the optimistic version.** It assumes both arms are the same product with the
same history, which they are not. `lane_screen.py` already measured that our own lanes
differ by a factor of 50 in sold-share. A design difference would have to be enormous to
show through that.

**So: no eBay listing test can be registered, at any sample size.** This is not a traffic
limit that volume would fix. See section 4.

---

## 3. Pinterest: the one testable surface

Pinterest is the only surface that reports **per-pin** impressions, saves and outbound
clicks. That makes it the only place a design test can run, and it is why the pin layout
test is the one currently registered.

**The live experiment: `pin-layout-2026-09`**

- **Question:** which of the eight pin layouts earns the most saves per impression?
- **One variable:** layout only. Hook, price, product, board, palette and destination are
  identical across all eight for a given listing.
- **Design:** every style is posted for every listing in the set, so the comparison is
  **within a listing**. Between-listing traffic differences cannot manufacture a winner.
- **Controls:** P3a and P8a, the two original designs, are in the set. A test with no control
  can say which variant won but not whether the family was worth having at all.
- **Primary metric:** saves per impression.
- **Read:** 2026-10-17, 28 days after registration.
- **Kill condition:** under 500 total impressions, report NOT ENOUGH EXPOSURE and extend
  rather than naming a winner.

**Be strict about what this can carry.** Eight arms on a young account will not reach
significance. The honest use of this test is as a **tie-breaker between designs that are
already close**, and as a source of direction. A winner named on 40 impressions is noise
wearing a result's clothes, and the ledger says so.

**The second experiment: `pin-photo-2026-09`** (registered 2026-09-27, owner request)

- **Question:** does an in-use photo out-click a plain product photo?
- **One variable:** the photo. Frame, hook, price, footnote, board and destination are shared
  (`compose_pin_photo_test.py`, images `kit images/pins/<key>__PHA.png` and `__PHB.png`).
- **Pooled:** five listings feed one answer, which is what makes it readable at this traffic.
  Three singles are left out because no honest pair of photos exists; the ledger says why.
- **It posts first** (`marketing_pins_post.PHOTO_TEST`), because the layout test's six kits are
  held until 2026-10-16 or ended, so `pin-layout-2026-09` cannot start on its 2026-10-17 read date.
- **Read:** 28 days after the last of its ten pins posts. Win rule and kill condition: the ledger.

---

## 4. What is NOT testable, and what to do instead

### eBay listing design: hero images, titles, descriptions

**Not testable, and not because of traffic.** eBay exposes **no per-image and no per-position
metrics**. There is no impression or click figure attributable to gallery position 0. A test
would have no metric to read.

The 2026-09-16 dive-nav hero test works around this by reading the LISTING's ad impressions
and clicks. That is a different and much noisier quantity: it cannot separate the hero image
from the title, the price, the delivery estimate or the season. It is the best available
proxy, not a clean measurement, and it should be described that way.

**Do instead:** pick by eye, apply consistently, and read the store-wide numbers at the
2026-10-16 readout. One change at a time, so the picture stays attributable.

### The niche

**Not testable.** A lane cannot be A/B tested because the store cannot drive traffic into a
lane in order to measure it. The store's traffic comes from eBay search, which the store does
not control.

**Do instead:** measure the market. `lane_screen.py` reads the active side; `sold_scout.py`
and Terapeak read the sold side. Both are measurements, not experiments. The price gate is
then decided by **arithmetic**: `verify.py` and `list.fees_model()` answer margin exactly,
and no experiment beats arithmetic.

This matters because the lane question is already answered by measurement, and the answer is
in `docs/strategy.md`: 5 of 16 lanes are dead on measurement, and the $313/month ceiling at
perfect execution is the constraint. Those are findings, not opinions, and they do not need
a test.

### The rules

**Not testable, and should not be.** The honesty rules (`autonomy.NEVER_CLAIM_BY_LISTING`,
`guard_copy()` bans, the 6% offers floor) are not hypotheses. They are the store's moat and
its protection on an account with two negatives for cancellation and non-delivery. A test
that could relax them would be a test for permission to overclaim, and the arithmetic in
`docs/identity.md` already answers it: one overclaim-driven return plus a negative costs more
than the sales the overclaim wins.

**Do instead:** keep them fixed, and measure whether they are being FOLLOWED. That is what
`selfcheck.py` does. A rule that is audited is different from a rule that is tested.

### The promise line

**Not testable on eBay** (no per-item metrics, same reason as above) and **weakly testable on
Pinterest** (it appears inside the pin image, where it is one element among several).

**Do instead:** treat it as a judgment call, which is how it was chosen. It was picked for a
specific job: unifying a dry bag, a compass and a pair of fishing pliers under one idea. That
is a comprehension question, not a click question, and the way to test comprehension is to
ask a human, not to count clicks.

**If a promise test is ever wanted, the honest version is a human one:** show five people a
promise line and one product, and ask what the store sells. That is cheap, fast and far more
sensitive than 4,400 impressions.

---

## 5. The rules for anything that does get tested

1. **Register it first.** Hypothesis, arms, ONE variable, primary metric and read date go
   into `product data/brand_ab.json` BEFORE any data exists. A success condition written
   afterwards is not a condition.
2. **One variable.** The promoted A/B is the cautionary case: its arms were selected on a fee
   model that was later found to be wrong, so it measured a bid change against a margin basis
   that had moved underneath it.
3. **Pair within the unit.** Every arm runs for every listing, so between-listing differences
   cannot produce a false winner.
4. **A kill condition, always.** What result means "this told us nothing"? Without it, a null
   result gets reported as a small win.
5. **Read on time.** `python _read_experiments.py` prints what is due. The promoted A/B was
   read 24 days late, which is how it ended as INCONCLUSIVE rather than as a finding.
6. **Directional is a real answer.** Say "directional" when that is what it is. Do not upgrade
   an ambiguous read into a positive one, which is the failure `CLAUDE.md` already names.

---

## 6. How this connects to the rest of the repo

- `product data/brand_ab.json` is the experiment ledger. `_read_experiments.py` reads it.
- `product data/promoted_bid_ab.json` is the closed promoted-bid experiment and the reason
  this document exists.
- `docs/strategy.md` holds the measured lane findings, which are measurements rather than
  experiments.
- `docs/brand.md` holds the design system itself, including which choices were made by eye.
- `.claude/skills/ab-testing/` is the vendored source for the sample-size arithmetic.

**One line to remember: measure where you can, compute where you can, test only where the
metrics exist, and say which of the three you did.**
