# The daily feedback-product batch (owner decision 2026-09-24)

**What it is for.** About 20 sales by 2026-11-15, because 8 of the 10 supporting positives age out
between 2026-11-27 and 2026-12-30 and only about half of buyers leave feedback (29 feedbacks on 56
items sold). `python scorecard.py` tracks it. The rules come from CLAUDE.md's FIFTH amendment:
**$1.00 net per sale or more, up to 5 new listings a day, the owner approves the batch in one
reply, Claude publishes them one at a time.** Every other guardrail still binds.

Run by the routine `wavebreak8 daily listing batch` (see `docs/environments.md`), or by hand.

## Each run

0. `python due.py`, then `python store_status.py`. On store_status exit 1, report it and stop.
1. Read `product data/batch_log.md`. **Never re-check a product already logged** unless its line
   says to re-check after a date that has passed.
2. Candidates, in this order:
   - the 2026-09-24 near-misses in `docs/lanes.md` that failed 20% but may clear $1 at a 2% ad;
   - winners in `product data/demand_scan_2026-09-24.json` not yet in the log;
   - new eBay categories not yet read (`demand_scan.py`), once the two above run dry.
3. Every candidate gets ALL of these checks. Each one exists because it caught a bad product on
   2026-09-24 (detail in `docs/lanes.md` from "DEMAND FIRST" on):
   - **The eBay lane read as the product actually is** (n=20), photo-matched to the sellers. Read
     `sold` beside listing age: a 2-day-old listing with 1 sale is not a 15-a-month seller.
   - **The price that actually sells for THIS product**, not the median of look-alikes.
   - **AliExpress search WITHOUT `sortBy` orders** (it hides relevant items), then the exact
     variant through `aliexpress.ds.product.get`, **the option's OWN photo** (the cheap option is
     often a different item), freight for that variant, and stock of 20+ on it (say so if less).
   - **The supplier's spec field over its gallery** for any rating or size. Two "IP65" lights
     were ip44 in the spec. Claim only what the spec shows.
   - **Nothing that is a brand, trademark or licence** (never "Rummikub"), no weapon parts,
     brand-compatible batteries, food, live plants or anything the listing would overclaim.
   - **Landed = item + freight + 7.5% sales tax** (`winner_match.SALES_TAX`).
   - **Profit = price x (1 - fvfPct - ad) - fvfFixed - landed**, fees from `list.fees_model()`.
     It must be **$1.00 or more at the proposed ad**. Propose 2% unless there is a reason, and
     show 2% and 12% both.
   - **Delivery:** the supplier's estimate plus 2 handling days fits inside the 13 to 33 days
     eBay shows the buyer.
   Anything that cannot be evaluated does not pass.
4. **Log every product checked**, pass or fail, one line each, in `product data/batch_log.md`:
   date, product, supplier id and option, price that sells, landed, profit, verdict and reason.
5. **Show up to 5 passes in ONE message**, one card each: the supplier's option photo, the
   proposed title, price, landed cost, profit at the proposed ad and at 12%, the ad %, the
   supplier link with its rating and sales, delivery estimate, stock, and the honesty bans the
   copy must keep. **Zero passes is a valid answer**: say so, and say what was checked.
6. Commit ONLY `product data/batch_log.md` to master and push.
7. **Wait for the owner's reply.** It names the approved cards. Publish each ONE AT A TIME from
   `_templates/` (dry run, then `--commit`), promote at the approved ad %, register it in
   `listings.json` and `fulfillment.json`, then `volume_pricing_apply.py` (dry run first),
   `verify.py` and `order_path_audit.py`. **The go covers exactly what the card showed.** A
   different price, title or supplier needs a new go.

## Stop conditions
- eBay Browse answers 429 (daily limit): stop reading, report what was done, and log it.
- Never more than 5 cards in a day, and never a product that is already live.
- Nothing here buys anything or accepts any terms.
