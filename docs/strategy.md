# Strategy, account, and status log

READ THIS for strategy decisions, store/promo decisions, the Aug-4 conversion read, or to check
what parked/done work exists.

## Path model
- **Path-1 (US-warehouse fast-ship + $0 capital + arbitrage) = DEAD** (2026-07-20). AliExpress
  US-warehouse stock priced near-RETAIL at every ticket size -> no arbitrage spread. Fast-ship is
  NOT a price lever (sold price tracks BRAND + tier, not ship-origin). US-ship DOES buy conversion
  lift + search ranking + fewer INR cases (backend, protects rehab acct) but can't rescue a thin
  SKU. Dead SKU: `product data/kits/action_cam_water_kit.json` (RED-DEAD, do NOT rebuild).
- **Path-2 (China-ship bundles) = current model.** Only model holding all 3 walls: no capital
  (dropship, buyer pays first), fragile rehab acct (go slow, no inventory risk), no brand (bundle =
  the moat, escapes commodity price-compare ceiling).
- **Path-3 (graduate one winner to US-ship) = SPEC'D + PARKED.** GATE: no purchase before Aug-4 CVR
  data. **GATE STILL UNMET as of 2026-08-03, and not for a timing reason.** The read was pulled
  forward and run that day: 15 of 16 kits produced 4 VIEWS COMBINED in 30 days, so there is no CVR
  to gate on and there will not be one at this traffic level. Path-3 needs a "proven CVR" SKU and
  the store currently cannot prove CVR on anything except pro-dive. Do NOT spend the ~$388 bulk
  pre-buy against an unmeasured CVR. See "THE AUG-4 READ, PULLED FORWARD" below. Take ONE proven SKU, self-hold, US-ship fast for a convenience premium + trip-deadline
  buyers. SKU criteria (ALL): proven CVR + >=25% margin + single-SKU + small/light. Qualify: Beach
  26.9%, Snorkel Care 28.4%, Kids 35.7%, Cruise 28.1%. FAIL: Dive Nav 16.8%, Pro Mask 14%. Phase A
  = bulk pre-buy 25-30 units (~$388 @ risk), self-ship US; KILL <15/30 in 60d, WIN >25/30 in 45d ->
  Phase B (Alibaba factory-direct MOQ 50-100, unit ~$9). BLOCKER: where does US inventory live + who
  ships? UNANSWERED.
- **Diversification (counter-seasonal) = SPEC'D.** Beat summer-only seasonality. Ranked: (1) Cruise
  kit = DONE/LIVE; (2) Indoor pool swim kit = DONE/LIVE (Swim Training Kit 158119731817, video +
  promoted @12% 2026-07-26); (3) Dry-bag -> 4-season repackage (Kayak/Fishing/Ski);
  (4) Q4 gift-boxed dive sets; (5) Travel organizers (biggest TAM). China-dropship first ($0), let
  data pick the Path-3 winner.

## Freight traps are PER-SELLER, not per-category (2026-07-30, REUSABLE)
The kayak-anchor lesson got over-generalized into "long or bulky item = freight trap, kill the
lane." **That is wrong as a category rule and it nearly killed a lane that shipped fine.**

Ski and snowboard bags **ship folded flat**. The sourced 182cm bag goes as a 30 x 24 x 6 cm parcel
at 0.325 kg; a 420D comparable ships at 10 x 10 x 5 cm / 0.255 kg. Both free-ship eligible.

Proof in both directions, same search, same day, same US ship-to context:

| Item | Price | Shipping | Landed | Verdict |
|---|---|---|---|---|
| 3256812529695636 | $11.13 | **$17.27** | $28.40 | KILLED |
| 3256810086129447 | $15.07 | **FREE** | $15.07 | SHIPPED, now live |

The second bag is physically LARGER and lands at half the cost. What differs is the seller's
freight arrangement, not the product's bulk.

**Rule: read the actual shipping line on the PDP before killing a lane on assumed bulk.** Judge
freight per listing, never per category. A one-line check on two or three PDPs is cheap; discarding
a whole viable lane on an assumption is not. This finding is what let the ski bag kit exist at all
(live 2026-07-31, ItemID 158137955003, 26.9% net).

## Terapeak scouting: the `dayRange` trap (2026-07-31, REUSABLE)
Seller Hub Product Research **silently ignores `dayRange=365`** in the URL and serves the last ~30
days instead. Nothing errors, nothing warns, and the numbers look perfectly plausible. Caught
2026-07-31 while scouting winter lanes: the rendered date axis read "Jul 3 - Jul 31", so a WINTER
product was about to be judged on JULY demand (top comp: 3 units sold). Kill or ship decisions were
one glance away from being made on the wrong season entirely.

**Always use an explicit custom window and always read the rendered date axis back before trusting
any number on the page.**

```
https://www.ebay.com/sh/research?marketplace=EBAY-US&keywords=<terms>
  &dayRange=CUSTOM&startDate=<epoch_ms>&endDate=<epoch_ms>
  &categoryId=0&offset=0&limit=50&sorting=-itemssold&tabName=SOLD
```

Winter window used for the Q4 counter-seasonal scouts (last real snow season):
`startDate=1761955200000&endDate=1772236800000` -> renders "Nov 1, 2025 - Feb 28, 2026".

Two more scrape notes, same page:
- The page hydrates late. A scrape run too early returns metric LABELS with no values. Re-scrape.
- Metric label is **"Avg sold price"**, not "Average sold price". A regex on the long form matches
  nothing and quietly falls through to whatever the fallback is, which is worse than an error.

Counter-seasonal reads only mean something inside the season. A summer read on a winter product is
not a weak signal, it is a wrong one.

## Paired-search lane sizing: bare hero vs "<hero> kit" (REUSABLE)
Every lane gets TWO Terapeak searches in the same window, not one: the bare hero term (`dry bag`,
`fishing pliers`, `ski bag`) and the bundle form (`<hero> kit`, `<hero> set`). They answer different
questions and only the pair is decisive.

- **Bare hero** sizes total demand and tells you the price ceiling buyers already accept.
- **Bundle form** tells you whether anyone is buying the BUNDLE framing at all, which is the only
  thing this store sells. A fat bare-hero lane with a dead bundle lane is a lane where we would be
  the only bundler, which reads as opportunity and is usually just proof that buyers in that lane
  want one cheap item.

The paired read also exposes the bundle premium directly: bundle avg sold minus bare avg sold is
what the packaging is worth in that lane, and it is the number the margin model has to clear. If
the premium does not cover the extra components' landed cost, the lane is dead no matter how big
the bare-hero number looks.

Run both inside the same custom window (see the `dayRange` trap above), and for counter-seasonal
lanes inside the same SEASON window. Per-lane numbers for the lanes actually shipped are in git
history on each kit's commit.

## AliExpress scrape traps (REUSABLE, every one of these cost real time)
- **Ship-to defaults to IL.** Force `www.aliexpress.us/item/<id>.html?shipTo=US` and then VERIFY the
  US context on the rendered page (top-nav flag). Prices read HIGHER under US than an ILS/3.7
  estimate, so an unverified read produces margins that do not exist.
- **A fetch is not a page.** `fetch()` from a logged-in tab returns HTTP 200 and a ~76KB SPA shell
  for a healthy item, a dead item and a redirect alike. Liveness needs a RENDERED page. See the
  link-rot section below.
- **"Almost sold out" contains "sold out".** A naive sold-out regex matched a promo badge on a
  fully-stocked item. Compute the `almost` case FIRST and require its absence. Any substring test on
  marketing copy needs the same treatment.
- **Synthetic JS clicks do not switch variant chips.** The PDP is React and ignores a dispatched
  click, so the price/stock you read after a scripted variant switch is the PREVIOUS variant's. To
  confirm a variant exists without clicking, enumerate the variant image `alt` text.
- **Video URLs are in the page source.** The PDP `runParams` carries the supplier video URL with no
  gallery click needed. (Whether to USE supplier footage is a separate question; motion clips get
  moderation-stripped, see docs/video.md.)
- **One listing, two ids.** `us_id = global_id + 2**51`. Covered below, but it belongs on this list
  because it looks exactly like a scrape failure and is not one.

## Category lookup: GetItem-tallying is THE method on this account (REUSABLE)
Every documented route to a leaf category id is dead here:

| Route | State |
|---|---|
| Taxonomy API | 403, no `commerce.taxonomy` scope |
| Browse category suggestion | 403 |
| Trading `GetSuggestedCategories` | edge-blocked, "Service Unavailable - Zero size object" |
| Trading `GetCategories` | edge-blocked, same |
| Trading `GetCategoryFeatures` | edge-blocked (confirmed 2026-08-02 on the 87089 probe) |
| Trading `GetItem` | **WORKS** |

So the method is: find live competitor listings in the lane, run `GetItem` on each, and tally the
`PrimaryCategory`. The modal id is the leaf. Sample sizes actually used: ski bags 25 comps, 25/25
returned **21229**, and the listing published clean. Fishing tools 3 comps -> **179997**, published
clean on the first commit with no 25002. Beach v4 needed a different question, does the leaf support
variations, answered the same way: 30 live comps, 28 in-category, **21 of those carrying
`<Variations>`** (`_probe_87089_vars.py`).

Two things this buys beyond the id itself: a category that 25 live sellers use is a category this
account is not gated out of, and the presence of `<Variations>` on real listings is better evidence
than a feature flag we cannot read anyway.

**The row above says Browse CATEGORY SUGGESTION, not Browse.** Corrected 2026-08-03: the table
previously read "Browse API | 403" and that overstated it into a whole API. `GET
/buy/browse/v1/item_summary/search` works fine on a `client_credentials` token, which is how the
2026-08-03 twelve-lane scout ran with Chrome MCP down. It finds the comps that this GetItem tally
then needs, so the two are complements, not alternatives. See CLAUDE.md "Browse
`item_summary/search` WORKS here" for what it can and cannot measure (competition and asking price,
never demand).

## A supplier TITLE is not evidence of what ships (REUSABLE, HARD RULE)
The fishing kit was scoped as a 6-piece because the pliers listing reads "with Sheath & Lanyard".
Opening the gallery, neither ships. The wire across the handles that looked like a lanyard is the
return spring. The kit was corrected DOWN to 4 pieces before publish.

**Rule: every advertised piece must be visible in a supplier gallery photo you actually opened and
looked at.** Titles are SEO surface and are padded routinely; the lane's top comp is a "7-Piece"
whose extras are a lanyard and sheaths.

This is not a copy-quality issue, it is a defect-risk issue. On an 85.7% account one "not as
described" return plus the negative that comes with it costs more than the sales the overclaim wins.
`fishing_tool_kit_apply.py` enforces it in code: `guard_copy()` HARD-FAILS the build if sheath,
lanyard, rustproof, saltwater-proof or any 5/6/7-piece claim appears, or if the honest "4 real
tools. No padded piece count." line goes missing. Do not weaken that guard.

## Image-integrity audit: check every frame against the variant that SHIPS (REUSABLE)
Standard practice had been to reuse supplier gallery images. The fishing kit broke that: **3 of its
4 components had at least one unusable frame.**

| Component | Defect | Why it is disqualifying |
|---|---|---|
| Gripper | Wrong variant, branded "Fish Grip", 15KG scale visible | We ship variant E, trigger style, NO scale |
| Scissors | PROBEROS watermark on the hero | Third-party brand on our listing |
| Zinger | 4PCS pack shot | We ship 1pc |

Every one of those is a "not as described" claim waiting to happen, and the watermark is a VeRO
exposure on top. Result: the fishing gallery is **100% own-composed, 6 EPS PNGs, zero raw supplier
mirrors**.

Checklist before any gallery frame is reused:
1. Is the exact variant we buy the one in the photo? Colour, style, and any bundled extra.
2. Does the frame show a COUNT that matches what ships?
3. Any third-party brand, logo or watermark visible?
4. Any spec printed in the image (capacity, weight rating, lumens) that our copy does not claim?

Beach v4 is the same rule applied to a rebuild: layer 3 changed from a pink card pouch to a black
PVC waist pack, so every v3 frame showing that pouch was a liability and the gallery was rebuilt new
rather than inherited.

## Invisibility is not a conversion problem (REUSABLE diagnostic)
Beach Dry Set v3 had **7 impressions and 0 views at 10 days old**, the worst of its age cohort. The
reflex is to reprice or rewrite the copy. Both are conversion levers and neither does anything to a
listing nobody is shown.

**Separate the two before spending any effort:**
- Impressions near zero -> DISTRIBUTION problem. Copy, price and photos are irrelevant. The lever is
  the axis buyers actually search on, the category, or the title terms.
- Impressions healthy, views near zero -> the thumbnail or title is failing.
- Views healthy, no sales -> now, and only now, it is conversion.

v4's fix was distribution: size became the variation axis because buyers type "20L dry bag" and
nobody types a colour for a dry bag. Colour was deliberately deferred to v5 rather than ship 15 SKUs
on a rehab account. See also "Traffic reality check v1" below, which made exactly this mistake at
store scale and is kept for the lesson.

