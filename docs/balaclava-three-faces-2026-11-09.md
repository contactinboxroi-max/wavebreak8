# Funny face balaclava: a three-face listing (research, 2026-11-09)

The owner asked "Yes, three faces" after the ad research (`docs/balaclava-ad-research-2026-11-09.md`) showed that
the market sells three faces and groups, and we sell one face, one at a time. These are findings, not
authorization: a new listing, ending the live one, its photos and its price each need the owner's yes.
Listing research: `docs/balaclava-research-2026-11-09.md`. Judged by Claude, not `route.py`.

## The plain answer
- **All three standard faces are at our own supplier, in stock, at about $3 each.** No new supplier is needed.
- **One order of three masks costs barely more to ship than one mask.** The supplier's shipping read $4.62 for
  1, 2, 3 or 4 masks. That is where the money is: three masks in one order make about $17.90 at worst, against
  $3.47 for one.
- **It has to be a new listing, and the live one has to end.** eBay does not allow two listings of the same
  item, and nothing eBay publishes says a live single listing can be given options.
- **Proposed shape:** one listing, pick a face (toothless grin, moustache, cigarette) at $18.00 each, plus a
  fourth choice, "all 3 faces", at a pack price. The pack is what an ad could afford to sell.

## The three faces at our supplier (AliExpress 3256813129266143, Nice Attire Store, read 2026-11-09)
| Face | Supplier option number (sku) | Its label on the page | Price | Stock |
|---|---|---|---|---|
| Toothless grin (ours today) | 12000060836292657 | Color 2 | $2.99 | 8,425 |
| Moustache | 12000060836292656 | Color 1 | $2.95 | 9,618 |
| Cigarette, white eye panel, grey neck | 12000061066096355 | Color 10 | $3.15 | 9,978 |
| Cigarette, other versions | 12000061066096354, ...361, ...360 | Color 1, 5, 4 | $2.99 to $3.09 | 9,882 to 9,999 |
- The supplier lists 121 faces, and the page labels repeat ("Color 2" names 15 different faces), so **only the
  sku number names a face**. Every order must pick by sku and photo, as the record already says for ours.
- These three are the same three the competitors show together (the most copied ad is a picture of exactly
  them) and the three LuxArmy sells by name.
- The same supplier also has Christmas faces (Santa, reindeer, snowman, $3.45 to $4.09). Not researched: no
  sales evidence was read, and the store's Christmas order-by date is about Dec 5.
- Store rating as read: item as described 4.4, 221 reviews averaging 4.6, 3,000+ sold.

## Shipping for more than one mask (AliExpress API, 2026-11-09)
Toothless grin, to the US: 2 masks $4.62, 3 masks $4.62, 4 masks $4.62 (YunExpress Standard, 6 to 14 days). One
moustache mask: $4.62. **Not read:** three different faces in one cart (the read takes one option at a time),
and the cigarette face alone (the API refused a quick repeat read). The cart at checkout is the authority.

## The money (`list.net_at_tax`, worst case: a buyer at the highest US tax, 13.5%)
Masks at $3.00 each, shipping $4.62 an order.
| What the buyer buys | Buyer pays | Our cost before tax | Worst case with eBay's 12% ad fee | Without it |
|---|---|---|---|---|
| 1 mask | $18.00 | $7.62 | $3.46 | $5.91 |
| 2 masks, the store's 5% volume discount | $34.20 | $10.62 | $11.30 | $15.96 |
| 3 masks, 10% volume discount | $48.60 | $13.62 | $17.90 | $24.52 |
| "All 3 faces" pack at $34.99 | $34.99 | $13.62 | $8.45 | $13.21 |
| "All 3 faces" pack at $39.99 | $39.99 | $13.62 | $11.92 | $17.37 |
| "All 3 faces" pack at $44.99 | $44.99 | $13.62 | $15.40 | $21.52 |
- For scale: the necklace, the product the Meta ads run on, makes $15.88 at worst. A three pack at $39.99 without
  eBay's ad fee is in the same range, so a Meta ad for the pack has the same odds on paper as the necklace's,
  and the necklace's ads had not sold by the last read. One mask at $18.00 never had those odds.
- Competitors' three: LuxArmy $57.90 (buy 2 get 1 free), Rodent Lab $49.98, three of the cheapest same-face eBay
  listing $35.85. So $39.99 sits under the stores and near eBay's floor.
- Whether eBay's volume discount counts masks across different faces in one listing is **not known** (eBay's
  page for it would not load). A pack sold as its own choice does not depend on that.

## What eBay allows
- **Duplicate listings.** eBay's policy page: "We don't allow more than one fixed price listing of an identical
  item at the same time from the same seller." It also tells sellers to put variations in one listing. So the
  live toothless grin listing cannot stay beside a three-face listing that includes it.
- **Adding options to the live listing.** Not stated on any eBay page read today, and the store's own record
  (`docs/owner-decisions.md`, the mop holder pilot) found the same and went with a new listing. Both option
  listings the store has made (mop holder, fishing pliers) were new listings, with the old one ended the same day.
- **Offers to watchers do not work on a listing with options** (the same record).

## What ending the live listing costs
- Its "3 sold" count and its 4 watchers. A new listing starts at zero, and the sold count is one of the things
  buyers see against competitors showing 13 to 29.
- Its place as a KEEP listing, and its seat in test t5 (it would drop out).
- The Pinterest pin and the posts that link to it: the store's own rule removes posts for a listing that ended,
  and new ones would be needed.
- eBay showed it only 43 times last week, so the search standing being given up is small.

## Honesty limits for the new listing (to write into its product file)
- Each choice ships exactly the face in its own photos. The current record bans the word moustache because we
  ship only the grin; the new record would allow it for the moustache choice only.
- Polyester, one size, covers head, face and neck, a light fabric panel over the eyes: only what the supplier
  record shows. Never thermal, fleece, windproof or wool, whatever competitors say.
- The cigarette is printed on the fabric. On eBay that is a picture, not tobacco. For a Meta ad it is a risk:
  Meta restricts tobacco in ads, competitors show this face anyway, and one of their networks was disabled for
  reasons not shown. An ad of ours could lead with the grin and the moustache.
- Whose faces these are is unknown (a photo of a real person, or computer-made). Every seller uses them; noted.
- Photos: our own composed pictures for each choice, built from the supplier's option photos, as today.

## Proposed listing, for the owner to change
| Choice | Price | Supplier sku |
|---|---|---|
| Toothless Grin | $18.00 | 12000060836292657 |
| Moustache | $18.00 | 12000060836292656 |
| Cigarette | $18.00 | 12000061066096355 |
| All 3 Faces (3 masks) | $39.99 | one of each |
Title idea, to settle with the title research: funny old man ski mask, realistic face balaclava, 3 faces.
Steps if the owner says yes: a product file with options (`products.py` handles them), photos for each choice,
a NEW_LISTING card showing price, cost and title, then on its yes: end the live listing and publish the new
one, the same day, one after the other. The title change held on 2026-11-09 becomes part of this.

## Not checked
- A real cart with three different faces (shipping, and that the three skus can be bought together).
- Which face sells most: eBay shows one sold count for a whole listing.
- The US view of eBay search (Browse reads were at 0 today).
- Whether our supplier's mask has the soft lining the competitors' videos show.
