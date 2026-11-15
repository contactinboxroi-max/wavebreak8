# Rules: prices, promoted bids, volume pricing, the ads record

Read `every-write.md` first. Most of this is the dated record behind the current ad settings.

<!-- Split out of docs/rules.md on 2026-09-24 (efficiency item 1, owner go), VERBATIM. Lines keep their original indentation: a line that starts inside a list belonged to the rule named in the note above it. docs/rules.md was itself moved verbatim out of the root CLAUDE.md the same day. -->

<!-- docs/rules.md lines 193-314 -->
Continues the PROMOTE rule in `publish.md`: the ads, the closed 12% vs 25% A/B, volume pricing and the unpromoted exception.
  **THE 12% vs 25% A/B IS CLOSED. DO NOT RE-RUN IT.** All five test-arm listings are back at 12%;
  each listing's live ad rate is its `promotedPct` in listings.json (`verify.py`). The arm lists
  below are kept as the historical record, not as live state.
  **THE CAUSE WAS IDENTIFIED 2026-09-17 AND IT WAS NOT AN OUTSIDE AGENT.** The 2026-09-15 note
  here blamed "a SECOND AGENT (possibly deepseek)" with an undefined date, and said the dive-light
  title "appears in no file and no commit" (`git log -S` finds nothing). Both were wrong, and the
  reason is the whole lesson: **the agent was this repo's own tooling on a branch that was never
  merged, so master could not see it.** It is `claude/business-growth-strategy-vjvjm8` (session
  01QXmGusbaKVoUthgjXybykh), all three actions on **2026-08-27**:
  - `a738b3f` read the A/B EARLY, at day 24 of 30: TEST @25% 243 impressions / 0 views against 384
    expected on its 16.0/day baseline; CONTROL @12% 190 / 3 against 350 expected on 14.6/day.
    Baseline-adjusted lift **+16.7%, z=+1.60**, not distinguishable from noise. The unambiguous
    column was views. Verdict REVERT, pending the owner's per-action go.
  - `acd6060` EXECUTED it: `POST bulk_update_ads_bid_by_listing_id` -> 200, GET-VERIFY 12.0
    match=True on all five, `listings.json` 0.25 -> 0.12 **on that branch only**. That is the
    in-place bid change, same adIds, that master later read as an unexplained revert.
  - `371140d` rewrote the dive-light title to "Underwater Scuba Diving Flashlight IP68 100M
    Waterproof Dive Torch + LED Strobe", which is what the live listing still reads.
  **THE DURABLE LESSON IS ABOUT BRANCHES, NOT BIDS: an unmerged branch that runs `--commit` writes
  to live eBay while master's registry keeps the old value, and from master that is
  indistinguishable from an outside agent. A BRANCH IS NOT A RECORD UNTIL IT IS MERGED.** Live
  eBay stays authority and `listings.json` stays a claim, which is what `verify.py` already
  assumes. It caught this only because `promotedPct` and `title` became checked fields on
  2026-08-03; before that it would have rotted silently and 5 listings would have shown margins 13
  points optimistic. Checked 2026-09-17: the same shape recurs on
  `claude/autonomous-shop-management-s1nadu`, which published a live dive-light gallery change and
  was also never merged (see that listing's block).
  **NEITHER BRANCH IS MERGED, BUT THEIR ADDITIVE CONTENT LANDED ON MASTER ON 2026-09-17** after the
  owner gave the go ("fix and merge"). **The shape of that was a PARTIAL TAKE, not a `git merge`,
  and that was deliberate: both branches forked from `d6eba8b` on 2026-08-16 and both carry a STALE
  `CLAUDE.md`** (506 and 563 diff lines against master), so a real merge would have conflicted and
  regressed this file, which governs everything else. TAKEN, byte-exact from the branches:
  `ctr_scout.py` (+153, now `--all` over every tracked kit with LANE SIZE and best-match RANK),
  `docs/strategy.md` (+131, the 08-27 read), `title_apply.py` (+39, documents the live dive-light
  title change), and from the autonomy branch `appearance_audit.py`,
  `compose_dive_light_gallery.py`, `dive_light_gallery_apply.py` plus the 6 published gallery
  frames in `kit images/`. Three of those scripts import only `list`, `active_listings`, `requests`
  and `PIL`, which is what made them separable. DROPPED ON PURPOSE: both branches' `CLAUDE.md`
  hunks, branch B's `product data/promoted_bid_ab.json` (master carries the LATER 09-15 closure)
  and branch B's `listings.json` (already byte-identical to master).
  **THE AUTONOMY STACK WAS AN OWNER DECISION, MADE THE SAME DAY (next paragraph).** About 3,600
  lines (`autonomy.py`, `autopilot.py`, `selfcheck.py`, `write_gate.py`, `journal.py`, `learn.py`,
  `metrics.py`, `clock.py`, `cred_health.py`), plus `product data/autonomy/` and `docs/autonomy.md`.
  Taking it was a POLICY decision about autonomy, not a code review, so it belonged to the owner and
  is not a merge that any agent should make on its own.
  **RESOLVED LATER THE SAME DAY, AND IN THE DEFERRED DIRECTION.** The owner gave the go to take the
  code in but DEFER the arming, so the stack landed on master with `autonomy.ACTIVATION` moved
  2026-09-19 -> **2026-10-17**, a date that has since passed. What may run without a yes is the
  charter's dials (`python charter.py`); unattended operation is `docs/autonomy.md`. Two things came
  out of the take worth keeping:
  the activation date was hardcoded as a literal in the self-tests of three modules, so moving it
  silently turned every AUTONOMOUS-path assertion into a SUPERVISED one and `autopilot.py` failed on
  a cooldown window; they now DERIVE from `autonomy.ACTIVATION`. And the branch's copy of
  `docs/map/objects/_index.md` was a month stale, having silently dropped the `active-listings-py`
  card, which is why the index is REGENERATED from the cards rather than taken from a branch.
  **WHAT THE VERDICT IS, STATED HONESTLY.** "INCONCLUSIVE" is right about what this test can
  carry and was wrong about why: not an undefined exposure window, but 24 days on a base so thin
  the arms swing 50% week to week. 13 points of margin on five listings bought at most about 17%
  more impressions and no clicks, so there is still **nothing here to cite in either direction**.
  **A SECOND, CHEAPER LESSON: DO NOT RUN A 5-LISTING A/B ON 2 TO 7 IMPRESSIONS PER LISTING PER
  DAY.** Even with a clean window the arms swing 50% week to week on counts that small, and the
  whole test arm produced 0 views and 0 sales over six weeks, so there was never anything
  downstream to measure. Weekly arm table in `product data/promoted_bid_ab.json`.
  TEST arm WAS at **25%** (snorkel-care 158086617150, cruise 158117343063, swim-buoy 158124328784,
  scuba-mesh-gear-bag 158125441569, surf-changing-mat 158128630249, which REPLACED adventure-drybag
  158121294734, PULLED same day, see below); all five read 12% in listings.json today. CONTROL arm
  was and stays 12%: kayak-deck, dive-light, family-bundle, pool-swim, kids-snorkel. The other 6
  were excluded from both arms. During the test the test arm netted **12.2-16.5%** under the
  corrected fee model, against 25.2-29.4% at 12%. (Those ranges read 14.3-18.5% and 27-31% before
  2026-08-03. The arms were SELECTED on the old numbers, which is exactly why one member had to come
  out.) Quote any margin today only from `verify.py` and listings.json.
  **adventure-drybag-kit 158121294734 WAS PULLED FROM THE TEST ARM 2026-08-03**, hours after the
  test went live: the corrected fee model puts it at 12.2% at a 25% bid, only 2.2 points over
  `promoted_bid_ab.MIN_MARGIN`. **surf-changing-mat-kit 158128630249 WAS SWAPPED IN** (the spare
  existed for exactly this), so the **TEST ARM IS STILL 5 LISTINGS**: snorkel-care 158086617150,
  cruise 158117343063, swim-buoy 158124328784, scuba-mesh-gear-bag 158125441569, surf-changing-mat
  158128630249. Arms re-matched at **test 16.0 impr/day vs control 14.6**. Its baseline is 16
  impressions over a 5-day life; **that is impressions / AGE, not impressions / 30**, which is how
  every other baseline here was computed and understates any listing younger than the window.
  Margin headroom 3.2 points at 25% (26.2% -> 13.2%), better than the 2.2 that got adventure-drybag
  pulled. **THE SWAP COST NOTHING ONLY BECAUSE IT HAPPENED THE SAME DAY THE TEST STARTED**, so
  every arm member still begins on 2026-08-03. A swap on any LATER day gives that member a
  measurement window ragged against the rest of its arm, which is worse than running an arm one
  listing short. Do not reuse this as precedent for a late swap.
  **A PULL IS NOT DONE WHEN THE DICT IS EDITED, IT IS DONE WHEN THE LIVE BID READS 12%.** Deleting
  a key from `TEST_ARM` is a LEAK, not a pull: every bid function iterates that dict, so a removed
  listing keeps burning its 25% bid with nothing in the repo able to reach it (the ENDED Beach v3
  in the volume promo, and the neck fan re-promoting itself, are the same shape). Pulled listings
  therefore stay NAMED in `PULLED`, `--pull` walks them back, and `check_pulled()` re-reads the
  live bid every run and prints STRANDED until eBay agrees. A normal run REFUSES while anything is
  stranded. Owner: `python promoted_bid_ab.py --pull --commit`.
  Details, baseline, weekly arm impressions and the closure record are in
  `product data/promoted_bid_ab.json`. **The readout was DONE 2026-09-15 (13 days late) and the
  verdict is INCONCLUSIVE**, so there is nothing to revert and nothing to conclude.
  **`promoted_apply.py` CANNOT change a bid. It is ADD-ONLY** and skips already-advertised listings;
  `products.py build --commit` calls its `add_ad` to put a new listing's ad on at the card's rate.
  Bid changes go through `promoted_bid_ab.py` (`bulk_update_ads_bid_by_listing_id`).
  **Since 2026-10-24 one listing's rate changes with `ad_rate.py <key> <pct> --commit`** (owner "Yes 1 to
  7 plus drafts"): it needs an approved PROMO card for exactly that listing and rate, keeps to the
  PROMO daily cap, reads the rate back, syncs the registry and journals the undo. A card with a planned
  day is carried out on that day by `listing_events.py sync` (`ad_rate.due`). `promoted_bid_ab.py`
  stays the closed A/B's record. **A single listing's price changes the same way with `price_set.py <key>
  <price> --commit`** (PRICING card, PRICING cap, only while the listing is unsold, worst case $1.00 or more at
  its live ad, read back, registry, journal, `lifecycle.py fixed <key> offer`); `price_set.due` carries a
  card on its planned day. Never `reprice_apply.py` (the 2026-07-17 one-off).
  **A dated sale (owner "Pages and 6 listings", 2026-11-15, Black Friday) is `price_set.py <key> <price> --sale
  <name> --commit`:** the PRICING card carries the sale's name beside the price, the cut and the price going back
  are one card each, and unlike a price fix it runs at any stage and leaves the 28-day clock alone (a sale is not
  a fix). eBay shows no badge or crossed-out price for it: that needs a Store plan the account does not have.
  Volume pricing (buy 2=5% / 3+=10%) LIVE via
  volume_pricing_apply.py, promo 1616868090404@EBAY_US. Covered all **16** listings as of
  2026-08-01 (fishing-tool-kit 158144109700 enrolled that day; ski-snowboard-travel-kit
  158137955003 enrolled 2026-07-31; was 14 on 2026-07-28,
  was 7 before that - the script was create-only, so kits built after 2026-07-26 were never
  enrolled; it now diffs coverage and PUTs the merged set). A new listing joins on its own:
  `listing_events.py sync` (which publishing calls, and the daily operator runs) adds it under the
  charter's VOLUME_JOIN dial when the volume guard passes it; a PRICING freeze still wins. **NO
  hand-editing any more (changed 2026-08-02): the target set is now COMPUTED from
  listings.json by `wanted_ids()`, so a kit is picked up the moment it lands in the registry.** The
  old hardcoded LISTING_IDS was a standing trap (an un-appended kit was invisible and the script
  falsely reported full coverage) and is kept only as a comment. Reconciliation is now ADD +
  PRUNE-ENDED: an enrolled ItemID is dropped ONLY when eBay itself reports it no longer ACTIVE, so a
  replaced listing stops lingering in the promo forever (the ENDED Beach v3 had). **The guard is NOT
  the 6% offers-to-buyers floor** - that floor governs single-unit discounts and does not transfer
  to volume pricing, where the $0.40 fee is per ORDER not per unit and a thinner percentage on 3
  units can still be more dollars. A naive 6% test refused pro-dive on 2026-08-02 at "5.4%" when a
  3-unit order there nets $9.30 vs $7.15 for a single sale. The guard is now: unit net must stay
  above $0.50 at the deepest tier, AND a deepest-tier order must not net less than one single sale.
  The neck fan 156815585795, once the one deliberate live-but-unpromoted listing (it had no working
  supplier), was ended on 2026-10-01 (owner; `docs/owner-decisions.md`). `unpromote.py` is the
  reverse of promoted_apply.py; both are reversible.
