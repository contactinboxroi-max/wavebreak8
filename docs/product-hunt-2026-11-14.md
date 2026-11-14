# Product hunt in Meta's Ad Library, Mark's way (2026-11-14)

The owner asked: "why not find more, better products, build more, better pages, and run more, better ads?",
then said "yes" to running Mark Builds Brands' product search (`docs/mark-docs-2026-11-12.md`, section 1; the
step `docs/mark-gaps-2026-11-12.md` row 7 called "Never run"). These are findings, not authorization: a new
page, a new listing, an ad and any spend each need the owner's yes. Judged by Claude, not `route.py` (no
checkable right answer). **B** is a read, **G** is Claude's guess.

## The plain answer
- **Two products came out with advertisers behind them and a supplier cost that clears his current line ($30
  between price and landed cost, price 3 times landed cost): a rolling knife sharpener and a toenail clipper
  for seniors.** B on the ad counts and the costs, G on "the same kind of item": no photo was compared.
- **Neither is proven for us.** The library shows that others advertise, not that they profit, and nothing in
  this store has sold from an ad yet.
- **It is 2 products, not the 5 asked for.** 12 of his 20 searches were run, and his first step was shortened.
- **The store's past research holds almost none** (the same day's screen, further down).
- **Neither of the two sits in a passionate market, and a second pass that started from keen crowds found the
  opposite problem:** woodworkers have the crowd, the pain and long-running advertisers, but a single tool
  bought from AliExpress does not clear the $30 line (one near miss, the miter saw protractor). Nothing found
  has pain, passion, proof and margin at once. The second pass is further down.
- **A third pass over 13 more crowds found one product with all four on paper: a neck light sold to knitters**
  (Lumos, advertising since January 2024, $54.95; $12.51 landed, so $42.44 between and 4.39 times). Its weak
  point is that the same kind of light sells on Amazon at about $20 to $30. The third pass is the last section,
  with a table of the five products side by side.

## How it was done, and how far it can be trusted
- **His step 1, shortened (G).** He asks for 30 narrow painful problems across 8 families, then the 5 strongest.
  Claude picked 6 by judgment without writing the 30: thick toenails an older person cannot cut, back hair a
  man cannot reach, dull kitchen knives, a dog afraid of nail trims, fear of cutting a baby's nails, pet hair
  on furniture. Problems that sell only on a health claim were left out, because the store's rule bars a claim
  the product's record does not show.
- **His step 2.** Meta's Ad Library, United States, active ads, exact phrase, read logged out in the built-in
  browser on 2026-11-14, about 14:20 to 15:20 UTC. The first 40 to 60 ad cards of each search were read:
  advertiser, start date, how many ads share the creative, where the ad sends people. A brand's total is
  Meta's own "~N results" on that advertiser's page in the library. No ad was watched.
- His paid search tool is not connected, so there is no performance score. The library shows no spend and no
  sales.
- **His four filters:** the ad lands on a one-product page; 100 to 500 active ads; sells from its own site; a
  standard supplier carries it.
- **Supplier cost:** AliExpress keyword search through the store's own reader (`winner_match.ae_search`,
  `ae_cost`), cheapest option in stock plus freight to the US, read the same hour.
- **Not read:** what Amazon, Walmart or eBay charge for either product; any patent or design right; what each
  AliExpress "set" contains; supplier reviews; whether the supplier item is the advertiser's item.

## The 12 searches
| Search (exact phrase) | Results | What it showed |
|---|---|---|
| thick toenails | about 350 | Truviona leads; a wave of copy stores since September |
| toenail clipper | about 68 | The same sellers, plus 2 and 3 piece clipper sets |
| back shaver | about 85 | BakBlade, a Sakerplus sales page, many throwaway pages |
| back hair | about 870 | Mostly women's facial hair products; BakBlade again |
| rolling knife sharpener | about 280 | Hatori, Tumbler, Horl, Curent |
| dull knives | about 7,000 | Tumbler and Hatori on top |
| dog nail grinder | about 19 | Temu and review sites. No market |
| baby nail trimmer | about 3 | No market |
| pet hair remover | about 710 | Uproot Clean, PurePath |
| without bending | about 1,400 | Slip-on shoes mostly; one toenail clipper; a hip surgery recovery kit |
| hard to reach | about 13,000 | Mixed; an inspection camera store stood out |
| endoscope camera | about 320 | Enjoyaitlife, Cozy Hoome, copy stores since November |

