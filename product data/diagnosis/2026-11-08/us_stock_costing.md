# US stock on paper: 3 products (fuse kit, oval watch, rope chain)

Read-only costing, approved by the owner 2026-11-08 ("yes 3"). Date checked against api.ebay.com: Sun, 08 Nov 2026 12:41:40 GMT.
Nothing was bought, listed, signed up for or requested. No eBay Browse reads were used (Trading GetItem only).
AliExpress reads went through the repo's `aliexpress_api.py` functions with the raw replies saved to this scratchpad, not to the repo.

## 1. The answer in plain words

| Product | Landed per unit at the US warehouse (20 units) | Net per sale, our price | Net per sale, twin's price | Cash for a 20-unit test | Break-even sales a month | Verdict |
|---|---|---|---|---|---|---|
| Fuse kit 300 | $8.73 | $15.99: -$6.39 to -$8.97 | $12.99: -$8.59 to -$11.06 | $204.62 (Wasabi) / $169.62 stock only (Amazon MCF) | never (loses on every sale) | Does not work. Needs $26.03 to $27.88 just to break even, $36.10 to $37.96 for the $7.00 floor |
| Oval watch | $7.08 | $39.49: $8.38 to $13.02 | $36.39: $6.28 to $10.80 | $171.51 (Wasabi) / $136.51 stock only (MCF) | 2.83 to 4.29 (Wasabi, $30 storage); 0.08 to 0.11 (MCF) | Works. At the twin's $36.39 it clears the $7.00 floor for the worst-tax buyer only with MCF ($9.41) or a 3PL whose postage is $8.23 or less |
| Rope chain 3 mm 16 in | $2.75 | $10.49: -$3.17 to -$6.98 | $10.99: -$2.81 to -$6.64 | $85.08 (Wasabi) / $50.08 stock only (MCF) | never | Does not work. Needs $15.75 to $19.73 to break even, $26.07 to $30.04 for the $7.00 floor |

Net ranges run from the best case (no buyer sales tax, cheapest fulfilment read) to the worst (13.5% buyer tax, dearest
fulfilment read), all at the 12% ad. Every figure is per sale and is worked out below.

The one thing that decides all three: **US postage**. Since 2026-07-12 the published USPS Ground Advantage commercial
price is the same for anything under 1 lb, $7.33 (zone 1) to $8.95 (zone 9). Amazon's all-in pick, pack and ship fee is
$7.79 to $9.20 per order. On a $10 to $16 product that is most of the price. Only the $36 to $39 watch can carry it.

For the watch, US stock is a trade, not a free fix: the current China route nets $16.33 per sale for the worst-tax buyer
at $39.49 (15% fee, recorded cost $8.88), against $9.09 (Wasabi zone 5) to $11.51 (MCF) from US stock. So US stock pays
only if it brings roughly 1.4 to 1.8 times as many sales (16.33 / 11.51 = 1.42; 16.33 / 9.09 = 1.80), plus the cash
tied up. How much a US location would lift sales is not measured anywhere.

## 2. Method

Two ways to get 20 to 50 units into a US warehouse were costed:

- **Route A, AliExpress straight to the warehouse.** Order N units of the exact item the listing already uses, shipped to
  the 3PL's address. Cost = AliExpress price x N + the API's freight quote, plus the sales tax AliExpress adds by ship-to
  state, plus the 3PL's receiving fee. Duty is assumed to be inside the AliExpress price (see 3.1). Cheapest for all three.
- **Route B, factory bulk + express air + US duty.** Made-in-China list prices, express courier freight, the full US
  tariff stack, a carrier clearance fee and the CBP fee. Dearer than Route A for all three at 20 to 50 units (section 5).

eBay side of each sale, as the store's own `list.net_at_tax()` does it: fees on the tax-inclusive basis
(price x (1 + buyer tax)), the 12% ad on the same basis, $0.40 per order above a $10.00 basis ($0.30 at or under).
Difference from dropshipping: the stock is bought once, so a buyer's tax does NOT raise our goods cost, it only raises
eBay's fee basis.

Net per sale = price - eBay fees - ad - per-order fee - landed cost per unit - fulfilment per order.
Landed cost per unit uses the 20-unit order (50 units is $0.15 to $0.22 cheaper per unit, shown in each table).

## 3. Shared inputs, each with source and date

### 3.1 US import duty and tariffs, as of 2026-11-08

