# Which products to advertise: pain, passion and proof (research, 2026-11-11)

The owner asked which of the most profitable listings solve the most painful problem in the most passionate
market, wanted to test Meta ads on them, then said "Start with a proper research backed by real evidence".
These are findings, not authorization: any ad, any spend and any change to a listing each need the owner's yes,
and only the owner turns an ad on or pays. Judged by Claude, not `route.py` (no checkable right answer).

## The plain answer
- **No listing is strong on pain, passion, proof and price at once.** The recurring weakness is price: for 10 of
  the 13 products read, the same kind of item is sold well below our price.
- **Best backed for a Meta ad: the funny face balaclava 3 pack.** It solves no problem, but it is the only product
  with proof that Meta ads for it exist at scale, we are priced under the advertisers, and its single twin is the
  only listing here that sells without help.
- **Best backed for an eBay click ad: the suede steering wheel cover**, then the grease fitting cleaner. Both
  answer a real problem people search for. The cover is the only one of the two that has sold here.
- **The grease fitting cleaner is weaker than first said.** The problem is real and widely watched, but owners
  say a new fitting costs a couple of dollars, and a known brand's cleaner sells at $14.99 against our $41.49.
- **Worth a later look: the 20mm jubilee watch bracelet.** A keen crowd, a named annoyance, our highest margin
  after the gifts, and we are under the known brands. No sign of anyone advertising it, and it is 2 days old.

## How far this can be trusted
- Profit: `verify.py --full`, 2026-11-11, all 83 listings in sync. Views and sales: `analytics_report.py --days 30`.
- YouTube: the first results of one search per product, read directly on 2026-11-11 (US). View counts are lifetime
  and say people look the problem up, not that they buy.
- Outside evidence: three research passes by web search on 2026-11-11. "Opened" means the page was read;
  "snippet" means only a search result summary was seen, since Amazon, eBay, Walmart, Reddit and TikTok refused
  automated reading. Snippet figures may be stale. Reddit member counts come from third party trackers.
- Meta's Ad Library could not be reached from this session. The balaclava and necklace ad evidence is from the
  earlier reads in `docs/balaclava-ad-research-2026-11-09.md` and `docs/next-ad-research-2026-11-09.md`. For the
  other products "no ads found" means none surfaced in web search, not that none exist.
- The YouTube keyword tool had no credits (back 2026-12-03), so there are no search volume figures.
- The store has 5 sales in all. Nothing here is proven by our own sales except where a sale is named.

## The table
Profit is net per sale, with the worst case (a buyer at the highest US sales tax) in brackets.