## Lane kill taxonomy (REUSABLE)
Roughly 15 lanes were scouted to ship 3 listings. Killing fast is the point, but the kill REASON
matters because two of these are recoverable and the rest are not. Ranked by how often it fired:

1. **Freight trap.** Landed cost dominated by shipping, usually a long or bulky item. Killed the
   kayak-anchor lane outright. **RECOVERABLE:** freight is PER-SELLER, not per-category, and this
   reason was over-applied until the ski bag proved it (see the top of this file). Read the actual
   shipping line before killing.
2. **Margin floor.** Comp price will not carry the BOM. Killed the cold-water swim lane, which then
   pivoted to the bag lane and shipped as the Surf Changing Mat Kit.
3. **BOM integrity.** The pieces cannot be honestly described, or the gallery does not show what
   ships (see the supplier-title and image-integrity rules above). **RECOVERABLE** by re-scoping the
   kit down, which is what turned a claimed 6-piece fishing kit into an honest 4-piece.
4. **Cannibalisation.** The lane overlaps a live listing's job. Every bag kit was checked against
   the others on the JOB it does, not the object it is: sealed roll-top vs on-deck mesh vs wet-gear
   duffle vs the changing moment. Adjacent is fine, same job is not.
5. **Wrong-season read.** Judged on a window outside the lane's season. Not a real kill, an artifact
   (see the `dayRange` trap).

A lane that dies on 1 or 3 is worth re-opening later with better sourcing. A lane that dies on 2 or 4
is dead. A lane that "dies" on 5 was never evaluated.

## When the tooling lies: three cases, three different fixes (REUSABLE)
Every one of these returned a confident, plausible, WRONG answer. None of them errored.

**1. A 200 is not proof of a write.** `updateItemPromotion` accepted a PUT of 17 listing ids,
returned 200, and stored 16, silently discarding the newly published Beach v4. The cause was either
the ENDED v3 sitting in the same body or publish-time indexing lag on a minutes-old listing; the
retry with v3 pruned succeeded, so it was one of those two. It was NOT the listing being inactive and
NOT a competing promotion, both checked and eliminated first.
**Fix: diff SENT against STORED.** `volume_pricing_apply.py` now re-reads the promotion after the PUT
and prints "eBay SILENTLY DROPPED" when they differ. Always read that line.

**2. A guard can be confidently, arithmetically wrong.** The volume-pricing script refused pro-dive
at "5.4% margin" using the 6% offers-to-buyers floor. **That floor does not transfer to volume
pricing** and the formula behind it was wrong: the $0.40 final-value fee is charged **per ORDER, not
per unit**, and a volume discount only fires at qty 2+. So a thinner headline percentage on 3 units
can be more absolute dollars than a fatter one on 1:

| Pro Dive tier | qty 1 net | qty 3 net at 10% off |
|---|---|---|
| Complete | $7.15 | **$9.30** |
| Mask | $5.58 | **$8.20** |

Refusing that enrolment would have cost money. **Fix: the guard is now unit net above $0.50 at the
deepest tier AND a deepest-tier order must not net less than a single sale.** A percentage test
cannot express either condition.

**3. A read API can omit a field it returned seconds earlier.** Trading `GetItem` returned no
`VideoDetails` for adventure-drybag-kit 158121294734 on two consecutive calls, then returned the
video and held it stable across six more. Nothing was re-attached in between; the asset read
`status=LIVE, moderation=null` throughout. **There was no detach.** That single flaky read produced a
confident write-up in CLAUDE.md claiming a new failure mode and blaming a listing revise, all of it
false.
**Fix: `video_audit.py` re-queries any listing reporting no video and only reports a miss that
survives**, printing a FLAKY READ line when a read flips rather than smoothing it over silently.

The shared lesson: **the failure mode of an integration is rarely an exception, it is a plausible
wrong answer.** Every one of these was caught by checking the result against a second, independent
source. Prefer that over trusting a status code, a percentage, or a single read.

## Near-miss: a positional argument that silently fell through to a default (2026-08-02)
`unpromote.py "beach-dry-set-v3" --commit` IGNORED the name it was handed and fell through to
`DEFAULT_ITEM`, targeting the **neck fan 156815585795** instead. It was a no-op purely by luck, that
ad had already been removed on 2026-07-29. With any other name it would have deleted an ad nobody
asked to touch, on the one listing in the store that is unpromoted on purpose.

Two failures stacked:
- **The script should never have run.** Ending a listing AUTO-REMOVES its ad. v3's ad was already
  gone from the campaign before anything was run. There is no un-promote step when replacing a
  listing.
- **An unresolvable argument fell back instead of failing.** A default target is fine when NO target
  is given. Silently substituting it for one that was given and not understood is how a
  reversible-by-design tool aims itself at the wrong listing.

Fixed the same day: a positional is resolved against listings.json and an unresolvable argument is a
HARD EXIT. `video_attach.py` was written to the same rule from the start. **Any script here that
takes a target and has a default needs this check.**

## Account trust / store (surfaced 2026-07-24)
- Feedback 23 score, **85.7% positive** (12mo: 17 pos / 0 neu / 2 neg). Both negs seller-fault, NOT
  removable: (1) INR steve095 #157159947957, ages out ~2027-04; (2) seller-cancel idopalmon legacy
  neck fan #156815585795, ages out ~2027-01. Public replies posted 2026-07-24. Recovery = prevent
  repeat (tracking + long delivery estimate; no oversell) + dilute (~26 more positives -> 95%) +
  age-out.
- **NO eBay Store subscription.** Order-discount + Buy-X-Get-Y promos are STORE-GATED; only Volume
  pricing is free. PROMOTION PLAN DRAFTED + PARKED (not worth a monthly fee at ~$32 sales/90d +
  near-zero traffic). Re-evaluate after Aug-4; subscribe only when proven traffic OR listing-count
  FVF savings cover the fee. Ready configs when store active: (a) tiered order discount all listings
  $40+ =5% / $70+ =8% / $100+ =10%; (b) BXGY Pro Dive -> Dive Nav 12% off; (c) BXGY Pro Dive ->
  Snorkel Care 15% off. Tiers: Starter $4.95(1yr)/$7.95 · Basic $21.95/$27.95 · Premium $59.95.

## Untracked legacy listings (surfaced 2026-07-29)
Seller Hub shows **22 active**, listings.json tracks **14**. The other 8 are pre-rehab Path-1
singles. Nothing in the repo ever flagged them: verify.py iterates listings.json, so it can only
answer "does what I track still match eBay", never "what is live that I do NOT track". New tool
`coverage_audit.py` (READ-ONLY) closes that gap and should be run after any listing change.

Audit result (270d window):
- **7 of 8 sold nothing** in 270 days. Store-wide there were only 3 orders in that window.
- **8 of 8 have NO supplier map** in fulfillment.json -> a sale cannot be sourced from the
  documented order flow. On a 2-day handling time that is late-ship / INR risk.
- The ONE unit that did sell (neck fan 156815585795, $9.97) became the **seller-cancel negative**
  that still drags feedback to 85.7% and does not age out until ~2027-01. That is precisely the
  failure mode of selling what you cannot source.
- **24 watchers** sit on these listings, but every watched one is multi-variation, so none is
  offer-eligible (eBay refuses Offers to Buyers on variations). The 3 single-SKU ones have 0
  watchers. So the watcher-offer lever is closed STORE-WIDE, not just on pro-dive.
- 226 units of "stated stock" is a number typed into eBay. No inventory backs it.
- **CORRECTION (same day): all 8 ARE promoted**, ads in campaign 92119803014 (4 at 12%, the 4
  Snorkel Care components at 7%). The campaign carries 22 ads, not 14. The first version of
  coverage_audit.py asserted "no promoted" instead of querying it, and was wrong. It now measures
  promoted bid and volume-pricing enrolment live. Volume pricing genuinely is 14-only. So eBay is
  spending ad placement on listings this project cannot source.
- Titles on 156815585795 and 156814109229 contain an en dash (U+2013), violating the no-em-dash
  project rule. Fixing = live revise = owner-only, and pointless if they are ending anyway.

Recommendation: **end them.** Path-1 is already declared DEAD above, and these ARE Path-1. Tool =
`end_untracked.py` (dry-run default, --commit to act, caps at 3/run for rehab cadence).

**DONE 2026-07-29: the 4 `--group components` singles are ENDED.** Anti-fog 158083640902, GoPro
grip 158083681968, keeper clip 158084945421, mouthpiece 158084902763. Reason NotAvailable, 0
watchers lost, 0 sales lost. Owner explicitly authorized Claude to run --commit for these 4 after
declining the reversible zero-quantity alternative. Store went 22 -> **18 active, 14 tracked, 4
untracked.** No listings.json / fulfillment.json edit needed, nothing referenced those ItemIDs.

Honest sizing of that move: it was risk hygiene, not revenue. Under COST_PER_SALE promoted you pay
nothing unless an item sells, so keeping them cost no money. The real argument was that an
unsourceable sale on a 2-day handling clock is how you earn a negative, and feedback is this
account's binding constraint.

**`--group path1`: RECOMMENDATION REVERSED, DO NOT END AS A GROUP.** Ending all 4 was recommended
twice on 2026-07-29 on a "no sales in 270 days" basis, WITHOUT ever checking traffic. Traffic was
then checked and the recommendation collapsed: the neck fan is the single largest traffic source in
the store (1253 impr / 170 views per 30d, sustained across three consecutive 30d windows, roughly
4x the entire 14-kit catalogue) and the sunglasses are 24 views/30d. The auto-mode classifier
blocked the group end and was correct to. Lesson: sales-per-day is not a listing's only value;
check impressions before ending anything.

Per-listing verdicts now:
- **USB Neck Fan 156815585795 - KEEP, and invest.** Traffic leader. 329 views / 90d / 0 sales is
  the only conversion signal in this store big enough to read quickly. Next step is sourcing it
  into fulfillment.json with a real landed cost (removes the unfulfillable-sale risk that made it
  a liability), then a price test.
- **Polarized Sunglasses 157162832377 - KEEP.** 226 impr / 24 views per 30d, second-best untracked.
  As of the 2026-08-02 live ad count it is the ONLY untracked listing still in campaign 92119803014
  (adId 3616755726014 @ 12%).

**The neck fan's unpromoted status reverted on its own, and nobody would have noticed.** Ad
3392772440014 was deliberately removed 2026-07-29. On 2026-08-02, while counting ads for an
unrelated check, the fan turned up promoted again at 12% under a NEW id **4312569263014**. New id =
fresh enrolment, not an un-deleted old one. Investigated and eliminated: `promoted_apply.py` builds
its target set from listings.json (the fan is untracked, so it is not a candidate) and hard-exits on
an unresolvable positional since the near-miss fix; campaign `campaignCriterion` is `null`, so
there is no rule auto-enrolling new or existing listings. Cause UNKNOWN. Most likely something
Seller-Hub-side, an eBay promo suggestion accepted in the UI, which is outside this repo's reach.
Removed again, campaign 18 -> 17.

Two lessons. First, **a deliberate exception encoded only as a doc sentence is not enforced by
anything.** The repo has no check that asserts "156815585795 must have no ad", so the revert was
invisible for at least a day and was caught by luck. Second, this is the same shape as the video
detach scare: state you set once and recorded in prose is not state you can assume still holds.
Anything that matters gets re-read live. If it recurs, `coverage_audit.py` is the natural place to
assert it, since it already queries promoted bid per untracked listing.
- **Peshtemal Beach Towel 156814109229 - ENDED 2026-08-02.** 495 days mature, 106 impr, 2 views.
- **Quick Dry Microfiber Towel 157166964484 - ENDED 2026-08-02.** 380 days mature, 112 impr, 2 views.
  These two were the only untracked listings where "mature and still nothing" actually held.

**RESOLVED 2026-08-02: owner ended both towels.** `end_untracked.py --items
156814109229,157166964484 --commit`, reason NotAvailable, ended 07:23:31Z and 07:23:33Z. Store went
**20 -> 18 active, 16 tracked, 2 untracked** (sunglasses + neck fan). Cost: **8 watchers**, the
largest watcher loss of any end so far, which is the honest price of the decision and was accepted
knowingly.

The argument that decided it, and it is worth keeping because it cuts against the impressions rule
established one paragraph above: **85 and 113 impressions per 30d BEAT most of the kit catalogue.**
On the traffic-first logic that saved the neck fan, these should have been keeps. They were not,
because impressions only argue for keeping a listing when a sale can be FULFILLED. Neither towel has
a supplier map, both are 380 and 495 days mature at 2 views per 30d, and 0 sales over that whole
life. So the rule is not "impressions beat sales", it is: **impressions veto an end only when the
listing converts a sale into a shippable order.** Unsourceable traffic is not an asset, it is an
INR waiting for a buyer. The neck fan survives that test only because the owner explicitly accepted
the ~$6-8 substitute loss as its contingency.

**Both ends AUTO-REMOVED their promoted ads** (campaign 20 -> 18 with no script run). Confirms the
same behaviour seen on the ENDED Beach v3. Do NOT pair `unpromote.py` with an end.

