<!-- Written 2026-10-12 by a read-only review (owner: "Aside from the eBay shop, how can I expand the business using the principles from the existing repo including everything?"). 5 readers, 4 idea angles, 18 ideas merged to 11, one skeptic per idea checking the repo and outside facts, a completeness critic. A dated research record, not a live fact: re-read anything it quotes before acting on it. Facts marked 'web read' are not in the repo and must be checked on the platform's own page. Checked by Claude after the review: order_prep.py refuses non-US addresses (ae_address); the AliExpress approval ends 2026-11-22 07:29 UTC (aliexpress_api.stored(), refresh_token_valid_time). -->

**Since written (2026-10-21):** the owner already had an Etsy seller shop (now named Wavebreak8), so section 3's Etsy lines rest on two wrong premises: that no shop existed, and that Etsy looked closed to a seller in Israel. The owner started an Etsy digital-downloads line that day (docs/owner-decisions.md, 2026-10-21).

**Since written (2026-10-12):** the Canada read moved to 2026-11-27, and the owner set its pass rule: at least one Canadian order, every one netting $1.00 or more in Finances, none lost or late (calendar canada-test-read). Where this review says 2026-10-27 for the Canada read, read 2026-11-27.

# Growing beyond the eBay shop: what held up

This is a read-only review of /home/user/wavebreak8, done on 2026-10-11 and 2026-10-12. No store API was called.

## 1. The plain answer

Nothing outside eBay held up. A skeptic tested 11 ideas. Two survived, both only in a narrow form, and both still sell through your eBay store: adding buyers in Australia, and sending one product to a few small creators who post about it. Your rule holds every new channel until 2026-11-15, so all of this is for that date or later. Until then, the most useful work is keeping the eBay store healthy.

## 2. The ideas that survived, ranked

### Rank 1: Buyers in Australia, on the listings you already have (survived only in a narrow form)

**What it is.** You add Australia to shipping policy 426049561022, the policy the faster singles already use. The same listings then reach a second foreign country.

**Why it fits.**
- It is already on your calendar. "Extend to Australia" is one of three outcomes of the Canada read due 2026-10-27 (product data/autonomy/calendar.json, canada-test-read).
- The repo rates Australia "possible, second" (docs/international.md).
- All 12 screened singles can ship there. Worst-case net per sale was $1.11 to $4.20 at a 2% ad (product data/intl_screen_2026-09-27.json). Those are costs as of 2026-09-27, not a verify.py read, and there is no later screen.
- AliExpress freight to Australia is $1.99, 6 to 10 days (docs/international.md, read 2026-09-27).
- It needs no new tool and no new account.

**What it costs.**
- **Money:** $0 to start. The repo records no fee for adding a country, so that still needs checking. You pay the supplier for each order, as you do now. The two real carts so far were $9.21 and $7.73 (product data/order_actuals.jsonl).
- **Your time to set up:** one Seller Hub edit to add Australia and one to remove it. Only you can change a shipping policy.
- **Your time per order, the bigger cost:** every Australian order would be bought by hand. The order tool refuses any address outside the US ("international orders are bought by hand", order_prep.py line 346). Changing that is new code, which is held until 2026-11-15. Your minutes per order are not recorded anywhere.

**First small test.**
- **Gate at the Canada read on 2026-10-27.** Go ahead only if all three are true:
  - at least one Canadian order came in;
  - eBay Finances show it netted at least $1.00;
  - no Canadian parcel was late or lost.
- **Canada so far.** The local records show 0 Canadian orders as of 2026-10-11. Both orders in product data/order_actuals.jsonl carry US sales tax (5.3% and 6%). This is not a live read. If Canada is still at 0, hold Australia: a silent Canada is no reason to try a harder market.
- **The Canada read has no written pass bar today.** The calendar says only "keep, extend to Australia, or remove Canada". If you want a bar, it has to be set by your reply before 2026-10-27, not after the data arrives.
- **Before adding Australia, check every listing on the policy.** Each one must be able to ship to Australia and still net $1.00. The policy picks up every new single automatically, with no country check (shipping_policy_apply.py, policy_for). The repo's files also disagree on which listings are on it, so this needs a live read.
- **Use one policy only.** Add Australia only to 426049561022. Do not add it to 424678066022: that is the frozen kits' policy (docs/international.md line 101), and adding it would change the kits in the middle of their test.
- **Check the promised date the same day.** Read the delivery date eBay shows an Australian buyer. The latest date must cover the supplier's days plus 2 days to buy plus 2 spare days. For a 10-day supplier that is 14 days (shipping_policy_apply.py lines 50 to 52; docs/owner-decisions.md 2026-10-07). If eBay shows less, remove Australia before any order comes in.
- **Run it 28 days and change nothing else.**

