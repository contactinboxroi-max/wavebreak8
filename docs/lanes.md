<!-- Moved out of the root CLAUDE.md on 2026-09-22 by the ICM restructure, VERBATIM and unedited. The entry file routes; the shelf holds the content. Nothing here was rewritten, shortened or summarised. -->

## THE BUNDLE THESIS FAILED ITS FIRST DIRECT TEST. (2026-09-16, `lane_screen.py`)
This store's founding strategy is "differentiate via bundle kits, not single items". It had
never been tested against a measured alternative. It has now, and it lost.
`lane_screen.py` screened **40 candidate lanes we do not sell in, PLUS all 16 we do, through
the identical code path**, ranking each on the share of its Best-Match head that has ever sold
a unit (`estimatedSoldQuantity`, normalised per 30 days by listing age). The baseline is what
makes it readable: **median soldShare candidates 66.7% against ours 26.7%**, and median
best-listing-per-month **7.5 against 1.3**. Our 26.7% independently reproduces the 26% the
competitor research measured by a different route, which is the cross-check that says the
method is reading the same thing.
**THE DAMNING PART IS THE PAIRED COMPARISON, because it holds the product family constant:**
```
  single product lane        vs   our bundle lane in the same family
  dry-bag-single      86.7%       adventure-drybag-kit      40.0%
  dry-bag-single      86.7%       beach-dry-set-v4          33.3%
  snorkel-mask-single 86.7%       pro-dive-kit              33.3%
  fishing-pliers     100.0%       fishing-tool-kit          40.0%
  snorkel-gear-bag    66.7%       scuba-mesh-gear-bag-kit   40.0%
  swim-goggles        80.0%       pool-swim-kit              6.7%
```
Six for six, the SINGLE PRODUCT lane outsells the bundle lane we built beside it. That
corroborates the competitor research's "the winners are mostly single products, not curated
bundles" with our own measurement rather than someone else's.
**SELLER COUNT IS THE TELL WE ALREADY HAD AND NEVER READ.** Our dead lanes are THIN:
family-bundle 5 sellers, surf-changing-mat 5, dive-nav 11, kids-snorkel 12, swim-buoy 16, all
at 0 to 18% soldShare. The candidate lanes mostly carry 54 to 93. A bundle is by construction
a narrower query than its parts, so bundling manufactured the thin lane it then failed in.
`ctr_scout.py` saw this on dive-nav (11 active listings, we rank #2, we are cheapest, zero
clicks) and it reads as a general property now, not one bad lane.
**THE PRICE GATE IS THE CATCH AND IT IS REAL.** The highest-demand lanes are CHEAP, and this
account's cost structure punishes cheap: 15.54% effective fees + $0.40 fixed + 12% promoted.
luggage-scale (100% soldShare) has a $10.99 lane median, which leaves **$7.56 for goods and
profit**; swim-cap leaves $5.39. So demand does not equal buildable, and every candidate still
needs a BOM at a margin, which is still a rendered-cart question this container cannot answer.
**WHAT THIS DOES NOT SAY.** It is an ACTIVE-side read of the Best-Match head, so absolute
levels are flattered, identically for both sets. `estimatedSoldQuantity` is eBay's estimate.
n=15 per lane makes the aggregate solid and ANY SINGLE ROW noisy, so do not pick a lane off one
row. Full table in `product data/lane_screen.json`.

## THE DEEPER READ, SIX LANES AT n=40. (2026-09-22, `lane_deep.py`)
`lane_screen.py`'s shortlist re-read at **40 listings per lane instead of 15**, through the SAME
search, detail and keyword title filter (deliberately not the router's junk-filter, so the two
reads stay comparable). It adds the question the screen never asked: **can a slow shipper sell
here?** Our goods leave China and the live estimate is 13-33 days, while
`docs/competitor-research.md` measured delivery as a band that falls off past 20 days.
```
  lane                 sold n=15  sold n=40  best/mo  sample/mo  selling $  never-sold $  ship days  non-US (sell)  branded
  life-vest               80.0%      70.0%     19.5      44.1     60.99       56.10          4.0      4 (4)          96.4%
  trekking-poles          66.7%      42.5%     23.1      49.9     32.99       47.98          5        0 (0)          82.4%
  headlamp                73.3%      92.5%    177.2     924.5     12.59       84.99          6        1 (1)          16.2%
  kayak-seat              66.7%      55.0%     10.8      63.7     46.45       57.25          3.0      3 (0)          81.8%
  dry-bag-single          86.7%      67.5%     10.0      38.5     19.99       29.99          6        2 (1)          44.4%
  snorkel-mask-single     86.7%      47.5%      4.7      20.8     15.99       31.59          5        1 (1)          31.6%
```
(`ship days` is the median max-delivery estimate of the listings that sell. `selling $` is the
median price of the listings that have sold, which is the price the lane actually pays.)
**THE FINDING: THE BUYERS EXIST, AND THEY ARE BEING SERVED FROM US STOCK IN 3 TO 6 DAYS.** Only
**11 of 240** sampled listings declare a location outside the US, and only **6 of 240** carry a
delivery estimate over 20 days (3 of those sell). The one China-located listing that sells in
volume is a headlamp at **15 days, 10.1/mo, $10.91**, which is INSIDE the band. So a lane change
alone does not escape the delivery problem: in every one of these six lanes our 13-33 day
estimate would sit outside nearly every listing that sells.
**THE BIGGER SAMPLE LOWERED FIVE OF SIX, AS IT SHOULD** (deeper into Best Match is weaker), and
all six still sit above our own lanes' 26.7%, which was read on the easier 15-listing head.
**PER LANE, AT THE SELLING PRICE** (goods budget = what is left after fees, 12% promoted and a 20%
net margin, `lane_screen.price_gate`):
- **headlamp** is the only large lane (924.5 units/mo across 40 listings) and it is a price war:
  sellers median $12.59, goods budget **$6.20**, sellers' median feedback count 12,001, and the
  winners claim "25000LM" and "9900000LM", the same fake-lumen shape the dive-light lane rewarded.
- **life-vest** sells at $60.99 (budget $31.60) but 96.4% of the sellers are BRANDED and the
  leader is "Transport Canada Approved". A generic PFD cannot honestly carry that claim, and a
  flotation failure is a safety claim, not a returns problem.
- **kayak-seat**: one brand (Uimoso) holds 4 of the top 5, and all 3 non-US listings sell nothing.
- **trekking-poles**: zero non-US listings in 40. Budget $16.91 at $32.99.
- **dry-bag-single** and **snorkel-mask-single** are the only two where most sellers are
  UNBRANDED (44.4% and 31.6% branded) and where we already buy the product. Budgets $10.09 and
  $7.99, lanes small (38.5 and 20.8 units/mo across the sample).
**WHAT THIS DOES NOT SAY.** Same limits as the screen: `estimatedSoldQuantity` is eBay's
estimate, Best Match flatters levels, 40 rows is still a sample, and nothing here prices a BOM.
Rows with no ship estimate (multi-variation) are left out of the ship-days median, not counted
as fast. Full rows in `product data/lane_deep.json`.

## US-STOCK SUPPLIER SEARCH, FIRST PASS. (2026-09-22, `supplier_search.py --ship-from US`)
Why: the deep read above found the selling listings deliver in a median 3 to 6 days from US
stock. So the search is for AliExpress listings that ship FROM a US warehouse, which would make a
short delivery promise honest (see `docs/delivery.md`, Expedited section).
**Run from a cloud session and it worked for SEARCH pages** (13 searches, no CAPTCHA). Product
pages still hit the CAPTCHA wall from here (5 of 5), so no delivery date and no real price was
read. Signed out, so every price is either the new-shopper bait or the struck-through "was" price.
```
  lane                 budget  on-topic US  selling  units sold  FITS  CHECK  over
  dry-bag-single        10.09        5          2         70      1      2     2
  trekking-poles        16.91       27         13        242      1      4    22
  kayak-seat            23.97       48         25        794      0      1    47
  snorkel-mask-single    7.99       21         14         76      0      0    21
  headlamp               6.20       56         32      42294      0      4    52
  pool-float            18.80       30         18       1263      0      8    22
  packing-cubes          8.67       26         17        689      0     11    15
  landing-net            8.96        7          5         62      0      1     6
  phone-pouch-single     8.51       57         13        762      1     27    29
  camping-hammock       14.28       48         26       4298      1     12    35
  water-shoes            9.04       32         31        899      0      4    28
  cooler-bag            13.23       39         22       3503      0      9    30
  sup-pump              25.56       13         10        825      0      0    13
```
(Budgets: the first five at the lane's SELLING price from the deep read, the other eight at the
2026-09-16 screen median. "on-topic" = the same keyword filter as the eBay side, which is loose:
phone cases pass as phone pouches, climbing buckles as hammocks.)
**THE FINDING: US-WAREHOUSE SUPPLY EXISTS BUT IS THIN AND MOSTLY TOO DEAR.** In most lanes the
majority of on-topic US listings are `over` even at the bait price. Kayak seat is boat seats,
snorkel mask is mini scuba tanks, headlamp is branded Sofirn at $16 to $30 bait against a $6.20
budget, SUP pump is all over. Sold counts on US listings are mostly tens, not thousands.
**THE SHORTLIST, picked by eye from the CHECK/FITS rows (off-topic rows dropped).** Each needs a
SIGNED-IN desktop read of: the "Ships from: United States" option selected, the exact variant we
would sell, that variant's price and shipping, and the delivery date.
```
  lane             id                 sold  bait-was        note
  dry-bag-single   3256807973542906     51  6.41-12.82      "PVC Bag With Phone Touch Dry Bag 5L 2L"
  trekking-poles   3256812679592472     20  11.35-22.70     same title as the next, likely 1 pole vs pair
  trekking-poles   3256812168091417     20  4.13-23.56
  camping-hammock  3256812713054149     10  6.56-12.16      FITS even at the "was" price
  water-shoes      3256812679604406    147  5.50-33.38      sizes: a multi-variation listing
  water-shoes      3256811807683616     29  7.73-27.72
  packing-cubes    3256811912214100     20  5.19-40.76      7/8/9 pc set
  pool-float       3256812050059317      6  15.44-48.73     XL with canopy
  headlamp         3256812781549956    142  1.28-18.67      budget only 6.20, price-war lane
```
**WHAT THIS DOES NOT SAY.** No real price, no delivery date, no stock depth per variant. A US
warehouse listing can still carry a slow variant, and the kayak seat showed a default-variant
price can be an expired promo. Rows and full card data in `product data/supplier_search.json`
(entries with `"ship_from": "US"`).

**TREKKING POLES: BOTH SHORTLIST IDS ARE ONE POLE, AND THE LANE SELLS PAIRS. (2026-09-23)**
The two ids are the same YILAN-printed pole from two stores (identical image set). Evidence it
is ONE: every per-colour photo shows one pole with one set of tips and states "WEIGHT:
0.57lb/270g", and the API's `package_info_dto` reads gross 0.28 kg, 51x11x3 cm. The API has no
quantity field, so this is read off the seller's own images plus weight, not a declared count.
The eBay side, re-read the same day through `lane_deep.py`'s search and filter (n=40): 13
titles say pair / 2x / 2 pcs (9 of them sell, median $29.99), **ZERO say single**, and the
lane leader is "2x Trekking Poles ..." at $22.99 with 1,369 sold. So a like-for-like pair costs
2 x $10.12 = **$20.24** against a goods budget of $11.66 at $22.99, $15.33 at $29.99 and $16.91
at $32.99 (`lane_screen.price_gate`, fees 15.54% + $0.40). A pair clears the gate only at about
**$39.34** or higher. Also: the pole carries a printed brand (YILAN), which the listing would
have to handle honestly.

