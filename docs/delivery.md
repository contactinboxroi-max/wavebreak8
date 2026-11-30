<!-- Moved out of the root CLAUDE.md on 2026-09-22 by the ICM restructure, VERBATIM and unedited. The entry file routes; the shelf holds the content. Nothing here was rewritten, shortened or summarised. -->

## DELIVERY ESTIMATE CUT FROM 28-55 DAYS TO 13-33, STORE-WIDE. (2026-09-16)
`docs/competitor-research.md` measured the store as sitting **outside the entire observed
distribution of 60 surviving competitors** on delivery estimate: 0 of 60 was slower than us. It
also found delivery is a **BAND, NOT A GRADIENT**: everything inside 20 days performs the same, so
the target was never 7 days.
**WHAT WAS ACTUALLY WRONG, and it took four reads to find.** (1) eBay does NOT render the static
service table: `EconomyShippingFromOutsideUS` is listed 11-23 days and rendered **28-55**, roughly
2.4x, because the declared item location is **Rosh Haayin, IL** and eBay models IL to US transit
while the goods actually leave China. (2) **14 of the 16 listings carried NO explicit fulfillment
policy at all** and fell through to an account default. (3) All four policies on the account were
Economy or US-domestic USPS. (4) **The store's only real order in 12 months (2026-07-04) shipped
on `StandardShippingFromOutsideUS`**, so the faster service was in use once and was replaced by
Economy at some point nobody recorded.
FIXED: new policy **424678066022 "WB8 Intl Standard"** (`StandardShippingFromOutsideUS`, handling
still 2 days, still free shipping), applied to **all 32 offers across all 16 listings**. Rendered
estimate went **28-55 -> 13-33 days** on every listing that Browse reports shipping for (12 of 16;
the other 4 are multi-variation, where the item endpoint returns no shippingOptions, and were
confirmed offer-side instead). Price, margin and shipping cost all unchanged, verify.py IN SYNC.
**WHY 13-33 IS NOT AN OVERCLAIM, and check this reasoning before widening it.** The service table
says 5-10 days, which WOULD be an overclaim against AliExpress Choice. eBay does not promise the
table: it applied the same IL-origin inflation and rendered 13-33, a window that comfortably
contains real Choice transit. **The test was run on ONE listing first and read live before the
other 15 went out**, precisely so a literal 5-10 day promise could be caught and reverted. Do the
same on any future service change: the table value is not what the buyer sees.
**THE ITEM LOCATION CANNOT BE CHANGED TO CHINA. eBay REFUSES IT. SETTLED 2026-09-16, DO NOT
RE-ATTEMPT.** The item location says Rosh Haayin, IL while nothing ships from Israel, and
correcting it to the real China origin looked like the next lever. It is not available:
`PUT` an offer with a CN `merchantLocationKey` and eBay answers **25019** "Cannot revise
listing", with the parameter spelling out why: *"It appears you are listing a forward-deployed
item in a country different from your registered address. These items cannot be listed
according to our export policy."* So a seller registered in Israel may not declare stock in China
without eBay's approval under its Overseas Warehouse Block Policy (amended 2026-09-26, below). This
is a platform rule, not a judgment call: no address or wording gets around it, and applying is the
owner's.
**AMENDED 2026-09-26: THE RULE HAS A NAME AND AN APPROVAL ROUTE, SO "FULL STOP" WAS TOO STRONG.**
It is eBay's Overseas Warehouse Block Policy (export.ebay.com, "Authorization Requirements for
Forward-Deployed Inventory"): since 2025-04-01 a seller shipping from a warehouse in a country other
than its registered address needs eBay's approval, and **Israel was added on 2025-07-15**. "New
sellers, who do not have any forward-deployment selling history, need to apply for eBay approval."
This account has none, so it must apply first; no address or wording gets around that, which still
stands. What changed: the route exists, it is an application, and applying is the owner's (account
policy). Detail and the service bar an approved US warehouse must meet: `docs/us-suppliers.md`
section 6. Nothing here says eBay would approve a China origin for US buyers; that was not read.
Two mechanical notes from that attempt, both worth keeping:
- **A country-only location is REJECTED (25802).** The minimum accepted address is country plus
  EITHER city or postalCode, so declaring a China origin would have required naming a city or
  postcode nobody here can verify. Moot now, but it is the shape of the trap: the API forces a
  specific claim where only a general one is true.