## The brands against his filters
| Brand | Product | Active US ads | Oldest ad seen | Lands on | His filters |
|---|---|---|---|---|---|
| Hatori Knives | Rolling knife sharpener | about 360 | Jun 17, 2026 | Its own product pages and two article pages | Pass |
| Truviona | Toenail clipper for seniors | about 88 | Mar 4, 2026 | One product page (80 of the 80 ads loaded) | Just under 100 ads; the rest pass |
| Tumbler | Rolling knife sharpener | about 120 | Oct 11, 2025 | A product inside its shop | In range, an established brand |
| Curent | Rolling knife sharpener | about 43 | Sep 8, 2026 | Its home page | Fail: under 100, home page |
| BakBlade | Back shaver | about 26 | Dec 10, 2025 | Its home page | Fail: under 100 |
| Uproot Clean | Pet hair remover | about 2,600 | Jun 23, 2025 | Sales pages | Fail: over 500 |
| PurePath | Pet hair glove | about 1,200 | Apr 15, 2026 | A sales page | Fail: over 500 |
| Cozy Hoome | Inspection camera | about 310 | Oct 27, 2025 | A product page | In range; whether it is a one-product store was not read |

## Candidate 1: the rolling knife sharpener
- **What it is:** a roller with a grinding disc and a magnetic block that holds the knife at 15 or 20 degrees.
- **Advertisers (B):** Hatori, about 360 active ads, the oldest seen from Jun 17, 2026, with two article style
  pages in front of the product page (`/pages/adv11shpnr`, `/pages/adv01shpnr`), which is Mark's own pairing.
  Tumbler has advertised it since Oct 11, 2025. Horl, which calls itself the original, since Jul 30, 2026.
- **Hatori's US price (B, its page with `?country=US`):** $79.95 for the sharpener, the block, one extra disc and
  a leather strop; $119.95 for the larger kit. Its page claims 250,000 buyers and 4.6 from 514 Trustpilot
  reviews; those are its claims, not read at Trustpilot.
- **Supplier (B):** AliExpress 1005010044055062 (4,000+ orders, rating 98.0): SET-A $11.33, SET-B $11.49, freight
  $1.99, 7 to 13 days, so $13.32 and $13.48 landed, over 1,000 in stock each. AliExpress 1005008845882086
  (5,000+ orders, rating 92.5): A Set $13.59, B Set $13.75, the same freight. Spare discs $3.69 to $5.79.
- **Against his line:** at $79.95 and $13.48 landed, $66.47 between and 5.93 times. At $49.95, $36.47 and 3.71
  times. Both pass. The strop was not sourced and the set's contents were not read.
- **Against it (G unless marked):** Horl's "original" claim suggests a patent or design right: not checked, and
  it must be before anything is built. Two large brands already own the search. Dull knives are an annoyance,
  not a pain felt now. A $13 tool sold at $80 lives or dies on whether it works: no review was read.

## Candidate 2: the toenail clipper for seniors
- **What it is:** a clipper with an angled head, a long lever handle, a wide jaw and a catcher for clippings.
- **Advertisers (B):** Truviona, about 88 active ads, the oldest seen from Mar 4, 2026, all to one product page.
  Around it at least 9 other pages advertise the same kind of clipper, most started September to November
  2026 (Vontario, Copenrain, Everyneeding, Botheloquent, Riveloop, Creclockdit, Guecea, Nuvellihome, Forubom);
  EZPIK's page sends people to Amazon.
- **Truviona's price (B, its page):** $39.99 for one; the same $39.99 for two, marked "Most Popular"; $69.96 for
  four. 90 day return. It claims 8,462 customers.