**CAMPING HAMMOCK 3256812713054149: PRICED OUT BY RESELLERS OF THE SAME ITEM. (2026-09-23)**
What it is, off the API reply and the seller's 6 description photos: ONE striped canvas-cotton
rope hammock, 240x80 cm, with a drawstring bag and two plain white ropes (the photos show no
tree straps, although the title says "Tree Straps"). Listed as "Double / 2 Person" and "450
lbs", on a width of 80 cm. The API's own properties contradict the description (Material =
Nylon, Type = Hammock Straps & Belts). Store "item as described" 4.2. Package 0.637 kg.
**It is not in the camping lane.** `lane_screen`'s camping-hammock query, re-read n=40: 0 of 40
are canvas or cotton; the lane is nylon hammocks with tree straps, 19 of 32 unlabelled rows
selling at a median $25.98. The $14.28 budget on the shortlist came from THAT lane.
**Its real lane is "cotton canvas hammock"** (1,130 active, n=40, 13 selling), and it is full
of this exact product: "2 Person Double Hammock Cotton Canvas with Tree Straps Patio Garden",
one row even carrying "red240X80cm". Those clones sell at **$15.58 to $17.99**, the leader
$16.99 at 18.8/mo. Our cost is $6.87 + $2.99 shipping = **$9.86**, and `price_gate` (fees
15.54% + $0.40, 12% promoted, 20% net) needs **$19.56** to clear it: $9.56 budget at $18.99.
So it loses on price to the sellers already moving it, before the honesty problems above.

## US-STOCK SEARCH, SECOND PASS: 18 MORE LANES. (2026-09-23)
`supplier_search.py --ship-from US` on every `lane_screen` candidate not searched on 09-22
(life-vest skipped: safety claim). 18 searches, 0 CAPTCHA. **0 rows FITS on the card; 41
on-topic rows read CHECK**, many at the $1.09 new-shopper bait. 19 plausible ones were read
through the AliExpress API (`aliexpress.ds.product.get` + freight, US ship-to). Result rows in
`product data/us_stock_reads_20260923_newlanes.json`.
```
  passed on cost           api cost  US days  stock   what it actually is
  neck-pillow  ...778719351   5.96    3-9     300    INFLATABLE, lane is memory foam; 0 sold, 0 reviews
  rash-guard   ...913059876   7.13    4-10    23865  short-sleeve UPF T-shirt; store "as described" 3.8
  beach-towel  ...804505122   4.26    3-9     19     40x80 cm gym towel, 1 sold
  backpack-wp  ...005795807  14.59    3-9     5      90L, Amazon A+ description copied, 0 sold
  compr-socks  ...942143069   9.25    3-10    142854 3-pair ANKLE socks, BROTHOCK brand, "20-30 mmHg"
  swim-goggles ...598555344   4.54    3-9     1      stock 1
```
Over on cost: luggage scale $18.83, the other neck pillow $13.50, cooksets $14.84 / $16.95, the
two women's rash guards ($15.46 shipping each), OutdoorMaster goggles $8.84, speaker $11.46. No
quote (505/506): one cookset, the picnic mat, two sock listings. One glove listing: 604 "All
SKU Unsaleable".
**THE SAME TRAP AS THE HAMMOCK, FIVE TIMES OVER: a US-stock row that passes the price gate is
usually a DIFFERENT PRODUCT from the lane that set the gate.** So each survivor was re-read
against the eBay lane of what it actually is (n=30, `lane_deep` search and detail):
- **inflatable neck pillow: 3,456 active, 24 of 30 selling, 47.1 units/mo, median selling
  $12.99.** Cost $5.96 needs $12.12 at a 20% net (`price_gate`, 15.54% + $0.40, 12% promoted).
  16 of 24 selling listings sit at or above that. A single at $12.99 nets about $3.05 (23.5%);
  the 683-sold leader is $12.82. The two-pack leaders ($13.97 to $14.98) are out of reach, since
  a two-pack costs $11.92. **THE ONE CANDIDATE THAT CLEARS EVERY CHECK RUN SO FAR**, and it is
  thin: the supplier listing has 0 sales and 0 reviews, carries a "Feliztrip" brand property,
  and its photos were not read (main images 403 from here, description empty), so what is in
  the box is unconfirmed.
- **3-pair compression ankle socks: 10 of 30 selling, 5.1 units/mo, median $16.98**, cost $9.25
  needs $18.39. The leader is $13.86. Fails, and the "20-30 mmHg" medical claim is not ours to
  make.
- **microfiber gym towel: 11 of 30 selling, 10.2 units/mo**, leader a 2-pack at $9.99. Our single
  40x80 cm at $4.26 needs $8.88. Stock 19. Fails on stock and on the 2-pack at $9.99.
**WHAT THIS DOES NOT SAY.** API prices are candidate costs, not a cart. Every US-stock quote here
is one read. Nothing is built before the 2026-10-16 readout.

## COSTING THE US-STOCK SURVIVORS, AFTER THE PIVOT OVERRIDE. (2026-09-23)
Owner asked for the top candidates costed once the pivot started (fourth freeze override,
CLAUDE.md). Formula as `lane_screen.price_gate`: net = price x (1 - 15.54% - 12% promoted) -
$0.40 - landed cost. Hammock, trekking poles, compression socks, gym towel and headlamp were
already costed above and fail; packing cubes and pool float return no US quote (505).
```
  candidate                        landed       sell at          net     margin   verdict
  inflatable neck pillow ...351    5.96 free    12.99 (median)   3.05    23.5%    PASSES
  dry bag 2L (US) ...2906          6.41+3.59    19.99 (selling)  4.08    20.4%    stock 0-2
  dry bag 5L (US) ...2906          7.88+3.59    19.99 (selling)  2.62    13.1%    stock 0-2
  water shoes ...4406              16.66 free   17.99 (median)  -4.02    loss     fails
  water shoes ...3616              13.72+2.99   17.99 (median)  -4.07    loss     fails
```
**Neck pillow re-read live through `aliexpress_api.py --product` the same afternoon: $5.96,
free, US 3-9 days, stock 100 in each of 3 colours, identical to the morning read.** It is still
the only candidate that clears cost, and the open questions from the second pass stand: 0 sales
and 0 reviews at the supplier, a "Feliztrip" brand property, and photos never read, so what is
in the box is unconfirmed. The dry bag passes on arithmetic only: stock of 0 to 2 per variant
cannot back a listing, and its 2L/5L PVC phone-window bag was never checked against what the
dry-bag-single lane actually sells (the hammock trap). An API price is a candidate cost; the
cart is still authority.

## INFLATABLE NECK PILLOW: THE ONE SURVIVOR FAILS AT THE CART, AND NO OTHER US SUPPLIER FITS. (2026-09-23)
**Feliztrip 3256812778719351 (BelleBloom-uk Store) is NOT a repeatable supplier.** Owner read it
signed in on an iPad, US storefront confirmed: cart $5.96, free shipping, total $5.96, but the
cart itemises it as **$66.27 list minus a $60.31 discount**, beside "Max. 1 pcs/shopper", "Early
bird deal, only 1 left" and "Almost sold out", while the API reads stock 100 per colour. So
$5.96 is a one-per-shopper intro deal and the repeat price is unknown. **The API's
`offer_sale_price` returned that same promo price, so an API price can be a one-off deal too.**
The store's licence page: Yichang GaiBang Trade Store, sole proprietorship, Hubei, established
2024-03-22, "may also engage in the reselling". Honesty notes from the six description photos:
the title and photos say cotton, the seller's own spec says **synthetic fiber**; mouth-inflated
TPU core, removable cover, drawstring bag, no size stated, "cervical spine" health claims we
would not repeat, Feliztrip branding on the pillow tag and bag.
**Replacement search, same day:** `supplier_search.py --ship-from US --budget 5.96` on
"inflatable neck pillow", "inflatable travel pillow" and "u shaped inflatable pillow", then the
five closest rows read through `aliexpress_api.py --product`:
```
  id                 what                              API price  US ship  landed   net at 12.99
  3256813023384487   inflatable, gaming/airplane          7.34     2.99    10.33      -1.32
  3256812799496964   U-shaped inflatable, air neck        7.05     2.99    10.04      -1.03
  3256812746537523   hooded, velvet MEMORY FOAM          10.51     2.99    13.50      loss
  3256812654126187   cartoon inflatable                  10.79     2.99    13.78      loss
  3256812913334803   Naturehike press-type               13.99     505       -        no quote
```
**Every US-warehouse inflatable pillow found loses money at the lane's $12.99 median.** The
$2.99 per-item US shipping alone is 23% of the sale. The cheapest landed ($10.04) breaks even
at about $14.41 and needs about $19.90 for a 20% net, above even the $13.97-14.98 two-pack
leaders. **The inflatable neck pillow lane is closed for US-stock supply** until a supplier
quotes a repeatable price near $6 landed.

## $25+ SINGLE PRODUCTS FROM US STOCK, FIRST SCREEN. (2026-09-23)
Owner asked for it after the pillow closed: at $25+ a $2.99 US shipping line is a small share.
Lanes taken from `lane_screen.json` ($25+, soldShare 50%+) and the Terapeak table in
`docs/strategy.md`. Excluded on purpose: life vest and full-face mask (safety), kayak seat
(already live), trekking poles (costed, fails). Hammock re-searched as NYLON with tree straps
("parachute nylon camping hammock tree straps", "portable nylon hammock with tree straps"):
**the cheapest real one is $21.83 against a $13.16 budget**, the cheap rows are fabric garden
hammocks (the canvas trap again). Supplier rows read through `aliexpress_api.py --product`, then
each survivor re-read on eBay as the product it ACTUALLY is (`lane_deep.read_lane`, n=30, keyword
filter, three ad-hoc lane specs not added to `lane_screen.CANDIDATES`):
```
  supplier id        what                     landed        eBay lane as-is (n=30)            net
  3256812876334045   fabric pool lounger      9.36 free     sells 33.3%, 14.8/mo, $42.47      see below
  3256812997564343   12L cooler lunch bag     8.66 free     sells 10.0%, 1.1/mo, $12.14       DEAD LANE
  3256812748712671   cooler lunch bag         9.53 free     same lane                          DEAD LANE
  3256812933351437   6pc camping mess kit     14.84 free    sells 36.7%, 22.0/mo, $29.97      6.48 (21.6%) at 29.97
  3256812979476031   8pc steel cookset        16.95 free    same lane                          4.61 (15.4%) at 29.97
  others read: pool floats 19.31+2.99 / 14.07 (506) / 18.93 (505); cooler totes 15.60+2.99;
  cookset 3256811941546809 505 on every variant
```
**FABRIC POOL LOUNGER is the only strong one on cost**: at $34.99 it nets about $15.59 (44.6%).
Against it: the lane is small (best seller 3.8/mo), the sellers are BRANDED (Swimline, SwimWays,
50% of sellers), it is **late September, the end of pool season**, and $9.36 against a $40.66
list is the same deep-discount shape that turned out to be a one-per-shopper intro deal on the
pillow. **Needs a signed-in cart read before anything else.**
**Cooler lunch bag: the "cooler bag" lane's $25.99 is not what a lunch bag sells for** (the
trap again); as itself it is a dead lane. **Mess kit: thin.** 6 pieces against 12 to 13-piece
leaders at $25.99 to $29.97, an unbranded 8-piece selling at $14.15, and stock 9.