**Stop rule, set now.** Australia comes off the policy if any one of these happens:
- 0 Australian orders in 28 days;
- any Australian order nets under $1.00 in Finances;
- any parcel arrives late or not at all.

**Main risk.**
- **A late or lost parcel abroad.** Both of your lifetime negatives are delivery failures (docs/account-standing.md).
- **Local competition.** Local sellers dominate Australian search. On 2 of 5 searches, their asking price was below ours (docs/international.md; these are asking prices, not sold prices, and not matched by photo):
  - car seat gap filler: A$8.86 ($6.23) against our $12.99;
  - fuse assortment: A$14.95 ($10.51) against our $15.99.
- **Safety rules.** Australian product safety rules, for example for button batteries, were never checked.
- **It does not fix the main problem.** It does nothing for being shown in US search.

### Rank 2: A few small creators post about one product (survived only as a small option, held)

**What it is.** You send the manicure set (listing 158343614922) to up to 3 small US nail or beauty creators. Each one posts an honest clip marked #ad, with their own eBay Partner Network link, and gives written permission for the store to reuse the clip.

**Why it fits.**
- It works on the store's real problem: listings are not being shown. The traffic is free, with no paid boosting.
- It fills the footage gap. On 2026-10-04, only 4 of 32 live products had a supplier clip showing what actually ships (docs/owner-decisions.md, 2026-10-04 evening). The manicure set's supplier has no clip at all (product data/products/manicure_set_18pc_green.json, supplierVideo).
- The repo mapped Partner Network creators but never tried it (docs/marketing/hormozi-frameworks.md lines 208 and 210). That mapping named kayak, dive and beach creators, who are the frozen kits' audience. Nail and beauty creators would be new.

**What it costs.**
- **Money:** 3 samples cost $27.63 at the $9.21 cart actually paid (product data/order_actuals.jsonl). At the worst-case landed cost of $10.11 a unit (product data/products/manicure_set_18pc_green.json) they cost $30.33. Cap the test at $100.
- **Owner-only steps:** buying the samples and opening a Partner Network account.
- **Payback:**
  - 6.35 sales at $4.35 net ($27.63 divided by $4.35);
  - 9.42 sales at the $3.22 worst-case net ($30.33 divided by $3.22).
- **What the listing does today:** 32 views in the last 28 days (product data/lifecycle_status.json, read 2026-10-11) and 1 recorded sale, on 2026-09-30. The store needs about 100 listing visits per sale (docs/owner-decisions.md, 2026-10-04 evening).
- **Your time:** not measured. Estimate 1 to 1.5 hours in the first two weeks to send about 10 messages Claude drafts and to pay for the samples. After that, under 10 minutes a week.
- **It needs your yes and a charter change.** No current approval setting covers messaging creators, and your helper's recorded role is replies and Stories (docs/marketing/meta.md).

**First small test.**
- **When:** only on or after 2026-11-15, and only if the Partner Network's own terms allow this and accept you.
- **Charter first:** before it starts, add it to the charter like any channel, with a goal, a gauge, an approval setting at "ask" and the stop rule below.
- **Written agreement.** Each one includes:
  - the product's banned words: surgical, sterile, rustproof, premium, salon quality, professional grade, medical, lifetime, german, solingen, ouriner (from the product file);
  - a clear #ad;
  - no purchase through the store's listing;
  - no eBay feedback.
- **Clip check:** Claude checks every clip against the product record before any reuse.
- **Pause the manicure set's own Facebook and Instagram posts** during the test. Otherwise a change cannot be credited to the creators.
- **Baseline:** the listing's 28-day views on the day the first sample ships. It was 32 on 2026-10-11.

**Stop rules.**
- If no creator agrees within 14 days, stop.
- If posts go up and views do not at least double in 28 days, change one thing.
- A second miss ends it.

