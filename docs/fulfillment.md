<!-- Moved out of the root CLAUDE.md on 2026-09-22 by the ICM restructure, VERBATIM and unedited. The entry file routes; the shelf holds the content. Nothing here was rewritten, shortened or summarised. -->

## Fulfillment / reorder (buyer purchases)
**CURRENT SUPPLIER STATUS IS A COMMAND, NOT THIS PAGE: `python suppliers.py`** (last recorded
read, no credentials) and `python suppliers.py --live` (re-read every part through the
AliExpress API). Every DEAD / ALIVE below is a DATED audit record, true on its date and not
necessarily today. Added 2026-09-23, after this page's "NEITHER HAS A REPLACEMENT SOURCED"
outlived the replacement by a day.
- `fulfillment.json` (root) = the reorder file every tool reads: ItemID -> tiers -> components ->
  AliExpress URL + cost + which variant to pick. It is BUILT from each product file's registry row
  (`registry.py`, 2026-10-01), so a NEW listing gets its block through its product file (`python
  products.py new <key>`), never by hand. `Aliexpress suppliers/Sets/<Kit>/` = clickable `.url`
  shortcuts + `REORDER NOTES.txt`.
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
  the failures that matter. **Liveness is `python suppliers.py`'s answer** (the AliExpress API, read
  daily; see the section below). A RENDERED page is still needed for what the API cannot see (a
  redirect to a different product, the signed-in page): `python supplier_check.py --all --backend
  local` from the desktop. The manual fallback is Chrome MCP: navigate to
  `aliexpress.us/item/<id>.html?shipTo=US`, then compare the FINAL `location.href` id against the
  requested one and confirm the variant you actually buy still exists. **Sign in first, or the price
  it reports is the $1.09 new-shopper promo.**
  **`supplier_check.py` = the LIVE half, and AS OF 2026-09-21 IT IS PROVEN AGAINST REAL PAGES.**
  Modes: **`--checklist` (the manual check sheet with canonical URLs; needs no backend, no
  credential and no desktop, so it still works from the iPad)**, `--backend stub` (fixtures,
  proves the LOGIC only), **`--backend local` (persistent-profile chromium. THIS IS THE WORKING
  PATH: it ran a full 38-product live audit from the desktop on 2026-09-21, and the earlier
  "dead code until a desktop exists" note is obsolete)**, and `--backend browserless` (hosted
  chromium; **CONSIDERED AND DECLINED 2026-08-16, the decision stands and needs no revisit;
  rationale in docs/environments.md, BROWSERLESS**).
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
  `fulfillment.json` and were replaced on 2026-09-22 (see the correction below).
  `order_path_audit.py` still exits 0, because it checks that an order
  RESOLVES, not that the supplier is alive, which is the split that tool's own footer states.
  **THE TWO ARE COMPLEMENTARY HALVES AND BOTH MUST PASS BEFORE AN ORDER IS REAL.**
  **CORRECTED 2026-09-23: "NEITHER HAS A REPLACEMENT SOURCED" STOPPED BEING TRUE ON 2026-09-22.**
  Commit 6806552 replaced both: RFID wallet -> **3256806728408611** (Pure Chic, black, whose first
  gallery image is the same file the cruise frame already uses) and IPX8 pouch ->
  **3256811891315035** (black; the Adventure gallery was republished to match in ac7e3ed). The
  sentence above and the matching line in CLAUDE.md were never updated, and a session on
  2026-09-23 repeated "no replacement found" to the owner off them.
  **THE 2026-09-23 API RE-READ OF BOTH CARTS, and what it found beyond the two dead parts.** Every
  component of both kits was read through `aliexpress_api.py` (product + US freight) and every
  variant's swatch PHOTO was laid beside the listing's own photos, because the variant codes are
  opaque and the API's colour NAMES are wrong for them (a magenta bag reads "Blue").
  - **Cruise: all 5 alive, 6 to 13 days to the US, subtotal ~$12.53**, so the recorded 13.88 stays
    conservative. Low stock: pouch BLACK 13 (the six-kit pouch), wallet black 12, lanyard dark
    blue 5 (fall back to any solid colour; the listing photo shows six).
  - **Adventure: TWO NEW PROBLEMS, NEITHER A DEAD LINK.** (1) The 5PC nesting set was costed at
    **$4.06, which is the price of the supplier's "Only 1pc bag" variant** (its own swatch says so).
    A real set there is **$13.46 to $14.11**. Same trap as the kayak seat: a single read shows the
    default variant. (2) The **sky-blue 20L** bag the hero shows is out of stock and undeliverable
    on its supplier (code L3, stock 0, freight 505). On the old suppliers the cart would have been
    ~$22.93, landed ~$24.65, **net ~$0.30 (0.9%)** at $34.99.
  - **RE-SOURCED, same products, different sellers:** 5PC set -> **3256806958014542** "mixed 5pcs"
    **$9.23** (3000+ sold, 712 reviews, its gallery carries the same two photos our kit uses); 20L
    sky blue -> **3256805820950973** code L3 **$5.62**, stock 1 (backup 3256808473859930 L3, stock
    1, freight quote failed). Landed **18.64**, net **~$6.31 (18.0%)**. **Sky-blue 20L supply is 2
    units across the market**; if both are gone at order time, STOP and ask the owner.
  - **HONESTY FLAG, FIXED LIVE THE SAME DAY:** the set's own size chart reads **1.5L / 2.5L / 3.5L
    / 4.5L / 6L** and the listing said 2L / 5L / 10L / 15L / 20L. Owner go 2026-09-23,
    `adventure_size_fix.py --commit`. The photos now show the one "mixed 5pcs" set, so that is the
    variant to keep buying. See the Adventure block in `docs/listings/KITS.md`.
  **THE LESSON THAT GENERALISES: a supplier can be ALIVE and the cart still WRONG.**
  `supplier_check.py` answers "does the page exist"; only a per-variant read with the swatch photo
  answers "is the thing we cost the thing we ship". The API makes that read possible from a cloud
  session.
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
  the canonical id. Low stock at audit, reconfirm at cart: snorkel mouthpiece 3256809620554550
  ("Only 3 left"). The RFID passport wallet flagged then went DEAD on 2026-09-21 and was replaced
  (see above). Several parts read CHEAPER than the recorded
  landed (kids set, keeper, mouthpiece), so margins are conservative, not at risk.

