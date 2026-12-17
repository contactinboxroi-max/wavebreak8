# Up Again: what to do for each order (by hand, owner, 2026-12-01)

The site saves no order and sends no alert of its own, and `inbox.py` does not read Up Again. **Check PayPal's
payment emails at least once a day.** Keep buyers' names, addresses and emails in PayPal, never in this repo.

## For each order
1. **PayPal:** open the payment. It reads Completed. Note one set ($69) or two sets ($119), the colour, and the
   shipping address (US only).
2. **Petfairs, the same day:** item UUWWU0200502, that colour, quantity 1 or 2, to the buyer's address. It was
   $26.48 a set with free US shipping on 2026-12-01: read the price again before ordering.
   Check the colour and address before you send it: Petfairs allows cancelling only within 1 hour.
3. **Buyer:** when Petfairs gives tracking, email the number (the thank you page promises it).
4. **Count:** $69 is for the first 50 paid orders, then $89 (the owner's plan, 2026-12-01; since 2026-12-08 the page no longer announces it). Count paid orders in PayPal. Before order 51,
   the price on the page and in `cloudflare/upagain/functions/pay.js` goes to $89, and so does the page's product data
   block (`"price"` near the top of the page file; `tests/pay.test.mjs` stops the deploy if the two differ).
   That move is the first price test: `up-again-price-89-2026-12` in `product data/brand_ab.json` (how it is judged
   and read; the rules: `docs/testing.md`). When it happens, set that test to REGISTERED. From then the page stays
   as it is until the read (the test's `page_freeze`, owner 2026-12-06).
   The three Google listings (Merchant Center 5918500434: ua-steps-1-grey, -beige, -brown) carry the price too:
   change all three to the page price the same day (Products, each listing, Edit product, Price).

5. **Review, 10 days after delivery** (owner "Then yes", 2026-12-07): send every buyer the email below, the same
   words to each, happy or not. Never pay, discount or reward for a review, and never ask only the buyers you expect
   to be happy. Day 10 leaves the 14 day promise still open.

   > Subject: How are the steps going?
   >
   > Hi,
   >
   > Your Up Again steps arrived about 10 days ago. Is your dog going up on its own yet?
   >
   > Either way, would you write a few honest lines about how it went? A photo of your dog on the steps helps other
   > owners most. Just reply to this email.
   >
   > We show every review on our page as it was written, good or bad, and use your first name only if you say it's OK.
   >
   > If your dog still isn't going up on its own by day 14, reply and we'll refund you in full. You keep the steps.
   >
   > Thank you,
   > Up Again

   Keep each reply (and its photo) in Gmail, never in this repo. Putting reviews on the page is its own page change
   with its own yes; when it happens, every review goes up as written, good and bad, each with the buyer's OK.

## If the buyer writes
- **Arrived damaged:** ask for a photo within 7 days of delivery. Replace or refund. Send the photo to Petfairs
  inside the same 7 days: after that it does not cover defects.
- **Dog is not using them after 14 days:** refund in full in PayPal; the buyer keeps the steps. Petfairs takes no
  change of mind returns, so this one is our cost.

## The first order
It is the first full check (no paid test, owner "Skip the test"). Watch each step: the payment, the PayPal email,
the address, the Petfairs order, whether the parcel carries any Petfairs invoice or price, the tracking, and the
delivery days.

## Dates
The page says "Order by December 14 for Christmas". After December 14 that line has to come off.

## Counts (weekly; owner "Yes", 2026-12-03)
Orders, refunds and delivery are measured, never tested: they are the buyer's protection (`docs/testing.md`). A
change here is decided, then watched in these counts. Each week (calendar `up-again-weekly-count`) adds one dated
line: bio link taps and profile visits (Meta); page visits, PayPal orders opened and orders refused for a non-US
address (counted on the page since 2026-12-03, `python gift_counts.py --up-again`; rows "from test" are our own checks;
robots and test browsers are not counted since 2026-12-08, so earlier visit totals include some, see `count.js`);
paid orders by price, refunds and why (PayPal); days from order to delivery; and review emails sent,
reviews received and how many came with a photo. Numbers only: never a buyer's name,
address or email.

- 2026-12-08 16:56 UTC, **baseline before the page publish and the DOG reply** (owner: "VERIFY, AND MEASURE FIRST"). Page since 2026-12-03 (`python gift_counts.py --up-again`, our checks left out): visits 87 (ig 5, fb 8, other 74), Buy taps 0, orders 0. @upagaindogs, last 7 days (Meta insights): reach 3,122, views 3,998, profile visits 6, website taps 3, accounts engaged 63, shares 0, saves 2, comments 0; followers 2, posts 24. Each post reaches about 110 accounts; one reached 1,071.
- 2026-12-10 20:01 UTC. For 2026-12-04 to 2026-12-10, Meta account insights: profile visits 7, website link taps 2. Page counter, our checks left out: visits 115 (ig 9, dm 2, other 104), PayPal orders opened 0, non-US refusals 0, paid checkout events 0. PayPal email and Petfairs delivery reconciliation not checked in this session; no orders or deliveries are recorded in the page counter.
- 2026-12-17 08:55 UTC, partial (cloud session without the Cloudflare and Meta keys). For 2026-12-10 to 2026-12-17: PayPal (read through the PayPal connector, data to 06:59 UTC) 0 transactions, so 0 paid orders and 0 refunds; Petfairs: no orders, so no delivery days. Not read here: page visits, PayPal orders opened, non-US refusals (`gift_counts.py` needs the Cloudflare keys) and Meta profile visits and link taps (needs the Meta key). Those wait for a run with the keys.
