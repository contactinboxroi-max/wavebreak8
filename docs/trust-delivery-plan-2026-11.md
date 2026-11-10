# Trust and delivery: the plan for the thing that limits the store (2026-11-10)

Asked for by the owner on 2026-11-10: a concrete, costed plan for the constraint the structure audit named
(`docs/structure-audit-2026-11-10.md`): a visitor rarely buys and eBay rarely shows the listings, because of the
seller record, the delivery date and the missing sold count. These are findings and a recommendation. Nothing
here is authorization: money, account matters and live listing changes each still need the owner's yes.
Judged by Claude, not `route.py`. Every number was read on 2026-11-10 with the tool named beside it, unless a
date says otherwise.

## The plain answer
- **US stock does not pay for anything that has sold.** Costed at the price US sellers charge, the grin mask
  loses $4.32 to $8.82 on every sale and the rope chain $2.80 to $6.97. US postage alone is $7.33 to $8.95 a
  parcel. Only products that sell for about $27 or more can carry it: the oval watch, and on paper the mask
  3 pack. Neither has sold yet.
- **The feedback percentage falls before it rises, and nothing can stop the fall except sales.** It reads
  85.7% today. With no new rating it reads 66.7% from 2026-12-30 to 2027-01-16, then 80.0%, and 100.0% from
  2027-04-27, three days before the profit goal's date, when the second old negative stops counting.
- **The store already delivers faster than eBay tells buyers.** The 4 delivered orders arrived 7, 8, 12 and 13
  days after purchase. eBay shows buyers 11 to 16 days.
- **Recommended: spend nothing now. Do four free things, and buy US stock only when a product priced $27 or
  more has sold twice from China and eBay has said what its approval takes.** The sequence is in section 4.
- **Honest odds (a judgment, not a measurement):** this plan makes $250 a month by 2027-04-30 possible, not
  likely. At the profit of the three dearer listings ($11.82 to $16.33 a sale) the goal is 16 to 22 sales a
  month; the store sells about 3.2 a month.

## 1. What was read today
| What | Reading | Tool |
|---|---|---|
| Feedback shown to buyers | 85.7%, score 30 | eBay Trading `GetUser` |
| Ratings as seller, last 12 months | 12 positive, 2 negative (21 as seller in all) | `python scorecard.py runway` |
| Buyers who can be asked today | none: all 4 delivered orders were asked, 2 rated, 2 have not; 1 order is on the way | `python feedback_prep.py`, `product data/feedback_requests.json` |
| Days from purchase to arrival | 8, 13, 7, 12 (orders of 09-30, 10-07, 10-17, 10-25), each 9 to 18 days before eBay's latest date | `product data/deliveries.json` |
| Registry against live eBay | in sync, no drift | `python verify.py --full` |
| Prices and profit a sale (12% ad; second number is a buyer at the highest US tax) | grin mask $18.00: $4.00, $3.47. Mask 3 pack $39.99: $13.02, $11.82. Oval watch $39.49: $18.13, $16.33. Rope chain $10.49: $2.31, $1.83. Black card necklace $34.99: $17.48, $15.88 | `python verify.py --full` |
| Supplier price and shipping today | mask $2.99 plus $4.63 an order (YunExpress, 6 to 14 days; the same quote for 1, 20 and 60 units). Watch $6.25 plus $1.99 (7 to 11 days). Chain $2.22 plus $1.99 (up to 14 days) | AliExpress API |

Not re-read today: the delivery dates eBay shows buyers (11 to 16 days for ours against 4 to 6 or 5 to 9 for
sellers with stock in the US: 20 listing pairs read 2026-11-08, `docs/traffic.md`). eBay's search reads were
down to 60 for the day. US postage, Amazon's and Wasabi's fees and US duty are the 2026-11-08 readings
(`product data/diagnosis/2026-11-08/us_stock_costing.md`), not read again.

## 2. (a) Stock in the United States, costed at the US rivals' price
Method as on 2026-11-08, so the two tables compare: buy 20 units of the same AliExpress item to a US warehouse
(supplier price, one shipping fee, 7.5% sales tax), then per sale: eBay's fee on the price with the buyer's tax,
the 12% ad, the order fee, and the warehouse's pick and US postage. Each range runs from the worst case (a buyer
at 13.5% tax, the dearest postage) to the best (no tax, the cheapest). "Amazon" is its fulfilment service
(one fee for pick and postage, $7.79 to $9.20); "Wasabi" is a small US warehouse ($2.00 a pick plus USPS postage
$7.33 to $8.95, and $30 a month for storage).

