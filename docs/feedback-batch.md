# The daily feedback-product batch (owner decision 2026-09-24)

**What it is for.** About 20 sales by 2026-11-15, because 8 of the 10 supporting positives age out
between 2026-11-27 and 2026-12-30 and only about half of buyers leave feedback (29 feedbacks on 56
items sold). `python scorecard.py` tracks it. The rules come from the FIFTH amendment (`docs/owner-decisions.md`; live values in the charter):
**$3.00 net per sale or more (the charter's `new_product_min_net_usd`; $1.00 until owner "yes 3$", 2026-10-13), up to 5 new listings a day, the owner approves the batch in one
reply, Claude publishes them one at a time.** Every other guardrail still binds.
**The daily work behind it** (TWELFTH amendment, 2026-09-28) is in the charter, goal 3's `work`:
a minimum of products checked a day, and a pass rate that, if it stays low for a week, means
changing where candidates come from (step 2), never the floor. `inbox.py` reports yesterday's
count against it every morning, so log every product (step 4) or it does not count.

Run by the routine `wavebreak8 daily listing batch` (see `docs/environments.md`), or by hand.

**`scout.py` runs steps 2 to 4 as code** (built 2026-09-28, owner "build it"; its docstring has
the method). `python scout.py daily --log` reads a candidate file given with `--candidates` first
(since 2026-10-03: last year's Christmas sellers, step 2), then eBay's best-seller list (since
2026-09-29, owner yes: the unbranded listings selling 2 or more a month in
`product data/demand_scan_*.json`, car, home, and nail and beauty first), until 5 survivors are exact photo matches or eBay's reads run low. The day's 40 is a minimum, never a stop
(owner, 2026-09-29). **Since 2026-10-04 the run never stops for having found too few (owner: "don't
stop the product research if 0 passed, or just 1, unless you ran out of API calls"):** when the
list is used up it refills itself from the next best-scoring categories and goes on, until the
day has 5 cards (cards confirmed earlier that day count) or eBay's reads run down to the reserve.
After Claude's eye check, if fewer than 5 cards stand and reads remain, run `python scout.py daily
--log` again: it looks only for the cards still missing. It adds one rule
the owner set that day: **an eBay listing with fewer than 2 sales in the last 30 days is skipped
before any supplier work, and a skip is never counted toward the target.** Every check below is in
it; a product whose option clears them all is only a SURVIVOR. Claude opens its two sheets
(`product data/scout/eye/<key>.jpg`: the eBay photo beside the option's own photo; and
`<key>_all.jpg`: every supplier picture, gallery and description, owner "yes to all 4",
2026-10-03), then `python scout.py confirm <key> --name <product-key> --title "..."` (the card,
filed under the product's own key so the card the owner approves is the card that publishes, and
the PASS line; refused while any supplier picture did not load) or
`python scout.py reject <key> "what the photos show"` (the FAIL line). `python scout.py watch`
re-reads the near misses (a photo-matched option short only of stock). The rules below stay the
rules; the code is how they are applied.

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
2. Candidates. **SINCE 2026-09-29 (owner yes to Claude's proposal under goal 3's rule) the daily
   run reads group C's eBay best-seller list first and leaves out groups A and B and AliExpress's
   top-seller feed.** To that day 14 of 275 checked products passed: the list's rows 3 of 13,
   AliExpress's best-sellers and the reseller shops 6 of 139 then 0 of 51, group A 0 of 11, and
   eBay bars this account from listing US-warehouse stock without its approval
   (`docs/us-suppliers.md` section 6). The groups below stay as the record of why.
   **SINCE 2026-09-30 THE LIST ORDERS ITSELF BY RESULTS (owner: "set it up for tomorrow's run,
   but in a way that's adaptable so that if home cleaning and closet storage fails, it knows to
   pivot").** `scout.cat_scores()` scores each eBay category (passes + head start) / (checked +
   10) from its own batch log lines. Home cleaning and closet storage (`scout.FOCUS_CATS`) start
   with the biggest head start, signs and car parts (`LOW_CATS`) the smallest, so a category that
   keeps failing sinks below untried ones and one that passes rises. The run takes at most 15
   rows from a category before the next gets a turn, and prints the order it used. When the list
   is used up, the scout reads the next 20 categories by the same score itself
   (`demand_scan.py --per-cat 50 ...`) and goes on (since 2026-10-04, above).
   **SINCE 2026-10-01 SLOW SELLERS GO FIRST (owner "yes" to Claude's proposal under goal 3's
   rule).** In the 7 days to 2026-09-30 only 22 of 674 passed. Of the list's rows checked to
   2026-10-01, those whose eBay listing delivers in 10 days or more passed 5 of 74; those
   delivering faster passed 3 of 372 (the slow ones ship from China, so AliExpress has the same
   item at a cost that fits). `scout.demand_items` takes every row with `shipDays` of
   `scout.SLOW_DAYS` (10) or more first, in the category order above, then the rest as before.
   5 of 74 is a small sample: calendar `slow-sellers-readout` reads it again on 2026-10-08.
   **SINCE 2026-10-02 SLOW-DELIVERY ROWS ONLY (owner "Yes, run it now" to Claude's proposal under
   goal 3's rule).** 2026-09-29 to 2026-10-02 the slow rows passed 6 of 90, the faster rows 3 of
   469; on 2026-10-01 the slow rows ran out after 22 and the run checked 140 faster rows for 0
   passes. `scout.demand_items` now yields only rows with `shipDays` of `SLOW_DAYS` or more. When
   they run out, scan deeper with `python demand_scan.py --per-cat 100 <cats>`, the categories
   where slow rows cluster first (party supply 16086 and holiday decor 170090: 17 and 14 of 25),
   never faster rows. All 6 passes were US-located sellers with long delivery; China-located rows
   passed 0 of 10, so the filter is the delivery promise, not the country. The day's 40 can fall
   short when slow rows run out, and a deep scan uses eBay's 5,000 daily reads. The 2026-10-08
   readout reads this too. **ENDED THE SAME DAY (owner, 2026-10-02: "Just find profitable listings that
   we can deliver on time"):** the slow-only run found 1 pass in 84 (the slow rows in party, holiday
   and sign categories were mostly branded or licensed copies) and the everyday categories held
   only 4 slow rows in 960 read. Back to slow rows FIRST, then the faster ones; the test of a
   product is the $1.00 floor and on-time delivery, both already checked in step 3.
   **SINCE 2026-10-03 THE LIST READS ONLY SELLERS IN CHINA OR HONG KONG (owner "yes" to Claude's
   proposal under goal 3's rule).** 241 products failed 2026-09-26 to 2026-10-03 because the
   closest AliExpress option loses money at the price that sells (median price $19.89, median net
   -$8.62; only 58 within $2 of the floor): the fast sellers buy cheaper than one AliExpress order.
   Joined to their list rows, eBay sellers in China or Hong Kong passed 2 of 48 (4.2%), US sellers
   delivering in 10 days or more 7 of 165 (4.2%), US sellers delivering faster 6 of 509 (1.2%).
   `demand_scan.py` now adds eBay's `itemLocationCountry` filter for `demand_scan.LOCATIONS`
   (CN, HK); `--anywhere` reads every country again. **Stop rule:** if the rows read this way do
   not beat 2.4% (the week to 2026-10-02) after 100 products checked, go back and tell the owner
   (calendar `china-sellers-readout`). 48 is a small sample.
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
   clause: drop `--candidates` then. **Stop rule:** if 100 of these products are checked and the
   pass rate is not above 2.4%, stop and tell the owner (calendar `christmas-readout`).
   **Expected, to be checked against the two windows' sold counts:** most Christmas buying comes
   after 2026-11-15, so this may help the badge in December (8 positives expire 2026-11-27 to
   2026-12-30) more than the count of 20 sales by 2026-11-15.
   **TESTS T1 AND T2, 2026-10-14 TO 2026-10-27 (owner "Yes 1 to 6", 2026-10-12; registered in
   `product data/brand_ab.json` as `t1-five-a-day-2026-10` and `t2-sold-groups-first-2026-10`).**
   T1: no day is skipped, and the search runs again for missing cards while eBay reads remain, up
   to 5 cards a day; nothing else changes. T2: each morning BEFORE the normal run, check the rows
   whose title names balaclava, ski mask, manicure, pedicure or nail first, one at a time
   (`python scout.py item <eBay id> --log`), then fresh rows from `python demand_scan.py --per-cat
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
     `docs/lanes.md` that failed 20% but may clear $1 at a 2% ad; winners in
     `product data/demand_scan_2026-09-24.json` not yet in the log; new eBay categories not yet
     read (`demand_scan.py`).
   - **Group A, last since 2026-10-02 (owner "yes, all three", `docs/owner-decisions.md`):** a
     product with a US-warehouse option in stock (20 or more units), whatever its category
     (`aliexpress_api.product`: a variant whose "Ships From" is the United States). 0 of 82 such
     options passed 2026-09-25 to 2026-10-02: the US-warehouse cost sat at or above the eBay
     price. `scout.rank` now puts profit before the US warehouse. Titles naming disc sets or a
     brand are skipped before any check (`scout.TITLE_SKIP`).
   Why (written for the old order, A first): winning sellers mostly deliver in 4 to 9 days from the US, so where only they sell our
   later date loses; where slow shippers already sell, it matters less. The 2026-10-09 read of the
   groups against each other (calendar `candidate-groups-readout`) was settled early, 2026-09-29.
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
   - **Nothing that is a brand, trademark or licence** (never "Rummikub"), no weapon parts,
     brand-compatible batteries, food, live plants or anything the listing would overclaim.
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
   - **AD TEST, ENDED: read 2026-10-13, 12% won by its rule** (2.9401 times the 2% arm's search
     impressions per listing-day, 6.4576 against 2.1964; 0 sales in both arms). A lead, not a
     finding: the window cleaner carried 236 of the 12% arm's 381 impressions (without it, 1.4046),
     the four bracelets showed no lift, and eBay's all-pages impression total put 12% at 0.8667
     times 2%. Results in `product data/brand_ab.json`. The text below is the record of how it ran.
     **AD TEST, cards proposed 2026-09-30 to 2026-10-06 (owner "yes, test ads on tomorrow's
     cards", 2026-09-29; `product data/brand_ab.json` `ebay-ad-rate-new-singles-2026-09`; read early, on 2026-10-13: moved from 2026-11-04 to 2026-10-18, owner "Yes 1 and 2", 2026-10-04, because a 2026-11-04 read is too late for goal 3, then to 2026-10-13, owner "Yes all", 2026-10-10; calendar `ad-test-early-readout`).** A pass
     whose profit at 12% is still $1.00 or more for the highest-tax buyer is IN the test; the
     in-test cards alternate by the order they are proposed, across days, starting with 12%
     (`python scout.py confirm <key> --name <product-key> --title "..." --ad 0.12`), then 2%, then 12%. A pass under
     $1.00 at 12% goes at 2% and is OUT of the test. Say in the owner message which cards are
     12% test, 2% test, or out. Never change the ad on a listing after it is live.
   - **Delivery:** the supplier's own MAX days for the variant sold, from the freight read. It goes
     in the builder as `SUPPLIER_MAX_DAYS` and decides the shipping (since 2026-09-25, owner "build
     it"): `shipping_policy_apply.policy_for` picks Expedited, which buyers are shown as up to 17
     days since 2026-09-29 (`docs/delivery.md`), when max + 2 days to buy + 2 days margin fits (3 until 2026-10-07, owner: "Up to 11 days (2 spare)"), so
     a supplier of 11 days or fewer (Expedited reads 15 days on 2026-10-07, `docs/delivery.md`), else Standard (up to 32 days). A supplier slower than that
     fails. Write the max days in the log line.
     **SINCE 2026-10-03, 12 DAYS OR FEWER IS FAVOURED (owner chose "12 days or fewer" after
     Claude's read that eBay shows the listings too rarely: 1,957 showings and 112 views across 43
     listings in the 14 days to 2026-10-02, 1 sale).** A preference, never a check: when a supplier
     quotes a freight option that fits Expedited and the option still nets the floor with
     it, `scout.add_freight` takes it over a cheaper, slower one; `scout.rank` puts an option on
     Expedited ahead of a slower one after the photo evidence and before profit; and when more
     than 5 products pass in a day, the ones on Expedited become cards first. A slower supplier
     still passes if it clears every check.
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
   supplier's max delivery days.
5. **Record each pass as a card**, so the owner's yes can be checked later (since 2026-09-24):
   `python tickets.py propose NEW_LISTING <key> price=<p> cost=<c> ad=<a> title="<title>"
   --summary "<supplier id and option, delivery, stock>"`. It refuses a card under the floor
   and a sixth card in one day, both read from the charter. **Show up to 5 passes in ONE message**:
   since 2026-09-24 that message is `python inbox.py --owner`, sent unchanged, which already
   numbers the cards and prints each one's title, price, cost, ad and net. Add after it, per card,
   what it cannot know: the supplier's option photo, the
   proposed title, price, cost before tax, profit at 2% and at 12% (worst and best
   case), the ad %, the
   supplier link with its rating and sales, delivery estimate, stock, and the honesty bans the
   copy must keep. **Zero passes is a valid answer**: say so, and say what was checked.
6. Commit ONLY `product data/batch_log.md`, `product data/autonomy/tickets.jsonl`,
   `product data/scout_seen.jsonl` and the day's `product data/demand_scan_*.json` to master and
   push. The seen list is what stops tomorrow re-reading today's products (a cloud session starts
   fresh), and `cat_scores` needs the scans to credit each verdict to its category; the 2026-10-09
   run left both behind.
7. **Wait for the owner's reply.** It names the approved cards. Record each yes in the owner's own
   words: `python tickets.py approve <card> --quote "<the reply>"` (commit and push the ledger).
   Publish each ONE AT A TIME as a product file, never a new builder script (owner, 2026-09-28):
   `python products.py new <key>` with the card's key (the product's own key since 2026-10-03, so
   no re-keying), fill every `REPLACE-ME` from the card and
   the research, `python products.py build <key>` (dry run), then `--commit`. **5 to 6 photos**
   (owner, 2026-09-30; the build refuses fewer than 5): the product photo, what is in the pack,
   size, in use, and supplier photos that pass the honesty record (no colour, part or count we
   do not ship, no watermark). **Copy order** (owner "Yes 1 to 4", 2026-10-12): the description follows
   `_descriptionNote` in `_templates/product.json` (what the buyer gets first, then how it works, in the pack,
   before you buy, and the store line once checked), and the value card's big headline says what the buyer gets
   while the product name goes in its small line. **Every item specific eBay recommends for the category** (owner,
   2026-10-02; the build lists the ones missing): set it when the supplier record or live comps
   prove the value, else name it in `listing.aspectsSkipped` with why. Never invent one. The commit writes
   the `listings.json` and `fulfillment.json` entries itself. Then promote at the approved ad %,
   `volume_pricing_apply.py` (dry run first), `verify.py`, `order_path_audit.py` and
   `python products.py check <key>`. After publish the build reads the dates buyers are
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