| Layer | Status today | Source (read 2026-11-08) |
|---|---|---|
| IEEPA tariffs (reciprocal and fentanyl) | Ended. Supreme Court, Learning Resources v. Trump, 2026-02-20; CBP stopped collecting at 12:00 a.m. ET 2026-02-24 | airliftusa.com China tracker (updated 2026-09-25); search summary of CSMS guidance and law-firm notes |
| Section 122 surcharge, 10% (9903.03.01) | Expired. HTS compiler's note: "9903.03.01 to 9903.03.11 expired at the close of July 23, 2026. See 91 Fed. Reg. 9339." | HTS 2026 Revision 22, Chapter 99 PDF (in force from 2026-10-30) |
| Section 301 "forced labor" action, 12.5% (9903.05.31) | In force since 12:01 a.m. 2026-07-24 for products of China. Stacks: U.S. note 52(a) says these goods "shall also be subject to any additional duty provided for in this subchapter". None of our three headings is in the 52(b) to 52(k) exemptions | CBP CSMS #69326983 (dated 2026-07-23); HTS Rev 22 Chapter 99 note 52 |
| Section 301 China List 1, 25% (9903.88.01) | Applies to 8536.10.00 (fuses): listed in U.S. note 20(b) | HTS Rev 22 Chapter 99, line read in note 20(b) |
| Section 301 China List 4A, 7.5% (9903.88.15) | Applies to 7117.19.20, 7117.19.90 and 9102.11.10 to 9102.11.45: listed in U.S. note 20(s)(i) | HTS Rev 22 Chapter 99, note 20(s) |
| Section 301 exclusions (178) | Expire 11:59 p.m. 2026-11-09. No exclusion found for these three headings (Chapter 99 searched for "fuse": only an LED-display fuse and aircraft parts) | airliftusa.com; HTS Rev 22 text search |
| De minimis | Gone for China since 2025-05-02 (EO 14256) and for all countries since 2025-08-29 (EO 14324); from 2026-06-24 shipments of $800 or less not by mail need an entry. A 20 to 50 unit order would need an entry anyway | airliftusa.com China tracker |

HTS headings assumed (USITC HTS API, read 2026-11-08):

| Product | HTS assumed | General (MFN) | + 301 list | + 301 12.5% | Total |
|---|---|---|---|---|---|
| Fuse kit (set for retail sale; fuses give it its character, GRI 3(b): assumption) | 8536.10.00.40 "Fuses, other" | 2.7% | 25% (List 1) | 12.5% | **40.2% of value** |
| Rope chain necklace with lobster clasp, plated iron | 7117.19.90.00 (imitation jewelry of base metal, other); 7117.19.20.00 if read as chain in continuous lengths, also 11% | 11% | 7.5% (List 4A) | 12.5% | **31% of value** |
| Quartz wristwatch, alloy case, alloy bracelet, assumed 0 or 1 jewel, case assumed not precious-metal plated | 9102.11.25 | 40 cents each + 8.5% on the case + 14% on the strap, band or bracelet + 5.3% on the battery | 7.5% (List 4A) on full value | 12.5% on full value | at $6.25 value with an assumed 45% case / 50% band / 5% battery split: **$2.34** a watch (worst split $2.53) |

