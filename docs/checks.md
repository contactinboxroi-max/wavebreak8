<!-- Moved out of the root CLAUDE.md on 2026-09-22 by the ICM restructure, VERBATIM and unedited. The entry file routes; the shelf holds the content. Nothing here was rewritten, shortened or summarised. -->

## New-session bootstrap
0. `python store_status.py` = the ONE command for "how is my store" (unshipped orders + pricing
   drift + buyer messages, three lines). Built for operating from a phone or tablet. Exit 0 = all
   clear, 10 = needs attention, **1 = could NOT be determined, which is NOT a clean bill of
   health.** Use it as the first read; the detailed scripts below are the follow-up.
   `python new_orders.py` = the store-wide unshipped-order check on its own (same exit codes).
   Nothing else in this repo answers "is anything unshipped RIGHT NOW": order_prep.py needs a named
   buyer and sales_report.py only tallies history.
1. This file = auto-loaded (hot: rules, live-listing IDs, reorder BOMs, order flow, nav map).
2. `listings.json` = SINGLE SOURCE OF TRUTH for live per-listing state (itemId/offerIds/price/
   landed/fees/promotedPct). Trust prices HERE, not this file's prose (prose drifts).
   **BUT IT IS ONLY A SOURCE OF TRUTH FOR THE FIELDS SOMETHING WRITES BACK TO AND SOMETHING
   VERIFIES, AND THAT IS FEWER FIELDS THAN IT LOOKS.** Two were caught stale on 2026-08-03:
   - `title` was WRONG on **5 of 16** listings. `title_apply.py` had never written back, so every
     title it had ever changed left the old string in the registry. Diffed against Trading GetItem
     to find it. FIXED: all 5 synced, and `title_apply.sync_registry()` now writes back.
   - `promotedPct` went stale within MINUTES of the promoted A/B going live, because
     `promoted_bid_ab.py` shipped without a write-back too. FIXED the same way.
   **`verify.py` REPORTED "IN SYNC. No drift." THROUGH BOTH**, because it diffed PRICE and nothing
   else, so a wrong title and a 13-point-optimistic margin both read as green. FIXED 2026-08-03:
   verify.py now diffs title and promoted bid too, and its banner NAMES its scope
   ("IN SYNC (price + title + promoted bid)") so a green line can never again be read as a
   guarantee about fields it never looked at. Authority differs per field and the script uses the
   right one for each: price -> the Sell Inventory offer GET, title -> Trading GetItem (the
   Inventory record is NOT authoritative for the LISTING), bid -> the campaign ad GET.
   **THE GENERAL RULE SURVIVES THE FIX: a registry field that no script writes back to and no
   check verifies WILL rot, silently, for weeks.** Before adding a field to listings.json, name
   what writes it and what verifies it. If either answer is "nothing", it is a stale comment that
   happens to be valid JSON. `skus` and `groupKey` are now verified too, `landed` got a PARTIAL
   check, and `fvfPct`/`fvfFixed` are now checked against actual payouts (all in 4). **Every
   field in listings.json now has a writer and a checker, and as of 2026-08-03 all of them pass.**
   **EVERY MARGIN FIGURE WRITTEN IN PROSE ANYWHERE IN THIS REPO, INCLUDING THE PER-LISTING
   "Net $X / Y% @12%" LINES BELOW, IS 2.0 POINTS TOO HIGH.** They were all computed against the
   old 13.5% fee model, corrected 2026-08-03 (see 4). They were deliberately NOT rewritten:
   touching 16 listing blocks by hand is churn on exactly the prose this file already tells you
   not to trust. **Run `python verify.py` for a live profit table. Never quote a margin from
   prose, and never clear the 6% offers floor against one.**