## AUTUMN AND WINTER PRODUCTS, US STOCK. (2026-09-23)
Why: the fabric pool lounger is out of season, and the feedback badge needs sales from late
November. **LIMIT, stated first: this session cannot read month-by-month sold history (Terapeak
needs a browser), so "winter" means products only useful in winter, measured on what sells NOW,
at the start of autumn.** Excluded on purpose: anything heated or battery-powered (heated gloves,
hand warmers) and anything safety-rated (ski helmets). Ten ad-hoc lane specs (not added to
`lane_screen.CANDIDATES`), `lane_deep.read_lane`, n=20, keyword filter, rows in
`product data/lane_deep_winter_20260923.json`:
```
  lane               active  sold%  sample/mo  best/mo  selling $  branded%
  windshield-cover    17371   80.0     65.5      22.4     11.29      31.2
  ski-gloves          11415   50.0     32.5      13.0     11.99      50.0
  snow-gaiters          606   50.0     29.2       7.0     13.34      10.0
  ski-goggles          2856   60.0      8.6       2.0     21.99      41.7
  ice-cleats            693   55.0      7.5       2.1     14.75      18.2
  ski-boot-bag         1648   45.0      8.3       2.5     49.99      88.9
  snow-sled            3120   40.0      8.3       4.1     30.99      87.5
  snowshoes            2722   15.0      4.2       3.3     35.00     100.0
  ski-bag              2591   30.0      2.3       1.0     77.42      83.3
  ice-fishing-rod       448   10.0      4.0       2.1     47.18     100.0
```
**THE FINDING: every $25+ winter lane is brand-dominated (83 to 100% of sellers branded) and
small. The unbranded winter lanes that sell are $11 to $15.** US-stock supply for the cheap ones:
snow gaiters none; ski goggles none (only inserts and motorbike goggles); **windshield covers all
lose on US shipping** ($4.68 to $43.17 per item, best landed $8.27 against an $11.29 sale);
ice cleats mostly 505 or 1 in stock. The best cleat rows are 24-tooth silicone grippers,
3256812943058835 ($4.55 + $2.99 = $7.54) and 3256812764063684 ($4.69 + $2.99), about **$2.70
net (18%) at $14.75, SIZE L ONLY**, stock 45, which cannot serve a lane that sells by shoe size.
**Nothing buildable.** Across three screens on 2026-09-23 (pillow, $25+, winter) about 30 US-stock
products were read and ONE cleared cost comfortably: the fabric pool lounger, out of season.

## CJDROPSHIPPING US WAREHOUSES, EVERY LANE. (2026-09-23, `cj_screen.py`)
Owner added `CJ_API_KEY` and asked for the lanes to be screened through CJ's US stock (the plan in
`docs/us-suppliers.md` section 3). 52 lanes: the 39 `lane_screen` candidates (life-vest skipped,
safety) plus the 13 ad-hoc winter and $25+ lanes. 207 CJ calls. Rows in
`product data/cj_us_screen.json`, the eBay re-reads in `product data/lane_deep_cj_20260923.json`.
**THREE THINGS ABOUT CJ'S API, ALL MEASURED, AND EACH ONE WOULD HAVE FAKED A PASS:**
- **Search ORs the words, with no phrase match.** "dry bag" returns 1,904 US rows (handbags,
  speaker stands) and none of the first 200 is a dry bag. `listV2` is worse: "headlamp" with no
  filter at all returns 4 products against 418 on the v1 `/product/list`. So the screen searches
  ONE word per keyword, reads every page, and the lane filter decides.
- **The US filter is PRODUCT-level.** A duffle bag it returned had 49 variants and 5 US units in
  total, and the first variant read was China-only. Stock is read per variant
  (`/product/query?features=enable_inventory`) and only a US-stocked variant is costed.
- **Freight quotes US to US on a variant with NO US stock** ($13.23 on that China-only one). A
  quote proves nothing about where the stock is.
**LANE MATCH WAS ROUTED** (`route.ask("junk-filter")` with a check that rejects any reply missing a
title): 49 calls, all on the cheap rung first try, $0.0433, 0 check rejections. It threw out the
look-alikes the keyword filter let through (phone pouches as dry bags, a manicure "hammock", pet
goggles, car-wax "surf wax", windshield CLEANERS as windshield covers). **It is not trustworthy on
its own, checked by hand:** it kept an insulated LUNCH tote in the beach cooler-bag lane (the trap
already recorded above) and kept one pair of knit gloves as "ski gloves" while rejecting near-identical
ones. Its doubtful rejections were detail-read and none changed a verdict: two waterproof winter
gloves fail on cost (7.4%, and a loss) and the "Retro Ethnic Style Beach Towel" is a satin scarf
("Packing list: Scarf *1"). **A search gap it did not cause:** CJ's "pouch" search never returned the
IPX8 phone pouches, found only under "dry"; they were costed by hand below.
**WHAT CJ'S US CATALOGUE DOES NOT HAVE, IN THIS NICHE:** no snorkel mask, no dry bag (only phone
pouches), no trekking poles, no water shoes, no snowshoes, no snow gaiters, no headlamp under $7.50
against a $6.20 budget, fins only at $95.92+, ice cleats from $12.90 against $7.34, swim caps from
$15.24 against $3.79, luggage scale one row at $14.99.
**EVERY SURVIVOR, RE-READ ON eBAY AS WHAT IT ACTUALLY IS** (`lane_deep.read_lane`, n=30, keyword
filter, Jev second opinion off, eight ad-hoc specs not added to `lane_screen.CANDIDATES`). Net as
`lane_screen.price_gate`, fees 15.54% + $0.40, 12% promoted:
```
  CJ pid               what                        landed (US days, US units)   eBay lane as-is (n=30)                  net at lane median
  2092176188418338817  mesh fruit water lounger    7.90 incl ship (3-7, 3109)   water hammock: 50% sell, 27.4/mo, $18.92  5.41 (28.6%) PASSES
                                                                                 leader $11.98 at 11.3/mo                  0.38 (3.2%)
  2044695028131135489  7pc clear toiletry set      5.48 incl ship (3-5, 230)    travel bottles: 23.3%, 3.5/mo, $11.33     2.33 (20.6%) marginal
  2506120440311613200  leaf water hammock + pump  11.25 (3-8, 201)              water hammock, as above                   2.06 (10.9%)
  1963449469363855361  knit touchscreen gloves     5.64 incl ship (3-7, 260)    36.7%, 9.3/mo, $10.25                     1.39 (13.5%)
  2079685974621986818  shockproof dry box         19.99 incl ship (5-7, 50)     33.3%, 8.7/mo, $30.38; leader $9.00       1.62 (5.3%)
  1980180082790338562  copper compression socks    9.78 incl ship (3-7, 143)    73.3%, 107/mo, $13.47; leaders 5-6 PAIRS  -0.42 loss
  1990602286773215233  IPX8 phone pouch            8.68 incl ship (3-5, 230)    37.9%, 25.7/mo, $10.95; leader $3.75      -1.15 loss
  1962435365460275201  0.56 cu ft hard case       23.92 incl ship (1-3, 190)    46 active, 1.6/mo, 100% branded, $96.44   45.56 on paper, dead lane
```
Also out: the lunch tote (lane measured dead above: 10% selling, 1.1/mo), and every row with
fewer than 20 US units on the costed variant (a 2-unit picnic bag, a 3-unit 3-pack float, a 4-unit
rash guard, compression socks with 20 units in XXL only). BENE compression socks are branded and
claim "20-30mmHg", which is not ours to make.
**THE FINDING: CJ'S US WAREHOUSES DO NOT SOLVE THE SUPPLY PROBLEM EITHER.** Same shape as the three
AliExpress screens: the US catalogue is thin in this niche, and what is cheap is usually a different
product. **ONE lead, and it is the same season problem as the fabric pool lounger:** the mesh fruit
water lounger clears the gate at the water-hammock lane's $18.92 median with deep stock and shipping
included, but the 11.3/mo leader sells at $11.98, where it nets $0.38, and it is late September.
It is folded into the existing `pool-lounger-spring-check` (2027-02-15) in `calendar.json`, not
built. The 7pc toiletry set clears by 0.6 points in a small lane whose leaders sell 18 to 20
pieces at the same price, which is the mess-kit shape again.
**WHAT THIS DOES NOT SAY.** A CJ price is a candidate cost, not an order: nothing was bought, and
"price includes shipping" rows were read off CJ's own freight quote returning $0.00. One read.
CJ prices look repeatable (no one-per-shopper banner exists in the API), but that is unverified
until a test order lands at a US address (the owner lives in Israel).

## WIDE SCREEN, PRE-REGISTERED BEFORE IT RAN. (2026-09-23, `wide_screen.py`)
Owner question: is it worth building our own Spocket/Doba-style system (one search across
suppliers, stock and price watch, order handling)? The system is only worth building if supply
that clears cost EXISTS, so this screen answers that first. **The rule below was written and
committed before any result was read, so it cannot be bent to fit the answer.**
**SCOPE:** about 200 product types OUTSIDE our snorkel/beach niche (home, kitchen, pet, car,
tools, garden, fitness, office, phone accessories, travel, camping, winter, holiday, bathroom,
crafts, decor, sports), each run through CJdropshipping's US stock with the same method as
`cj_screen.py` (one-word search, lane title filter, routed lane match, per-variant US stock, US to
US freight). Excluded on purpose: safety-rated goods, baby and kids' toys, medical claims, food,
cosmetics and liquids, licensed characters, and size-run clothing.
**PASS RULE. BUILD THE SYSTEM IF AT LEAST 3 PRODUCTS PASS ALL FOUR:**
1. **20% net margin or better at the typical eBay price**, where typical = the median price of
   listings that have SOLD in a `lane_deep` read of the product as it actually is (n=30), and
   that read must contain at least 5 selling listings, or there is no typical price.
2. **Still profitable (net above $0) at the top seller's price**, top seller = the listing in
   that read with the most units per month.
3. **In season now or soon** (all-year, autumn, winter or holiday; summer-only fails).
4. **At least 20 units in US stock** on the variant that would be sold.
Net as `lane_screen.price_gate`: fees from `list.fees_model()` (15.54% + $0.40), 12% promoted.
**STOP IF FEWER THAN 3 PASS**, and record that supply, not tooling, is the constraint.
Not in the rule and reported only: lane size, branded share, delivery days.

## WIDE SCREEN RESULT: THE RULE SAYS BUILD, NARROWLY. (2026-09-23)
210 lanes, 832 CJ calls, 136 routed lane-match calls ($0.0959, all cheap rung, 0 check
rejections). Rows: `product data/wide_screen.json`; the as-is re-reads:
`product data/wide_screen_asis_20260923.json`.
**31 PAPER PASSES IN 19 LANES BECAME 5 PRODUCTS IN 4 LANES** once each was re-read on eBay as the
product it actually is (the pre-registered rule required that check, and it did most of the work):
```
  product (CJ pid)                              landed  US   typical (n selling)  margin  top seller   net at top
  16.5 ft retractable dog leash 2097543895017168897   9.51  460  19.59 (22)           21.9%   19.99        4.57
  solar candy cane lights, 8 pcs 1951255019580809218  10.12   62  21.46 (10)           23.4%   31.98 24-pk  12.65
  gothic 3D printed pen holder (2 designs)            7.60   50  16.99 (11)           25.4%   14.99         2.86
  plush throw 39x59 in, Sky Blue ONLY               9.07   20  21.49 (19)           28.4%   32.99 king   14.43
```
(The throw is pid 2102289074260467713, only the Sky Blue
39x59 variant holds 20 US units, Brown 10, Dark Grey 5.)
**WHAT FELL OUT, AND WHY, SO NOBODY RE-PROPOSES THEM:** the cheap 1080p dash cam (its top eBay
seller lists the SAME product at $14.49, 29.1/mo), mini USB humidifiers (lane sells at $7.99 to
$8.27), clip-on ring light, laptop stand posing as a monitor riser (7.6%), green laser level
(12.7%, loses at the $50.99 PREXISO leader), makeup bag posing as a toiletry bag (10.3%), wall
hook rack (13.0%), travel jewelry case (14.1%), ice scraper mitt (3 selling), women's gym duffels
and jelly luggage tags (3 and 2 selling, no typical price), mylar blanket (the single was costed
against multi-packs; the 5-pack nets -2.0%), plush throws at 50x60 and up (12.5% and 2.5%).
SET ASIDE UNDER THE PRE-REGISTERED EXCLUSIONS, not failed on numbers: water filter straws
(drinking-water safety claim) and fidget toys (a kids' toy lane that should not have been in the
list).
**THE VERDICT, AGAINST THE RULE AS WRITTEN: 5 products pass, the bar was 3, so the rule says BUILD.**
**AND THE HONEST WEIGHT OF THAT PASS, NOT RE-LITIGATING IT:** two of the four lanes are seasonal
with short windows (gothic pen holders ride Halloween, 5 weeks out; candy canes ride Christmas);
the throw passes on ONE colour at exactly the 20-unit floor; the pen holders are 3D-printed
designs whose originality was not checked (a VeRO, meaning brand or design-owner takedown, risk);
the leash is the only all-year, deep-stock pass, and its lane leader sells a 26 ft leash at our
16.5 ft price. Every typical price is one n=30 read. None of these is in the snorkel/beach niche,
so listing any of them is an OWNER call about what this store sells. Nothing is built or listed
from this; each still needs a costed proposal, a test order to a US address (the owner lives in Israel: a US contact or a US package-forwarding address with photos), and a
per-action go (CLAUDE.md).