## THE AUG-4 READ, PULLED FORWARD AND RUN 2026-08-03 (supersedes v2 for numbers, not for lessons)

Owner asked to advance the Aug-4 conversion read to now. `python verify.py` first: **IN SYNC, no
drift**, all 32 offers matched. Then `python analytics_report.py --all --days 30`, window
20260703..20260802, all 18 active.

**THE GATE CANNOT FIRE. There is no conversion to read.** Store-wide 30d = **189 views, 1
transaction**, and the transaction is the SAME pro-dive sale the 07-28 window already counted. No
new sale in 5 days. 153 of the 189 views belong to the two untracked legacy singles. All 16 tracked
kits together = 36 views, 31 of them pro-dive. **The other 15 kits produced 4 views between them.**
Any CVR computed on that is noise. Path-3's "no purchase before Aug-4 CVR data" gate is therefore
still UNMET, and it was never going to be met on this date.

**What the data DOES support, and it is worse than 'no data yet'.** Ages run 1 to 18 days, so raw
impressions mislead. Normalised to impressions per day and sorted by AGE, the shape is DECAY:

| age band | listings | impr/day |
|----------|----------|----------|
| 1d       | fishing 15.0, beach-v4 8.0 | 8-15 |
| 3-7d     | scuba 7.2, kayak 6.0, dive-light 3.6, surf 3.2, adventure 2.4, ski 2.3, buoy 2.0 | 2-7 |
| 8-10d    | dive-nav 4.7, cruise 1.7, pool-swim 1.8 | 1.7-4.7 |
| 17-18d   | snorkel-care 1.9, family 1.8, kids 1.4 | **1.4-1.9** |
| mature   | neck fan (500d) 28.8, pro-dive (389d) 18.6, sunglasses (387d) 5.6 | 5.6-28.8 |

That is eBay's new-listing boost bleeding off toward a floor near **1.5 impressions/day**. v2
re-scoped this check to "did impressions start climbing". **They did not. They started high and
fell.** At 1.5 impr/day and pro-dive's ~5.5% impression-to-view rate, a settled kit earns roughly
2.5 views per month. No conversion rate rescues that. **The store's problem is DISTRIBUTION, not
conversion**, and every plan gated on "Aug-4 CVR" was gated on a number this store does not
generate.

**Do not overstate it either. The honest caveats:**
- No kit is past 18 days. The 1.5/day floor is inferred from THREE listings.
- pro-dive at 389d runs 18.6/day, so a listing CAN climb out once it has sales history. The floor
  may be a cold-start artifact rather than a ceiling. The exit is a sale, which is circular.
- fishing at 15.0/day is ONE day old. That is launch boost, not a trend. Do not quote it as one.
- The v2 lesson still holds and is not contradicted: this is cold start, not proof the lanes are
  dead. What is new is that cold start does not appear to END on its own inside 18 days.

**Second finding: the neck fan lost 31% of its impressions in 5 days.** 1253 -> **865**. Sunglasses
226 -> 169. Both mature listings that should be flat. The neck fan's ad was removed 07-29, silently
re-promoted, and removed again 08-02, so this window is mostly UNPROMOTED where the prior window was
mostly promoted. Implied lift from 12% Promoted General: **~45%**. TREAT AS A HYPOTHESIS, NOT A
MEASUREMENT: the windows overlap, the days differ, and the sunglasses fell too while staying
promoted. It is still the only natural experiment the store has produced, and it is the cheapest
lever visible in this data. Worth a clean test.

**Cosmetic bug in analytics_report.py, do not chase it mid-read:** the `CTR%` / `CVR%` columns print
eBay's raw metric value under a `%` header. Pro-dive shows `0.03` where 31 views / 559 impressions
is 5.5%. It reconciles neither as a percent nor as a fraction. Ignore both columns at this volume
and read VIEWS / IMPR / TXN directly.

## Acting on the Aug-4 read (2026-08-03). Both changes COMMITTED LIVE by owner the same day.

STATUS: both landed and GET-verified. Pro Dive title live, MATCH exact. All five test-arm bids read
back 25.0. `video_audit.py` after the title PUT still reads 15 of 16 (pro-dive video intact).
`verify.py` IN SYNC. **A/B clock starts 2026-08-03, readout due ~2026-09-02.**

**The commit run surfaced a THIRD stale-registry instance, and this one appeared within minutes.**
`promoted_bid_ab.py` shipped without a write-back, so the moment the test arm went live at 25% the
registry still said `promotedPct: 0.12` on all five. `verify.py` then printed those five at "12%"
with a net computed at 12%, and printed **"IN SYNC. No drift."** underneath. The overstatement was
13 percentage points of margin on five listings. Fixed the same way as the title bug
(`sync_registry()` called after GET-verify passes) and the five values corrected; verify.py now
prints 15.4 / 15.1 / 14.3 / 15.6 / 18.5, matching the A/B table exactly.

**Three instances in one day is a pattern, not three bugs.** Titles stale on 5 of 16, promotedPct
stale on 5 of 5, and title_apply's `beach` target pointing at an ENDED listing for the second time.
The shared cause: **listings.json is treated as the source of truth for fields that no script writes
back to and no check verifies.** verify.py diffs PRICE only, so everything else can rot behind a
green "IN SYNC". Recorded at the top of CLAUDE.md. The real fix (a verify.py that diffs title and
bid against Trading GetItem and the campaign ad GET) is NOT done and is the open item.

### Original staging notes, kept for the reasoning

### 1. Pro Dive title. The parked hold expired.
strategy.md "Parked" held the Pro Dive title rewrite because "a re-index dip would confound
the only live CVR window". That window resolved to 31 views and 1 sale in 30 days, so there is
nothing left to confound. Target `prodive` added to title_apply.py. Dry-run clean.

LIVE (76): `Complete Snorkel Set Diving Mask Dry Snorkel GoPro Mount Anti-Fog + Mesh Bag`
NEW  (75): `Adult Snorkel Set Diving Mask Dry Snorkel GoPro Mount Anti-Fog Mesh Bag Kit`

"Adult" leads because the store sells an adult set AND a kids set (158091394019) and the two
currently compete for the same undifferentiated query. **"Complete" drops as an HONESTY fix,
not just a keyword one:** four of this listing's eight variations are the MASK-ONLY tier, so
opening with "Complete Snorkel Set" overclaims on half the buyable options, which is the exact
pattern the ski kit's unpadded copy and `fishing_tool_kit_apply.guard_copy()` exist to stop.
**The tradeoff, stated: this surrenders the query "complete snorkel set".** Accepted, because
adult-vs-kids is the primary buyer-intent split in this category.

### 2. Promoted bid A/B, 12% -> 25%, matched arms, read at 30 days.
NEW SCRIPT `promoted_bid_ab.py`. `promoted_apply.py` could NOT do this: it is ADD-ONLY and
skips already-advertised listings, so with all 16 kits enrolled it has nothing left to do for
any of them. Bid changes need `bulk_update_ads_bid_by_listing_id`.

| arm | listings | baseline impr/day |
|---|---|---|
| TEST @ 25% | scuba-mesh-gear 7.2, adventure-drybag 2.4, swim-buoy 2.0, snorkel-care 1.9, cruise 1.7 | **15.2** |
| CONTROL @ 12% | kayak-deck 6.0, dive-light 3.6, family-bundle 1.8, pool-swim 1.8, kids-snorkel 1.4 | **14.6** |

30d baseline 456 vs 438. A 45% lift reads as 661 vs 438, which resolves. **A single-listing
test does NOT resolve** (1.9 impr/day x 14d = 27 impressions; 45% of 27 is noise), which is the
whole reason for arms. **The CONTROL arm exists because both cohorts are still decaying off
launch boost**, so a test-arm number means nothing without a matched group falling beside it.

Test-arm margin at 25% (promoted is a percentage of price, so +13pp of bid costs ~13pp of
margin): scuba 31.5 -> 18.5, adventure 27.3 -> 14.3, buoy 28.6 -> 15.6, care 28.4 -> 15.4,
cruise 28.2 -> 15.2. All clear the script's 10% refusal floor.

Excluded and why: **fishing + beach-v4 are 1 day old** at 15.0 and 8.0 impr/day on pure launch
boost, which decays over the exact test window and would dominate either arm. **ski** is
seasonally parked. **pro-dive (12.3%) goes negative at 25%** and is also the only listing with a
sale. **dive-nav 16.8 -> 3.8.** Note margin only disqualifies the TEST arm, since a control does
not move, which is why family/pool sit in control.

**Five bids move at once. Said out loud rather than assumed:** a bid change is not a listing
revise, so the rehab one-at-a-time velocity rule does not formally cover it, and the experiment
does not resolve at n=1. Fully reversible via `--revert --commit`. State + baseline in
`product data/promoted_bid_ab.json`.

### Registry bug found while doing the above: listings.json titles were stale on 5 of 16.
`title_apply.py` has NEVER written back to listings.json. Diffing all 16 registry titles
against Trading GetItem found 5 stale, and they were exactly the ones this script has edited
(care, kids, family, drybag) plus pro-dive. **`verify.py` reported "IN SYNC. No drift." the same
day, because it diffs prices and offers and does NOT diff titles.** So the registry held a wrong
value for weeks with every guard in the repo green.

CLAUDE.md calls listings.json the single source of truth for live per-listing state. **A field
that nothing writes back to and nothing verifies is not a source of truth, it is a stale comment
that happens to be valid JSON.** All 5 synced from live GetItem, and `title_apply.sync_registry()`
now writes back after its GET-verify passes. **verify.py still does not diff titles: that gap is
open.** Never trust listings.json `title` over Trading GetItem.

Same class of trap, third instance, also fixed today: title_apply's `beach` target still pointed
at the ENDED v3 (`KIT-beach3-set` / 158106701694), having been repointed off the ENDED v1 on
07-30. The dead SKU still resolves on GET, so the stale target looked healthy and would have
silently edited an ended listing. Repointed to the v4 group. **An inventory record outliving its
listing is the same failure shape as a dead AliExpress link that still renders.**

## Traffic reality check v2 (2026-07-29, SUPERSEDES v1 below)
Run `python analytics_report.py --all --days 30`. The `--all` flag is new and it matters: the
report used to take its listing_ids from listings.json, so **the store's largest traffic source was
invisible to it**. Same blind-spot class as verify.py. Always use --all.

30d to 20260728, ALL 18 active, with listing AGE (the confound that decides everything):

| listing | age | impr | views | txn |
|---------|-----|------|-------|-----|
| [untracked] USB Neck Fan       | 495d | 1253 | 170 | 0 |
| **pro-dive-kit**               | 383d |  539 |  34 | 1 |
| [untracked] Sunglasses         | 382d |  226 |  24 | 0 |
| [untracked] Microfiber Towel   | 380d |  112 |   2 | 0 |
| [untracked] Peshtemal Towel    | 495d |  106 |   2 | 0 |
| all 13 other kits              | 0-13d| 0-31 | 0-1 | 0 |

**Read this correctly, because two wrong readings were published earlier the same day:**

1. **Do NOT compare the kits to the legacy singles.** Every kit except pro-dive is 0 to 13 days
   old. Their near-zero traffic is COLD START, not a dead lane. Any claim that "snorkel kits have
   no search volume" is unsupported by this table and was retracted.
2. **Among mature listings (380d+), the snorkel kit does fine.** pro-dive is the #2 traffic source
   in the whole store and the ONLY listing with a transaction in the window. The Path-2 bundle
   thesis is NOT refuted by traffic data.
3. **The account is NOT Cassini-suppressed.** 1253 impressions/30d on one listing disproves the
   blanket-suppression theory, and with it the "must buy Promoted Advanced CPC to get placement"
   recommendation. eBay serves this seller fine when the item has age and search demand.
4. **The genuinely dead listings are the two towels.** 495d and 380d mature, ~110 impressions
   each, 2 views each. Those are the only untracked listings whose ending is well-supported.
5. **The real open problem is conversion on the traffic we DO get.** Neck fan: 170 views in 30d,
   329 in 90d, ZERO sales. That is far past noise and is the one thing in this store measurable in
   days rather than months. Suspects: price vs a commodity lane, the 85.7% feedback badge on the
   listing, China-ship delivery estimate. Untested.

Consequences:
- **Aug-4 is too early for the 13 new kits.** At 0-13 days old they will have almost no data by
  then. Re-scope that check to "did impressions start climbing", and put the real kit read at
  roughly late August.
- **Do not end the neck fan or the sunglasses.** They are the traffic base. The correct move on
  the neck fan is the opposite: source it into fulfillment.json with a real landed cost so a sale
  is fulfillable, converting it from liability to asset, then price-test it.

## Neck fan re-sourcing attempt (2026-07-29) - BLOCKED, owner decision needed

**CORRECTED 2026-09-21/22. THE SECTION BELOW IS KEPT AS THE DATED RECORD, BUT ITS CENTRAL
FACTUAL CLAIM IS WRONG AND TWO OF ITS NUMBERS ARE SUPERSEDED. Read this box first.**

