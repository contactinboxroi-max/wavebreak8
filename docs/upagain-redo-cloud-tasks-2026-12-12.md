# Up Again: the three Tasks-app jobs, redone locally (2026-12-12)

The owner, 2026-12-12 about 19:50 UTC: "Redo the tasks you suggested from the cloud sessions, properly. You have full
access". The three tasks, from the owner's screenshot of the Tasks app: return Up Again to Google Shopping; build an
AI ad test plan for Up Again; scan the apps connected today. The cloud sessions could not reach Merchant Center or
the connectors. This chat read them directly. Nothing live was changed.

## 1. Google Shopping: why it is still refused, and the fix

**Read, 2026-12-12 about 19:55 UTC:**
- Gmail, 2026-12-11 07:52 UTC, Merchant Center: "During our policy review, we still found an issue with your account
  (Up Again, Account ID: 5918500434): Misrepresentation". Second refusal (first: 2026-12-04, as wavebreak8).
- Merchant Center (built-in browser, owner signed in): 3 products, 0 approved, 3 not approved. "Google found this
  issue through automated checks." "You can request a review again on 13 Dec 2026."
- Google's checklist on that page: transparency about business identity, business model, policies and how customers
  can reach you; reviews or badges; professional design with SSL; the business information settings; product data
  that matches the shop.
- Business info in Merchant Center: name Up Again, an address in Yokneam, Israel, customer service = the policies
  page URL and the owner's Gmail, no phone. Shop: upagaindogs.pages.dev, Verified, Claimed.
- The live page (upagaindogs.com, also served at upagaindogs.pages.dev with status 200): no address, no phone, no
  contact page (/contact and /about are 404); "Ships from the USA" at the top; "4.6 from 994 ratings of these same
  steps, from another store" and three quoted reviews from that store; canonical points to upagaindogs.com while
  Merchant Center claims upagaindogs.pages.dev.

**What Google most likely sees (my reading, not stated by Google):**
1. The business Google holds is in Israel; the shop shows no address at all and leads with the US. The identity on
   the account and on the shop do not match. Google asks for this transparency first.
2. Ratings and reviews from another store's listing shown on our page. Labelled honestly, but an automated check
   reads stars and a count of 994 on a shop with no orders.
3. Only an email to reach us: no phone, no address, no contact page.
4. The account's shop is pages.dev; the page tells Google its real address is upagaindogs.com.

**Proposed fix, one change set, all needing the owner's yes (page_freeze; owner chose "Just don't mention Israel"
and kept the ratings line twice, so both are put to the owner again on this new evidence):**
- A contact block on the page and the policies page: business name, a postal address, phone, email. The address must
  be the same one Merchant Center holds (or Merchant Center changed to the address the page shows). This is what the
  cloud task "business name, address and phone for the contact page" was asking for. Only the owner can give them.
- Ratings: remove the 994 count and the stars, and the three borrowed reviews; keep the honest line that Up Again is
  new and asks every buyer for a review.
- Merchant Center: add the phone; customer service link to the new contact block.
- Then request the third review on or after 2026-12-13. Google allows a limited number of reviews, with a wait after
  each refusal, so this one goes only when all of the above is live.
- The pages.dev vs .com move stays as planned in calendar `up-again-domain-address-move` (after approval), not now.

## 2. Ad test plan (paid Google search), ready for the 2026-12-14 decision

Dial META_AD reads never, and the owner's rule is no paid ads until steady sales. This is the written-first plan for
calendar `up-again-paid-search-decision`; nothing is built or spent without the owner's yes.

**Prices read today (OpenSEO, US, Google Ads data):**

| Search words | Searches a month | Cost per click |
|---|---|---|
| dog stairs for bed | 22,200 | $0.95 |
| dog steps for bed | 22,200 | $0.95 |
| dog ramp for bed | 14,800 | $0.94 |
| foam dog stairs | 5,400 | $0.98 |
| pet stairs for bed | 5,400 | $0.94 |
| dog stairs for high bed | 3,600 | $0.90 |
| dog stairs for small dogs | 2,900 | $1.14 |
| dog steps for small dogs | 1,600 | $1.07 |
| dog stairs for older dogs | 70 | $1.22 |

- **The guess:** strangers who already search for dog stairs buy at $69 on our page.
- **The one change:** paid visits from Google search, link tagged `?src=gads`. Page, price and offer unchanged.
- **Words:** dog stairs for bed, dog steps for bed, foam dog stairs, pet stairs for bed, dog stairs for small dogs,
  dog steps for small dogs (exact and phrase match). Not "ramp" (we sell steps) and not "high bed" (ours suit beds up
  to about 23 in).
- **Ad text:** from the three approved Meta stills (`docs/upagain-ads-2026-12-01.md`): "Back on the bed. On its
  own." / "Uses them, or your money back" / "Check your bed in ten seconds". Every claim is on the product record.
