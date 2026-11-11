# Funny face balaclava: how to sell more of it (research, 2026-11-09)

The owner asked "Start the balaclava research" after the listing sold its third unit. These are findings, not
authorization: the title change, any price change and any supplier change each need their own yes.
Listing 960018509670, `product data/products/funny-face-balaclava-grin.json`. Judged by Claude, not `route.py`.

## The plain answer
- **eBay shows it ten times less than in its first week**, while visits from outside eBay hold steady.
- **Its title lacks the words buyers type.** eBay's own search suggestions and 46 of 62 competing titles say
  "Old Man" and 45 say "Realistic". Ours says neither, so a search with either word normally cannot find it.
  Ours carries five words no competitor uses: Toothless, Grin, Halloween, Costume, Adult.
- **Price is not the problem.** The same face sells at $11.95 to $19.99, and the best seller of it is the dearest.
- **"Gag gift" and "white elephant" words are not supported.** eBay suggests nothing for them with ski mask.
  Claude raised them earlier the same day; the evidence does not back them.
- **The cheaper supplier of the same face is not usable now**: our face read 0 in stock there the same evening,
  and its photo differs from ours at the eyes (see the last section).

## Our own numbers (`analytics_report.py`, read 2026-11-09)
| Week | Views | From outside eBay | Showings on eBay | Sales |
|---|---|---|---|---|
| Oct 5 to 11 | 81 | 18 | 456 | 1 |
| Oct 12 to 18 | 38 | 13 | 230 | 0 |
| Oct 19 to 25 | 23 | 12 | 119 | 1 |
| Oct 26 to Nov 1 | 24 | 14 | 90 | 0 |
| Nov 2 to 8 | 21 | 15 | 43 | 0 |
Whole window Oct 5 to Nov 8: 187 views, 65 from outside eBay, 938 showings, 2 sales. The third sale came Nov 9.
A new listing's first-week burst fades store-wide (`docs/traffic.md`), and Halloween ended, so not all of the fall
is the title.

## What buyers type (eBay's search box suggestions, read 2026-11-09; no volumes are given)
- "funny ski mask": funny ski masks, funny ski mask balaclava, funny face ski mask, custom funny ski mask, ski mask
  funny, funny realistic face ski mask, funny old man ski mask, old man ski mask funny.
- "ski mask" (the plain word): "ski mask funny" is in its ten suggestions.
- "funny balaclava": funny face balaclava, funny ski mask balaclava. "old man ski mask": old man ski mask funny,
  funny old man ski mask.
- Nothing suggested for: toothless ski mask, gag gift ski mask, funny full face mask.

## What competing titles say (eBay search "funny ski mask", first 62 of 449 results)
Read in the built-in browser, which shows eBay as seen from Israel. Our listing does not ship to Israel, so our own
rank could not be read, and US buyers see a different order. Titles are the same everywhere.
Words in the 62 titles: funny 60, ski mask 58, balaclava 57, 3D 52, winter 52, old man 46, realistic 45, print 43,
full face 41, novelty 10, halloween 4, gift 3, costume 2, toothless 0, grin 0, adult 0.
41 of the 62 begin with "Old Man".

## The listings that sell this same face (item pages read 2026-11-09)
| Item | Price | Sold | Watching | Seller | Note |
|---|---|---|---|---|---|
| 377533339322 | $19.99 | 29 (10 on Oct 5) | 44 | 9,017 feedback, 98%, Top Rated Plus, Hong Kong | "Funny Ski Mask for Men Balaclava Realistic Face Mask Winter Costume Cover" |
| 237101925470 | $13.50 (was $16.50) | 13 (2 on Oct 5) | 11 | 76 feedback, 100%, China | several faces in one listing; title says "Realistic Old Man Face" |
| 407313707821 | $11.95 (was $12.94) | 14 | 12 | 187 feedback, 100%, China | several faces in one listing |
| 237098796918 | $17.50 (was $18.50) | 5 | 13 | 76 feedback, 100%, China | title says "Wool blend", which our record bans |
| ours 960018509670 | $18.00 | 3 | 4 (Nov 8 read) | 30 feedback, 85.7%, Israel | |
A sold count on a listing with several faces covers all of them, not only ours. The moustache "Old Man" face, a
different print, is the cheap crowd: many copies under $10.

