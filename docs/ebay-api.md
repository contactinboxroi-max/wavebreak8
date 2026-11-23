# eBay API reference (Sell Inventory + Trading)

READ THIS before building/repricing/republishing any listing, or when any eBay error code appears.

## Sync model
- Inventory item/group/offer PUTs sync to LIVE listing immediately (no staging).
- A 400-rejected PUT can STILL persist to the inventory RECORD while failing live sync -> item-vs-
  live mismatch. GET-verify after EVERY PUT.
- An UNPUBLISHED offer has no live listing -> PUT edits to it are buyer-invisible + account-safe.
  Use --stage to hold an offer unpublished while patching required specifics.

## Error codes
- **25014** = mixing self-hosted (alicdn) + EPS image URLs. Single-SKU rejects the mix -> make ALL
  images EPS. Multi-var: variations sharing an `aspectsImageVariesBy` value share ONE image set.
  Fix: upload alicdn image to eBay EPS first (Trading `UploadSiteHostedPictures`), then use EPS URL.
- **25709** = `weight.value` invalid (bulk migration left some at 0.0 POUND). Drop stale weight.
  SCOPE AUDITED 2026-07-30: **65 of 79** inventory items carry 0.0 POUND, including **16 of 17
  KIT- SKUs**. Only the 8 pro-dive variations (1.5 lb) are clean. Not an edge case: ANY
  `PUT /sell/inventory/v1/inventory_item/<sku>` fires it, even when weight is untouched and only
  the title changes. Every write path needs the drop guard, not just aspect enrichment.
  Have it: `seo_enrich_aspects.py` (`_drop_bad_weight`), `title_set.py` (`drop_bad_weight`,
  added to title_apply.py after this exact 400 on KIT-adv-drybag, moved 2026-10-28), and
  `dive_nav_gallery_revise.py`, `video_attach.py`, `reskin_apply.py` and the adventure fixes (all import it). **GROUPS ARE IMMUNE: an inventory item GROUP
  carries no weight**, which is why `video_attach.py` ran clean on the group path for a year and
  then failed on all five of its first real single-SKU sends (2026-09-16).
  Safe because all kits are FLAT_RATE free ship, so the block is not needed.
  Check any NEW apply script before its first --commit. **THAT LAST SENTENCE WAS IGNORED ONCE
  AND COST A FAILED COMMIT (2026-09-16, KIT-dive-nav-kit).** The script was dry-run clean for a
  day because its dry run returns BEFORE the PUT body is built, so the 0.0 weight was never in
  anything that got inspected. A dry run that stops short of the body is not a check for this.
- **25004** "invalid quantity" often a misleading symptom of a variation-axis value mismatch on
  live sync, NOT a real qty=0.
