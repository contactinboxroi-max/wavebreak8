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
  Have it: `seo_enrich_aspects.py` (`_drop_bad_weight`), `title_apply.py` (`drop_bad_weight`,
  added after this exact 400 on KIT-adv-drybag), `dive_nav_gallery_revise.py` and
  `video_attach.py` (both import title_apply's). **GROUPS ARE IMMUNE: an inventory item GROUP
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
  2026-09-16 trying to declare a CN ship-from on an IL-registered account. Not workaroundable.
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
     and skip the PUT when nothing drifted (pattern in `ski_snowboard_travel_kit_apply.py` step 4).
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

## Blocked / working from this env
- BLOCKED: Taxonomy API 403 (no commerce.taxonomy scope); Trading GetSuggestedCategories +
  GetCategories edge-blocked ("Service Unavailable - Zero size object"); Fulfillment API 403 (no
  sell.fulfillment).
- Marketing API (volume pricing + Promoted): 403/1100 or 400/2004 ACCESS until sell.marketing is
  granted. UNBLOCKABLE via `marketing_scope_grant.py` (OAuth re-consent url/exchange, mirrors
  analytics_scope_grant.py). Prereq: enable sell.marketing on the App keyset. Once granted:
  `volume_pricing_apply.py` (VOLUME_DISCOUNT) + `promoted_apply.py` (PLS Standard enroll) work.
  PLS-Standard enroll = bulk_create_ads_by_listing_id into an existing COST_PER_SALE campaign.
- **VOLUME_DISCOUNT schema (confirmed via API 400s + eBay docs 2026-07-26):** list promotions via
  getPromotions `GET /sell/marketing/v1/promotion` (NOT /item_promotion, which has no collection
  GET). Create body: promotionType VOLUME_DISCOUNT, promotionStatus SCHEDULED (RUNNING is runtime-
  only), startDate + endDate BOTH required, `inventoryCriterion` at TOP level (not per-rule),
  `discountRules` (NOT selectedInventoryDiscounts). Each rule = {ruleOrder, discountSpecification:
  {minQuantity}, discountBenefit:{percentageOffOrder}} ALL string values. MUST include a baseline
  rule minQuantity 1 / percentageOffOrder 0, then 1-3 ascending tiers (each % strictly higher).
  eBay docs edge-block curl/WebFetch (Akamai) same as Trading GetCategories; WebSearch surfaced it.
- WORKING: Trading GetItem + GetOrders + GetUser/GetStore/GetFeedback.
- **GetCategoryFeatures ALSO edge-blocked** (confirmed 2026-08-02 on the cat 87089 variations probe;
  this line previously listed it as working). So EVERY category-metadata route is dead here and the
  method is tallying `PrimaryCategory` from GetItem across live comps. See docs/strategy.md
  "Category lookup: GetItem-tallying is THE method on this account".
- Token scopes: sell.inventory + sell.account + sell.analytics.readonly (+ sell.marketing after
  the grant flow).
