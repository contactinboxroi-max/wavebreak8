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

An area that starts testing adds its row here before its first test.
