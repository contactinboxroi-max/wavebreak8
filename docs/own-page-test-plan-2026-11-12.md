# A small test: does the necklace sell from our own page? (plan, 2026-11-12)

**LIVE since 2026-11-12 16:36 UTC: wavebreak8.pages.dev/daughter (deployment 28670718, owner "Yes, publish both").
No ad points at it yet and no payment has been tested. What changed on the way from this plan to the live page
(one page, $29.99, the article look, the 100 reviews, PayPal's older Buy Now button) is in
`docs/owner-decisions.md`, the entries of 2026-11-12.**

Asked by the owner on 2026-11-12 ("Yes", to "plan such a small test"). A plan only: nothing is built, no
account is opened, no money is spent. Every step that is live needs its own yes, and goal 3's hold on new
channels runs to the 2026-11-15 review, so the earliest decision is on that page. The research behind it:
`docs/necklace-page-gap-2026-11-12.md` (why the eBay listing loses the visitor) and `docs/shop.md`, last
section (payment without a registered business).

## The one question
When the same ad sends the same dad to a page with no rival sellers and no seller score on it, does he buy?
On eBay the answer was 0 sales from 513 outside visits (2026-11-07 to 2026-11-11).

## What it is
- **One product:** the black card necklace, $29.99 on the page since the owner's "Yes, $29.99" ($34.99 as first
  planned), free US shipping, the same supplier and the same honest
  words as the eBay listing.
- **One page:** a single page on wavebreak8.pages.dev, built from the listing's own photos and record. One
  button.
- **A ROUTE EXISTS since the same evening:** PayPal's older "Buy Now" button, made by the owner on the personal
  account (hosted button QBEPSQ5T5VGVN, $29.99, shipping 0, address requested). The checkout page loads and shows
  $29.99; it names the seller by the owner's email address. No payment has been tested. What came first:
- **BLOCKED 2026-11-12, later:** PayPal answered "Payment Links and Buttons requires a Business account" on the
  owner's personal account. The test has no payment route until one is found (`docs/owner-decisions.md`, last
  entry). As planned:
- **One payment:** a PayPal payment link or simple button from the owner's personal PayPal account, set to ask
  for the shipping address. Not the full checkout of 2026-10-31, which needs a business account.
- **One ad:** a copy of the cartoon necklace ad (the cheaper clicks, 0.39 shekels) pointing at the page. A new ad,
  not an edit of the running ones.

## The money at $29.99 (owner "Yes, $29.99", 2026-11-12, later; this replaces the $34.99 figures below)
- **The page sells at $29.99 and says so against the eBay price:** "$34.99 on our eBay store. $29.99 here." True
  only while the eBay listing stays at $34.99 (calendar `own-page-publish-checks`). No struck-through price.
- **A sale would keep about $19.31:** the $23.90 below, less $5.00, plus $0.41 of PayPal fee not paid on that $5.00
  (8.14% on the 2026-10-31 rate card: 5.19% plus 2.95% to convert). An estimate, to be worked again from PayPal's
  live fees before any launch. On eBay the worst case is $15.88.
- **At about $0.12 a click, a sale pays for about 161 clicks,** so break-even is about 0.62% of visitors buying.
- **Spend: $35, about 291 visits.** At break-even that would bring about 1.8 sales, and none at all would still
  happen about 16 times in 100.
- **The store's own ad margin rule does not pass at $29.99:** $22.52 between price and landed cost against the
  rule's $25 (`meta_ad.margin_rule(29.99, 7.47)`); 4.01 times the cost passes the other half. The rule advises and
  never refuses. Told to the owner the same day.
- **What the lower price costs the test:** if it sells, the page and the price changed together, so the test no
  longer says which one did it. The owner chose a first sale and a first real review over a clean reading.

## The money as first planned, at $34.99
- **A sale would keep about $23.90** (worked from the file's $20.79 on the old supplier at the 2026-10-31
  PayPal rate card, with today's supplier $3.11 cheaper; to be worked again from PayPal's live fees before any
  launch). On eBay the worst case is $15.88.
- **At about $0.12 a click, a sale pays for about 199 clicks,** so break-even is about
  0.5% of visitors buying.
- **Spend: $35, the store's usual stop rule.** That is about 291 visits. At break-even it would bring
  about 1.5 sales, and none at all would still happen about 23 times in 100.
  So a sale is a real sign; no sale is a weak sign, and the plan says so in advance.

## The rules, written before it runs
- **Stop:** $35 spent, or 5 sales, or 7 days, whichever comes first. Also stop at once on any PayPal notice
  that asks for a business account or limits the account.
- **A sale:** the proof the eBay page could not give. The next step is then the owner's choice between
  registering a business (the steady route) and stopping; this test is not a way to keep selling on a
  personal account.
- **No sale:** our own page does not fix it by itself. What is left is delivery time, which only US stock
  fixes.
- **Read with it:** visits to the page (Cloudflare's count), taps on the button, payments.

## What the owner would do
1. In PayPal, check that the personal account offers a payment link or button ("Pay Links and Buttons"), and
   make one for $34.99 that asks for the shipping address. Send Claude the link (it is not a secret).
2. Say yes to the page's words and pictures, and to the ad.
3. Switch the ad on and pay for it, as with every ad.
4. For each sale: pay the supplier's cart as today. Claude prepares the cart from the address in PayPal's
   payment notice, which the owner forwards.

## What Claude would do
Build the page, add a line to the privacy page (the page would now receive a buyer's name and address
through PayPal), build the ad paused, read the numbers daily, and apply the stop rules.

## What can go wrong
- **PayPal holds the money or asks for a business account.** The reason this is a test of at most 5 sales.
- **The buyer sees the owner's personal name,** not Wavebreak8.
- **Delivery is still about two weeks from China,** and a late parcel becomes a PayPal dispute with no eBay in
  between. The page must show the same honest dates.
- **Refunds are by hand,** from the owner's PayPal.
- **Tax:** whether these sales need a registered file in Israel is an accountant's answer, not Claude's.
- **Not possible here:** letting Meta learn from purchases. That needs Meta's tracking code on the page and a
  larger privacy change; it is left out of a 5 sale test on purpose.
