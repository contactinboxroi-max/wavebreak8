# The store's structure and workflows, checked against the profit goal (2026-11-10)

Asked for by the owner: study Alex Hormozi, Jake Van Clief, Kem (`kem_glitch`) and Mark Builds Brands on YouTube,
Instagram and GitHub, then go through how the business is built and run, find the flaws (stale facts, waste, false
assumptions, unchecked claims, the way the AI work is set up) and fix them in the way most likely to reach the
profit goal, in line with Hormozi's ideas. These are findings, not authorization: every change to the charter, the
live store or money still needs its own yes. Judged by Claude, not `route.py`: judgment with no checkable right
answer. Every store number was read on 2026-11-10 with the store's own tools unless a date says otherwise.

## The plain answer
- **The goal is $250 a month by 2027-04-30. The store kept minus $2.67 on eBay so far in November and $16.23 in
  October.** Five sales since 2026-09-24, on three listings: the grin balaclava 3, the manicure set 1, the steering
  wheel cover 1.
- **The main workflow, more listings every day, cannot reach the goal by itself at today's rates.** The arithmetic
  is in section 2. It tops out somewhere between about $37 and $66 a month, because eBay's selling limit holds
  about 205 listings at today's stock and each listing earns cents a month.
- **The thing that limits the store is not traffic sources and not the number of listings. It is that a buyer who
  lands on a listing rarely buys (1 in 196), and eBay shows the listings rarely.** Both trace to the same three
  facts the store already measured: 30 feedback at 85.7% against rivals' median 2,475 at 99.5%, delivery in 11 to 16
  days against 4 to 9 for sellers with stock in the United States, and no sold count. Hormozi's test for this is
  one question: is it a constraint or a complaint. This is the constraint. The channels are not.
- **Since 2026-10-24 the work went to new things** (Etsy, the gift page, cold emails, two rounds of Meta ads,
  Pinterest) **and none has a traced sale.** Hormozi's name for this is the woman in the red dress: when the real
  problem gets hard, a new field looks greener. His answer is always the same: more of what sold, then better,
  and new only last.