**Main risk.**
- **Legal:** under US rules the store is responsible for what the creators say (16 CFR 255.1(d); web read, not in the repo). The store's honesty checks never see a creator's caption.
- **Brand mismatch:** the supplier gallery shows an OURINER brand mark and a German flag (product file, honesty.why), so a real clip may show a brand the listing says it does not have.
- **Timing:** samples ship from China in 6 to 10 days (product data/kits/manicure_set_18pc.json), so posts would land in late November, after goal 3's date.
- **Supplier changes:** a later same-photo supplier swap could ship a slightly different item from the one in the clip.
- **Commission and eligibility:** the commission is "up to 4%" per eBay's Seller Center page (web read). That is $0.68 on a $16.99 sale. Whether a resident of Israel can join is not confirmed.

## 3. Ideas that did not survive (please do not re-chase)

**Rejected in this review:**
- **Etsy, Mercari, Facebook Marketplace, Temu, Shein and Faire:** most look closed to an individual in Israel or to resold goods (web reads, not in the repo). Facebook Marketplace was not read. On 2026-11-15, answer each in one line.
- **Faire wholesale specifically:** the check that 2 live products clear $1.00 at a 15% commission used retail prices set from eBay data, so it proves nothing. The commission itself (15%, or 25% on a first order) is unconfirmed.
- **Holy Land anointing oils from Israel:**
  - The repo already killed oil at the lane's $13.50 typical price, because $9.90 shipping from Israel sinks it (docs/lanes.md).
  - The high-price leaders look like one long-standing seller: 4 of 5 Israel rows share feedback score 3985 (product data/israel_dropship_lanes_batch2_20260924.json).
  - Their units a month are lifetime averages, not current pace (competitor_scout.py line 343).
  - One gap is still open: six 100 ml oils at $14.95 public (product data/ajudaica_catalog_20260924.json) never had their dropship price or shipping read.
  - Either way, it is an eBay product line, not a new channel.
- **Etsy printables:**
  - no Etsy demand data in the repo;
  - the proposed pass rule could not fail;
  - it adds tasks for you, against your 2026-10-04 request for no attention during the semester;
  - none of the three brand fonts can draw Hebrew (checked in brand/fonts).
- **Hebrew print-on-demand on Etsy:**
  - its only demand row is a Klipsch sign, not a Hebrew item (product data/batch_log.md line 665);
  - it needs an Etsy shop that does not exist;
  - one sample for five designs breaks "the product shown is the product that ships" (docs/brand.md section 8).
- **Partner Network links on the store's own posts:** reach is 5 to 11 accounts per Instagram photo post (docs/owner-decisions.md, 2026-10-02 later). Both the money and the test result would be close to zero.
- **Amazon with CJ US stock or the aJudaica kiddush cup added:**
  - CJ's US stock failed across 52 lanes on 2026-09-23 and holds no Judaica (docs/us-suppliers.md section 3);
  - aJudaica "does not work as a product line" (docs/lanes.md) and has not answered since 2026-09-24;
  - the cup's images stay locked until aJudaica confirms photo use (kiddush_cup_apply.py).

  One correction: on 2026-09-29 you stopped the reminders to aJudaica. You did not close aJudaica (docs/owner-decisions.md lines 318 to 320). The plain Amazon decision is still yours on 2026-11-15 (section 5).
- **A Hebrew name-checking service on Fiverr:** it sells your attention on every order, and it reopens the business registration you declined on 2026-10-03 (docs/owner-decisions.md).
- **A build log or template of this system under your own name:**
  - the repo itself calls the system heavy for its results: "186 top-level Python files with 47,838 lines, for a store with 1 sale toward its 20" (docs/marketing/hormozi-frameworks.md, 2026-10-03);
  - net profit since 2026-09-24 is $9.09 (sum of the 2 rows in product data/order_actuals.jsonl);
  - telling the dropshipping story in public raises the policy risk on an account where "a policy hit is terminal" (docs/account-standing.md).
- **Supplier-check or listing services for other sellers:**
  - the store's AliExpress app was submitted as "single-seller, internal, no resale of data" (docs/aliexpress-api.md line 24);
  - the live privacy page says the store's tools are not offered to anyone else (cloudflare/pages/public/privacy.html line 58).

**Closed before this review, and still closed:**
- **TikTok:**
  - TikTok Shop US needs a US company with a US person owning at least 25%.
  - Free TikTok needs business verification (an Israeli VAT certificate) or 1,000 followers before the profile link is clickable.
  - On 2026-10-03 you said "Im not doing all of that actually" (docs/owner-decisions.md).
  - This is TikTok's one line, since "including everything" may count as asking. The blockers are unchanged.
