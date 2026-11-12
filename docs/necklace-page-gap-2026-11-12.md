# The necklace page against its eBay rivals: why 513 visits made no sale (2026-11-12)

Asked by the owner on 2026-11-12 ("I want to continue filling up the gaps"), after
`docs/mark-gaps-2026-11-12.md` left one thing unproven: whether the necklace ads' clicks reach the listing.
Read-only. Nothing live changed. **B** is backed by a read, **G** is Claude's guess.

## 1. The clicks arrive. The page loses them. B
| 2026-11-07 to 2026-11-11 | Count | Source |
|---|---|---|
| Link clicks on the two ads | 339 | Meta, per ad set |
| Visits to the listing from outside eBay | 513 | eBay's traffic report (`analytics_report.py`) |
| All visits to the listing | 536 | same |
| Sales | 0 | same, and `sales_report.py` |
eBay counts more outside visits than Meta counts clicks, so the plan's "clicks that do not arrive" case is ruled
out (the extra visits may be repeat loads or the free posts; not checked). At the plan's break-even of 0.60% of
clickers, 513 visits would bring about 3 sales, and none at all would happen about 1 time in 20. So this is
close to proof that the page, not the ad, is where the dad leaves.

## 2. What he sees if he looks around. B
One eBay search on 2026-11-12, "to my daughter necklace from dad message card", as a buyer in Chicago, first 50
results (49 rivals and ours; saved read, 1 of the day's reads):
| | Ours | The 49 rivals |
|---|---|---|
| Price | $34.99, free shipping | middle price $34.99 |
| Ships from | Israel | 40 from the US, the rest China and Vietnam |
| Latest delivery date shown | 2026-12-01, 19 days away | middle 9 days away (41 show a date); 31 arrive by 2026-11-24 |
| Seller score | 85.7% from 30 | 31 are 99% or more with at least 10 ratings |
**16 rivals beat us on all three at once:** $34.99 or less, 99% or more, and here within 9 days. One seller with
2,838 ratings at 99.9% has six such listings at $34.00 to $34.99, arriving 2026-11-16 to 2026-11-20.
Limits: one search, one postcode, one day; eBay's search order is not what an ad visitor sees first; whether
eBay shows rival items on our page to a signed-out phone visitor could not be seen (eBay refused the cloud
browser with a 403).

## 3. What this means
- The dad who clicks our ad lands on the dearest-to-trust offer for this gift on eBay: the same price as the
  US sellers, 10 days slower, from a seller he has less reason to trust. No ad fixes that.
- **More ad money on this listing as it stands is not advised** once the test ends on 2026-11-14. The same holds
  for the 3 pack ad, which lands on the same seller and the same slow dates.
- Lowering the price does not close it: a China seller at $24.99 and one at $20.53 are already there, and at
  $24.99 our worst case a sale would fall by about $8.50. G: price is not why he leaves.

## 4. How the rivals do it, and the one new idea. G, prices unverified
Most of the US rivals sell the same kind of love knot necklace on a printed card. That is the mark of a US
print-on-demand jewelry maker: a company in the US that prints the card, boxes the necklace and ships each
order as it comes, so the seller holds no stock. ShineOn is the one named most often; third-party blogs quote a
base price near $13.40 for a necklace with a custom card (not ShineOn's own page, shipping not included, not
checked for eBay sellers).
- **What it would give:** US delivery in about a week with nothing bought up front. The trust plan costed only
  bought stock ($136.51 to $197.83 plus a warehouse); this path has no stock cost.
- **What it would cost:** margin. Today's landed cost is $7.47 and the worst case a sale is $15.88. At a base
  price near $13.40 the worst case falls to about $10 before the maker's shipping; if that is $4 to $5 a
  parcel (G), to about $5 to $6, under the $7.00 floor at $34.99. So it probably needs a higher price, and US
  rivals do sell at $39.89 to $87.95. All of this waits on a real quote. It would not pass the paid ads
  margin rule at any of those costs under about $52.
- **What still blocks it:** the same eBay rule as US stock. This account may not list an item as located in the
  US without eBay's approval (`docs/us-suppliers.md` section 6). Listing it as located in Israel while it ships
  from the US would be a false location and is not an option.
- **So the next step is the same free one:** card A, the question to eBay, now with one line added about a
  maker that ships to order. The old 956 character draft in `docs/us-suppliers.md` section 6 is replaced by
  this one, 984 characters, inside the form's 1,000. The owner sends it: Seller Hub, Help, "Message
  support", asking for a member of the team.
  > Hello. My username is wavebreak8 and my account is registered in Israel. I would like to list some items as located in the United States and shipped to US buyers from there. I understand this needs approval under the overseas warehouse policy, and I want to apply correctly before I spend anything. The products would be women's wristwatches, necklaces and fashion accessories.
  >
  > Could a member of your team please confirm:
  > 1. Exactly which documents you need from me.
  > 2. Whether I can apply with a signed warehouse agreement before any stock is there, or whether you need an invoice or proof that stock has arrived.
  > 3. Whether the same approval applies, and can be given, when a US company makes each item to order and ships it from the US, so I store no stock.
  > 4. Which document type to choose on the "Send us documentation" page.
  > 5. How long a review usually takes, and how I am told the result.
  > 6. Whether approval covers my whole account, one address, or one category.
  >
  > Thank you.

## 4b. Would a faster AliExpress supplier solve it? Read the same day (owner's question). B
**Correction first:** the parcel ships from China, not Israel. "Israel" is only what eBay prints as the item's
location, from the account's registered address (eBay refused a China location, `docs/delivery.md`).
One AliExpress search through the API, "to my daughter necklace from dad love knot message card", 13 matches,
the 12 with the most orders read with their shipping to the US:
- **All 12 ship from China. None has a US warehouse option.**
- The fastest read 6 to 13 and 7 to 12 days. Our supplier (1005013097806077) read 8 to 13 today.
- So the best a supplier swap can do is about 1 day, and the date eBay shows would stay near 2 weeks, because
  the store's rule adds 2 days to buy and 1 spare, and eBay's "from outside the US" setting pads it further
  (the fastest setting tested shows a latest date 15 to 19 days out, `docs/delivery.md`).
- A faster supplier would also leave the other two gaps as they are: the 85.7% seller score and the
  "located in Israel" line.
Limits: one search phrase, the first in-stock option of each item, and AliExpress only.
**CJdropshipping's US stock could not be searched (owner asked, 2026-11-12).** The key is in the session, but CJ
answered every search with code 1600014, "Your API access has been disabled", and names the page that switches
it back on: cjdropshipping.com, My CJ, Authorization, API. That is an account setting, so it is the owner's.
CJ's public search page asked for a human check, which was not worked around. Once the access is back on:
search US stock for "daughter" and "necklace" with `cj_screen.CJ.search`, keep the message card necklaces, read
US units for each option and the US to US freight.

## 5. Not done
- No maker's real price, shipping cost, delivery time or terms was read. Opening an account or accepting terms
  is the owner's.
- Whether the 99% US sellers are in fact print-on-demand was inferred from the product and the delivery dates,
  not confirmed.
- The seller score itself: nothing here moves it. Its path is `python scorecard.py runway`.

Sources: third-party lists naming the makers and the quoted base price,
[Branvas](https://branvas.com/blogs/news/print-on-demand-jewelry-suppliers),
[The Clever Business](https://thecleverbusiness.com/?p=108980),
[Bootstrapping Ecommerce](https://bootstrappingecommerce.com/best-print-on-demand-jewelry-suppliers/).