3. `fulfillment.json` = reorder registry (supplier URLs + variant picks + landed per component).
4. `python verify.py` = diffs listings.json vs LIVE eBay on **price + listingStatus + title +
   promoted bid + sku + groupKey**, plus an offline **landed floor** check, prints the profit
   table, flags drift. Run FIRST thing every session. Read the banner's scope line rather than the
   word "IN SYNC": `--prices-only` narrows it back to the old price check and says so. It
   re-queries GetItem once before reporting a title mismatch (GetItem flakes here) and prints
   FLAKY rather than DRIFT if the two reads disagree. It cannot see untracked listings (see 5).
   **THE PROMOTED-BID CHECK RE-QUERIES THE SAME WAY, AND FOR A MEASURED REASON: THE CAMPAIGN AD
   GET LAGS ITS OWN WRITES.** On 2026-08-03 `promoted_bid_ab.py --commit` POSTed 5 bid changes and
   its own GET-VERIFY on that exact endpoint returned 25.0 for all 5, yet the verify.py run seconds
   later reported DRIFT on precisely the 2 listings just written, each still showing its PRE-write
   value; three runs a minute later were clean. So a 200 plus a matching GET-VERIFY still does not
   mean the next read of that endpoint agrees. **A verifier that flaps is worse than one that is
   merely wrong**, because the first false DRIFT teaches everyone to re-run until green, and that
   habit is what waves a real drift through. Two disagreeing reads print FLAKY and do NOT count as
   drift. If you see FLAKY right after a bid commit, that is the lag, not a fault.
   **`sku` and `listingStatus` cost ZERO extra API calls** and always did: both ride on the offer
   GET the price loop already makes. They went unchecked for weeks purely because nobody read the
   fields. **listingStatus != ACTIVE is the Beach v3 trap caught early** (an ended listing whose
   inventory records still resolve, so every other check reads green). `skus` is checked
   POSITIONALLY against `offers`, not as a set, because the two are parallel arrays and a
   right-set-wrong-order registry would make order_prep.py resolve a buyer's variation to the
   wrong AliExpress colour. That is a shipped-the-wrong-item defect, not a cosmetic one.
   **For `groupKey`, a 200 on the group GET is NOT evidence.** A dead group still resolves (that
   is exactly how title_apply.py came to target an ENDED listing twice), so the proof is the
   `offer -> offer.sku -> group.variantSKUs` chain. A registry SKU missing from variantSKUs is
   DRIFT; a live variant the registry does not track prints EXTRA-SKUS and does NOT count as drift,
   since that is coverage_audit.py's direction of problem. `groupKey == ""` asserts the listing
   really is single (more than one SKU behind an empty groupKey = a lost variation listing).
   **THE OFFER GET AND THE GROUP GET BOTH RETRY BEFORE THEY REPORT (added 2026-09-26, both
   measured).** The offer GET answers 404 "This Offer is not available" and 500 "A system error
   has occurred" for an offer that serves 200 seconds later: three back-to-back GETs on offer
   276470391011 returned 200, 404, 200, and 5 of 20 calls in a row failed. Two verify.py runs
   failed a DIFFERENT set of 8 offers each, and the daily message read that as "PRICING ACTION: 1
   drift row(s)" on a registry that was in sync. The 1 was itself a bug: store_status.py was
   counting lines that contain the word DRIFT, which caught the summary line and missed the ERROR
   rows. It now quotes verify.py's own issue count. Tries is 4 because of that rate: one retry
   still reports a false ERROR on 1 offer in 16. The group GET misleads the other way, by
   returning 200: one run got a body carrying no variantSKUs and reported NOT IN GROUP for all
   four SKUs of kids-snorkel-set, which four straight reads then returned in full. A 200 there is
   not evidence either, so a chain that does not resolve gets a re-read before it is called DRIFT.
   **THE FEE MODEL WAS WRONG FOR THE WHOLE LIFE OF THIS STORE AND WAS CORRECTED 2026-08-03.
   `fvfPct` IS NOW 0.1554, AN EFFECTIVE RATE ON PRICE, NOT eBay's HEADLINE 13.5%.** Every margin
   in this repo dropped exactly 2.0 percentage points. Authority is the Sell Finances API
   (`https://apiz.ebay.com/sell/finances/v1/transaction`), i.e. money that already moved.
   **Sell Finances is NOT blocked on this account.** It was written off because it lives on the
   **apiz** host and `api.ebay.com` answers it with a bare 404 and an EMPTY body, which reads
   exactly like the Akamai blocks. The existing token already has scope. `L.api()` is hardcoded
   to the api host, so fee reads go through `requests` directly.
   Measured over 55 real orders / $1139.56: **fees are 17.37% of price; the old model said
   15.43%.** Three structural errors, not one bad constant:
   1. **The FVF basis is not the price.** eBay charges FVF on the tax-INCLUSIVE amount (a $29.99
      sale with $2.10 tax was charged on $32.09). Tax averaged 5.04% of price here, and it is a
      property of the BUYER's state, so no single `fvfPct` is ever an identity, only an average.
   2. **`INTERNATIONAL_FEE` has no term in the model at all.** 1.19% of basis, on 49 of 55 line
      items, memo "Charged because the delivery address is in United States", i.e. because the
      seller is not. It is a standing cost of this account's shape and was never accounted for.
   3. **`fvfFixed` is tiered, not flat**: $0.40 above $10, $0.30 at or below. Right today only
      because every kit is above $10.
   True FVF rate is **13.60%** of tax-inclusive basis, not 13.5%. APPLIED as `fvfPct = 0.1554`
   holding `fvfFixed = 0.40`: one constant that absorbs all three and reproduces the measured
   total on price (17.47% modelled vs 17.37% charged, inside tolerance). Split on price: FVF
   14.29% + INTERNATIONAL_FEE 1.25%.
   **SO `fvfPct` NO LONGER MEANS WHAT ITS NAME SAYS, AND verify.py ASSERTS ONLY ONE THING:
   total fees as a share of price.** Diffing 0.1554 against eBay's raw 13.60% FVF-on-basis
   compares two different quantities and would print a permanent false DRIFT. The component
   lines under the FEES table are INFO and never count as drift. INTERNATIONAL_FEE prints
   ABSORBED; any OTHER unmodelled feeType IS drift, because a genuinely new charge would
   otherwise hide inside an averaged rate.
   **THE REGISTRY EDIT ALONE WOULD HAVE BEEN COSMETIC.** Three scripts hardcoded 0.135 instead
   of reading `feesModel`, `watchers_prep.py` worst of all, since it evaluates the CLAUDE.md 6%
   offers-to-buyers floor and was authorizing discounts against a 2pp-too-generous model. All
   now call **`list.fees_model()`**, which returns (fvfPct, fvfFixed) and HARD-EXITS rather than
   defaulting, because a silent fallback to a wrong rate is the exact failure it ends. Use it.
   Never write a fee constant in a new script. `score.py` is the deliberate exception and needs
   no change: its independent model (13.6% FVF + 1.65% international + 0.3% regulatory) sums to
   **0.1555**, which corroborates the measurement to within 0.0001 and had been right all along.
   CAVEAT ON THE NUMBER: 55 orders, mostly pre-rehab $9.97 singles, and NONE of the 16 current
   kits has sold, so this is not evidence about categories nothing has sold in yet. The tax
   component is a property of the BUYER's state, so a shift in where buyers live moves this
   number without anything being wrong. Re-measure once kit orders land.
   **THE LANDED CHECK IS DELIBERATELY WEAKER THAN THE OTHER THREE AND THE BANNER SAYS "landed
   floor" FOR THAT REASON.** The other three compare a registry against eBay; this one compares
   listings.json against fulfillment.json, and BOTH are offline files in this repo. It proves the
   two registries agree. **It cannot prove either matches what the supplier charges today**, which
   is the failure that actually happens (Beach v3's BOM broke in two places in 11 days and no
   offline check could have seen it). Live landed authority is still a rendered PDP plus a cart.
   It is a FLOOR (`landed >= summed component cost`), NOT equality, because the `cost` field means
   three different things across fulfillment.json: pro-dive costs are fully landed (sum == landed),
   snorkel-care includes tax but not ship (+$1.99), beach-v4 is bare item price (+ship +~8.3% tax).
   **Do NOT "tighten" it to equality. It would print 11 false DRIFT rows today**, same trap as the
   aspect audit. It catches only the dangerous direction: landed understating goods cost, which
   inflates every margin in the profit table. It also hard-flags a listing with NO fulfillment
   block (unfulfillable) or an untied tier (UNJOINED = the check is blind there, not "fine").
