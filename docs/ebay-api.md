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
- **25004** "invalid quantity" often a misleading symptom of a variation-axis value mismatch on
  live sync, NOT a real qty=0.
- **25005** two meanings: (a) offer categoryId does not support multi-variation (1300 "Other Scuba
  & Snorkeling" does NOT; use 71161 "Snorkels & Sets"); (b) categoryId is a PARENT not a listable
  leaf (e.g. 33697 Travel Accessories).
- **25019** = category is a real leaf but GATED ("account not approved for this high-risk category")
  for the rehab acct (e.g. 169271 ID & Document Holders).
- **25002** = required item-specific missing, surfaces ONE PER publish attempt. Patch via PUT
  inventory_item; offer stays UNPUBLISHED between tries so retries are account-safe.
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
- WORKING: Trading GetItem + GetCategoryFeatures + GetOrders + GetUser/GetStore/GetFeedback.
- Token scopes: sell.inventory + sell.account + sell.analytics.readonly (+ sell.marketing after
  the grant flow).