- **Other platforms** (docs/owner-decisions.md, 2026-10-02 entries):
  - Walmart does not take sellers based in Israel.
  - Shopify costs $39 a month, and Shopify Payments and Shop Pay are not offered to a seller based in Israel.
  - Meta ended checkout inside Facebook and Instagram in June to August 2025.
  - Google free listings need a claimed domain. (Corrected 2026-12-06: on 2026-11-27 Merchant Center took
    https://wavebreak8.pages.dev as the site and three mask products went into review; whether Google approved them
    was never read, the masks stopped 2026-12-02. Record: experts/brands/old-man-winter/briefs/2026-11-27-mask-push.md.)
  - ChatGPT's merchant program is US only and 100 products.
- **eBay in other countries** (docs/international.md):
  - UK: no for now, because 5 of 11 singles net under $1.00 there.
  - EU: no, because the IOSS tax code cannot go on an AliExpress parcel.
- **Israel Judaica** through aJudaica, Israeli shops or your own posting: nothing cleared across 44 product types (docs/lanes.md).
- **US-stock dropship suppliers:**
  - AliExpress US warehouses: 0 of 82 options passed from 2026-09-25 to 2026-10-02 (docs/feedback-batch.md step 2).
  - Spocket costs $39.99 to $299.99 a month, and the Doba API costs $142.67 a month (docs/us-suppliers.md section 4).
- **AI video (Higgsfield):** about $1.10 to $1.30 a video against $1 to $2 profit a sale, and it breaks "only real footage" (docs/marketing/meta.md). Its revisit is due 2026-10-13.

## 4. Principles every new line must keep

1. Orders arriving safely comes first. Tracked delivery only, and a promised date with a buffer.
2. At least $1.00 net per sale for a buyer at 13.5% tax, using that channel's own fees. Never lower the floor to get more sales; change where you look instead.
3. Never claim what the product's record does not show. Each product keeps its own banned words.
4. A new line enters only as a charter goal. It needs a gauge, an approval setting at "ask", the floor in its own fees, the kits freeze extended to it, and a stop rule written before any data.
5. One yes covers one action, exactly as shown.
6. Paying, accepting any terms (which includes opening any account), credentials and account policy are yours only.
7. No eBay data to build another channel. Prices and choices come from the supplier record, our own work and that channel's own data.
8. Never buy or reward reviews or feedback. Nobody from the business poses as a customer.
9. Free plans and no paid boosting until profits can be reinvested.
10. Only real footage of what actually ships.
11. Unknown is never "fine". Every number carries its date and its file.
12. Go slowly: one listing at a time, and work on the store's real problem, which is being shown.

## 5. What to decide on 2026-11-15, and what can be prepared now

**To decide on 2026-11-15.** That day already holds 26 reviews (docs/owner-decisions.md, FOURTEENTH amendment), so each item will reach you as one line.

- **Amazon (goal 8):** start or not, in one reply, with goal 3's result in hand.
  - If it starts: the free Individual plan, which charges $0.99 per item sold plus about 15% referral ($0.30 minimum) and has no API, no featured offer and no ads (docs/owner-decisions.md 2026-09-29). It would use the same AliExpress suppliers under the risk you already accepted, and you would enter every listing and order by hand.
  - **Correction:** the estimate that "16 of 18 singles clear $1.00" was made at eBay prices (docs/owner-decisions.md line 408). The eBay licence bars using those prices for Amazon, so it does not show Amazon's economics. No figure built from Amazon's own data exists yet.
  - **Account status unknown:** the repo records no upload of the English proof of address that was due 2026-10-11 (calendar amazon-account-live), so it is not known whether the registration is still open.
- **Your own US stock** (calendar us-stock-reinvest-hold): can you reinvest yet?
  - If yes, step zero is eBay's overseas-warehouse approval, which you apply for. Then comes a paper costing of the 300 pc fuse kit and the rust remover paste. Nothing is bought before both are done.
  - It is the only route in the repo that removes both the dropshipping policy risk and the long China delivery window. This review did not judge it.
- **Samples, TikTok, YouTube Shorts and a website** were brought to this date on 2026-10-04 (docs/owner-decisions.md line 1002). No idea in this review judged them. What is known:
  - Shorts would reuse the Reels the store already makes, but would hit the same footage limit (4 of 32 products had a clip).
  - The site wavebreak8.pages.dev exists, but its home page still sells water-gear bundles (cloudflare/pages/public/index.html).
  - Buying a domain is a payment, so it would be yours to do.
