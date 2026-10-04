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
according to our export policy."* So a seller registered in Israel may not declare stock in
China, full stop. This is a platform rule, not a judgment call, and no address or wording gets
around it.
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
The delivery lever that IS left is the shipping service, and it has now been spent.
**THIS RUN ALSO DROPPED 7 VIDEOS.** An offer PUT re-publishes the listing. See the video section
below, which is now the proven account of that failure rather than a hypothetical one.

## fishing-pliers WENT LIVE ON THE OLD ECONOMY POLICY. (found 2026-09-22)
**The 2026-09-16 fix did not reach listings published after it.** fishing-pliers 158307060803,
published 2026-09-18, carries fulfillment policy **417882274022 "WB8 Intl Free"** (Economy), and
Browse renders it **2026-10-21 to 2026-11-18**, against 13-33 days on the rest. An offer GET on
all 33 live offers on 2026-09-22 read **32 on 424678066022, 1 (fishing-pliers) on 417882274022**,
so the 14-kit readout is NOT affected.
**THE CAUSE IS A DEFAULT, SO IT WILL RECUR:** `EBAY_FULFILLMENT_POLICY_ID` in the config still
names 417882274022, and `_templates/kit_apply.py` plus 26 other scripts read it. Every new kit
built from the template publishes on Economy until that value is changed. Nothing checks it:
`verify.py` does not compare the fulfillment policy. The config value is the owner's to change.
**FIXED THE SAME DAY, owner go:** `python shipping_policy_apply.py fishing-pliers --commit`. Offer
PUT 204, GET-verify on 424678066022, and Trading GetItem on the LIVE listing read
`StandardShippingFromOutsideUS`, profile "WB8 Intl Standard". verify.py IN SYNC (price 14.99,
title, 12% bid, sku unchanged). The listing carries no video, so none could drop.
**BROWSE LAGGED THE WRITE:** straight after the commit, the Browse item endpoint still rendered
Economy, 2026-10-21 to 2026-11-18, while GetItem already read Standard. So a Browse read taken
right after a shipping change is not a failure signal. Re-read it later, and trust GetItem for
what the listing carries. It caught up within minutes: the next Browse read rendered
`Standard Shipping from outside US`, **2026-10-06 to 2026-10-26**, matching dive-light's window. Journal 433d5300a510, reversal `--revert --commit`.
**THE DEFAULT IS STILL OPEN:** the config value above still names 417882274022, so the next
template-built listing will need the same script until the owner changes it.

