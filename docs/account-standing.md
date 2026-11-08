<!-- Moved out of the root CLAUDE.md on 2026-09-22 by the ICM restructure, VERBATIM and unedited. The entry file routes; the shelf holds the content. Nothing here was rewritten, shortened or summarised. -->

## THE FEEDBACK BADGE IS ABOUT TO COLLAPSE ON ITS OWN. THERE IS A DEADLINE. (2026-09-16)
Measured with Trading `GetFeedback` (`DetailLevel ReturnAll`, 200/page), which nothing here had
ever read for DATES. 29 feedbacks lifetime, **27 positive and exactly 2 negative**, and the whole
81.8% is those two:
- **2026-01-16 Negative "Order cancelled by seller without reason"**
- **2026-04-27 Negative "Never got it"**
Both are FULFILMENT failures, not product or copy failures. The second one is a delivery-window
failure on a listing that was promising 28 to 55 days, which is the thing fixed earlier today.
**THE TRAP IS THE POSITIVES, NOT THE NEGATIVES.** eBay scores the badge on a rolling 12 months.
The current window holds 12 feedbacks, 10 positive and 2 negative, **and EIGHT of those ten
positives are from 2025-11-27 to 2025-12-30.** They age out between roughly 2026-11-27 and
2026-12-30. The negatives age out LATER, 2027-01-16 and 2027-04-27.
So with no new sales, the window in early January 2027 is **2 positives against 2 negatives,
about 50%**, and it gets there without anything going wrong. The badge does not recover by
waiting. **It decays by waiting, and the decay starts in roughly 70 days.**
(eBay prints 81.8% where a plain 365-day count gives 83.3%, so the exact boundary differs a
little. The direction and the rough size are not in doubt: 8 of the 10 supporting positives
expire this winter.)
**WHAT FOLLOWS, and it is the only real deadline this store has.** Feedback percent is
buyer-visible and drives CONVERSION, and `docs/competitor-research.md` measured 0 of 60 surviving
competitors below 98.1%. At n=12 each new positive moves the badge about 1.5 points, so a handful
of clean sales repairs it fast and zero sales breaks it. Every strategic option below is
therefore time-boxed by this, not by preference.
**DO NOT propose buying feedback, feedback groups, or any incentivised-review scheme.** On an
account with 2 negatives for cancellation and non-delivery, a policy hit is terminal.