- **25005** two meanings: (a) offer categoryId does not support multi-variation (1300 "Other Scuba
  & Snorkeling" does NOT; use 71161 "Snorkels & Sets"); (b) categoryId is a PARENT not a listable
  leaf (e.g. 33697 Travel Accessories).
- **25019** TWO meanings, read the `parameters` not the message. (a) **Item location in a country
  different from the seller's registered address is REFUSED**, parameter text "forward-deployed
  item in a country different from your registered address ... export policy". Measured
  2026-09-16 trying to declare a CN ship-from on an IL-registered account. Not workaroundable by
  any field: it is the Overseas Warehouse Block Policy, and only eBay's approval lifts it
  (docs/us-suppliers.md section 6, 2026-09-26).
  **AND THE REJECTED PUT STILL WROTE THE OFFER RECORD**: 25019 is a publish-time refusal, so the
  Inventory side took the change. Re-GET after any 4xx on an offer PUT. (b) category is a real
  leaf but GATED ("account not approved for this high-risk category")
  for the rehab acct (e.g. 169271 ID & Document Holders).
- **25002** = generic "user error". THREE distinct failures wear this one id, so read the `message`,
  not the id. Surfaces ONE PER publish attempt. Patch via PUT inventory_item; the offer stays
  UNPUBLISHED between tries, so retries are account-safe.
  **0. TRANSIENT, AND IT IS THE FIRST THING TO RULE OUT: "System error. Unable to process your
  request. Please try again later." with NO `parameters` list. Hit 2026-09-18 publishing
  KIT-kayak-seat: the identical retry, no body change, returned **200**. So the cheap move on any
  25002 whose message says "try again later" is a plain retry BEFORE hunting aspects, because
  this variant carries no field name to hunt with. It is the same shape as the campaign-ad GET
  lag: a 4xx/5xx that does not mean the thing you think it means.**
  1. **Required item-specific missing.** The original meaning. Add the aspect, retry.
  2. **Aspect over its maxValues cap.** "Sport/Activity should contain only one value. Remove the
     extra values and try again." Hit 2026-07-31 on cat 21229 with
     `"Sport/Activity": ["Skiing", "Snowboarding"]`. The leaf name covers three snow sports but the
     aspect still caps at 1. A too-long list reads as a MISSING-specific error, which sends you
     hunting for a field that is not missing. When an aspect is a natural set (sport, colour, size),
     assume cap 1 until proven otherwise and carry the extra keywords in the TITLE, where they cost
     nothing.
  3. **No-op offer PUT -> "Location information not found."** Red herring: the merchantLocationKey
     is valid and ENABLED (check with `GET /sell/inventory/v1/location?limit=50`). eBay rejects a
     `PUT /sell/inventory/v1/offer/<id>` whose body already equals the stored offer. Bites on
     RE-STAGE, which is routine: aspects live on the inventory_item, so any aspect fix means a
     second `--stage` against an unchanged offer. Fix = diff the live offer against the built body
     and skip the PUT when nothing drifted (pattern in `ski_snowboard_travel_kit_apply.py` step 4, and in
     `_templates/kit_apply.py` since 2026-09-24, so every new builder inherits it, and in `products.py
     build` since 2026-09-28).
     Skipping a write is strictly safer than sending it. Do NOT "fix" this by recreating the offer.
- **25101** "Invalid <ShippingPackage>" on publish = do NOT send `packageWeightAndSize` with a
  FLAT_RATE free-ship fulfillment policy ("WB8 Intl Free" 417882274022).

## Category validation (hard-won LESSON)
Publish is the ONLY real validator. GetCategoryFeatures Ack=Success + a passing offer POST at
--stage prove NOTHING about listability/approval. To find a good leaf WITHOUT taxonomy scope:
search eBay for comparable live listings, then Trading **GetItem** (small call, NOT edge-blocked)
-> PrimaryCategory. Prefer a mainstream low-risk leaf with several live comparables.
Cruise-kit odyssey (2026-07-25): 33697 (parent, 25005) -> 169271 (leaf but 25019 gated) -> 93839
"Other Travel Accessories" (worked). Required specifics surfaced one-per-attempt: Color, Department.

## Images
- Trading `UploadSiteHostedPictures`: `<ExternalPictureURL>` works; base64 `<PictureData>` via the
  text/xml helper FAILS -> use raw multipart for local files (`eps_upload.upload_local`).
- **REVISING the gallery on a LIVE listing works through the Inventory API. Trading is not needed
  and would be refused anyway.** Proven 2026-08-02 on beach v4 158144213253
  (`beach4_gallery_revise.py --commit`): EPS-upload the new panels, then PUT the new `imageUrls`.
  All four PUTs returned 204 and GetItem `PictureURL` showed the new EPS urls on the live listing
  immediately. verify.py stayed IN SYNC, because a gallery change touches no price or offer.
- **On a multi-variation listing, imageUrls lives in FOUR places and they must agree**: the group,
  plus `product.imageUrls` on every child inventory item. Update all of them in one run. The revise
  script refuses to start if the children disagree with the group, and if the group PUT lands and a
  child PUT then fails, the gallery is MIXED across resources; re-run to converge.
- Keep the unchanged images by carrying their existing EPS urls through from the GET. Do not
  re-upload an image that did not change, and do not assume gallery positions: assert the live list
  is exactly what you expect first.
- **A group PUT is a full replace, so it will drop `videoIds` unless the body carries it.** The GET
  returns videoIds only when the API set it, never for a Seller-Hub attach. See docs/video.md.

## Marketplace Account Deletion (2026-10-02)
The production keys were marked EXEMPT ("I do not persist eBay data"; "App only creates product listings via the
Inventory API... Order fulfillment handled manually outside the app"), which stopped being true: the scout keeps
competitors' listings, prices and seller names, and order_prep.py reads buyers' names and addresses to create the
supplier order. eBay's Growth Check form also requires a subscription. The fix (owner, 2026-10-02): a Pages Function
on the existing Cloudflare Pages project `wavebreak8` (free plan; the CLOUDFLARE_API_TOKEN in the environment can
deploy Pages, not Workers). Endpoint: `https://wavebreak8.pages.dev/ebay-deletion`, code
`cloudflare/pages/functions/ebay-deletion.js`; it answers eBay's challenge and acknowledges each notice with 204,
tested live 2026-10-02; the owner switched the exemption OFF and saved the endpoint the same night (eBay validates it
on save) and eBay's test notification was sent. The verification token is the project's production variable VERIFICATION_TOKEN (Cloudflare
dashboard, Workers & Pages, wavebreak8, Settings), never in the repo or chat. The site's two pages (`public/`: the
July brand page, and the privacy page, which since 2026-10-02 also covers the eBay tools) MUST be in every deployment, which replaces
the whole site: `bash cloudflare/pages/deploy.sh wavebreak8`, and since 2026-11-23 also `bash cloudflare/pages/deploy.sh oldmanwinterco` whenever the mask page or the checkout changed (the same thing by hand: from `cloudflare/pages`, `npx wrangler pages deploy public --project-name wavebreak8 --branch main`)
(wrangler finds `functions/` in the folder it runs from). A notice needs action only if the store holds that user's
data, so no eBay user's username is kept. Since 2026-10-02 the tools no longer save them: scout.py (its log line,
card summary and eye sheet name the item number instead; `shop_learn` removed), demand_scan.py, lane_deep.py,
competitor_inputs.py, and competitor_scout.py and seller_profile.py (their JSON names other stores "store N");
scout's per-run file (`product data/scout/`) is written through `no_names`. The same day (owner "yes clean,
publish") the names came out of the old records: beside an item number the name was dropped, elsewhere it reads
"seller N", numbered within each file; the reseller shop list (`scout_shops.json`, `scout.py shops` and `shop`)
was retired. Old copies remain in git history, which was not rewritten. The privacy page says publicly that no
username is kept: a change that saves one makes that page false.