- **THE 400 DID NOT MEAN NOTHING CHANGED.** The PUT was rejected, yet a follow-up GET showed the
  offer holding `merchantLocationKey: CN_SUPPLIER`, because 25019 is a PUBLISH-time refusal and
  the Inventory-side record took the write anyway. The location had already been deleted as
  cleanup by then, so the offer briefly pointed at a resource that no longer existed. Restored
  to `WB8IL1` and re-verified live. **Never treat a 4xx on an offer PUT as "nothing happened".
  Re-GET and look.**
The delivery lever left after this was the shipping service: Standard here, then Expedited from
2026-09-25 (below).
**THIS RUN ALSO DROPPED 7 VIDEOS.** An offer PUT re-publishes the listing; the proven account of
that failure is in `docs/listings/shared-state.md` ("THE DROP IS NOW PROVEN, 2026-09-16").

## fishing-pliers WENT LIVE ON THE OLD ECONOMY POLICY. (found 2026-09-22)
**The 2026-09-16 fix did not reach listings published after it.** fishing-pliers 158307060803,
published 2026-09-18, carries fulfillment policy **417882274022 "WB8 Intl Free"** (Economy), and
Browse renders it **2026-10-21 to 2026-11-18**, against 13-33 days on the rest. An offer GET on
all 33 live offers on 2026-09-22 read **32 on 424678066022, 1 (fishing-pliers) on 417882274022**,
so the 14-kit readout is NOT affected.
**THE CAUSE WAS A DEFAULT:** `EBAY_FULFILLMENT_POLICY_ID` named 417882274022 (Economy) and the
template read it. Fixed: the owner set it to 424678066022 (Standard), confirmed 2026-09-26 (calendar
`fulfillment-default-confirm`), and `_templates/kit_apply.py` and `products.py build` now pick the
policy with `shipping_policy_apply.policy_for()` (below). `verify.py` still does not compare the
fulfillment policy; `products.py check` checks each product file's delivery promise against its
supplier days. The config value is the owner's to change.
**FIXED THE SAME DAY, owner go:** `python shipping_policy_apply.py fishing-pliers --commit`. Offer
PUT 204, GET-verify on 424678066022, and Trading GetItem on the LIVE listing read
`StandardShippingFromOutsideUS`, profile "WB8 Intl Standard". verify.py IN SYNC (price 14.99,
title, 12% bid, sku unchanged). The listing carries no video, so none could drop.
**BROWSE LAGGED THE WRITE:** straight after the commit, the Browse item endpoint still rendered
Economy, 2026-10-21 to 2026-11-18, while GetItem already read Standard. So a Browse read taken
right after a shipping change is not a failure signal. Re-read it later, and trust GetItem for
what the listing carries. It caught up within minutes: the next Browse read rendered
`Standard Shipping from outside US`, **2026-10-06 to 2026-10-26**, matching dive-light's window. Journal 433d5300a510, reversal `--revert --commit`.