## CORRECTION, SAME DAY: SEARCHED AS THE EXACT PRODUCT, THE 5 PASSES BECOME 0 OR 1. THE RULE SAYS STOP. (2026-09-23)
**The "BUILD" verdict above is WITHDRAWN.** `shortlist.py`'s automated as-is step (a routed search
for the exact product, with plain must-words checked against the supplier's own title) was tested
on known lanes and disagreed with the hand re-reads. Checked listing by listing, it was right:
- **Retractable leash: the SAME CJ product, word-for-word the same title ("16.5FT Automatic
  Retractable Dog Leash Pet Collar Automatic Walking Lead Free US"), is already listed on eBay by
  many sellers at $6.99 to $11.60**, the $7.99 one selling 11.5/mo. Our landed $9.51 loses money.
  The hand query "retractable dog leash 16 ft" priced it against heavy-duty 26 to 30 ft leashes.
- **Solar candy canes:** 3 of 30 selling, the top seller $11.67 against $10.12 landed (net -$2.06).
- **Both gothic pen holders:** 1 and 0 selling listings. No typical price.
- **Plush throw 39x59 in:** 0 selling listings at that size.
- **The one survivor, and it is weak:** the 28x39 in throw (Brown, $6.74, 20 US units) searched as
  "throw blanket 1pc 28x39 inch": typical $15.99 over 13 selling listings, 27.8%, but its "top
  seller" is an $84.99 listing that is almost certainly a different product, so the leader test is
  passing on a mismatch. Count it as at most 1.
**AGAINST THE PRE-REGISTERED RULE: at most 1 product passes, the bar was 3, so the rule says STOP,
and records that supply, not tooling, is the constraint.** Rows:
`product data/wide_screen_recheck_20260923.json`.
**THE STRUCTURAL REASON, AND IT IS THE FINDING WORTH KEEPING:** a US-warehouse catalogue open to any
dropshipper is a SHARED source. The cheapest CJ products are already on eBay under CJ's own titles,
sold by other dropshippers at or below our landed cost, so the price floor is set by them the day we
would list. A search by the lane's name hides this; a search by the product's own title shows it.
**AND A METHOD LESSON:** the hand re-reads of 2026-09-23 were looser than the automated one. A
by-eye check that reads the lane is not the same as a search for the exact item.

## ISRAEL-ORIGIN LANES, FIRST MEASUREMENT. (2026-09-23, owner in Israel, zero capital)
Owner has no capital for stock and no specialist hobby, so the one edge left is location. Eight
Judaica/Israel lanes, `lane_deep.read_lane` n=30 plus a 100-listing location count. The rule was
stated to the owner BEFORE the read: 40%+ of listings sell, typical sold price $20+ (room for
postage from Israel), at least one Israel-located seller sells, in season now or at Hanukkah.
```
  lane                  sold%  units/mo  selling $  IL sellers selling (units/mo)  IL share of top 100  verdict
  tallit                 66.7     56.8      26.55    5 (4.5)                        22                   PASSES
  kiddush cup            50.0      6.2      35.00    4 (1.4)                        14                   PASSES, small
  olive wood jerusalem   83.3     69.0      18.99    5 (3.8)                        23                   fails $20 by $1.01
  star of david necklace 50.0     37.9      15.99    1 (1.3)                         1                   fails price
  mezuzah                56.7     33.0      14.99    0                               3                   fails price, no IL seller sells
  hamsa necklace         33.3     15.8      17.44    0                               0                   fails
  hanukkah menorah       30.0      4.9      31.14    1 (0.1)                         2                   fails sold%
  shabbat candlesticks   23.3      1.9      54.99    2 (0.5)                        16                   fails sold%
```
**MEASURED:** Israel-located sellers DO sell in tallit, olive wood and kiddush cups, so US buyers
accept shipping from Israel in those lanes; they are a minority of listings (14 to 23%) and of
units, not dominant. **NOT MEASURED, AND GUESSED IN CHAT BEFORE THIS READ:** that Chinese-made
copies flood these lanes (item location cannot show where a thing was made; only 1 of 800
listings was China-located), the shop price in Israel, postage to the US, and the owner's time
per order. One read, n=30. Rows: `product data/israel_lanes_20260923.json`.

## ISRAEL-ORIGIN LANES, COSTED (2026-09-23, same day, owner asked Claude to do the research)
**VERDICT: at Israeli SHOP prices, neither tallit nor kiddush cup makes money. Only a wholesale
price from a maker could change that, and nobody has asked one yet.**
**1. The "tallit" lane read above is mostly NOT an Israeli product.** Its top sellers are Messianic
(Christian) polyester prayer shawls at $18.88 to $28.95 shipped from the US. That is where the
$26.55 typical and most of the 56.8 units/mo come from.
**2. What Israel-located sellers actually sell (Browse, 300 listings per query, sold/age per listing,
rows in `product data/israel_sellers_sold_20260923.json`):** 64 tallit listings, 54 kiddush cup.
Adult kosher acrylic tallits at $80.52 to $85.49 free shipping sell about **0.16 to 0.42 per
listing per month**. The best Israel tallit listing is a Messianic shawl at $25.99, 2.28/mo.
Kiddush cups $61 to $83: 0.24 to 0.46/mo per listing. Small, slow lanes.
**3. Shop price in Israel (web, not a signed-in quote):** Talitania acrylic tallit sizes 50/55/60
at **₪260 + ₪30 delivery** (zap.co.il offer 22703773); ₪160 at one shop per a search snippet, page
unreachable from here, so unverified. Silver-plated kiddush cup with saucer ₪243
(mishkan-hatchelet). Wool tallits ₪299 to ₪543.
**4. Postage to the US, Israel Post tariff booklet dated 01.01.2025 (2026 rates may be higher;
the calculator is captcha-gated).** USA is group 1. Airmail, NO tracking, at the counter:
250-500g ₪44, 500-750g ₪56, 750-1,000g ₪67. ECO-POST private customers (tracked, 5 to 7 business
days): 251-500g ₪74, 501-750g ₪87, 751-1,000g ₪101 (₪5 less if prepared at home). Tallit weight
NOT measured.
**5. The arithmetic, fees from `list.fees_model()` (15.54% + $0.40), no promotion, ₪3.0097/$:**
an $84.18 tallit nets $70.70. Minus tracked postage 500-750g ($28.91) and the ₪160 tallit
($53.16) = **-$11.37**. Untracked postage instead = -$1.07. With 12% promotion, $10.10 worse.
For 20% profit the tallit must cost at most **₪75 (tracked) or ₪106 (untracked)**. Kiddush cup:
the shop price alone ($80.74) exceeds the eBay price. Messianic shawl at $25.99: $6.93 left
after untracked postage, before buying the shawl.
**Tracking matters here:** both lifetime negatives are cancellation and non-delivery, so untracked
airmail is not a real option on this account.

## ISRAEL JUDAICA THROUGH A DROPSHIPPER, aJudaica.com (2026-09-23, same day, owner: "find a solution")
**VERDICT: NOT A SOLUTION YET. Best case is a kiddush cup at 20.0% profit, IF aJudaica's
unpublished dropship discount is at least 10%, with no promotion, on a lane where the one
Israeli listing selling it sells about once every 3 months.** Nothing here was listed or bought.
**Supply, read off aJudaica's own pages and a real cart (Playwright, nothing paid):** dropship
program with no fees, blind packaging, the reseller sets the price, "approx 10%-25%" off retail
(the actual rate is not published; it comes with an approved account, which the owner opens).
US duties "fully covered by us". **Cart to the US, measured:** Talitnia acrylic tallit
140x190cm (size 60, SKU TA-K-60-BLU-SIL) $56.95 + Air mail / ECO $9.90 (7-14 business days) or
EMS $21.90; silver-plated stem kiddush cup and plate, Jerusalem design, 6.3" (SKU AG-avi117ln)
$47.95 + $9.90 or EMS $25.90. The cart carried a holiday-delay notice. Whether "Air mail / ECO"
carries tracking was NOT confirmed.
**Other suppliers checked:** CJ US warehouses hold no tallit, kiddush cup, mezuzah or Judaica at
all (one plush menorah); CJ all-warehouse has one $3.35 "Arabic scarf prayer shawl". Judaica
Kingdom's dropship page redirects to an unrelated site (dead). Israel-Catalog blocks this
container (Cloudflare 403). Ahuva needs a $75 minimum per drop-ship order and a tax ID.
**Profit per sale, fees 15.54% + $0.40, no promotion (a 12% bid costs about $10 more), shipping
$9.90:**
```
  item                       eBay price  at retail     10% off        25% off
  tallit 140x190 (IL seller)   84.18      3.85 (4.6%)   9.54 (11.3%)  18.09 (21.5%)
  tallit 140x190 (IL seller)   80.52      0.76 (0.9%)   6.45 (8.0%)   14.99 (18.6%)
  kiddush stem + plate         82.96     11.82 (14.2%) 16.61 (20.0%)  23.81 (28.7%)
```
The kiddush match is by title only ("Silver Plated KIDDUSH CUP ... Goblet & Saucer Jerusalem",
seller 1, 44 sold over about 10 years, 0.37/mo); the photos were NOT compared.
**Demand, pre-registered rule stated before the read (40%+ sell, $20+ typical, 20% profit at
aJudaica price less 10% plus $5.90 minimum shipping), n=30:** acrylic tallit 56.7% sold, 5.8
units/mo, typical $34.99, led by US-shipped 24"x72" shawls; tzitzit 70.0%, 6.8/mo, $24.99, 81 of
97 listings Israel-located, one Israeli seller (seller 2) at $24.99 about 3.8/mo across 5
sizes, and aJudaica's matching vest is $20.95, so it LOSES $4.05 at 10% off; Dead Sea mud mask
66.7%, 11.7/mo, typical $17.97, fails the $20 bar. **The other six (Dead Sea salt, challah cover,
havdalah set, dreidel, kippah, tallit bag) were NOT read: the Browse quota ran out (5,040 of
5,000, HTTP 429, resets 2026-09-24T07:00Z).** Rows: `product data/israel_dropship_lanes_20260923.json`.

**THE REST, READ 2026-09-24 (external date), same rule, n=30 per lane, keyword filter, no Jev.**
Six from the diary plus three added off the owner's aJudaica screenshots (shofar, mezuzah case,
mezuzah scroll). aJudaica prices are the logged-out category pages read the same day. **NONE PASSES.**
```
  lane            sold%  units/mo  typical $   verdict
  dead-sea-salt    60.0     12.2     17.49     fails $20 bar; 7.95 salt at 10% off + 9.90 ship = 17.06 cost vs 14.37 net
  challah-cover    33.3      2.6     25.49     fails demand
  havdalah-set     26.7      1.3     64.62     fails demand
  dreidel          26.7      6.0     19.69     fails demand and price
  kippah           73.3     17.2     11.72     fails $20 bar, shipping alone is most of the price
  tallit-bag       26.7     14.1     26.95     fails demand
  mezuzah-case     50.0     32.0     14.63     fails $20 bar; 5.95 case at 10% off + 9.90 = 15.26 cost vs 11.96 net
  mezuzah-scroll   63.3     39.5     35.20     LOSES: aJudaica scroll 48.95 (owner screenshot) vs 39.99/45.99 US sellers
  shofar           76.7     87.8    103.50     LOSES at every size (below)
```
Shofar, eBay leaders (all US-located) against aJudaica retail: ram 12-14" $33.92 vs medium ram
$37.95; kudu 24-28" $71.24 vs medium Yemenite $134.95; kudu XL 31-41" $120.65 vs XL kudu $230
($196 on sale); XXL $205 vs jumbo $295. aJudaica sits 1.1x to 1.9x ABOVE the eBay price before
a 10-25% discount, fees, or a shipping cost for a 40-inch horn that was NOT measured (the $9.90
cart read was for a tallit and a cup). **THE PATTERN ACROSS ALL 12 LANES:** $9.90 shipping from
Israel sinks anything under about $30, and above that aJudaica's retail is at or above what US
sellers get on eBay. The kiddush cup (20.0% at 10% off, 0.37 sales/mo) stays the only candidate,
and only once the real discount is known. The owner's screenshot shows a Talitnia tallit
"starting at $20.95"; against the $34.99 typical tallit that is about 1.1% profit at 10% off and
10.1% at 25% off, and the $20.95 size was NOT matched to the 24"x72" size that sells.
Rows: `product data/israel_dropship_lanes_rest.json`.