- **The creator samples from Rank 2:** yes or no.
- **Buyers in Israel:** no file reads them and no idea covers them. This is only a gap, with no evidence either way.

**One limit to weigh first.** eBay caps the store at $13,000 and 1,100 units a month (read 2026-10-04). At 5 new listings a day, with no sales or ended listings, the store reaches it around 2026-10-30 (docs/owner-decisions.md 2026-10-04). You asked eBay to raise it, and the check is due 2026-11-07 (calendar selling-limit-backup). If eBay does not raise it, that is the one measured reason a second channel would matter more.

**What can be prepared before 2026-11-15 without breaking your rule:**
- **Most useful: keep the eBay store healthy.** Order 12-15259-30044 was past eBay's ship-by date of 2026-10-09, with no tracking, at the 2026-10-11 read (calendar fulfilment-auto-after-first-upload). This comes before any growth work.
- **Renew the AliExpress connection.** Its approval ends 2026-11-22 07:29 UTC, and only you can approve it again (docs/aliexpress-api.md line 133). Every automatic supplier order depends on it.
- **Before 2026-10-27, if you want a pass bar for the Canada read,** set it in one reply now. A suggested bar: at least one Canadian order, at least $1.00 net in Finances, and no late or lost parcel. Also look at this then: singles listed since 2026-09-27 may already ship free to Canada without anyone checking their net, because the policy picks them up automatically. The read will show which listings.
- **Only if you say go:** a $0 desk read of the outside facts behind these ideas, from each platform's own pages:
  - the Partner Network terms for a resident of Israel;
  - Amazon's category fees and its featured-offer rule;
  - Australia's GST and product safety rules.

  Then your 2026-11-15 reply rests on facts, not guesses.
- **Nothing else.** No Amazon listing is prepared (goal 8), no account is opened, and no new tool, rule or test is built (CLAUDE.md).

**Where the facts came from.**
- Every number with a file path comes from the repo.
- Facts marked "web read" come from reviewers' searches on 2026-10-12. They are not in the repo, and each should be checked on the platform's own page before any decision.
- Goal 3's live sales count was not read, because the daily message calls eBay. The local records show 2 orders since 2026-09-24 (product data/order_actuals.jsonl).
- Your available hours per week are not recorded anywhere in the repo.

## The completeness critic's notes

**Missing from the idea set (read-only check of /home/user/wavebreak8, 2026-10-12; no store API called)**

**A. Expansion routes the repo points to that no idea covers**
1. **Own US stock, starting with eBay's overseas-warehouse approval.** The calendar item `us-stock-reinvest-hold` (product data/autonomy/calendar.json) already asks the owner on 2026-11-15. Step zero costs nothing: the owner applies, then the 300 pc fuse kit and rust remover paste are costed on paper. In the repo it is the only supply route that removes both blockers:
   - the dropshipping-policy risk, which helped sink Amazon and the other marketplaces;
   - the China delivery window, which docs/owner-decisions.md (2026-10-03 night, latest) names as the likeliest cause of not being shown.

   Raise it only through that calendar check. docs/us-suppliers.md section 5 says not to re-propose it on the back of a failed screen.
2. **YouTube Shorts, a website, and samples (buy one unit to film).** The 2026-10-04 evening entry in docs/owner-decisions.md brought all three to the 2026-11-15 decision by name, and no idea judges any of them.
   - Shorts would reuse the 1080x1920 Reels from compose_video.py. They hit the same footage limit: 4 of 32 live products had a qualifying supplier clip.
   - The site already exists (wavebreak8.pages.dev). Its index page still sells water-gear bundles (cloudflare/pages/public/index.html). The lead magnet mapped in docs/marketing/hormozi-frameworks.md targets the kit avatar (kayak, dive, beach buyers). Google free listings need a claimed domain, and buying a domain is a PURCHASE.
   - The EPN idea only mentions samples in passing.
3. **TikTok.** The owner's "including everything" may count as asking (2026-10-03 night entry: raise only if the owner asks). No idea gives it its one line. The recorded blockers still stand.
4. **The eBay monthly selling limit.** $13,000 and 1,100 units, which 5 new listings a day would reach around 2026-10-30 (docs/owner-decisions.md 2026-10-04). It is the one measured cap that would make a second channel worth more, and no idea weighs it.
5. **Buyers in Israel.** No file reads them and no idea covers them. This is only a gap; the repo has no evidence about them.