## THE NEXT DELIVERY LEVER, IF THERE IS ONE: EXPEDITED, AND ONLY WITH US STOCK. (2026-09-22)
eBay's own service table, read live off Trading `GeteBayDetails` (ShippingServiceDetails):
```
  EconomyShippingFromOutsideUS    table 11-23 days   rendered on our listings 28-55
  StandardShippingFromOutsideUS   table  5-10 days   rendered on our listings 13-33 (live now)
  ExpeditedShippingFromOutsideUS  table  1-4 days    rendered: tested 2026-09-25 (below); live now at 4 handling days, latest date in shipping_policy_apply.py SHOWN_LATEST
  ExpressShippingFromOutsideUS    table  4-7 days    ValidForSellingFlow false
```
**Do not guess the Expedited render off the other two.** The inflation is not a clean ratio
(11-23 -> 28-55, 5-10 -> 13-33). The only way to know is one listing, read live, the same way the
Standard change was tested before the other 15 went out.
**THE HONESTY PROBLEM IS THE WHOLE QUESTION.** Known-good Choice suppliers deliver in roughly 10 to
15 days. Any render shorter than that would promise faster than China ships, and late delivery is
how this account got its "never got it" negative. From China, Expedited is honest only with longer
handling and only for suppliers that fit `shipping_policy_apply.policy_for()` (tested 2026-09-25,
below; `SHOWN_LATEST` and `MARGIN` in that file hold the current numbers). `docs/lanes.md`
(2026-09-22 deep read) found the selling listings in six candidate lanes deliver in a median 3 to 6
days, almost all from the US. Untested: US-warehouse unit cost for any BOM here.

