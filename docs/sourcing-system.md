# The sourcing system: definition, v1 (2026-09-23)

**STATUS, 2026-09-23 evening: the shortlist (steps 1 to 5) is BUILT as `shortlist.py`. Steps 6 and 7
are NOT built, on purpose: re-checked as exact products, the wide screen's passes fell to at most 1
against a bar of 3, so the pre-registered rule says stop (docs/lanes.md, "CORRECTION, SAME DAY").**

Written before any of it is built, at the owner's request. It says what the system is for, what
it does, what it never does, and what "done" means, so each piece can be judged against it.

## 1. Purpose, in one sentence
Find single products that US buyers already buy on eBay and that a US-stocked supplier can
deliver at a profit, then keep those products profitable and ship their orders fast.

Why it exists: every earlier product decision in this store was made one lane at a time, by hand,
inside one niche (docs/lanes.md). The wide screen of 2026-09-23 showed that looking wider, with
the same checks, finds products that pass (5 in 210 lanes). The system makes that repeatable.

Business stage: the owner places the store at "level 0: Improvise" (Hormozi). So v1 is sized for
finding the first products that work, not for scale. Anything not needed for that waits.

## 2. What it does: one loop, seven steps
**Finding products (runs weekly, read-only):**
1. **Demand.** A growing list of product types. For each, read what actually sells on eBay:
   the typical sold price, the top seller's price, how many listings sell.
2. **Supply.** Search every supplier we have a key for, US stock only: price, shipping to a US
   address, delivery days, units in stock per option.
3. **Match.** Is the supplier's product the SAME product the eBay lane sells (size, pack count,
   type)? A cheap model sorts the obvious junk (routed, logged); a person checks the survivors.
4. **Score.** The fixed rule: 20% profit at the typical price, still profitable at the top
   seller's price, in season, at least 20 units in US stock. Fees always from the fee model.
5. **Shortlist.** The survivors with their evidence. **The owner picks.** The system never lists.

**After a product is listed:**
6. **Watch (daily).** Re-read supplier price and stock for every listed product. Alert when
   profit drops under the floor or stock drops under 20. It alerts; it never changes a price.
7. **Orders.** A new eBay order becomes a supplier order draft, addressed to the buyer.
   **It stops before payment; the owner pays.** Tracking from the supplier goes back to eBay.

## 3. What it never does (the store's standing rules, not new ones)
- Never lists a product, changes a price, or pays for anything by itself. It proposes; the
  owner approves each action (CLAUDE.md: per-action confirm, and PURCHASE is owner-only).
- Never picks products automatically (CLAUDE.md: "no automated product selection").
- Never claims anything about a product that the supplier's own record does not show.
- Never accepts a supplier's terms. Opening a supplier account is the owner's.

## 4. What exists today, and what is missing
| Step | Exists | Missing |
|---|---|---|
| 1 Demand | `lane_deep.py`, `lane_screen.py` | the lane list lives inside `wide_screen.py`; needs its own file that grows |
| 2 Supply | CJ (`cj_screen.py`); AliExpress one product at a time (`aliexpress_api.py`) | AliExpress search from the cloud; one common row shape across suppliers |
| 3 Match | routed lane match, plus the routed as-is search in `shortlist.py` (pack size and size included) | a person still reads the top seller's title against each pass |
| 4 Score | `wide_screen.judge()` | nothing |
| 5 Shortlist | **`shortlist.py` (built 2026-09-23)**: steps 1 to 5, lane list in `product data/lanes_catalog.json`, reports in `product data/shortlist/` | a weekly schedule |
| 6 Watch | `suppliers.py` (AliExpress, alive or dead only) | price and stock, and CJ |
| 7 Orders | `new_orders.py` finds orders, `order_prep.py` resolves AliExpress parts | CJ order draft; tracking back to eBay (nothing uploads tracking today) |

## 5. v1 is done when
- One command produces the weekly shortlist (steps 1 to 5) from CJ, with its evidence.
- The daily watch covers every listed CJ product (step 6).
- A CJ order draft and the tracking upload work end to end on the first real order (step 7).

## 6. How we know it works
- **First milestone:** one product found by the system sells and arrives on time.
- **Then:** how many products pass per weekly run, and how many listed ones sell in 30 days.
- **Kill condition, set now:** if 4 weekly runs in a row add no new passing product, stop adding
  lanes and re-read this document.

## 7. Build order
Each piece is built just before the thing that needs it, not all at once:
1. **Shortlist engine** (steps 1 to 5), from the parts already written. First, because it feeds
   everything else.
2. **Watch** (step 6), before the first system-found product goes live.
3. **Orders** (step 7), before that product's first sale.

## 8. Open questions (not guessed)
- ~~Supplier trial order.~~ **DECIDED 2026-09-23 BY THE OWNER: no trial order; "I'll take the
  risk of testing on a buyer".** So the first real order from a new supplier IS the quality and
  delivery test, on a live buyer, on an account whose two negatives are fulfilment failures.
  Consequence for step 7: that first order gets watched by hand (tracking checked daily until it
  lands), and the product's listing promises only what the supplier's own record shows.
- **CJ order API.** Whether an order can be created through the API and left unpaid was not
  tested. Find out on a harmless test before building step 7.
- ~~**AliExpress search from the cloud.**~~ **ANSWERED 2026-09-24: the API's `aliexpress.ds.text.search`
  works from a cloud session** (docs/lanes.md, "DEMAND FIRST"). Its relevance is poor: match by hand.
- **More suppliers.** Each needs an account the owner opens. Spocket has no public API; Doba's
  costs $142.67/month (docs/us-suppliers.md).