**THE WHOLE MENU, SECOND BATCH, 2026-09-24.** The owner screen-recorded aJudaica's full category
menu, so 32 more product types were read on the same rule (`judaica_lanes.py`, rows in
`product data/israel_dropship_lanes_batch2_20260924.json`) and aJudaica's prices were read off
the first page (up to 32 items, logged out) of each matching category (`ajudaica_catalog.py`, rows
in `product data/ajudaica_catalog_20260924.json`). **Page 2 onward does NOT load without a
browser, so big categories are a sample.** Four pass demand (40%+ sell AND $20+ typical); the
other 28 fail it, most on price (Israel flag 96.7% sold at $8.95, anointing oil 100% at $13.50,
Dead Sea cream 66.7% at $18.78, red string 86.2% at $8.90: busy lanes, all too cheap to survive
$9.90 shipping). The four:
```
  lane              sold%  typical   aJudaica must be under (20% at 10% off)   result
  wash-cup           60.0   23.70     5.53    cheapest aJudaica is 28.95       LOSES
  tzedakah-box       46.7   25.37     6.73    cheapest aJudaica is 6.95        LOSES
  mezuzah-necklace   43.3   43.00    19.35    see below                        BORDERLINE
  tefillin           46.7  220.00   146.12    see below                        BORDERLINE, and a trap
```
**mezuzah-necklace:** the $43 median is inflated; the lane's sellers are US sterling silver at
$24.99 to $27.50 (158, 114 and 90 sold). aJudaica's sterling one is $25.95, a loss. Its $6.95
rhodium (plated, NOT sterling) one nets about $4.56 (18%) at $25 with 10% off, $5.61 (22%) with 25%
off, against sterling rivals at the same price. **tefillin:** the Israeli leaders sell full kosher
sets at $495 to $499 (72 and 81 sold) and kosher straps at $85 (76 and 60 sold). aJudaica's full
sets were NOT on the page read; its straps are $52.95 (lower grade "Shpalt") and $80.95 (top
grade "Elyon"). Top grade against $85 loses; lower grade makes 16.3% at 10% off, 25.6% at 25% off,
IF a buyer paying for "high quality" accepts the lower grade, which is an honesty question and not
a pricing one. A kosher ritual object sold on the seller's word, from a store at 81.8% feedback
with two negatives for fulfilment, is the worst place to test that. **NET, ACROSS 44 PRODUCT TYPES:
nothing clears the rule cleanly.**

**THE REAL DISCOUNT IS 16.7%, READ 2026-09-24.** aJudaica approved the dropship account the
same day. Signed in, the owner's screenshots show the kiddush cup (AG-avi117ln) at **$39.95**
against the public $47.95 (re-read logged out the same hour), so 16.7% off, ONE data point, and
whether it is uniform across the catalogue is NOT known. Cart to the US signed in: **Air mail /
ECO 7-14 business days $9.90** (unchanged), EMS 3-8 business days **$35.90** (was $25.90), and the
holiday-delay notice is still up. So dropship shipping is NOT cheaper than retail. Tracking on
ECO still unconfirmed.
**Kiddush cup at $82.96: $19.82 profit (23.9%) with no promotion, $9.86 (11.9%) at a 12% bid.**
Its lane is thin: `silver plated kiddush cup plate jerusalem` reads 16.7% sold, 1.1 units/mo, and
the leaders are the 44-sold match at $82.96 and an Israeli seller at $62.25 (10 sold); at $62.25
the cup makes $2.33.
**The leads a 16.7% re-screen raised, each re-read as an exact product type, all fail:**
large ram's horn shofar (the lane sells $28 to $35.99 horns; aJudaica's $26.95 to $37.95 horns
cost $32.35 to $41.51 landed, all losses); Yemenite kudu shofar (medium $134.95 lands about $122
against $84.55 selling, XL $230 lands about $201 against $120.65; long-horn shipping not measured);
silver-plated Shabbat candlesticks (16.7% sold, 0.5 units/mo), Yair Emanuel menorah (6.7%, 0.3/mo),
silver-plated havdalah set (23.1%, 0.5/mo). **VERDICT: aJudaica dropship does not work as a
product line for this store at 16.7% off and $9.90 per order.** The kiddush cup is the one
listing that clears the numbers, on a lane selling about once a month.

**THE DISCOUNT IS NOT UNIFORM, AND SHIPPING IS NOT A FLAT $9.90. Read 2026-09-24, owner's
signed-in screenshots against logged-out public prices the same hour.**
```
  product                                         public   dropship   off     ECO ship
  kiddush cup AG-avi117ln                          47.95     39.95    16.7%     9.90
  Talitnia acrylic tallit TA-K-60-BLU-SIL          56.95     47.95    15.8%     9.90
  Yair Emanuel challah cover YE-CMG-7              20.95     17.95    14.3%     6.40
  Ein Gedi Dead Sea white bath salts EG-64586      7.95      5.95    25.2%     8.90
```
So the "16.7%" used in the re-screen above is ONE point of a 14.3% to 25.2% spread, and ECO
shipping is priced per item (by weight, presumably; not confirmed). Neither changes a verdict:
the tallit at $84.18 makes $12.85 (15.3%) with no ad and $2.75 with a 12% ad, under the 20% bar;
the bath salts at the $17.49 typical price LOSE $0.48 even at 25.2% off. **The one item the
cheaper shipping could matter for is the rhodium mezuzah necklace** ($6.95 public): at ~16% off
and the challah cover's $6.40 shipping it would make $8.48 with no ad, $5.48 with a 12% ad, at
$25, against sterling silver rivals at that price. Its own shipping was NOT read.
**Rule for any later re-screen: read the signed-in price AND the cart shipping per product.
A catalogue-wide discount or a flat shipping figure is an assumption, not a measurement.**

**SHIPPING IT YOURSELF FROM ISRAEL DOES NOT BEAT $9.90. Read 2026-09-24.** Israel Post's
official ECO Post price list (tracked, 5-7 business days, up to 2 kg, USA is group 1; the PDF
linked from israelpost.co.il/en/international-mail/eco-post/ is stamped **1.4.2021** and says
it is updated from time to time, so today's rates are this or higher). At 1 to 4 items a
month: **0-100 g NIS 43.00, 101-250 g NIS 47.30, 251-500 g NIS 56.50**, which at 3.0161 NIS/USD
(frankfurter.dev, 2026-09-23) is **$14.26, $15.68 and $18.73**. Even the over-100-items tier is
NIS 28.60 to 41.80 ($9.48 to $13.86). aJudaica's $9.90 is already cheaper than posting it
yourself at this store's volume. **So a wholesale discount can lower the product cost, but
nothing lowers the shipping, and the cheap high-demand Israeli items (Dead Sea cream at $18.78,
anointing oil at $13.50, Israel flag at $8.95) stay out of reach from Israel.** Untracked post
was not priced: on an account whose two negatives are delivery failures it is not an option.

**2026-09-23 (about 21:30 UTC): the owner APPLIED for the aJudaica dropship account; waiting for their reply.** Open question to ask them in writing: who pays US import duties (their dropship FAQ says prices exclude duties, their shipping page says US duties are "fully covered by us").

## DEMAND FIRST, "COPY WHAT ALREADY WINS". (2026-09-24, external date, `demand_scan.py` + `winner_match.py`)
Owner's method: start from listings that ALREADY sell on eBay, read the winning seller (price,
delivery, photos, ship-from), then find a supplier that matches or beats it. Every earlier screen
started from product types we chose; this one did not name them first.
**STEP 1, `demand_scan.py`:** the Best-Match head of **75 categories** (home, kitchen, pet, tools,
car, phone, garden, fitness, crafts, office, accessories), up to 25 listings each in the $12 to $80
band, read through Browse `getItem` for `estimatedSoldQuantity` and age. **1,832 listings read.**
177 are unbranded, at least 30 days old and sell 6+ units/month. Rows:
`product data/demand_scan_2026-09-24.json`. **The biggest numbers are things this store must not
sell:** licensed toys (NeeDoh advent calendars, 1,000 to 3,465/mo), horse dewormer, MREs, gun parts
and body armour, brand-compatible power-tool batteries, fake-lumen flashlights, live aquarium plants.
Also: listings younger than 30 days read absurd units/month (a 1-day burst x 30), hence the age floor.
**THE ONE FINDING THAT HOLDS ACROSS ALL 40 WINNER LANES READ: the winners ship from US stock in 4 to
8 days.** Of 40 lanes (n=20 each, `lane_deep.read_lane`, keyword filter, no Jev), the only one where
China-located listings sell in volume is the **digital caliper** (two CN sellers at 18 and 19 days,
38 and 31/mo, $10.99), and it is a $12.99 lane.
**STEP 2, `winner_match.py` + hand matching.** AliExpress `aliexpress.ds.text.search` **WORKS FROM
A CLOUD SESSION** (it was an open question in `docs/sourcing-system.md`). **Its automatic match is
junk and must never be read as a result:** sorted by orders it returned an olive-oil sprayer for
"garden sprayer", a single suction cup for "dent puller kit", cabinet handles for "pull up bar", so
the printed margins in `product data/winner_matches_2026-09-24.log` are meaningless. Every figure
below was matched BY HAND: relevance search, the exact variant read through
`aliexpress.ds.product.get`, and freight read for THAT variant.
```
  winner lane (eBay, n=20)         usual $  top seller $   supplier (AE unless noted)           landed           verdict
  solar motion light, 2-pack        22.49   16.88 135/mo   1005007351557375 100 LED x2          4.22x2+1.99      24.3% at usual, 8.3% at top   ONLY PASS
                                                            1005006348228819 "2PCS" 6/30 LED     7.41+1.99        stock 22 pairs, LED count unread
  solar street light                39.99   19.99 300/mo   1005010722242814 "small"             15.58+1.99       27.5% at usual, LOSES 3.49 at top; lane sold on fake lumens
  solar flag pole light 26 LED      27.99   15.88 148/mo   1005009554762593 YYWAVLET            28.87            loss
  doorway pull-up bar               26.39   18.49 102/mo   1005009974064799 telescopic          7.07+24.31 ship  loss (and a different bar)
  phone tripod 67 in                16.75   16.89  56/mo   1005010078410833 F16                 11.08+1.99       0.7 net
  RJ45 network tool kit             18.67   15.99  34/mo   1005006208315815 12-in-1 BASIC       16.44            loss
  6 ft flag pole kit                25.43   22.99  32/mo   1005006812300921 1.8 m pole          16.41            loss
  magnetic hooks 30-pk "30 lb"      11.82   14.99  58/mo   1005005887390499 30PC is 2 kg rated  7.71+1.99        not the same product (4.4 lb, not 30 lb)
  wooden utensil set 5-6 pc         22.49   22.45  17/mo   1005005932370775 5pcs                19.08+1.99       loss
  wood moisture meter               15.00   12.82  35/mo   4000042914338 EMT01                  8.92             loss
  digital caliper 150 mm            12.99   10.99  38/mo   1005011983927557                     11.78            loss
  NOT FOUND AT A PRICE: 7 pc spark plug socket set ($31.34, 58/mo), 77 pc dent puller kit ($41.99),
  hydraulic arm twister ($36, AE $22 to $42), squirrel-proof bird feeder, 12V green fishing light.
  CJ US warehouses, same lanes: solar motion 2PCS $14.64 before freight, 67 in tripod $16.99, nothing
  for hooks, hose, fuse kit or flag pole kit at a price. Same shared-catalogue shape as 2026-09-23.
```
Net as `lane_screen.price_gate`: fees `list.fees_model()` (15.54% + $0.40) plus 12% promoted.
**THE FINDING: copying a US winner from AliExpress mostly fails ON PRICE, not on demand.** The
winners' own price is at or below AliExpress landed cost in 12 of 13 lanes costed, so the winners are
not buying where we can buy. The one lane that clears 20% (solar motion light) clears it only at the
lane median; at the two leaders' $15.89 and $16.88 it makes $0.68 to $1.40, and our 6 to 11 day
delivery (plus handling) sits against their 5 to 7. **And shipping is per product, as the aJudaica
reads showed:** $1.99 on most, **$24.31 on a pull-up bar**.
**WHAT THIS DOES NOT SAY.** Multi-variation listings were read through `getItem` like any other;
whether their sold count covers every variation was not checked. Every AliExpress price is an API
candidate cost, not a signed-in cart, and most carry a "list" price 2 to 3x higher (the shape that
was a one-per-shopper deal on the neck pillow). Photos were not compared. One read, n=20 per lane.