- **One money bug was found and fixed today.** The daily profit reading left out the fees of eBay's pay-per-click
  ad (the oval watch's Priority ad). November read plus $3.66; it is minus $2.67.

## 1. What was studied, and how far it can be trusted
| Who | What was read | What it is worth here |
|---|---|---|
| Alex Hormozi | The video the owner sent (`Ys3o-iqGcoE`, "If You Only Watch One Wealth Video", 31 minutes) and three more in full from YouTube's own captions: "Helping E-Commerce Business Owners Scale" (41 min), "How To Make More Money Than You Deserve" (18 min), "What Makes The Perfect Business" (20 min). Five more were fetched and not read. His Instagram saves were already in `docs/instagram-saves.md`. He has no GitHub of his own. | The frame for this whole file. Captions are machine-made. Every video ends in a pitch for Acquisition.com. |
| Jake Van Clief (`lostandlucky`, GitHub `RinDig`) | "You're Automating The Wrong Layer" (27 min) in full; one more was fetched and not read, four gave no captions. GitHub: `icm-architect` (2,263 stars, last change 2026-10-24), `Interpretable-Context-Methodology` (1,452 stars), `cost-of-remembering`, `agentless`, 30 or so others. Instagram profile: 161K followers, a paid community. | This repo is already built his way (folders and plain files, one agent, `docs/map/`). Our copy of `icm-architect` is from 2026-08-25, two months behind his. Nothing in the newer one was reviewed. |
| Kem (`kem_glitch`, "GlitchCat Club") | Nine reels: seven read today from the transcripts on disk, two from earlier notes. Instagram profile: 23.3K followers, glitchcatclub.com. No YouTube channel or GitHub account of his was found; two strangers' GitHub repositories say they follow his method and were not opened. | The clearest rules for the AI side: three workers (a person, the model, plain code), move work from the model to code, a task is only a task if a test decides it, change one thing at a time and measure. |
| Mark Builds Brands | `docs/mark-videos-findings-2026-11-07.md` already covers 12 of his 107 long videos. Today: his newest saved reel (pictures only) and his Instagram profile (178K followers, a paid mentorship). His newest long video gave no captions; his 36 minute course video was fetched and not read. | Nothing new. His own numbers put the necklace at break-even on ads (that file). |
| The owner's new saves | 9 new, rows 131 to 139 in `docs/instagram-saves.md`. The ORO Newstead film was studied frame by frame: `docs/oro-newstead-ad-2026-11-10.md`. | Two real product Reels and one real paid ad; six are about making ads with AI. |

**The video the owner sent is about what to do with money once there is a lot of it.** Hormozi says so himself:
under $250,000 a year of net income most of it does not apply. It is mostly United States tax law, which is not
Claude's to advise on and not the owner's country. Four ideas in it do fit:
1. **"It's not what you make, it's what you keep."** The store's profit number left out a fee (fixed) and leaves
   out every cost outside eBay (section 3, card 1).
2. **Decide the money rules once, ahead of time.** That is what the charter is. Keep it.
3. **"Volume negates luck": look at a thousand deals, pick one.** The daily product check is the right kind of
   machine. It is starved of inputs (section 3).
4. **"Diversification is an antidote for ignorance", and "don't risk the empire for a pot of gold."** Many small
   channels is not safety. The account's standing comes before any growth idea.

## 2. The store scored the way Hormozi scores a business
His five advantages ("What Makes The Perfect Business"), each as he defines it:
| Advantage | The store today | Evidence |
|---|---|---|
| Sticky (buyers come back) | None | One-time gifts and tools; eBay owns the buyer; no email. He ranks this first: without it "you will always be in the sales business". |
| Expensive (high margin) | Low | The middle offer made $7.06 gross at 1.86 times cost; 2 of 93 offers pass $25 gross and 3 times cost (`docs/mark-videos-findings-2026-11-07.md`). October: $16.23 on 3 sales. |
| Expanding market | Yes | He names e-commerce as growing. |
| Light to run | Yes | No stock, no staff, code does the checks. |
| Unique | None | The same AliExpress items as sellers with 80 times the feedback and faster delivery. |

In his other video dropshipping sits in "easy, low money": "great starter cash businesses", good for learning and
first cash, rarely more without one of the five. So $250 a month is a fair first target for this kind of store, and
$1,000 a month needs one more advantage: a higher margin product, a repeat buyer, or delivery and trust that match
the rivals.

**The arithmetic of "more listings".** (Arithmetic on 5 sales, so a rough guide and not a forecast.)
- 5 sales in 47 days made $23.71 before the Priority ad's fees: $4.74 a sale, about $15 a month, from 84 listings.
- That is $0.18 a listing a month now, or about $0.32 if October's $16.23 is set against roughly 50 listings live
  that month (the 50 is an estimate, not a count).
- eBay's selling limit is $13,000 and 1,100 units; 84 listings use $5,316.28 and 261 units. At that stock the dollar
  limit holds about 205 listings.
- 205 listings at $0.18 to $0.32 is about $37 to $66 a month. The $250 goal would need 780 to 1,390 listings.
- The daily check passed 23 products in the last 15 days it ran, about 1.5 a day, against a target of up to 5.
- In views: at 1 buyer in 196 and $4.74 a sale, $250 needs about 10,300 listing views a month. The store gets
  about 520. A listing that makes $15.88 a sale (the necklace) needs about 3,100.
- What could change it: the $7.00 floor (from today) lifts profit a sale on new listings; the life cycle rule
  replaces listings that never sell; December is the gift season. None is measured yet.

So the lever is not the count of listings. It is what one visitor is worth: how often they buy, and what a sale
makes. That is "better", not "more of everything".

## 3. Flaws found, and what was done
### Fixed today (repo work, no live store change)
1. **The profit reading missed a fee.** `goals.py` subtracted eBay's pay-per-sale ad fee and not its pay-per-click
   fee (`PREMIUM_AD_FEES`, 6 charges, $6.33 in November so far, the oval watch's Priority ad). It now counts both.
   Read back: September $3.82, October $16.23, November minus $2.67 (was plus $3.66). eBay bills these fees some
   days late (the ad report showed $12.33 for 2026-11-03 to 11-07), so November will fall further.
2. **The nine new saves are filed** (`docs/instagram-saves.md`, rows 131 to 139) and the ORO film is written up.
3. **A stale note about this computer was corrected:** the built-in browser was signed out of Instagram at the
   start of today; the owner signed it in.

### Checked and found sound (so nobody re-checks it)
- **The necklace ads are under their stop rule.** Each ad set is judged alone at $35: real-looking 52.35 shekels
  (about $16.55), cartoon 61.67 (about $19.50). No necklace order.
- **No buyer is waiting to be asked for feedback.** `feedback_prep.py`: no delivered order without feedback.
- **Orders:** nothing unshipped; 4 delivered, 1 on the way.

### Needs the owner (cards, in the order they matter for profit)
1. **DONE 2026-11-10 (owner "Yes, as shown"; `docs/owner-decisions.md`): show what the store keeps, not only what
   eBay pays.** As first written: goal 5 counts eBay only. Outside eBay, November so
   far: Meta ads 146.66 shekels on the necklace across both rounds (about $46.37 at the plan's rate; 342 clicks,
   0 necklace orders) and about $10.77 of AI video. Proposed: the daily reading gains one line, "spent outside
   eBay this month", from a small ledger file. Needs a yes because it changes goal 5's wording.
2. **DONE 2026-11-10 (owner "Yes, stop all four"; `docs/owner-decisions.md`): one channel until it pays.** As first
   written: the 2026-11-15 page already asks keep or stop for Etsy (18 listings, 0 sales),
   Pinterest (306 views, 3 clicks), cold emails (9 sent, 0 replies on 2026-11-08) and Amazon. Hormozi's answer to
   an owner in the same spot was to stop the three weak ones and put everything on the one that carries the rest,
   and that deciding to stop is "some of the best money you ever spend". Recommendation: stop all four, and keep
   Facebook and Instagram only as the free place to try one product's Reel.
3. **DONE 2026-11-10 (owner "Yes, as shown"; `docs/owner-decisions.md`, `docs/feedback-batch.md` "CARD 3"): more of
   what sold.** As first written: three listings made every sale and the balaclava made three. The next 28 days of
   listing work goes to its family (the 3 pack went live today; its worn-in-the-snow photos are proposed in
   `docs/ebay-winning-listing-2026-11-10.md`) and to products whose selling rival ships from China, where our
   listings are shown 2.22 times a day against 1.20 (`docs/traffic.md`).
4. **The one purchase that attacks the constraint: stock in the United States for one proven product.** It fixes
   the delivery date and the "US only" filter together. Hormozi: profit not needed to live on is the experiment
   budget, and a tool that rivals also have to buy is a moat. The paper costing is already due 2026-11-15
   (`us-stock-reinvest-hold`). A caution from today's reading: US sellers of the same balaclava sell at $8.99 to
   $9.89, so the costing must show a profit at their price, not at ours. The money is the owner's.
5. **Room to grow.** Ask eBay to raise the selling limit, or carry 1 to 2 units a listing where it is about 3 now.
   Without one of these the catalogue stops near 205 listings. Account matters are the owner's.
6. **Paid ads.** Hormozi's e-commerce answer: buying clicks for a one-time product with no brand and no repeat
   sale gets less profitable as it grows, not more. Our own numbers say the same: at 1 buyer in 196 and $0.17 a
   click a sale costs about $32.67 in clicks against $15.88 of profit (`docs/traffic.md`, 2026-11-08). Recommendation: let the running test end on
   2026-11-14 as planned, and do not start the necklace's eBay Priority ad that day unless a necklace has sold.
7. **The cold email routine, before it is created (due 2026-11-13).** Kem's warning fits it exactly: one
   unattended agent would hold the owner's whole Gmail (read and send) and also read strangers' web pages, which
   can carry hidden instructions. The routine's steps limit what it searches, but the connection itself does not.
   If card 2 stops cold emails this is moot. If not: a separate mailbox for it, or drafts that the owner sends.

### Flagged, small
- **The daily product check is starved.** Yesterday 18 products checked and today 31, against a target of 40;
  today 117 candidates were logged "eBay listing could not be read". The likely cause is eBay's limit of 5,000
  reads a day, open with eBay since 2026-10-03 (calendar `ebay-growth-check-reply`, 2026-11-17). Not confirmed
  today.
- **A job is overdue:** "carousels" last ran 31 hours ago (26 allowed). Not looked into today.
- **One branch is not on master:** `claude/funny-gauss-sw3bhx` (the daily message's freshness line).
- **Too many open reads for the traffic.** 53 open calendar items, 49 due within 30 days, 7 tests waiting to be
  read, 13 listing fixes due. `docs/brand-testing.md` already says a buying test needs about 4,573 views a group
  and the store gets about 520 a month. Kem's rule is the same: one change at a time, on a number the surface can
  really report. The 2026-11-15 page already carries this.
- **`docs/marketing/hormozi-frameworks.md` is dated.** It still says the store runs no paid ads and is frozen to
  2026-10-16. Its frameworks stand; its "state at writing" lines do not. Left as a dated record.

## 4. What the AI side gets right, by Jake's and Kem's rules
Kept on purpose, so a later session does not "fix" it: one agent and plain files, not many agents; every live
write gated in code (`tickets.py`, the charter's dials); checkable sorting work sent to cheaper models with a test
(`route.py`); what must outlive a session kept in files, not in a chat. The gap they would both point at is the one
found today: a number the owner steers by had no test for a fee type that did not exist when it was written. The
habit to keep: when a new kind of money starts moving (a new ad type, a new channel), add it to the profit reading
the same day.

## Added the same day by a second session: the rest of the reading, and what it changes
**Read in full, from YouTube's own machine-made captions:** Hormozi `uaLNfijnp-8` (a dental practice, 8,056
words), `9q5ojtkqsBs` (AI in a business, 5,597), `B-ogfFiQpXg` (a private clinic, 6,848), `H8QfAfCbOXs` (who stays
on a team, 3,067), `fr78adfAnuA` (AI by department, 3,463); Jake Van Clief `MkN-ss2Nl10` (folders as the
workspace, 4,416), `H2bYz5kIYk4` (his essay read aloud, 5,633), `KFmnlS9Y3qo` (a class answer on sub-agents,
2,023), `dZ8P7zevuGw` (1,030), `JPJ0gbCUSQk` (846); Mark Builds Brands `gibfOUrovCg` (his 0 to $1,000 a day
course, 8,471). Jake's GitHub READMEs: `Interpretable-Context-Methodology`, `agentless`, `cost-of-remembering`,
and the three changes to `icm-architect` since our copy. **Not read:** Mark's `BMtXze0kUaI` (YouTube refused its
captions twice, error 429); the papers behind Jake's READMEs; any video's picture. Transcripts were kept out of
the repo.

**What changes a conclusion of this file.**
1. **Section 3, card 4 (US stock) is narrower than written.** Costed at the US rivals' price, US stock loses
   on everything that has sold; it works only for a product priced about $27 or more
   (`docs/trust-delivery-plan-2026-11.md`). Hormozi's advice to the dental practice fits the result: get one
   location right before opening more. Here: make the listing that sold better before buying stock for one
   that has not.
2. **Delivery is a lever in his terms too, and it is the dearer one.** In the same video he says that making
   any sale faster almost always raises sales, and that buyers pay more for speed: that is the case for US
   stock. He also says more marketing does nothing for a business held back somewhere else: that is the case
   against buying clicks while a visitor buys 1 time in 196. Both were already this file's direction; the new
   part is the order, free steps first.
3. **Section 4 was too kind to the AI side.** Tracing each workflow found sixteen faults
   (`docs/workflow-trace-2026-11.md`). The three that matter by Jake's and Kem's rules: the routines' own
   instructions held facts (6 posts a day, an Etsy post, a second search) that had gone stale, where his method
   keeps a fact in one file and points at it (his `agentless` README quotes a measurement in which a 54 word
   instruction pointing at rule files beat one of 4,115 words with the rules pasted in; a small sample, by its
   authors' own word); an action that cannot be undone was decided by a session and not by code; and four
   tools that act without a yes have no test.
4. **Mark's course names this store's own markets as the ones to avoid:** jewelry (he says it is hard to
   stand apart on anything but looks), clothing, and novelty gadgets. His margin rule is 3 times cost and at least
   $20 of profit a sale. This does not change a decision here, it sharpens section 2's table: by his test the
   catalogue is in hard markets at low margin, which is why the $27 line in point 1 matters.
5. **Nothing in the eleven videos argues for a new channel or a new tool.** Hormozi's two AI videos say to
   write down each task at its smallest and automate one fully, and to judge an AI step against the same bar as
   the person it replaces. Jake's say the model is the runner and the instructions are the program. Both point
   at the work done today, not at more.

## Not checked
- Whether the fifth sale's buyer came from any ad or post (eBay does not say).
- (Read the same evening: 85.7% and 30, eBay `GetUser`; `docs/trust-delivery-plan-2026-11.md`.)
- Mark's `BMtXze0kUaI` (captions refused twice). The other eleven listed here on 2026-11-10 were read the same day (section above).
- Kem's paid community and his "artifacts", which sit behind his Instagram broadcast channel.
- Why `inbox.py` took well over 10 minutes that morning. Timed part by part the same evening it took 181 seconds
  for the goals, 168 for the whole message after two fixes (`docs/workflow-trace-2026-11.md`, section 6); the
  rest of the morning's wait is not explained.