- **Size:** about 300 visits. At $0.94 to $1.14 a click that is about $280 to $340. Budget cap $300, about $20 a day
  for 15 days.
- **Stop line, written before the first dollar:** stop at $150 with 0 buy taps; stop at $300 in every case.
- **Win line:** 1 or more paid orders from `gads` in 300 visits. 0 in 300 means the page converts under 1% (rule of
  three), and price, offer or page is the thing to fix, not traffic.
- **Told us nothing:** under 100 visits when the budget is spent.
- **Read:** `python gift_counts.py --up-again`, PayPal, Google Ads; written in `experts/brands/up-again/results.md`.
- **Margin check before any yes:** `verify.py` style numbers for Up Again are not in `listings.json`; the cost per
  set must be read from the supplier record before a cost per order line is set. Not done here.

## 3. The connected apps, scanned (2026-12-12)

| App | Read today | Use for Up Again |
|---|---|---|
| PayPal | 30 days to 2026-12-12: 2 mask payments ($29.99 on 11-12, $18.00 on 11-18), 0 Up Again payments, 0 disputes | Read sales and disputes for the Shopping and ads reads. Invoices and payment links stay unused |
| OpenSEO | Project "Up Again" made (upagaindogs.com, US). Prices above. The page's own words "dog stairs for older dogs" get 70 searches a month; "dog stairs for bed" gets 22,200 | Search words and click prices for the ad decision; the page's title targets a 70-a-month phrase |
| Merchant Center (Google, not a connector) | Read in the built-in browser, above | The Shopping fix |
| Others (Canva, TikTok for Business, HyperFrames, Hugging Face, Calendar, BigQuery, Claude Docs, PostHog, Cloudflare, vidIQ) | Not used | Same reading as the 2026-12-12 "Master branch pull" chat: no current Up Again job needs them |

**New finding worth a decision:** the page is written for "dog stairs for older dogs" (70 searches a month). Buyers
search "dog stairs for bed" and "dog steps for bed" (22,200 each). A title and heading change is a page change under
page_freeze: put to the owner, not made.

## Owner's answers, 2026-12-12 evening, and the draft
- Owner: business name as registered "Wavebreak8", the unofficial name "Up Again"; phone +972584016667; "it can
  show address"; reviews must stay ("Help me find a solution to 2 that still shows reviews"); "Hold on the paid
  search test" (calendar `up-again-paid-search-decision` holds).
- **Draft built, not live** (https://draft.upagaindogs.pages.dev, checked at 375 px; live page unchanged):
  - Footer and policies Contact: "Up Again, a trading name of Wavebreak8", Hadudaim 26, Yokneam Hatzafon 2062625,
    Israel (the address Merchant Center holds), phone, email. "Who we are" adds "trading as Wavebreak8" and the phone.
  - Reviews kept: the score, the photo and the three quotes stay in the reviews section. The star score beside the
    price is replaced by a link to them. The source is named: "994 ratings on Amazon, for a 4 step foam stair sold
    there under another brand. We matched it to ours by how it is built (read 1 December 2026)." Each quote reads
    "Amazon buyer, 5 stars". This reverses part of decision 1 of 2026-12-08 (names taken off), on the new evidence of
    the second refusal; it also stops saying "these same steps", which the record (q-0170) holds only as a match by
    build, not a certainty.
- **Still to do after the yes:** publish (`bash cloudflare/upagain/deploy.sh main`); in Merchant Center, business name
  shown to customers vs registered name, phone added, customer service link to the policies Contact; then request the
  third review (allowed from 2026-12-13).
- **Own reviews, the lasting answer:** Google Customer Reviews (free, inside Merchant Center) asks real buyers after
  delivery and is the route to seller ratings Google accepts. Not set up: it needs an order and its opt-in on the thanks
  page; proposed for after the first sale.

## Done on the owner's "yes", 2026-12-12 about 20:10 UTC
- Published live (`deploy.sh main`, deployment 23d0cfdf, IndexNow 200); upagaindogs.com page and policies read back
  with the address, phone and "Amazon buyer, 5 stars".
- Merchant Center 5918500434, Business info: phone +972 584016667 (Israel) saved and read back. Customer service URL
  stays https://upagaindogs.pages.dev/policies (the claimed shop; it now carries the contact block). Email there is
  still the owner's Gmail while the page shows hello@upagaindogs.com: not changed, not part of the yes.
- Third review: not yet possible ("You can request a review again on 13 Dec 2026"). Calendar `up-again-merchant-center`,
  due 2026-12-13.
- Owner "change", 2026-12-12 about 20:15 UTC: Merchant Center customer service email changed from the owner's Gmail to hello@upagaindogs.com, saved and read back. Merchant Center now matches the page: name, address, phone, email.