## CORRECTION, SAME DAY: THE SOLAR MOTION LIGHT FAILS TOO, ON THE SAME TRAP. (2026-09-24)
Owner chose to take the one pass further. Photos now download from a cloud session (every
`ae01.alicdn.com` gallery image returned 200; they 403'd on 2026-09-23), so the products were
looked at, not just priced. **The pass above is WITHDRAWN.**
1. **The eBay winners sell a different light.** The two leaders ($16.88, 320 sold since 07-15; $15.89)
   and most of the head are **3-head lights with a separate adjustable solar panel**. The costed
   AliExpress item (1005007351557375) is a **one-piece 100-LED wall light**. Read as itself
   ("100 LED solar motion sensor wall light", n=20): 75% sell, but the leaders sell a single at
   **$5.99**, a 4-pack at **$19.08** and an 8-pack at **$33.11**, about $4 to $6 per light, under our
   $5.21 per light landed. Dead for us.
2. **The honesty bar fails on it as well.** Its gallery says "IP65 Waterproof"; the seller's own
   spec field says **`Protection Level: ip44`** (splash resistant). The listing could claim at most
   IP44, against competitors all claiming IP65.
3. **The 3-head light, costed as itself** (eBay "2 pack solar motion sensor light 3 head", n=20: 70%
   sell, single leader **$12.88 at 111/mo**, 2-pack leader **$25.99 at 52/mo**):
   STAARICC 1005011910797512 shows the 3-head in 5 of 6 photos, but its cheap option "100LED" ($5.34,
   2PCS $9.92) is **the one-piece light again** (its option photo), the "Only 1pc bag" trap from
   `docs/fulfillment.md`. The real 3-head options: "Blue" $13.10 (stock 4), 2PCS $32.13 (stock 2);
   "160COB-Remote" 2PCS $24.73. Spec field again says **ip44** under an IP65 title. Other 3-head
   rows: 1005008710940105 $11.73 (stock 3), 1005009801777844 $13.54 (stock 19), 1005010448258833
   $15.36 (stock 1,551), all plus $1.99. **At $12.88 every one loses; a 2-pack at $25.99 nets $18.43
   before goods against $23.46+ landed. Loss.**
4. **CJ US stock:** 2097011207768924162 "2PCS" $14.64 **shipping included, US 3 to 5 days, 230
   units** is a small 616C COB wall "street lamp" (1200 mAh, 163 g), not the 3-head. Its own lane
   is weak: the eBay street-light winners ($19.99, 201 sold since 09-04; $13.66, 206 sold) sell a
   45 cm commercial fixture, while small-COB 2 to 4-packs at $14.98 to $26.99 read 0 to 20 sold.
**VERDICT: THE DEMAND-FIRST SCREEN ENDS AT ZERO PASSES.** Every winner that looked copyable was, on
inspection, a specific product the winners buy at or below our landed cost. **Two method rules to
keep:** (a) look at the winner's PHOTO before costing, because titles like "2 Pack Solar LED Motion
Sensor Lights" describe three different products; (b) read the supplier's `ae_item_properties`
spec, not the gallery, for any claimed rating: on both lights read today the gallery said IP65 and
the spec said ip44.

## SUPPLY FIRST, TWO MORE PASSES, SAME DAY: STILL ZERO. (2026-09-24, goal "find qualified suppliers")
**Pass A, the 177 generic winners searched on AliExpress by their own title** (`aliexpress.ds.text.search`,
word overlap 0.35+, 50+ orders): 74 looked under budget on the search price. Hand-read, every one failed:
pack-size traps (a single priced against a pack), options with **2 to 6 units in stock** (the common case),
or a different product. The two that survived the variant read both failed on the PHOTO:
- **Aluminum bike phone holder** (eBay lane n=25: 76% sell, usual $15.99; leader $17.79 at 79/mo). The leader
  and every $15.99+ seller sell the **PROMEND** holder, which no AliExpress search returns (PROMEND's AE store
  sells pedals). The AE holders that are cheap (iBudim C-257-C $7.07, stock 30, 4.8 stars on 1,643 reviews;
  JOHORSE $5.26) are exactly what eBay sells at **$7.22 to $11.49** (BENGGUO print, 5 sellers). Loss.
- **Cross pants chain** ($19.95, 291 sold): the eBay winner copies the Chrome Hearts cross-and-dagger design.
  VeRO risk; the AE chains are a different design anyway.
**Pass B, AliExpress best-sellers (sorted by orders) searched on eBay by title, 69 + 50 keywords, ~186 items:**
asking prices look roomy for ~20, sold reads say otherwise. Remote-control organizer 23.3% at a $9.99 usual price
but $2.33 a sale, 8 units/mo across the lane and a $7.50 leader; curtain lights 300 LED $5.70 + $1.99 real freight
= $0.21 at the $11.45 usual; diamond-painting boxes, trunk nets, trellis, mop holders all under $1 net; DJI Neo 2
case: the $8.21 option is an RC-N3 remote bag, full Fly More cases cost $28 to $45 against STARTRC's $29.50 to $42.15.
**Rummy tile game, the trap worth recording:** the lane read "usual $26.99, two China sellers at 15 and 10 units/mo".
**Both are ONE sale on a 2 to 3 day old listing** (sold x 30 / age). The real sales of the identical travel set
(Stone's Store 1005008248136287, $8.70 + $1.99, 4.9 stars on 1,099 reviews) are 7 in 63 days at $12.49 and 1 at
$26.99. `lane_deep`'s `perMo` needs an age floor before it names a "top" seller; until it has one, read `sold` and
`ageDays` beside every top row.
**VERDICT: AliExpress and CJ are exhausted for this bar at this store's fee load** (15.54% + $0.40 + 12% promoted
leaves 52.5% of the price for goods and shipping before the 20%). Cheap goods sell on eBay at prices where that
arithmetic leaves under $1; the pricier ones that clear it are either a branded item our suppliers do not carry
or a shared item already listed cheaper.
**THE NEXT SUPPLIERS TO READ, and why they need the owner:** TopDawg (free Start-Up plan shows wholesale prices;
$1.50 per order on Business $34.99/mo; API only on Premier $139.99/mo; pricing page read 2026-09-24) and
Wholesale2B (free account shows wholesale prices; eBay integration $49.99/mo per its pricing page, $37.99 per a
third-party summary, unresolved). Both are US-stock wholesale catalogues, the shape eBay's policy names as
ALLOWED (docs/us-suppliers.md section 2). Neither catalogue is readable from this container (TopDawg serves a
script shell, Wholesale2B returns empty bodies). Opening either account accepts its terms: owner-only.
**Later the same day, three more angles, all closed:** (1) **LCD coin/PCB microscopes**: a real lane (7-inch: 86.7% sell,
usual $69.99; Elikliv 4.3-inch 1,871 sold at $39.60 over 3.5 years), but the sellers are the brands, and TOMLOV's own
AliExpress store asks **$84.12** for the DM9 that eBay sells at $69; unbranded AE 7-inch units are $54.89 to $56.87,
4.3-inch $28.61+, both losses at the eBay price. (2) **Deluxe rummy sets**: US sellers at $29.95 to $33.95 sell 1 to
2.4 a month. (3) **China-located eBay sellers with long, steady sales** (read off every lane file on disk, age 60+
days, 10+ sold): the standout, a dash-cam GPS mount at 343 sold in 140 days, is **`seller 3`**, the
brand itself; the rest are brand batteries (DJI, Energizer), Pokemon, a HOND-A emblem, and Japanese brand tools.
Nothing a supplier we can reach would sell us.
**CJ all-warehouse (China included), same near-misses, 2026-09-24:** 3-head solar light $19.88, 300 LED solar curtain
$8.36, no rummy set, no aluminum bike holder, remote-control caddies $37.99+. All dearer than AliExpress. Closed.

## REMOTE-CONTROL ORGANIZER, PHOTO-MATCHED: THE $9.99 WAS A DIFFERENT PRODUCT. (2026-09-24, second session)
Handoff candidate 1 (`docs/handoff-2026-09-24.md`), re-read live. Supplier AliExpress 1005009905982018
(HomelyChef Store, 4.3 stars on 3,753 reviews, "item as described" 4.3, 10,000+ sold): black $2.98 (stock 107),
"White" $2.52 (stock 110), freight read per SKU $1.99 CAINIAO_FULFILLMENT_STD, CN 6-11 days. Size from its own
gallery: 18 cm x 7 cm (7.09 x 2.76 in). Spec: plastic (PP), no brand. **Option trap: the "White" option's own
photo is CREAM / IVORY, not white.** A listing must call it ivory or cream.
**Photo match against every eBay seller in the "4 compartment" lane (Browse, 361 active):**
- The $7.50 "leader" (398334544795, 3 sold in 26 days) and seller 4 $11.99 are a CLEAR ACRYLIC
  BOX, a different product. The $12.99 and $13.99 "[4/5 Compartments]" caddies are metal or leather. Not ours.
- The SAME wavy plastic rack sells at: 398309358984 **$5.80 / $6.00, 1 sold in 34 days**;
  800170771799 **$7.99, 1 sold in 103 days**; 366403987459 **$13.29, 0 in 135 days**.
- So the real price for this exact item is **$6 to $8**, at roughly **one sale a month across all sellers**.
Profit (fees 15.54% + $0.40, ivory landed $4.51 / black $4.97), ad 0% / 2% / 5% / 12%:
- $7.99 ivory: $1.84 (23.0%) / $1.68 (21.0%) / $1.44 (18.0%) / $0.88 (11.0%). Black: 17.3% / 15.3% / 12.3% / 5.3%.
- $6.99 ivory: 14.2% / 12.2% / 9.2% / 2.2%. Black loses money at 12% ad.
**Verdict: weak. Clears 20% only as ivory at $7.99 with 0-2% ad, for under $2 a sale, in a lane that sells about
one unit a month.** Adjacent demand that IS real: 193460164756, a black 5-compartment desktop caddy,
$9.99, 1,584 sold (20.4/mo); two copycats at $7.47 and $7.85 sold 2-3 each in their first 3 weeks. Not sourced yet.

## THE AliExpress SEARCH SORT WAS HIDING PRODUCTS. (2026-09-24, second session)
`aliexpress.ds.text.search` with `sortBy: "orders,desc"` (what `winner_match.ae_search` sends) returned the SAME
handful of high-order items for four different leather-caddy keywords: 57 rows, **zero** PU-leather caddies. The
same keywords with NO sortBy returned 40 rows, almost all PU-leather 5-compartment caddies. So the order sort
outweighs the keyword, and **every AliExpress "no match" in the 2026-09-24 400-product sweep was read through it.**
A "nothing on AliExpress" verdict from that sweep is therefore weaker than it looked. Search without the sort, then
rank by orders yourself.

## 5-COMPARTMENT REMOTE CADDY: A LOSS. (2026-09-24, second session)
The eBay winner (193460164756, $9.99, 1,584 sold) is the **Fintie** brand faux-leather caddy, MPN
ASAD007FOS; copies at $7.47 and $7.85 sold 2-3 each in their first 3 weeks. AliExpress has the generic PU version,
read per variant with freight: the ones with real sales and $1.99 shipping land at **$11.25** (Focus On 3C
1005010806515341, $9.26 + $1.99, 600+ sold, 4.8 stars) and **$10.99** (Zhumi Factory 1005008476763828, $9.00 + $1.99,
stock 4). The cheap listings ($2.25 to $5.76) carry $8.55 to $60.49 shipping. Landed is above the $9.99 winner's
price, and $12.99 with no ad still loses $0.68. Closed.

## CURTAIN LIGHTS 3x3 m 300 LED: PHOTO MATCHES, STOCK AND PRICE DO NOT HELP. (2026-09-24, second session)
Supplier AliExpress 1005009559134196 (VZLTXN YJW Store, 4.5 stars on 1,345 reviews, 5,000+ sold, item-as-described
4.4). **In the 3x3M 300LEDS size, Warm White has stock 5 and White stock 6**; only Multicolor ($5.69, 969), Blue
($5.72, 983) and Purple ($5.73, 974) are stocked. Freight re-read $1.99 CAINIAO_FULFILLMENT_STD, now **8-13 days**
(was 6-11). Landed Multicolor **$7.68**.
**Spec traps for the copy:** brand field VZLTXN; "UL" sits in the certification list with nothing behind it; luminous
flux "<60"; 5V USB; **the remote ships WITHOUT its battery** (the supplier's own diagram says so). Claim none of UL,
waterproof or brightness; state "remote battery not included".
**eBay (Browse, 754 active):** photo-matched, it is the same generic light, same remote, same USB box; one seller
uses the supplier's own multicolor frame. Every seller in the top 20 ships from the US in 4-7 days. Multicolor sells
at **$9.97** (267439588029, 54 sold in 342 days) and $9.99; white and warm white at $11.45 to $12.99 (156510605061,
83 sold in 681 days). Profit on Multicolor, ad 0% / 2% / 5% / 12%:
- $9.99: $0.36 (3.6%) / $0.16 / -$0.14 / -$0.84. $11.99: 17.1% / 15.1% / 12.1% / 5.1%.
- **$12.99: $2.89 (22.3%) / $2.63 (20.3%) / $2.24 (17.3%) / $1.33 (10.3%).**
So 20% needs $12.99, which is $3 above the Multicolor sellers, from China at 8-13 days against US stock at 4-7.
The Browse daily limit (429 "Too many requests") was hit after this read, so no further eBay reads that day.

## ORGANIZER CART, SIGNED IN: AND EVERY 2026-09-24 LANDED COST WAS MISSING SALES TAX. (2026-09-24, owner's desktop)
Owner's signed-in cart, US ship-to, USD. **White (cream/ivory in its own thumbnail): $2.14 SuperDeals, "Only 10 left",
list $5.03 -> $2.14 - $0.02 + $1.99 shipping + $0.29 "Additional charges" = $4.40.** Black: $2.53 ($2.40 at 2+, $2.28 at
5+), "Only 10 left" -> $2.53 - $0.03 + $1.99 + $0.32 = $4.81. The "Additional charges" line is buyer-state sales tax,
**7.06% and 7.13%** on a Florida ship-to. The live kits all carry ~7.5% for exactly this, but `winner_match.py` and the
handoff's candidate table did not, so **every landed cost from the 2026-09-24 sweep was ~7% low**. Fixed in
`winner_match.py` (`SALES_TAX = 0.075`). Corrected, at $7.99:
- Ivory at the normal $2.52 (landed $4.85): 18.8% no ad, **16.8% at 2%**, 6.8% at 12%.
- Ivory at the $2.14 deal (landed $4.40): 24.4% / 22.4% / 12.4%. The deal is limited, so it is not the planning cost.
- $8.99 at the normal cost: 26.1% / 24.1% / 14.1%, but no seller of this exact rack has sold above $7.99.
Curtain lights move the same way: Multicolor landed $7.68 -> ~$8.26 with tax, so $12.99 at a 2% ad is 15.8% (17.8% with no ad), not 20.3%.
**Curtain lights, owner's signed-in read the same day:** the screenshots and cart were the **3x1M 100LEDS** size, not
the queued 3x3M 300LEDS. Useful anyway: the page matched the API **to the cent on all 5 colours** (Pink $3.60, Purple
$3.55, Blue $3.55, Multicolor $3.56, White $3.55), so this listing's API prices are not a one-per-shopper promo, and
the 300LEDS figures ($5.69 Multicolor) are probably real too. Cart, White 3x1M: $3.55 - $0.04 + $1.99 + $0.39 tax
(7.09%) = **$5.89**. With that tax rate the 300LEDS Multicolor lands **$8.18**: $12.99 gives 18.4% no ad / 16.4% at 2%
/ 6.4% at 12%, and $9.99 loses money. The 100LEDS size needs **$9.99** to reach 21.5% with no ad (19.5% at 2%), and
its eBay lane has NOT been read (Browse was still returning 429).
**Owner decisions, 2026-09-24:** 300LEDS curtain DROPPED. 100LEDS curtain and the rummy set get eBay lane reads once the
Browse limit resets. Organizer: list at $7.99, 2% promoted, supplier's straw-mat photo as the hero (build files
`remote_organizer_apply.py`, `compose_remote_organizer_images.py`, `product data/kits/remote_organizer_4.json`).
**LIVE 2026-09-24: remote organizer 158334005127** (offer 275508837011, ad 4415749245014 at 2%, $7.99, ivory). Two
required aspects surfaced one per publish attempt in 159897: `Type` (used "Holder", as the comps do) and `Item Height`
("See photos", because no height is documented). Volume pricing PUT returned 200 but eBay silently dropped the
new id (not promotion-indexed minutes after publish); re-run scheduled for 2026-09-25. verify.py IN SYNC,
order_path_audit all clear (18 listings), suppliers 38/38 ALIVE, store_status all clear.

## TALLIT MAKERS ASKED FOR A DEALER PRICE. (2026-09-24, owner's go, FIFTH amendment in docs/owner-decisions.md)
The costing above found that only a maker's price could make the Israeli kosher tallit work, and nobody had
asked one. Under the owner's new $1.00-a-sale floor, an $84.18 tallit mailed by tracked Israel Post (500-750 g,
$28.91) needs a maker's price of about **122 NIS or less with no ad, about 92 NIS at a 12% ad**; a supplier that
ships cheaper raises that limit. **Sent from hugi.liron@gmail.com, Hebrew first with the owner-approved English
below**, asking the dealer price for a single tallit bought after the customer orders, any minimum, direct
tracked shipping to the US buyer with no price slip (cost and time), pickup in Israel instead, and photo rights:
- **Mishkan Hatchelet**, Israel's largest tallit maker (Jerusalem): info@mishkan-hatchelet.co.il (read off its
  own site).