## Account standing (measured 2026-09-21, do not re-guess it)
**Seller level = ABOVE STANDARD, and the 2026-08-20 evaluation has now been READ rather than
assumed.** Read off `sellerstandards.ebay.com/dashboard?region=US` in a signed-in browser. Past
evaluation Above Standard **as of 2026-08-20**; current period Above Standard **as of 2026-09-20**;
"if we evaluated you today" Above Standard, **next evaluation 2026-10-20**. Transaction defect rate
0.00% (0/14), late shipment 0.00% (0/8), cases closed without seller resolution 0.00% (0/14),
return rate 0.00% (0/14), 14 transactions / $314.68. Transaction period Oct 01, 2025 - Sep 30, 2026.
**THE 2026-08-02 READ WAS TWO EVALUATIONS STALE AND THIS ONE IS CURRENT.** The 2026-08-20
evaluation ran and kept the level. **The dashboard's transaction count went DOWN, 15 / $339.67 ->
14 / $314.68**, and nothing in this repo can say which line aged out of the window; it is recorded
so it is not re-litigated later. The denominators behind three of the four metrics moved 15 -> 14
with every numerator still 0, so the level is unaffected. **One metric is visible here that had
never been recorded: "Tracking uploaded on time and validated" reads 0 of 1 transactions.** It is
NOT one of the four seller-level metrics and does not touch the Above Standard level, but it IS a
Top Rated Seller gate, so this account would not qualify on tracking today. Do not conflate the
two: Above Standard is the level, Top Rated is a separate programme the dashboard advertises
underneath the metrics.
**So there is NO Best Match demotion on this account and low impressions are NOT a standing
penalty.** Do not resurrect that hypothesis without re-reading the dashboard. `GetSellerDashboard`
is Akamai-blocked here (HTML, Ack=None) like the other blocked Trading calls, so the dashboard host
is the only route.
**SELLER LEVEL AND FEEDBACK PERCENT ARE DIFFERENT THINGS AND ONLY ONE OF THEM AFFECTS SEARCH.**
Feedback % is buyer-visible and hurts CONVERSION (a shopper reads the badge); seller level drives
search placement. Above Standard with a mediocre badge is exactly this account's shape.
**FEEDBACK HAS DRIFTED DOWN TWICE SINCE THIS SECTION WAS FIRST WRITTEN, so it is a TREND and not a
one-off correction: 85.7% in the scripts, 83.3% at the 2026-08-02 measurement, and 81.8% on
2026-09-19** (live profile read: 23 feedbacks, 56 items sold, 2 followers). The direction of travel
is the reason the velocity cap is KEPT after the "rehab" label was retired above. The stale 85.7%
figure still appears in ~15 scripts and docs as risk framing, deliberately: the CONCLUSION those
comments draw (be honest in copy, never take an avoidable defect) is unchanged and in fact stronger
at 81.8%, so rewriting them is churn. **Quote 81.8% and re-measure rather than quoting any of the
three from memory.**
**THE 2026-09-20 OBLIGATION IS PAID, READ 2026-09-21, ONE DAY LATE.** Entry
`seller-standards-check` in `product data/autonomy/calendar.json` repeats every 90 days and its
`due` now reads **2026-12-19**. eBay re-evaluates monthly on the 20th, so one 90-day cycle reads
about three evaluations at once; that is the existing cadence, not a new decision.
`GetSellerDashboard` is Akamai-blocked here, so this needs a browser on
`sellerstandards.ebay.com/dashboard?region=US`, AND it needs a SIGNED-IN profile. **The first
attempt this session landed on eBay's hCaptcha wall instead** (`/splashui/captcha`, page title
"Security Measure"), which is why the read was late: a bot wall renders as a normal-looking page,
so check the URL before concluding a dashboard is empty. **The level claim above is now ONE
evaluation old, not two.**

<!-- Moved out of the root CLAUDE.md on 2026-09-24 by the second ICM restructure (docs/goal-driven-design.md, owner go 2026-09-24), VERBATIM and unedited. The entry file routes; the shelf holds the content. Nothing here was rewritten, shortened or summarised. -->

## THE FEEDBACK BADGE DECAYS ON ITS OWN. THE ONLY REAL DEADLINE.
81.8%, and it falls toward about 50% in early January 2027 with no new sales, because 8 of
the 10 supporting positives age out between 2026-11-27 and 2026-12-30 while both negatives
survive to 2027. At n=12 each new positive is worth about 1.5 points. **The badge does not
recover by waiting, it decays by waiting.**
**DO NOT propose buying feedback or any incentivised-review scheme.** On an account whose
two negatives are for cancellation and non-delivery, a policy hit is terminal.

## THE BALACLAVA BUYER'S POSITIVE IS IN, MEASURED 2026-10-23.
Trading `GetFeedback` (`DetailLevel ReturnAll`) now returns **30 feedbacks lifetime, 28 positive
and 2 negative**. Inside the rolling 12 months (cut 2025-10-23) there are **13, 11 positive and 2
negative, 84.6% by plain count**; the same count was 12, 10 and 2, 83.3%, before it. The new one is
**2026-10-21, Positive, item 960018509670 (funny-face-balaclava-grin), "worth the fun"**, the same
order 12-15259-30044 the feedback request went out for on 2026-10-22. It is the one the owner
reported in chat on 2026-10-23; `feedback_prep.py` agrees, since that order has dropped out of its
"buyer has not left feedback yet" list.
**THE BADGE ITSELF WAS NOT RE-READ** (it needs the signed-in sellerstandards dashboard), so 81.8%
stays the last BADGE read and the 84.6% above is the plain 12-month count. **The winter floor moves
with it:** of the 11 positives, the 8 that expire 2026-11-27 to 2026-12-30 are unchanged, so early
January 2027 now reads 3 positives against 2 negatives, **about 60% by plain count, not the about
50% written above**; the new positive survives until 2027-10-21. The direction is still decay, and
the deadline still stands.
## BOTH NEGATIVES ALREADY CARRY A PUBLIC SELLER REPLY. NOTHING LEFT TO DO ON THEM. (read 2026-10-24)
Trading `GetFeedback` (`CommentType` Negative) returns a `FeedbackResponse` on each, which no file here had
recorded, so Claude proposed replying on 2026-10-24 (owner "Yes 1 to 7 plus drafts", idea 4) before the read
showed it was already done:
- 2026-04-27 "Never got it" (item 157159947957, pro-dive-kit): "Fully refunded. Carrier lost this parcel. We
  track every order now. Sorry!"
