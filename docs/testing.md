# Testing: one loop for every area of the business

The one home for how anything here is tested, measured or decided. An area's own file keeps only how the loop
applies there (the number that judges it, where a test is written, when it is read) and points here; it never
copies these rules. Evidence stays in its own home, and this file points to it. Made 2026-12-03 from the rules then
written in five places, each of which now points here: `docs/brand-testing.md` section 5, `the_rule` and
`_power_rule` in `product data/brand_ab.json`, `social/CLAUDE.md`, `experts/brands/up-again/carried-over.md`, and
the root `CLAUDE.md`.

> **Owner, 2026-12-03:** "I just don't want you to follow unmeasured, or unverified rules when you make videos so it
> doesn't limit our testing. I want to start with the proven, measured, verified ones and slowly but surely keep
> stacking winning variables." Then: "every single variable that is not that should be hypothesized, properly
> tested, measured against what success for that variable would mean, and iterated accordingly." Asked the same
> day whether to write one home for the testing loop and point the Up Again page and orders to it: "Yes".

## Three kinds of knowledge, kept apart in every area
- **Verified:** measured on our own numbers, with its count and date. Applied as settled; reopened only by new
  evidence against it, said first (root `CLAUDE.md`: never learn the same thing twice).
- **Never tested:** honesty, the buyer's protection (delivery, refunds, what a page or listing claims) and the
  account's standing. These are kept, and checked that they are followed (`selfcheck.py`), never tested: a test
  that could relax one is a test for permission to overclaim (`docs/brand-testing.md` section 4).
- **To test:** everything else. A setting in use is a choice, never a rule, until it has won here.

## The loop
1. **Start from what is verified,** and say where it is.
2. **Ask whether a test can answer before running one.** Four ways to know, cheapest first: measure it (the numbers
   already exist somewhere: read them), compute it (margin and cost are arithmetic, and no test beats arithmetic),
   judge it (taste: set the options side by side, pick, and write down what and why so it is not argued again), or
   test it. Test only where the surface gives a number for each item, and enough of them to show the difference
   that matters; anything else gives a number that feels like evidence and is noise. Say which of the four you
   did. Worked out for eBay and Pinterest, with the arithmetic: `docs/brand-testing.md` sections 1 to 4.