- **Ben's Tallit Shop** (Modi'in Illit), whose wholesale page invites dealers to ask for bulk quotes:
  benstallitshop@gmail.com.
**Owner-only, not emailable from here:** Talitnia (Bnei Brak), maker of the tallits Israel-located sellers
already list; its sites answer automated reads with a verification page (curl: 50 redirects). Israel-Catalog's
dropship program takes a web form only, and its site answers 403 here.
**Left off, with the reason:** Galilee Silks (wholesale needs items retailing $125+, 30% off, so $87.50+ against
an $84 lane), Gabrieli and Jerusalem Tallit (hand-woven wool, premium), Ahuva ($75 minimum per dropship order
plus a tax ID), Judaica.com ($1,000 a year minimum), aJudaica (asked the same morning, reply due 2026-09-28).
**Read the lane honestly before hoping:** Israel-located kosher tallits sell about 0.16 to 0.42 per listing per
month, so a good price here is a slow product, not a route to the 20 sales the badge needs. Reply check:
`calendar.json` `tallit-maker-replies`, 2026-09-30.

## THE 2026-09-23 US-STOCK SHORTLIST READS AS PROMO PRICES. (2026-09-26)
`product data/us_stock_reads_20260923_newlanes.json` was read on 2026-09-23, before
`aliexpress_api.one_per_buyer` existed (it was added the next day, after the neck pillow). Re-read live
on 2026-09-26 with `python aliexpress_api.py --product <id>`, **five of the six products that looked
cheap are ONE-PER-BUYER PROMO prices**:
- Feliztrip inflatable travel pillow 3256812778719351: $5.95, standing **$66.14**, stock 100.
- Hooded velvet memory foam travel pillow 3256812746537523: $10.49, standing **$55.21**, stock 20 / 19 / 17.
- Men's UPF 50+ shirt 3256812913059876: $7.11 across 156 US variants, standing **$64.66**; the only
  variant without the promo reads **$28.59**, and its stock is 0.
- OUTDOORMASTER swim goggles 3256812568142060: $8.82, standing **$23.83**, stock 40.
- 90L waterproof backpack 3256813005795807: $14.59, standing **$42.92**, stock 5.
The sixth, compression socks 3256803942143069 in the 3-pair S-M option, **is** a standing price:
$9.25 against a list of $20.55, stock 2000.
**So the cheap end of that file is not a supplier price list, and a US-warehouse variant is not by
itself a lead.** The standing price is 3 to 9 times the promo, which leaves nothing after fees. What it
costs to be wrong: `python aliexpress_api.py --product <id>` prints `ONE-PER-BUYER PROMO (limit 1)` beside
the price, so the check is one command. The products in that file that were not re-read today are not
ruled out, they are unread.

- 2026-11-23: q-0010 (TikTok 1M+ winter gag gifts under $20): 0 of 5 found; TikTok pages unreadable here and no archive names a gag product. Only unverified lead is a cold-feet slipper film at 15.7M views. See research/findings/2026-11-23-q-0010.md.
- 2026-11-25: q-0043 (product in the 15.7M cold-feet TikTok): not named; the post page served an empty record. See research/findings/2026-11-25-q-0043.md.
- 2026-11-25: q-0044 (Instagram winter wearable reels over 1M): 0 of 5 read; Instagram returned HTTP 429, search lists only store profiles (hello_slippers, sheepers, chatelles_slippers, unread leads). See research/findings/2026-11-25-q-0044.md.

- 2026-11-25 (research/findings/2026-11-25-q-0060.md): q-0043 answered. The cold-feet film now reads 17,761,463 plays and sells Cozy House Slippers (1,289 reviews), a plain slipper, not a gag item; no lead for the second brand.

- 2026-11-30 (research/findings/2026-11-30-q-0136.md): a buyer's own photo on a balaclava already sells at $24.99 to $27.99 (Pawfect House, 4.8 from 35 and 4.83 from 24 reviews, made to order, 8 to 13 days to the US): a version of the mask that cannot be price compared with the $10 printed face. No maker we can order from is found yet.

- 2026-11-30 (research/findings/2026-11-30-q-0138.md): a custom face mask can be made one at a time: Yoycol prints an all over balaclava for $3.29, $9.01 landed in the US for one, about 2 to 3 weeks in all. Its blank has a large eye opening and a seam down the face, so a sample must be seen before any offer leans on it.

- 2026-11-30 (research/findings/2026-11-30-q-0139.md): for a gift product aimed at men, buyers' stated problem is "nothing safe to buy him" and "he already has everything", not a wish for a joke; the gift swap is the one place a funny item is asked for, under a cap of $5 to about $30.

- 2026-11-30 (research/findings/2026-11-30-q-0141.md): on TikTok Shop US 40 listings of the old man mask show 54,276 sold; the leader (Pour Cranny, 20,620) sells one for $12.99 and three for $17.99, free shipping, 7 to 13 days from overseas. 68% of the units were sold by listings shipping from overseas, so speed is not the edge there; the in-app shop and creators are.

- 2026-11-30 (research/findings/2026-11-30-q-0142.md): the old man mask on Hormozi's four market tests: no measured pain, small money ($13 to $25 an order), easy to reach, and not growing (the TikTok leader at about 125 a day in late November against a claimed 1,200 a day in October).