| Product | Profit | Pain | Crowd | Proof it sells | Price against others | Our 30 days |
|---|---|---|---|---|---|---|
| Balaclava 3 pack | $13.02 ($11.82) | None found: a joke | 61.5M US skier visits 2024-25; about 2,800 active US Meta ads | Ad sellers charge 3 for $49.98 to $57.90 | Under the ad sellers; single masks $4 to $10 at Walmart | Live 1 day. Single: 121 views, 2 sales |
| Steering wheel cover | $8.97 ($8.03) | Real: a worn wheel costs $600 to $1,000 to replace | 240M licensed drivers; not a hobby crowd | TikTok Shop covers at 21.8K and 6.2K sold | Above: $4.20 to $17.89, buyers quote $20 | 25 views, 1 sale |
| Grease fitting cleaner | $11.75 ($10.51) | Real: 2.47M views on the problem, one video 1.54M | 1.9M US farms; TractorByNet 371,871 members | LockNLube $59.99 with 98 reviews; Amazon clones 50+ to 400+ a month (snippet) | Mixed: under LockNLube and Alemite, above $14.99 and $33.49 tools; a new fitting is a couple of dollars | 6 views, 0 sales, not in the first 200 results |
| Jubilee bracelet 20mm | $15.76 ($14.20) | Named annoyance: stock bracelets rattle and pull hair | r/Watches about 3.5M | Strapcode about $65, Uncle Seiko $69, Forstner about $180 | Under the brands; cheap ones reviewed as "tinny" | Live 2 days, 0 views |
| Daughter necklace | $17.48 ($15.88) | Emotional: dads who cannot find the words | r/daddit about 2.0M; rival ads running 450 days | Rivals at $59.95 with 1,157 reviews; Amazon 200+ a month (snippet) | Under the ad sellers, above Walmart's $27.99 | 443 views (424 from ads), 0 sales |
| Vintage oval watch | $18.13 ($16.33) | None: a fashion want | Dress watch buying by ages 14 to 28 up 44% since 2018 | Amazon listings at 4K+ and 1K+ a month (snippet) | Above the $24 bestseller | 114 views, 6,717 showings, 0 sales |
| Milanese band, Ultra | $13.55 ($11.67) | Price only: Apple's is $199 | r/applewatchultra 99k | Many Amazon sellers, counts not visible | Above: $12.99 to $22.99 at Walmart | 1 view |
| Heating pad | $6.90 ($5.93) | The strongest: 24.3% of US adults had chronic pain in 2023 | r/ChronicPain 178k | TikTok Shop pad at 32.5K sold | Above: $17.09 to $34 | 0 views |
| Steam hair brush | $9.70 ($8.51) | Real for curly hair | r/curlyhair about 1.4M | This kind: 101 sold on TikTok Shop | Above: $8 to $31; a scam-watch site calls the offer poor value | 1 view |
| Christmas projector | $10.16 ($9.07) | None: decoration | 91% of US adults mark the holidays | Closest match 72 sold on TikTok Shop | Above: $4.94 to $25.99 | 3 views |
| LED rose dome | $9.49 ($8.66) | None: a gift want | Valentine's spending $29.1B in 2026 | Amazon 100+ a month (snippet) | Above: $6.69 to $26.89 | 0 views |
| Tiger's eye bracelet | $9.47 ($8.45) | Belief, not a problem | 12% of US adults own crystals for spiritual reasons | Amazon 100+ a month (snippet) | Above: $3.99 to $9.45 on eBay | 0 views |
| Pro dive kit, complete | $9.74 ($6.76) | Filming hands free is a want; fogging is the real problem | r/snorkeling about 42k | Camera mount mask 466 sold on TikTok Shop | Above: $36.99 to $43.50 | 5 views, 0 sales |

## What each finding rests on

### Balaclava 3 pack
- Ad market: about 2,800 active US Meta ads for "funny ski mask", 24 advertisers in the first 63 cards, all
  started Sep 24 to Nov 6, 2026 (`docs/balaclava-ad-research-2026-11-09.md`). Many sellers at once is a sign of
  demand, not proof any of them profits.
- Who sees those ads: men 35 to 64 (85.0% and 69.3% of two ads' reach, Europe data,
  `docs/balaclava-foundation-2026-11-10.md`).
- Skier visits: https://townlift.com/2025/05/u-s-ski-industry-reports-2024-25-as-second-busiest-season-on-record
- Against: seasonal; no problem solved; Walmart singles $4 to $10 (snippet) https://www.walmart.com/c/kp/funny-balaclava

### Steering wheel cover
- "Quoted $1,000 to replace the entire steering wheel."; "$600 to replace or $30 cover from Amazon." (a Reddit
  mirror, opened) https://reddit.sentinel-team.org/posts/1slo71d/snapshots/2026-04-15T01%3A01%3A40.183361Z
- "the material did become sticky."; "Most people just get a cover and press on." https://www.tacomaworld.com/posts/30529276
- 240 million licensed drivers in 2024: https://www.fhwa.dot.gov/policyinformation/pubs/our_nations_highways_2026/drivers.cfm
- YouTube, "steering wheel cover install suede": first 12 results total 2,069,593 views.
- TikTok Shop sold counts and prices: https://shop.tiktok.com/us/k/steering-wheel-cover (no suede cover in the first 15).

### Grease fitting cleaner
- YouTube, "clogged grease fitting wont take grease": first 12 results total 2,465,955 views; the top one,
  1,541,309 (video OExN2vzO3VU). "grease fitting cleaner tool": 159,315 in all.