- **Supplier (B):** AliExpress 1005008198132327 $3.99 plus $1.99 freight, $5.98 landed (1,000+ orders, rating
  95.5, 40 in stock, 6 to 10 days); 1005012254611828 $4.98 landed (243 orders, 996 in stock); 1005009148723179
  $8.49 with free shipping (800+ orders, 152 in stock, 9 to 16 days). The range read was $3.82 to $8.49.
- **Against his line:** one at $39.99 and $5.98 landed, $34.01 between and 6.69 times. Two for $39.99, the offer
  buyers are steered to: about $9.97 for two if the freight stays $1.99 (not read), so $30.02 and 4.01 times.
  It passes, with nothing to spare on the two-piece offer.
- **For it (G):** a real problem felt today by older people, who are Facebook's heaviest users; the result shows
  in one photo; it is small and cheap to post.
- **Against it:** Truviona's page says "Suitable for arthritis or joint pain". The store's rule bars that
  wording unless the product's record shows it; what can be said is the long handle, the jaw opening and the
  angled head, once the supplier's spec is read. Under 100 ads by his own filter. A wave of copy stores
  arrived this autumn. What shops charge for such a clipper was not read, and price against others is where
  10 of 13 of our products fell short (`docs/ad-product-research-2026-11-11.md`).

## Seen and dropped
- **Back shaver:** BakBlade about 26 ads, a Sakerplus sales page since Sep 1, 2026, many throwaway pages.
- **Pet hair remover:** the two leaders run about 2,600 and about 1,200 ads, far over his 500.
- **Inspection camera:** a live market (about 320 results) that the "hard to reach" search surfaced. A tool, not
  a pain. Not costed.
- **Dog nail grinder, baby nail trimmer:** about 19 and about 3 results. No market.
- **Hip surgery recovery kit** (Piventra, since Jun 22, 2026): medical. Not pursued.

## Side read: message gifts (Claude's shortcut, run before switching to his method)
Five searches. Mark rates love and belonging as harder to sell than a painful problem, and our necklace has
513 visits and 0 sales, so this is kept as a record, not a recommendation. Brand totals were not read.
- **"to my son"** (about 22,000 results): the sellers push bracelets, not necklaces. Cherish These, a braided
  leather bracelet, 17 cards and 35 ads, since May 10, 2026. Summoraft, a tiger eye bracelet, 16 cards, since
  Apr 2, 2026. Top 5 Gifts, a tiger eye bracelet, since Jul 27, 2025. Worthy Always, a necklace, since
  Jul 27, 2025. We already list a tiger eye bracelet ($22.40, landed $6.36, `listings.json`).
- **"to my wife"** (about 14,000): Ziella, 29 cards and 62 ads, since Aug 13, 2025, a necklace with the couple's
  names on it. A personalised item, which our supplier route cannot be relied on to fill.
- **"to my granddaughter"** (about 4,200): a "hug ring" from four sellers (Hope Rings, Svere, Clever Jewelry
  since Nov 4, 2025, Coco Jewelry since Jan 26, 2026).
- **"to my mom"** (about 8,000): mostly unrelated brands. One gift seller, Bae and Friends, since Jul 21, 2026.

## Not done
- 8 of his 20 searches, and the written list of 30 problems.
- Shop prices for both candidates (Amazon, Walmart, eBay), supplier reviews, a photo match between the
  advertiser's item and the supplier's, and any patent or design right on the rolling sharpener.
- No ad was watched. Which idea each advertiser leans on is still to read (and to watch properly, with sound,
  before anything is said about it).
- Brand totals for the gift advertisers and for Horl.

## The same day's screen of the store's own records
- `listings.json`, 93 offers on 84 listings: at $30 and 3 times, 0 pass. At the older $25 line 4 pass: the
  vintage oval watch ($29.41, 3.92 times), the Christmas projector night light ($27.71, 3.35), the daughter
  black card necklace ($27.52, 4.68), the 20mm jubilee bracelet ($25.56, 3.99).
