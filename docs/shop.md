# The gift shop: wavebreak8.pages.dev/gifts (drafted 2026-10-31)

The owner asked for an own online shop, free, without Shopify (2026-10-31), then said "Go ahead
anyway" past the goal 3 hold on new channels, and asked for it built and advertised the way Alex
Hormozi and Markbuildsbrands would. This file is the shop's one home: the offer, the money, how an
order is handled, and the launch plan. NOTHING HERE IS LIVE until the owner says yes to the deploy,
and nothing here is a charter goal until the owner says yes to the goal at the end.

Page: `cloudflare/pages/public/gifts/index.html`, photos in `gifts/img/` (copied from `kit images/`,
our own files). Privacy: `cloudflare/pages/public/privacy.html`, section "Our gift shop".

## 1. The offer, built on Hormozi's Grand Slam Offer

His rule is one starving crowd and one offer, not a catalogue. The crowd: a US buyer who needs a
Christmas gift for a woman in their life, under $35, and fears that a cheap online gift arrives
looking nothing like the photo. That fear is the one this store already answers on every listing
("Everything that ships is listed above"), so it is the offer's centre.

| His piece | On the page |
|---|---|
| Dream outcome | "A Christmas gift for her, chosen in two minutes, with no surprises when she opens it" |
| Perceived likelihood (proof) | "What ships" on every gift; the oval watch's 4.9 stars from 281 reviews at the supplier, with its read date |
| Time delay | Real window, 13 to 33 days, the one eBay shows on these listings (`docs/delivery.md`) |
| Effort | Five gifts only, each tagged with who it is for |
| Risk reversal | 30 day full refund, return shipping covered (the same words as the roman watch listing) |
| Bonus / bundle | $5 off two or more gifts |
| Urgency, real only | Order by 2026-11-21 (33 days before 2026-12-24); after it the bar says it may arrive after Christmas |

Left out on purpose: fake scarcity ("only 3 left"), fake reviews, any claim a product file bans.
Every block passes its product's `honesty` lists (checked 2026-10-31: 0 banned words, every required
line present, 0 dashes).

## 2. The money (PayPal Israel rate card, read 2026-10-31)

PayPal fee on a US buyer: 4.40% + 1.00% cross-border = 5.19% with VAT, plus $0.35. Converting USD to
ILS adds 2.95% with VAT. Worked below at 8.14% + $0.35. Landed cost is the product file's
`costBeforeTax` x 1.135, the same figure `verify.py` prints. Prices are set from cost, not from eBay
data (expansion review principle 7).

| Gift | Price | Landed | PayPal | Net |
|---|---|---|---|---|
| daughter-love-knot-necklace-card | 34.99 | 11.00 | 3.20 | 20.79 |
| led-rose-couple-dome | 29.99 | 10.03 | 2.79 | 17.17 |
| vintage-oval-watch-gold | 34.99 | 10.08 | 3.20 | 21.71 |
| gold-oval-dainty-watch-roman | 24.99 | 9.13 | 2.38 | 13.48 |
| heart-bracelet-braided-red | 16.99 | 7.88 | 1.73 | 7.38 |

The $5 two-gift discount comes off the order's total net. Not subtracted: refunds, and the owner's
time per order.

## 3. How an order is handled (by hand)

`order_prep.py` reads eBay orders only, so a shop order is placed by hand:
1. PayPal emails the owner: items, buyer name, US address.
2. Check the PayPal amount matches the prices above (the page builds the order in the browser).
3. Place the AliExpress order to the buyer's address, the same part and option as the product file.
4. Send the buyer the tracking number by replying to the PayPal receipt (the page promises this).

Know before launch: PayPal can hold a new seller's money for up to 21 days, so the owner pays
AliExpress before PayPal pays out. US state sales tax is not collected on this page.

## 4. Advertising

**Hormozi's order: free first, paid only once it converts.** His Core Four: warm outreach, content,
cold outreach, paid ads.
1. Warm: the owner messages people they know who have family or friends in the US, with the link.
2. Content: the shop link goes in the Instagram bio and on the gift posts in the daily Meta batch
   (goal 7 cards). Pinterest pins point at the gifts page (goal 6): Pinterest is where US buyers
   search "gifts for her" in November.
3. Cold: gift guide writers, one personal email each, owner-sent.

**Markbuildsbrands' method (rows 21, 32, 33 of `docs/instagram-saves.md`):** write the research,
buyer, offer and beliefs documents first (sections 1 and 4 here), then run two kinds of Meta ads:
"direct" (the product and the offer) and "indirect" (a small story). His emotion is the one the buyer
already feels; here it is the worry of giving a gift that disappoints.

Drafts, all using our real photos:
- Direct 1 (necklace photo): "To My Daughter, Love, Your Dad. A love knot necklace on its card, in
  its box. $34.99, free US shipping. Order by Nov 21."
- Direct 2 (watch on a wrist): "A small gold tone watch she will actually wear. $34.99. 30 day full
  refund."
- Indirect 1: "Last year's gift looked nothing like the photo. This year, every gift says exactly
  what is in the box."
- Indirect 2 (rose photo): "She will turn the light on every night. Pink rose dome, batteries not
  included, we say so up front."

**Where his method breaks the owner's own rules, and what the drafts do instead:**
- AI made product pictures break "only real footage of what actually ships" (principle 10). The
  drafts use our own photos only.
- His paid ads break "free plans and no paid boosting until profits can be reinvested"
  (principle 9). Running any paid ad is the owner's money and the owner's decision.
- Shame and guilt hooks that promise results ("12 years of acne ... in 9 days") break the honesty
  bar. The drafts promise only what the product file shows.

**If the owner chooses a paid test**, Hormozi's math sets the stop rule: an ad sale must cost less
than that sale's net. Proposed: $5 a day for 7 days on Direct 1 and Indirect 1, set up and paid by
the owner in Meta Ads Manager. Stop at $35 spent with 0 sales; keep going only while cost per sale
stays under $13.48 (the lowest net above).

**Never:** the shop link in an eBay listing, an eBay message or anything sent to an eBay buyer, and
no eBay buyer data used to market the shop. That is eBay's off-platform rule, and on this account a
policy hit is terminal (`docs/account-standing.md`).

## 5. Owner only (paying, terms, accounts)

1. A PayPal business account (opening one accepts PayPal's terms). Then create a REST app in the
   PayPal developer dashboard and send the Client ID, which is public and safe to share. The Secret
   is never needed and never goes in chat.
2. Say yes to the deploy: the gifts page and the privacy update go live on the existing free
   Cloudflare Pages project, with the home page and privacy page kept in the same deployment
   (`docs/ebay-api.md`).
3. Any paid ad: the owner's money and the owner's Meta Ads Manager.

## 6. Charter goal, as proposed (not written to the charter until the owner says yes)

Goal 10, the gift shop: 3 sales on wavebreak8.pages.dev/gifts by 2026-12-24. Dial SHOP_DEPLOY ask
(each change to the live page shown first). Money floor: $1.00 net per sale after PayPal's fees
(every gift clears it, lowest $7.38). Stop rule: if the page has been live 14 days with 0 sales, one
thing changes (the offer or the traffic, never a lower price); if the next 14 days also bring 0
sales, the shop goes back to the drawer. Paid ads only with the owner's yes and the stop rule in
section 4.
