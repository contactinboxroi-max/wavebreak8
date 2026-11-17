# The first payment: where a stranger is stopped, and the checkout drafted to fix it (2026-11-16)

The owner, 2026-11-16 evening: "What would it take for you to start working on the most deep, meaningful work",
then "Yes" to: make the first stranger's payment the one job and park the old chores. The firm measure it serves
is in `docs/owner-decisions.md`, 2026-11-16: one payment from a stranger through the mask page with no ad running.

Marks: M is read first hand that day, S is someone else's claim, G is Claude's guess.

## The answer in five lines

1. **The checkout is the leak (M).** The mask page's buy button opens a PayPal screen headed "Log in to your
   PayPal account", with the line "Let's check out with" and the owner's personal email address, and three
   buttons: Next, Log in with Passkey, Create an Account. **There was no card button.** Read 2026-11-16 about
   19:00 UTC from the owner's computer in Israel, signed out, at phone width. The page tells the buyer the
   opposite: "No PayPal account needed. On the next screen, tap Pay with Debit or Credit Card."
2. **What is not known:** what a buyer in the US sees. The owner's one phone read on a US VPN (2026-11-15)
   showed a card button under the same log in heading. So in the US the card button may be there; the log in
   heading and the personal email address are there either way.
3. **The numbers (M, `python gift_counts.py 2026-11-14`):** 2026-11-14 to 2026-11-16, both own pages: 1,239
   visits, 15 buy taps (11 on the masks, 4 on the necklace), 0 payments (owner, 2026-11-16: "No PayPal
   payment"). 8 of the taps came from ads; 7 came from visits with no ad mark, which can include our own tests.
4. **The stores this plan copies take the card on their own site (M).** Six of the nine Reel stores were opened;
   five run on Shopify. The one checkout opened (bigfooties.co) is headed with the store's name and has the card
   number fields on the page, with Google Pay above them. Nobody is sent to a log in screen.
5. **The rest of our offer is not out of line with theirs (M).** Our price is lower, our delivery time is in
   their range, our page is no longer than theirs. One more gap is real: the first picture (below).

## The six stores' pages (M, read 2026-11-16 in the built-in browser, from Israel)

Links come from each store's Instagram bio that day. Reviews and stock claims on these pages cannot be checked
and are written as the page prints them. Two stores read as shekels because Shopify showed this computer local
money; those are not converted.

| Store (Instagram) | Page | Built on | One | Packs | Delivery, in the page's words | Other things on the page |
|---|---|---|---|---|---|---|
| @bigfooties.co | bigfooties.co/products/bigfooties | Shopify | $29.99, crossed out $39.99 | 2 for $54.98, 3 for $79.97 | free worldwide, "around 6 to 12 business days" | "Rated 4.8/5 from 400+ reviews", three short buyer lines under the button, 14 day returns |
| @mysantawife | mysantawife.com | Shopify | $89.99, crossed out $161.84 | 2 for $160.70, 3 for $224.98, 4 for $289.25 | made to order, free worldwide, 3 to 4 weeks, "expected before Christmas" | sells a "30-Day Money Back Guarantee" and "Shipping Protection" as paid extras at $5.78 each; Add to cart and Buy it now |
| @rollymewofficial | rollymew.store | not Shopify (by the page's own code) | $38.99, crossed out $55.99, with a "free gift" | 2 for $74.99, 3 for $99.99 | not read | "4.9/5, +2,900 Happy Cat Owners", "91% SOLD OUT", card marks under the button (AMEX, VISA, Google Pay), a paid 30 day warranty at $4.99 |
| @hauntdrone | buckblast.myshopify.com | Shopify | $89.99, crossed out $139.99 | 2 for $129.99, 3 for $159.99 | free in the US, a dated window (November 24 to December 2) | "4.9/5 3956", "30-day money-back", "Secure checkout" beside the button |
| @pawzieco | pawzieco.shop | Shopify | 122.76 shekels, crossed out 169.00 | the second 30% off, the third 60% off | "Free shipping this Christmas" | "4.8/5, 1,381+ Happy Pups", "39 people are viewing this product", 90 day guarantee |
| @woofs_mile | woofsmile.shop | Shopify | 124.00 shekels (the smile mask) | 2 for 10% off, 3 for 15% off | not read | "Secure Shopify checkout" on the front page |

Not read: @sworntoshelf's page (getbrewfer.com would not open), @merrywrapsco and @eternacross (no link in the
bio any more; both stopped posting in October). Only bigfooties.co's checkout was opened, with nothing typed in.
The other four Shopify stores were not taken to their checkout; G: they use the same Shopify checkout.

What they share: one product, a crossed out price, three pack rows with the middle or last pushed, a star line
under the title, a few short buyer lines right under the button, delivery of one to four weeks said plainly,
and a checkout that stays on the store's own site.

What we do not copy: review counts nobody can check, "91% sold out", "39 people are viewing", a refund sold as
a paid extra. Our page's numbers are real and stay real.

## Our page, as a stranger at phone width (M)

- First screen: the brand name, three studio pictures of the faces, the title, "4.6 from 259 buyer ratings,
  More than 3,000 sold", the sale line, the three pack tiles ($31.99, $47.99, $18.00 on that day), the red
  button. The button is on the first screen (521 of 812 points down).
- **The first picture is the second gap.** It shows three faces floating on white, each with a pale band over
  the eyes. The real mask has an eye opening there (`product data/own_page_masks.json`), and nobody is wearing
  it. A visitor who has just watched a Reel of the mask on a skier lands on something that looks different.
  Every rival page opens on the product worn or in use. At phone width the two rivals measured (bigfooties.co,
  buckblast) open on a square picture as wide as the screen, with more to swipe, and their main button sits
  below the first screen (968 and 1,355 points down on an 812 point screen).
- **A new first picture is LIVE since Mon, 16 Nov 2026, about 19:29 UTC** (deployment 8ce323e2; owner "Yes publish it" after seeing
  the before and after). It was drafted the same evening and the draft folder is gone now that the page holds it.
  Four pictures to swipe, the next one peeking in at the edge: the chairlift, the four real buyers, the same
  man with and without the mask, the three friends. All four are already on the live page lower down and
  keep their labels ("AI-made picture", "Real buyers, their own photos"). The picture of the faces that ship
  moves down under the pack tiles, smaller. No script changed. Cost: the main button moves from 521 to 821
  points down, just under the first screen, so the bottom bar with the price and the button shows from the
  start. Before and after: `docs/first-payment-first-picture-draft-2026-11-16.jpg`. Its read is in the calendar
  (`mask-first-picture-read`, 2026-11-23).
- The page is 8,095 points long at phone width. Theirs ran from 3,023 to 11,136 at desktop width. Length is
  not the gap.
- The ladder from ad visits cannot say more than this. 1,178 of the 1,239 visits were bought on Meta's Traffic goal
  (`docs/instagram-income-plan-2026-11-14.md`), the ads are off since 2026-11-16, and a visitor from a Reel is
  a different person. The rung that is proven broken is the last one.

## The new checkout (drafted, tested without money, NOT live)

**2026-11-17, about 09:45 UTC: moved into the site's folder, still NOT live.** The owner said "Deploy the website
with the express checkout". The function is now `cloudflare/pages/functions/pay.js`, its test
`cloudflare/pages/tests/pay.test.mjs` (`node cloudflare/pages/tests/pay.test.mjs`, all pass), and the NEW
CHECKOUT lines are in `cloudflare/pages/public/masks/index.html`. The draft folder named below is gone. Nothing
was deployed: the two PayPal values are not on the Cloudflare project yet (`docs/owner-decisions.md`,
2026-11-17, "stopped at the two values").

**2026-11-17, about 09:55 UTC: LIVE, deployment 56a67942** (owner "You may copy it" for the two values). Checked
live at phone width; no payment made. What is proven and what is not: `docs/owner-decisions.md`, 2026-11-17,
"the mask page's new checkout is LIVE". Picture: `docs/first-payment-checkout-live-2026-11-17.png`.

Files, all in `brand/drafts/old-man-winter/checkout/`, a folder no deploy sends up:

| File | What it is |
|---|---|
| `pay.js` | the function that will become `cloudflare/pages/functions/pay.js`. It tells the page whether PayPal is set up, opens an order at the price it holds itself (the sale window included), takes the payment, and adds one to a daily "paid" total in the same store as the visit counts. It keeps nothing about the buyer |
| `pay.test.mjs` | `node brand/drafts/old-man-winter/checkout/pay.test.mjs`: 36 checks against a pretend PayPal. All pass |
| `index.html` | a copy of the live mask page with the new checkout in it, each change marked NEW CHECKOUT |
| `pay` | a one line file that stands in for the function in a preview and answers with PayPal's public demo id |

How it works for the buyer: under the pack tiles are PayPal's own two buttons, "Pay with PayPal" and "Debit or
Credit Card". The card button opens PayPal's card form on our page. The buyer never sees a log in screen unless
they choose PayPal. It is built the way PayPal's developer page describes its Standard Checkout
(developer.paypal.com/studio/checkout/standard/integrate, read 2026-11-16): the page shows the buttons, the
server opens the order and takes the payment.

How it stays safe:
- **Nothing changes until the owner's two values exist.** With no PayPal key on the Cloudflare project the
  function answers "not set up" and the page keeps today's button and words.
- The price is set in the function, never taken from the browser (tested: a browser that sends $0.01 still
  gets an order for $18.00).
- A second tap cannot take the money twice (the capture carries the order's own id as its request id).
- A declined card puts the buyer back at the buttons to choose again, PayPal's own way.

What was checked: the function's 36 checks; and in a preview at phone width both buttons drew under the tiles
with the line "3 Pack: $31.99, free US shipping" above them, the old red button gone, and the error line showing
when the order could not be opened (the preview has no server, so that is the expected end). Picture:
`docs/first-payment-checkout-draft-2026-11-16.jpg`.

What was NOT checked, and cannot be before the account exists:
- **No payment, real or test, has gone through it.** The exact fields PayPal accepts are proven only by one
  test payment.
- Whether PayPal shows the card button to a US buyer for a business account registered in Israel. PayPal
  decides that by country and by buyer. If it does not, the fix here does not work and the next choice is a
  different payment company.
- What name PayPal shows the buyer. It should be the business name, not the personal email address.
- Meta's purchase count on the thank-you page, which this keeps as it is.

## What the owner does when the PayPal Business account is open

Three steps, each in the owner's own browser. Claude can read the screens along, and never types a key.

1. On developer.paypal.com, signed in with the business account: Apps and Credentials, the Live tab, Create
   App. It shows two values: a Client ID and a Secret.
2. In Cloudflare, on the wavebreak8 Pages project's settings: add `PAYPAL_CLIENT_ID` and, as a secret,
   `PAYPAL_CLIENT_SECRET`. Never paste the Secret into chat.
3. Tell Claude. Claude then shows the page's changed words for a yes, moves the function and the page block
   into the site, deploys, and asks the owner for one $18.00 payment and refund as the test.

For a test with pretend money first, the same page on PayPal has a Sandbox tab with its own two values and a
third setting, `PAYPAL_API` = `https://api-m.sandbox.paypal.com`. Optional.

## The old chores, parked the same evening (owner "Yes")

Closed, because the thing they watched has stopped or is done: `black-card-ad-read`, `own-page-ads-daily-read`,
`mask-page-ads-daily-read`, `steering-cover-priority-ad-read`, `black-friday-ad` (all paid ads are off, charter
dial META_AD reads never), `mask-early-sale` (the sale shows on the live page, read 2026-11-16),
`instagram-plan-owner-choice` (every part answered since), `own-pages-small-steps-read` (this file),
`paypal-first-screen` (replaced by `first-payment-checkout`), `necklace-reel-72h-read` (the necklace gets no
effort, owner 2026-11-16).

Moved to 2026-12-03, the day after Christmas orders close, each marked PARKED: `pro-dive-price-cut-readout`,
`scan-memory-readout`, `ebay-growth-check-reply`, `ebay-reads-ledger-read`, `looks-first-readout`,
`ebay-warehouse-approval-answer`, `uslane-readout`, `reels-tests-readout`, `rule-files-history-split`,
`black-card-faster-shipping`, `canada-test-read`.

Left alone on purpose: orders, buyer mail, supplier and delivery checks, every check that keeps a live page or
listing true (dates, prices, the Black Friday cards), and everything about the masks and the Reels.

Test t5 (photo and item-detail gaps on 62 eBay listings) was put to the owner, who answered "Skip t5" the same
evening. It is closed unread, with no result claimed, and its hold on those listings ended. `page-gaps-fill-a`
and `page-gaps-read` are closed; `page-gaps-fill-b` and `card3-fix-order` are parked to 2026-12-03 with the
others; `grin-mask-eye-wording` moved up to 2026-11-17, since only t5 held it.

To undo the parking: `git revert` the commit that carries this file.

## What was not done

- The mask page's first picture is the one live change, and the one deploy. No listing, post or price changed.
- The US view of PayPal's screen was not read (this computer is in Israel).
- Five rival checkouts were not opened; one rival page would not load.
- Shopify, or another payment company, was not costed. It matters only if PayPal will not show a US buyer the
  card button.
- Whether the new first picture sells better is not known.
