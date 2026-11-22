# The daily feedback-product batch (owner decision 2026-09-24)

Before a run, `python research.py for products` (the research machine's latest answers on new products, 2026-11-22).

**PAUSED since 2026-11-18 (owner: "Yes both"). Do not run the daily search: no `scout.py daily`, no new
NEW_LISTING cards from it.** The charter's goal 3 carries `work.paused_since`, and `goals.py` reads the pause. The work
behind the sales goal is now the mask listings' place in eBay search (`docs/traffic.md`, the section of
2026-11-18; calendar `mask-search-rank-read`). It comes back only on the owner's word: take `paused_since` out of
the charter and delete this paragraph. Everything below is kept as it was for that day.

**What it is for.** About 20 sales by 2026-12-07 (the date moved from 2026-11-15 on 2026-10-19,
owner "Yes", with the target left at 20; `docs/owner-decisions.md`), because the supporting
positives age out between 2026-11-27 and 2026-12-30 (count and dates as of now: `docs/account-standing.md`; the "8 of
the 10" of 2026-10-19 is old arithmetic) and only about half of buyers leave feedback
(29 feedbacks on 56 items sold), so 20 sales is roughly the 10 new positives the badge needs. `python scorecard.py` tracks it. The rules come from the FIFTH amendment (`docs/owner-decisions.md`; live values in the charter):
**$7.00 net per sale or more at the 12% ad from 2026-11-10 (the charter's `new_product_min_net_usd`, owner "Yes, $7, Nov 10"; $3.00 until then, $1.00 until owner "yes 3$", 2026-10-13), up to 5 new listings a day, the owner approves the batch in one
reply, Claude publishes them one at a time.** Every other guardrail still binds.
**The daily work behind it** (TWELFTH amendment, 2026-09-28) is in the charter, goal 3's `work`:
a minimum of products checked a day, and a pass rate that, if it stays low for a week, means
changing where candidates come from (step 2), never the floor. `inbox.py` reports yesterday's
count against it every morning, so log every product (step 4) or it does not count.

Run by the routine `wavebreak8 daily operator` (daily 08:49 UTC, see `docs/environments.md`), or by
hand.

**`scout.py` runs steps 2 to 4 as code** (built 2026-09-28, owner "build it"; its docstring has
the method). `python scout.py daily --log` reads a candidate file given with `--candidates` first
(since 2026-10-03: last year's Christmas sellers, step 2), then eBay's best-seller list (since
2026-09-29, owner yes: the unbranded listings selling 2 or more a month in
`product data/demand_scan_*.json`, car, home, and nail and beauty first; since 2026-10-26 only rows
at $10 to $50 with shipping, those selling under 4 a month first, owner "Yes proposal"), until 5 survivors are exact photo matches or eBay's reads run low. The day's 40 is a minimum, never a stop
(owner, 2026-09-29). **Since 2026-10-04 the run never stops for having found too few (owner: "don't
stop the product research if 0 passed, or just 1, unless you ran out of API calls"):** when the
list is used up it refills itself from the next best-scoring categories and goes on, until the
day has 5 cards (cards confirmed earlier that day count) or eBay's reads run down to the reserve.
**From 2026-11-11 to 2026-12-08: ONE run a day, no second run for missing cards (owner "Yes, as shown",
2026-11-10, card 3; test T1's own rule, read that day: the older 26 listings fell to 2.0843 showings a day, under
its bar of 3.4921).** The cap of 5 cards a day stays a cap, not a target. As it ran until then:
After Claude's eye check, if fewer than 5 cards stand and reads remain, run `python scout.py daily
--log` again: it looks only for the cards still missing. It adds one rule
the owner set that day: **an eBay listing with fewer than 2 sales in the last 30 days is skipped
before any supplier work, and a skip is never counted toward the target.** Every check below is in
it; a product whose option clears them all is only a SURVIVOR. **Take the survivors in the order `python scout.py eyeorder` prints** (photo-matched first, then look-alikes by Jev's score: owner "Build all", 2026-11-02; replayed on the 441 decided cases, Jev's top 40 held 12 of the 29 passes against about 3 by chance, and as a filter it failed its bar, so it orders and never drops). Claude opens its two sheets
(`product data/scout/eye/<key>.jpg`: the eBay photo beside the option's own photo; and
`<key>_all.jpg`: every supplier picture, gallery and description, owner "yes to all 4",
2026-10-03), then `python scout.py confirm <key> --name <product-key> --title "..."` (the card,
filed under the product's own key so the card the owner approves is the card that publishes, and
the PASS line; refused while any supplier picture did not load) or
`python scout.py reject <key> <code> "what the photos show"` (the FAIL line; the code is one of
`scout.EYE_CODES`, and the command refuses anything else, so the batch log can be read by reason
and not only by pass or fail: `python scout.py reasons [days]`). `python scout.py watch`
re-reads the near misses (a photo-matched option short only of stock). The rules below stay the
rules; the code is how they are applied.

**Changed 2026-10-26 (owner "yes all 6"), read from the batch log and `scout_eye.jsonl` to that day.**
(1) An eBay listing that eBay answers is not there is ended after one day, not three: of 1,078 that
ever failed, 5 read later, and the 2nd and 3rd tries cost about 2,800 reads from 2026-10-12. An
outage or the daily limit is a failed read and is always tried again. (2) `TITLE_SKIP` carries the
brands the eye failed from 2026-10-18 (54 of 286 eye checks were brand fails). (3) A category with
0 passes in 15 checks is not read (`scout.DEAD_CHECKS`; 14 categories on that day). (4) At most 10
look-alike survivors a run go to the eye (`scout.LOOKALIKE_EYE`); one past that is SKIPPED and comes
back in 14 days. Look-alikes passed 13 of 276, same-photo ones 4 of 10. (5) Last year's Christmas
lists are not rebuilt once used up: since 2026-10-12 they passed 12 of 3,190 (0.4%), the best-seller
list 15 of 474 (3.2%). This is the answer to goal 3's "under 1 in 20" rule for that week: more of the
best-seller list, not old lists. (6) The batch log is read once a run, not once a product. With the
same yes: the list refill gets at most half the reads above the reserve, after a refill took the day
from 180 reads to 0.
**Changed 2026-10-28 (owner "yes rule change" and "allow Apple Watch band").** (1) The look-alike eye cap
(`scout.LOOKALIKE_EYE`) went from 10 to 25 a run: on 2026-10-28 about 20 look-alikes that cleared every check
were never seen, and the day gave 0 cards. Verdicts are committed as they are made, so a usage limit no
longer loses the day. (2) `scout.PART_BRANDS` adds "apple watch": a watch band may be titled "for Apple
Watch", with no Apple mark on the band. A bare "Apple" in a title stays refused.
**Changed 2026-11-01 (owner "Yes proposal", goal 3's 1 in 20 rule).** The look-alike eye cap went from 25
to 40 a run. On 2026-10-28, 10-29 and 10-30 each run stopped at the cap (25, 24 and 22 look-alikes
judged), and look-alikes passed the eye 5 of 69 after the 25 cap began. Expected about 1 more card a day
where the list reaches the cap; 2026-10-31 stopped at 11, so a short day gains nothing. Where the search
looks is unchanged: the 2026-10-26 order is read 2026-11-09. Read back 2026-11-08 (calendar
`lookalike-cap-40-readout`): the 26th to 40th look-alikes of each day (in `scout_eye.jsonl` order) back to
25 if they pass under 1 in 30.

**Changed 2026-11-08 (owner "yes 1, 2 and 3").** A product whose price rests on a listing that ships
from the US is SKIPPED before any supplier read (`scout.us_priced`, reason code [uslane]), and
best-seller rows located in the US (left in scans from before 2026-10-03) are not read. Same
calendar weeks, our listings priced against a US seller were shown a median 6.67 times a week
against 14.0 for China or Hong Kong (`docs/traffic.md`, 2026-11-08). A skip never counts toward the
40 checked. Read back: calendar `uslane-readout`.

**Changed 2026-11-09 (owner "Yes, build it").** The list refill no longer reads a listing again when
its last reading, 7 days old or less, makes a new one pointless (`demand_scan.pointless`): it
already sold 2 a month (so it is on the list from that earlier file), or it sold under 1.5 a month
on a listing 30 days old or more. New listings and near misses are still read every day. Why: the
day's refills (20, 20, 20, 15, 6, 4 and 2 categories, 87 in all) spent about 4,270 of eBay's 5,000
reads re-reading the same categories, and the day ended at 14, 21, 23, 18 and 19 products checked
(2026-11-05 to 11-09) with the reads at 0. Replayed on those 5 days with the shipped code: of about
4,022 listings read a day it skips 2,296, and it was late on 0 rows that first sell 2 a month (3.2
a day of the skipped rows cross 2 a month again, and are already on the list from an older file).
Skipping every repeat would save 3,035 but be late on 11.4 a day, 49 of 57 of them listings under
30 days old; a 60-day memory saves 110 more than 7 days. **What it does not fix:** these categories
gave 39 to 63 rows a day that first sell 2 a month at $10 to $50 from China or Hong Kong (mean
55.0), and about a third of those are skipped before a verdict, so 40 counted checks a day also
needs more places to look. That is a separate proposal to the owner. Each category's skipped count
is in its scan file as `remembered`. Read back: calendar `scan-memory-readout`.

**Changed 2026-11-09, the gift words (owner "yes").** A one-time fourth read of last year's eBay sales,
for 8 gift-for-a-person words: gifts for wife, gifts for girlfriend, gifts for boyfriend, gifts for
daughter, gifts for son, gifts for grandma, gifts for sister and anniversary gift, over one window,
2025-11-10 to 2025-12-10 (the weeks now ahead). `scout.XMAS` points at
`product data/candidates/christmas_2025_gifts2.json`, which `daily` reads first to 2026-12-05;
`christmas_2025_jewellery.json` was used up (all 540 rows in the batch log). Filed: 214 listings, none in
the batch log or an older Christmas file (wife 13, girlfriend 21, boyfriend 36, daughter 17, son 16,
grandma 48, sister 41, anniversary gift 22), from 371 sold rows and 6,065 units; 8 of 8 reads returned
rows on the window asked for. Why: counting the products that passed and clear $7.00 at a 12% ad for a
buyer at the highest tax, the jewellery file gave 2 of 94 verdicts, `christmas_2025.json` 3 of 332, and
the daily list 5 of 764 (the list since 2026-10-14). All 5 Christmas ones came from three words: "gifts
for husband" (2 of 7 verdicts), "womens bracelet gift" (2 of 21) and "gifts for dad" (1 of 17). A lead,
not proof: 5 products. Left out: "gifts for mom" (0 of 14) and "gifts for teens" (0 of 19). More
jewellery and watch categories were looked at the same day and not proposed: 12 are already on the
list, and what eBay has left is fine, vintage, handmade or repair parts. The standing rule holds: from
2026-11-20 a product from this file passes only on Expedited (a supplier of 12 days or fewer). Stop
rule, told to the owner: this is a one-time read, and if none of its products clears $7.00 no more gift
words are proposed. Read back: calendar `gift-words-2-readout` (2026-12-06). On this Windows computer
the read of "gifts for boyfriend" stopped once on a title's characters (`sold_scout.py` printing through
cp1252) and ran clean with `PYTHONUTF8=1` set.

## Each run

0. `python inbox.py` (since 2026-09-24 the one start command: store health, the goals, any card
   still waiting from an earlier day, what only the owner can do, what comes due). On exit 1,
   report which line could not be read and run `python due.py` for what is owed, then go on with
   the batch: a failed store check does not stop it (2026-10-08, after the operator skipped the
   day). Lead the report with anything it marks BEHIND or UNKNOWN.
   **No browser is needed anywhere in this batch.** `scout.py` reads eBay and AliExpress through
   their APIs, and the eye sheets are image files that Claude opens with its Read tool. "The
   browser cannot open here" is never a reason to skip the batch (the 2026-10-08 operator skipped
   it for exactly that).
1. Read `product data/batch_log.md`. **Never re-check a product already logged** unless its line
   says to re-check after a date that has passed.
2. Candidates. **SINCE 2026-09-29 (owner yes to Claude's proposal under goal 3's rule) the daily run
   reads group C's eBay best-seller list and leaves out AliExpress's feeds (group A's US-warehouse
   feed and the top-seller feed); since 2026-10-03 last year's Christmas sellers are read before the
   list, as group B (below).** To that day 14 of 275 checked products passed: the list's rows 3 of
   13, AliExpress's best-sellers and the reseller shops 6 of 139 then 0 of 51, group A 0 of 11, and
   eBay bars this account from listing US-warehouse stock without its approval
   (`docs/us-suppliers.md` section 6). The groups below stay as the record of why.
   **SINCE 2026-09-30 THE LIST ORDERS ITSELF BY RESULTS (owner: "set it up for tomorrow's run,
   but in a way that's adaptable so that if home cleaning and closet storage fails, it knows to
   pivot").** `scout.cat_scores()` scores each eBay category (passes + head start) / (checked +
   10) from its own batch log lines. Home cleaning, closet storage and, since 2026-10-02, the
   categories that week's passes came from (garden decor, hair care, measuring tools, winter sports,
   sculptures and figurines) start with the biggest head start (`scout.FOCUS_CATS`); signs, car
   parts and, since 2026-10-02, holiday decor and party supply (`LOW_CATS`) the smallest, so a
   category that keeps failing sinks below untried ones and one that passes rises. The run takes at
   most 15
   rows from a category before the next gets a turn, and prints the order it used. When the list
   is used up, the scout reads the next 20 categories by the same score itself
   (`demand_scan.py --per-cat 50 ...`) and goes on (since 2026-10-04, above).
   **SINCE 2026-10-19 EVERY FAIL CARRIES A REASON CODE, AND THE EYE'S OWN RECORD IS READ BACK
   (owner "go" to Claude's proposal under goal 3's rule).** In the 7 days to 2026-10-18 only 8 of
   233 passed (1 in 29). Of the 225 failures logged in those days about 26 were money and about
   174 were the supplier item not being the eBay item (a different design, count, size, material
   or printed message, or a brand on one side): a failure of the MATCH, which no category score
   can see, because `cat_scores` reads PASS or FAIL alone. Three changes, each fed by what a run
   already writes, so nothing has to be kept up to date by hand:
   (a) the automated FAIL writes its first failing check's own code into the line (`[net]`,
   `[pack]`, `[brand]` and the rest of `r["fails"]`), and the eye check types one of
   `scout.EYE_CODES`, which `scout.py reject` refuses to skip;
   (b) `python scout.py reasons [days]` counts those codes over the last logged days, so the two
   questions separate: where to look, and how well we match;
   (c) `python scout.py replay [n]` draws the decided cases in `product data/scout_eye.jsonl`
   again from the links that log keeps, without their verdicts, and `python scout.py replay-score
   <key>=PASS ... --judge <who>` scores an eye against the record and keeps one line per run in
   `product data/eye_replay.jsonl` (the owner wrote that log for exactly this, "Yes 9a",
   2026-10-18). It is how a cheaper or later model is proven against decided cases BEFORE it
   judges a live one. Blind only to a judge that does not read the log first; for a model called
   through `route.py` it is blind by construction.
   The same command prints the split that decides whether a look-alike is worth the eye's time:
   to 2026-10-19, products with a same-photo candidate on the sheet passed 2 of 3, look-alikes
   only 3 of 57. Three products is far too few to act on, which is why nothing was changed about
   which candidates reach the eye. Read back on 2026-11-02 (calendar `reason-codes-readout`):
   what the codes say about where the list looks, that split with a month of cases behind it, and
   the eye's agreement on its first replay.
   **SINCE 2026-10-19 A BRAND NAME IN THE SUPPLIER'S SPEC IS NOT A REASON ON ITS OWN (owner
   "Yes 3" to Claude's proposal).** 230 of the 1,823 failures logged by then read "the spec names
   a brand", about an eighth of every logged failure, and 216 of those had stock and the promo
   check already clear, so the name was the only thing known to be wrong. It is also read BEFORE
   the freight read, so not one of them was ever priced: the rule was discarding them and leaving
   no record of what it cost. 180 of the names were AliExpress seller marks (AWSTORG,
   JuanMaoJuan, Huitan), which a buyer and a rights owner never see, because nothing puts that
   field in our listing. `scout.brand_risk` now stops a product on two tests only: `TITLE_SKIP`
   knows the name, or the eBay listing the price rests on sells that same brand (its own brand
   field, or the name as a whole word in its title; under 3 letters the brand field only, because
   one of the 175 names on file is "D"). Everything else goes on to the ordinary checks, where a
   mark that can be SEEN is still the eye check's to fail, as it has been: the Pandora box by the
   name moulded inside it, a Seiko, a Dyson charger. That backstop is what makes this safe to
   loosen, and it is the only reason it is.
   Checking the list against those 175 names also found it MISSING 9 brands the blanket rule had
   been catching by accident: Bandai, BRICKPANDA, Harley Davidson, Hot Toys, KAYOU, keeppley,
   Maisto, Murata and The Ordinary are now in `TITLE_SKIP`, which skips them on eBay titles too.
   Twitch and Upwork were measured and left out on purpose: they are platforms rather than makers
   of goods, and a whole-word `twitch` would skip legitimate fishing rows ("twitch bait"). The
   eBay brand test still catches either if a listing actually sells it. Against the logged names
   the new rule stops 36 of the 228 readable rejections and passes 192 on.
   WHAT IT COSTS EVEN WHEN IT IS RIGHT: eBay and AliExpress reads. These products used to be
   dropped before the expensive checks and now reach them, at `FREIGHT_READS` of 3 each. If they
   all fail, the quota was spent to learn that. Read back on 2026-11-02 (calendar
   `reason-codes-readout`). THE STOP RULE: it goes back to a blanket fail if the eye check then
   fails more than half of what it let through as `[brand]`, or if 20 or more get through and not
   one of them passes.
   **THE ONES ALREADY REJECTED ARE RE-CHECKED FIRST (owner "Yes check them first", 2026-10-19).**
   152 logged products had failed only on a supplier-spec brand that the new rule no longer stops
   (34 more still stop on the name). All of them (159 by then) were checked and logged by 2026-11-05,
   so their file `product data/candidates/recheck.json` and the code that read it first were deleted
   that day. They counted toward the `[brand]` stop rule like any other.
   **SINCE 2026-10-25 LOOKS AND GIFT CATEGORIES ARE READ FIRST, HOUSEHOLD UTILITY LAST (owner "Yes 1 to 7
   plus drafts", 2026-10-24, idea 2, also the change goal 3's rule asked for: 17 of 542 passed in the 7
   days to 2026-10-23).** Passing the checks is not selling, and `cat_scores` reads only the first. Read
   2026-10-24 off `product data/lifecycle_status.json` (28 days): the 34 live listings bought for their look
   or as a gift (jewellery, watch, nail and hair, figurines, novelty, decor, wheel and seat covers) were
   shown 2,854 times for 309 views (10.8%) and made all 3 sales; the 33 utility listings (cleaning,
   storage, kitchen, bath, hardware, tools) 2,149 times for 84 views (3.9%) and none; the 12 from the old
   head-start categories, home cleaning and closet storage, 814 times for 26 views and none. Claude sorted
   the listings into the groups, and 3 sales is a lead, not proof. Three changes, each a preference and
   never a check: (a) `demand_scan.LOOKS_NEW` adds 24 categories none of the lists read (fashion and men's
   jewellery, watches and bands, winter hats and gloves, women's socks, hair styling, makeup brushes,
   figurines, candle holders, night lights, ornaments, key chains; IDs from eBay's Taxonomy API that day),
   and `scout.py daily` reads any of them no scan has read before it builds the list; (b) `scout.tier`
   orders the list looks first (`scout.LOOKS_CATS`, which is now `FOCUS_CATS`), the rest next,
   household utility last (`scout.UTILITY_CATS`), each part keeping the price and delivery order below;
   (c) a refill reads categories in the same tier order. Hair accessories (45220) stay gated, and
   cosmetics, eyelashes and toys were left out. Stop check 2026-11-08 (calendar `looks-first-stop-check`):
   the tier order ends if looks rows checked from 2026-10-25 pass under 1 in 40 with 100 or more checked.
   Readout 2026-11-21 (calendar `looks-first-readout`): showings, views and sales of the listings
   published from 2026-10-25, by tier.
   **SINCE 2026-10-21 THE LIST'S $25 TO $50 ROWS GO FIRST (owner "Yes", 2026-10-20, Claude's proposal
   under goal 3's rule and the profit goal).** Read 2026-10-20 over the 1,852 priced lines logged
   since 2026-09-25: passes per 100 checked and their average worst-case profit at a 2% ad were 7.3
   at $2.75 ($10 to $15), 5.4 at $4.21 ($15 to $20), 2.5 at $5.64 ($20 to $30), 4.2 at $7.27 ($30 to
   $50) and 0.7 ($50 and up, one pass), so $30 to $50 found the most profit a sale per 100 checked
   (about $30, against about $20 at $10 to $15), on only 12 passes. eBay's unbranded China and Hong
   Kong listings 30 days or older sold 1.40 a month on average at $10 to $15 and 1.12 at $30 to $50
   (3,738 listings in the demand scans). `scout.demand_items` puts rows a buyer pays
   `scout.PRICE_FIRST` ($25 to $50, price plus shipping) for ahead of the rest, each part in the
   order below. A preference, never a check: the floor and every check are unchanged. It touches the
   list only; the re-check file is still read before it (the Christmas file stopped 2026-10-21). Expected cost:
   fewer cards a day, so goal 3's count slows. Stop rule, read 2026-11-02 (calendar
   `price-first-readout`): back to the old order if the $25 to $50 rows checked from 2026-10-21 pass
   under 1 in 40.
   **SINCE 2026-10-01 SLOW SELLERS GO FIRST (owner "yes" to Claude's proposal under goal 3's
   rule).** In the 7 days to 2026-09-30 only 22 of 674 passed. Of the list's rows checked to
   2026-10-01, those whose eBay listing delivers in 10 days or more passed 5 of 74; those
   delivering faster passed 3 of 372 (the slow ones ship from China, so AliExpress has the same
   item at a cost that fits). `scout.demand_items` takes every row with `shipDays` of
   `scout.SLOW_DAYS` (10) or more first, in the category order above, then the rest as before.
   Read again 2026-10-10 (calendar `slow-sellers-readout`): from 2026-10-02 slow rows passed 20 of
   283 (7.1%), faster rows 4 of 104 (3.8%); no change.
   (A slow-delivery-rows-only rule ran on 2026-10-02 and ended the same day: `docs/history.md`.)
   **SINCE 2026-10-03 THE LIST READS ONLY SELLERS IN CHINA OR HONG KONG (owner "yes" to Claude's
   proposal under goal 3's rule).** 241 products failed 2026-09-26 to 2026-10-03 because the
   closest AliExpress option loses money at the price that sells (median price $19.89, median net
   -$8.62; only 58 within $2 of the floor): the fast sellers buy cheaper than one AliExpress order.
   Joined to their list rows, eBay sellers in China or Hong Kong passed 2 of 48 (4.2%), US sellers
   delivering in 10 days or more 7 of 165 (4.2%), US sellers delivering faster 6 of 509 (1.2%).
   `demand_scan.py` now adds eBay's `itemLocationCountry` filter for `demand_scan.LOCATIONS`
   (CN, HK); `--anywhere` reads every country again. Its stop rule was read 2026-10-07 (calendar
   `china-sellers-readout`): KEEP, 134 checked, 10 passed (7.5%), above the 2.4% bar.
   **READING DEEPER PAGES DOES NOT HELP (tested 2026-10-19, owner "yes to the deeper search",
   reverted the same morning).** The idea: the best categories looked used up, so read eBay's
   listings 101 to 500 instead of the first 100 again. The test said otherwise. The first page was
   not all checked: its unchecked rows sell under 2 a month. Auto tools and supplies read to
   listing 391 for 4 new rows selling 2 or more a month, the same 3 to 6 a day the first page
   gave (2026-10-10 to 10-18); clothes hangers gave 0 either way. The limit is how few China or
   Hong Kong listings sell 2 a month, not how deep the read goes. Do not propose it again.
   **SINCE 2026-10-21 THE SEARCH NEVER READS eBay MOTORS (owner "Yes proposal", Claude's proposal
   under goal 3's rule).** This account cannot list in the Motors tree: a publish answers 25005 and
   the Inventory API refuses EBAY_MOTORS_US (found 2026-10-03, when steering wheel covers failed to
   publish). The search went on reading it anyway: to 2026-10-21, 189 products checked in Motors
   categories gave 13 passes, every one unpublishable, against 11 passes from 385 in categories we can
   list in. Auto tools and supplies led `cat_scores` on those dead passes, so each refill steered
   toward Motors; the circuit tester carded and approved on 2026-10-21 was one. The 16 categories
   that answered 62005 to the Taxonomy API that day are `scout.MOTORS_CATS`, inside `GATED_CATS`
   (skipped in the stored scans and in every refill) and gone from `demand_scan.py`. Motors also
   produced the photo-match lead of the same day (photo-matched 1 in 12 against look-alikes 1 in 31,
   p = 0.0009): in categories we can list in it was 5 of 118 against 25 of 1,024, p = 0.19, so it is
   not a reason to change anything. Read on 2026-11-02 (calendar `motors-christmas-readout`).
   **THE CHRISTMAS READ HAS STOPPED (owner "Yes proposal", 2026-10-21): the daily run no longer
   passes `--candidates`.** The file is read right through: all 1,680 of its listings have log lines,
   332 reached a verdict (15 passed), 894 stopped answering eBay because they ended, and its failed
   reads came to 3,558 log lines. On 2026-10-21, 381 of the day's 383 "could not be read" lines were
   its rows and they used up eBay's daily reads by about 09:28 UTC, leaving 55 verdicts against 141
   and 194 the two days before. The paragraph below is the record of why it ran. Both of last
   year's windows were read for all 25 keywords, so a REFRESH means new keywords, read on the
   owner's signed-in computer (Terapeak), into a new file so the 1,680 used rows are never read
   again. 11 of the 15 passes came from jewellery and gift-for-a-person keywords (christmas gifts
   for women 3 of 33, mens bracelet gift 2 of 29, christmas jewelry 2 of 27, womens bracelet gift 2
   of 21, christmas gifts for men 2 of 15); lights, storage, car and window decorations gave none.
   **THE REFRESH (owner "Yes", 2026-10-21):** 8 keywords in that vein, queued for the owner's
   computer as desktop queue `terapeak-christmas-2025-jewellery`, into a new file,
   `product data/candidates/christmas_2025_jewellery.json`. `scout.py daily` reads that file by
   itself whenever it exists, to 2026-12-05 (`scout.XMAS`, `XMAS_END`), so the daily routine needs no
   flag for it; `sold_scout.py` skips any listing already in the batch log, so the 1,680 used rows
   cannot come back.
   **SINCE 2026-10-03, LAST YEAR'S CHRISTMAS SELLERS ARE READ FIRST (owner "Yes" to Claude's
   proposal under goal 3's rule).** The list above reads the last 30 days of sales, so it cannot
   see products that sell mainly in November and December. Terapeak keeps up to 3 years of eBay
   sales and reads only from the owner's signed-in computer (`docs/environments.md`), so a desktop
   session reads it (desktop queue `terapeak-christmas-2025`, which lists the keywords):
   `python sold_scout.py "<keyword>" --from <date> --to <date> --candidates "product
   data/candidates/christmas_2025.json" --no-jev`, first for 2025-10-04 to 2025-11-15 (the part of
   last year that matches what is left before goal 3's date), then 2025-11-16 to 2025-12-05 (the
   rest of the time a 19-day promise lands before Christmas). A read whose rows were last sold
   outside its window is a failed read and files nothing. Once that file exists, run
   `python scout.py daily --log --candidates "product data/candidates/christmas_2025.json"`: its
   listings, best sellers first, go through every check in step 3 unchanged as group B, and the
   list follows in the same run. Many of last year's listings have ended: one that eBay fails to
   read on 3 different days is skipped from then on (`scout.GONE_DAYS`, owner "fix the search",
   2026-10-12, after 511 of them cost about 1,000 reads a day). Halloween is too late to start, and branded or licensed Christmas
   items fail as before. The speed filter averages an older listing's sales over its whole life, so
   a listing that sold well last December clears it now even if it sells little in October; the
   price that sells is still read from today's listings. **Ends 2026-12-05** with group B's holiday
   clause: drop `--candidates` then. Its stop rule was read early, 2026-10-11 (calendar
   `christmas-readout`): 157 checked, 10 passed (6.4%), above 2.4%, so the source stays until
   2026-12-05.
   **Expected, to be checked against the two windows' sold counts:** most Christmas buying comes
   after 2026-11-15, so this may help the badge in December (8 positives expire 2026-11-27 to
   2026-12-30) more than the count of 20 sales by 2026-11-15. Since 2026-10-19 that count runs to
   2026-12-07 instead, so the Christmas window and the goal's own window now overlap rather than
   missing each other, which is part of why the date moved.
   **CARD 3, 2026-11-11 TO 2026-12-08: A SIBLING OF A SELLER FIRST (owner "Yes, card 3", then "Yes, as shown",
   2026-11-10; `docs/owner-decisions.md`; registered in `product data/brand_ab.json` as
   `c3-siblings-first-2026-11`).** It replaces T2's "groups first" check below, which read NOT ENOUGH LISTINGS
   on 2026-11-10 (2 listings in 14 days). Each morning BEFORE the day's one run:
   1. **Look for one sibling of a listing that has sold.** The sellers are `lifecycle.py`'s KEEP stage: today
      `funny-face-balaclava-grin`, `manicure_set_18pc_green` and `steering-wheel-cover-38cm-grey`. A sibling is
      the same kind of item from the same supplier (the same AliExpress item or store in the seller's product
      file): another face or pack of the balaclava, another colour or size of the steering wheel cover, another
      manicure set. Take the sellers in turn, one a day.
   2. **Check it the usual way:** find an eBay listing that sells it (2 or more in 30 days, the speed rule) and
      run `python scout.py item <eBay id> --log`. A design, size or colour that the US-located sellers in the
      first 20 search results do not offer goes first (the 2026-11-01 preference, kept).
   3. **At most 1 sibling card a day,** and it counts in the day's 5. The $7.00 floor and every check in step 3
      are unchanged and never loosened for a sibling. A single mask at $18.00 makes $3.47 at worst, so most
      siblings that pass will be packs.
   4. **Never a copy of a live listing.** `dedupe.py` must pass, and a sibling that differs from a live listing
      only by an option a buyer would expect to pick (a colour of the same cover) is not built as a second
      listing: eBay's duplicate rule, and a policy hit on this account is terminal. Note it for the owner
      instead.
   5. **No sibling after about 15 minutes of looking:** write "no sibling today" with the seller's key in
      `product data/batch_log.md` and go on to the normal run. Some days there is none.
   **THE FIXES ARE HELD TO 2026-12-01 (owner "Yes, hold them", 2026-11-10):** 11 of the 13 listings due are
   in test t5 (`t5-page-gaps-2026-11`), which is judged on showings to 2026-11-30, so no title, photo or price
   fix goes on a t5 listing before its read (calendar `card3-fix-order`, due that day, names them in order).
   Only `door_draft_stopper_36in_black` and `ocean-wave-projector-usb` are outside t5; their title cards are
   calendar `card3-free-fixes`. The order below applies from the read on.
   **Fixes, the same 28 days:** a listing whose selling rival ships from China or Hong Kong gets its fix step
   before one whose rival ships from the United States (rival's country: `t.country` in
   `product data/diagnosis/2026-11-08/twins.json`, or `python twin_gap.py` for a newer listing). The 13 due on
   2026-11-10, in order: `travel-underwear-bag-yellow`, `fan-blade-puller-kit`, `ac-service-port-caps-brass-pair`, `heated-steering-wheel-cover-12v-black`, `false-nail-tips-coffin-xxl-504pc`, `o-ring-assortment-270pc-green`, `iron-powder-rust-remover-100ml` (China, the last one Hong Kong); then
   `heart-bracelet-braided-red`, `cross-leather-bracelet-gold`, `ocean-wave-projector-usb`, `christmas-table-runner-poinsettia-150cm`, `meat-scraper-fat-trimmer-2pc`, `door_draft_stopper_36in_black` (US, the last one unknown). Each fix still needs what its dial
   says. Read on 2026-12-08 with the $7.00 floor read (calendar `floor-7-readout`).
   **TESTS T1 AND T2, 2026-10-14 TO 2026-10-27, BOTH READ 2026-11-10 AS NOT ENOUGH LISTINGS (outcomes in
   `product data/brand_ab.json`); T2's check below ended that day.** (owner "Yes 1 to 6", 2026-10-12; registered in
   `product data/brand_ab.json` as `t1-five-a-day-2026-10` and `t2-sold-groups-first-2026-10`).**
   T1: no day is skipped, and the search runs again for missing cards while eBay reads remain, up
   to 5 cards a day; nothing else changes. T2: each morning BEFORE the normal run, check the rows
   whose title names balaclava, ski mask, manicure, pedicure, nail or steering wheel cover first
   (steering wheel cover added 2026-11-01, owner "Yes 1 to 3": it sold at $31.59 on 2026-10-17;
   the T2 read must count it as a change made mid-test), one at a time
   (`python scout.py item <eBay id> --log`). Among those rows, a design, size or colour that the
   US-located sellers in the first 20 search results do not offer goes first (owner, same day:
   in 4 searches read 2026-11-01, 16 to 19 of the top 20 were US-located and usually cheaper; the
   balaclava's toothless grin face is one the top US sellers do not sell). A preference, never a
   check. Then fresh rows from `python demand_scan.py --per-cat
   100 36259 47945 260764 260772` (62175 Hats & Headwear is not in its list). Passing cards join
   the day's 5. No card is a Halloween product or names Halloween. The floor and every check
   in step 3 are unchanged, and are never loosened to fill T2. New product files carry 2 units, not
   3 (decision 4, `_templates/product.json`). If the batch's pass rate falls under 1 in 20 over 7
   days, stop checking T2's groups first that day.
   **The order is a PREFERENCE, never a check** (owner "apply it", 2026-09-25): a
   product from a later group still passes if it clears every check in step 3.
   - **Group B, first:** a category where a seller shipping from OUTSIDE the US already sells
     (`lane_deep.read_lane`: `nonUSSelling` of 1 or more), or a holiday item people buy ahead of
     time (gifts, decorations, lights), the latter only until 2026-12-05, when a 19-day promise
     stops landing before Christmas.
   - **Group C, next, everything else,** in the old order: the 2026-09-24 near-misses in
     `docs/lanes.md` that failed 20% but might clear the floor (judged then against $1 at a 2% ad;
     the floor is the charter's `new_product_min_net_usd`); winners in
     `product data/demand_scan_2026-09-24.json` not yet in the log; new eBay categories not yet
     read (`demand_scan.py`).
   - **Group A, last since 2026-10-02 (owner "yes, all three", `docs/owner-decisions.md`):** a
     product with a US-warehouse option in stock (20 or more units), whatever its category
     (`aliexpress_api.product`: a variant whose "Ships From" is the United States). 0 of 82 such
     options passed 2026-09-25 to 2026-10-02: the US-warehouse cost sat at or above the eBay
     price. `scout.rank` now puts profit before the US warehouse. Titles naming disc sets or a
     brand are skipped before any check (`scout.TITLE_SKIP`).
   (Why the old order put group A first: `docs/history.md`.)
3. Every candidate gets ALL of these checks. Each one exists because it caught a bad product on
   2026-09-24 (detail in `docs/lanes.md` from "DEMAND FIRST" on):
   - **The eBay lane read as the product actually is** (n=20), photo-matched to the sellers. Read
     `sold` beside listing age: a 2-day-old listing with 1 sale is not a 15-a-month seller.
     **A good look-alike passes the eye check (owner "Loosen a little so good look-alikes pass",
     2026-09-30):** the same kind of product, the same count, about the same size (within 10%),
     and every main part the eBay listing shows, with no brand on it. Color, finish or styling
     may differ. Its card already says "look-alike" in the summary, and the owner message says
     so plainly, so the owner decides each one. It still fails if it is a different item, a
     different count or size, a brand, or is missing a part the eBay listing includes.
   - **The price that actually sells for THIS product**, not the median of look-alikes.
     **SINCE 2026-10-04, THE CARD IS PRICED JUST UNDER IT (owner "Yes 1 and 2", for goal 3):**
     $0.50 under the cheapest identical listing, or only as far under it as still nets the floor for a
     buyer at the highest US tax at the card's ad, never above it (`scout.undercut`, the default in
     `scout.py confirm`). The floor is unchanged by it. Why: views are the bottleneck (1,957 showings
     and 112 views across 43 listings in the 14 days to 2026-10-02, 1 sale), and a lower price than
     the identical listing helps both eBay's ranking and the buyer's choice.
   - **AliExpress search WITHOUT `sortBy` orders** (it hides relevant items), then the exact
     variant through `aliexpress.ds.product.get`, **the option's OWN photo** (the cheap option is
     often a different item), freight for that variant, and stock of 20+ on it (say so if less).
     **Not a one-per-buyer promo price:** the read prints "ONE-PER-BUYER PROMO" beside one (the
     neck pillow's $5.94, 2026-09-24). It is not the cost of the second order, so it does not pass.
   - **The supplier's spec field over its gallery** for any rating or size. Two "IP65" lights
     were ip44 in the spec. Claim only what the spec shows.
     **When the spec gives no size (owner "yes to all 4", 2026-10-03):** the supplier's own written
     description counts. A size shown only in a picture counts only if the description or another
     picture agrees and nothing in the record contradicts it. If there is neither, the size cannot
     be checked and the product does not pass.
   - **At least one real photo or video of the item**: a product whose supplier pictures are all
     computer-made does not pass (the charter's NEW_LISTING dial, owner "yes 8b", 2026-10-18).
   - **Nothing that is a brand, trademark or licence** (never "Rummikub"), no weapon parts,
     brand-compatible batteries, food, live plants or anything the listing would overclaim.
     **Except a part that fits a named brand (owner "yes both", 2026-10-26):** it passes when it
     carries no brand name, logo or look of its own, the supplier names the same models it fits as
     the eBay listing, and the title says "for", "fits" or "compatible with" before the brand
     (`scout.PART_BRANDS`; `confirm` refuses the brand on its own). Never batteries or battery
     adapters, wall chargers, jewelry, clothing or fashion accessories, or a car part named by model.
   - **A count mismatch on the same item is priced again before it fails (owner "yes both",
     2026-10-26):** when eBay sells a pack and the supplier's option is fewer of the same item, run
     `python scout.py recount <key> [--pick N]` before `reject ... pack`. It goes on only if an eBay
     listing of the option's own photo sells 2+ in 30 days and the floor clears at its price; then
     the new survivor is eye-checked and confirmed as usual, titled with the supplier's count.
     **A brand name in the SUPPLIER'S spec field is judged by `scout.brand_risk`, not by being
     there** (owner "Yes 3", 2026-10-19): it stops the product only when `scout.TITLE_SKIP` knows
     the name, or the eBay listing the price rests on sells that same brand. The name is printed
     on the log line of every option that carries one, and a mark that can be SEEN is still the
     eye check's to fail.
   - **Cost = item + freight, before sales tax.** The buyer's tax is not known until an order
     comes in (AliExpress taxes the parcel by where it goes, and it goes to the buyer), so it is
     not guessed. It is set to the worst case, the charter's `buyer_tax_ceiling` (since
     2026-09-24, owner go; it replaced a 7.5% estimate that was right for one Florida address).
   - **Profit = `charter.new_product_net(price, cost, ad)`.** That tax is added to the cost AND
     to eBay's fee basis (eBay charges its fee and the ad on price plus the buyer's tax), with
     the fee rates from `list.fees_basis()`. It must be **$3.00 or more at the proposed ad for a
     buyer at the highest US tax** (the charter's `new_product_min_net_usd`, raised from $1.00 by the
     owner's "yes 3$", 2026-10-13: 30 of the 58 products that passed 2026-09-25 to 2026-10-13 cleared
     $3.00 at a 2% ad; live listings are not judged by it). Show the no-tax best case beside it (`tax=0`). **Since
     2026-10-14 a card goes at 12% (the charter's `new_product_default_ad`) wherever its worst case
     still nets the floor at the card's price, else at 2%** (owner "go 12%", 2026-10-13, decision 2 of
     2026-10-12, after the ad test below). `scout.card_ad` picks it; `scout.py confirm` with no
     `--ad` uses it. Show 2% and 12% both. Was: propose 2% unless there is a reason.
   - **The 12% against 2% ad test is closed** (read 2026-10-13: 12% won by its rule, a lead, not a
     finding; results in `product data/brand_ab.json`). How it ran: `docs/history.md`.
   - **Delivery:** the supplier's own MAX days for the variant sold, from the freight read. It goes
     in the builder as `SUPPLIER_MAX_DAYS` and decides the shipping (since 2026-09-25, owner "build
     it"): `shipping_policy_apply.policy_for` picks Expedited, which buyers are shown as up to 15
     days (read 2026-10-07, `SHOWN_LATEST`, `docs/delivery.md`), when max + 2 days to buy + 1 day
     margin fits (2 from 2026-10-07, owner: "Up to 11 days (2 spare)"; 1 since 2026-11-03, owner: "Just cut
     one spare day"), so a supplier of 12 days or fewer; 13 or 14 days go on Expedited 5d (17 days), else
     Standard (up to 32 days). A supplier slower than that
     fails. Write the max days in the log line.
     **SINCE 2026-10-03, AN OPTION THAT FITS EXPEDITED IS FAVOURED (owner chose "12 days or fewer"
     after
     Claude's read that eBay shows the listings too rarely: 1,957 showings and 112 views across 43
     listings in the 14 days to 2026-10-02, 1 sale; since Expedited shrank, that means 11 days or
     fewer, `docs/delivery.md`).**
     **FROM 2026-11-20, A CHRISTMAS PRODUCT PASSES ONLY ON EXPEDITED (owner, 2026-10-11: "Yes, only
     fast-shipping gifts after November 20").** A product from last year's Christmas sellers (the
     `--candidates` file, whose rows say "Terapeak") needs a supplier that fits Expedited, because
     Standard shows buyers up to 29 days: a sale after about 2026-11-26 would not land before
     Christmas, while Expedited (up to 15 days) covers sales to about 2026-12-10. Every other
     product is unchanged. In code: `scout.CHRISTMAS_FAST_FROM` and `scout.fast_only`.
     **SINCE 2026-10-04, A SUPPLIER VIDEO IS FAVOURED NEXT (owner "Yes", after Claude's read that
     only 4 of 32 live products had a supplier clip that shows what ships, and a Reel needs one
     while every other product gets a carousel).** Also a preference, never a check: `scout.rank`
     puts an option whose supplier has a video clip after the delivery promise and before profit,
     and when more than 5 products pass in a day, after the Expedited ones, those with a clip
     become cards first. A clip is only a candidate: at confirm, look at its frames and record in
     the product file's `supplierVideo` whether it shows exactly what ships (`docs/video.md`). The
     profit floor and every check are unchanged.
   Anything that cannot be evaluated does not pass.
4. **Log every product checked**, pass or fail, one line each, in `product data/batch_log.md`:
   date, product, supplier id and option, price that sells, cost before tax, profit (worst to best
   case), verdict and reason, then (since 2026-09-25) the candidate group (A, B or C) and the
   supplier's max delivery days. Since 2026-10-19 a FAIL's reason opens with its code in square
   brackets, written by the check that failed or typed from `scout.EYE_CODES` by the eye.
5. **Record each pass as a card**, so the owner's yes can be checked later (since 2026-09-24):
   `python tickets.py propose NEW_LISTING <key> price=<p> cost=<c> ad=<a> title="<title>"
   --summary "<supplier id and option, delivery, stock>"`. It refuses a card under the floor
   and a sixth card in one day, both read from the charter, and a title over eBay's 80
   characters. `scout.py confirm` also refuses a title with a brand, or a material the
   supplier's spec and description do not show (owner "Yes 1 to 3", 2026-10-28: 47 of 127 cards
   had been voided, 33 after the yes). **`scout.py confirm` also stops a card whose title, or the eBay
   listing's, looks like a live listing's** (owner "Yes, fix it", 2026-11-09, after card 3958b965 was the
   toothless grin balaclava we already sell, from another supplier; the gold French watch of 2026-10-19
   was the same miss). It writes `product data/scout/eye/<key>_live.jpg` with both photos side by side.
   The same item, print or design: `python scout.py reject <key> duplicate "<why>"`. Different: run
   confirm again with `--differs "<what differs, as seen>"`, which goes into the card the owner reads.
   **`scout.py confirm` also stops once when the title lacks a word that at least half of the rival
   titles carry** (owner "Yes, build it", 2026-11-10; `lifecycle.rival_gap`). It reads eBay's first 60
   results for the first 3 main words of the listing the price rests on (one eBay read), counts each
   different title once, and names the words with their counts. Add the ones that are true of this item
   and that the supplier record backs, and run confirm again; to keep the title, add `--title-ok` and
   name the words left out in the card's message to the owner. A preference, never a check: if the
   search fails it says so and goes on. Why: the balaclava's title lacked "old", "man" and "realistic",
   which 16 to 17 of 27 different rival titles carry (`docs/balaclava-research-2026-11-09.md`), and
   nothing compared a title with its rivals'. Its limit, seen the same day: the rivals are whoever eBay
   ranks for those 3 words, so the closet hanger ("Tier Space Saving") was told "shoe" and "organizer",
   another product's words. The same reading is kept each week for every live listing shown under 100
   times in 28 days, and `python lifecycle.py` prints it beside a listing whose title fix is due.
   Read back: calendar `title-words-readout` (2026-12-08).
   **Show up to 5 passes in ONE message**:
   since 2026-09-24 that message is `python inbox.py --owner`, sent unchanged, which already
   numbers the cards and prints each one's title, price, cost, ad and net. Add after it, per card,
   what it cannot know: the supplier's option photo, the
   proposed title, price, cost before tax, profit at 2% and at 12% (worst and best
   case), the ad %, the
   supplier link with its rating and sales, delivery estimate, stock, and the honesty bans the
   copy must keep. **Zero passes is a valid answer**: say so, and say what was checked.
6. Commit ONLY `product data/batch_log.md`, `product data/autonomy/tickets.jsonl`,
   `product data/scout_seen.jsonl`, `product data/scout_eye.jsonl`, `product data/ebay_reads.jsonl` (what each run
   spent of eBay's 5,000 reads a day, written by `scout.py` since 2026-11-10; `python scout.py reads`) (and
   `product data/eye_replay.jsonl` when a replay ran) and the day's
   `product data/demand_scan_*.json` to master and push. The seen list is what stops tomorrow re-reading today's products (a cloud session starts
   fresh), and `cat_scores` needs the scans to credit each verdict to its category; the 2026-10-09
   run left both behind. **Commit and push these files after every card and after every batch of
   eye verdicts, not once at the end** (since 2026-10-26): the 2026-10-24 and 2026-10-25 runs
   stopped on the Claude usage limit before their one commit, and each lost its whole day of
   research and the eBay reads it spent.
7. **Wait for the owner's reply.** It names the approved cards. Record each yes in the owner's own
   words: `python tickets.py approve <card> --quote "<the reply>"` (commit and push the ledger).
   Publish each ONE AT A TIME as a product file, never a new builder script (owner, 2026-09-28):
   `python products.py new <key>` with the card's key (the product's own key since 2026-10-03, so
   no re-keying), fill every `REPLACE-ME` from the card and
   the research, **and first run `python review_watch.py item <supplier item id>`** (owner, 2026-11-03,
   `docs/marketing/buyer-words.md`): every worry it marks ANSWER IT is answered in the copy or a photo
   from the record (a size in inches for "smaller than expected", the band or fit numbers for "fit"),
   or, when the record cannot answer it, named in the card's message to the owner, `python products.py build <key>` (dry run), then `--commit`. **5 to 6 photos**
   (owner, 2026-09-30; the build refuses fewer than 5): the product photo, what is in the pack,
   size, in use, and supplier photos that pass the honesty record (no colour, part or count we
   do not ship, no watermark). **The first photo fills its square** (owner "Yes 1 to 3",
   2026-10-19, for photos composed from 2026-10-28, after T1 and T2's publishing window): never a
   photograph padded with bars to make it square. Crop it to the square around the product, or use
   a product shot on a plain background, which may rightly leave plain space around a long or thin
   product. Checked by eye on 2026-10-19 across all 61 live singles: only the gold watch broke it
   (calendar `watch-hero-crop`). No automatic check, because a bar detector tried that day misread
   3 of the 4 photos it flagged (the drill gauge, the o-ring box and the tool roll are product
   shots whose straight edges fooled it). **Copy order** (owner "Yes 1 to 4", 2026-10-12): the description follows
   `_descriptionNote` in `_templates/product.json` (what the buyer gets first, then how it works, in the pack,
   before you buy, the returns line word for word (owner "Yes all", 2026-10-27: "Not happy within 30 days? Full
   refund, and we cover return shipping."; `products.py check` and `build` refuse a new record without it), and the
   store line once checked), and the value card's big headline says what the buyer gets
   while the product name goes in its small line. **Every item specific eBay recommends for the category** (owner,
   2026-10-02; the build lists the ones missing): set it when the supplier record or live comps
   prove the value, else name it in `listing.aspectsSkipped` with why. Never invent one. The commit writes
   the `listings.json` and `fulfillment.json` entries itself. Then promote at the approved ad %,
   `volume_pricing_apply.py` (dry run first), `verify.py`, `order_path_audit.py` and
   `python products.py check <key>`, then `python footage.py <key>` (owner, 2026-11-02: every real
   video and buyer photo of every product is gathered into the footage library, `docs/video.md`).
   After publish the build reads the dates buyers are
   shown (`SHIPPING CHECK`) and stops if the latest one is sooner than real delivery. **The go
   covers exactly what the card showed.** A
   different price, title or supplier needs a new go, and `products.py build --commit` enforces it:
   it stops before any write unless the approved card matches price, title, cost before tax and ad
   exactly, and uses the card up once the listing is live. The supplier is in the card's summary,
   which the owner sees but the code does not check, so compare it by eye.

## Stop conditions
- eBay Browse answers 429 (daily limit): stop reading, report what was done, and log it.
- Never more than 5 cards in a day, and never a product that is already live.
- Nothing here buys anything or accepts any terms.
