<!-- Moved out of the root CLAUDE.md on 2026-09-22 by the ICM restructure, VERBATIM and unedited. The entry file routes; the shelf holds the content. Nothing here was rewritten, shortened or summarised. -->

## Fulfillment / reorder (buyer purchases)
- `fulfillment.json` (root) = single source of truth: ItemID -> tiers -> components -> AliExpress
  URL + cost + which variant to pick. `Aliexpress suppliers/Sets/<Kit>/` = clickable `.url`
  shortcuts + `REORDER NOTES.txt`. Append a block per NEW listing.
- **Choice-cart ship rule**: a SET = ONE Choice cart. Free ship only when subtotal clears the
  threshold. Threshold is SHIP-COUNTRY dependent: **US = $10** (confirmed live 2026-07-26 cart-tax
  test); IL context reads $12 (irrelevant - real dropship ships to US buyer). Under -> ~$1.99 flat
  ship. Ship-to = eBay BUYER address (true dropship). **STOP at cart, owner pays.** AliExpress prices
  HIGHER under US ship-to than ILS/3.7 estimate - always confirm US context (top-nav flag = US).
- **SUPPLIER LINK ROT is a recurring failure class, and it always fails SILENTLY** (neck fan, then
  Beach v3's BOM). The page still loads, so nothing flags it. `python supplier_audit.py` = the
  OFFLINE half (identity, duplicate ids, cost drift, shared-part blast radius). It deliberately does
  NOT check liveness: a plain fetch against an AliExpress PDP returns an SPA shell that looks
  identical for a healthy item, a dead item and a redirect, so a fetch-based checker passes exactly
  the failures that matter. **Liveness needs a RENDERED page, and there is now an automated route:
  `python supplier_check.py --all --backend local` from the desktop.** The manual fallback is
  Chrome MCP: navigate to `aliexpress.us/item/<id>.html?shipTo=US`, then compare the FINAL
  `location.href` id against the requested one and confirm the variant you actually buy still
  exists. **Sign in first, or the price it reports is the $1.09 new-shopper promo.**
  **`supplier_check.py` = the LIVE half, and AS OF 2026-09-21 IT IS PROVEN AGAINST REAL PAGES.**
  Modes: **`--checklist` (the manual check sheet with canonical URLs; needs no backend, no
  credential and no desktop, so it still works from the iPad)**, `--backend stub` (fixtures,
  proves the LOGIC only), **`--backend local` (persistent-profile chromium. THIS IS THE WORKING
  PATH: it ran a full 38-product live audit from the desktop on 2026-09-21, and the earlier
  "dead code until a desktop exists" note is obsolete)**, and `--backend browserless` (hosted
  chromium; **CONSIDERED AND DECLINED 2026-08-16, see the iPad section for the rationale and the
  revisit trigger**).
  **The local backend imports scrape.py rather than reimplementing it** and inherits the warm
  captcha profile, the US ship-to cookies and the webdriver masking that file already solved.
  It also uses `scrape.has_captcha`, so a captcha wall is reported as a FAILED READ instead of
  passing as "no title". Run HEADED once to solve the captcha, then `--headless` works.
  `--all` walks products by BLAST RADIUS (most-shared first: the floating pouch is in SIX kits,
  anti-fog in 3), `--top N` cuts it short, and UNREADABLE rows are printed as "NOT a pass". It classifies ALIVE / DEAD / **UNREADABLE**, and the third one is the
  point: a render with no title is a FAILED READ, never an absent product, which is the
  "0 aspects" costume all over again. Canonicalises before comparing ids so a legacy 1005 link is
  not a false alarm, calls a redirect-to-a-different-id DEAD (the neck fan shape), and can fail a
  product whose required VARIANT vanished (Beach v3's pink pouch). **`--selftest` is the gate, and
  AS OF 2026-09-21 IT PASSES ON THE LIVE BACKEND AND THE STUB, exit 0.** Its DEAD case is now
  **Beach v3's pouch 3256811467458989** ("Sorry, this item's currently unavailable in your
  location"), NOT the neck fan. The neck fan was the old case and went STALE rather than
  failing: it is measurably ALIVE, so the test was asserting something FALSE, and re-pointing a
  false assertion is not the forbidden move. **The forbidden move is editing
  `product data/supplier_check_fixtures.json` until a broken checker passes, and that file is
  UNTOUCHED.** The fixture's long-unmeasured ASSUMPTION, that a dead PDP renders an unavailable
  marker, is now CONFIRMED by a rendered read. The pouch case is SHIP-TO specific and could come
  back; if it flips to ALIVE, suspect the CASE before the backend. Needs `BROWSERLESS_WS_URL` +
  `BROWSERLESS_TOKEN`, and hard-exits without them rather than degrading to fixtures.
- **PARTIAL LIVE AUDIT 2026-08-16 (owner, by hand from a phone): the 4 highest-blast-radius
  products all PASS the IDENTITY check.** Floating pouch 3256806677515929 (6 kits), anti-fog
  3256808266481523 (3), pro-dive base 3256804453967780 (2), kids set 3256807148383180 (2). No
  redirect to a different product, so the neck-fan failure mode is retired across 10 of 16 kits.
  Identity was confirmed TWICE: once on the JP storefront and again after the region fix with all
  four holding at `aliexpress.us` (the kids-set link came back carrying `jpn2usa4itemAdapt`, the
  reverse adaptation, which is how we know the region change actually took).
  **SUPERSEDED 2026-09-21: the PRICE half is now closed by `supplier_check.py --all` run signed
  in, which reads the price we pay and covered all 38 products.** The VARIANT half is still open
  for the same 4, because `--variant <label>` only confirms the label EXISTS and does not switch
  the price to that variant's. The `--checklist --top 4` sheet below still works and is still the
  phone-friendly route: confirm Black (pouch), 20ml (anti-fog), the four "Set Mount" colours
  (pro-dive base) and codes G/YY/R/L (kids set).
  **PRICE AND VARIANT WERE DELIBERATELY NOT CHECKED. The audit was STOPPED here on purpose, not
  abandoned.** Rationale: identity is the half that makes a kit unfulfillable and it passed, while
  price drift only affects margin accuracy, and the 2026-08-02 audit already found several
  components reading CHEAPER than recorded, so the drift is more likely in our favour. Resume with
  `supplier_check.py --checklist --top 4` and confirm Black (pouch), 20ml (anti-fog), the four
  "Set Mount" colours (pro-dive base) and codes G/YY/R/L (kids set).
  **The NEW trap that surfaced on the first attempt is worth knowing regardless:** the
  `www.aliexpress.us` links redirected the phone to **`ja.aliexpress.com`** with
  `gatewayAdapt=usa2jpn4itemAdapt`, i.e. the JAPANESE storefront quoting JPY with Japanese
  shipping. Item IDs were unaffected (which is why identity still held), but any price read
  there is meaningless for our margins. **The link carrying `?shipTo=US` does NOT guarantee a US
  storefront.** Set region=United States and currency=USD in AliExpress's own settings and
  confirm the domain stays `aliexpress.us`. A price from the wrong storefront is worse than no
  price because it looks exactly like a real reading.
- **AliExpress serves one listing under two ids: `us_id = global_id + 2**51`.** A `1005...` link
  redirecting to a `3256...` page therefore looks like the neck-fan failure and is NOT one.
  CANONICALISE BEFORE PANICKING (`supplier_audit.canon()`). Verified 2026-08-02 on all 7 legacy
  1005 links; every one hit the predicted id with the same product.
- **FULL RENDERED AUDIT 2026-09-21: 38 distinct products, TWO DEAD, and it was run signed in.**
  **This SUPERSEDES the "ZERO dead" result below**, which was true on 2026-08-02 and is not true
  now. Found: **RFID wallet 3256806851912377 -> Cruise Essentials Kit 158117343063** ("this item
  is no longer available!") and **IPX8 pouch 3256809762426441 -> Adventure Dry Bag Kit
  158121294734** ("the page you requested can not be found"). Both are recorded in
  `fulfillment.json`, and **NEITHER HAS A REPLACEMENT SOURCED**; the IPX8 pouch's own note names
  a backup (TOPK, ~$4.59). `order_path_audit.py` still exits 0, because it checks that an order
  RESOLVES, not that the supplier is alive, which is the split that tool's own footer states.
  **THE TWO ARE COMPLEMENTARY HALVES AND BOTH MUST PASS BEFORE AN ORDER IS REAL.**
  **Sign in first or the prices are noise.** The audit was run signed in as liron (USD), and the
  checker now reads the price we PAY (`price-default--current`) rather than the struck-through
  "was" price. See the price note in the fulfillment section for why that distinction cost a
  false six-kit alarm. **It checks ITEM price, NEVER LANDED price**: shipping depends on cart
  pooling and tax only appears at checkout, so the cart remains the authority.
- **FULL RENDERED AUDIT 2026-08-02: all 37 links checked, 36 distinct products, ZERO dead, ZERO
  sold out, zero wrong-product redirects.** Pro-dive base 3256804453967780 CHANGED TITLE (now reads
  "Low Volume Diving Mask...") which looks alarming but is fine: identity holds and all 8 Mask
  Mount / Set Mount colour variants are still there. **Biggest concentration risk = floating pouch
  3256806677515929, now in SIX kits**; it was recorded under both id forms and is now normalised to
  the canonical id. Low stock at audit, reconfirm at cart: RFID passport wallet ("Only 1 left"),
  snorkel mouthpiece 3256809620554550 ("Only 3 left"). Several parts read CHEAPER than the recorded
  landed (kids set, keeper, mouthpiece), so margins are conservative, not at risk.

### Order flow - trigger "get x's order ready to ship" (x = buyer username or name)
1. `python order_prep.py x` -> resolves buyer's UNSHIPPED eBay order to a prep plan (itemId ->
   fulfillment.json tier -> components; Color+Package Option -> exact AliExpress variant).
2. Claude drives AliExpress via Chrome MCP: open each supplierUrl, pick variant, Add to Cart,
   ship-to = buyer address. **STOP at cart. Do NOT pay.**
- Match on username OR ship-to name; UNSHIPPED orders only; pre-rehab orders have blank SKU ->
  resolver maps by itemId + variation specifics. (Sell Fulfillment API 403 -> uses Trading GetOrders.)
