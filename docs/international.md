# Selling to buyers outside the US (investigated 2026-09-27)

Owner, 2026-09-27: "Let's investigate selling to buyers outside the US." Read-only so far: nothing
on the store changed. The command is `python intl_screen.py` (freight and net per country for
every live single); its rows are in `product data/intl_screen_2026-09-27.json`.

## Verdict, per country

| Country | Verdict | Why |
|---|---|---|
| Canada | **Best candidate for a small test** | eBay does not collect tax; parcels from China at C$20 or less clear customs with no duty or tax; US sellers already fill Canadian eBay search, so a foreign seller is normal there; asking prices sit at or above ours |
| Australia | Possible, second | eBay adds 10% GST for the buyer and AliExpress charges it on our cost too; local sellers dominate search; nets still $1.11 to $4.20, and all 12 singles ship there |
| United Kingdom | No for now | Local sellers are 47 to 50 of the top 50 at lower prices, and the buyer pays 20% VAT on top of our price while our cost carries 20% too: 5 of the 11 singles that ship there net under $1.00 |
| EU (Germany read) | **No** | eBay collects EU VAT only when the seller gives eBay's IOSS number to the carrier, else "your buyers may have to pay VAT again on delivery". An AliExpress parcel carries AliExpress's own declaration, so we cannot. Five singles cannot ship to Germany at all (AliExpress 602) |

## What was read

**AliExpress freight, 2026-09-27** (`intl_screen.py`, the same option each US listing ships):
Canada $2.17, 7 to 11 days; Australia $1.99, 6 to 10 days; UK $1.99, 5 to 8 days; Germany
$1.99, 5 to 13 days; US $1.99, 6 to 10 days. Not shippable (AliExpress 602, "Item is not allowed to this country"): manicure set to the UK;
curtain lights, draft stopper, knife sharpener, tool roll and fuse kit to Germany. A 506
(DELIVERY_SERVICE_EXCEPTION) is a transient error, not a refusal: the command retries it.

**Net per sale at the listing's own price, 2% ad** (worst case: eBay's fee on the tax-inclusive
amount and the 1.65% international fee added on top of the 1.30% already paid; neither was
confirmed for a non-US buyer):

| Single | Price | US (highest tax) | Canada | Australia | UK |
|---|---|---|---|---|---|
| car seat gap filler | 12.99 | 4.17 | 4.78 | 4.20 | 3.43 |
| manicure set | 16.99 | 3.22 | 4.35 | 3.32 | no ship |
| mop holder | 11.99 | 2.95 | 3.60 | 2.99 | 2.21 |
| tool roll | 9.69 | 2.55 | 3.11 | 2.58 | 1.97 |
| door draft stopper | 8.98 | 2.35 | 2.86 | 2.48 | 1.82 |
| windshield wand | 9.99 | 1.77 | 2.46 | 1.83 | 1.13 |
| knife sharpener | 7.99 | 1.80 | 2.19 | 1.84 | 1.30 |
| fuse kit | 15.99 | 1.49 | 2.72 | 1.64 | 0.37 |
| curtain lights | 8.99 | 1.38 | 2.01 | 1.54 | 0.79 |
| bike mirror | 13.99 | 1.37 | 2.59 | 1.50 | 0.40 |
| remote organizer | 7.99 | 1.05 | 1.53 | 1.11 | 0.51 |
| nail liner brushes | 7.49 | 1.10 | 1.52 | 1.15 | 0.60 |

**Foreign eBay search, 2026-09-27** (Browse, top 50 by best match, loose keywords, ACTIVE
asking prices, not photo-matched and not sold prices, so a direction only; USD at the ECB rate
of 2026-09-25: 1 USD = 1.4143 CAD, 1.4224 AUD, 0.75458 GBP):

| Search | Canada median | seller in US / CN / CA | Australia median | UK median | seller in GB |
|---|---|---|---|---|---|
| car seat gap filler | C$16.96 ($11.99) | 12 / 13 / 11 | A$8.86 ($6.23) | £3.99 ($5.29) | 47 |
| door draft stopper | C$17.02 ($12.03) | 39 / 3 / 4 | A$13.54 ($9.52) | £4.74 ($6.28) | 50 |
| wrench roll | C$24.94 ($17.63) | 37 / 9 / 0 | A$19.51 ($13.72) | £7.29 ($9.66) | 38 |
| windshield tool | C$20.87 ($14.76) | 29 / 17 / 0 | A$22.02 ($15.48) | £5.96 ($7.90) | 49 |
| fuse assortment | C$30.66 ($21.68) | 18 / 26 / 1 | A$14.95 ($10.51) | £7.99 ($10.59) | 50 |