- `product data/batch_log.md`, 2,795 lines with a selling price and a landed cost: 281 clear $25 and 3 times, and
  275 of those failed the store's checks. Of the 98 with a reason tag: 39 a different item, 21 a brand, 20 a
  smaller pack than the eBay listing, 7 stock, 11 other. In that log a large margin is mostly a sign that the
  supplier's item is not the item that sells. Some landed costs there exclude freight.
- **One leftover:** the To My Son cross necklace passed every check on 2026-10-19 ($39.45, landed $10.54, card
  22ee1362) and was voided only because 5 listings had been approved that day. Never proposed again; the
  supplier facts are from that day.

## Second pass, the same day: keen crowds first (owner: "are these passionate markets?", then "yes")
The owner asked whether the two candidates sit in passionate markets. They do not: the clipper is a need with no
crowd around it, and the sharpener's keen crowd is probably not its buyer (G, nothing read). Mark wants a painful
problem **in** a passionate market, and the first pass picked problems by pain alone. So step 1 was redone from
the crowd side: a crowd that spends on its hobby, then its named annoyance, then a small tool for it.

**Method.** One Ad Library search by the tool's name for each of 12 crowds (same settings as above, between
15:25 and 16:20 UTC), then each promising brand's total, its page and price, and the AliExpress cost. About 13 more crowds
Claude listed were not searched in this pass (they were searched the same evening, third pass below): bird watchers, jigsaw puzzlers, pickleball players, guitar beginners, home
espresso, gardeners, RV owners, horse owners, aquarium keepers, knitters, houseplant keepers, runners, cyclists.

| Crowd | Search | Results | What it showed |
|---|---|---|---|
| Woodworkers | corner clamp; woodworkers | about 80; about 1,300 | Two brands in his range, below |
| Anglers | fishing line spooler | about 120 | Beyond Braid (about 340 ads, a fishing line brand) and 5 copy stores since November. The spooler sells at $18.99, so the gap cannot reach $30 |
| Golfers | golf swing trainer | about 74 | Plane Swing (34 ad cards since Aug 25, 2026, a large hoop); 13 Under Golf's TA25 at $159.99, its own device, about 33 ads plus partner pages. Not sourced |
| Dog owners | dog car seat | about 230 | FirmPaw seat cover, about 25 ads since Nov 9, 2025; hard seat extenders (bulky) |
| Grillers | grill brush | about 330 | An electric brush, most ads started November 2026; Grill Rescue. Not costed |
| Sourdough bakers | sourdough starter | about 680 | Starter sellers and kits. No tool brand in range |
| Chicken keepers | chicken coop door | about 71 | Copy stores only, all started Nov 5 to 11 |
| Hummingbird lovers | hummingbird feeder | about 1,200 | A retail chain and review-site pages |
| Skiers | heated socks | about 210 | An established brand and medical angles; a battery item. Skipped |
| Crocheters | crochet hook | about 600 | Yarn brands |
| Car detailers | foam cannon | about 780 | Established car care brands |

