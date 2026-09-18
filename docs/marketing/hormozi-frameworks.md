# Hormozi frameworks, mapped onto this store (added 2026-09-18)

Three frameworks from Alex Hormozi's $100M series, each mapped onto a problem this store has
ALREADY measured by other means. Read this as a source of HYPOTHESES, never as evidence, and
never as an authorization. Every safety rule in the root `CLAUDE.md` still binds.

## Where this came from, and what was NOT copied

Source: `github.com/antonio-clicktoclose/hormozi-claude-code-brain`, a third-party repackaging of
Hormozi's material. The playbook files carry an explicit notice: **"Copyright (c) 2025 by Alex
Hormozi. All rights reserved. No part of this publication may be reproduced, distributed, or
transmitted in any form or by any means... without the prior written permission of the
publisher."** The repo itself carries NO license file.

**So nothing was copied. Not one sentence, not the 121 hook list, not the transcript text.**
What follows is this repo's own writing about the frameworks, naming each one and linking to the
source. Framework NAMES and the general structure of an idea are not copyrightable; the expression
is. Every sentence below is written here, for this store.

The vendor decision is recorded in `docs/vendor.md`: declined as a vendored set, cited as a
reference. Nothing under `.claude/skills/` changed.

## Why only three of the twelve playbooks are here

The other nine target businesses this store is not. Closing and Lead Nurture assume sales calls and
an email list. Lifetime Value and Retention assume a subscription. Price Raise assumes a service
price you control and clients who will not leave. Marketing Machine assumes a lead-gen system.
Fast Cash assumes you can sell a service in 48 hours.

This store has **no sales call, no email list, no subscription, no funnel, and a measured
$313/month ceiling at perfect execution** (`docs/competitor-research.md` section 6). Its binding
problem is that **nobody sees the listings**, which is a hook problem and a proof problem, and
nothing else. Adding the other nine would be the same error `docs/vendor.md` already recorded for
the 49 declined `marketingskills`.

---

## 1. The hook. This is the framework that matters most here.

**The idea:** a hook is whatever gets attention FIRST. Hormozi's claim is that the opening few
seconds decide whether anything downstream matters at all, and that effort spent on the hook pays
better than effort spent anywhere else. His structure is two parts: a **call out** (words that make
the right person think "this is for me") and a **condition for value** (what they get if they
continue). He describes the call-out as using the "cocktail party effect": in a noisy room, your own
name cuts through.

**The eBay mapping.** On an eBay search result there is no video and no opening sentence. The
equivalent of the hook is **the primary gallery image plus the title**, and the search results page
is the noisy room.

**What this store already measured, by a different route:**

- `docs/competitor-research.md` and the 2026-09-15 Promoted Listings pull found the split is the
  whole story: **pro-dive took 11 clicks on 576 ad impressions (1.91%), and the other 15 kits took
  1 click on 2,643 (0.04%).** A factor of 50.
- The best-clicking listing in the store is the legacy **sunglasses**, a raw product shot filling
  the frame with no text.
- Every other kit's position-0 image is a composed banner where the product is roughly 15% of the
  frame.
- **Added text, borders and watermarks on the PRIMARY image are against eBay's own picture
  standards**, so the banner is a ranking exposure on top of a click-through one.

That is the hooks framework arriving at a conclusion this store reached from measured ad data:
**the first thing the buyer sees is doing the work, and ours is not doing it.** The framework adds
one useful refinement: the call-out should be **specific enough to get the right people and broad
enough to get as many of them as possible.** "Dive Mask + Snorkel Set" is a call-out. A coloured
header bar with the kit name is not, because it is addressed to nobody in particular.

**BE STRICT ABOUT WHAT THIS DOES NOT ESTABLISH, because the repo already learned this the hard
way.** The image hypothesis is ALREADY UNDER TEST and already has a competing explanation:

- The dive-nav text-free hero went live **2026-09-16** (`dive_nav_gallery_revise.py --commit`). Its
  baseline to beat is 637 ad impressions / 0 clicks. The read is due around **2026-10-16**.
- `appearance_audit.py` measured a competing explanation on an unmerged branch: what separated
  listings there was **image COUNT** (pro-dive 14 pictures against lane medians of 11 to 12), and
  the banner treatment itself did NOT survive as a disqualifier, because pro-dive carries the same
  banner and ranks #15 of 2350.
- pro-dive is also 432 days old, carries the store's only sale, and sits on a mainstream search
  term. **Age, history and search term are live alternative explanations and no test has separated
  them from the image.**

**So the hooks framework AGREES with a hypothesis this store is already testing. It does not
promote it to a finding, and it authorizes no new listing change.** See the freeze below.

---

## 2. The value equation. It independently predicts the feedback deadline.

**The idea:** `Value = (Dream Outcome x Perceived Likelihood) / (Time Delay x Effort and
Sacrifice)`. Raise the top, lower the bottom. Perceived Likelihood is the one buyers doubt, and
proof is what raises it.