## The tax facts, with sources
- UK: eBay collects VAT on goods imported with a parcel value up to £135
  (https://www.ebay.co.uk/help/listings/default/vat-obligations-uk-eu?id=4650).
- EU: eBay collects VAT up to EUR 150, and "Sellers must provide eBay's IOSS to carriers... If
  eBay's IOSS is not provided correctly, then your buyers may have to pay VAT again on delivery"
  (same page).
- Australia: marketplaces collect 10% GST on goods up to A$1,000 (ATO, "GST on low value
  imported goods").
- Canada: eBay charges Canadian sales tax on physical goods only when the seller is in Canada
  (search summary of ebay.ca tax pages, NOT read on a fetched eBay page). CBSA: goods from
  countries other than the US and Mexico are free of duty and tax up to C$20
  (https://www.cbsa-asfc.gc.ca/services/cusma-aceum/lvs-efv-eng.html, search summary); above
  that Canada Post adds a C$9.95 handling fee. The value is what the parcel declares, which is
  what we paid AliExpress (under C$20 on every single), not our eBay price. Not measured on a
  real parcel.
- International fee: 1.65% of the sale when the delivery address is outside the US
  (https://www.ebay.com/help/selling/fees-credits-invoices/selling-fees?id=4822, a page written
  for US sellers). This store already pays 1.30% on US buyers because it is not US based;
  whether a Canadian sale pays 1.65%, 1.30% or both is unknown until one lands.

## Not established
- Demand: nobody has read how many units these products SELL in Canada or Australia. The prices
  above are asking prices.
- How eBay ranks an eBay.com listing on ebay.ca or ebay.com.au against local listings.
- Whether a late or lost international parcel counts on the seller record the same way.
- Returns from abroad: the return policy has a separate international section, not read.

## What it would take (owner-only steps)
1. **The shipping policy is the owner's** (charter dial ACCOUNT: never). The live singles use
   "WB8 Intl Expedited" 426049561022, which ships to the US only (every other region excluded).
   A Canada test means adding an international service for Canada (free to the buyer, since the
   price already carries the $2.17), or a new policy for the test listings. Claude can draft the
   exact settings; the owner makes the change in Seller Hub.
2. Switching a listing onto a new policy is a LISTING action (dial: ask), one yes each.
3. Start with the singles that net the most in Canada and ship there: car seat gap filler,
   manicure set, mop holder, tool roll, door draft stopper.
4. On the first Canadian order: read the fees in Finances (which international fee) and whether
   the buyer was charged anything at the door.

## Canada test, LIVE 2026-09-27
The owner added Standard International Shipping, $0.00, Canada only, to policy 426049561022 (the
12 singles) and removed Canada from the excluded locations. Read back the same day: the policy
carries it, and a Toronto buyer (Browse, contextualLocation CA M5V3L9) sees free shipping with
delivery estimated 2026-10-13 to 2026-12-01. The latest date sits far past real delivery (about
4 handling days plus AliExpress's 7 to 11), so the promise is honest; the cost is that the window
looks slow next to US sellers. Read on 2026-11-27, moved from 2026-10-27 by the owner on 2026-10-12, with a pass rule set before any result (calendar canada-test-read).
2026-09-27, later: fishing-pliers 158307060803 (not a frozen kit, but on the kits' policy
424678066022) was moved to 426049561022 with the owner's yes (card 13eceffe). A Toronto buyer
now sees free, 2026-10-13 to 2026-12-01; a US buyer's window went from 2026-10-07 to 10-27 to
2026-10-09 to 10-14 (supplier 6 to 11 days). All 13 live listings outside the kit freeze ship
to Canada. Supplier read the same day: black N01 $3.74 + $1.99 (the registry still says $6.66
free), stock 13, under the 20 bar.
