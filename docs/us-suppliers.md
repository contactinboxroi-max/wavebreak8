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
**OWNER DECISION, 2026-09-23:** asked, the owner answered "I don't know the answer regarding the
eBay policy but I'm willing to take the 'risk'." So the AliExpress after-the-sale model continues
as a KNOWN, ACCEPTED policy risk, and a supplier no longer has to be a "wholesale supplier" to be
considered. What it does NOT change: it says nothing about how eBay would rule, it lifts no
guardrail (per-action confirm, velocity cap, margin floors, honesty bar, `_templates/`), and it
does not make delivery less important, since both lifetime negatives are fulfilment failures and
eBay holds the seller responsible for delivery "within the time frame stated in your listing"
whoever ships. Do not re-ask the question; do re-read eBay's page if a policy notice ever arrives.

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
real repeatable price. **A supplier that passes still needs a first real order watched by hand (the owner chose, 2026-09-23, to test on a buyer rather than place a trial order) before any listing**, because the delivery promise is the thing both negatives were
about.

**RESULT, 2026-09-23: the key works and the screen ran (`cj_screen.py`, 52 lanes). CJ's US stock
does not solve it either.** One lead (a mesh fruit water lounger, $7.90 with US shipping included,
3-7 days, 28.6% at the water-hammock lane's $18.92 median, about $0.38 net at the $11.98 leader), held for
spring with the fabric pool lounger. Three API traps (word-OR search, product-level US filter,
freight quoted on non-US stock) and the full table: `docs/lanes.md`, "CJDROPSHIPPING US
WAREHOUSES". What stays open: whether CJ counts as eBay's "wholesale supplier" is still an owner
call, and still unread.

## 4. Spocket and Doba, looked at 2026-09-23: NEITHER CAN BE SCREENED FROM HERE YET
Owner asked for both to be screened "the same way" as CJ. Neither can be yet, for different reasons.
**What they are.** Both are dropshipping catalogues that sit between a store and many suppliers,
with a stronger US focus than AliExpress. You list their products in your store; when a buyer
orders, you pay the platform and the supplier ships to the buyer.
- **Spocket** (spocket.co): vetted suppliers, mostly US and EU. Plans $39.99, $59.99, $99.99 and
  $299.99 a month, 7-day free trial (pricing page, read 2026-09-23). eBay is listed on every plan
  there, but a third-party guide says eBay needs Empire ($99.99) or Unicorn; **unresolved, read it
  in the account before paying.** **No documented public API:** the pricing page never mentions
  one, the help center has no API article, and the only "API" profile found is API Evangelist's
  own stub, which says "This is not our API". Its catalogue sits behind a login (`app.spocket.co`
  returns a 6.5 KB script shell).
- **Doba** (doba.com): its terms describe suppliers as "authorized distributor[s]" of "wholesale
  and bulk products" and advertise "450K+ ... U.S.-Stocked Products". It has a real Retailer API
  (open.doba.com: catalogue search with price and quantity filters, inventory, product detail),
  but **API access needs the Standard plan, $142.67/month ($121.27 billed annually), and then a
  developer application with company information for review.** Limited ($28.67) and Basic
  ($57.00) have no API. Every doba.com page answers 403 from this container.
**BOTH NEED THE OWNER FIRST**, because creating either account accepts that company's terms, which
CLAUDE.md keeps owner-only. Cheapest way in, if the owner wants it: the **Spocket 7-day trial**
($0 if cancelled). A Spocket read would then be done in a signed-in browser (the desktop, or the
owner's phone with a checklist), not from this container, unless Spocket support grants API
credentials on request. Doba costs $142.67 before a single API read, so it only makes sense if
Spocket fails and the owner still wants a second US catalogue. Whichever is read, it goes through
the same bar as CJ: the product the lane actually sells, cost under `lane_screen.price_gate` with
freight, US stock of at least 20 on the variant sold, and a first real order watched by hand (the owner chose, 2026-09-23, to test on a buyer rather than place a trial order).
Wholesale2B was named in search results and NOT evaluated.
**2026-09-24: Wholesale2B and TopDawg looked at (pricing pages only, catalogues need a login).** Both have a FREE
account that shows wholesale prices; detail and plan prices in `docs/lanes.md`, "SUPPLY FIRST, TWO MORE PASSES".
They are the cheapest next read: $0 to look, owner opens the account.
**TopDawg, signed in on the FREE plan by the owner, 2026-09-24 (phone screenshots):** the free plan shows the wholesale
price table only; **"Product Details is available on Business plan and above"**, so shipping cost and stock depth are
NOT visible for free. Business is $34.99/mo billed annually ($419.88 up front, per integration), Scale $69.99, Premier
$139.99 (API only on Premier); monthly billing costs about 30% more. First product read, doorway pull-up bar: chrome
telescopic bar **$23.45 free / $22.51 Business** (MSRP $44.01), heavy-duty bar **$34.56 / $33.18** (MSRP $61.35),
**both Out of Stock**, ships from the US. Against the eBay lane (usual $26.39, leader $18.49, a different
multi-function frame bar) both lose before shipping is even added. Pattern to watch: TopDawg wholesale sits near
half of MSRP, which can still be ABOVE what eBay buyers pay.

## 5. OWNER DECISION, 2026-09-25: NO OWN US STOCK FOR NOW
Asked how US-stock wholesalers work and whether the store could hold its own US stock for free
(it cannot: stock is paid before it sells, plus freight, US import duty, a US fulfilment warehouse
or a person there, and US postage on every order), the owner answered: "Right now this feels too
risky. I'll consider it once I'm able to reinvest into the business." So buying stock or opening
a fulfilment-warehouse account is OFF the table until the owner raises it. Do not re-propose it
on the back of a failed screen. When the owner does raise it, the first step offered on
2026-09-25 still stands and costs nothing: cost 2 or 3 proven-demand products on paper (bulk
price, current duty, a warehouse quote, US postage) against the $1.00 floor before any money moves.

## 6. CAN THIS ACCOUNT LIST US-WAREHOUSE STOCK? NOT WITHOUT eBAY'S APPROVAL (read 2026-09-26)
Asked by the owner as the first check on the "buy in bulk, store in the US" idea (fuse kit, rust
remover paste). Read-only: eBay's own export pages and search results, no API write, no test listing.
- **The rule.** eBay's Overseas Warehouse Block Policy (export.ebay.com, "Overseas Warehouse Block
  Policy: Authorization Requirements for Forward-Deployed Inventory"): from 2025-04-01, shipping from
  a warehouse in a country other than the registered address needs authorization; **"effective July
  15, 2025", sellers registered in India, Israel, Ukraine, Turkey and Singapore are included.** "New
  sellers, who do not have any forward-deployment selling history, need to apply for eBay approval."
  This account has no such history, so a US warehouse means applying first. It is the same wall as
  the 2026-09-16 China refusal (25019, `docs/delivery.md`).
- **The bar an approved US warehouse must then meet** (export.ebay.com, "Warehouse Service Standard
  for forward-deployed inventory"): 100% of live forward-deployed US listings promise delivery in 8
  business days or less; 100% ship with a carrier scan inside the handling time; at least 90%
  delivered on time; open item-not-received cases at 2.0% or less. Missing it "may result in ...
  eBay ending or removing your listings."
- **Not established.** How to apply: the fetched eBay pages give no address or form. A search summary
  named `whappeals@ebay.com`; it was NOT seen on a fetched eBay page, so confirm it in Seller Hub or
  with eBay support before using it. What eBay asks for, how long it takes and how often it approves:
  unread. A value cap of $500 per item was reported by a third party for affected sellers from
  2025-08-27; irrelevant at this store's prices.
- **What it changes.** The section 5 hold stands (owner, 2026-09-25 and again 2026-09-26: bulk price
  and US storage wait until profits can be reinvested). When the owner raises it, **step zero is now
  eBay's approval**, before any bulk price or warehouse quote: applying is account policy, so it is
  the owner's, and money spent on US stock before approval could not be listed. Calendar:
  `us-stock-reinvest-hold`.


- **ANSWERED 2026-11-08 by eBay's support chat (its AI assistant, after 'Message support'; the owner's screenshot):** "To apply for approval to list items located in the US under the overseas warehouse block policy, you need to submit documentation to eBay demonstrating you meet the requirements. You can request approval and send your documentation through this link: send us documentation. Be sure to include your eBay username and specify the type of product you wish to sell in the comments section. Items stored in overseas warehouses require pre-approval, and you must comply with any regulatory requirements, including shipment domestically from the approved warehouse." So the route is an upload form, not an email. The link's address, what documents it wants and how long a review takes are not read yet (calendar `ebay-warehouse-approval-ask`). An AI assistant's answer, not a policy page: confirm on the form itself.
  **The form, read 2026-11-08 (owner's screenshot, ocswf.ebay.com, 'Send us documentation', Customer Service > Document Upload):** a GENERAL upload page, nothing on it about warehouses: "please send proof of identity, address, or ownership of the items you listed on eBay"; a document type dropdown (read the same day: Contract, Financial information, General information, Legal information, Proof of identity; a warehouse agreement would go as Contract, a stock invoice as Financial information); up to 10 files at a time, 5MB each, .gif .jpg .jpeg .pdf .png; a comments box of 1,000 characters; Send. So the application is documents plus a comment. What would show the requirement is met is inferred, not stated by eBay: the US warehouse (a 3PL agreement with its address) and that the stock is the store's (a purchase invoice). The store has neither, so nothing is sent until the owner decides on a US stock test and picks a warehouse.
- **REPLACED 2026-11-12 by the draft in `docs/necklace-page-gap-2026-11-12.md` section 4 (984 characters), which adds one line: whether a US company that makes and ships each order, with no stock stored, needs the same approval. Send that one, not the words below.**
- **THE QUESTION TO eBAY, DRAFTED 2026-11-10 (owner "Yes, draft it"; card A of `docs/trust-delivery-plan-2026-11.md`). NOT SENT: the owner sends it.** It asks only what the approval takes, so the answer is in hand before any warehouse or stock is chosen. It commits to nothing. 956 characters, inside the form's 1,000. Where: Seller Hub, Help, "Message support" (the chat that answered on 2026-11-08), asking for a member of the team, not the assistant; the upload form is for the application itself, later. Never the address `whappeals@ebay.com`: it was not seen on an eBay page. The words:
  > Hello. My username is wavebreak8 and my account is registered in Israel. I would like to store some of my stock with a fulfillment warehouse in the United States and list those items as located in the US, shipped to US buyers from that warehouse. I understand this needs approval under the overseas warehouse policy, and I want to apply correctly before I buy any stock. The products would be women's wristwatches and fashion accessories.
  >
  > Could a member of your team please confirm:
  > 1. Exactly which documents you need from me.
  > 2. Whether I can apply with a signed agreement from the warehouse before any stock is there, or whether you need a purchase invoice or proof that the stock has arrived.
  > 3. Which document type to choose on the "Send us documentation" page for each one.
  > 4. How long a review usually takes, and how I will be told the result.
  > 5. Whether approval covers my whole account, one warehouse address, or one product category.
  >
  > Thank you.

  When the answer comes: file it here word for word with its date and who answered (a person or the assistant), and say which of the five it left open (calendar `ebay-warehouse-approval-answer`).

## 7. PAPER COSTING, 2026-11-08 (owner "yes 1, 2 and 3", fix 3). ONLY THE WATCH WORKS.
Full working, every input with its source: `product data/diagnosis/2026-11-08/us_stock_costing.md`. Read only, no
money, no contact. Route: buy the same AliExpress item shipped to a US 3PL ($1.99 an order at 20 or 50 units, about
7.5% sales tax; duty assumed inside the price, not verified at this size). Factory bulk plus express plus duty cost
more at 20 to 50 units. Nets at the 12% ad; "cash" is a 20-unit test.
- **Fuse kit 300** (ended 2026-10-25): landed $8.73; net -$6.39 to -$8.97 at $15.99. Never breaks even; needs $26.03 to
  $27.88 to break even. The lane fell meanwhile: top seller $25.98 to $12.99 since 2026-09-25.
- **Vintage oval watch** (live, $39.49): landed $7.08; net $8.38 to $13.02 at $39.49, $6.28 to $10.80 at the US twin's
  $36.39; cash $171.51 with Wasabi (pallet minimum $30 a month assumed) or $136.51 in stock with Amazon MCF; break
  even 3 to 5 sales a month with Wasabi, about 1 with MCF. Today's China route nets $16.33 worst case at $39.49 (at a
  15% fee), so US stock earns less per sale and pays only if US delivery makes it sell. It has sold 0 in 30 days on
  93 views (6,697 showings, mostly its pay-per-click ad).
- **Rope chain 3 mm 16 in** (live, $10.49): landed $2.75; net -$3.17 to -$6.98. Never breaks even; needs $15.75 to
  $19.73. Its twin's "80 a month" spans 56 options; ours (3 mm, 16 in, gold) sold 207 in 2,113 days, about 2.98 a month.
**What decides it:** US postage. USPS Notice 123 (from 2026-10-04) Ground Advantage Commercial is $7.33 to $8.95 at
every weight under 1 lb, an upper bound (platform rates below it exist, unread). Amazon MCF is $7.79 to $9.20 all in.
Duty from 2026-07-24 includes a new Section 301 12.5% on products of China (CSMS #69326983) on top of the old lists:
fuses 40.2%, chain 31%, the watch $2.34 each. **Rule of thumb from this:** US stock does not work under about $26 a
sale. **Not established:** a real bulk price, a 3PL's actual postage, Wasabi's location, quotes from eFulfillment
Service and ShipMonk, returns cost, whether the owner's Amazon account is usable for MCF, and eBay's approval route.

## 2026-11-13: a US supplier for the old man masks (owner: "Find a us supplier"): none found from a cloud session
- **Our supplier** (AliExpress 3256813129266143): 121 faces, 0 ship from the United States (API, same day).
- **AliExpress as a whole:** six searches (old man balaclava, old man face ski mask, funny old man balaclava 3D,
  grandpa face balaclava, realistic old man face mask balaclava, old man ski mask US) gave 68 listings of this kind
  of mask. No variant on any carries a Ships From choice. The freight query answered for 65: all 65 ship from CN;
  3 gave no freight answer.
- **US wholesale and dropship catalogues:** CJ Dropshipping's search sends a plain reader to a verification page;
  Alibaba returned an empty page; DHgate refused; Doba's search showed unrelated goods. Two web searches named no
  US wholesaler of this mask (Faire and Walmart lots are plain balaclavas). Not read, so not ruled out.
- **Who holds it in the US:** eBay's search with the item located in the US gave 229 old man mask listings
  (of about 770 to 816 results a search). Many sellers with no tie to each other use the same title and the same
  first three postcode digits, 606 (Chicago): eve2026_5 27 listings from $10.97, jayrocke 23 from $10.42, aquoof 8,
  verrijdc10 6, blisslink 5, katherine_2025 5, ccbeauty 5. That pattern fits one shared US source that many
  sellers resell from; which source it is was not established. Their delivery dates and sold counts were not read
  (the listings are option groups and the item call refused them).
- **Not a route:** buying each order from a US retailer (an eBay, Amazon or TikTok Shop seller) and having it sent
  to our buyer. eBay forbids it for eBay sales (section 2), Amazon's terms forbid it, and the parcel would arrive
  with the other seller's name and price in it.
- **Open, for the owner's computer or the owner:** ask our supplier whether they or their factory hold US stock;
  search CJ Dropshipping signed in, filtered to its US warehouses; ask one of the 606 sellers nothing (a rival
  will not name a source), but look at a parcel's return address if one is ever bought.
- **Second pass the same day (owner: "I want you to find a us supplier"), still none:**
  - Doba (a US dropship platform) lists the same mask as "Windproof Realistic Winter Ski Face Mask for Outdoor"
    (item D01017HCYZW, supplier adawe-store, options Grandma, Missing teeth, Whitebeard, polyester). Its page says
    "Ships from China, Est. delivery time 8-17 days". Price hidden without an account. A CJ Dropshipping listing
    with a like title showed in a search result only; its page was not readable.
  - The US-located eBay listings, read through eBay's item group call from a New York buyer's view on 2026-11-13:
    the Chicago ones (jayrocke $10.42, eve2026_5 $10.97, aquoof $10.42) show free Standard Shipping arriving
    2026-11-17 to 2026-11-23, 4 to 10 days; hig259882 (Delaware, 36 options, 52 sold) the same dates; zestprouk
    (Texas, $8.28, 14 sold) shows 2026-11-28 to 2026-12-08, which is not US stock whatever its location says. So
    "located in the US" on eBay does not prove US stock. No US lot or wholesale listing of this mask on eBay: the
    16 hits were 3 packs from the same resellers.
  - Web searches for a US wholesaler or importer named only plain balaclava wholesalers. Print on demand in the US
    (PrintKK's "Made in USA" balaclava, IK Apparel) would be a different product with our own artwork, not this mask.
  - **Reading:** every source that could be read ships this mask from China. A US supplier of it may not exist as a
    wholesale offer; the US route that is known to exist is our own stock in a US warehouse
    (`docs/trust-delivery-plan-2026-11.md`: 60 masks, $197.83, the 3 pack works on paper).
- **Third pass the same day (owner: "All I asked for was you to find a US supplier"), still none:**
  - AliExpress under 14 other names (realistic face balaclava, funny face ski mask, missing teeth balaclava,
    white beard ski mask, grandma face balaclava and others, two pages each): 69 more listings, all 69 ship from
    CN. With the first pass that is 137 listings and 134 freight answers, every one from China.
  - eBay, 582 old man mask listings marked as located in the US, read from a New York buyer's view: 4 show
    arrival within 6 days (trend-world, Colorado, $14.99, 1 available; wholesomebuys24, Pennsylvania, $10.34,
    1 to 2 available an option, USPS; trendyteoveone, California, $13.79, 1 available an option, UPS Ground).
    Holders of one or two masks are resellers, not suppliers.
  - Alibaba (search result summary only, page not read): Guangzhou Fanpeng Commercial And Trading sells the old
    man 3D printed balaclava at $2.20 to $2.50, minimum 1 or 2 pieces, 1,399 sold; no US location shown.
  - CJ Dropshipping: no listing of this mask came up in a web search of its site; its own search needs a
    signed-in account.
- **Fourth pass the same day, on the owner's computer (the owner's Chrome, signed in to CJ), still no US supplier:**
  - **CJ Dropshipping, US warehouses:** "old man balaclava", "old man ski mask" and "realistic ski face mask" with
    Ship From set to United States gave 25, 46 and 58 results. Every title was read: none is this mask (clothes,
    shoes, skincare masks, a fishing hoodie).
  - **CJ Dropshipping does list the same mask, from China only:** "Realistic Winter Ski Face Mask Windproof Thermal
    Balaclava For Outdoor Sports And Parties"
    (cjdropshipping.com/product/realistic-winter-ski-face-mask-windproof-thermal-balaclava-for-outdoor-sports-and-parties-p-2609290358281623700.html).
    Polyester, one wide eye opening in the pictures, about 35 options (Whitebeard, Grandma, Missing teeth, Men
    Smoking, Men Two front teeth and others). Shipping From offers China and nothing else; its Inventory Details
    name one warehouse, "China (In Large Stock)". Prices: most faces $1.83; Whitebeard, Grandma and Missing teeth
    $2.85; Combo pack 3pcs $7.81; Missing teeth 3PCS $8.55 and 6PCS $17.10; no 5 pack. Stock read: Whitebeard
    7,870 (CJ 18, factory 7,852), Grandma 6,999 (CJ 1,106), Men Smoking 14,997 (CJ 6,412), Missing teeth 7,391
    (CJ 0). To a US address by "LuWei Ordinary US", Whitebeard: 1 mask $2.85 plus $5.43 postage, $8.28; 3 masks
    $8.55 plus $7.00, $15.55; 5 masks $14.25 plus $8.28, $22.53. CJ's own estimate: processing 1 to 3 days for
    52.2% of orders, delivery 5 to 11 days for 62% of orders. Not read: postage for the 3 pack options, what the
    other 38% of orders take, and how this compares with our AliExpress supplier's quote (`suppliers.py`).
  - **CJ's delivery lines for this mask to the US, read later the same day (owner: "What about the CJ
    dropshipping supplier?"). CJ is a usable supplier now: not US stock, but its faster lines quote about a
    week.** One mask (Men Smoking, $1.83, 60g), CJ's own shares of past orders: YunExpress Ordinary $5.93, 62%
    in 4 to 7 days, 30% in 8 to 9, 8% in 10 or more; CJPacket Fast Ordinary $6.51, 50% in 4 to 6, 39% in 7 to 8,
    11% in 9 or more; CJPacket Ordinary $5.54, 62% in 4 to 9, 31% in 10 to 12, 7% in 13 or more; LuWei Ordinary
    US $5.43, 62% in 5 to 11, 27% in 12 to 13, 11% in 14 or more; DHL Official $30.92, 3 to 7 days. 30 lines in
    all. Three masks at $1.83 by LuWei: $12.49 (180g, $7.00 postage); the faster lines were not read for three.
    Against today's 3 pack (`product data/products/funny-face-balaclava-3pack.json`): cost before tax $13.71,
    supplier's longest delivery 15 days, backup 10 to 16 days. Not established: whether these shares hold for
    our orders (they are CJ's figures, no order placed), processing time beyond "1 to 3 days for 52.2%", which
    CJ faces match our three, and sales tax or fees at checkout.
  - **Cheapest supplier with a fastest delivery of 7 days that carries our three faces (owner's ask, same day;
    fresh AliExpress quotes of 2026-11-13, one of each face, before sales tax):**
    Nice Attire Store, the current one (3256813129266143): $9.09 plus $4.63 postage, $13.72, 6 to 13 days.
    EIEI Store (3256813142511746, 305 sold, 4.7 stars): moustache $2.79, grin $2.75, the third $3.05, plus
    $4.43, $13.02, 6 to 13 days, the same YunExpress line; its moustache and grin are our pictures, its third
    option (number 7) has a badge over the mouth so the cigarette was not confirmed. One Cart Market Store
    (3256813186222034, Choice, 1,000+ sold, 4.7 stars, exactly our three faces as A, B, C): $8.59 by the feed
    ($7.73 on the page, a sale to 2026-11-19) plus $1.99, $10.58 (or $9.72), but 9 to 15 days that day (an
    earlier saved read said 7 to 12; its page said "Nov 23 - 29, 81.0% within 13 days"); moustache stock 46.
    CJ (above): $7.53 plus $7.00 on its default line, $14.53; its 4 to 7 day line was not priced for three.
    So on that day only the current supplier and EIEI quote 7 days or fewer as their fastest, 70 cents apart;
    the cheapest, One Cart, does not. Seen in the saved data but not matched by picture: AUTOFUN Top1, FAFAPICKS,
    Universe Goods, GETUWANT (Choice, $4.15 to $4.85 a mask, dearer than the current one) and YO Bloom Store
    (108 options). Elle Store and Pink Skies Store have other faces. Re-read due 2026-11-20 (calendar).
  - **Alibaba** (not signed in, shown in shekels, so the delivery country was not the US): the search "old man
    face balaclava" shows this mask from about 20 suppliers, all in China but one in Hong Kong. The filter panel
    offers supplier countries China, Pakistan and Hong Kong only, and has no Ships From choice. Guangzhou Fanpeng's
    old man listing (alibaba.com/product-detail/Funny-Old-Man-Ski-Mask-Realistic_1601964652516.html): 100%
    polyester, 24 options, minimum 2, 2,818 sold, ILS 6.26 to 7.11 after 13% off (ILS 7.21 to 8.19 before, the
    $2.20 to $2.50 of the third pass), origin Guangdong, and no word of US stock anywhere on the page.
  - **The one lead: Fanpeng holds US stock of 12 printed face masks, three of them bearded men.** Its store
    search for "USA" gives one listing, "Ready to Ship From USA 3D Animal Print Balaclava Full Face Mask"
    (alibaba.com/product-detail/Ready-to-Ship-From-USA-3D_1601724685600.html); searches for "warehouse", "US"
    and "ready to ship" gave no second one. Its 12 options, each picture looked at (corrected the same day: the
    first note here said "animals and skulls" from the title picture, which was wrong): NK258 an old man with a
    white beard, NK261 a bearded man with a red bow tie, NK2020 a grey bearded man, NK263 a clown, NK2029 a
    woman sticking her tongue out, NK2008 a young woman, NK2027 a tattooed man sticking his tongue out, NK10 a
    white mask with a moustache, NK257 a black grinning face, NK256, NK03 and NK04 skulls. All are drawn faces
    printed on a black hood, not the skin coloured realistic faces of the old man listing, and none was compared
    with the 121 faces of our supplier. Same build (printed, one wide eye opening, spandex and polyester).
    ILS 24.86 each for 1 to 9, ILS 24.20 for 10 to 49, ILS 22.89 for 50 or more, about three times the old man
    listing's price. Its picture says "ready to ship from overseas warehouse, fast delivery 3-7 days, 1 piece
    available"; postage reads "to be negotiated". So Fanpeng has a US warehouse; whether it will put the
    realistic old man faces in it was not asked (a message to a supplier needs the owner's yes and an Alibaba
    account). **Owner's verdict on the 12 pictures, 2026-11-13: "oh... these are terrible".** Do not propose
    these 12 designs for a listing; the only use left for this lead is the question about the realistic faces.
  - **Alibaba sellers registered in the US** that came up for "ship from USA" searches (A PLUS TECHNOLOGIES,
    Regal three LLC, Jersiz LLC, IADAM INTERNATIONAL, Ubit Sports Goods, SWIFTSTOCK) sell plain or knitted
    balaclavas, no old man face. Party Fun Global Inc sells a celebrity face balaclava, minimum 200, origin
    Zhejiang: a different product.
  - **AliExpress signed in, "Shipping from: United States" switched on (owner: "Yes, run it", after the owner
    set the site to the US, delivery to a US town, prices in dollars): no old man mask in US stock.**
    "old man balaclava": page 1 holds 17 listings, all plain or fleece balaclavas, two cat hoods and a skull
    print. Page 2 shows three old man listings (3256813211474296 at $2.32, 3256813230677691 at $3.49,
    3256813239121247 at $3.19 for one, with 2 and 3 packs), but each was opened: none has a Ships From choice and
    each shows delivery Nov 22 to 28, 9 to 15 days. They are China stock that the site adds under the filtered
    results. "old man ski mask": 47 listings, plain balaclavas, costume masks, and 17 printed "funny face" or
    "celebrity face" head covers, most titled mesh; no old man title. One of those was opened (3256812257239676, a 2 pack at
    $7.52): it does ship from the United States ("Local+", fastest delivery in 6 days, 66.2% within 6 days), but
    it is a different product: see-through mesh over the whole face with no eye opening, printed with the faces
    of real famous people. So a true US stock listing is marked on its page, and the old man listings are not.
    Not read: page 2 of the second search, and the other 16 mesh listings one by one.
  - **Spocket, Zendrop, TopDawg, Syncee: nothing read.** Spocket and Zendrop open a login page, TopDawg sends a
    search to its home page (catalogue behind sign-up), Syncee's search returned its own 404 page.
  - **Where the masks in the US are (owner, on hearing "none": "no freaking way"; a fair doubt, since four eBay
    sellers deliver within 6 days).** A Chinese trade report (baijing.cn/article/57231, not checked on TikTok
    itself) says a "funny old man" balaclava from the TikTok Shop US shop "Pour Cranny", listed on October 13,
    had sold 18,100 pieces for $206,000 by October 28, 6,316 in one week, eighth in sports and outdoors; three
    faces, eye opening for goggles. So the US volume of this mask is on TikTok Shop, in retail sellers' hands.
    Where that shop sends from was not read. It is a seller, not a supplier: buying from it for each order is
    the route section 2 rules out; whether it sells in bulk was not asked.
  - **Search by picture** (Bing, our supplier's first picture, 50 links): latex costume masks and look-alikes, no
    US wholesaler of this mask. One US brand's look-alike: Faux Real "Old Man Photo Realistic Fabric Mask" on
    Walmart, $13.42, out of stock, a fabric mask over the whole face, a different product. AliExpress search by
    picture not run. Two more web searches named plain balaclava wholesalers only (Faire, a Walmart 48 pack).
  - **Not read:** Saleyee (a Chinese distribution platform with US warehouses) opens a login page. Amazon and
    TikTok Shop refuse an automated reader; the owner can look at them in person.
  - **How it was read:** CJ's "verify you are human" check refuses the built-in browser ("Bot behavior
    detected") and passes by itself in the owner's Chrome through the Claude extension.
  - **Reading:** no US wholesale or dropship source of the old man mask was found in any catalogue that could be
    searched. What is new: CJ is a second source of the same mask (from China, quoted 5 to 11 days), and Fanpeng
    is the one supplier seen to keep this kind of mask in a US warehouse.

## 2026-11-24: research q-0011, a fresh read of who holds the mask in the US (research/findings/2026-11-24-q-0011.md)
Still no wholesale or dropship source with US stock. eBay, 558 listings located in the US, 274 sellers, delivery to
New York: 17 listings (11 sellers) promise arrival by Nov 29, 157 by Dec 2; the 196 Chicago (606) listings promise
Dec 1 to 3. Three resellers show Nov 25 to 28 with free shipping (ros-store NY, samihf0 FL, academi0 PA); they are
sellers, not suppliers, and their real stock was not tested.

## 2026-11-28: One Cart first order tracking (research/findings/2026-11-28-q-0022.md)
Selection Standard parcel from One Cart Market Store reached a US local facility 8.6 days after payment; last leg Maersk Logistics USA. Door day not yet known.

## 2026-11-29: research q-0045, the three fast resellers (research/findings/2026-11-29-q-0045.md)
ros-store, samihf0 and academi0 are praised for 1 to 4 day arrivals on other goods; no feedback comment mentions the mask, so their stock of it is still unproven. Two accounts are under 2 years old.

- 2026-11-30 (research/findings/2026-11-30-q-0136.md): custom photo balaclava makers read: PrintKK (US, one sided print only, sold out, no price), Qikink (India, no minimum, rupee prices, US delivery not shown), Printful (neck gaiter only). None priced for 1 and 10 pieces to a US address yet.

- 2026-11-30 (research/findings/2026-11-30-q-0138.md): Yoycol (print on demand, ships from China): all over print balaclava $3.29 for 1 to 9, $3.13 for 10 to 49; to the US $5.72 first piece plus $1.09 each (7 to 15 business days) or $7.00 plus $1.03 (8 to 10 business days); production 2 to 4 business days; no minimum. PeaPrint ($2.55) and 99diy are claimed only, their pages did not open.
