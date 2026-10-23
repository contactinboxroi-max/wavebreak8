# Etsy: gift stationery, digital downloads

Written 2026-10-24, the day the line entered the charter. The goal, the gauge, the price band and
the stop rule live in `product data/autonomy/charter.json` (goal 9, `etsy-first-sale`). This file
holds how the work is done and what was read from Etsy, and nothing that the charter already says.

## Why this line, and why nothing from eBay carries over
Etsy permits only what the seller makes or designs, so the eBay catalog, the AliExpress suppliers
and shipping have no role here. The product is a file and Etsy delivers it to the buyer itself,
which is the whole reason this channel was chosen (`docs/owner-decisions.md`, 2026-10-21).

## What Etsy's own data said, read 2026-10-24 with the API
- Supply is enormous in the broad niches: 3,410,758 active listings for printable wall art, 865,129
  for digital planner, 261,491 for printable gift tags.
- A median newly created listing gets **zero views**. The long tail is dead, so a broad niche cannot
  be entered by adding one more listing to it.
- Narrow occasion searches still give a new listing a chance. Top decile of listings created in the
  last 120 days, views per day: gift tags 21.9, journal pages 30.1, wedding signs 49.3, gift card
  holders 18.0. Strongest new example: a gift card book at 2,894 views and 112 favorites in 18 days.
- These are top-100 relevance samples, not a census, and they are season-shaped (Halloween and
  Christmas results dominated late October). Direction, not proof.

## The corrections this makes to the 2026-10-12 review
That review rejected Etsy printables on four grounds. "No shop exists" is false: the shop is
Wavebreak8, renamed 2026-10-21. The other three are answered by the goal and its stop rule, not
ignored: demand data is now read from Etsy itself; the pass rule is a weekly change with a retire
after two failures, which can fail; and the attention question is the 20 minute cap.

## What is sold first
Gift card holders and gift tags, three designs per round, priced $6 to $10, listed one at a time.

## The weekly loop
1. Read views and favorites for each live listing. This needs the API key only.
2. Sort each listing into one of three states: invisible (no views), seen but ignored (views, no
   favorites), wanted (favorites or a sale).
3. Change exactly one element: invisible gets new tags and a new cover; seen but ignored gets a new
   price or cover; wanted gets a clearer description and file list.
4. Two failed changes retire the design. Retiring is cheap; a third attempt is not.
5. Record what worked (tags, price, cover) with the outcome, so the next design starts from our own
   result rather than a guess.

## What the API can and cannot tell us
- With the API key alone: the shop row (sales count, live listings, reviews), each listing, and its
  views and favorites. `python etsy.py shop` and `python etsy.py sales`.
- With OAuth (`transactions_r`, `listings_w`): per-order receipts and fees, and publishing.
- Not available at all: units sold per listing. Reviews, favorites and views are the only proxies,
  and they must be described as proxies.

## Access
`python etsy.py auth` prints the one-time authorisation link, `python etsy.py finish <code>` saves
the refresh token to `.env`. The access token lasts 1 hour and the refresh token 90 days, so weekly
use keeps it alive and a lapse costs one more click. The callback URL is registered as
`https://wavebreak8.pages.dev/etsy-callback`; it must match exactly, https and no trailing slash.

## Still unknown before the first listing
- Etsy's current fee table. Their fee page answered 403 without JavaScript on 2026-10-24, so it is
  read in a browser before any price is set, never quoted from memory.
- Etsy's rules on AI-assisted designs and what a listing must disclose about them.
- The shop's own policies (digital delivery, returns) must be filled in before listing.
- Cover images: for a digital product the cover is the product, so it is made properly and is never
  a mock-up of something the buyer does not receive.