5. `python coverage_audit.py` = the OTHER direction: ACTIVE eBay listings MISSING from
   listings.json. verify.py iterates listings.json so it structurally cannot see them. Found 8
   untracked pre-rehab Path-1 singles 2026-07-29 (22 active vs 14 tracked), none sourceable, 7 of 8
   with zero sales in 270d. **4 ENDED 2026-07-29** via `end_untracked.py --commit`, **2 more
   (the towels 156814109229 + 157166964484) ENDED 2026-08-02** -> now
   **20 active / 18 tracked / 2 untracked** (the kayak seat 158306856637 and the fishing pliers
   158307060803 both published 2026-09-18, adding one to each side each; re-counted that day),
   the 2 being sunglasses + neck fan, 16 watchers
   between them. The towels went at 85 and 113 impressions per 30d, which BEAT most kits, but on 0
   sales in 384 and 499 days with no supplier map that impression count is not worth the INR risk.
   NECK FAN 156815585795 RESOLVED 2026-07-29: supplier link is DEAD (the old AliExpress URL
   silently redirects to a DIFFERENT fan, so it looks alive), listing photos are scraped images of
   that exact unit, and confirmed substitutes run ~$18-19 landed against a $15.99 price. Owner
   chose KEEP LIVE, UNPROMOTED (ad 3392772440014 removed via `unpromote.py --commit`, campaign
   18 -> 17). It is the ONLY live-but-unpromoted listing, on purpose: promoted placement under
   COST_PER_SALE costs nothing but exists to raise the odds of a sale that cannot be shipped.
   If it sells, `order_prep.py` KNOWN_UNSOURCEABLE prints the contingency: ship the closest
   substitute at a ~$6-8 loss rather than take a seller-cancel defect on an 85.7% account.
   **CORRECTED 2026-09-21: THE SUPPLIER IS NOT DEAD.** The 2026-07-29
   verdict above does not reproduce. Both the canonical id 3256811604169448 and its legacy 1005
   form 1005011790484200 (which canonicalises to that SAME id, no redirect) serve a LIVE page:
   real title, 130 reviews, 4.0 stars, 2,000+ sold, and a 6-image gallery showing the same white
   twin-head neckband fan with a digital display that our listing's 9 photos show. Measured with
   perceptual hashes: NONE of the six current supplier photos is any of ours, so the photos are
   different shots, and a different shot of the same product is not a substitution.
   **THE PRICE, CORRECTED 2026-09-22, AND IT IS NOT $19.03.** Signed in as liron the page reads
   **$7.13** ("50% off $14.26"), and free shipping needs $10, so add ~$1.99 flat ship ->
   **~$9.12 landed before tax**. Against a $15.99 price whose net BEFORE goods is $13.11 that is
   roughly **$4 net, NOT the $6-8 LOSS the contingency below assumes.**
   **THE $19.03 WAS WRONG TWICE OVER AND MUST NOT BE QUOTED.** It was a LOGGED-OUT read, AND it
   came from the `price-default--original` node, which is the STRUCK-THROUGH "was" price. The
   price we pay is `price-default--current` (rendered 36px against 16px struck-through), proven
   on the DOM 2026-09-21 across the pouch, this fan and the kayak seat. Logged out, `current`
   collapses to a **$1.09** new-shopper bait on every product, so **a price read without a
   sign-in state is meaningless.** The profile is now signed in.
   **BLOCKERS BEFORE ACTING, AND THEY ARE REAL:** the supplier's options are OPAQUE NUMERIC
   CODES (1,2,3,4,5, plus "3000mAh") while our listing photos show a WHITE fan, so **which code
   is the white unit is UNRESOLVED** and must be settled by swatch before any purchase. The 50%
   is a promo that can end. And this is a PAGE price, so a CART is still the authority.
   **SO DO NOT RE-OPEN "find a supplier": the supplier is found, alive and cheap; the open
   questions are the VARIANT and the CART.**
   `supplier_check.py`'s acceptance test was re-pointed at Beach v3's pouch the same day, because
   a DEAD case that is measurably ALIVE is a false assertion rather than a safety net, and the
   FIXTURES were deliberately left untouched.
   **THE UNPROMOTED EXCEPTION IS NOT SELF-ENFORCING. It silently reverted once.** On 2026-08-02 the
   neck fan was found promoted again at 12% under a NEW ad id **4312569263014** (the deliberate
   removal on 2026-07-29 killed 3392772440014, a different id, so this was a fresh enrol, not a
   resurrection). Ruled out: `promoted_apply.py` resolves targets from listings.json only and returns
   early on an unmatched arg, and the campaign has `campaignCriterion: null` so there is no
   auto-enroll rule. Cause never identified. Removed again via
   `unpromote.py 156815585795 --commit` (campaign 18 -> 17). **So CHECK the neck fan's ad status
   whenever you touch the campaign** rather than assuming a past removal still holds. A recurrence
   means something outside this repo (a Seller Hub prompt, an eBay-side promo suggestion accepted in
   the UI) is enrolling it, and the exception needs a real guard rather than a doc note.
   Sunglasses 157162832377 KEEP. The towel END candidates are RESOLVED (both ended 2026-08-02),
   so the untracked backlog is now empty of decisions: sunglasses KEEP, neck fan KEEP-UNPROMOTED.
   **ENDING a listing auto-removed its ad both times** (campaign 20 -> 18 on the towels), so do NOT
   run `unpromote.py` as part of an end.
   See docs/strategy.md "Untracked legacy listings". Run after any listing add/end.