**The mapping, term by term:**

| Term | This store |
|---|---|
| Dream outcome | Get in the water, gear ready, no missing pieces |
| Perceived likelihood | **Feedback badge, 83.3%**, and it is DECAYING |
| Time delay | **Cut from 28-55 days to 13-33 on 2026-09-16**, store-wide |
| Effort and sacrifice | Free shipping, one bundle instead of four separate buys |

**The useful part is that the equation predicts the deadline this store found by reading feedback
dates.** The 2026-09-16 feedback analysis measured that 8 of the 10 supporting positives age out
between roughly 2026-11-27 and 2026-12-30, while both negatives age out later. With no new sales the
badge drifts from about 83% toward about 50% this winter. In the equation's terms, **Perceived
Likelihood is the term that is falling on its own**, and nothing else in the equation is falling.
That is the same conclusion reached from a completely different direction, which is mild
corroboration rather than new information.

**It also names the lever this store already spent.** Time Delay is in the DENOMINATOR, so reducing
it raises value, and it was the one buyer-facing thing that moved this far on 2026-09-16. Nothing
else about the store has ever changed this much in buyer terms.

**What it does NOT establish:** the equation is a mental model, not a measurement. It cannot tell
you the size of any effect, and it cannot tell you whether 13-33 days clears the band. The
competitor research already measured that **delivery is a BAND, not a gradient**: everything inside
20 days performs the same, so the target was never 7 days. Do not use the equation to argue for a
faster service than the one now live.

---

## 3. The proof checklist. One dimension corroborates the image reading.

**The idea:** a list of 13 comparisons for making proof more compelling, each stated as a
preference: In-Person > Virtual, Live > Recorded, **Raw > Processed**, Show > Tell, **Other People
Saying Your Stuff's Great > You Saying Your Stuff's Great**, Identical to Them > Opposite of Them,
Personal > Generic, Big Results > Small Results, **Newer Proof > Older Proof**, **More Proof > Less
Proof**, Third Party Verification > Zero Verification, **Proof With Numbers > Proof Without
Numbers**, Metaphors > Technical Jargon.

**The two dimensions that bear on this store:**

- **Raw > Processed.** The claim is that the least tampered-with proof appears most authentic and
  persuades best. This is the SAME direction as the banner finding: the best-clicking listing is a
  raw product shot, and every other kit's hero is a composed panel with text and coloured bars.
  **That is a second, independent arrival at the image hypothesis.** It is still a hypothesis, and
  it is still the one under test until 2026-10-16.
- **More Proof > Less Proof, and Newer Proof > Older Proof.** This store has **29 feedbacks
  lifetime**, and its newest supporting positives expire this winter. Both dimensions point at the
  same lever, which is the one the repo already identified as its only real deadline: **a handful
  of clean sales repairs the badge fast, and zero sales breaks it.**

**What it does NOT authorize, and this is the important one:** the checklist's other dimensions
point at things this store CANNOT or MUST NOT do.

- **"Make it happen: put a step in your customer journey to ask people to leave reviews"** is
  already built (`feedback_prep.py`), and it ends in an owner click because there is no feedback
  API. That finding is settled and is not reopened here.
- **Do NOT propose buying feedback, feedback groups, or any incentivised-review scheme.** The root
  `CLAUDE.md` already forbids this and the reason stands: on an account with 2 negatives for
  cancellation and non-delivery, a policy hit is terminal.
- **Third Party Verification** has no route here beyond eBay's own feedback, which is already
  displayed.

---

## The freeze, restated because this doc must not be read as a plan

The root `CLAUDE.md` decision rule, set 2026-09-16: **CHANGE NOTHING ELSE UNTIL 2026-10-16.** No kit
17, no more title rewrites, no more gallery work, no promoted-bid change. Adding a variable now
makes the read unattributable, which is exactly what killed the promoted A/B.

**Nothing in this document is an exception to that.** It is a reference for AFTER the read, and it
names hypotheses that the read can test rather than actions to take now. Concretely:

- **On 2026-10-16, pull the PL report and `analytics_report.py --all --days 30`.** The baseline to
  beat is hard: the 14 kits took **2,356 impressions, 0 clicks and 0 views in the 30 days to
  09-14**.
- **If clicks appear**, delivery was the binding constraint, and the hooks and proof readings above
  are worth acting on for the other 14 kits, one listing at a time under the rehab velocity cap.
- **If still zero clicks** on roughly 4,400 impressions, with delivery fixed, one title fixed and one
  image fixed, then it is not the listings. It is the lanes, and the $313 ceiling says do NOT rebuild
  inside them. **That is the stop-or-pivot signal, and this document does not soften it.**

**Read the hooks framework as an explanation of a result, not as a reason to skip the result.**