- "two of the zerks would not accept grease." https://www.orangetractortalks.com/forums/threads/clogged-zerks.41447/
- Against, same thread: "they are metric for a couple bucks replaces the offenders."; "it's probably easiest to
  just replace some or all."; "Why would you want to force the dirt/crud blocking the zerk directly into your
  pins and bushings?"
- LockNLube Grease Buster $59.99, 4.8 from 98 reviews, one "It leaks badly. Doesn't work!" https://locknlube.com/products/grease-buster
- Cheaper tools (snippet): Performance Tool W54209 $14.99, JTC $33.49 https://www.walmart.com/c/kp/grease-fitting-cleaner
- Farms: https://www.farms.com/ag-industry-news/usda-releases-2022-census-of-agriculture-176.aspx

### Jubilee bracelet
- "The stock jubilee feels much more flimsy and catches on arm hair quite easily." https://twobrokewatchsnobs.com/strapcode-skx-jubilee-review/
- "The stock 'jangly jubilee' has become the battle cry for SKX enthusiasts." https://www.beyondthedial.com/post/hands-on-review-uncle-seiko-skx-z199-and-super-oyster-bracelets/
- Against: fit depends on the watch, end links are model specific (snippet) https://unclestraps.com/products/z199-bracelet-for-6309-22mm
- The brand prices are from 2020 reviews and may have changed.

### Daughter necklace
- Rival: $59.95, 4.6 from 1,157 reviews https://familylovetree.com/products/daughter-gift-13
- Our own ads: 310 link clicks, 0 orders by 2026-11-11 (`meta_ad.py read`, calendar).
- Against: a security firm's alert on fake Facebook jewelry ads that use heartfelt stories
  https://www.bitdefender.com/en-au/blog/hotforsecurity/scam-alert-fake-jewelry-store-ads-exploit-heart-felt-stories-to-steal-your-money

### Heating pad
- Chronic pain: https://www.cdc.gov/nchs/products/databriefs/db518.htm
- Our record bans "pain" and "relief" for it, so the strongest reason to buy cannot be said.
- 195,000 heated blankets and pads of another brand recalled 2026-09-17 for fire and burns
  https://www.cpsc.gov/Recalls/2026/JKMAX-Recalls-Heated-Blankets-and-Heating-Pads-Due-to-Fire-and-Burn-Hazards

### The rest
Sources for the watch, band, brush, projector, rose, bracelet and dive kit rows:
https://ktvz.com/entertainment/cnn-style/2026/04/01/gen-zs-love-for-retro-watches-has-little-to-do-with-keeping-time/ ,
https://shopping.yahoo.com/style/accessories/articles/amazons-bestselling-vintage-gold-plated-234500707.html ,
https://gummysearch.com/r/applewatchultra/ ,
https://malwaretips.com/blogs/electric-spray-air-cushion-massage-comb-scam-or-legit-the-viral-hair-brush-exposed/ ,
https://shop.tiktok.com/us/k/christmas-projector-light ,
https://nrf.com/media-center/press-releases/valentine-s-day-spending-expected-to-reach-new-records ,
https://www.pewresearch.org/religion/2023/12/07/spirituality-among-americans/ ,
https://shop.tiktok.com/us/k/snorkel-mask

## Which ad for which product
- **Meta** suits what nobody searches for but people react to: the balaclava 3 pack.
- **An eBay click ad** suits what people search for when the problem hits: the steering wheel cover, the grease
  fitting cleaner. It is also the cleaner test: if people already shopping on eBay do not buy, colder Meta
  visitors will not.
- What a click has cost so far: eBay $0.17 (the oval watch ad, 74 clicks, 0 sales), Meta about $0.14 (the
  necklace, 310 clicks, 0 sales). At $0.14 one sale can pay for about 86 clicks on the 3 pack, 76 on the grease
  tool and 58 on the steering wheel cover (worst case profit divided by the click price).
- All three sit inside page test t5 (to 2026-11-30); an ad on one means taking it out of that test.

## Not done
- Amazon's own figures, eBay sold counts for these searches, and Reddit threads were not read first hand.
- Meta's Ad Library was not read for any product but the balaclava and the necklace.
- No US count of tractor owners, Apple Watch Ultra owners or watch hobbyists was found.