## EXPEDITED TESTED, 2026-09-25: IT OVERPROMISES FROM CHINA. REVERTED THE SAME MINUTE.
The owner created policy **426049561022 "WB8 Intl Expedited"** (`ExpeditedShippingFromOutsideUS`,
free, 2 handling days) in Seller Hub, and approved a one-listing test on curtain-lights-100
158336408318 (card 2dadfdb3, "yes, test on curtain lights"), with the pass bar set BEFORE the
test: keep it only if the latest date shown is 16 or more days out (supplier quote 6 to 11 days
plus up to 2 days to place the order, with margin).
**Browse rendered `Expedited Shipping from outside US`, 2026-10-06 to 2026-10-08, read
2026-09-25: 11 to 13 days.** The table says 1-4, so the Israel-origin stretch is real here too,
but the latest date falls inside real China transit (the supplier alone quotes up to 11 days, and
kit parts up to 14). FAILED the bar. `shipping_policy_apply.py curtain-lights-100 --expedited
--revert --commit` moved it to Standard straight away: Browse 2026-10-07 to 2026-10-27.
`verify.py` IN SYNC; the listing has no video.
**SO: EXPEDITED AT 2 HANDLING DAYS IS NOT A LEVER WHILE GOODS SHIP FROM CHINA** (at 4 handling days
it passes: see the amendment below). The policy itself is the owner's; `--expedited` in
`shipping_policy_apply.py` moves a listing onto it and `--expedited --revert` moves it back to
Standard.
**AMENDED THE SAME EVENING: EXPEDITED AT 4 HANDLING DAYS PASSES, AND IS LIVE ON ONE LISTING.**
The owner asked why 11 + 2 = 13 was not good enough (answer: the quote is an estimate; the fishing
pliers supplier quoting the same 6 to 11 days reads "82.8% within 12 days", so about 1 in 6
parcels would miss a 13-day promise) and chose to raise the policy's handling time to 4 business
days in Seller Hub. Second test, card 2dadfdb3 re-proposed ("Saved, test"), bar set first: keep
only if the latest date is 2026-10-11 or later AND earlier than Standard's 2026-10-27.
**Browse rendered `Expedited Shipping from outside US`, 2026-10-09 to 2026-10-14 (14 to 19
days), read twice 3 minutes apart on 2026-09-25. PASSED both. curtain-lights-100 stays on
426049561022.** That is 13 days shorter than Standard's latest date and inside the roughly 20-day
band this file opened with, while leaving about 6 days over the real worst case. `verify.py` IN
SYNC. So the two-day reading above ("not a lever while goods ship from China") holds for 2
handling days only: longer handling buys the margin. Readout: calendar entry
`expedited-4day-readout`, 2026-10-16. Nothing else was moved; the kits stay frozen.
**THEN THREE MORE, SAME EVENING, owner "1, 2 and 4, Expedited":** remote-organizer-4 158334005127,
mop-holder-6 158336386141 and fuse-kit-300 158337861157 moved Economy -> 426049561022 one at a
time (cards 2d84791b, 60c32274, e2e53415), each supplier quoting 6 to 11 days on the option sold.
Each rendered 2026-10-09 to 2026-10-14 and passed the same bar. `verify.py` IN SYNC; none of the
three carries a video. (The four listings' old build scripts, which read `EBAY_FULFILLMENT_POLICY_ID`
and so would have put a listing back on Economy, were deleted 2026-09-28; `products.py build` picks
the policy by supplier days and refuses a live product.)
**BUILT THE SAME NIGHT, owner "build it": NEW LISTINGS NO LONGER TAKE THE ECONOMY DEFAULT.**
`products.py build` (from the product file's `supplierMaxDays`) and the template
`_templates/kit_apply.py` pick shipping with `shipping_policy_apply.policy_for()` (the fastest of
Expedited / Standard whose shown latest date covers the supplier's max + 2 days to buy + `MARGIN`
spare days; `SHOWN_LATEST` and `MARGIN` in that file hold the current values) and run `check_shown`
right after publish, stopping on a FAIL. `python shipping_policy_apply.py --selftest` covers the
rule. **What still reads `EBAY_FULFILLMENT_POLICY_ID`:** the older kit builders and a few other
scripts; the owner set it to 424678066022 (Standard), confirmed 2026-09-26 (calendar
`fulfillment-default-confirm`).
**EXPEDITED SHRANK TO 17 DAYS, READ 2026-09-29** (it has shrunk again since: `SHOWN_LATEST` in
`shipping_policy_apply.py` holds the current reading). The emotional support turtle 158360250116
(supplier max 14 days) went live on Expedited and `check_shown` stopped it. **Owner, the same day:
"Keep it."** The turtle stays on Expedited by the owner's choice, with fewer spare days than the
store rule's margin, so buy the same day as each sale. Its product file carries `minLatestDays` 14,
so `products.py check` flags it only if the latest date shown falls under 14 days (owner
2026-10-08). The way back, if the owner changes the call: `python shipping_policy_apply.py
emotional-support-turtle --expedited --revert --commit`.
**FOUR 14-DAY CARDS OF 2026-10-04, owner "2":** cards 9dfeecff (heart-bracelet-braided-red),
d6c12c1a (stone-bead-bracelet-multicolor), 7ae73f86 (stone-bead-bracelet-purple-braided) and
c4f49ba5 (leather-bracelet-tiger-eye-2stone) were approved for the turtle's Expedited exception,
which the owner replaced the same day: all four stay on Standard (below).
**EXPEDITED SHRANK TO 16 DAYS, READ 2026-10-04 (a Sunday), THEN TO 15 ON 2026-10-07.** eBay counts
business days, so the calendar span may move with the weekday of the order. `check_shown` caught the
16-day read on leather-bracelet-braided-black-21cm (supplier max 12). Since 2026-10-07 (owner "Up to
11 days (2 spare)") `policy_for` gives Expedited to suppliers of up to 11 days (11 + 2 to buy + 2
spare = 15) and Standard from 12 days; the scout's preference for options that fit Expedited (owner
"12 days or fewer", 2026-10-03) now means 11 days or fewer. Listings already on Expedited were not
moved. The three 12-day listings (peacock-figurine-metal, steering-wheel-cover-38cm-grey,
leather-bracelet-braided-black-21cm) stay on Expedited with 1 spare day by the owner's choice, and
the turtle is the 2026-09-29 exception; each is recorded on its product file (`_deliveryNote`,
`minLatestDays` 14).
**THE FOUR CARDS STAY ON STANDARD, owner "Yes to your recommendation", 2026-10-04.** Once Expedited
read 16 days, the four 14-day cards would have had no spare day (14 + 2 to buy = 16), or about one if
bought the same day, against the 1 to 2 the owner had approved. Claude recommended Standard for all
four; the owner agreed. heart-bracelet-braided-red moved back the same day (offer 297133064011 verified
on 424678066022, buyers see 2026-10-15 to 2026-11-03); the other three never left Standard. The
12-day listings (peacock-figurine-metal, steering-wheel-cover-38cm-grey,
leather-bracelet-braided-black-21cm) stay on Expedited, with 1 spare day since the 15-day read of
2026-10-07, by the owner's "no move to standard" (each product file's `_deliveryNote`). The turtle's
exception (above) is unchanged.