**B. Verdicts judged on facts nobody verified, or that the repo contradicts**
1. **Holy Land verdict.**
   - The "Ein Gedi 125 ml, $45.95" read is in no repo file.
   - The saved aJudaica catalogue lists six 100 ml anointing oils at $14.95 public; their dropship price and shipping were never read (product data/ajudaica_catalog_20260924.json). So the verdict was judged on the wrong item. The conclusion may still hold, because the $13.50 lane already failed (docs/lanes.md).
   - Every units-a-month figure in the Israel lane files is lifetime sold divided by listing age, times 30 (competitor_scout.py line 343), not current pace.
2. **Amazon verdict.**
   - "The owner closed aJudaica on 2026-09-29" overstates it. FOURTEENTH amendment item 4 stopped the reminders only; "a reply lands in the owner's email" (docs/owner-decisions.md lines 318 to 320).
   - The "16 of 18 clear $1.00" estimate was made "at today's eBay prices" (docs/owner-decisions.md lines 408 to 410). The repo's own licence rule (calendar `amazon-account-live`, "then") bars those prices for Amazon. It must not be shown on 2026-11-15 as Amazon's economics, and no figure built from Amazon's own data exists.
3. **Facts in no repo file** (cannot be checked from here):
   - AliExpress agreement clause 7.3.2. The verdict still stands on two things the repo does hold: the app's "single-seller, internal, no resale of data" submission (docs/aliexpress-api.md line 24) and the privacy page's "offered to anyone else" (cloudflare/pages/public/privacy.html line 58).
   - Stripe "reportedly" not serving Israel. Platforms that do the selling and pay out to Payoneer were not considered.
   - EPN: commission on your own items, the fee credit ending 2025-08-01, and whether an Israel resident can join.
   - 16 CFR 255.1(d). The repo cites only 465.2 and 465.5.
   - Etsy shops being open to Israel; Etsy's resale rule; the Mercari, Temu and Shein account rules.
   - Hanukkah on 2026-12-04.
   - The EPN payback of "6.35 to 9.42 sales" names no inputs.
4. **Faire "2 live products clear $1.00 at 15%".** The basis is not stated. If it used listings.json prices, those are retail prices set from eBay data, not the wholesale price a Faire shop pays.
5. **Australia nets of $1.11 to $4.20.** They come from product data/intl_screen_2026-09-27.json: 60 rows, which is 12 singles across 5 countries, at 2026-09-27 costs. There is no later screen, and they are not from verify.py.
6. **Checked and true:**
   - order_prep.py refuses every non-US address (line 346: "international orders are bought by hand").
   - The POD idea's only demand row is a Klipsch sign (product data/batch_log.md line 665).
   - None of the three fonts in brand/fonts draws Hebrew. A Pillow render gives the same missing-glyph size for U+05E9 as for an unassigned code point.

**C. Principles the two survivors would quietly break**

*Australia:*
1. **Rule set before the data.** The `canada-test-read` "then" says only "keep, extend to Australia, or remove Canada", with no pass bar. product data/order_actuals.jsonl holds 0 Canadian orders (2 rows, both with US tax). Extending on that read would upgrade an empty result. A bar needs writing before 2026-10-27.
2. **Floor and one variable.**
   - policy_for() in shipping_policy_apply.py puts every new single with a supplier of up to 11 days on 426049561022 with no country check. Neither scout.py nor docs/feedback-batch.md mentions Canada.
   - So every single published since 2026-09-27 already ships free to Canada without a net check.
   - The test group also grew mid-test: 13 listings on 2026-09-27, and 17 on that policy by 2026-10-04 (per the comments in shipping_policy_apply.py).
   - Australia added to that policy would inherit both problems.
3. **Freeze.** The 16 kits and the slower singles share 424678066022 (docs/international.md line 101, "the kits' policy"). Adding Australia there changes the frozen kits' shipping mid-test.
4. **Honest delivery promise.** What eBay shows an Australian buyer was never read. The Canada rule (calendar `canada-test-policy-check`: latest date at least purchase + 4 handling days + 16) has no Australian twin.
5. **Goal 1 and owner time.** Every Australian order would be bought by hand, outside the automatic supplier-order chain, against the owner's 2026-10-04 semester request. Fixing order_prep.py is new tooling, held until 2026-11-15. The policy change itself is ACCOUNT, which is never Claude's.