## The proposed title (79 characters, passes the honesty guard in a `title_set.py` dry run)
Now: `Funny Face Balaclava Toothless Grin Ski Mask Full Face Halloween Costume Adult`
New: `Funny Old Man Ski Mask Realistic Face Balaclava Toothless Grin Full Face Winter`
- Adds Old Man, Realistic, Winter. Keeps Funny, Face, Ski Mask, Balaclava, Toothless Grin, Full Face.
- Drops Halloween, Costume, Adult. Halloween stays in the item details (Theme), Adult in Department.
- Left out on purpose: "3D" (52 of 62 use it; the record does not show it) and every banned word.
- "Old Man" describes the printed face (bald, wrinkled, grey beard; eBay's own picture text calls it an "aged
  man's grin"). The record's honesty block does not mention age, so this word is the owner's call.

## Two costs of changing it
1. **It is in test t5** (`t5-page-gaps-2026-11`), in the unchanged half, judged on showings from Nov 2 to Nov 30
   and read Dec 1. A title change now spoils its data point: 32 listings would be left in that half instead of 33.
   Waiting to Dec 1 misses the Christmas window (the store's order-by rule is about Dec 5).
2. **It is a KEEP listing** (sold within 56 days). A title change is a visibility fix and starts a 28 day count.
   Nothing proves the new title brings more showings: the store's 2026-11-08 read named seller record and delivery
   as the larger gaps.

## Not done yet
- **The US view.** eBay's Browse reads were at 0 for the day, so our rank for these searches and the twins' recent
  sales pace as US buyers see them were not read. Next read after the daily reset.
- **The cheaper supplier: checked the same evening, not usable now** (owner "Yes check it"; AliExpress API, about
  21:20 UTC). AE 3256813186222034, One Cart Market Store: item as described 4.6 (ours 4.4), 19 reviews averaging
  4.9, 600+ sold. It sells 3 faces. Option A (sku 12000060977238044) is our toothless grin, and it read **0 in
  stock** (41 that morning), price $2.95, and the shipping read answered "delivery not available". Option B is
  the moustache face our record bans (123 in stock, $2.89); option C is a grey face with a cigarette (164,
  $2.85); both ship for $1.99 in 7 to 12 days. Two more differences from what we show: option A's photo has an
  open eye slot where our photos and description show a light fabric panel over the eyes, and the supplier
  calls the fabric "ice silk" where our record says polyester. So even back in stock it is not a straight swap:
  the photos and the description would have to be checked against it first. Review texts were not read.
- **Season.** No search-trend source was read for when funny ski mask demand peaks.

## Part 2: the US view, read 2026-11-11 (eBay Browse, buyer location US zip 60601)
Our listing 960018509670 is not in the first 400 results for any of the three searches: "funny ski mask"
(2,406 results), "funny old man ski mask" (997) and "funny face balaclava" (2,548). Best Match through the
API carries no personal history and no promoted placements, so it is the plain order, not a screenshot.
The rivals against the 2026-11-09 table:
| Item | Price now | Sold now | Change since 2026-11-09 |
|---|---|---|---|
| 377533339322 | $19.99 (3 options) | 29 (14 + 9 + 6) | none |
| 237101925470 | $10.99 to $13.50 (4 options) | 13 (8 + 3 + 2 + 0) | none; the cheapest option is now $10.99 |
| 407313707821 | $11.95 to $13.95 (24 options) | not summed in this read (options read 0 to 5 each) | price range unchanged at the low end |
| 237098796918 | $10.99 to $17.50 (4 options) | not summed in this read (options read 0 to 3 each) | the cheapest option is now $10.99 |
| ours 960018509670 | $18.00 | 3 | none |
What it means: in two days none of the same-face listings sold more, ours included, and ours is not shown
to a US buyer within 400 places for the words buyers type. Being found is the gap, before price. The title
words most rivals carry ("old", "man", "realistic") are still missing from ours; the title card waits for
the owner, as decided 2026-11-09. Still open: free videos that spread and US buyer words (video search
credits return 2026-12-03).