6. `python analytics_report.py --all --days 30` = traffic. **ALWAYS pass --all.** Without it the
   report scopes to listings.json and hides untracked listings, which on 2026-07-29 hid the
   store's BIGGEST traffic source (untracked neck fan 156815585795: 1253 impr / 170 views per 30d,
   ~4x all 14 kits combined). Read the AGE column before concluding anything: 13 of 14 kits are
   0-13 days old, so their low traffic is cold start, NOT a dead lane. See docs/strategy.md
   "Traffic reality check v2".
   **AND IT IS ONLY HALF THE TRAFFIC. THIS SCRIPT DOES NOT COUNT PROMOTED IMPRESSIONS AT ALL.**
   Measured 2026-09-15: over 08-15..09-14 it reported 1238 impressions store-wide while the
   Promoted Listings report showed a further **3219 ad impressions** over the same window and
   campaign. Every traffic conclusion in this repo before that date was drawn on roughly a
   quarter of the store's real exposure. Pull the other half with the PL report (see the
   section below). Two more quirks worth knowing: 100% of the 1238 were
   `LISTING_IMPRESSION_SEARCH_RESULTS_PAGE` and ZERO were store impressions, so this report is
   effectively the organic search half; and `LISTING_VIEWS_SOURCE_*` splits where the few views
   come from, which nothing here had ever queried.
