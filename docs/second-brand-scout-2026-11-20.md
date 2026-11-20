# A $1,000 a day product for a new brand: scouting pass 2, 2026-11-20

Owner, 2026-11-20: "Find me a 1k per day product. Purple ocean. New brand." Reading only. Nothing here opens an
account, lists a product, buys a sample or makes a film. The gate for starting a second brand is still the
charter's (`second_brand_min_sales`, `docs/owner-decisions.md` 2026-11-18) and is not met today.

Purple ocean, as used here: a market already proven to sell (red), entered with an angle the current sellers do
not own (blue). $1,000 a day at a $50 price is 20 orders a day.

Marks: (M) read by Claude today, (S) somebody else's claim, (G) Claude's guess.

## How this pass differs from 2026-11-18
Pass 1 (`docs/second-brand-scout-2026-11-18.md`) ranked by Reel plays. This pass ranks by sales estimates first,
then checks who advertises on Meta and what the supplier charges. Sources:
- Amazon: asinsight.com/report/US/<keyword> (S), third-party estimates of units a month, report months January to
  July 2026. Amazon itself refused automated reads (HTTP 503, then an "Access restricted" page).
- TikTok Shop US: tokconnect.com best sellers, 30 days to 2026-11-17, and its October dataset; FastMoss blog weeks
  of 2026-11-02 and 2026-11-09; Kalodata figures quoted by netinfluencer.com for October 2026 (all S, all
  tracker estimates).
- Meta Ad Library, US, active ads, read logged out (M).
- AliExpress search, ship to US, signed out, `supplier_search.py` (M). Card prices are new-shopper prices until a
  product page says otherwise.

## The three worth a look

### 1. Cocktail and whiskey smoker kit (Claude's pick)
- Amazon (S): the top generic kit (B0BJV68C17) at $47.99, about 7,000 a month in July 2026 and 20,000 a month in
  June on the gifts-for-men list. About 8 rival listings at 500 to 2,000 a month each.
- Meta (M): "whiskey smoker kit" about 270 active US ads, "cocktail smoker" about 900. Three shops sell it as their
  own product: DrinkSmoked (trydrinksmoked.com; ads running since 2026-05-07 still active; one creative in 23
  copies, another in 12), TryBarvelle (barvelle.net, from 2026-10-18), Smoky Cocktail (smokycocktail.com, from
  2026-10-12).
- DrinkSmoked's page (M): a torch-free smoker at $59.95, an 8-flavour wood set at $29.95, an ice sphere mould at
  $19.95. Their angle is "the ritual, refined": luxury and no fire.
- AliExpress (M, card prices): torch kits $9.03 to $15.21; an electric no-butane kit $16.25; a wooden hood kit
  $9.72 with a was price of $13.88. No product page or cart read yet.
- Why it fits (G): the smoke pouring off when the dome lifts is a two-second silent payoff; a gift for men, not
  tied to one holiday (birthdays, Father's Day, Christmas); small parcel.
- The purple angle (G): every seller found sells luxury and ritual. Nobody sells it funny. A humour brand aimed at
  the person buying the gift (partner, adult child) is the open lane. Not tested.
- Against it: torch kits need butane the buyer supplies; electric kits carry a lithium battery (shipping rules);
  whether Meta treats it as an alcohol ad (age limits) was not checked; Amazon figures are estimates up to 4
  months old.

### 2. Hand casting kit
- Amazon (S): Luna Bean, $29.99, 10,000 a month (April 2026), 45,300 reviews; an established brand.
- TikTok Shop (S): the same kit, 118 a day in 2026-11-04 to 10, up 24%; $779,007 in December 2025.
- Meta (M): about 120 active US ads, all small shops (Tiny Forever Co the most active, from 2026-05-14).
- The purple angle (G): sold today to couples and new parents. A kit for an owner's hand holding a dog's paw is not
  sold by anyone found. Not checked on AliExpress.
- Against it: a cast takes hours to set; the payoff is slow on video.

### 3. Cordless jet blower or pressure washer gun (the most money, the reddest ocean)
- TikTok Shop (S): pressure washer gun $2.21M in October 2026, 1,241 creators, units a day down 39% from mid
  October to early November; jet blower $1.42M in 30 days to 2026-11-17, 1,644 creators.
- Against it: thousands of creators already sell it, lithium batteries, sales falling. Listed for scale only.

## Looked at and set aside
- Galaxy and aurora projectors: about 1,500 active US Meta ads, Govee and a dozen shops. Red.
- LED flying disc (TOSY, a named brand, 60,000 a month on Amazon in January): one brand owns it.
- Foldable LED lanterns 4 pack: $18.93 average on TikTok Shop, under the $20 floor.
- Everything dropped by the two research reads for health claims, cosmetics, food, licences, bulk, price or
  Christmas only (reports kept in the session, not repeated here).

## What $1,000 a day would take (G)
20 orders a day at $50. The first brand's most seen Reel is 318 views (2026-11-20). The product is proven; the
traffic is not. A product does not make $1,000 a day by itself.

## Follow-up the same day: the smoker's real cost and Meta's rule (owner: "Let's do it")
- **Supplier, API read (M)** (`aliexpress_api.py --product`, ship to US; raw in `product data/ae_api/`). The search
  card prices were new-shopper prices; the API prices run about double:
  - 3256808785765916, 4,000 orders, rated 4.9: 4 wood chips set $22.49 plus $1.99 shipping = $24.48, 10 to 16
    days, stock 1,889. With stones $23.79 plus $1.99. The 6 chip options have 5 in stock.
  - 3256811805510564, electric, no butane: $16.25 plus $13.55 shipping = $29.80, 11 to 17 days, stock 986.
  - 3256804607122943, torch kit with a US warehouse option: US stock 0 on all three US options.
  - 3256809489199238 ($10.55 to $11.09) has 4 to 11 in stock. 3256808741682484's cheap option has 2.
  - Left over before payment fees and ads (arithmetic): $25.47 at $49.95, $35.47 at DrinkSmoked's $59.95, on the
    $24.48 kit. The cost per sale of ads is not known.
  - No cart read: the cart needs a signed-in browser. Butane is not in any torch kit read.
- **Meta, read on transparency.meta.com today (M):** an alcohol accessory may be advertised without the alcohol
  rules only if the ad shows no alcohol and no drinking. A smoking glass of whiskey is an alcohol ad: in the US,
  people 21 or older only. A gift buyer audience is over 21 anyway.

## TikTok Shop for this brand (owner asked the same day)
Sources read are third-party guides (S), not TikTok's own pages: a US TikTok Shop needs a US company, a US based
representative, a US bank account, and orders shipped from inside the US; shipping from China is not allowed
there. So not from Israel with AliExpress stock as things stand. TikTok itself (posting films with a link out) is
a different thing and is already in the calendar (`tiktok-shorts-accounts`).

## Not done
- No AliExpress cart read, so the landed cost above is the API's, not the cart's.
- No sample, no photo compared, no review read.
- Meta's policy on alcohol accessories not checked.
- Amazon's live "bought in past month" badges not read (Amazon refused the read).