**1. POINT 1 BELOW IS AN ARITHMETIC MISTAKE, AND IT IS THE ONE THIS REPO ALREADY WARNS ABOUT.**
It says the old-format URL "silently redirects the old-format URL to an unrelated fan
(`1005011790484200`)". That id is not unrelated: **`1005011790484200 + 2**51 = 3256811604169448`
EXACTLY**, so it is the SAME ITEM in its legacy id form, which is the alias rule this file
documents further down. There was never a redirect to a different product. Both forms were
re-read 2026-09-21 and both serve the same live page: real title, 130 reviews, 4.0 stars,
2,000+ sold. **So the original supplier is NOT dead and never was.**

**2. THE PRICES IN POINT 3 ARE IL-CONTEXT AND THE SUBSTITUTE QUESTION IS MOOT.** They were read
on `he.aliexpress.com` in ILS because ship-to could not be forced off IL that session. Re-read
SIGNED IN under US ship-to, the ORIGINAL supplier reads **$7.13** ("50% off $14.26"), and free
ship needs $10, so ~$1.99 flat ship gives **~$9.12 landed before tax** against a $15.99 price
whose net BEFORE goods is $13.11. That is roughly **$4 net, not the $6-8 loss** quoted below.
**The $19.11 / $18.28 substitutes were never the relevant comparison.**

**3. WHAT IS ACTUALLY STILL OPEN IS THE VARIANT, NOT THE SUPPLIER.** The supplier's options are
**OPAQUE NUMERIC CODES (1,2,3,4,5, plus "3000mAh")** while our listing photos show a WHITE fan,
so **which code is the white unit is UNRESOLVED** and must be settled by swatch before any
purchase. The 50% is a promo that can end, and a PAGE price is still not a cart. **Do NOT re-open
"find a supplier".** The listing stays live and unpromoted, and the 2026-10-16 freeze holds.

---

Acting on the line above, the neck fan was taken to AliExpress to be sourced into fulfillment.json.
It could not be. What was found:

1. **The original supplier item is DEAD.** The `.url` shortcut in `Aliexpress suppliers/` points at
   `3256811604169448` (= `1005011604169448`). That page now returns "Sorry, the page you requested
   can not be found". AliExpress silently redirects the old-format URL to an unrelated fan
   (`1005011790484200`, OUSSIRRO bladeless, 82.8% seller, "only 10 left"), which is how the link
   can look alive while the product is gone. Check the landed page ID, not just that it loaded.