| Product | Cost a unit in the US warehouse | Profit a sale at our price | Profit a sale at the US rival's price | Cash for 20 | Verdict |
|---|---|---|---|---|---|
| Grin mask (3 sold at $18.00) | $3.46 to $3.71 | $18.00: Amazon $0.85 to $1.50; Wasabi minus $2.56 to minus $0.29 | $9.89: minus $8.19 to minus $4.32. $8.99: minus $8.82 to minus $4.98 | $69.26 | Does not work. Break even needs $16.77 to $20.66; the $7.00 floor needs $26.85 to $30.74 |
| Mask 3 pack (live since 2026-11-09, no sale yet) | $9.89 to $10.14 a pack | $39.99: $6.29 to $9.74 | no US seller of a 3 pack was read | $197.83 (60 masks) | Works on paper, and earns $2.08 to $5.53 less a sale than today's China route ($11.82 worst case) |
| Oval watch (no sale; 93 views in 30 days) | $7.08 (2026-11-08; the supplier's price and shipping are unchanged today) | $39.49: $8.38 to $13.02 | $36.39 (its US twin): $6.28 to $10.80 | $136.51 | Works. Earns $4.82 to $7.24 less a sale than the China route ($16.33), so it must sell 1.42 to 1.80 times as often just to match |
| Rope chain (no sale) | $2.49 to $2.74 | $10.49: minus $6.97 to minus $3.16 | $10.99: minus $6.63 to minus $2.80 | $49.87 | Does not work |
| Fuse kit 300 (ended 2026-10-25) | $8.73 (2026-11-08, not re-read) | $15.99: minus $8.97 to minus $6.39 | $12.99: minus $11.06 to minus $8.59 | $169.62 | Does not work |

- **Why the US sellers can sell the mask at $8.99 and we cannot:** not established. A guess, labelled as one:
  they buy thousands at a factory price and post at rates a 20 unit test never gets. No source read says so.
- **The rule this gives:** US stock is only for a product that sells at about $27 or more. Under that, the
  parcel costs more than the product earns.
- **The mask's own lesson points the other way.** Three buyers paid $18.00 for it while US sellers showed the
  same kind of mask at $8.99 to $9.89 with delivery in days. For a cheap, fun item some buyers do not need US
  delivery or a big seller. Why those three chose it is not known.
- **eBay's approval comes before any stock** (`docs/us-suppliers.md` section 6). An account registered in
  Israel may not list an item located in the US without it. The route read on 2026-11-08 is a general upload
  form ("Send us documentation") with a comment box. What eBay wants to see, whether a signed warehouse
  agreement with no stock is enough, and how long it takes: not established. Stock bought before approval
  could not be listed.
- **Still not established for any US test:** a warehouse's real postage, whether the owner's Amazon account can
  be used for fulfilment, Amazon's cost to receive stock, whether AliExpress adds US duty on a 20 unit order
  ($2.34 a watch if it does), and what a return costs.

## 3. (b) The feedback runway to 2027-04-27
From today's real rows (`python scorecard.py runway`, which now prints this table from eBay on any day). The
figure buyers see has matched this count since 2026-11-08. A new negative is not modelled: one would cost more
than every line below.

Ratings counted today and the day each stops counting (one year after it was left): positives 2026-11-27,
12-01, 12-02 (two), 12-17, 12-21, 12-30 (two), 2027-01-20, 03-23, 10-21, 10-27; negatives 2027-01-16 and
2027-04-27.

| On | No new positive | 1 new positive a month | 2 new positives a month |
|---|---|---|---|
| 2026-11-10 | 85.7% | 85.7% | 85.7% |
| 2026-11-27 | 84.6% | 84.6% | 85.7% |
| 2026-12-02 | 80.0% | 80.0% | 81.8% |
| 2026-12-17 | 77.8% | 80.0% | 81.8% |
| 2026-12-21 | 75.0% | 77.8% | 80.0% |
| 2026-12-30 | **66.7%** | **71.4%** | **77.8%** |
| 2027-01-16 (a negative stops counting) | 80.0% | 85.7% | 88.9% |
| 2027-01-20 | 75.0% | 83.3% | 87.5% |
| 2027-03-23 | 66.7% | 85.7% | 90.9% |
| 2027-04-27 (the other negative stops counting) | 100.0% | 100.0% | 100.0% |

- "1 a month" means a rating every 30 days from today, "2 a month" every 15. Half of the buyers asked so far
  rated (2 of 4), so 2 ratings a month is about 4 sales a month. The store sells about 3.2 a month (5 in 47
  days), so the middle column is the likely one.
- **The low point is 2026-12-30 to 2027-01-16 in every column.** It cannot be avoided, only made shallower: 8
  of the 12 positives are from last winter and stop counting between 2026-11-27 and 2026-12-30.
- **From 2027-04-27 the percentage reads 100.0%** unless a new negative arrives. What stays small is the count:
  30 against a rival median of 2,475 (`docs/traffic.md`, 2026-11-08).
- **What already runs and costs nothing:** every buyer is asked once, the day after arrival, by a Seller Hub
  message the owner sends (`feedback_prep.py`); the store leaves each buyer a positive at payment. Never a
  reward, never a second request that pressures, never bought.

## 4. The recommended sequence
| Step | When | Cost | What it should move | How it is read |
|---|---|---|---|---|
| 1. Keep listing where the selling rival also ships from China or Hong Kong (card 3, already approved) | now to 2026-12-08 | $0 | How often eBay shows a listing: 2.22 times a day in those lanes against 1.20 where the rival is in the US (2026-11-08) | The card 3 read on 2026-12-08 (`brand_ab.json`, `c3-siblings-first-2026-11`) |
| 2. Carry the percentage through its low point: ask every buyer (runs), pay each supplier order the same day, keep the 1 spare delivery day, and no paid clicks from 2026-12-17 to 2027-01-16 | now to 2027-01-16 | $0 | The low point: 66.7% with no new rating, 71.4% with 1 a month, 77.8% with 2 | `python scorecard.py runway` on 2026-12-02, 2026-12-30 and 2027-01-16 against the table above (diary `feedback-runway-read`) |
| 3. Ask eBay exactly what its approval for a US warehouse takes: which papers, whether a signed warehouse agreement with no stock is enough, how long (card A) | this week | $0, about 15 minutes of the owner's time | Nothing by itself. It removes the one unknown that blocks step 5 | eBay's answer, filed in `docs/us-suppliers.md` section 6 |
| 4. The oval watch's first fix when its 28 days end: price just under its US twin, $35.89 against $36.39 (the store's own first fix rule) | about 2026-11-17, when `lifecycle.py` calls it | $0. Profit a sale falls from $16.33 to $13.88 worst case (worked here at eBay's 15% watch fee; `verify.py` decides when the card is made) | Whether the dearest proven-demand listing sells at all from China | Its views and sales in the 28 days after, against the 28 before (`lifecycle.py`) |
| 5. US stock, 20 units of ONE product, only when both are true: a listing priced $27 or more has sold twice within 30 days from China, and eBay has answered step 3 (card B) | not before both are true | $136.51 (watch) to $197.83 (3 pack) for the stock, plus a warehouse: about $35 the first month and $30 a month at Wasabi, or about $1 a month of storage at Amazon | The date buyers see (11 to 16 days today; 4 to 6 for US sellers), the "US only" filter, and how often eBay shows it. None of the three is measured for us | That listing's showings, views and sales in its first 30 days in the US against its last 30 from China. Stop rule: under 2 sales in those 30 days, sell the rest at the break even price ($22.53 to $26.10 for the watch) and stop |
| 6. One change on the listing page aimed at trust, one at a time (section 5) | after test t5 is read on 2026-12-01 | $0 | How often a visitor buys; too rare to test alone, so it is read on showings first and on sales pooled over months | `lifecycle.py` and the traffic report, as test t5 is |

**Whole cost:** $0 through step 4. Step 5, if its two conditions are ever met: $171.51 (watch at Wasabi, first
month in) to $232.83 (3 pack at Wasabi), once, or $136.51 to $197.83 with Amazon.

**Why not buy the watch stock now.** It has not sold once from this store (0 sales, 93 views in 30 days), so
stock would test two unknowns at once: does the watch sell from us at all, and does US delivery lift it. It
earns less a sale from the US than from China. The approval's length is unknown. And the weeks after
2026-12-30 are when the seller line reads worst. If the owner wants the test now anyway, the cheapest form is
20 watches through Amazon's fulfilment after eBay approves: $136.51 plus Amazon's receiving cost, which is not
costed.

**Why step 1 is first.** It is the only delivery lever that costs nothing: where the rival is as slow as we
are, the delivery date is not a gap.

## 5. (c) What on the listing page can raise trust, inside the rules
In the order Claude would try them. Each is unverified: nothing at this store's traffic can prove a change in
buying (about 4,573 views a group are needed, `docs/traffic.md`).
1. **Say the delivery record as a fact.** "Our last 4 delivered orders arrived 7 to 13 days after purchase."
   It is true today (`product data/deliveries.json`), it is sooner than the 11 to 16 days eBay shows, and the
   posts already use the same sentence under a rule that refuses it when the record stops backing it
   (`meta_post.record_line`). On a listing it is a wording change: one yes each, and not on the 64 listings of
   test t5 before 2026-12-01. Never "fast shipping": no record backs fast.
2. **60 day returns in place of 30.** eBay shows the return window on every listing. It costs only when
   something is returned (0 returns in 14 sales on the seller dashboard read 2026-09-21; not read again). The
   return policy is an account matter, so it is the owner's alone.
3. **Whatever test t5 shows** about more photos and item details (read 2026-12-01).
4. **Not available:** Top Rated status (the tracking measure alone read 0 of 1 on 2026-09-21), a US item
   location (not true), a sold count (it comes only with sales).
**Never:** buying or rewarding feedback, asking only happy buyers, a location or a delivery promise the record
does not back.

## 6. What this plan does not establish
- That delivery, not the seller record, is what holds back the dearer listings. The 2026-11-08 reading is a
  correlation on about 30 listings a group.
- That any step lifts sales. Steps 1, 4 and 5 each carry their own read and stop rule for that reason.
- Today's delivery dates as eBay shows them (last read 2026-11-08).
- Why US sellers can sell the mask at $8.99.