7. `python audit_specifics.py` = item-aspect coverage, Inventory-API sourced. See the aspect trap
   below before trusting ANY aspect number, including this script's own older output.

<!-- Moved out of the root CLAUDE.md on 2026-09-24 by the second ICM restructure (docs/goal-driven-design.md, owner go 2026-09-24), VERBATIM and unedited. The entry file routes; the shelf holds the content. Nothing here was rewritten, shortened or summarised. -->

## WHAT IS DUE TODAY. Run it, do not read a list.
**`python due.py`**. It derives what the store owes from the diary every run, so it cannot
go stale the way a pinned list does. **It needs NO credentials on purpose**, so it still
answers when the environment is broken, offline, or from a phone.
**THIS SECTION DELIBERATELY CONTAINS NO LIST.** On 2026-09-22 three of seven obligations read
overdue and TWO OF THEM HAD ALREADY BEEN DONE, because the work happened and nobody ticked
the box. A diary that demands finished work teaches everyone to ignore it, and sitting in
that same list, looking identical, was one genuinely overdue item. Worse, **the 2026-10-16
stop-or-pivot readout, the single decision the freeze exists to protect, was not in the
diary at all**; it lived in prose, and `calendar.json`'s own note says "Prose does not fire".
**So a dated claim written here rots. A command does not.** If something new comes due, add
it to `product data/autonomy/calendar.json`, never to this file.

## Session start. THREE COMMANDS, IN THIS ORDER.
1. **`python due.py`** = what the store OWES today, derived fresh from the diary. Needs NO
   credentials on purpose, so it still answers when the environment is broken. Exit 10 =
   something is overdue.
2. **`python store_status.py`** = is the store HEALTHY (unshipped orders, bought orders' DELIVERY, pricing drift,
   buyer mail, and since 2026-09-23 SUPPLIERS: any part a live listing uses that read dead,
   unreadable, or not at all in 14 days). Exit 0 all clear, 10 needs attention, **1 = could NOT be determined, which
   is NOT a clean bill of health.** On 2026-09-22 this read 1 on all three lines because
   the refresh token was truncated to 5 characters of 96, and a full session's work ran on
   top of an unreadable store before anyone noticed. **Read the exit code, not the vibe.**
3. **`python verify.py`** = diffs listings.json against LIVE eBay (price, listingStatus,
   title, promoted bid, sku, groupKey) plus an offline landed-floor check, and prints the
   profit table. **Read the banner's SCOPE line rather than the words "IN SYNC".**

**`listings.json` is the source of truth for live per-listing state, NOT this file's prose.**
Prose drifts. **Every margin figure written in prose anywhere in this repo is 2.0 points too
high** (old 13.5% fee model, corrected 2026-08-03). Run verify.py for a live profit table.
Never quote a margin from prose, and never clear the 6% offers floor against one.
**A registry field that nothing writes back to and nothing verifies WILL rot silently.**
Before adding a field to listings.json, name what writes it and what checks it.
-> The full account of every check, the corrected fee model and the traps behind each one:
   **`docs/checks.md`**. Coverage in the other direction (active listings MISSING from the
   registry) is `python coverage_audit.py`; traffic is `python analytics_report.py --all
   --days 30` and **--all is not optional**.

-> Promoted Listings ad report, what it measured and the image hypothesis: **`docs/traffic.md`**.

-> Delivery estimate 28-55 days cut to 13-33, and why the item location cannot be changed: **`docs/delivery.md`**.