### Order flow - trigger "get x's order ready to ship" (x = buyer username or name)
1. `python order_prep.py x` -> resolves buyer's UNSHIPPED eBay order to a prep plan (itemId ->
   fulfillment.json tier -> components; Color+Package Option -> exact AliExpress variant).
2. **From any session, cloud included (since 2026-10-01, owner "yes, build it"):**
   `python order_prep.py x --place` is a dry run built from live AliExpress reads (the exact
   option, stock, price, the shipping option inside the listing's promise, the buyer's address
   with its second line folded into the street line) and proposes a SUPPLIER_ORDER card. On the
   charter's SUPPLIER_ORDER dial (auto since it was set; read `python charter.py`; when it reads ask, first
   `python tickets.py approve <card> --quote "..."`), then
   `python order_prep.py x --place --commit` creates the order UNPAID through
   `aliexpress.ds.order.create` and links it to the eBay order. **The owner pays it in AliExpress
   (Orders, Awaiting payment).** Nothing here can pay. It refuses an order already linked, one
   outside the US, a part whose option name matches more than one live option (record its
   `skuId`), and anything the approved card did not show. Proven on real orders: 2026-10-07 (eBay
   12-15259-30044) and 2026-10-17 (eBay 08-15312-74280) were both created unpaid. Each reply is
   saved to `product data/ae_api/<order>.order_create.json`, which is gitignored, so it exists only
   where the order was placed.
   **A second order for the same eBay sale (a supplier switch after an unpaid order) needs `--redo`
   on both the dry run and the commit (2026-11-17):** without it AliExpress answers with the FIRST
   order's number and makes nothing new. Remove the old link from `product data/order_links.json`
   first, and tell the owner not to pay the old order.
   **By hand instead:** Claude drives AliExpress via Chrome MCP from the desktop: open each
   supplierUrl, pick variant, Add to Cart, ship-to = buyer address. **STOP at cart. Do NOT pay.**
