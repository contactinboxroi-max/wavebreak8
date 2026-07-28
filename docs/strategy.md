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
  data. Take ONE proven SKU, self-hold, US-ship fast for a convenience premium + trip-deadline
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
- **Peshtemal Beach Towel 156814109229 - END candidate.** 495 days mature, 106 impr, 2 views.
- **Quick Dry Microfiber Towel 157166964484 - END candidate.** 380 days mature, 112 impr, 2 views.
  These two are the only untracked listings where "mature and still nothing" actually holds.
OWNER DECISION on the two towels, not yet made.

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

## Conversion watch
Scheduled task `wavebreak8-conversion-check` fires once **2026-08-04 09:00 (+03:00)**: verify.py ->
`analytics_report.py --days 14`. Baseline (14d to 2026-07-21, PRE-maturity, noisy): Pro Dive
Complete 16 views / 196 impr / 0.02% CTR / 0 txn · Family 1/14 · Care 0/8 · Kids 0/6 · Beach 0/1.
Only Pro Dive has real volume. CVR meaningless until ~100+ views/listing. Sales 90d: only real
converter = Pro Dive Mask tier (2 units, old).

## Parked (revisit after Aug-4)
- **Pro Dive title-SEO** HOLD: new title `Adult Snorkel Set Diving Mask Dry Snorkel GoPro Mount
  Anti-Fog Mesh Bag Kit` (75) ready but a re-index dip would confound the only live CVR window.
  Apply after Aug-4. (Other 4 low-traffic titles already rewritten + live 2026-07-21.)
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