## Blocked / working from this env
- CORRECTED 2026-10-02: Taxonomy `get_item_aspects_for_category` WORKS with the application token
  (`list.app_token()`), HTTP 200 for category 116743; `products.py` uses it to list eBay's
  RECOMMENDED item specifics before a new listing builds. The category SUGGESTION path is what
  stays blocked.
- WORKS, read 2026-11-08: Taxonomy `get_category_subtree` with the application token (200, tree
  version 134, category 281 gave 119 ids). Trading GetCategories answers **410 Gone** on that day,
  so the subtree call is the way to list a branch (the Jewelry & Watches fee ids in
  `feesModel.categoryFvf` came from it).
- BLOCKED: the Taxonomy category SUGGESTION path, 403 (no commerce.taxonomy scope;
  `get_item_aspects_for_category` works, see above); Trading GetSuggestedCategories + GetCategories
  edge-blocked ("Service Unavailable - Zero size object"); Fulfillment API 403 (no
  sell.fulfillment).
- Marketing API (volume pricing + Promoted): sell.marketing is GRANTED and in use (list.py
  `OAUTH_SCOPE`, docs/rules/publish.md). `volume_pricing_apply.py` (VOLUME_DISCOUNT) +
  `promoted_apply.py` (PLS Standard enroll) work. PLS-Standard enroll =
  bulk_create_ads_by_listing_id into an existing COST_PER_SALE campaign. If a 403/1100 or 400/2004
  ACCESS error ever returns, `marketing_scope_grant.py` is the owner-run OAuth re-consent (mirrors
  analytics_scope_grant.py; it writes a new refresh token, so it is the owner's step; prereq:
  sell.marketing enabled on the App keyset).