**Woodworkers: the crowd, the pain and the advertisers are all there (B).** r/woodworking has about 5.7 to 6.2
million members by two third-party trackers (not Reddit's own figure). The named annoyance in the ads: a joint out
of square, a hinge drilled in the wrong place, a wrong miter angle, each one a ruined piece of wood.
- **Fivalo:** about 240 active US ads, the oldest loaded from Sep 15, 2024. A shelf of small tools, each ad to
  its own product page: a 35mm hinge jig (15 of the 62 ads loaded), a countersink bit set (15), steel squares (8),
  drawer front clamps (5), scribing clamps (4).
- **Bevis Wood Club:** about 110 active US ads, the oldest loaded from May 16, 2026: a miter saw protractor (22 of
  79), a corner clamp set (22), a stair tread template tool (15), an angle finder (7), a tool roll (7). Its page
  says it ships from New Jersey in 1 to 3 business days and claims 4.9 from 393 reviews.
- So these are not one-product brands. They are **one crowd, one name, a shelf of tools**, with 2 and 3 set
  bundles and add-on offers on every page.

**But single pieces from AliExpress do not clear his line (B on prices and costs; the item match is by title):**
| Tool | Their price | AliExpress landed | Between | Times | His $30 and 3 times |
|---|---|---|---|---|---|
| Corner clamp set, 4 aluminum squares (Bevis) | $59.97 | $45.78 (1005005544292121, 4 pack) | $14.19 | 1.31 | Fails |
| Stair tread template tool (Bevis) | $59.97 | $30.78 (1005009357366651) | $29.19 | 1.95 | Fails |
| Miter saw protractor (Bevis) | $34.97 | $7.58 (1005005460370346, black) | $27.39 | 4.61 | $2.61 short |
| The same, 2 pack | $58.97 | about $13.17 (freight for two not read) | $45.80 | 4.48 | Passes |
| 35mm hinge jig (Fivalo) | 88.50 shekels, about $27.98 at the 2026-11-12 rate (82.17 shekels = $25.98); the US price was not shown | $8.98 (1005008060475107, Type-B) | about $19.00 | 3.12 | Fails |

**What the two passes say together (G):** nothing found has all four of pain, passion, proof and margin. The first
pass gave margin and proof without passion (the clipper, the sharpener). This pass gave passion, pain and proof
without margin on a single piece. The woodworking brands make their money on bundles, add-ons and stock bought in
bulk and held in the US, none of which a single piece from AliExpress gives us. The one opening seen is the
protractor sold as a 2 pack. The store's own closest to pain and passion together is still the 20mm jubilee
bracelet (`docs/ad-product-research-2026-11-11.md`), which has no advertiser.

**On the owner's brand question the same day** ("each product gets its own brand while we distribute all as
Wavebreak8"): the advertisers read on 2026-11-14 are either one product under its own name (Truviona, Hatori) or
one crowd under one name (Fivalo, Bevis). None sells unrelated things under one store name. Claude's advice was
yes, try a name on one page first (the masks, whose ads are not on yet), with no invented maker's story and a
footer that says who sells; no measure shows a name alone lifts sales. Nothing was built or decided.

Sources for the crowd size: https://thehiveindex.com/communities/r-woodworking/ ,
https://painonsocial.com/subreddits/carpenters

## Third pass, the same day: the 13 crowds not yet searched (owner: "search the other 13")
Same method as the second pass, between 15:25 and 16:20 UTC, after the second pass: one search for each crowd (the crowd's own name where
the ads address it, a tool's name otherwise), then the promising brands' totals, pages, prices and supplier cost.

| Crowd | Search | Results | What it showed |
|---|---|---|---|
| Knitters | knitters | about 1,700 | **Lumos Knitting Light**, one product, below. The rest are yarn sellers and gifts |
| Jigsaw puzzlers | puzzle board | about 360 | Puzzle Port (about 270 ads, since Jul 23, 2026), All4JIG (since Dec 4, 2025). A large board: AliExpress $30.99 to $38.29 plus $1.99, and 36 to 50 days to arrive. Fails |
| Gardeners | gardeners | about 7,500 | Haus and Garten pruning shears, about 12 ads, an article page in front. Under 100. Seeds and gifts otherwise |
| RV owners | rv owners | about 2,200 | Sofyre, a mouse repeller, 17 cards and 93 ads since Sep 18, 2026: a pest claim the store cannot make. Roof covers (bulky) |
| Cyclists | cyclists | about 3,300 | Saddles (Ascent, Sierna). Not sourced |
| Pickleball players | pickleball players | about 980 | Shoes and insoles. No small tool |
| Bird lovers | bird lovers | about 1,700 | Gifts; Birdbuddy's camera feeder |
| Guitar players | guitar players | about 590 | Gifts, lessons, books |
| Horse owners | horse owners | about 750 | Supplements, boots |
| Plant lovers | plant lovers | about 1,000 | Gifts, a seed calendar |
| Runners | runners | about 23,000 | Shoes, apps, a knee band |
| Aquarium keepers | fish tank | about 1,600 | Unrelated ads |
| Home espresso | espresso tamper | about 4 | No market |

### The knitting neck light: the first find with all four, on paper
- **What it is:** a soft loop worn round the neck with a small light at each end, pointed at the hands.
- **Crowd (B, search summaries, not opened):** 28.8 million US knitters and crocheters in a 2016 craft industry
  figure, 45 million in a yarn maker's 2023 report. The two do not agree; either is a large crowd.
- **Pain, in the seller's own buyer quote (B):** not seeing the stitches in the evening, most of all with dark
  yarn.
- **Advertiser (B):** Lumos, about 75 active US ads (under Mark's 100), the oldest loaded from Jan 25, 2024, so
  close to three years of advertising. 67 of the 75 ads loaded go to the light's own page. Its price: $54.95 for
  one, $89.90 for two, $129.85 for three, ten colors. Its page says free 2 to 5 day shipping from Arizona and
  claims 150,000 customers.
- **Supplier (B):** AliExpress 1005007594151139 $10.52 plus $1.99, $12.51 landed (700+ orders, rating 97.0, three
  light colors, 26 and 31 in stock, 6 to 11 days). 1005009939246957 $9.58 landed (800+ orders, rating 89.7, 907
  in stock). 1005007749458049 $13.44 landed (700+ orders, rating 96.1).
- **Against his line:** at $54.95 and $12.51 landed, $42.44 between and 4.39 times. Passes.
- **Against it:**
  - **The same kind of light sells on Amazon at about $20 to $30,** and at $13 to $15 on deal days (search
    summaries of deal sites, 2026-11-14, not opened; the best seller there is Glocusent). At $29.99 the gap on
    $12.51 is $17.48. The margin exists only at Lumos's price, and nothing shows a new seller can charge it.
  - Lumos's page says "ophthalmologist-approved" and "immediate relief on back pain". The store cannot say
    either. What can be said is what the supplier's record shows: the light colors, the brightness steps, the
    battery.
  - Lumos ships from US stock in 2 to 5 days. Ours would take 6 to 13 from China.
  - The supplier's lights are black or white; Lumos's ten colors are part of its offer. Matched by title only.
- **What it shows about names (G):** Lumos sells at about twice Amazon's price a light of the same kind, named
  for one crowd. That is the strongest sign seen today that a name aimed at one crowd can carry a price.

### The owner's word on the line, and what it does not cover
Owner, 2026-11-14: "29.19 is close enough to 30 so I'm fine with that" (the stair tread tool). Noted: a gap a
little under $30 is acceptable to the owner. The stair tread tool still fails the other half of Mark's rule:
its price is 1.95 times its cost, against 3 times, so $30.78 of every $59.97 goes to the supplier before any ad
is paid for. By the owner's reading the miter saw protractor ($27.39 between, 4.61 times) is the closer fit of
the two.

### Where the three passes leave it (G on the ranking)
| Product | Crowd | Pain | Advertisers | Between, times | Weakest point |
|---|---|---|---|---|---|
| Knitting neck light | Yes | Yes | One brand since Jan 2024, about 75 ads | $42.44, 4.39 | Amazon sells the kind at $20 to $30 |
| Miter saw protractor | Yes | Yes | Bevis, about 110 ads | $27.39, 4.61 | $2.61 under $30; one tool on a shelf of several |
| Rolling knife sharpener | Partly | Mild | Hatori, about 360 ads | $66.47, 5.93 | Patent not checked; two large brands |
| Toenail clipper for seniors | No | Yes | Truviona, about 88 ads | $34.01, 6.69 | No crowd; health wording we cannot use |
| Stair tread tool | Yes | Yes | Bevis | $29.19, 1.95 | Half the price goes to the supplier |

25 crowds have now been searched. Not done for any of the five: shop prices read first hand, a photo match with
the supplier's item, supplier reviews, and no ad was watched.

Sources for this pass: https://tnna.org/resources/Documents/TNNA%202016%20Market%20Summary%20FINAL.pdf ,
https://crafttribeonline.com/knitting-stats ,
https://slickdeals.net/f/19988928-prime-glocusent-80-hour-rechargeable-neck-reading-light-w-3-colors-6-brightness-levels-gray-12-99-free-shipping ,
https://www.today.com/shop/glocusent-neck-reading-light-review-t289002
