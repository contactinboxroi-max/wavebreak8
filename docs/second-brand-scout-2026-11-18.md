# A product for a second brand: first scouting pass, 2026-11-18

Owner, 2026-11-18: "Yes, and start scouting candidates". Reading only. Nothing here opens an account, lists a
product or makes a film: each of those is its own yes, and the gate is in the charter
(`second_brand_min_sales`, `docs/owner-decisions.md` 2026-11-18).

Marks: (M) read by Claude today, (S) somebody else's claim, (G) Claude's guess.

## What a candidate has to be
1. A joke or a surprise you get in two seconds with the sound off (`docs/instagram-brand-research-2026-11.md`).
2. Somebody else's Reels of it have passed 1,000,000 plays (S), so the look is known to travel.
3. Not tied to Christmas or Halloween: a new brand could not start before December.
4. No famous person, character or logo on it. No health claim.
5. A supplier on AliExpress with stock and delivery to the US.

## Where the names came from
Ryze AI's table of 20 Instagram stores that each sell one novelty product through Reels (S;
get-ryze.ai/blog/organic-ai-dropshipping, published 2026-10-31, data pulled 2026-11-08, read 2026-11-18 through a
page reader). Ryze sells a video tool and has a reason to make this look good. It shows plays only, no sales.
Its figures by kind of product, over 84 top Reels (S): pet products 16 of 20 passed 1,000,000 plays; gag gifts
and novelties 7 of 15; a pet wearing or using the product 12 of 13; a prank or reaction skit 11 of 15.
vidIQ was not used (off by the owner's word, `docs/continue-work.md`). A plain web search found nothing usable.

## The six that pass points 3 and 4, with today's supplier reads
Supplier figures (M): `aliexpress_api.py`, product and freight calls, ship to US, 2026-11-18. They are the search
and API price for one unit, not a cart total, and no option photo was compared with the Reels. Raw replies:
`product data/ae_api/`.

| Product | Store that sells it this way (S) | Their numbers (S) | Supplier item | Price | Shipping | Days to US | Stock |
|---|---|---|---|---|---|---|---|
| Grinning muzzle for dogs | @woofs_mile | best Reel 12,700,000; middle Reel 752; 7,500 followers | 1005013140278458 | $2.59 to $6.99 by size | $4.20 | 6 to 13 | 9,997 |
| same | | | 1005013143398006 | $5.05 to $13.05 by size | $1.99 | 9 to 14 | 97 |
| Slippers shaped like bare feet | @bigfooties.co | best 7,300,000; middle 17,800; 64,900 followers | 1005008273408269 | $8.27 to $8.98 | $1.99 | 9 to 14 | 20 |
| same | | | 1005008186016550 | $8.87 | $1.99 | 6 to 12 | 9 |
| same | | | 1005007561866719 | $9.73 | $1.99 | 6 to 12 | 13 |
| Nun costume for cats and dogs | @wistfulpaws.usa | best 48,100,000; middle 619; 42,700 followers | 1005009512565688 | $6.55 to $6.99 | $1.99 | 9 to 14 | 1,998 |
| same | | | 1005013054555588 | $6.45 to $6.65 | $1.99 | 9 to 14 | 296 |
| Centipede costume for cats | @oddcats.store | best 9,900,000; middle 11,100; 3 of 13 over 1,000,000 | 1005013395467582 | $9.95 | $1.99 | 7 to 13 | 85 |
| same | | | 1005012509255245 | $10.87 | $9.46 | 11 to 17 | 50 |
| Rolling mesh ball for cats | @rollymewofficial | best 6,200,000; middle 712,000; 13 of 30 over 1,000,000 | 1005013463345652 | $18.72 to $25.19 | $1.99 | 9 to 14 | 20 |
| same | | | 1005013372540128 | $20.29 | $33.25 | 6 to 13 | 50 |
| Inflatable ride-on costume | @trump_grab (theirs shows a politician: not ours to copy) | best 3,400,000; middle 79,600 | 1005009234095378 (capybara) | $45.68 | $1.99 | 6 to 12 | 1 |

Stock is the first option's, not the whole item's. No option ships from the United States.

## Dropped, and why
- Mrs Claus costume, Santa rider dog costume, Christmas dog hoodie, Halloween cat costumes, ghost drone: point 3.
- Red light nasal mask: a health claim.
- Gag sweaters and ski masks (@cheeksupply.trunks): the masks are the first brand; the sweaters found were Christmas.
- Wearable beer jacket: the search returned belt holsters only, no jacket. Not found is not "does not exist".
- LED nail clippers for pets, tap to pay wand, sink puck, nail stickers: useful or a gadget, not a two second joke (G).
- Inflatable ride-on: one unit in stock at $45.68, and the other read had 0 in stock.

## Claude's order, and what it rests on (G)
1. **Rolling ball for cats.** The only store whose ordinary Reel is big (middle 712,000), not one lucky Reel.
   Against it: the dearest ($18.72 to $25.19), bulky, 20 in stock at the supplier read, and a cat inside a
   ball outdoors raises a safety question nobody here has looked at.
2. **Grinning muzzle for dogs.** Closest to the masks: the same joke on a dog, cheapest, deep stock. Against it:
   the one store selling it has a middle Reel of 752 on 30 Reels a week, so one Reel carried it. A muzzle is a
   restraint, so what the listing may say needs care.
3. **Bare feet slippers.** A person wears them in public, as with the masks. Against it: sizes, and 9 to 20 in
   stock at each supplier read.
The two cat costumes share the muzzle's weakness (middle Reels of 619 and 11,100) and are Halloween in the
buyer's mind.

## Not done
- No price anybody sells these at was read, so no margin is claimed.
- No supplier photo was looked at beside the stores' Reels.
- No stores outside Ryze's table were found. Its table is one seller's list.
- No reviews, no safety read, no check of eBay for the same items.
- The second step is in the calendar: `second-brand-scout-step2`.