- 2026-01-16 "Order cancelled by seller without reason" (item 156815585795, the neck fan, ended): "Refunded same
  day. Supplier stock error, now fixed. Sorry for the trouble."
**eBay allows one reply per feedback and no edit** (help page id=4103, read 2026-10-24), so no new reply is
possible. **Removal is closed too:** eBay's feedback policy (help id=4208, read 2026-10-24) takes removal
requests only within 90 days of the transaction, and both are older. Do not propose either again; the only
lever left on the badge is new positives from new sales.

-> Dates, the per-feedback record and the seller-standing measurement: **`docs/account-standing.md`**.

-> The bundle thesis failing its first direct test, and the six paired lane comparisons: **`docs/lanes.md`**.

## THE BADGE READS 85.7% ON THE LISTINGS, READ 2026-11-08.
The same Browse read on 960165860072 and 960011480439 returns **85.7%, feedback score 30**. It now matches the
plain 12-month count (`scorecard.py`: 12 positive, 2 negative = 85.7%). The owner gave the 85.7% first; Claude had
quoted the 77.8% below from the necklace plan. The 2026-10-27 read is kept as history.

## THE BADGE READ 77.8% ON THE LISTINGS, READ 2026-10-27.
eBay's Browse item read (`seller.feedbackPercentage`, the figure buyers see beside each listing) returns
**77.8%, feedback score 24**, the same on all four listings read (960018509670, 960007583822, 158343614922,
960109459034). The last BADGE read above was 81.8% on 2026-09-19. 77.8% is what 7 positives and 2
negatives give, so eBay is likely counting 9 ratings where the plain 12-month count above finds 13; why
the two differ is not known. If it is 9: one new positive makes 80.0%, one new negative 70.0%, and
climbing back from 70.0% to 77.8% takes 4 positives. It is falling sooner than the 2026-09-16 dates
predicted. Re-read it the same way (Browse `get_item_by_legacy_id`, any live listing) rather than
quoting this number later.

## THE SELLER RECORD'S PATH TO 2027, READ 2026-11-08 (owner: "start on the next hole")
Trading GetFeedback, ratings received as seller in the 12 months to 2026-11-08: **12 positive, 2 negative, 85.7%**
(the figure Browse shows buyers). Expiry dates, one year after each rating: positives 2026-11-27, 12-01, 12-02 (two),
12-17, 12-21, 12-30 (two), 2027-01-20, 03-23, 10-21, 10-27; negatives 2027-01-16 and 04-27. **With no new rating:**
84.6% on 2026-11-27, 80.0% on 12-02, 75.0% on 12-21, **66.7% from 12-30**, 80.0% when the January negative ages out
on 2027-01-16, 75.0% from 01-20. Holding 85% through 12-30 takes 8 new positives, about 16 sales at the rate seen.
**What already runs:** the store leaves every buyer a positive at payment (FeedbackLeft: 4 of 4 buyers since
2026-09-24); requests go out by Seller Hub message (`feedback_prep.py`, `product data/feedback_requests.json`): 3 of
4 buyers asked, 2 rated (manicure set 2026-10-27 after the ask, balaclava 2026-10-21 before it), the steering wheel
cover buyer asked 2026-10-27 and not yet rated, the second balaclava buyer (order 26-15309-89861, trhump-14) arrived
2026-11-07 and was not yet asked. **Projection, not a measurement:** at 4 sales in 45 days and 2 in 3 buyers rating,
2026-12-30 lands at about 77.8% (7 positives, 2 negatives) to 81.8% (9, if both waiting buyers rate). **Not a lever:**
a higher ad rate (tested on the kits, `docs/strategy.md`; "no further ad test should be proposed off these numbers",
`docs/traffic.md`); anything that buys or rewards a rating. **Not affected:** the seller level (goal 4) is measured on
defects, late shipments and cases, not on this percentage.