*EPN creators:*
1. **Honesty record.** products.py guard() and the tickets never see a creator's caption or video. Per-product bans cannot be enforced, and "one yes, exactly as shown" has nothing to attach to.
2. **No fake proof.** A free sample in exchange for a post is the FTC 16 CFR 465 issue the repo already acted on (docs/marketing/meta.md rule 8, the 2026-10-02 deletions).
3. **Channel template.** No charter goal, gauge, dial, readout or stop rule is set before the start.
4. **Money and terms.** Samples are PURCHASE and opening an EPN account is TERMS, both owner-only. Free plans only applies until profits can be reinvested, and net since 2026-09-24 is $9.09 (my sum of the netWithAd field on the 2 rows in order_actuals.jsonl).
5. **Stale avatar and the freeze.** The repo's EPN mapping (docs/marketing/hormozi-frameworks.md) names kayak, dive and beach creators, which is the kit avatar. The kits are frozen, including SOCIAL_POST, and the live singles are home, car and beauty products.
6. **Same-photo rule.** The footage shows one supplier's unit. A later supplier swap, which runs automatically when the photo matches, can ship a physically different item.

*Both:* 2026-11-15 already holds 26 reviews (FOURTEENTH amendment). Goal 3 lets each idea reach the owner as one line only.

## Addendum 2026-10-13: seven ideas the review did not cover

Owner, 2026-10-13: "find more ways to make money online outside eBay that pairing it with my shop makes sense / is native to it". Claude read this file first and checked only ideas it does not judge. Web reads are dated 2026-10-13 and must be checked again on the platform's own page before any decision. Under goal 3's rule each is one line, held for 2026-11-15 unless the owner says go.

1. **Facebook Marketplace through eBay: already on, nothing to do.** eBay's help page (ebay.com/help id=5559, web read) says listings "in certain categories" may be shown on Facebook Marketplace, a buyer completes the purchase on eBay, "There are no added fees", and "you don't need to do anything to opt in"; opting out means contacting eBay (done within 30 days). eBay picks the listings, so whether ours are shown is not known. Unconfirmed caveat: eBay community posts from about 2024 to 2025 say Facebook shows an eBay AI summary in place of the seller's description, which could say what a product's record does not show. Kept on unless the owner says otherwise.
2. **Bonanza: the only new marketplace worth a line on 2026-11-15, and only if Amazon is a no.** It imports eBay listings (third-party guides, web read). Its own fees page says fees are about one third of eBay's with no figure, and "As of 2018" about 50,000 active sellers. Not confirmed: whether a seller in Israel can join, the current fee, its rule on dropshipping. Against it: small traffic; every order bought by hand (the order tools read eBay orders only); prices must be reset from Bonanza's own data, not eBay's (section 4, principle 7).
3. **eBay Promoted Offsite (eBay's ads on Google and other sites): no.** It charges per click (eBay export FAQ, web read; no click price published). At the store's 2026-10-04 estimates of about 100 listing visits and about $3.50 profit per sale, a click must cost under 3.5 cents to break even. It is also a new kind of ad and paid boosting, which the charter bars until profits can be reinvested.
4. **Payouts from the pages themselves (Meta, YouTube Shorts): no.** The 2026-10-13 read: 38 posts, 858 views and 18 clicks in 14 days. YouTube's bar is 1,000 subscribers plus 10 million Shorts views in 90 days (YouTube Help, web read), and the expanded tier 500 subscribers plus 3 million Shorts views, which unlocks fan funding and Shopping, not ad revenue.
5. **AliExpress affiliate links: no.** They would send shoppers to the cheaper source of the store's own products.
6. **Cashback on supplier orders: no.** Cashback sites pay on purchases made in a browser after their link is clicked; the store's supplier orders go through the AliExpress API, and product data/order_actuals.jsonl holds 2 orders (2026-09-30, 2026-10-07).
7. **Buyers in Israel (the gap in section 5): no.** AliExpress already sells to Israel directly, and selling to them regularly needs the business registration the owner declined on 2026-10-03.

The two routes that could matter stay as they were: Amazon (goal 8) and own US stock, both on 2026-11-15. The Amazon registration's English proof of address was due 2026-10-11 and no upload is recorded, so whether it is still open is not known.