3. **Biggest lever first.** Test big differences (the market, the offer, who a film is for, its feeling, its
   format) until one wins; only then the parts of the winner (opening words, length), stacked into new tries
   (`experts/00_bets/METHOD.md`, bet 12, lore and one case; owner, 2026-12-03: "test questions that are higher in
   abstraction").
4. **Write it down before any data:** the guess, the one change, what it is compared with, the one number that
   judges it, what counts as a win, when it is read, and what result would mean "this told us nothing" (the kill
   condition). A success condition written afterwards is not a condition. Where it is written: the table below.
5. **Change one thing** against its comparison and keep the rest the same. Where the unit allows, run every arm on
   every unit (every listing, every opening picture), so differences between units cannot make a false winner.
6. **Read on the date,** from a file that fires (`product data/autonomy/calendar.json`, or `readAfter` in
   `product data/brand_ab.json`; both show in `python inbox.py` and `python due.py`), never from memory or a chat
   reminder.
7. **Say what it is.** A handful is a lead, never a finding: say the count. "Directional" is a real answer; an
   ambiguous read is never upgraded to a win, and a null result is never reported as a small win. A winner is
   repeated before it becomes a rule; then it moves to the area's verified list with its numbers and date. A loser
   is named where the area keeps its losses.
8. **Follow every count down to money.** A number that does not lead to a payment (views, likes, clicks, visits)
   never judges alone: every test also counts the step nearest the payment that it can reach. The judging number
   is itself checked against the step after it, once there are enough cases.

## Why each step: our own record
| Step | What happened here | Home |
|---|---|---|
| 2, 6 | The promoted-bid A/B ran six weeks on five listings at 2 to 7 impressions a listing a day, was read 24 days late, and ended INCONCLUSIVE: nothing learned, margin spent | `docs/brand-testing.md`; `product data/promoted_bid_ab.json` |
| 3 | The mask films were tested for weeks (95 posts, $109.61 of ads, 0 payments on the page) before the market itself was found to be the problem | `docs/owner-decisions.md`, 2026-11-30 and 2026-12-02 |
| 4 | Nothing in the promoted-bid record said what would count as a win, so nothing could be concluded from it | `product data/brand_ab.json`, `_note` |
| 5 | The promoted-bid arms were picked on a fee model later found wrong, so a bid change was measured on a margin that had moved | `docs/brand-testing.md` |
| 7 | Two near-identical mask openings skipped 39.4% and 54.6%; one line drew 1,372, 156 and 132 views on three pictures | `experts/brands/old-man-winter/results.md`, 2026-11-20 and 2026-11-24 |
| 7 | One read (median reach 3 against 2, 8 posts an arm) became carousel rule 7g, and the broad opening then stood on every carousel for two more weeks: 86 feed posts since 2026-10-16, 718 views, 0 clicks | `docs/reels-findings-2026-11-08.md` |
| 8 | About 25,100 mask views brought 73 profile visits, 35 tagged page visits, 3 buy taps and 0 payments | `experts/brands/old-man-winter/results.md`, 2026-11-26 |
| 8 | On 39 mask Reels, skip rate ranked a pushed film above one that was not 83% of the time; likes 36% | `experts/brands/old-man-winter/results.md`, 2026-11-26 |

## Each area: how the loop applies, where a test is written, when it is read
| Area | Which way | The number that judges it | Written first in | Read |
|---|---|---|---|---|
| Films and stills, any brand | test | skip rate first, then shares and saves per 100 reached (`social/CLAUDE.md`); profile visits and link taps per 1,000 views (account level: Meta gives no profile visits for one Reel) | the piece's `1-idea.md`; after the read, the brand's `results.md` | 24 to 72 hours after posting, on the calendar |
| Up Again page and price | measure now; the price is tested from paid order 51 | money kept per 100 page visits (visits counted on the page since 2026-12-03: `python gift_counts.py --up-again`) | `product data/brand_ab.json`, `up-again-price-89-2026-12` | weekly: calendar `up-again-weekly-count` |
| Up Again in search and AI answers | measure; no split test (one page, Google sees one version; SearchPilot's tests needed 100 AI impressions a day) | Google impressions for the queries an answer targets, and their clicks (Search Console by query; the generative AI report if shown) | `product data/brand_ab.json`, `up-again-search-answers-2026-12` | calendar `up-again-seo-first-read` |
| Up Again orders and refunds | measure; never test | refunds per paid order and why; days from order to delivery | `docs/upagain-orders.md`, "Counts" | weekly, the same calendar entry |
| Paid ads, once the owner turns them on | test, with a stop line in dollars written before the first dollar | cost per payment against the money kept on a sale | `product data/brand_ab.json`; Up Again's drafted stop line: `docs/upagain-ads-2026-12-01.md` | the ad's `readAfter` |
| A new product or brand | measure: the market, then the offer, then the product, before any film | the market's own numbers | `docs/market-method-2026-12-01.md`; each step's yes in `docs/owner-decisions.md` | at each step |
| eBay listings | measure and compute; no design test can be read there | impressions, views and sales per listing | `lifecycle.py` (test, fix, keep, end); `docs/brand-testing.md` | `python lifecycle.py`; `python due.py` |
| Film-making skills (outside tools against our factory) | judge, with a fixed checklist and blind readers; not a market test | checklist total out of 30 per blind reader, with the dog-continuity row (a) as tie breaker | this file, the film skill test entry at the end; plan `docs/film-skills-test-plan-2026-12-14.md` | the day checkpoint 3 ends, calendar `film-skills-test` |
| Film factory fixes (a change inside our own factory) | judge, on stills, with blind readers and a fixed checklist; a market read only if the film would be posted anyway | mean of the readers' same-dog scores (1 to 5) across the cuts that show the dog | this file, the dog continuity entry at the end; baseline `docs/film-skills-test-2026-12-14/cuts-baseline-lifted-nightly.jpg` | calendar `film-dog-continuity-test` |

An area that starts testing adds its row here before its first test.

| Agent context efficiency | offline candidate review, then measured use | setup and context tokens; route and safety coverage | this section | after candidate checks; weekly at calendar `token-review` |
| Long context checkpoint | prospective before and after check | median context per chat; median per call; task checks and rework | this section and `product data/token_log.jsonl` | calendar `token-review`, 2026-12-16 |

### Agent context test, 2026-12-10

- **Hypothesis:** shorter wording in the root `CLAUDE.md` route table can save at least 10% of its 1,542 tokens without losing any destination or changing a task's route.
- **Control:** current root `CLAUDE.md`.
- **Candidate:** shorten route descriptions only. Keep every row, target, rule, and safety instruction.
- **Primary measure:** route-table token count using `o200k_base`.
- **Win:** save at least 155 tokens and pass every route and safety coverage check.
- **Kill condition:** any missing or changed destination, safety rule, approval boundary, or owner preference, or savings below 155 tokens.
- **Method:** compute token counts and review the same fixed route checklist against control and candidate. This is an offline paired check, not a live A/B test. If it passes, compare real setup-token telemetry after use before calling the saving verified.
- **Offline result:** candidate v1 failed review because it hid stop and ownership cues. Candidate v2 passed the stated checks: 307 fewer route-table tokens (19.9%), 38 of 38 destination cells identical, all text outside the route table identical, and 12 of 12 critical cues present. Approved candidate v3 changes only the 38 route labels. On the raw CRLF file with `o200k_base`, `CLAUDE.md` fell from 2,507 to 2,304 tokens, a reduction of 203. Caveman's savings ledger reports 203 fewer config tokens per turn with low confidence because the file changed again after the first fix was recorded. This file count does not prove lower real session usage. The latest Cave Score is 75/100, compared with 76/100 before; the detailed report shows the setup total at 3,182 tokens and the dead-load penalty at 11, up from 10, while the same 878 skill tokens remain. The score movement cannot be attributed solely to this route edit. Its route experiment is insufficient so far: 1 off session, below the 5 per arm minimum. Runtime savings remain unverified.

### Long context checkpoint test, active 2026-12-10

- **Exploratory signal:** the existing seven day `tokens.py` reading showed 8 chats, median 232,154 input-context tokens per call, 76.9% of calls above the 200,000 working target, and median 11,499,807 input-context tokens per chat. This reading suggested the test; it is not a result.
- **Hypothesis:** making the existing 200,000 warning require a state checkpoint and compaction before the next task step will reduce median input context per chat by at least 10%.
- **Control:** current `tokens.py hook` message. Record a fresh baseline after this plan and before the treatment.
- **Treatment:** change only the hook message. At the first warning, save current task state to its file and compact with a focus on the task before continuing. Start a fresh chat for a different job.
- **Primary measure:** median input context per chat over seven days, using `python tokens.py --log`.
- **Win:** at least 8 chats, median per chat at least 10% below the fresh baseline, median per call below 200,000, and task checks pass without rework.
- **Kill condition:** a failed task check, new rework, missed safety or owner approval, or no 10% reduction in median per chat. Revert the hook wording if any occurs.
- **Read:** calendar `token-review` on 2026-12-16. If fewer than 8 chats exist, record the sample as insufficient and read again at the next weekly review. Repeat a winning week before keeping the change as a permanent rule.
- **Method caveat:** this is a prospective before and after check, not a randomized A/B test. The first 2026-12-10 reading was exploratory and did not score task quality.
- **Treatment start, 2026-12-10:** the approved hook wording is now active. A synthetic 232,000 token transcript triggered the checkpoint message, and `python tokens.py --selftest` passed. This verifies the hook path and message, not a reduction in real context use. Read the live result on 2026-12-16 after at least 8 chats.
- **Second change, 2026-12-12 (owner: "Yes and whatever else Kem says"):** CLAUDE.md now also sends big reads to a subagent that returns only the answer, keeps a state file current per job, and asks the owner to type /compact at the warning instead of starting a new chat. The 2026-12-16 read therefore measures the hook wording and these rules together and cannot say which one moved the number. Baseline from the same reading: median 230,250 context tokens a call, 76% of tokens in calls above 200,000, session start p50 141,362, 9 chats (python tokens.py, 2026-12-12). Code comments and docstrings, measured the same day: 1,164,434 of 4,162,108 characters in 309 .py files (28%); moved out only as files are edited, not in bulk.

### Skill listing test, 2026-12-10

- **Hypothesis:** setting the 11 unused personal skills to `name-only` will remove their descriptions from this project's Claude context while keeping their slash names available.
- **Control:** Winget Claude Code 2.1.332 in this project, before the overrides.
- **Treatment:** the same executable with `skillOverrides` set to `name-only` for the 11 skills in `.claude/settings.local.json`.
- **Primary measure:** local `/context` before and after, with the same project and model.
- **Result:** estimated total context fell from 33k to 31.6k tokens, and Skills fell from 6.6k to 5.2k. All 11 target skills remained listed at under 20 tokens each. Project, plugin and built-in skill entries stayed the same.
- **Caveat:** this checks the skill listing, not task quality on real prompts. A model prompt returned 401 because the saved OAuth login had expired and could not renew. The latest Cave Score remains 75/100; its dead-load estimate remains 878 tokens and Caveman reports one session since the fix. The savings ledger has not yet measured this change. Sign in again before measuring task quality or real Claude session savings.
- **Launcher:** the initial PowerShell resolution was npm CLI 2.1.101. On 2026-12-10, the Winget install directory was moved to the start of the user PATH. New terminals should resolve 2.1.332; an already open terminal must be restarted to load the updated PATH.

### Deferred route table check, 2026-12-10

- **Hypothesis:** moving task-specific routes to a project skill will reduce always-loaded setup tokens while keeping every destination available when needed.
- **Control:** project `CLAUDE.md` before the approved change, 2,304 `o200k_base` tokens. Its 38 route rows counted 1,033 tokens with original CRLF line endings.
- **Treatment:** copied the complete route section byte for byte to `.claude/skills/wb8-navigation/SKILL.md`; replaced it in `CLAUDE.md` with the task-routing pointer. Safety and approval rules stayed inline.
- **Primary measure:** `o200k_base` tokens in the removed route section, pointer, and new skill description.
- **Offline result:** route section 1,033 tokens; pointer 18; skill description 20; estimated always-loaded reduction 995 tokens per message. `CLAUDE.md` is now 1,289 tokens, 1,015 below its previous 2,304. All 38 route rows were copied byte for byte. `git diff --check` passed.
- **Caveat:** the 995 estimate is setup reduction. A task that loads the routing skill also loads its route table, so total task-context savings depend on how often that route is needed. No authenticated Claude task or task-quality comparison has run yet. Recheck local Cave Score and task routing after Claude sign-in.

- **Post-edit Cave Score:** the latest `caveman learn report --json` returned 72/100 with 2,167 setup tokens, config tax 0, dumbzone 11, dead load 16, and subagent pressure 1. The prior score was 75/100 with 3,182 setup tokens. The absolute unused-skill estimate stayed at 878 tokens, which is 40.5% of the smaller setup and raised that component's penalty. The 121-session report does not yet reflect enough use of the new skill overrides. `caveman learn applied claude_md_weight:project` returned that the sink is not in the current plan, so no new ledger entry was created.

- **Authenticated route smoke check, 2026-12-10:** Claude 2.1.332 reported signed in. A read-only `claude -p --permission-mode plan` prompt returned the weekly usage limit before producing an answer. No route answer or file change resulted. Claude reported reset at 2026-12-12 9 pm Asia/Jerusalem. Live routing remains unverified until after reset.

### Film skill test, 2026-12-14

- **Where it comes from:** the leverage plan measured that the lead is the story, not the drawn style (3 of 8 drawn films passed 1,000 views, 5 stayed at 109 to 123, same style: `docs/upagain-leverage-plan-2026-12-14.md` lines 14 to 21). So a better engine is a small lever, step 3 above, and this test takes no film slot from a story test. The one known weakness of our factory an outside tool might fix: the dog looks different from shot to shot (`experts/brands/up-again/pieces/lifted-nightly/5-check.md`, seen 2026-12-14). Owner, 2026-12-14: "Yes goal".
- **Which way (step 2):** judge. Not a market test: at about 1,400 views a film (her-back 1,390, bed-days 1,394, his-chew 1,556: `experts/brands/up-again/results.md` lines 65 to 91) a style difference between two engines sits inside the noise.
- **Hypothesis:** at least one free outside film skill makes the fixed brief with the same dog in every shot, which our factory (`spec_film.py` with `scenes.py`) does not, without a key, a paid service or an account.
- **Control:** `brand/reels/up-again/lifted-nightly.mp4` (commit 8f1f0930), our factory's film of the same brief.
- **Treatment (one change: the engine):** the same fixed brief rendered by each candidate that passed its safety read (`docs/film-skills-test-2026-12-14/safety-*.md`): `claude-easy-video-skills`, `animation-studio`, `opus-js-animations` (with `get_audio.py` and `voiceover.py` never run), and, only for the files named in plan section 11, `claude-video-skills` (`explainer-engine` and `explainer-line-essay`) and `video-shotcraft` (`template/`). `watch-video` makes no films: it is tried only as a read-back of our own control. Each renders in its own throwaway folder, silent, with the network blocked, scripts off at install, no keys.
- **Fixed brief:** the her-back chain, 9:16, 1080 x 1920, 9 to 11 s, silent or ticks only. Night, an old small dog at the bed, the words "She's lifted him every night for two years.", her arms lift him; he then walks up four grey steps by himself and sits on the bed; end card with the buyer's own photo `cloudflare/upagain/public/img/buyer-bed-dogs.jpg`, "Bed steps for small old dogs", "Link in bio".
- **Must pass (any miss kills that candidate):** (1) 1080 x 1920 MP4, 4 to 20 s by `ffprobe`; (2) runs with no key, no paid service and no account; (3) no call during the render to a host outside package registries, as the trial note saw it; (4) no word or shape cut off at the edges, words inside the safe zone; (5) the same dog looks like the same dog in every shot. Our control fails row 5, said first.
- **Primary measure:** two blind readers each score every film 1 to 5 on six rows: (a) same dog in every shot, (b) the first frame reads with the sound off, (c) the dog's motion reads (lifted, then climbs), (d) the words are legible, (e) the drawing is warm and hand made or can be matched to our watercolor look, (f) the end card works. Total out of 30 per reader. Each reader sees only six frames per film cut from the MP4 at 0.5, 2, 4, 6, 8 s and the last second, with labels A, B, C and so on; the lead keeps the key.
- **Win (offline):** the candidate passes all five must-pass rows, both readers rank it above or equal to the control on the total, and above it on row (a).
- **Kill condition (this told us nothing or the candidate loses):** any must-pass miss; a safety red flag found while running; or a candidate both readers rank below the control. If no candidate beats the control on row (a), the answer is "keep our factory" and the test stops there.
- **Read date:** the day checkpoint 3 ends. Written in section 8 of the plan, and `python due.py` item `film-skills-test` closes only on a `RESULT:` line in the plan.
- **Cost:** owner minutes 0, dollars 0. More than that is a veto and needs the owner's yes.
- **What it is (step 7):** two readers and one film per arm is a lead, never a finding, and the count goes in the result. A win is repeated on a second brief (a different story from `specs/`) before it is called verified.
- **Caveats, said first:** (1) part of what this measures is the drawing skill of the sub-agent that drives each candidate, not the candidate alone; (2) six frames cannot show motion, so row (c) is read from stills and the result says so; (3) the drawing style may reveal which film is the control, so the readers are blind only to the labels; (4) the ElevenLabs account has free credits (owner, 2026-12-14) but no candidate renders with a voice, because a voice is a second change (step 5): a voice test is its own entry, written first, and uses free credits only; (5) a candidate that wins is not installed in the real environment or posted without the owner's yes.
- **Result, 2026-12-14 (a lead, 2 readers, 1 film per arm):** no win. Totals out of 30, reader 1 then reader 2: our control 25 and 23; opus-js-animations 24 and 23; video-shotcraft 23 and 25; claude-easy-video-skills 22 and 22; animation-studio 20 and 20; claude-video-skills 16 and 16. Three of five beat the control on keeping the same dog (row a: control 3 and 3; claude-easy-video-skills 5 and 4; opus-js-animations 4 and 4; animation-studio 4 and 4) and lost on warmth, the first frame or the words. The control's weakness is confirmed: the dog changes size and style between shots. Both readers guessed the wrong film as ours. Full tally, notes and files: `docs/film-skills-test-plan-2026-12-14.md` section 8 and `docs/film-skills-test-2026-12-14/`. `watch-video` gave no read-back of a film (it only cuts frames), so it adds nothing over ffmpeg.
- **What it means:** keep our factory. One idea to test on our own factory, not taken yet: draw the dog once as a single reusable drawing at one size and reuse it in every shot, which is how the trial drivers of the three films that scored well on row a kept the dog constant. That is the driver's method, not an outside tool's feature, and it is a separate test to write first (step 4) with the owner's yes. Nothing from this test is installed in the real environment or posted.

### Dog continuity test, 2026-12-14

- **Where it comes from:** the film skill test (above) scored our control 3 and 3 on "the same dog in every shot", and `python brand/reels/up-again/spec_film.py brand/reels/up-again/specs/lifted-nightly.json --cuts` shows the break at the 4.60 s cut: the lifted dog (tan, brown ear) becomes a small climbing dog with a grey muzzle (`scenes.py` `_bed_days`, `climbs-steps` and `settles-on-bed` default `grey` True, drawn at `S_DOG` 0.65). Owner, 2026-12-14: "Yes". Our own note says the same: `experts/brands/up-again/pieces/lifted-nightly/5-check.md` line 13.
- **Which way (step 2):** judge, on stills. Not a market test: one film at about 1,400 views cannot show a look difference (see the film skill test above), and no film is rendered or posted by this test.
- **Hypothesis:** drawing the climbing and settling dog with her plain coat (`"grey": false` on `climbs-steps` and `settles-on-bed`, a spec change only, no code change) makes the dog read as the same dog across the 4.60 s and 6.20 s cuts.
- **Control:** `brand/reels/up-again/specs/lifted-nightly.json` as it stands (grey default True).
- **Treatment (one change):** a copy of that spec with `"grey": false` in the params of the two beats, saved as `specs/lifted-nightly-plain.json`. The camera distance (0.65), the poses, the words and the cuts stay the same (step 5).
- **Primary measure:** two blind readers score, 1 to 5, "the dog after the cut is the same dog as the dog before it" for the 4.60 s and the 6.20 s cut of the control and of the treatment (four labelled images, order shuffled, key kept by the lead). The one number is the mean of those 4 scores per arm per reader (2 readers).
- **Win:** the treatment mean is at least 1.0 above the control mean for both readers, and no reader scores any treatment cut below the same control cut.
- **Kill condition (this told us nothing or it is worse):** any treatment cut scored lower than the control cut by either reader; or a gap under 1.0 for either reader; or either reader says the plain dog looks worse as a dog (a written note). On a kill, the grey tint is not the cause, and the next candidate is the body shape and size (`S_DOG`), written as its own entry first.
- **Read date:** the day the strips are scored (calendar `film-dog-continuity-test`, due 2026-12-21; the check is a line starting `DOG RESULT:` in this file).
- **Cost:** owner minutes 0, dollars 0. A render of the winning spec as a real film, and any posting of it, needs the owner's yes and the piece gate.
- **What it is (step 7):** a lead: two readers, two cuts, one film per arm. A win is repeated on a second spec (a different film with the same dog) before the factory default changes.
- **Result, 2026-12-14 (a lead: 2 readers, 2 cuts, 1 film per arm).** Key: P is the treatment at 6.20 s, Q the control at 6.20 s, R the control at 4.60 s, S the treatment at 4.60 s. Same dog, 1 to 5, reader 1 then reader 2: control 4.60 s: 4 and 4; treatment 4.60 s: 3 and 3; control 6.20 s: 3 and 3; treatment 6.20 s: 4 and 3. Mean per arm: reader 1 treatment 3.5 against control 3.5, reader 2 treatment 3.0 against control 3.5. Files and the picture each reader saw: `docs/film-skills-test-2026-12-14/dog-test/`.
- **Verdict against the written rule:** KILL, on all three conditions. A treatment cut scored below the same control cut (4.60 s, both readers, 3 against 4); the gap is under 1.0 for both readers; and both readers wrote that the treatment dog looks worse at 6.20 s (reader 1 "yes, slightly", reader 2 "yes"). The grey tint is not the cause. At the 4.60 s cut the lifted dog already has the grey muzzle, so removing it from the climbing dog created a muzzle mismatch (reader 1 on S, reader 2 on S), while in the control both dogs share the muzzle and the break is the size and body: "the right dog is much smaller" (reader 1 on R), "slightly less detail because it is smaller" (reader 2 on R). The loser, kept as a record: `specs/lifted-nightly-plain.json` (`grey: false`). Do not apply it.
- **What it means and the next candidate:** the 4.60 s break is the size (`S_DOG` 0.65) and body shape of the climbing dog against the lifted dog, as the kill condition said. It is a separate test, written first, with the owner's yes: a candidate treatment needs a way to draw the climbing dog at the lifted dog's scale or proportions, which touches `scenes.py` `_bed_days`, shared with a finished film (`bed-days`), so it is a code change and not a spec change. A second weakness showed at 6.20 s: both readers scored the control 3 and 3 and described odd goggle-like eye patches on the settling dog (the grey tint's eye zones), which is a second thing to test.
- DOG RESULT: kill. The grey tint is not the cause. Two readers scored the same dog across 4 cut pictures (2 cuts, 2 arms): the treatment (plain coat) scored 3.5 and 3.0 against the control's 3.5 and 3.5, and lower than the control at the 4.60 s cut for both readers. A lead, not a finding. The break is size and body shape; the next test is a code change and needs the owner's yes.