3. **Before the owner pays (since 2026-09-24, owner go):** `python order_prep.py x --cart=<cart
   total with tax>`. It reads that buyer's real price and sales tax off the eBay order, applies
   eBay's fee rates on price plus tax, and prints the exact net with and without an ad fee. It
   records the money (no name, no address) in `product data/order_actuals.jsonl`, the record the
   fee model and the charter's `buyer_tax_ceiling` are checked against over time. **A loss is
   shipped anyway** (a seller cancel is a defect; goals 1 and 4 come first): tell the owner and
   reprice before the next sale.
- Match on username OR ship-to name; UNSHIPPED orders only; pre-rehab orders have blank SKU ->
  resolver maps by itemId + variation specifics. (Sell Fulfillment API 403 -> uses Trading GetOrders.)

<!-- Moved out of the root CLAUDE.md on 2026-09-24 by the second ICM restructure (docs/goal-driven-design.md, owner go 2026-09-24), VERBATIM and unedited. The entry file routes; the shelf holds the content. Nothing here was rewritten, shortened or summarised. -->

## Fulfillment. `fulfillment.json` is the source of truth for reorders.
**Choice-cart ship rule: a SET = ONE Choice cart, and US free shipping needs the subtotal to
clear $10.** Under that, about $1.99 flat. Ship-to is the eBay BUYER address. **STOP at cart,
owner pays.**
**SUPPLIER LINK ROT IS A RECURRING FAILURE AND IT ALWAYS FAILS SILENTLY: the page still
loads.** **WHICH SUPPLIERS ARE DEAD RIGHT NOW is `python suppliers.py`'s answer** (no
credentials, prints the last recorded read; `store_status.py` carries its one-line summary),
**A DEAD PART'S REPLACEMENT is `python backups.py`'s answer** (2026-09-28): a backup checked in
advance per part, re-read with the parts every day (the 06:24 UTC supplier check runs `suppliers.py
--live`), and `backups.py swap <part>` prints the
exact change (it commits only after the owner's yes). Photos are matched by image file.
`backups.py auto` makes the swap without a per-swap yes when the charter dial SUPPLIER_SWAP
allows it: same photos, backup ALIVE, 12% floor (owner, NINTH amendment, from 2026-10-17).
Since 2026-11-18 (owner 'Yes') a backup whose photos Claude compared in a session and found to be the
same product counts too: `backups.py auto --seen <backup id>`.
refreshed by **`python suppliers.py --live`**, which re-reads every part a live listing uses
through the AliExpress API from any session, cloud included. **THIS FILE DELIBERATELY NAMES NO
DEAD SUPPLIER.** On 2026-09-23 it still said two were dead "with no replacement sourced", a
day after both had been replaced (commit 6806552), and a session repeated it to the owner as
fact. The API verdict was calibrated against those same known-dead parts before it was trusted.
**IT CHECKS THE PRODUCT, NOT THE OPTION WE BUY, AND NOT PRICE**, because fulfillment.json holds
the variant only as prose. A live product can still hide a wrong cart: the Adventure kit's 5PC
set had been costed at $4.06, the supplier's "Only 1pc bag" option (found 2026-09-23, detail in
`docs/fulfillment.md`). The rendered check still covers what the API cannot see (a redirect to
a different product, the signed-in page): `python supplier_check.py --all --backend local` from
the desktop, or `--checklist` from a phone. **Sign in first, or the price you read is the $1.09
new-shopper promo.**
-> The audits, the storefront trap, the two-id canonicalisation: **`docs/fulfillment.md`**.
-> US suppliers, and **eBay's dropshipping policy read 2026-09-23 (buying from "another
   retailer or marketplace" after the sale is listed as NOT ALLOWED; AliExpress is a
   marketplace. **DECIDED 2026-09-23 BY THE OWNER: "willing to take the risk"**, so AliExpress
   stays a usable supplier; it lifts no other guardrail)**, plus CJ, Spocket and Doba:
   **`docs/us-suppliers.md`**.