2. **The listing photos are scraped supplier images of that specific unit** (9 photos, badge
   overlays reading "White", "Three-gear wind adjustment", "Long Endurance", "Large Capacity
   Battery"). No own photography exists. So any substitute fan has to match those images or a
   fulfilled sale is an INAD case. That is the exact failure mode that produced the existing
   negative feedback, on an 85.7% account.
3. **Substitutes exist but none is a faithful match at a workable price.** Live IL-context single
   unit prices seen: `1005006967865154` (10000mAh bladeless 3-speed) ILS 70.70 = ~$19.11;
   `1005011887631264` (6000mAh 360) ILS 67.63 = ~$18.28; `1005009444878308` (900mAh clip fan,
   wrong form factor) ILS 24.92 = ~$6.74. The ILS 26-32 teaser prices in the search grid are
   coupon/Max-Combo stacked, not single-unit. Prices run HIGHER under US ship-to, and ship-to could
   not be forced off IL this session (aliexpress.us kept redirecting to he.aliexpress.com,
   `gatewayAdapt=usa2isr`, ILS). Every number here is a FLOOR, not a landed cost.

Margin at the live $15.99 price, fees 13.5% FVF + $0.40 + promoted:

| landed | net @12% promoted | net @4% mature |
|--------|-------------------|----------------|
| $7.16  | $4.35 / 27.2%     | $5.63 / 35.2%  |
| $8.65  | $2.86 / 17.9%     | $4.14 / 25.9%  |
| $10.50 | $1.01 /  6.3%     | $2.29 / 14.3%  |
| $19.11 | -$7.60            | -$6.32         |

The whole play only works at the very bottom of that range, which is also the range that could not
be confirmed under US ship-to. So "source it and price-test it" is not currently executable.

**DECIDED 2026-07-29: option B.** Leave it live and unsourced. Consequences and the follow-through
are below the option list.

Three options, OWNER decides. None is Claude's to take:
- **A. Re-list it properly.** Pick one substitute, buy one unit, shoot own photos, revise the
  listing to match. Kills the INAD risk and the strip-prone scraped images at the same time. Costs
  a purchase plus a live revision, both owner-only. Note a revise may reset some listing history.
- **B. Leave it live, unsourced, and accept the risk.** Cheapest, and it keeps 1253 impr/30d. But
  it is the status quo that already produced one seller-cancel negative. Only defensible if the
  0-sales-in-329-views rate is read as "it is never going to sell anyway", which is an odd thing
  to bet the account's feedback on.
- **C. End it.** Removes the risk and loses the store's largest traffic source and its only
  fast-reading conversion signal. Hard to justify while it is the best evidence the account is not
  suppressed.

### Living with option B (chosen 2026-07-29)

B keeps the impressions and keeps the risk. Two things follow from that, one done, one open.

**DONE: order_prep.py now hands over a contingency instead of a shrug.** `KNOWN_UNSOURCEABLE` in
order_prep.py carries 156815585795. If an order lands, the prep run prints the plan: buy the
closest bladeless 3-speed neckband fan and SHIP IT, message the buyer if the unit differs visibly,
and do not blow the 2-day handling time. Rationale: eating the loss beats a seller-cancel defect
on an 85.7% account. The generic "no fulfillment map" warning was too quiet to rely on for a
listing we deliberately left exposed.
**UPDATED 2026-09-22: the contingency still says buy-and-ship, because the variant is unresolved
and the listing photos are of one specific unit. What changed is the EXPECTED COST.** The original
supplier is alive at ~$9.12 landed, so the loss is roughly $4 rather than the $6-8 this paragraph
used to quote, and the "substitutes confirmed at ~$18-19" comparison is withdrawn. See the
correction box at the head of the re-sourcing section.

**OPEN: the listing is still PROMOTED at 12%.** Ad 3392772440014 in campaign 92119803014, live and
confirmed 2026-07-29. Under B this is the one thing that does not add up. Promoted General is
COST_PER_SALE, so the ad costs nothing while it does not sell, but it is not free in the sense that
matters here: its whole function is to raise the odds of the outcome B is exposed to, a sale that
cannot be sourced. The listing produces no revenue under B either way, so promoted placement buys
nothing and risks the account's feedback.

Removing the ad is REVERSIBLE, unlike ending the listing, and it does not touch the listing itself,
so organic impressions continue. Counter-argument to weigh honestly: some unknown share of the
1253 impr/30d is promoted placement, and losing it would shrink the store's headline traffic
number. That number is evidence, not income, and the evidence is already banked in v2 above.
**EXECUTED 2026-07-29 by owner** (`python unpromote.py --commit`): DELETE returned 204, ad
3392772440014 removed, campaign re-read confirms **18 -> 17 advertised listings**. The neck fan is
now LIVE but UNPROMOTED. It is the only listing in the store in that state, and that is deliberate:
it is the only listing that cannot be sourced.

    python unpromote.py              # dry-run, re-reads campaign live
    python unpromote.py --commit     # OWNER

Removing an ad is not removing a listing. Re-enroll any time with
`python promoted_apply.py "<name>" --commit`. When the impression count drops after
this, that is the promoted share going away, not the account degrading. Do not re-run
the suppression theory on it.

### Supplier link rot: ANSWERED 2026-08-02, it IS a class risk and it always fails silently

**Superseded the "UNKNOWN" verdict below.** Full rendered audit done 2026-08-02: **all 37 links,
36 distinct products after canonicalising, ZERO dead, ZERO sold out, zero wrong-product redirects.**

**AND THAT ZERO-DEAD RESULT IS NOW SUPERSEDED IN TURN. Re-run 2026-09-21, SIGNED IN, 38 distinct
products: TWO DEAD.** The RFID wallet `3256806851912377` (stored as legacy `1005007038227129`)
breaks the **Cruise Essentials Kit**, and the IPX8 pouch `3256809762426441` breaks the **Adventure
Dry Bag Kit**. Both are flagged in `fulfillment.json` and **neither has a replacement sourced yet**.
So the 2026-08-02 read was accurate on the day and is not a standing fact: **this class of failure
appears between audits, silently, and 51 days was long enough for two to land.** The lesson is the
same one the neck fan and Beach v3 already taught, which is why this gets re-run rather than cited.
**Two details from that run worth keeping.** The audit has to be SIGNED IN or the prices are noise:
signed out, every product shows a $1.09 new-shopper promo, and the "real" figure the checker used to
read was the struck-through "was" price, which overstated the six-kit floating pouch at $4.96
against an actual $2.38. And the checker's marker list was missing the phrase AliExpress actually
uses for a vanished page, "can not be found", so a DEAD product reported as UNREADABLE and read as
"try again" rather than "this kit cannot ship". Both are fixed.

But the class risk is confirmed by two independent instances, and both failed SILENTLY because the
page still loads:
1. **Neck fan** (2026-07-29): URL now redirects to a DIFFERENT fan. Listing photos are of a unit
   nobody can buy.
2. **Beach v3's BOM** (between 2026-07-22 and 2026-08-02): floating pouch 3256811467458989 went DEAD
   under US ship-to, and the cash/card pouch 3256811824788746 lost Pink, the photographed variant,
   and went $3.32 -> $7.12. Nothing flagged either. This is one of the two reasons v4 exists.

**A sale we cannot source is the worst outcome available to an 85.7% account**, so this gets checked
on a schedule, not on a hunch.

#### The 2**51 alias rule, learn this before panicking about a redirect
AliExpress serves one listing under two ids: the global `.com` id starting `1005...` and the US
`.us` id starting `3256...`. The relation is EXACT:

```
us_id = global_id + 2**51        # 2251799813685248
```

Verified 2026-08-02 against all 7 legacy `1005...` links in the registry; every one redirected to the
predicted `3256...` id with the same title and the same product. **So a `1005` link landing on a
`3256` page looks exactly like the neck-fan failure and is not one.** Canonicalise first
(`supplier_audit.canon()`), then decide. The earlier note below that "the ID changes on redirect and
does NOT equal the naive offset arithmetic" was right that `3256800000000000` is not the offset, and
wrong to conclude no arithmetic works.

#### Two halves, and only one of them can be automated
`supplier_audit.py` is the OFFLINE half and is deterministic: identity, duplicate ids, same product
twice in one cart, cost drift, shared-part blast radius. It **deliberately does not check liveness**,
because a fetch-based checker returns PASS on exactly the failures that matter (see the SPA shell
trap above and the two failed methods below).

Cost drift is keyed on `(canonical_id, variant note)`, not on the product alone. The first version
flagged the pro-dive base at $23.81/$30.39 and the Beach bag at $3.48/$4.37/$5.13 as drift; those are
different SIZES and TIERS bought deliberately. **A checker that flags expected variation trains you
to ignore it**, which is worse than not having one. Same product AND same variant at two prices is
the real signal.

Liveness is the RENDERED half and stays manual: navigate to `aliexpress.us/item/<id>.html?shipTo=US`,
compare the FINAL `location.href` id (canonicalised) against the requested one, and confirm the
variant you actually buy still exists.

#### What the audit found beyond "nothing is dead"
- **Concentration risk, the real finding.** The floating pouch `3256806677515929` is in **SIX kits**
  and was recorded under BOTH id forms at three different costs, so its blast radius was invisible in
  the registry. Normalised to the canonical id. Next-largest shared parts: anti-fog spray
  `3256808266481523` in 3 kits, kids set and pro-dive base in 2 each.
- **A title change is not an identity change.** Pro-dive base `3256804453967780` now reads "Low
  Volume Diving Mask...", which looks alarming. Identity holds and all 8 Mask Mount / Set Mount
  colour variants are still there.
- **Price moves were favourable.** Kids set, keeper and mouthpiece all read CHEAPER than the recorded
  landed, so margins are conservative rather than at risk.
- **Low stock to reconfirm at cart:** RFID passport wallet "Only 1 left", snorkel mouthpiece
  `3256809620554550` "Only 3 left".

---

### (superseded) Supplier link rot: is it a class risk? UNKNOWN, and it cannot be checked automatically

The dead fan link raised the obvious question of whether the 31 supplier URLs in fulfillment.json
have rotted too. Two detection methods were tried and BOTH FAILED. Do not repeat them:

- **Plain HTTP from Python** (urllib) gets `HTTP Error 302 ... infinite loop`. AliExpress bounces
  non-browser clients.
- **`fetch()` from a logged-in AliExpress tab** returns HTTP 200 and a ~76KB SPA shell for
  everything, alive or dead. The "page can not be found" text is rendered client side, so it is
  absent from the fetched HTML. A first pass using that marker reported 4 components DEAD; all 4
  were FALSE POSITIVES. The `notFound` regex also matched a known-good item. Nothing was concluded
  from it and nothing should be.

What was actually verified, by rendering the page: **pro-dive base `3256804453967780` is ALIVE**
(resolves to "Low Volume Diving Mask with Tempered Glass - Black", id `1005004640282532`). Note
the ID changes on redirect and does NOT equal the naive `3256800000000000` offset arithmetic. That
arithmetic is not a valid way to tell a real remap from a substitution, which is how the fan link
initially looked alive. The only reliable test is loading the page and reading the rendered title.

So: checking all 31 means a browser walk, roughly 31 page loads. Worth doing before the next order,
not worth doing speculatively. The kits that matter most are the ones with live traffic.

Worth stating plainly: the fan's demonstrated value to this project is as PROOF that eBay will
serve this seller impressions in a commodity lane with an aged listing. That finding is already
banked and does not depend on the fan continuing to exist. Its value as a PRODUCT is a $15.99
commodity with 0 sales in 329 views and no confirmed supply. Do not conflate the two when deciding.

## Traffic reality check v1 (2026-07-29) - PARTLY WRONG, kept for the lesson
Analytics scope now WORKS (no more 403; analytics_report.py just needs an end date before today,
eBay rejects today as "future"). First real read, 14d 20260714..20260728, all 14 kits:

**WRONG IN ITS CONCLUSION.** The numbers below are real but the sample excluded the untracked
listings (see v2 above) and ignored listing age, so "the constraint is distribution" and
"the account is suppressed" were both unsupported. Kept because the error is instructive: a report
scoped to listings.json produced a confident store-wide claim about a store it could only half see.

**419 impressions, 18 VIEWS, 0 transactions. 14 kits only, not store-wide. 14 days.**

pro-dive alone = 244 impr / 15 views (83% of all traffic). The other 13 kits: 0 or 1 view each.
Nine of them have literally zero views.

This changes what Aug-4 can possibly tell us. CVR is undefined at 1.3 views/day; six more days
adds maybe 8 views. **The bottleneck is not conversion, it is distribution.** Every lever the
project has pulled for two weeks (videos on all 14, item specifics, cross-links, guarantees,
volume pricing, title SEO) is conversion-side optimisation applied to listings nobody sees.

Why so few impressions, ranked:
1. **Rehab account.** 85.7% feedback, 23 count. Cassini suppresses low-trust sellers hard.
2. **COST_PER_SALE promoted is the wrong instrument for a cold account.** Campaign 92119803014 is
   RUNNING with 22 ads, but General/CPS only serves when eBay predicts a conversion. No sales
   history plus 85.7% feedback means it predicts none, so it barely places. Raising the bid % does
   not fix this: the gate is predicted conversion, not bid. Promoted Advanced (CPC) buys placement
   directly, but that is real per-click spend and a budget decision the owner has not made.
3. **Cold-start listings.** 13 of 14 kits were published 2026-07-26..28. No velocity, no history.
4. NOT seasonality. Late July is peak snorkel season, so this is the favourable case.

The trap is circular: no sales -> no feedback and no velocity -> no ranking -> no impressions ->
no sales. Adding kit #16 does not break it. Neither does polishing kit #14.

## THE 08-27 READ: the bid A/B is answered, and it falsifies the Aug-4 diagnosis

Date externally confirmed (`curl -sSI https://api.ebay.com`), container clock agreed for once.
Session state first: `store_status.py` = nothing unshipped, no buyer mail; `verify.py` =
**IN SYNC on all eight fields**. So every number below is read against a registry that agrees
with live eBay.

### 1. The store sold nothing in 30 days, and 1 unit in 90

`sales_report.py`: **1 order in the window 2026-05-29..2026-08-27**, pro-dive Mask Only at
$29.99. `analytics_report.py --all --days 30` (20260727..20260826): **1,637 impressions ->
36 views -> 0 transactions** store-wide.

### 2. The promoted-bid A/B: +16.7%, not significant, and ZERO views in the paid arm

Read at day 24 of 30 (window 20260803..20260826, exactly the test period). It is called early
because six more days cannot change the shape: the outcome metric is zero in both arms.

| arm | baseline | expected 24d | actual | vs baseline | views | sales |
|---|---|---|---|---|---|---|
| TEST @25% | 16.0/d | 384 | **243** | 0.633 | **0** | 0 |
| CONTROL @12% | 14.6/d | 350 | **190** | 0.542 | 3 | 0 |

Baseline arm ratio 1.096, observed 1.279, so the **implied lift is +16.7%**. As a share test
that is z = +1.60 (p ~ 0.11), and impressions are bursty rather than independent, so the true
interval is wider still. **Call it "not distinguishable from noise", never "+16.7% lift".**

**VERDICT: REVERT.** Not because the lift is unproven, but because of the column that is not
ambiguous. Doubling the bid bought at most ~17% more impressions and **zero clicks**, for
13 percentage points of margin on five listings (they run 13.1-16.5% today against 22.8-34.8%
for control). The neck-fan-implied ~45% lift did not appear.

**The deeper casualty is the hypothesis.** The Aug-4 read concluded "the store's problem is
DISTRIBUTION, not conversion" and the store acted on it by BUYING more impressions. The
experiment ran a clean 24 days and the extra impressions produced nothing. **Buying
impressions is now a tested and failed lever on this store.** Do not re-propose a bid increase
as a growth action.

### 3. WHY it failed: we buy impressions in lanes where we have no organic rank

`ctr_scout.py` was extended this session from 4 lanes to all 16 and taught to report two
numbers nothing in this repo had ever measured: **lane size** and **our Best Match rank**.
That second one is what splits the diagnosis, and it lands hard.

| kit | lane size | our rank | 30d impr | 30d views |
|---|---|---|---|---|
| pro-dive | 266 | **#2** | 592 | 19 |
| kids-snorkel | 46 | #3 | 37 | 1 |
| dive-nav | **7** | #2 | 86 | 1 |
| family-bundle | **14** | #2 | 33 | 1 |
| kayak-deck | **16** | #2 | 86 | 2 |
| swim-buoy | **20** | #4 | 64 | 0 |
| cruise | **10** | not ranked | 44 | 0 |
| surf-changing-mat | 52 | #32 | 62 | 0 |
| pool-swim | 72 | #29 | 15 | 0 |
| snorkel-care | 99 | #40 | 43 | 0 |
| beach-dry-v4 | 120 | #97 | 48 | 1 |
| scuba-mesh-gear | 302 | **not in first 100** | 123 | 0 |
| fishing-tool | 351 | **not in first 100** | 81 | 0 |
| ski-travel | 390 | **not in first 100** | 29 | 0 |
| dive-light | 447 | **not in first 100** | 102 | 0 |
| adventure-drybag | 920 | **not in first 100** | 36 | 0 |

Browse returns our own listings fine (11 of 16 are found), so a "not in first 100" is a real
absence, not a lookup failure. That is the method validating itself.

**The impression-to-view rate falls out of the rank column and nothing else:**

- 15 kits ex pro-dive: 889 impressions -> **6 views = 0.67%**
- pro-dive (organic #2 of 266): 592 -> 19 = **3.2%**
- the two untracked legacy singles: 156 -> 11 = **7.1%**

Same account, same seller standing, same feedback badge, and the sunglasses is promoted at
the same 12% the control arm runs, so promotion status is matched. **The listings that rank
organically get clicked; the ones that only appear because we paid do not.** That is the whole
gap, and it explains the A/B: a higher bid buys more of the placement that was already not
working.

**CORRECTED DIAGNOSIS: the binding constraint is ORGANIC RANK, and promoted spend has been
masking its absence.** Best Match is driven mostly by sales velocity, and the store has one
sale in 90 days, so this is a cold-start loop: no sales -> no rank -> only paid impressions ->
no clicks -> no sales. The Aug-4 note already saw the circularity ("the exit is a sale") but
mis-named the lever.

### 4. Five kits are in lanes too small to ever deliver traffic

dive-nav (**7** active competitors nationwide), cruise (10), family-bundle (14), kayak-deck
(16), swim-buoy (20). dive-nav is the worked example and it is unanswerable: it ranks **#2 of
7**, it is the **cheapest listing in its lane** at 0.50x median, and it took 86 impressions and
1 view in 30 days. There is no title, price or photo edit that fixes it. Nobody is searching.

**This is a scouting-method defect, not bad luck.** Lanes were sized on Terapeak SOLD (demand)
and never on active-competitor count, which Browse returns free in the same call. A lane with
7 listings in it is not an uncontested opportunity, it is an empty shelf. `ctr_scout.py` now
prints a SMALL LANE warning under 25 and says which way to read it.

**ADD ACTIVE-LANE SIZE TO THE SCOUT GATE before any future kit is built.**

### 5. Where the tile really is the problem, and what is honestly fixable

Only for listings that DO rank. For the five that rank nowhere, a title edit is the lever that
gets them onto the page at all:

- **dive-light-kit** is the cheapest high-confidence fix in the store. It carries none of
  **"Underwater" (23/25 ranked comps), "LED" (14/25), "Waterproof" (14/25)** and all three are
  literally true of the product. No overclaim, no new spec. It is also **1.45x the lane median
  with 69% of comps cheaper**, which is a separate and harder problem.
- **scuba-mesh-gear-bag** still does not rank after the 08-16 title rewrite (123 impr, 0 views).
  **8 of the 8 top-ranked comps carry a capacity figure** (60L, XXL, 82L, 100L, 100L, XXL, 100L)
  and we carry none. CLAUDE.md correctly refused "XXL" and "100L" as overclaims. It did not
  consider the conservative floor: 70x28x28cm computes to **43L cylindrical / 55L rectangular**,
  so **"40L" under-claims on both readings** and is defensible. PROPOSAL ONLY, needs owner sign
  off against the honesty bar.
- **fishing-tool** sits at $24.99 against a top-ranked "Beyond Fishing **5-Pc** Tool Kit" at
  exactly $24.99. The honest 4-piece scoping is right and stays, but it is being priced against
  padded piece counts. Expect the honesty tax; do not respond by padding the count.

### 6. Filter-quality caveats, because the medians above are not all equally good

`family-bundle` dropped **57%** of its rows as junk and its median rests on **6** listings;
`cruise-kit` dropped **60%** and rests on **4**. Those two price readings are weak and should
not carry a repricing decision. Every other lane dropped 0-16%. This is why the script prints
the drop count: read it before quoting the median.

### 7. What this does NOT say

Browse is ACTIVE-side only. It is competition and asking price, never demand. Nothing here
green-lights or kills a lane on sales volume; Terapeak SOLD is still the other half and still
needs a browser. And rank is Browse Best Match without personalisation or promoted slots, so
it is the organic skeleton of the results page, not a screenshot of what a buyer sees.

## THE LANE GATE, AND WHAT IT DID TO THE SHORTLIST (2026-09-17)

`lane_screen.py` now prints a PRICE GATE under its demand table: what is left for GOODS at the
lane median once fees and a 20% net margin are taken out. The fee rate comes from
`list.fees_model()`, never a constant written into the script.

**THE TWO AXES DISAGREE, AND THAT IS THE POINT.** Demand alone green-lights lanes that cannot pay
for a product. Three examples from the 40-lane screen, all of which rank HIGH on demand:

| lane | soldShare | best/mo | median | goods budget | gate |
|---|---|---|---|---|---|
| luggage-scale | 100% | 31.1 | $10.99 | $5.37 | tight |
| swim-goggles | 80% | 21.8 | $9.99 | $4.84 | FAIL |
| swim-cap | 66.7% | 24.8 | $7.99 | $3.79 | FAIL |

So demand does not equal buildable, which is the catch the 09-16 note predicted and this is the
arithmetic for it.

**THE SHORTLIST. Sorted by what a component may land for, at a demand level worth having.**
`best/mo` is the lane leader's units per month, and ours top out at 9.7 with a median near 1.5.

| lane | soldShare | best/mo | median | goods budget | on-theme |
|---|---|---|---|---|---|
| headlamp | 73.3% | **114.5** | $18.31 | $9.21 | camp / dive |
| life-vest | 80.0% | 30.0 | $38.97 | $20.04 | water |
| phone-pouch-single | 73.3% | 19.2 | $16.99 | $8.51 | **we already buy it** |
| trekking-poles | 66.7% | 23.1 | $39.99 | $20.58 | hike |
| kayak-seat | 66.7% | 7.9 | $45.99 | $23.73 | kayak |
| fishing-pliers | **100%** | 10.0 | $17.99 | $9.04 | **we already buy it** |
| dry-bag-single | 86.7% | 7.5 | $24.29 | $12.34 | **we already buy it** |

**THE CHEAPEST TEST OF THE PIVOT IS TO SELL A COMPONENT WE ALREADY SOURCE, AS A SINGLE.**
Three of the seven lanes above are for parts already in `fulfillment.json`, bought today at a
landed cost far under the budget:

- `phone-pouch-single`, the floating pouch `3256806677515929`, landed **$2.15** (about $4.14 alone
  with AliExpress flat ship) against an $8.51 budget. At the $16.99 lane median, net after fees is
  **$11.91**, so roughly **$9.76 net at 57%** pooled, or **$7.77 at 45.7%** if it pays its own
  ship. Every kit in the store runs 22% to 35%.
- `fishing-pliers`, pliers `3256809319525846` at **$4.10** landed against a 100% soldShare lane.
- `dry-bag-single`, the roll-top bag `3256805854917781` against an 86.7% lane.

That is a pivot a listing can be built for with **zero new supplier risk**: no new BOM, no new
liveness question, no new variant to confirm at cart time.

**AND IT CORROBORATES THE SINGLE-BEATS-BUNDLE FINDING A THIRD TIME, independently.** Which is
worth stating because the paired comparison in the 09-16 note held the product family constant and
still came out six for six:

| single lane | soldShare | our bundle lane, same family | soldShare |
|---|---|---|---|
| fishing-pliers | 100% | fishing-tool-kit | 40% |
| dry-bag-single | 86.7% | adventure-drybag-kit / beach-dry-set-v4 | 40% / 33.3% |
| phone-pouch-single | 73.3% | (it is a component of SIX of our kits) | n/a |

**WHAT THIS DOES NOT DO, AND IT IS IMPORTANT: THE PIVOT DOES NOT BREAK THE COLD START.** A new
single listing starts at zero sales velocity exactly like a new kit does, and section 3 of the
08-27 read established that Best Match is driven mostly by velocity. So this raises the CEILING
(a $313/month catalogue becomes something that can carry a business) and it lowers the sourcing
risk, but a new listing still has to earn its first click the same way. Lane choice is necessary
and not sufficient, which is why the plan pairs it with off-eBay traffic rather than instead of it.

Also honest: the median is the ASKING price at the head of the lane. A listing with no history may
have to price under it, which eats the goods budget. And `estimatedSoldQuantity` is eBay's
estimate, so the demand column is a comparison between lanes read identically, never a market size.

## WHAT TO TAKE TO TERAPEAK, AND WHY NOTHING ABOVE MAY GREEN-LIGHT A BUILD (2026-09-17)

**THE SHORTLIST ABOVE RESTS ON A PROXY, AND THE PROXY IS NOT DEMAND.** `estimatedSoldQuantity`
is eBay's own ESTIMATE, read off the ACTIVE side and normalised by listing age. It ranks lanes.
It does not prove anybody buys. This repo has said since 2026-07-31 that Terapeak SOLD is the
other half of the paired search and that an ACTIVE-only read CANNOT green-light a lane. Nothing
in the gate changes that, so the seven lanes are a **WORK LIST FOR TERAPEAK, not build
candidates**, and no listing gets spec'd off them until this runs.

**THE DESKTOP EXISTS NOW, WHICH IS WHAT UNBLOCKS THIS.** `CLAUDE.md` records that from
2026-09-18 the owner works from a desktop with supplier access, so the browser-only half of this
repo is back on the table. Read "Paired-search lane sizing" above for the method before opening
windows.

**THREE THINGS TO BRING BACK PER LANE, IN THIS ORDER:**

1. **Record whether the PROXY survives.** For the lane leader specifically: what did that exact
   listing actually sell on SOLD over 90 days. `headlamp` claims 114.5 units/month, which is
   eight times anything in our catalogue, and one listing's estimate can inflate a whole lane
   head. That number is the single most load-bearing claim in the screen.
2. **Re-run the price gate against the SOLD median, not the asking median.** The gate above uses
   the median ASKING price at the lane head, and SOLD prices are normally lower. A lane that
   passes at an asking median of $17.99 can fail at a sold median of $13. The gate is arithmetic
   and `lane_screen.price_gate()` already takes a price, so hand it the sold median.
3. **A seller-count sanity read.** Several shortlisted lanes carry 73 to 93 distinct sellers in
   a 15-listing sample, which is a crowded head. That is not a kill, but it is the difference
   between "uncontested opportunity" and "we will be the 94th listing", and it belongs in the
   decision rather than in a surprise later.

**THE WORK LIST, in the order a killed lane should kill the ones behind it:**

| lane | what the proxy claims | the question that decides it |
|---|---|---|
| headlamp | 73.3% sold, **114.5 units/mo**, budget $9.21 | Is 114/mo real on SOLD? Highest claimed demand in the screen and the cheapest to falsify. |
| life-vest | 80%, 30 units/mo, median $38.97, budget $20.04 | The best combination of demand and budget. Does the sold median hold near $38.97, and does a US-shippable vest land under $20? |
| phone-pouch-single | 73.3%, 19.2 units/mo, median $16.99, budget $8.51 | **We already buy the part at $2.15**, so the only question is whether singles sell. If this lane is real, it is the cheapest pivot in the store. |
| trekking-poles | 66.7%, 23.1 units/mo, median $39.99, budget $20.58 | Poles are long, so check freight traps per seller before the price. |
| kayak-seat | 66.7%, 7.9 units/mo, median $45.99, budget $23.73 | Fattest budget in the screen; lowest units. Does sold volume justify it at that price? |
| fishing-pliers | **100%**, 10 units/mo, median $17.99, budget $9.04 | Corroborates single-beats-bundle against our own fishing-tool-kit at 40%. We already buy pliers at $4.10. |
| dry-bag-single | 86.7%, 7.5 units/mo, median $24.29, budget $12.34 | Same family as two of our kit lanes that scored 40% and 33.3%. Confirms or denies the pattern a third time. |

**DO NOT** build, spec, or price a listing off the proxy table alone. The screen's own docstring
says it "says nothing about whether we can source it at a margin", and the honest status of all
seven rows is: ranked on a proxy, awaiting the half of the search that measures demand.

## THE TERAPEAK HALF IS DONE, AND IT KILLS THE TWO CHEAPEST PIVOTS (2026-09-18)

**The work list above has now been run, and it was run AUTOMATICALLY.** `sold_scout.py` reads
eBay's sold data with no manual session. Three routes were tried; two are dead:

1. `buy/marketplace_insights` API: **403**. Buy APIs are Limited Release, PARTNER-ONLY, behind
   signed contracts. Not a self-serve toggle. Re-confirmed with a PASSING control call, so the
   refusal is authorization rather than a malformed request.
2. eBay's public sold search (LH_Sold=1) anonymously: **bot-blocked**. ebay.co.uk serves
   "Error Page", ebay.com redirects to `/splashui/captcha`.
3. **Seller Hub Product Research from a SIGNED-IN profile: WORKS.** The real sold table
   (Avg sold price, Total sold, Date last sold) with the window reading **"Last 90 days"**, so
   the dayRange trap did not fire on this route.

`python sold_scout.py --login` once, then `--lanes` reads all seven. Read-only, writes nothing.

### Every proxy claim was HIGH, by 1.2x to 2.5x, and two lanes FAIL

Gate: fees `fvfPct 0.1554` + $0.40, promo 12%, keep-margin 20%. PASS at goods budget >= $8,
tight at >= $5. Goods budget is what is left for the component.

| lane | sold median | claimed median | goods budget | verdict |
|---|---|---|---|---|
| kayak seat | $44.99 | $45.99 | $23.20 | **PASS** |
| life vest | $23.55 | $38.97 | $11.95 | **PASS** |
| trekking poles | $22.99 | $39.99 | $11.66 | **PASS** |
| fishing pliers | $14.90 | $17.99 | $7.42 | tight |
| headlamp | $12.51 | (none) | $6.16 | tight |
| dry bag | $9.89 | $24.29 | $4.79 | **FAIL** |
| waterproof phone pouch | $8.79 | $16.99 | $4.21 | **FAIL** |

**THE TWO FAILURES ARE THE CHEAPEST PIVOTS IN THE STORE, AND THAT IS THE HEADLINE.** The section
above called the floating pouch and the dry bag the cheapest tests precisely because we already
buy the parts. On the SOLD median their goods budget is **$4.21 and $4.79**, which does not cover
the component plus fees. The pouch lands at $2.15 and the bag at $5.08 (Beach v4's 24L figure),
so the pouch is marginal and the bag is out. **The easy pivot is priced out, and it took the sold
median to see it: both lanes passed comfortably on the asking median.**

**The headlamp claim of 114.5 units/mo does not survive either.** The top real listing moved
**131 units in 90 days, about 44/month**, so the proxy overstated the lane leader by 2.6x. That
was the single most load-bearing number in the screen, and it was the cheapest to falsify, which
is exactly why it was put first.

### The title filter is load bearing, not cosmetic, and both of these were live

- **"dry bag" returns CAT FOOD.** 47 of 50 rows were Purina Kit & Kaboodle, Meow Mix, Great Value
  dry milk and a bedding set, because the query matches "dry" and "bag" as separate tokens. Their
  median is the price of cat food, and it looks entirely plausible.
- **"headlamp" returns CAR HEADLIGHT ASSEMBLIES.** The first pass produced a median of **$68.82**,
  which was Chevy Silverado and Honda Civic parts at $58.27 and $88.67. The real headlamps in the
  same read were $4.40 and $10.59. Corrected, the lane median is **$12.51**, a 5.5x difference.
  **Car makes must be matched BARE ("nissan", not "for nissan"): the latter missed "Pair
  Headlights For 2013-2015 Nissan Altima Sedan", which survived the filter.**

Every drop is counted and printed, so the filter can be judged rather than trusted.

### What this does NOT say

The sample is the first page of one query, about 50 rows before filtering. It prices a lane. It
does not prove a supplier fits inside the budget, which is still a rendered cart. And the sold
median is the median of listings that SOLD, so it says nothing about how many tried and failed.

## LANE PICK: KAYAK SEAT, AND THE OTHER TWO DIE ON REAL LANDED COST (2026-09-18)

The three lanes that passed the gate were pushed through `supplier_search.py`, which searches
AliExpress with US ship-to sorted by orders, then the candidates were read on their PRODUCT PAGES.

**THE CARD PRICE IS NOT THE LANDED COST. A CARD READ 4x BELOW THE PAGE, ON THE SAME RUN.**

| lane | goods budget | card price (cheapest) | PRODUCT PAGE price | verdict |
|---|---|---|---|---|
| kayak seat | $20.58 | $17.98 (362 orders) | **$17.98** | **FITS** |
| trekking poles | $11.66 | $9.28 (BISINNA, 353 orders) | **$37.10** | **DEAD** |
| trekking poles | $11.66 | $9.55 (Naturehike, 500 orders) | **$14.03**, and that is the 1PCS variant | **DEAD** |

**So trekking poles, which had the best-looking supplier table, is DEAD on real landed cost.**
Both of its cheap candidates were card artefacts: a first-order discount, a different variant, or
a single pole where the lane sells pairs. Its own budget is $11.66 and neither page fits inside
it. The kayak seat card, by contrast, matched its page exactly at $17.98. **That a right number
and a wrong one look identical in the table is exactly why the page read is mandatory.**

### The pick: KAYAK SEAT

Supplier **3256806944049999**, PDP-verified, **$17.98**, free shipping reported, **362 orders**,
variants **Grey / Green**. Title: "Kayak Paddle Board Seat Adjustable Stand Up Backrest Seat with
Storage Bag Non-Slip Backrest Seat for Rowboats Fishing Canoeing". Identity holds, no redirect.

**At $39.99: net $28.58, profit $10.60, margin 26.5% at 12% promoted, which is GREEN.**
At $34.99 it is 19.9% (AMBER). At the $44.99 lane median it is 31.6%. **Hold $39.99 or above.**

Why it wins on more than the budget:
- **On-theme.** The store already sells `kayak-deck-bag-kit` 158124606956, and the persona (kayak
  and SUP paddler) is the same buyer.
- **No sizing risk.** Universal fit, so no fit-return class. The repo has chosen on this axis
  before (the swim buoy is one-size for the same reason).
- **No compliance claim.** Unlike the life-vest lane, nothing here needs a certification we do not
  have.
- **Two colours available**, so a v2 colour axis exists without new sourcing.

### Why the other two died

**Trekking poles: real landed cost above the budget.** See the table. It was also the one lane of
the three with no adjacency to a water-sports store, and this repo has warned since the work list
was written that poles are long and a freight trap.

**Life vest: the lane is BRANDED and CERTIFIED, and the volume proxy was 4x optimistic.**
- Every top row is a brand: Speedo appears **12 times**, plus Sea-Doo, Yamaha, Hyperlite, Body
  Glove, JETPILOT, Onyx. Most are explicitly **USCG Approved** or Coast Guard Type II.
- The proxy claimed a 30 units/mo leader. Measured: **22 units/90d, about 7.3/mo, a ratio of
  0.24.** It is the worst proxy miss of the seven lanes.
- **The compliance problem is the real kill.** A generic imported vest cannot honestly be called a
  USCG-approved life jacket, and that is the exact claim this lane's buyers are shopping for. On
  an account at 83.3% feedback with 2 negatives already for cancellation and non-delivery, an
  overclaimed safety device is the wrong risk to take. Same bar as the ski kit's "do not add the
  word padded".

### The honest caveat on the pick

**This is a SMALL lane.** 99 units in 90 days across 27 listings, about **1.1/day**, and the
addressable part is smaller still: much of the lane is brand-specific REPLACEMENT parts and riser
sets for Pelican, Lifetime, Hobie and VEOVR kayaks, which a universal seat does not compete with.
Filtering to universal padded seats leaves roughly **16 units/month at a ~$40 median**.

So winning a third of the addressable segment is about 5 units/month, or roughly **$53/month**.
**That is not "sales daily", and it should not be presented as if it were.** It is one lane that
passes a gate, has a verified supplier, and can actually ship. The case for building it is that it
is the first lane in this store chosen on MEASURED demand and a VERIFIED cost rather than a proxy,
and that a second and third lane are now cheap to evaluate because `sold_scout.py` and
`supplier_search.py` both run unattended.

## WHAT DAILY PROFITABLE SALES WOULD TAKE, AND THE TWO MOVES MADE (2026-09-18)

**THE TARGET IN UNITS FIRST, BECAUSE "DAILY SALES" IS A UNIT COUNT AND NOT A MOOD.** One sale a
day is ~30 units/month. At the net these lanes actually produce ($5 to $11 a unit) that is
**$150 to $330 a month net**. That is the bar, stated in the same units as every number below.

**THE CURRENT 16 LANES CANNOT GET THERE, AND THAT IS MEASURED, NOT A GUESS.**
`docs/competitor-research.md` section 6 put the ceiling at **$313/month / 37.4 units IF WE BECAME
THE #1 SELLING LISTING IN ALL 16 LANES SIMULTANEOUSLY**, against ~$63/month at the median of the
cohort that sells at all. So "daily sales" is roughly the whole catalogue's PERFECT-EXECUTION
ceiling, and the realistic output has to roughly quintuple. That is a portfolio change, not an
optimisation, and it is why the freeze says do not rebuild inside these lanes.

**THE NEW LANES HAVE REAL DEMAND, AND IT IS NOW MEASURED RATHER THAN PROXIED.** Terapeak SOLD
(`sold_scout.py`, 2026-09-18, Last 90 days), summing the sampled lane HEAD per lane:

| lane | units/90d in sample | units/month | sold median |
|---|---|---|---|
| headlamp | 623 | ~208 | $11.55 ($12.51 on the work-list filter) |
| waterproof phone pouch | 406 | ~135 | $8.77 |
| life vest | 354 | ~118 | $23.55 |
| trekking poles | 295 | ~98 | $22.98 |
| fishing pliers | 268 | ~89 | $14.90 |
| kayak seat | 99 | ~33 | $44.99 |
| dry bag | 84 (3 rows only) | ~28 | $9.89 |

**THE CONSTRAINT IS NOT DEMAND. IT IS CAPTURE, AND CAPTURE IS THE ONE COLUMN NOBODY HAS MEASURED.**
Every listing we have converts at or near zero, and the cohort median that sells AT ALL is ~7
units/mo. A NEW listing starts below that, because Best Match is velocity-driven and the listing
has no velocity. **So the planning number is 3 to 6 units/month per listing in its first quarter,
and that is an ASSUMPTION stamped as one.** It is load-bearing for everything below.

**THE ARITHMETIC THAT FOLLOWS:** 30 units/month at $8 to $11 net needs **5 to 8 listings running in
measured lanes**. Their survival rate is known and ugly: of 7 shortlisted lanes, 2 died on the price
gate (dry bag, phone pouch), 2 died on real landed cost or compliance (trekking poles, life vest),
2 are tight (pliers, headlamp) and 1 is built (kayak seat). **Roughly 1 in 3 to 4 candidates
reaches a build**, and the pipeline is what makes that rate affordable: `lane_screen.py`,
`sold_scout.py` and `supplier_search.py` all run unattended, so a candidate costs minutes rather
than a Terapeak session.

**WHAT WAS BUILT, with the honest state of each:**
1. **KAYAK SEAT (listing 1). LIVE 2026-09-18, ItemID 158306856637.** Files:
   `kayak_seat_kit_apply.py`, `compose_kayak_seat_images.py`,
   `product data/kits/kayak_seat.json`. $39.99, landed $17.98, net $10.60 / 26.5% at 12%. Single
   product, cat **87089**, a PROVEN leaf (four live listings already publish there). Published
   after ONE transient 25002 ("System error ... try again later"): a plain retry, no body change,
   returned 200, so that variant of the id is a lag rather than a missing aspect. Enrolled:
   promoted adId 4402179419014 @ 12%, volume pricing 17/17. `verify.py` **IN SYNC**,
   coverage_audit 19 active / 17 tracked / 2 untracked (the known sunglasses + neck fan),
   `order_path_audit.py` all clear.
2. **FISHING PLIERS (listing 2). LIVE 2026-09-18, ItemID 158307060803.** Files:
   `fishing_pliers_apply.py`, `compose_pliers_images.py`,
   `product data/kits/fishing_pliers.json`. $14.99, cat **179997** (the leaf fishing-tool-kit
   already publishes in). 100% soldShare and 268 units/90d, the strongest lane signal in the
   screen. Net **$3.80 / 25.4%** at the verified cost. Published on the FIRST attempt, 200, no
   25002. Promoted adId 4402104234014 @ 12%; `verify.py` **IN SYNC**, coverage 20 active / 18
   tracked, `order_path_audit.py` all clear (18 listings / 34 variations).
   **THE CARD PRICE WAS WRONG BY 1.9x AND THE MECHANISM IS NOW KNOWN.** The search card read
   **$3.44**; the product page reads **$6.66** with **free shipping**, and the page's own promo
   figure is **$3.33**. So the card was quoting a **NEW-USER DISCOUNT**, not the price anyone
   pays. That is the second card miss in two days (trekking poles were 4x) and it explains the
   first: assume a card price is the promotional floor until a page read says otherwise.
   **THE BUILDER REFUSED `--commit` WHILE `landedVerified` WAS FALSE**, so the wrong number could
   not go live; that guard is why this was caught at build time rather than at the first order.
   **SUPPLIER CHOSEN ON FRAMES, NOT PRICE.** The plier the store already buys ($4.10, verified)
   only appears alone inside a 5-across colourway strip whose black unit is 132x323 px native, so
   its hero would be a 3x-plus upscale. This supplier has three clean single-product studio
   frames on white and 2000 orders, the highest in the lane.
   **THE VARIANTS ARE CODED N01-N08, NOT NAMED BY COLOUR.** The pick was resolved by
   colour-profiling the eight swatch images and matching them to the frames: N01 is near-black
   (#1c1b1f) and matches the hero frame (#19181b); N02 and N03 match the blue and red frames. A
   three-way cross-check, not a guess. Cart confirms N01.
3. **HEADLAMP. PRICE AND VARIANTS VERIFIED, GALLERY IS THE OPEN ITEM.** The biggest measured
   lane (~208 units/mo, 623 units/90d) against a $6.16 goods budget. It had been parked as
   "do not spec off the card" because every cheap row was SUSPECT-flagged, and that caution was
   RIGHT about the flag and WRONG about the prices: with the profile captcha-warm, three page
   reads came back **$3.00, $4.28 and $2.67**, all inside the budget and all within a cent of
   their cards. At the $12.51 sold median that is **45.3% at $3.00** and **35.0% at $4.28**, the
   best margins in any lane measured so far.
   **THE VARIANT LISTS ARE READABLE AND ONE IS CLEAN.** The $3.00 supplier
   (3256811863396471, 50,000 orders) names its variants in plain words, including
   `sensor-black-1PC`, so it is pinnable at order time. The $4.28 supplier's ten variants are
   ambiguous ("Original sensor", "No sensor battery", "with 18650 battery") and would need a cart
   to pin.
   **WHAT BLOCKS THE BUILD IS THE HERO IMAGE, AND IT IS NOT A FORMALITY.** Six candidates were
   ranked by frame white-fraction (`_probe_frames.py`): the best any of them offers is ONE frame
   at 87% white, on a supplier whose page price is $7.74, OVER the budget. The cheap suppliers
   top out at 53 to 63%, and mapping their whitest frames shows why: they are dark lifestyle
   shots, a product-plus-swatch-strip composite, or an infographic with text. A crop could yield
   something usable, but **the store's image hypothesis is the one thing currently under test**
   (the dive-nav hero runs to 2026-10-16), so launching a listing with a compromised hero would
   both risk a bad listing and muddy that read. **The right next move is more supplier shopping
   on frames, not a rushed build**; `_probe_frames.py` makes that a one-command screen now.
   **THE LANE'S WEAK POINT IS THE SAMPLE, NOT THE DEMAND**: only **8 rows survived the title
   filter** (the filter is what removes car headlight assemblies), so 208 units/mo rests on a
   thin read. Treat the ordering of lanes as solid and this lane's absolute size as approximate.

**THE FOUR DEPENDENCIES THAT DECIDE THE TIMELINE, and none of them is a listing:**
- **Rank takes weeks.** A new listing earns velocity; 4 to 8 weeks before a capture rate means
  anything at all.
- **The feedback badge decays toward ~50% by January without new sales** (CLAUDE.md, measured
  2026-09-16). Each clean sale is worth about 1.5 points at the current n. Sales repair it;
  waiting breaks it.
- **The 2026-10-16 read** (delivery fix + dive-nav image) decides whether the EXISTING catalogue
  can convert. It does NOT gate the lane builds: a new lane does not touch the tested listings.
- **Off-eBay traffic is parked** on Pinterest's own app review (a live POST returns 403 code 29;
  trial apps may only create Sandbox pins). Owner action, not a code change.

**WHAT IS NOT CLAIMED HERE.** The capture rate (3 to 6 units/mo per listing), the 5 to 8 listing
count and the timeline are arithmetic on an assumption, not measurements. Nothing has sold yet.
The first honest read is 30 days after the first listing is live, and it reads CLICKS AND UNITS,
not impressions.

**BOTH NEW LISTINGS WERE CHECKED AS A BUYER SEES THEM, not just through the API.** Fetched live
2026-09-18: kayak seat 158306856637 renders at $39.99 with 2 available, 4 pictures, the full
aspect set and "Free shipping and returns"; fishing pliers 158307060803 renders at $14.99 with 3
available, 4 pictures, its aspects and the same shipping line. **Both show "SAVE UP TO 10% WHEN
YOU BUY MORE"**, so the volume-pricing enrolment is visibly working, which is the one enrolment
whose confirmation the API could not give (eBay dropped the id on the first two PUTs and only
accepted it on the third). Reading the buyer-facing page is the only check that sees the whole
listing as one object rather than as five API resources that each look fine.

**ONE OPERATIONAL BLOCKER STOOD IN FRONT OF EVERY NEW-LANE BUILD, AND IT IS NOW CLEARED.** Every
rendered supplier read on 2026-09-18 returned UNREADABLE, including on a residential Windows box,
which said the stored `.ae_profile` was cold rather than the IP being blocked. **One HEADED run of
`scrape.py` solved the captcha, and every read after it came back clean and headless**, including
the two that had been failing all session (the pliers price and the kayak seat's variant list).
So the fix is 30 seconds of owner time and it unblocks every future lane: **when supplier reads
start returning UNREADABLE, run one headed `scrape.py`, not five headless retries.**

**AND THE READ FOUND SOMETHING THAT MATTERS BEYOND PRICE: DELIVERY SPEED VARIES ENORMOUSLY
BETWEEN SUPPLIERS, AND IT IS NOW MEASURABLE PER ITEM.**
- pliers 3256812556642215: **Sep 26 - Oct 1**, "82.8% within 12 days" - comfortably inside the
  store's 13-33 day estimate.
- kayak seat 3256806944049999: **Oct 23 - 31** from a 2026-09-18 read, i.e. **35 to 43 days**,
  which is OUTSIDE the 13-33 day estimate every listing now carries.
The store cut its delivery promise to 13-33 days on 2026-09-16 specifically because it had been
promising 28-55 while shipping faster than that. A supplier that takes 35-43 days puts the
estimate back out of step in the other direction, and on an account with a non-delivery negative
already that is a defect risk rather than a rounding error. **WATCH IT ON THE FIRST KAYAK SEAT
ORDER**: if goods genuinely take that long, the listing either needs a longer handling/estimate or
a faster supplier, and that decision should be made from the delivered parcel, not from the quote.

**TWO TEMPLATE DEFECTS FIXED WHILE BUILDING, because every future build would have hit both.**
`_templates/kit_apply.py` had never been run end to end. It carried (a)
`L.cfg("FULFILLMENT_POLICY_ID")` with no `EBAY_` prefix, which `list.cfg()` can NEVER resolve,
because it only env-scopes keys that begin with `EBAY_` (all 20 live builders use the prefixed
form), (b) three `L.api()` calls that treated the `(ok, resp)` tuple as a bare dict, which makes
`existing_offer_id` always return None and crashes offer creation, and (c) a `guard_copy()` that
scanned raw HTML, so a banned word split by markup (`rust<b>proof</b>`) would sail straight
through the guard that exists to stop exactly that. All three are fixed in the template.

## THE MEASURED LANE LANDSCAPE, COMPLETE (2026-09-19)

Every lane below has now been read on Terapeak SOLD (Last 90 days), which is the demand half, and
priced with the same gate (fees 0.1554 + $0.40 + 12% promoted, keeping a 20% net margin).

| lane | units/90d | units/mo | sold median | goods budget | gate |
|---|---|---|---|---|---|
| headlamp | 623 | 207.7 | $11.55 | $5.66 | tight |
| waterproof phone pouch | 406 | 135.3 | $8.77 | $4.20 | **FAIL** |
| life vest | 354 | 118.0 | $23.55 | $11.95 | PASS, killed on compliance |
| trekking poles | 295 | 98.3 | $22.98 | $11.66 | PASS, dead on landed cost |
| fishing pliers | 268 | 89.3 | $14.90 | $7.42 | tight, **BUILT** |
| **camping hammock** | **241** | **80.3** | **$25.84** | **$13.16** | **PASS** |
| **full face snorkel mask** | **172** | **57.3** | **$22.59** | **$11.45** | **PASS, on-theme** |
| kayak seat | 99 | 33.0 | $44.99 | $23.20 | PASS, **BUILT** |
| dry bag | 84 | 28.0 | $9.89 | $4.79 | **FAIL** |
| pool float | 42 | 14.0 | $33.24 | $17.04 | PASS, smallest |

**THE TWO NEW ROWS ARE THE FINDING, AND THEY ARE BOTH BIGGER THAN THE LISTING I BUILT.** Camping
hammock (80.3/mo) is 2.4x the kayak seat and full face snorkel mask (57.3/mo) is 1.7x it, and
both clear the gate. Neither was on the 7-lane work list, because that list came from the ACTIVE
side proxy and this is the first time either was priced on real sold data. **So the pipeline is
NOT exhausted: it was exhausted on the PROXY, and the sold side has lanes the proxy never
ranked.**

**TWO HONEST CAVEATS BEFORE EITHER IS BUILT.**
1. **FULL FACE SNORKEL MASK IS A SAFETY-QUESTIONABLE CATEGORY AND THE STORE ALREADY EXCLUDES
   IT.** Every one of the store's own snorkel lanes carries `must_not: ("full face", ...)`, which
   is a deliberate positioning choice: the pro-dive kit is about conventional masks. Full-face
   masks also carry a real dead-air-space and CO2 concern that is discussed in the diving press,
   so selling one on an account with 2 negatives is the same CLASS of risk as the USCG life vest,
   even though no certification claim is involved. **This is a judgement call for the owner, not
   a build decision for an agent.** The lane is real and priced; whether the store wants to sell
   it is a positioning and risk question.
2. **CAMPING HAMMOCK IS OFF-NICHE.** The store is water sports plus two adjacent lanes (ski,
   fishing). A hammock is camping. The tagline "outdoor gear that just works" stretches to cover
   it, and the lane is the biggest buildable one measured, but it is a deliberate widening rather
   than a natural fit. Worth noting rather than glossing: the competitor research already found
   the winners in our existing lanes are single branded products, and a hammock is a single
   product, so the SHAPE is right even if the theme is new.

**WHAT THIS CHANGES.** The listing pipeline has at least two measured, gate-passing candidates
waiting, one of them 2.4x the size of the last build. Combined with the exposure finding (the
store gets ~1,176 impressions a month total and a typical listing gets ~36), the constraint is
still TRAFFIC rather than candidate supply: more listings add impressions slowly, and off-eBay
(Pinterest) is the only lever with the right order of magnitude.

## Conversion watch
Scheduled task `wavebreak8-conversion-check` fires once **2026-08-04 09:00 (+03:00)**: verify.py ->
`analytics_report.py --days 14`. Baseline (14d to 2026-07-21, PRE-maturity, noisy): Pro Dive
Complete 16 views / 196 impr / 0.02% CTR / 0 txn · Family 1/14 · Care 0/8 · Kids 0/6 · Beach 0/1.
Only Pro Dive has real volume. CVR meaningless until ~100+ views/listing. Sales 90d: only real
converter = Pro Dive Mask tier (2 units, old).

## Parked (revisit after Aug-4)
- **Pro Dive title-SEO** ~~HOLD~~ **RELEASED 2026-08-03, staged as `title_apply.py prodive`,
  dry-run clean, awaiting owner --commit.** The hold reason ("a re-index dip would confound the
  only live CVR window") died when the Aug-4 read was pulled forward: that window was 31 views
  and 1 sale in 30 days. See "Acting on the Aug-4 read" above for the title diff and the
  honesty argument for dropping "Complete". (Other 4 low-traffic titles already rewritten +
  live 2026-07-21.)
- **Beach photo gap**: reviewed, NO gap (best-covered listing). Revisit only if Aug-4 shows Beach
  traffic-no-conversion.
- **Cruise cart-tax test**: DONE 2026-07-26. US-ship (owner cart had 10 real items -> used checkbox
  selection, did NOT clear it). 5 Cruise items subtotal $11.84 -> Shipping FREE, est total $11.67
  pre-tax. KEY: free-ship threshold = **$10 under US** (not $12; $12 was IL-context). Tax not shown
  in cart (added at checkout, buyer-state dependent ~7.5%). LOW STOCK flagged: RFID '1 left', lanyard
  dark blue '2 left'. Docs (CLAUDE.md + fulfillment.json) corrected.

## Done (reference; full detail in git history)
Reprice + title-SEO (4 listings) + depth-pass guarantees (all) + SEO item-specifics + photo gaps
(Pro Mask + Kids heroes) all LIVE 2026-07-17..23, verify.py IN SYNC. Video pass = all 7 live (see
docs/video.md). Return policy 417870064022 = 30-day MONEY_BACK, seller pays return ship (guarantee
"we cover return shipping" is literally true).
- **Item-specifics fill pass (2026-07-26)** LIVE all 7. Root-caused: multi-var shared specifics
  render from inventory_item_GROUP.aspects, NOT per-SKU (prior seo_enrich wrote per-SKU -> never
  surfaced). Fixed seo_enrich_aspects.py (group path + target-name filter). Pro Dive 3->10, Kids
  4->10, Family 4->10, Care 7->11, Beach 8->11, Dive Nav 7->10, Cruise 8->11. Material added
  universally (was missing all 7). Same ItemIDs -> Promoted intact, verify.py IN SYNC. audit tool =
  audit_specifics.py. Impression lift (if any) reads in Aug-4 window; Pro Dive = the one to watch.
- **Handling time 4->2 days (2026-07-26)** LIVE all 7 via shared policy "WB8 Intl Free" 417882274022
  (handling_time_apply.py). Cassini + trust signal + faster stated delivery. NOTE: 2-day handling =
  must order AliExpress within 2 business days per sale or late-ship defect.

## AFTER THE SALE: EACH BUYER BUYS ONCE, MEASURED 2026-11-08 (owner: "start on the next hole")
Read on 2026-11-08: Trading GetFeedback (15 buyer feedbacks, 15 distinct buyers, **0 repeat buyers**); the 4 orders
since 2026-09-24 (`product data/order_actuals.jsonl`): **one unit each**, $21.145 average, $23.04 profit with the ad,
$5.76 an order; the volume discount "WB8 Volume Pricing - buy more save more" (1616868090404@EBAY_US) RUNNING on **74
listings with no multi-unit order**; **one** watcher offer ever proposed (peacock, 2026-11-01); `watchers_prep.py` finds 2
sendable at 5% (vintage oval watch, 5 watchers, $37.52; funny face balaclava, 3 watchers, $17.10) and pro-dive (15
watchers) blocked because offers do not support listings with options. Worst-case net at full price across 85
listings: median $2.58; at 5% off 82 still net $0.50 or more, at 10% off 69.
**Why it is weak:** eBay lets a seller reach past buyers only inside the transaction, so no repeat channel; the store
sells unrelated items, so no natural second purchase; thin margins make a second-item discount cost most of the
profit. **Why it is not the constraint now:** at 4 orders in 45 days, raising order value by half adds about $11.52
over 45 days. It matters once orders come in volume or traffic is bought per click.

## THE MASKS' PRICE AND THE CHRISTMAS WINDOW, READ 2026-11-22 (research/findings/2026-11-22-q-0007.md, research/findings/2026-11-22-q-0008.md)
**Price against the field (q-0007):** listings ranked above ours sell one mask at a middle $9.06 to $10.53
delivered, mostly from US stock; US 3 packs in the top 10 of "funny balaclava 3 pack" ask $21.99 to $43.39. Ours,
from `verify.py --full`: grin $18.00, net $7.15 (39.7%, worst $6.61); 3 pack $39.99, net $16.54 (41.4%, worst
$15.34). Net at lower prices, same fee model and 12% ad: grin $14.99 $4.97, $12.99 $3.52; 3 pack $34.99 $12.91,
$29.99 $9.29, $24.99 $5.67. No price change is proposed: the one change put to the owner (grin to Expedited 5d)
costs $0.00. **The window (q-0008):** China stock makes Christmas only on sales up to Tuesday Dec 8, and in 2025
60.7% of the Nov 22 to Dec 24 Wikipedia interest in white elephant gift exchanges came after Dec 8 (peak Dec 17).
So money or price moves aimed at Christmas gifts pay only until Dec 8; after it the masks sell as winter wear or
as a late gift.

- 2026-11-30 (research/findings/2026-11-30-q-0141.md): at the TikTok Shop leader's prices our supplier cost leaves about $1.87 on a single at $12.99 and loses about $1.00 on three at $17.99 (estimate, with claimed fees of about 6% plus a 13% creator commission). Our 3 pack at $39.99 is about twice the market's $17.99 to $24.69.

- 2026-11-30 (research/findings/2026-11-30-q-0142.md): the mask's money per customer: eBay keeps $7.15 on a single and $12.19 on the 3 pack, 5 orders since 2026-09-01; the own page took $109.61 of Meta ads, 1,335 clicks and 0 payments from strangers (break even needs 1 buyer in 92 clicks).

- 2026-11-30 (research/findings/2026-11-30-q-0144.md): toenail clipper, estimates: about $1.44 kept at eBay's median $11.91, about $7.29 at $19.99, about $29.59 before ads on an own page at $39.99. The cost of getting a buyer on an own page is not known.

- 2026-11-30 (research/findings/2026-11-30-q-0150.md): for the family carer's three products the supplier's landed cost sits at about the US brands' selling prices: day clock $34.70 to $50.18 landed against $59.95 (and $25.19 to $59.46 on Amazon), a plain motion alarm $8.48 against $24.95, a photo frame $72.78 against a $149 message screen that is a different product. Mark's line ($25, 3 times) is missed by the clock and the alarm.

- 2026-11-30 (research/findings/2026-11-30-q-0151.md): what the same buyer buys that is not electronic lands at about Amazon's price too (breathing pet $21.84 to $24.38 against $35.56; dog muff $49.40 against $39.99). Only the anti-strip suit leaves room: landed $18.94 to $26.07 against $35.96 to $39.99 unbranded (a miss on Mark's line) and $45.04 to $62.99 for the leading brand (a pass at the top), on a market where no listing shows 50 sold in a month.

- 2026-11-30 (research/findings/2026-11-30-q-0152.md): the rolling knife sharpener is the one candidate whose Amazon price leaves room over our landed cost: $13.48 landed (set price read 2026-11-14) against $39.99, the commonest Amazon price, is $26.51 and 2.97 times; against $59.99 it is $46.51 and 4.45 times. On TikTok Shop it sells at $20.39 to $24.70, where the margin is gone.

- 2026-11-30 (research/findings/2026-11-30-q-0153.md): measured across 15 more products that sell well on Amazon at $28 to $80, a single unit from our supplier lands at 37% to well over 100% of the Amazon price (middle 1.20 times; best 2.71). Three times against Amazon is rare with this way of buying; the rolling knife sharpener at 2.97 is the nearest found.
- 2026-11-30 (research/findings/2026-11-30-q-0160.md): the scent blanket breeder pack: landed $34.93 for 6 and $67.87 for 12; Mark's floor $17.47 and $16.97 per puppy, under the $19.99 to $42 per puppy breeders pay for other go-home packs. At $20 per puppy, 12 is $240, 3.54 times landed. Purina's free breeder kit has no blanket (its FAQ).
- 2026-12-01 (research/findings/2026-12-01-q-0163.md): Mark's 3 times line is only met where a brand charges a premium, and there a working cheap copy is already on sale; where none is, the supplier's unit lands close to the Amazon price (neck pillow $28.58 against $35.98). Waiting on the owner: keep hunting for a better item, or pick by buyer.
- 2026-12-01 (research/findings/2026-12-01-q-0166.md): older dog offer: foam steps land at $32.38 to $46.56, so Mark's floor ($98 to $140) is two to three times Amazon's price; grip pads land at $3.92 and grip socks $6.32 to $7.48, floor about $29 to $32 against $17.99; pads are used up in days, so buyers rebuy.
- 2026-12-01 (research/findings/2026-12-01-q-0168.md): older dog steps on landers sell at $72 to $140 (Senior Snout $79.99 shipped from the USA, Urban Tail Co $79 to $99, Ramply $139.95); our kit lands at $40.98 to $44.24 from China in three parcels.
