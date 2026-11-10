# Etsy: gift stationery, digital downloads

**STOPPED 2026-11-10 (owner "Yes, stop all four", 2026-11-10; `docs/owner-decisions.md`).** No new designs, no weekly changes, no Etsy posts or pins, and
nothing is asked of the owner. The 18 listings stay live until they expire, about 2027-02-23, and the daily check
still counts a sale (charter goal 9). Read that day: 24 views, 0 favourites, 0 sales. Everything below is how the
line ran until then, kept as the record. It comes back only on the owner's word.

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

## Print it or send it (added 2026-10-24)
Every kit delivers three files, not one: the 8-page print PDF, a 4:5 card image and a 9:16 story
image. The images carry the design and the greeting with no name lines, so they can be texted,
posted or emailed as the gift tag itself. That adds a second buyer and a second occasion at no extra
cost: someone with no printer, or someone sending a gift across an ocean an hour before candle
lighting. The listing copy says plainly that the images are not editable, the same as the PDF.
The title ends "or Text It" and the tags include `text a gift tag` and `print from phone`.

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
- With OAuth (`transactions_r`, `listings_r`, `listings_w`, `listings_d`): per-order receipts and fees, publishing, and
  swapping a live listing's file and photos (`etsy_publish.replace` reads the old file and deletes it;
  the first grant of 2026-10-24 lacked `listings_r` and the 2026-10-26 swap answered 403 before any change).
- Not available at all: units sold per listing. Reviews, favorites and views are the only proxies,
  and they must be described as proxies.

## Access
`python etsy.py auth` prints the one-time authorisation link, `python etsy.py finish <code>` saves
the refresh token to `.env`. The access token lasts 1 hour and the refresh token 90 days, so weekly
use keeps it alive and a lapse costs one more click. The callback URL is registered as
`https://wavebreak8.pages.dev/etsy-callback`; it must match exactly, https and no trailing slash.

## Fees, read 2026-10-24 from Etsy's help pages
Sources: `help.etsy.com/hc/en-us/articles/115014483627` (listing, transaction, offsite ads) and
`.../115015628847` (payment processing by country). `etsy.com/legal/fees` itself answered 403
without JavaScript.

- Listing: $0.20, paid whether or not the item sells. A listing expires after 4 months and an
  auto-renew costs another $0.20.
- Transaction: 6.5% of the total order amount.
- Payment processing, Israel bank account: 4.5% plus 2 ILS per order.
- Currency conversion: 2.5% when the listing currency differs from the payment account currency.
  Etsy prices Israel's payment account in ILS, so a USD listing pays this.
- Offsite Ads: 15% of the order under $10,000 in the past 365 days, 12% at or above, capped at $100
  an order. A shop under $10,000 is enrolled automatically and may opt out (Shop Manager, Settings,
  Offsite Ads); at $10,000 it is enrolled for good (help.etsy.com article 360000338367, read
  2026-10-25). Whether Wavebreak8 is opted in is not readable with the API key: the owner reads it
  on that settings page. Enrolled does not mean shown: Etsy picks which listings it advertises.
- VAT on Etsy's own fees may apply to a seller in Israel. The first fee invoice is where that is
  read, not a guess.

Net per sale before any VAT on fees, with the conversion fee and after the $0.20 listing fee, at
USD 1 = ILS 3.1107 (rate read 2026-10-24, so 2 ILS = $0.64):

| Price | Fees | Net | Net as a share of price |
|---|---|---|---|
| $4.00 | $1.38 | $2.62 | 65% |
| $6.00 | $1.65 | $4.35 | 72% |
| $8.00 | $1.92 | $6.08 | 76% |
| $10.00 | $2.19 | $7.81 | 78% |
| $12.00 | $2.46 | $9.54 | 80% |

An order that arrives through an Offsite Ad loses another 15% of the price: at $10 that is $1.50,
leaving $6.31. The fixed 2 ILS is why a cheap item cannot work: at $4 it is $0.64, a sixth of the
price before any other fee. The $6 to $10 band keeps it between 6% and 11%.

## Still unknown before the first listing
- Etsy's rules on AI-assisted designs and what a listing must disclose about them.
- The shop's own policies (digital delivery, returns) must be filled in before listing.
- Cover images: for a digital product the cover is the product, so it is made properly and is never
  a mock-up of something the buyer does not receive.


The phone card was confirmed working on the owner's phone on 2026-10-24: the card renders, the names appear in italic serif, and the confetti falls. It lives at wavebreak8-card.pages.dev, a separate Pages project so the main site is untouched. The chosen design was the navy star.


## The avatar, chosen 2026-10-24
The owner asked to stop spreading and fix one specific buyer. The buyer is the long distance
grandparent: grandchildren far away, a parcel that arrives late, money sent instead, and the feeling
that money alone is thin. The product is Eight Nights, Eight Messages: eight cards with one prompt
each so the card is never blank, eight matching images to text, and a how to use page. $10, two
colourways. The prompt list lives in etsy_grandparent.py and is the actual product, not the paper.
Etsy numbers behind the choice: hanukkah gift for grandchild, 94 listings; long distance grandparent
gift, 1,064 listings with pen pal kits at $12.99 to $13.99. Small volume, real pain, already priced.


## The bundle, and the order of changes (2026-10-24)
The Hanukkah Table Bundle at $14 puts the blessings cards, the eight night cards and the gift kit
in one listing. Separately they list at $5, $10 and $8, so the bundle is a real saving rather than a
discount on nothing. The owner asked whether to try every idea at once. The answer kept: bundle,
guarantees and the card page loop are additive; covers change the only thing we can measure, so
they wait until after the 2026-10-31 read and rotate one listing at a time with the rest as control.
One new product family a week. Email capture on the card page needs a free form provider and a
signup by the owner; until that exists the page has no list, only the share loop.