-> The SOURCING SYSTEM (find products outside the niche, watch them, draft orders), defined
   2026-09-23 before any of it is built: **`docs/sourcing-system.md`**.
-> The AliExpress Open Service APP (built 2026-09-22, product and freight READS proven
   2026-09-23, token expires 2026-10-23, buys nothing, and its callback 404s on purpose):
   **`docs/aliexpress-api.md`**.
-> AFTER AN ORDER IS BOUGHT: **`python order_guard.py`** (added 2026-09-24). `link` ties the eBay
   order to its AliExpress order(s), `upload` puts the tracking on eBay (dry run by default;
   `--commit` and the daily `--auto` upload under the charter's FULFILMENT dial, proven since
   2026-10-01, see its docstring), and the daily check flags
   ship-by risk, stalled parcels, and anything near or past the latest delivery date eBay promised.
   **Commit `product data/order_links.json` to master right after a `link`**, or the daily routine
   cannot see it. The July 2026 order shipped with no tracking; this is the check that stops a repeat.
   **Since 2026-10-27 (owner "Yes all"):** once tracking is on eBay, `python order_guard.py note
   <order> --thing <word>` drafts the tracking-day note as a MESSAGE card (each one waits for the
   owner's yes) and `--send` sends it; the daily check flags a shipped order with no card. Each run
   also keeps every arrival in `product data/deliveries.json` (no buyer), which the note, the feedback
   ask and the posts read: commit it to master with the links.

- **RUN `python order_path_audit.py` BEFORE ANYTHING ELSE THAT DEPENDS ON AN ORDER RESOLVING.**
  It synthesizes the order line every LIVE variation would produce, from the variation values
  eBay actually publishes, and pushes it through the real resolver: the `fulfillment.json`
  lookup, `pick_tier`, and `resolve_variant` per component. Read-only, exit 1 on any problem.
  It checks three things a "did it resolve" test would miss: that the itemId has a fulfillment
  entry at all (a miss is UNFULFILLABLE, not "no plan"), that the resolved tier is the one that
  SERVES that SKU and not merely some tier, and that the blank-SKU fallback agrees with the SKU
  path rather than guessing a second answer.
  **The item/group split bites here too.** On a multi-variation listing the variation AXES live
  on the per-SKU inventory item, NOT on the group (the group returns zero variants), so reading
  the group finds nothing and reading a made-up colour tests nothing.
  **It cannot see whether the supplier page is still alive or still carries the variant.** Liveness
  is `python suppliers.py` (the daily API read); the option and the signed-in page are
  `supplier_check.py` (`--all --backend local` from the desktop, `--checklist` from a phone);
  together with this audit that is the whole fulfilment question.
  **FOUND BY IT ON 2026-09-17, and it had been broken for weeks: `pick_tier` matched the Package
  Option against a HARDCODED phrase.** It tested for the literal "mask only" in both the option
  and the fulfillment tier label, while the LIVE value of that variation is "Mask + Mount Only",
  so the Mask tier of pro-dive, the store's ONLY listing with real organic traffic and its only
  tier that has ever converted, returned None. An order for it could not be turned into
  components at all, and it failed as a printed warning instead of an error. Two fixes, and the
  second is the one that generalizes: the option matcher now tests containment of the live value
  in the tier label, so a future rename surfaces as an audit failure rather than a silent None;
  and pro-dive's tier labels now carry their FULL SKUs, because `pick_tier`'s SKU fallback
  matches on the label text and the old label said "SKUs v01-v04", which no SKU can ever match.
  **THE CONVENTION IS LOAD-BEARING: a `fulfillment.json` tier label must name the full SKU of
  every variation it serves.** beach-dry-set-v4 and family-bundle already do; pro-dive did not.

-> Running from a cloud session: credentials, the _B64 trap, fonts, what a cloud session can and cannot reach: **`docs/environments.md`**.

-> Feedback requests have no API (settled, do not re-investigate): **`docs/ebay-api.md`**.

-> Two Seller-Hub flows that are actually APIs (buyer replies, offers to watchers): **`docs/ebay-api.md`**.

-> Core script inventory, the CCR routines and the environment essentials: **`docs/environments.md`**.