- **VOLUME_DISCOUNT schema (confirmed via API 400s + eBay docs 2026-07-26):** list promotions via
  getPromotions `GET /sell/marketing/v1/promotion` (NOT /item_promotion, which has no collection
  GET). Create body: promotionType VOLUME_DISCOUNT, promotionStatus SCHEDULED (RUNNING is runtime-
  only), startDate + endDate BOTH required, `inventoryCriterion` at TOP level (not per-rule),
  `discountRules` (NOT selectedInventoryDiscounts). Each rule = {ruleOrder, discountSpecification:
  {minQuantity}, discountBenefit:{percentageOffOrder}} ALL string values. MUST include a baseline
  rule minQuantity 1 / percentageOffOrder 0, then 1-3 ascending tiers (each % strictly higher).
  eBay docs edge-block curl/WebFetch (Akamai) same as Trading GetCategories; WebSearch surfaced it.
- WORKING: Trading GetItem + GetOrders + GetUser/GetStore/GetFeedback.
- **GetCategoryFeatures ALSO edge-blocked** (confirmed 2026-08-02 on the cat 87089 variations
  probe). Category CHOICE therefore runs by tallying `PrimaryCategory` from GetItem across live
  comps (docs/strategy.md "Category lookup: GetItem-tallying is THE method on this account"); a
  category's recommended aspects come from Taxonomy `get_item_aspects_for_category` (above).
- Token scopes: sell.inventory + sell.account + sell.analytics.readonly + sell.marketing (list.py
  `OAUTH_SCOPE`).


<!-- Moved out of the root CLAUDE.md on 2026-09-22 by the ICM restructure, VERBATIM and unedited. The entry file routes; the shelf holds the content. Nothing here was rewritten, shortened or summarised. -->

## Browse `item_summary/search` WORKS here (corrected 2026-08-03)
This repo said "Browse + Taxonomy 403" and that was too broad. It is true for the CATEGORY
suggestion path. **`GET /buy/browse/v1/item_summary/search` is NOT blocked** and needs only a
`client_credentials` token (no user OAuth, no extra scope). `_compedge.py` has quietly used it all
along. Proven again 2026-08-03 across 24 keyword scans while Chrome MCP was down.
**So a lane scout no longer hard-depends on the browser.** Filters that work:
`buyingOptions:{FIXED_PRICE},conditions:{NEW}`, `limit` caps at 200, page with `offset`.
Read `total`, the price distribution, and the distinct `seller.username` count.
**KNOW WHAT IT CANNOT TELL YOU. Browse returns ACTIVE listings, so it measures COMPETITION and
ASKING price. It says NOTHING about demand.** Terapeak SOLD is the other half of the paired search
(docs/strategy.md "Paired-search lane sizing") and still needs Chrome. An ACTIVE-only read can rank
which lane deserves a Terapeak window. It cannot green-light a lane, and treating it as demand is
the same error as judging a winter product on a July window.
**ALWAYS FILTER THE TITLES BEFORE TAKING A MEDIAN.** Keyword search drags in adjacent junk and the
contaminated median looks perfectly plausible. On the 2026-08-03 scout, `swim training kit` pulled
gym tracksuits and kids float vests and `sup accessories set` pulled billiard aiming trainers;
113 of 178 results were junk, and the raw median ($35.61) survived filtering almost unchanged
($35.33) purely by luck. Print how many rows the filter dropped so the filter itself can be judged.