- 2026-11-30 (research/findings/2026-11-30-q-0143.md): the three products of the 2026-11-14 hunt on TikTok Shop US: toenail clipper 15,006 sold at $18.19 to $28.00 with the clearest problem in buyers' words and almost no product complaints; rolling knife sharpener 22,235 sold at about $22 with mixed results; neck light 1,680 sold, bought by workers and readers, not knitters. None meets the $25 margin line at marketplace prices.

- 2026-11-30 (research/findings/2026-11-30-q-0144.md): the toenail clipper for older people has a measured problem felt by two buyers (the older person, and the grown child or spouse who must do the cutting). On eBay it is 4,351 listings at a median $11.91 shipped from the US; on TikTok Shop the leader sold 11,861 at $28.00.

- 2026-11-30 (research/findings/2026-11-30-q-0145.md): the toenail clipper read on the laptop. The buyer who pays today is the older person for their own feet (316 Amazon reviews: 18 say they are older, 8 bought for another adult, 6 cut an older person's nails); the grown child or spouse asks for a person to do the cutting, not a tool (17 of 36 forum askers against 3), and is sent to a podiatrist. Sellers speak to the older person. The market filled in a month: Vontario about 340 active Meta ads since 2026-10-30, EZPIK 61 for the clipper, Truviona 93, one copied ad under 19 page names; the same kind of clipper is $9.99 on Amazon; US searches for "toenail clippers" peaked in February and June 2026 and have been back at the old level since 2026-09-27. TikTok Shop and Reddit refused the laptop too. Data: `product data/clipper_laptop_read.json`. Waiting on the owner: which of the two buyers to build for.

- 2026-11-30 (research/findings/2026-11-30-q-0146.md): the owner wants to start organically and put ad money only behind what is proven to work (first misread by Claude as no ads at all, corrected the same day), so the clipper was checked for unpaid films. The films that travel show a foot doctor cutting thick old nails (YouTube 11M, 10M, 5.7M; TikTok up to 278.3K likes) and sell no clipper; films of the clipper itself stay small (YouTube under 5K for seniors this year, Shorts 38K at most, TikTok mostly under 300 likes, Facebook Reels 451 to 2.4K likes). No unpaid clipper film over 100K views was found, and no site shows sales from an unpaid film. The clipper is not dropped on this read; what it shows is that an unpaid test of the clipper will be slow and its signal weak.

- 2026-11-30 (research/findings/2026-11-30-q-0148.md): the owner asked to "Research wide and niche down" toward a grand slam offer. A first wide board of 14 problems older people and their families already pay to solve (311 Amazon products, 24 Meta ad searches; no reviews read yet): the big sellers are cheap tools the older person buys (jar openers, grabbers, clippers, under $30, many sellers); the higher prices sit where the family buys (reminder boards about $150, bed rails to $168.94, an alarm at $42.46); few ads beside real sales for day clocks, night alarms and toilet aids. Data: `product data/wide_scan_older_buyers.json`. The owner: "Do the deep dive read on these five."

- 2026-11-30 (research/findings/2026-11-30-q-0149.md): the deep read of the five (537 Amazon reviews read one by one, beside the clipper's 316). Two share one buyer, the family carer of a person with memory loss: day clocks ($25.19 to $90.39; complaints: died, no automatic clock change, hard to set) and night alarms ($19.99 to $171.95; complaints: too loud 19, died within months 18, false alarms 10). The same buyer pays $148.75 for a screen the family sends reminders to (1K+ bought last month, 32 of 40 five stars). Few ads by the plain names; carer advice films reach 108K to 2.2M views unpaid. The toilet aid (a buyer after surgery, 43 of 120 one star) and the gait belt (98 of 120 five stars, $6 to $20) fall away. No supplier cost was read. Data: `product data/deep_read_five.json`. The owner: "Yes" (narrow to that buyer, read the open boxes).

- 2026-11-30 (research/findings/2026-11-30-q-0150.md): the margin for that buyer's three products, read first because it could end the idea. From the supplier, landed in the US: a 7 inch day clock $34.70 to $50.18 (up to 25 days) against American Lifetime's $59.95 with free 2 day shipping and Amazon's $25.19 to $59.46; no bed exit alarm with a pager found, a plain motion alarm $8.48 against Smart Caregiver's $24.95; a Frameo photo frame $72.78 against Memoryboard's $149, but it is a different product. Mark's line is missed by the clock and the alarm. The buyer is real; these three units are not a base for the offer. The owner: "Ok. Find me such product."

- 2026-11-30 (research/findings/2026-11-30-q-0151.md): the search for a product for that buyer that is not electronic. None passes cleanly. Fidget blankets and muffs sell at least 4,250 a month at $13.99 to $39.99 and buyers love them, but the dog muff lands at $49.40 from the supplier; breathing pets, puzzles and bibs land at about Amazon's price. One comes close: the anti-strip one piece suit, landed $18.94 to $26.07 against $35.96 to $62.99, with the sharpest pain read all day ("I will not wake to a mess") and buyers who take several, but no Amazon listing shows 50 sold in a month and its faults are zippers, sizes and escapes. Data: `product data/carer_product_search.json`. The owner saw the suit and asked what Claude would do; to a proposed test of the clipper: "No. I want more boxes checked."

- 2026-11-30 (research/findings/2026-11-30-q-0152.md): a scoreboard of 15 candidates against eight boxes. The rolling knife sharpener checks the most (5 yes, 2 half, 1 no): Amazon $31.99 to $59.99 against $13.48 landed, the only candidate whose Amazon price sits well above our cost; advertised since 2025-10-11; unpaid test films at 2.2M and 1.7M views; buyers' complaints on record. Its no is the crowd (about 400 ads, Tumbler, Horl, Hatori); its halves are a mild pain and an unchecked patent. The toenail clipper is next (5 yes, 1 half). Data: `product data/boxes_scoreboard.json`. The owner: "Keep looking".

- 2026-11-30 (research/findings/2026-11-30-q-0153.md): a wider hunt, starting from cost against Amazon's price: 215 well-selling non-electronic products at $28 to $80, 40 picked, 15 found at the supplier by picture and costed. None costs a third of its Amazon price; five cost more than Amazon sells them for; the middle is 1.20 times. The nearest: a heartbeat toy for a new puppy (2.49 to 2.71 times, about 5 Meta ads, TikTok films with 38.8K likes), an airplane sleep support (2.52 to 2.58), a sun visor extender (2.64, about 480 ads). The rolling knife sharpener (2.97) stays the best found. Data: `product data/wide_hunt.json`. The owner then said what is wanted: an edge only they have, a less crowded arena, the narrowing on angle and offer rather than product (docs/owner-decisions.md, 2026-11-30 night).

- 2026-11-30 (research/findings/2026-11-30-q-0154.md): narrow groups of buyers inside the closest products. The first nights with a new puppy (heartbeat toy): about 39 of 81 reviews, about 5 ads by the product's name and 13 for "puppy crying"; buyers' own worries are safety (a dog ate the heat pack; the Velcro opens to the heart), toys chewed apart, and price; margin just short. The family buying the clipper for him or her: 6 wives and 4 children of 316 reviews, 2 of about 1,000 ads, the angle the top TikTok listing already uses; cost $5.98. After a hip or knee operation: seen in three products' reviews, one story advertiser, but this buyer needs it this week. The knife sharpener gives no narrow group and its buyers compare on price (4 of 70 saw the brand's ad and bought the cheaper one). Data: `product data/narrow_groups.json`. The owner: "Can we try both?"; two offers drafted (docs/two-offers-draft-2026-11-30.md).

- 2026-11-30 (research/findings/2026-11-30-q-0155.md): first night products besides the heartbeat toy (314 products, 170 reviews). The litter scent blanket answers the first night with no noise, battery or size, costs $1.68 to $5.82 at the supplier, and is sold by nobody under that name; at least 13 of 70 reviewers of a 12-pack are breeders who already scent a blanket for every puppy and put it in a "puppy go-home pack" (Etsy sells many templates for such packs). Crate covers also help ("my puppy doesn't make a peep") but come in crate sizes. The owner: "Look into both. It seems like a products that might suit both avatars."

- 2026-11-30 (research/findings/2026-11-30-q-0156.md): the scent blanket's two buyers. The new owner does not look for it by name (YouTube's top results for "scent blanket puppy" are about urine smell; the nearest TikTok film has 11.7K likes). The breeder already scents a blanket per puppy, already buys go-home pack items (Etsy templates, personalised breeder kits, scent kits), and is targeted by few ads (about 94 for "dog breeders", 33 for "puppy pack"); AKC litters roughly 200,000 to 350,000 a year (claimed). Plain reading: the breeder buys, the new owner receives. Waiting on the owner: build the offer for the breeder, and how to test it.
- 2026-11-30 (research/findings/2026-11-30-q-0157.md): does the scent blanket calm a puppy? Nothing measured says so. No study tests the mother's smell; three puppy studies test a synthetic pheromone (DAP), one by its maker's institute, and a 2010 systematic review calls that evidence insufficient. 0 of 41 owner reviews read describe a result from a mother scented blanket alone (those who report good nights also had the heartbeat toy). Measured: over 70% of puppies sleeping alone cried the first night (60 puppies); sleeping with another dog cut night crying to almost zero. 24 breeders seen sending a scented blanket home. The offers may not claim calming.
- 2026-11-30 (research/findings/2026-11-30-q-0158.md): kept looking on the scent blanket. Measured: puppies of 4 to 5.5 weeks pick out their mother by smell and prefer her most (Hepper 1994); rat pups cried less after 5 minutes on home bedding, not on clean bedding (1986). Forum owners who used the breeder's blanket alone: 6 say it helped (mostly opinion), 1 says the puppy cried anyway. Still no test of the blanket on puppies, so the offers quote owners as opinion and promise no less crying.
- 2026-11-30 (research/findings/2026-11-30-q-0159.md): scent blanket, round 3. The AKC advises it in its own words ("Bring home a blanket or stuffed toy that smells like your pup's mother, and keep that in their crate"). A 2016 study: adult dogs with separation anxiety left with their owner's clothes had a lower stress hormone rise (28 dogs). Forum owners using the blanket alone now 8 good, 1 bad (opinion). Still no test on puppies; the offers may cite the AKC and the studies, and promise no less crying.
- 2026-11-30 (research/findings/2026-11-30-q-0160.md): breeders already pay $19.99 to $42 per puppy for go-home packs (Flint Creek $35 with a logo blanket; Duck Dogz $28; PetGo $19.99; an Etsy blanket and pillow kit at 75.18 shekels, 119 sales). Purina's free breeder kit is a folder, coupons and a food sample bag, no blanket. The scent blanket pack passes Mark's line from about $17 per puppy. Whether breeders pay that for ours is not measured.
- 2026-11-30: scent blanket dropped (owner, see docs/owner-decisions.md): a towel and free advice do the same job. The product search restarts with a first test: can the buyer get the same result free or from a $2 version? If yes, reject.
- 2026-11-30 (research/findings/2026-11-30-q-0161.md): the free or cheap copy test on all 28 candidates since 2026-11-30: none passes. A dropshipped item passes only if it does something better that buyers' reviews show (the cheap versions' named failure absent in one supplier unit), or the offer adds something that costs us.
- 2026-11-30 (research/findings/2026-11-30-q-0162.md): three gates in order: no free fix or working cheap copy; sells at $35+; a failure the cheap versions' buyers keep naming that one supplier unit's buyers do not. Scan: 28 Amazon listings at $35+ and 1,000+ a month. Boot dryers (fit the ski buyers) fail on fire risk; stainless litter boxes fail on a $28.49 copy and bulk. The rest not yet read.
- 2026-12-01 (research/findings/2026-12-01-q-0163.md): 40 more Amazon searches; 10 pass the cheap copy gate by number; grooming vacuum, cat feeder and neck pillow read in depth: all fail (failures not measurable, a hungry pet, margin $28.58 landed against $35.98). Gate 1 and Mark's margin pull against each other: the edge has to come from who it is sold to.