**Route A assumption, marked:** AliExpress "Choice" parcels to the US (CAINIAO_FULFILLMENT_STD, "AliExpress Selection
Standard") are assumed to be delivered duty paid, with duty inside the price, because the store's own carts show only a
sales tax line ("Additional charges" 7.06% and 7.13%, `docs/lanes.md`, 2026-09-24) and the 4 real orders in
`product data/order_actuals.jsonl` show no duty. Not verified for a 20 to 50 unit order to a business address. If duty
were billed instead: fuse $3.13 a unit (40.2% of $7.79), watch $2.34, chain $0.69 (31% of $2.23), plus a carrier fee.

### 3.2 Customs entry fees (Route B only)

- Informal entry (value up to $2,500, which covers every order here): CBP merchandise processing fee **$2.77** per
  automated informal entry from 2026-10-01 (FY2027; was $2.69). Formal-entry MPF 0.3464%, min $34.58, max $670.86.
  Sources: Livingston, DSV, Juno Logistics notices of the FY2027 user fees (Federal Register 2026-07-31), read 2026-11-08.
- DHL Express "Duty Tax Processing": **$17.50 minimum or 2% per shipment**, effective 2026-01-01, US account holders and
  non-account holders alike. Source: mydhl.express.dhl/us FAQ, read 2026-11-08.
- No customs bond is needed for an informal entry (assumption from the $2,500 informal limit; not read on a CBP page).
- Who would be importer of record for an Israel-registered seller on a Route B entry: **not established**.

### 3.3 Freight China to a US warehouse

- Route A: AliExpress freight API (`aliexpress.ds.freight.query`, read 2026-11-08) quoted the same option for quantity 1,
  20 and 50 on all three items: CAINIAO_FULFILLMENT_STD from CN, **$1.99**, free-shipping threshold $10.00. Fuse 6 to 11
  days (Nov 14 to 19), watch 6 to 11 days (Nov 14 to 19), chain 8 to 13 days (Nov 16 to 21). The API did not mark the
  order free above $10, so $1.99 per order is used as the upper bound; the signed-in cart is authority.
- Route B, express courier China to US (secondary forwarder pages, no carrier rate card was readable):
  DTFU Logistics (dated 2026-03-20): DHL Express 5 kg **$95 to $135**; FedEx International Priority 10 kg **$200 to $290**;
  UPS Worldwide Saver 20 kg **$360 to $520**, that is about $19 to $29 a kg (its headline "$8.00 to $11.00 per kg" does not
  match its own examples). King-Hor (2026-04-23): 0.5 kg $42 to $68 depending on carrier, before an 18.5% fuel surcharge.
  DDPChain (undated): 5 kg from $86.40. Used here: $95 to $135 for about 5 kg, $20 to $29 a kg above that.
- Weights (supplier records): fuse kit 0.231 kg, 19 x 13 x 3 cm (AliExpress product.get, read 2026-11-08; the Made-in-China
  kit of the same count lists 0.399 kg); watch 0.046 kg, 16 x 13 x 3 cm; chain 0.01 kg, 6 x 5 x 2 cm. Carton weight
  assumed 0.5 kg for 20 fuse kits, 1.0 kg for 50.

### 3.4 Three US 3PLs that take small sellers

| 3PL | Published fees | Minimum | Notes |
|---|---|---|---|
| **Amazon Multi-Channel Fulfillment (MCF)** | One fee covers pick, pack AND postage. Standard speed, "3 business days, click-to-delivery". 1-unit order, peak card 2026-10-15 to 2027-01-14: small standard up to 4 oz $7.53; large standard up to 4 oz $7.80; large standard over 8 to 12 oz $8.89. From 2027-01-15: $7.60 / $7.82 / $8.91. Plus a 3.5% fuel and logistics surcharge (since 2026-05-02). Storage $2.40 per cubic foot a month Oct to Dec, $0.78 Jan to Sep. Unbranded packaging off Amazon. Returns $3.22 to $3.65 a unit | none stated | Size tiers: small standard means 0.75 inch or thinner, so the fuse kit (3 cm) and the boxed watch (3 cm) are large standard; the chain (2 cm box) is assumed to fit 0.75 inch in a mailer. "Block Amazon Logistics" 5% surcharge waived to 2027-01-14. Needs an Amazon seller account (status unknown, `docs/expansion-review-2026-10-12.md`); stock must arrive labeled at an Amazon center, so AliExpress cannot ship to it directly; that inbound prep cost was **not read** |
| **Wasabi Logistics** | $2.00 per order, additional picks free; storage $30 per pallet a month; receiving $15 a pallet or $5 a case; special work $40 an hour | "No monthly minimums" | Postage billed apart ("Save 50-60% off standard carrier rates", unverified). Lists an eBay logo among platforms. Warehouse location not stated. Assumed: 1 case received, 1 pallet billed even for one carton ($30 a month), no mailer fee |
| **eFulfillment Service** | Not published: "No Set-Up Fees", "No Minimum Order Requirements", "Pay-As-You-Go"; prices by quote | none | Lists eBay & Auction among industries. Could not be costed |
| ShipMonk (for reference) | Quote only. "Monthly Minimum" = monthly order volume x first-item pick fee, minus 20% | yes | Could not be costed |

### 3.5 US postage to the buyer

USPS Notice 123, effective 2026-10-04 (pe.usps.com, read 2026-11-08), USPS Ground Advantage Commercial, every weight up to
15.999 oz: zone 1 **$7.33**, 2 $7.34, 3 $7.70, 4 $7.86, 5 **$8.24**, 6 $8.41, 7 $8.62, 8 $8.95, 9 **$8.95**. No temporary
surcharge appears in that edition. Since 2026-07-12 published commercial prices no longer step down by the ounce (Pirate
Ship and ship.com notes); platform rates "below Commercial" (Pirate Ship) keep ounce tiers, but no such table could be read.
So the Notice 123 rate is an **upper bound** for a 3PL's postage. Zone 5 ($8.24) is used as the middle case (assumption:
the warehouse's location is unknown).

USPS: "Ground Advantage packages are delivered in 2-5 days", tracking and $100 insurance included (usps.com, read 2026-11-08).

### 3.6 eBay fees used, and which

- Real orders (`product data/order_actuals.jsonl`, 4 orders): fees were 14.9% of the tax-inclusive basis plus $0.40, and
  the ad was charged on the tax-inclusive amount (e.g. $0.36 = $16.99 x 1.053 x 2%). This matches `listings.json`
  feesModel: FINAL_VALUE_FEE 13.603% + INTERNATIONAL_FEE 1.297% of basis, measured on 55 sales.
- **Used for the fuse kit:** 13.603% + 1.297% (category 50551, eBay Motors Parts & Accessories, which eBay's fee page puts
  under "most categories, 13.6%").
- **Used for the watch and chain: 15% + 1.297%.** eBay's selling-fees page (read 2026-11-08): Jewelry & Watches 15% up to
  $5,000; Watches, Parts & Accessories 15% up to $1,000. None of the 4 real orders (categories 62175, 11872, 74723) is in
  those categories, so the real orders cannot speak for them. The store's model applies 13.6% everywhere, which on the watch
  at $39.49 for a worst-tax buyer understates fees by $0.63 a sale ($0.17 on the chain).
- Assumption: the 1.297% international fee keeps applying when the item ships from a US warehouse. eBay's US page ties it
  to the buyer's and seller's registered addresses and does not mention item location; non-US sellers are sent to their own
  country's page, which was not read.
- Ad 12% (charter `new_product_default_ad`). Worst-case buyer tax 13.5% (charter `buyer_tax_ceiling`).

## 4. Per product

### 4.1 Fuse kit 300 (`fuse-kit-300`, ended 2026-10-25)

Inputs:
| Input | Value | Source, date |
|---|---|---|
| Unit cost (upper bound, no bulk tier readable) | $7.79 (list $15.58), option 300B, stock 69 | AliExpress API product.get 1005010593119574, read 2026-11-08 (was $7.73 on 2026-09-25) |
| Bulk alternative (list price, not a quote) | US$4.59 to 6.05, MOQ 1, sample $6.05, same count (90 standard, 160 mini, 50 micro), 0.399 kg | Made-in-China, sztvcmall store, product btoRHODvSNhK, read 2026-11-08 |
| Freight to US | $1.99 per order (API), 6 to 11 days | AliExpress freight API, 2026-11-08 |
| Sales tax on the AliExpress order | 7.5% (store's `winner_match.py` SALES_TAX); 0% if the 3PL sits in a no-sales-tax state | assumption |
| Our price | $15.99 (when it was live) | product file |
| Twin price | $12.99: 318591078806, Dallas TX, 227 sold in 114 days, handling 3, USPS 2-5 days (was $25.98 on 2026-09-25) | Trading GetItem, 2026-11-08 |
| Lowest live comp | $10.89: 336572003388, Lodi CA, 145 sold in 185 days | Trading GetItem, 2026-11-08 |
| Recent demand | 318591078806 +51 sales between 2026-09-25 and 2026-11-08 (35.28 a month); 336572003388 +36 (24.90 a month). The September counts were Browse estimates, today's are Trading, so the deltas are approximate | `product data/kits/fuse_kit_300.json`, Trading |

Landed cost per unit at the warehouse, Route A: 20 units **$8.73** ($8.14 in a no-tax state); 50 units **$8.52** ($7.93).

Net per sale (12% ad):
| Price | Buyer tax | eBay fees + ad | Wasabi z1 | Wasabi z5 | Wasabi z9 | MCF ($9.20 = $8.89 x 1.035) |
|---|---|---|---|---|---|---|
| $15.99 ours | 0% | $4.70 | -$6.77 | -$7.68 | -$8.39 | -$6.39 |
| $15.99 ours | 13.5% | $5.28 | -$7.35 | -$8.26 | -$8.97 | -$6.97 |
| $12.99 twin | 0% | $3.89 | -$8.97 | -$9.88 | -$10.59 | -$8.59 |
| $12.99 twin | 13.5% | $4.37 | -$9.44 | -$10.35 | -$11.06 | -$9.06 |
| $10.89 low comp | 0% | $3.33 | -$10.50 | -$11.41 | -$12.12 | -$10.12 |
| $10.89 low comp | 13.5% | $3.72 | -$10.90 | -$11.81 | -$12.52 | -$10.52 |

Even with free postage the twin's $12.99 loses: at worst tax, price minus fees, landed cost and the $2.00 pick is -$2.11
before any postage. Price needed (worst tax, 12% ad, 20-unit cost): $0 net at $27.88 (Wasabi z5) or $26.03 (MCF); $7.00
net at $37.96 or $36.10. The only comp above $20 (226599872315 at $20.43, JOREST logo) sold 1 unit between 2026-09-25 and
2026-11-08.

Cash up front: 20 units $169.62 stock (= ($7.79 x 20 + $1.99) x 1.075) + $5.00 receiving + $30.00 first month's pallet =
**$204.62** at Wasabi; 50 units $420.85 + $35.00 = **$455.85**. MCF: stock only, $169.62 / $420.85, inbound prep not costed.
Monthly fixed: Wasabi $30.00; MCF storage $1.26 (20 units) to $3.14 (50 units) Oct to Dec, $0.41 to $1.02 Jan to Sep.
Break-even sales a month: never; every sale loses.
Delivery: a 4 to 6 day promise is realistic (handling 1 + Ground Advantage 2 to 5; MCF 3 business days), inside eBay's 8.
**Verdict: does not work.**

### 4.2 Oval watch (`vintage-oval-watch-gold`, live, $39.49, 12% ad)

Inputs:
| Input | Value | Source, date |
|---|---|---|
| Unit cost (upper bound) | $6.25 (list $14.53), one option ships from China, stock 53 | AliExpress API 3256808480569371, read 2026-11-08 06:28 UTC (product file records $6.89 + $1.99 = $8.88 on 2026-10-19) |
| Bulk alternatives (comparable, NOT photo-matched, list prices) | "Women's Oval Dial Metal Bracelet Watch" US$1.50 to 5.00, MOQ 5 (weiyawatch); "Naidu New Vintage Chain Oval Plate ... Women's Quartz Watch" US$3.50, MOQ 2 (watchlpt) | Made-in-China search, read 2026-11-08 |
| Freight to US | $1.99 per order, 6 to 11 days | AliExpress freight API, 2026-11-08 |
| Twin | 296876883329, $36.39, Snellville GA, handling 1, USPS 2-5 days, no returns, 283 sold in 695 days (12.39 a month lifetime; +4 since 2026-10-19, 6.09 a month) | Trading GetItem 2026-11-08 |
| eBay fee | 15% + 1.297% (category 31387) | eBay fee page, see 3.6 |

Landed per unit, Route A: 20 units **$7.08** ($6.60 no-tax state); 50 units **$6.86** ($6.39).

Net per sale (12% ad):
| Price | Buyer tax | eBay fees + ad | Wasabi z1 | Wasabi z5 | Wasabi z9 | MCF ($8.07 = $7.80 x 1.035) |
|---|---|---|---|---|---|---|
| $39.49 ours | 0% | $11.57 | $11.51 | $10.60 | $9.89 | $13.02 |
| $39.49 ours | 13.5% | $13.08 | $10.00 | $9.09 | $8.38 | $11.51 |
| $36.39 twin | 0% | $10.70 | $9.29 | $8.38 | $7.67 | $10.80 |
| $36.39 twin | 13.5% | $12.09 | $7.90 | $6.99 | $6.28 | $9.41 |

Against the $7.00 floor (charter, from 2026-11-10) for a worst-tax buyer: at $39.49 every case clears; at $36.39 MCF
clears ($9.41), Wasabi clears only if postage is $8.23 or less (zone 5 at $8.24 gives $6.99). Price needed for $7.00 net,
worst tax: $36.41 (Wasabi z5) or $32.84 (MCF). For $0: $26.10 or $22.53.

Today's China route for comparison (same 15% fee, 12% ad): $16.33 net at worst tax with the recorded $8.88 cost ($17.05 at
today's $6.25 + $1.99), $19.04 with no tax. At $39.49 and worst tax, US stock costs this listing $4.82 a sale (MCF) to $7.24 (Wasabi zone 5).

Cash up front: 20 units $136.51 stock + $5.00 + $30.00 = **$171.51** (Wasabi); 50 units $338.08 + $35.00 = **$373.08**
(50 is nearly all 53 in stock). MCF stock only: $136.51 / $338.08, inbound prep not costed.
Monthly fixed: Wasabi $30.00; MCF $1.06 (20 units) to $2.64 (50 units) Oct to Dec, $0.34 to $0.86 Jan to Sep.
Break-even sales a month to cover storage: Wasabi 2.83 (our price, no tax) to 4.29 (twin price, worst tax), so 3 to 5;
MCF 0.08 to 0.11, so 1. Recovering the 20-unit cash takes 20 sales however it is counted.
Delivery: realistic, as the twin shows (handling 1, USPS 2 to 5). Within eBay's 8 business days if the 3PL scans the same
or next business day.
**Verdict: works at both prices; at the twin's price it holds the $7.00 floor only with MCF or postage of $8.23 or less.**
Duty risk if AliExpress does not cover it: $2.34 a watch, which would take the twin-price worst-tax nets to $4.65 (Wasabi
z5) and $7.07 (MCF).

### 4.3 Rope chain 3 mm 16 in (`rope-chain-3mm-gold-16in`, live, $10.49)

Inputs:
| Input | Value | Source, date |
|---|---|---|
| Unit cost (upper bound) | $2.23 (list $4.65), 3M Twist Gold 40CM, stock 12,333 | AliExpress API 3256810173908343, read 2026-11-08 06:31 UTC |
| Bulk alternatives (comparable, NOT the same metal) | stainless twisted rope chain US$0.70, MOQ 15 (kalenmall); "Stainless Steel 14K Gold 3mm 4mm ... Twisted Rope Chain Necklace" US$1.76 to 2.70, MOQ 6 (rightgrandjewelry) | Made-in-China search, read 2026-11-08 |
| Freight to US | $1.99 per order, 8 to 13 days | AliExpress freight API, 2026-11-08 |
| Twin | 265026741307, $10.99, New Hyde Park NY, USPS 2-5 days | Trading GetItem 2026-11-08 |
| Twin demand, **corrected** | The "about 80 a month" is the whole listing: 5,666 sold over 56 variations in 2,113 days (81.62 a month). The 3 MM / 16 Inches / Gold variation: **207 sold, 2.98 a month** lifetime (assumes it existed from the start), and its Quantity equals QuantitySold (207 = 207), which reads as 0 available today | Trading GetItem with variations, 2026-11-08 |
| eBay fee | 15% + 1.297% (category 137839, Jewelry & Watches) | eBay fee page |

Landed per unit, Route A: 20 units **$2.75** ($2.58 no-tax state); 50 units **$2.54** ($2.37).

Net per sale (12% ad):
| Price | Buyer tax | eBay fees + ad | Wasabi z1 | Wasabi z5 | Wasabi z9 | MCF ($7.79 = $7.53 x 1.035) |
|---|---|---|---|---|---|---|
| $10.49 ours | 0% | $3.37 | -$4.96 | -$5.87 | -$6.58 | -$3.17 |
| $10.49 ours | 13.5% | $3.77 | -$5.36 | -$6.27 | -$6.98 | -$3.57 |
| $10.99 twin | 0% | $3.51 | -$4.60 | -$5.51 | -$6.22 | -$2.81 |
| $10.99 twin | 13.5% | $3.93 | -$5.02 | -$5.93 | -$6.64 | -$3.23 |

At the twin's $10.99 a Wasabi-type 3PL breaks even only if postage is $2.31 or less. Price needed, worst tax: $0 at $19.73
(Wasabi z5) or $15.75 (MCF); $7.00 at $30.04 or $26.07.
Cash up front: 20 units $50.08 + $35.00 = **$85.08** (Wasabi); 50 units $122.00 + $35.00 = **$157.00**. MCF stock only
$50.08 / $122.00. Monthly fixed: Wasabi $30.00; MCF $0.10 to $0.25 Oct to Dec.
Break-even: never. Delivery: realistic, as the twin shows.
**Verdict: does not work.**

## 5. Route B (factory bulk + express + duty), why it loses at 20 to 50 units

Fuse kit, landed per unit = list price + express freight + 40.2% duty + ($17.50 DHL fee + $2.77 MPF) / N:
| List price | 20 units (about 5.12 kg, $95 to $135) | 50 units (about 12.55 kg, $251.00 to $363.95) |
|---|---|---|
| $6.05 (same-count kit, MOQ 1) | $14.25 to $16.25 | $13.91 to $16.17 |
| $4.59 (its lowest tier) | $12.20 to $14.20 | $11.86 to $14.12 |
| $3.60 (yoojotech "Ultimate 300PCS", MOQ 5, not the same box) | $10.81 to $12.81 | $10.47 to $12.73 |
All above Route A's $8.52 to $8.73. Express freight alone is $4.75 to $7.28 a kit. With the 0.399 kg weight Made-in-China
lists, 50 kits would be about 20.95 kg and $377.10 to $544.70 in freight.

Watch duty under 9102.11.25 plus 20% (List 4A + 12.5%), assumed 45% case / 50% band / 5% battery: $0.87 at $1.50, $1.49 at
$3.50, $1.95 at $5.00. A $3.50 comparable watch lands near $8.50 to $10.00 for 20 units (freight $50 to $80 for about
1.22 kg, an interpolation, marked as assumption) and $6.70 to $7.50 for 50; no better than Route A, and it is a different
watch that would need its own record and photos.

Chain duty 31%: $0.22 on a $0.70 chain, $0.55 on $1.76. Cheaper stock does not help: the chain loses on postage, not cost.

## 6. The inputs that move the answer most, and how sure each is

1. **US postage per order** ($7.33 to $8.95 published; MCF all-in $7.79 to $9.20). Sure of the published figures (USPS
   Notice 123 and Amazon's rate card, both read today). Not sure what a 3PL actually pays: platform rates below commercial
   exist and keep ounce tiers, but none could be read. Every $1.00 off postage adds $1.00 to every net above; it would take
   postage near $2.31 to save the chain and below zero to save the fuse kit at $12.99.
2. **Whether US delivery lifts sales enough.** Unmeasured. The 2026-11-08 diagnosis (`docs/traffic.md`) is a correlation on
   30 listings. For the watch, US stock must bring 1.42 to 1.80 times today's sales just to match today's profit.
3. **eBay fee rate for jewelry and watches** (15% published vs 13.6% in the store's model): sure of the published rate;
   whether the 1.297% international fee still applies from a US warehouse is an assumption.
4. **Duty inside the AliExpress price for a 20 to 50 unit order:** assumed, not verified. Wrong would cost $2.34 a watch,
   $3.13 a fuse kit, $0.69 a chain, plus a carrier fee.
5. **3PL storage minimum:** Wasabi's $30 a pallet (assumed billed for one carton) sets break-even at 3 to 5 watch sales a
   month; MCF's per-cubic-foot storage makes it about 1. MCF's inbound prep cost and account status are unknown.

## 7. What I could not establish

- A real bulk price for the exact items: the AliExpress API returns no quantity tiers (`offer_bulk_sale_price` equals the
  single price); Alibaba served a CAPTCHA; DHgate answered 403; Made-in-China prices are list prices, not quotes, and for the
  watch and chain only comparable items were found.
- Any named 3PL's real postage, Wasabi's warehouse location, whether Wasabi bills a full pallet for one carton, mailer fees,
  eFulfillment Service and ShipMonk prices (quote only).
- Amazon MCF inbound cost (labeling, prep, inbound placement), whether the owner's Amazon registration is live, and whether
  eBay orders can be fed to MCF automatically with tracking uploaded inside the handling time.
- eBay's overseas-warehouse approval for an Israel-registered seller (step zero, `docs/us-suppliers.md` section 6): how to
  apply, what it costs, how long, how often granted.
- Who can be importer of record for this seller on a Route B entry.
- Whether eBay charges the international fee on items located in the US.
- Returns: the store offers 30-day free returns; return postage and MCF's $3.22 to $3.65 return fee are not in the nets.

## 8. Side findings

- The store's fee model uses 13.6% for every category; eBay's published rate for Jewelry & Watches is 15%. No jewelry or
  watch has sold yet, so every live jewelry or watch card overstates net by about 1.4% of the tax-inclusive price.
- The rope chain twin's "about 80 a month" is 56 variations; our exact variation sells about 3 a month and shows 0 left.
- The fuse kit lane moved: the leader dropped from $25.98 to $12.99 and another from $12.99 to $10.89 since 2026-09-25.
- AliExpress prices moved since the cards: watch $6.89 to $6.25, fuse $7.73 to $7.79, chain $2.32 to $2.23.

## 9. Sources (all read 2026-11-08)

- CBP CSMS #69326983, Section 301 forced labor duties: https://content.govdelivery.com/accounts/USDHSCBP/bulletins/421d887
- HTS 2026 Revision 22 (in force 2026-10-30), Chapter 99: https://hts.usitc.gov/reststop/file?release=currentRelease&filename=Chapter%2099
- HTS release list: https://hts.usitc.gov/reststop/releaseList
- HTS 8536.10.00, 7117.19, 9102.11 rows: https://hts.usitc.gov/reststop/exportList?from=9102.11&to=9102.12&format=JSON&styles=false (and the same for 7117.19 and 8536.10)
- US tariffs on China tracker (updated 2026-09-25): https://airliftusa.com/tariff-updates/china
- Supreme Court IEEPA ruling notes: https://www.internationaltradeinsights.com/2026/02/u-s-supreme-court-holds-the-president-cannot-impose-tariffs-under-the-ieepa-statute/
- Section 301 2026 guide: https://argents.com/section-301-tariffs-2026-guide/
- FY2027 CBP user fees: https://www.livingstonintl.com/cbp-to-increase-user-fees-for-fiscal-year-2027-effective-october-1-2026/ ; https://www.dsv.com/en-us/about-dsv/press/news/customs-user-fees-to-be-adjusted-for-fiscal-year-2027-2925260 ; https://www.junologistics.com/customs-updates/us-customs-user-fees-to-increase-for-fiscal-year-2027
- DHL Express US billing FAQ (Duty Tax Processing): https://mydhl.express.dhl/us/en/help-and-support/faqs/payment-billing.html
- Express freight examples: https://www.dtfulogistics.com/news/freight-cost-from-china-to-usa/ (2026-03-20); https://king-hor.com/dhl-vs-fedex-vs-ups-express-from-china-2026-comparison/ (2026-04-23); https://ddpchain.com/express-courier-from-china/
- Amazon MCF rate card, peak 2026-10-15 to 2027-01-14: https://supplychain.amazon.com/docs/rate-card ; 2027 card: https://supplychain.amazon.com/docs/2027-rate-card ; page: https://supplychain.amazon.com/mcf/pricing
- Wasabi Logistics pricing: https://wasabilogistics.com/pricing ; home: https://wasabilogistics.com/
- eFulfillment Service terms: https://www.efulfillmentservice.com/friendly-terms-pricing/
- ShipMonk pricing FAQ: https://www.shipmonk.com/pricing
- USPS Notice 123, effective 2026-10-04: https://pe.usps.com/text/dmm300/Notice123.htm
- USPS Ground Advantage: https://www.usps.com/ship/ground-advantage.htm
- July 2026 USPS changes: https://support.pirateship.com/en/articles/15453569-july-2026-usps-rate-and-rule-changes ; https://www.ship.com/post/usps-rate-changes-july-2026
- eBay selling fees: https://www.ebay.com/help/selling/fees-credits-invoices/selling-fees?id=4822
- Made-in-China searches: https://www.made-in-china.com/products-search/hot-china-products/300pcs_Car_Fuse_Kit.html ; .../Rope_Chain_Necklace.html ; .../Women_Vintage_Watch.html ; .../Oval_Watch.html ; fuse kit page https://sztvcmall.en.made-in-china.com/product/btoRHODvSNhK/China-300PCS-Car-Fuse-Kit-90-Standard-160-Mini-50-Micro-Fuses-for-Cars-Trucks.html
- Repo: `product data/products/*.json` (3 files), `product data/kits/fuse_kit_300.json`, `product data/diagnosis/2026-11-08/twins.json`, `product data/order_actuals.jsonl`, `listings.json` feesModel, `product data/autonomy/charter.json`, `docs/us-suppliers.md`, `docs/lanes.md`, `docs/traffic.md`
- Live reads: AliExpress product.get and freight.query (quantities 1, 20, 50) for 1005010593119574, 3256808480569371, 3256810173908343; eBay Trading GetItem for 265026741307, 296876883329, 318591078806, 377482962425, 336755355636, 336572003388, 226599872315. Raw replies in this scratchpad (`ae_raw/`, `trading_raw.json`).
- Model scripts: `model2.py` in this scratchpad.