## ONE SPARE DAY SINCE 2026-11-03 (owner "Just cut one spare day"): 14-DAY SUPPLIERS FIT EXPEDITED 5D.
`shipping_policy_apply.MARGIN` went from 2 to 1. Expedited 5d read 2026-11-03 (a Tuesday) on the rose and the
Roman watch: latest 17 days, exactly 14 + 2 to buy + 1 spare. So new listings: suppliers of up to 12 days go on
the 4-day Expedited, 13 and 14 on Expedited 5d, slower on Standard. Live listings did not move
(`docs/owner-decisions.md`, 2026-11-03). The section below is the 2026-10-27 reading at 2 spare days.
**THE 21 MOVED THE SAME DAY (owner "Yes 1 and 2, and move the 21").** Every live Standard single whose supplier
freight read 14 days or less that day, one at a time, each a LISTING card, each offer GET-verified on 430167209022 and
its Browse dates read back (all 2026-11-18 to 2026-11-20, latest 17 days): christmas-table-runner-poinsettia-150cm,
brass-squirrel-figurine, black-cat-head-figurine, stone-bead-bracelet-multicolor, stone-bead-bracelet-purple-braided,
leather-bracelet-tiger-eye-2stone, heated-steering-wheel-cover-12v-black, balaclava-hood-black,
heatless-curling-headband-gray, heatless-curl-headband-coffee, steam-hair-brush-3in1-beige,
false-nail-tips-coffin-xxl-504pc, car-cup-holder-door-clip-black, drill-bit-size-gauge-29-hole, laundry-clip-hanger-pink,
meat-scraper-fat-trimmer-2pc, o-ring-assortment-270pc-green, solar-dragon-garden-light-black,
grip-strength-trainer-counter-red, window-cleaner-magnetic-blue, window-squeegee-2in1-green. None reverted. Left on
Standard: 8 whose suppliers now read 15 to 17 days (their files corrected the same day), and the 12-day suppliers on
Expedited 5d were not moved to the 4-day policy (2 days sooner, no spare; Claude's advice, the owner did not ask).

## EXPEDITED AT 5 HANDLING DAYS, TESTED 2026-10-27: LATEST 17 DAYS. FITS 12 AND 13 DAY SUPPLIERS.
Owner "Yes all" (item 1), then "Done items 1 to 3": the owner copied 426049561022 in Seller Hub as
**430167209022 "WB8 Intl Expedited 5d"**; a policy GET showed it identical except the name and 5 handling
days. Bar set first (card 200acf5c): keep the test listing only if Browse's latest date is at least 18 days
out (its supplier 14 + 2 to buy + 2 spare) and earlier than Standard's. heart-bracelet-braided-red
960011480439 moved at about 09:40 UTC: Browse rendered `Expedited Shipping from outside US`, **2026-11-10 to
2026-11-13, latest 17 days**, read twice; the 4-day policy read 16 the same day and Standard 31
(2026-11-27). **FAILED for a 14-day supplier by one day** and went straight back to 424678066022 (Browse
2026-11-06 to 2026-11-27, `verify.py` IN SYNC, no video on it). So the 5-day policy covers a supplier of
up to 13 days under the store rule: `SHOWN_LATEST` and `policy_for` in `shipping_policy_apply.py` now pick it
for 12 and 13 day suppliers on new listings, and `--expedited5` moves one live listing. Read on a Tuesday:
the 4-day policy has read 15 to 19 across weekdays, so `check_shown` after each move is what catches a
shorter week. On 2026-10-27, 20 live Standard singles had 12 or 13 day suppliers and 26 had 14.
**THE 20 MOVED THE SAME DAY (owner "Yes 1 to 3", then "go all today" after asking why not 3 a day).** Every
live Standard single with a 12 or 13 day supplier, one at a time, gift products first, each offer GET-verified
on 430167209022, a LISTING card per move: led-rose-couple-dome, slipper-socks-fuzzy-red,
tiger-eye-bracelet-double-row, cross-leather-bracelet-gold, mens-cross-leather-bracelet-gold,
mens-multilayer-cross-bracelet-black, rope-chain-3mm-gold-16in, angel-wing-figurine-white,
brass-gentleman-dog-figurine, electric-nail-clipper-grey, closet-hanger-5tier-black, travel-underwear-bag-yellow,
pants-hanger-multilayer-white, cap-carrier-case-black, circuit-tester-2in1-black, epb-release-tool-battery-clips,
fan-blade-puller-kit, fryer-basket-steel-18cm, grease-fitting-cleaner-tool-m10, meatball-spoon-maker-steel.
**Browse ran out of reads partway (errorId 2001, the daily limit, mostly spent by that morning's product
search)**, so the first moves were read on Browse and the rest were confirmed only by Trading GetItem
(`ExpeditedShippingFromOutsideUS`, DispatchTimeMax 5) on all 20; the dates buyers see are re-read on
2026-10-28 (calendar `expedited-5day-reread`). Both listings with a video (travel bag, cap carrier) kept it,
because their videoIds live on the inventory record; `verify.py` IN SYNC, `order_path_audit.py` exit 0. The
26 singles with 14-day suppliers stay on Standard: the 5-day policy would leave them 1 spare day.

## CHRISTMAS 2026: THE LAST MASK ORDER DAY IS TUESDAY DECEMBER 8 (read 2026-11-22, research/findings/2026-11-22-q-0008.md)
Both masks ship from China on "AliExpress Selection Standard" (supplier quote today: grin 8 to 13 days, 3 pack's
slowest face 9 to 15; guaranteed_delivery_days 60, so an estimate). A sale on Dec 8 reaches Dec 24 on the 3 pack's
rule (1 day to buy + 15) and on the store rule for the grin (2 to buy + 13 + 1 spare). eBay shows today: 3 pack
2026-12-04 to 2026-12-08 (16 days), grin on Standard 2026-12-03 to 2026-12-22 (30 days), so the grin's shown latest
date passes Dec 24 from about Nov 24 or 25 while its real delivery would still make it until about Dec 8 to 10.
USPS 2026 (contiguous US, delivery before Dec 25): Ground Advantage and First-Class Dec 17, Priority Mail Dec 18,
Priority Mail Express Dec 19; it matters only if USPS carries the last leg, which was not read. Owner decisions
waiting: the grin to Expedited 5d (2026-11-22-q-0007.md), and one plain line on both listings from Dec 9 that an
order will most likely arrive after Christmas.

## 2026-11-24: what rival 3 packs promise (research/findings/2026-11-24-q-0011.md)
Of 558 US-located old man mask listings read on eBay, 17 promise arrival by Nov 29 and 157 by Dec 2 (to New York 10001);
13 three packs with the fastest dates ask $28.59 to $41.44, against our $39.99.

## 2026-11-28: first One Cart 3 pack order tracked (research/findings/2026-11-28-q-0022.md)
Last leg is Maersk Logistics And Services USA, not read as USPS. Order 1124091956556963 paid 2026-11-17, across US customs day 6.7, at the local facility day 8.6, not delivered at the read (day 11.0). Door day to be logged by 3pack-one-cart-arrival-look.
Also research/findings/2026-11-28-q-0107.md (same read).

## 2026-11-29: research q-0045 (research/findings/2026-11-29-q-0045.md)
Buyer comments on three US resellers state arrivals of next day to 4 days (any product, eBay shows only relative dates); none is about the old man mask.

## 2026-11-30: first One Cart 3 pack order delivered (research/findings/2026-11-30-q-0108.md)
Order 22-15418-41803 (supplier order 1124091956556963) was marked delivered 2026-11-28 21:37 UTC, 11.6 days after payment, 6 days inside eBay's "by Dec 4". One parcel, from the carrier feed only; the Maersk page and the buyer's eBay view were not read.