## The aspect trap (learned 2026-08-02, cost one false store-wide alarm)
**Trading `GetItem` does NOT project Inventory-API aspects into `<ItemSpecifics>`.** On an
Inventory-API listing the element is absent entirely, so a GetItem-based audit prints "0 aspects"
for all 16 listings and reads like a catastrophe. It is a projection gap. Same family as the
`videoIds` trap and the GetItem video flake: **GetItem is authoritative for the LISTING, and silent
about anything the Inventory API owns.** Aspects live on `product.aspects` of the INVENTORY ITEM.
**Second half of the trap: on a MULTI-VARIATION listing the aspects are SPLIT across two
resources.** The per-SKU inventory item carries only the variation axes (Capacity, Color) and the
inventory item GROUP carries every shared descriptive aspect. Reading only the SKU reported 1-2
aspects on three healthy listings and nearly produced a second false alarm inside an hour.
`audit_specifics.py` was rewritten to merge item + group, resolve targets from listings.json (the
old version hardcoded 7 ItemIDs, one of them the ENDED Beach v3), and drop the
`GetCategorySpecifics` diff (Akamai-blocked here); it compares against the store's own common set.
eBay's own recommended list is readable through Taxonomy `get_item_aspects_for_category`, which
`products.py` uses.
**It also RETRIES once on the transient `25001` "A system error has occurred" that the Inventory
API throws on random single SKUs.** Two consecutive runs hit it on two different SKUs, and before
the retry a failed read rendered as "0 aspects", which is a read failure wearing the costume of a
real gap. Never let an unreadable resource print as an empty one.
LIVE RESULT: all 16 carry 8 to 12 aspects. **Nothing needs filling. All four flagged "gaps" were
non-gaps** once each was checked against live data one at a time:
- pool-swim-kit "missing Sport/Activity" -> it has carried `Sport = ['Swimming']` since launch.
  **Cat 74051 names the aspect `Sport`; the outdoor cats name it `Sport/Activity`.** Alias, not gap.
- fishing-tool-kit "missing Sport/Activity" -> **cat 179997 does not use that aspect at all.**
  GetItem-tallied all 3 known live comps: Brand / Type / Color / Material are the common names
  there and the listing already carries all four.
- family-bundle "missing Color" -> carries Adult Color + Kids Color on purpose.
- beach-dry-set-v4 + dive-light-kit "missing Material" -> the only arguably real ones (87089 comps
  do use Material) but the VALUE is undocumented. Neither listing states a material anywhere in its
  copy and the component registry records none; only the beach waist pack is documented as PVC.
  Filling them means INVENTING a spec claim on a not-overclaiming account. **Left empty on purpose.**
**THE LESSON: aspect NAMES are category-specific, so a store-wide diff MANUFACTURES false
positives. Never fill an aspect because the audit flagged it.** GetItem-tally live comps in that
exact leaf to confirm the category uses the name, then confirm the value is documented rather than
assumed. `audit_specifics.py` now folds known aliases and prints its gap list as questions, not
findings. `aspects_apply.py` exists as the safe filler (dry-run default, resolves from
listings.json, refuses unresolvable names). Since 2026-09-27 its PLAN holds five singles' values,
checked against eBay's own Taxonomy list and documented in each product's research record, each
needing its own COPY yes; the five kit listings above stay in BLOCKED with the reason. **It INJECTS
the videoId from video_ids.json rather than echoing the
GET**, because a Seller-Hub-set videoId is invisible to the GET and a full replace would drop it.

## FEEDBACK REQUESTS HAVE NO API. Settled 2026-08-04, do not re-investigate.
Trading returns **ErrorCode 2 "Unsupported API call"** for both `RequestFeedback` and
`SendFeedbackReminder`, which is the same answer a made-up verb gets. Controls in the same run:
`GetFeedback` -> Ack Success, `LeaveFeedback` -> 10009 "No <CommentText> exists", a VALIDATION
error that proves a real verb behind it. (Seller Hub has no "Request feedback" button either: the owner
checked every order menu on 2026-10-13. The request is a Seller Hub "Message buyer" by the owner.)
No feedback-request verb exists, and there is no REST feedback API in the Sell suite either. The
request itself is a plain message to the buyer, and messaging an order's buyer does work through the
API (`AddMemberMessageAAQToPartner`, Ack Success on a real order 2026-10-10, below), but no script
sends a feedback request and none has been sent that way: `feedback_prep.py` stays a detector, and
the owner sends each request from Seller Hub > Message buyer on one yes (calendar
`feedback-request-balaclava`), never with any reward.

## Tracking upload (Trading `CompleteSale`): PROVEN
**PROVEN: the first live upload was order 10-15236-15568 on 2026-10-01**; 12-15259-30044 on
2026-10-12 (Ack Success and VERIFIED, carrier name YunExpress Standard Shipping accepted; calendar
`fulfilment-auto-after-first-upload`) and 08-15312-74280 on 2026-10-18 (Ack Success, re-read with
the tracking) followed. `order_guard.py upload` builds a `CompleteSale` with one
`ShipmentTrackingDetails` per parcel and GET-verifies by re-reading the order. Still unknown:
carrier validation, the "validated" half of "tracking uploaded on time and validated" (eBay
accepting a carrier name is not proof it validates it).