## THE NEXT DELIVERY LEVER, IF THERE IS ONE: EXPEDITED, AND ONLY WITH US STOCK. (2026-09-22)
eBay's own service table, read live off Trading `GeteBayDetails` (ShippingServiceDetails):
```
  EconomyShippingFromOutsideUS    table 11-23 days   rendered on our listings 28-55
  StandardShippingFromOutsideUS   table  5-10 days   rendered on our listings 13-33 (live now)
  ExpeditedShippingFromOutsideUS  table  1-4 days    rendered: NEVER TRIED, unknown
  ExpressShippingFromOutsideUS    table  4-7 days    ValidForSellingFlow false
```
**Do not guess the Expedited render off the other two.** The inflation is not a clean ratio
(11-23 -> 28-55, 5-10 -> 13-33). The only way to know is one listing, read live, the same way the
Standard change was tested before the other 15 went out.
**THE HONESTY PROBLEM IS THE WHOLE QUESTION.** Known-good Choice suppliers deliver in roughly 10
to 15 days. Any render shorter than that would promise faster than China ships, and late
delivery is how this account got its "never got it" negative. So Expedited is only honest paired
with a supplier that ships FROM US STOCK. `docs/lanes.md` (2026-09-22 deep read) found the selling
listings in six candidate lanes deliver in a median 3 to 6 days, almost all from the US, which is
why this is the lever worth testing and not a cosmetic one. Untested: US-warehouse unit cost for
any BOM here, and whether eBay renders Expedited from an IL location at all like the table says.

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
**SO: EXPEDITED IS NOT A LEVER WHILE GOODS SHIP FROM CHINA.** It becomes honest only with US
stock, as the section above said. The policy stays on the account unused (policies are the
owner's); `--expedited` in `shipping_policy_apply.py` is the way back to it if US stock ever exists.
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
**BUILT THE SAME NIGHT, owner "build it": NEW LISTINGS NO LONGER TAKE THE ECONOMY DEFAULT.** The
template `_templates/kit_apply.py` and the four single-product builders pick shipping with
`shipping_policy_apply.policy_for(SUPPLIER_MAX_DAYS)` (the fastest of Expedited / Standard whose
shown latest date covers the supplier's max + 2 days to buy + 3 days margin; `SHOWN_LATEST` holds
the 19 and 32 read above) and run `check_shown` right after publish, stopping on a FAIL. Since
2026-09-28 `products.py build` does the same from the product file's `supplierMaxDays`.
`python shipping_policy_apply.py --selftest` covers the rule. **What still reads
`EBAY_FULFILLMENT_POLICY_ID`:** the older kit builders and a few other scripts. The owner was
guided the same night to change that environment value from Economy to Standard (424678066022).
**Owner confirmed the save the same night** ("Environment saved"): `EBAY_PRODUCTION_FULFILLMENT_POLICY_ID`
= 424678066022 (Standard). A running session keeps the old value, so it is checked on the next
run (calendar `fulfillment-default-confirm`, 2026-09-26).
**EXPEDITED SHRANK TO 17 DAYS, READ 2026-09-29.** The emotional support turtle 158360250116
(supplier max 14 days) went live on Expedited and `check_shown` stopped it: buyers see
2026-10-14 to 2026-10-16, latest 17 days, against the 19 it needs. The same read on all 13 live
product records shows the same 17 days on every one; the other 12 (supplier max 10 or 11) still
fit. `SHOWN_LATEST` now holds 17, so `policy_for` gives Expedited only up to a 12-day supplier
and Standard from 13 days. **Owner, the same day: "Keep it."** The turtle stays on Expedited by the
owner's choice, with 1 to 3 spare days instead of the 3-day margin (AliExpress quotes Oct 07 to
13 for an order placed that day, eBay promises Oct 16), so buy the same day as each sale.
`products.py check` keeps reporting it; the way back, if the owner changes the call:
`python shipping_policy_apply.py emotional-support-turtle --expedited --revert --commit`.
**SAME EXCEPTION FOR FOUR CARDS OF 2026-10-04, owner "2".** Cards 9dfeecff (heart-bracelet-braided-red),
d6c12c1a (stone-bead-bracelet-multicolor), 7ae73f86 (stone-bead-bracelet-purple-braided) and c4f49ba5
(leather-bracelet-tiger-eye-2stone) each have a supplier max of 14 days, so `policy_for` gives Standard
(14 + 2 to buy + 3 margin = 19 against Expedited's 17). Claude set out three choices: keep the 3-day
margin, the turtle's exception for these four only, or a 1-day margin for every new product; the owner
chose the second. So each of the four, if approved, is built as usual and then moved to Expedited after
publish (`python shipping_policy_apply.py <key> --expedited`, dry run first, then `--commit`), and each
of its sales is bought the same day (1 to 2 spare days instead of 3). The rule itself is unchanged:
`MARGIN` stays 3 for every other product. Claude reports any late delivery on these four. The way back
for one: `python shipping_policy_apply.py <key> --expedited --revert --commit`.
**EXPEDITED SHRANK TO 16 DAYS, READ 2026-10-04 (a Sunday).** All 17 Expedited listings show buyers
2026-10-16 to 2026-10-20, latest 16 days (17 on 2026-09-29, a Tuesday; eBay counts business days, so
the calendar span may move with the weekday of the order). `check_shown` caught it on
leather-bracelet-braided-black-21cm (supplier max 12, needs 17). `SHOWN_LATEST` now holds 16, so
`policy_for` gives Expedited only up to an 11-day supplier and Standard from 12 days; the scout's
preference for options that fit Expedited (owner "12 days or fewer", 2026-10-03) now means 11 days
or fewer. Listings already on Expedited were not moved. With no margin, the 16 days still cover
supplier max + 2 days to buy for every one of them; the margin they keep: 11-day suppliers 3 days
(the full rule), 12-day suppliers (peacock-figurine-metal, steering-wheel-cover-38cm-grey,
leather-bracelet-braided-black-21cm) 2 days, 14-day suppliers (emotional-support-turtle,
heart-bracelet-braided-red) none, so those two are bought the same day as each sale. Shown to the
owner the same day.
**THE FOUR CARDS STAY ON STANDARD, owner "Yes to your recommendation", 2026-10-04.** Once Expedited
read 16 days, the four 14-day cards would have had no spare day (14 + 2 to buy = 16), or about one if
bought the same day, against the 1 to 2 the owner had approved. Claude recommended Standard for all
four; the owner agreed. heart-bracelet-braided-red moved back the same day (offer 297133064011 verified
on 424678066022, buyers see 2026-10-15 to 2026-11-03); the other three never left Standard. The 12-day
listings (peacock-figurine-metal, steering-wheel-cover-38cm-grey, leather-bracelet-braided-black-21cm)
stay on Expedited with 2 spare days, as recommended. The turtle's exception (above) is unchanged.
