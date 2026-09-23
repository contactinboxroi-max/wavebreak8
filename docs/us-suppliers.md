# US suppliers: the constraint, eBay's dropshipping policy, and the plan (2026-09-23)

Owner goal, 2026-09-23: "solve the US suppliers constraint for good, whether it means digging
AliExpress for suppliers, or looking outside it."

## 1. What the AliExpress US-warehouse route measured

Three screens on 2026-09-23 (inflatable neck pillow, $25+ single products, autumn and winter
products), about 30 US-stock products read through `aliexpress_api.py --product`. **One cleared
cost comfortably** (the fabric pool lounger, out of season, held to 2027-02-15 in
`calendar.json`). The failure modes, all measured, detail in `docs/lanes.md`:
- **US-warehouse catalogue is thin.** No snow gaiters, no ski goggles, no nylon camping hammock
  under $21.83.
- **Per-item US shipping kills cheap products.** $2.99 typical, up to $43.17 on windshield covers.
- **Deep-discount prices are often one-per-shopper intro deals.** Feliztrip pillow: cart $5.96
  = $66.27 list minus $60.31, "Max. 1 pcs/shopper". The API's `offer_sale_price` returned the
  SAME promo price, so an API price can be a one-off too. Only a signed-in cart is authority.
- **Stock is shallow.** 1 to 20 units per variant is common; single sizes only on shoe grips.
- **The cheap row is often a different product from the lane** (canvas vs nylon hammock, lunch
  bag vs beach cooler). Every candidate needs the eBay lane re-read as what it actually is.

## 2. eBay's dropshipping policy, read 2026-09-23. THIS IS THE BIGGER FINDING.

eBay's own help page (https://www.ebay.com/help/selling/posting-items/setting-postage-options/drop-shipping?id=4176),
quoted as fetched:
- ALLOWED: "Dropshipping, where you fulfill orders directly from a wholesale supplier, is
  allowed on eBay."
- NOT ALLOWED: "Listing an item on eBay and then purchasing the item from another retailer or
  marketplace that ships directly to your customer is not allowed on eBay."
- "If you use dropshipping, you're still responsible for the safe delivery of the item within
  the time frame stated in your listing and for the buyer's overall satisfaction with their
  purchase."
eBay's export guide (https://export.ebay.com/en/services-tools/shipping/shipping-tips-and-best-practice/drop-shipping/)
adds that the allowed case is an agreement with a wholesaler "to sell specific items prior to
listing them on eBay", and that "a seller who is selling items they purchase from retail sites
or other sources after the item has sold on eBay" is not allowed. A web search summary also
carried the line "A user agreement from another retailer or marketplace does not fulfill this
requirement"; that sentence was NOT seen on a fetched eBay page, so do not quote it as eBay's.

**What that means here, stated carefully.** This store's model is: list on eBay, and after a
sale buy the parts on AliExpress, shipped to the buyer (CLAUDE.md, Fulfillment: "Ship-to is the
eBay BUYER address"). AliExpress is a marketplace. On a plain reading that is the NOT ALLOWED
case. Whether AliExpress's own dropshipping program counts as a "wholesale supplier" agreement
is NOT settled by anything read here, and nothing in this repo records an agreement. **How often
eBay enforces this is unknown and was not measured; do not guess a rate.** The risk that
matters on THIS account: both lifetime negatives are fulfilment failures, and a policy action on
top of that is the account-ending shape CLAUDE.md already warns about. **This is an OWNER
decision about the business model, not a code change.**

## 3. The candidate fix: CJdropshipping (not yet verified by use)

Why it fits both problems: CJ sells TO dropshippers as a supplier and fulfilment agent rather
than being a consumer marketplace, which is the "wholesale supplier" shape eBay allows (whether
eBay would treat it that way is an inference, not a ruling). It advertises US warehouses
(New Jersey and California, 3 to 7 day US delivery, per third-party and CJ's own blog pages)
and an eBay integration. Neither claim was tested here.
**Its API does what the screens need, per its docs** (https://developers.cjdropshipping.com/en/api/api2/api/product.html):
`GET /product/listV2` takes `keyWord`, `countryCode` ("Filter products with inventory in
specified countries"), a sell-price range and warehouse-inventory bounds, and returns
`sellPrice`, `nowPrice`, `discountPrice` and inventory counts; `/product/query` returns
per-variant inventory by country; there is a freight-calculate endpoint. Limits: 1000
requests/day for V1 users, per-second limits, "One IP is limited to a maximum of three users".
**Reachability measured 2026-09-23 from a cloud session:** `listV2` without a token answered
401 `{"code":1600002,"message":"access token cannot be empty"}`, so the host is reachable and
the only missing piece is a credential.

**The owner's steps (creating the account accepts CJ's terms, which is owner-only):**
1. Create a CJdropshipping account.
2. Get an API key from the account's API section.
3. Add it to this cloud environment's settings (environment menu in the session title bar,
   Edit) as the environment variable **`CJ_API_KEY`**. Never paste it into chat. A new session
   picks it up.

**Then, with the key:** re-run the same lanes (the ones measured in `docs/lanes.md` and
`product data/lane_deep_winter_20260923.json`) through `listV2` with `countryCode=US`, price the
winners with freight to a US address, and hold every row to the same bar as AliExpress: cost
under `lane_screen.price_gate`, stock deep enough, the product the lane actually sells, and a
real repeatable price. **A supplier that passes still needs a test order to the owner's own
address before any listing**, because the delivery promise is the thing both negatives were
about.

**RESULT, 2026-09-23: the key works and the screen ran (`cj_screen.py`, 52 lanes). CJ's US stock
does not solve it either.** One lead (a mesh fruit water lounger, $7.90 with US shipping included,
3-7 days, 28.6% at the water-hammock lane's $18.92 median, about $0.38 net at the $11.98 leader), held for
spring with the fabric pool lounger. Three API traps (word-OR search, product-level US filter,
freight quoted on non-US stock) and the full table: `docs/lanes.md`, "CJDROPSHIPPING US
WAREHOUSES". What stays open: whether CJ counts as eBay's "wholesale supplier" is still an owner
call, and still unread.

## 4. Not yet looked at
Other US or wholesale dropship suppliers (for example Spocket, Doba, Wholesale2B) were named in
search results and NOT evaluated. CJ goes first only because its API was confirmed reachable
and documented; that is not a judgement that it is the best supplier.