## Two "Seller-Hub-only" flows that are actually APIs (found 2026-08-04)
Both were assumed to need a browser. Neither had ever been tested.
- **Buyer message REPLIES are API-capable**: `AddMemberMessageRTQ` returns **17454 "Message body or
  subject is invalid"** on an empty body, a validation error, so the verb exists and this token is
  authorized. Combined with GetMyMessages below, the whole read-and-reply loop can run from any
  device with no Seller Hub. NOT yet wired into a script, and a reply is still a per-action-confirm
  category. `AddMemberMessageAAQToPartner` (initiating rather than replying) returned a generic
  10007 on the 2026-08-04 probe, but **WORKS on a real order: Ack Success on 2026-10-10** (eBay
  12-15259-30044, ItemID + RecipientID + QuestionType Shipping, ticket 4653d532, owner's yes).
- **Trading `GetMyMessages` WORKS** (Ack Success). Buyer mail is readable from any device, no extra
  scope. **Query it with `ReturnHeaders`.** Asking for `ReturnMessages` without explicit MessageIDs
  returns NOTHING, which reads as an empty mailbox rather than a wrong query, the same
  failed-read-wearing-a-clean-result costume as the "0 aspects" alarm. Filter eBay's own notices:
  at audit, 18 of 18 messages were from eBay and none from a buyer.
- **Negotiation API is reachable AND NOW WIRED UP** (`watchers_send.py`, 2026-08-04).
  `GET /sell/negotiation/v1/find_eligible_items` returns **204** (= no eligible items), not 403.
  **The SEND is authorized on the CURRENT token, no `sell.negotiation` scope needed**: POSTing
  `send_offer_to_interested_buyers` with a fake listingId returns **400 API_NEGOTIATION "Invalid
  value for listingId"**, a field-level validation error, which only happens AFTER authorization
  (a missing scope is 403). That probe also confirmed the accepted body: `offeredItems[]`
  (listingId / discountPercentage / quantity) + `message` + `allowCounterOffer` + `offerDuration`.
  **The API path is SAFER than the modal, not just more portable.** The Seller Hub modal ships
  with "Send automated offer" CHECKED, turning one approved send into a 7-day standing auto-offer
  rule that a per-send confirm does not cover. This endpoint has no such field: one call, one
  offer, nothing to forget to untick.
  **`watchers_send.py` is dry-run by default and refuses in five separate ways**: an unresolvable
  or ambiguous positional is a hard exit (never a fallback to some other listing, per the
  unpromote.py near-miss), a listing with no OFFER_CAP entry is refused rather than given an
  invented cap, a `--pct` over the price cap is refused, a `--pct` that puts ANY tier under the 6%
  floor is refused with the offending tiers printed, and anything eBay does not list as eligible is
  refused even when our own margin maths is happy (eligibility is eBay's call, not ours).
  Verified the refusals fire BEFORE any POST, including under `--commit`.
  **`watchers_send.py`'s SEND HAS NEVER RETURNED A 200.** The first offer of test T4 (the
  balaclava's 3 watchers, 2026-10-12) was sent by the owner by hand in Seller Hub, 'Send automated
  offer' unticked; kits and multi-option listings do not qualify (product data/brand_ab.json
  `t4-watcher-offers-2026-10`). So the happy path is proven for auth and schema but NOT end to end.
  Expect to debug the first real send, and do not treat it as battle-tested.

## Browse read limit (read 2026-10-25)
`buy.browse` allows 5,000 calls a day, reset at 07:00 UTC (eBay's rate limit read, which costs no
call: `scout.quota()`). On 2026-10-25 the count reached 5,170 by 11:30 UTC: the daily operator
spent most of it and then stopped on the Claude usage limit before saving any line, so the day's
research was lost. A second bucket, `buy.browse.item.bulk` (getItems, 5,000 a day), answers 403
"Insufficient permissions" for this app: it is a limited release, so it is not a way around the
limit. Audits that read every live listing through Browse spend the same bucket as the research;
read them after the day's research, or through Trading GetItem.
