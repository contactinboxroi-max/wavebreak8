---
type: object
cluster: ebay-entities
universe: live
status: verified
verified: 2026-08-16
entity: Sell Finances apiz.ebay.com/sell/finances/v1/transaction
---

# Fee transaction

Money that already moved. The authority for what the store is actually charged, and the reason
every margin in this repo dropped exactly 2.0 points on 2026-08-03.

## Why this shape

**Sell Finances is not blocked on this account.** It was written off for months because it lives on
the **apiz** host, and `api.ebay.com` answers it with a bare 404 and an EMPTY body, which looks
exactly like the Akamai blocks. `list.api` is hardcoded to the api host, so fee reads go through
`requests` directly (`verify.py:199`).

The old model was wrong in three structural ways, not one constant:

1. **The FVF basis is not the price.** eBay charges on the tax-inclusive amount. Tax averaged 5.04%
   of price, and it is a property of the BUYER's state, so no single rate is ever an identity.
2. **`INTERNATIONAL_FEE` had no term at all.** 1.19% of basis on 49 of 55 line items, charged
   because the seller is not US-based.
3. **`fvfFixed` is tiered**, $0.40 above $10 and $0.30 at or below.

Measured over 55 orders and $1,139.56: fees are **17.37% of price**; the old model said 15.43%.

Citations: `verify.py:199`, `verify.py:244`, `list.py:143`.

## Shape

Applied as `fvfPct = 0.1554` holding `fvfFixed = 0.40`, one constant absorbing all three. Split on
price: FVF 14.29% plus INTERNATIONAL_FEE 1.25%.

## Connected to

- **owns:** the true cost of a sale.
- **joins:** `listings.json` `feesModel`, read only through `list.fees_model` (`list.py:143`).
- **looks-like-but-is-not:** eBay's headline 13.5%, and not the raw 13.60% FVF-on-basis either.
  Diffing `0.1554` against 13.60% compares two different quantities and prints permanent false
  drift.

## If you change this

- **Hits:** every margin, every floor, and `watchers_prep.py`, which evaluates the 6% offers floor
  and was authorizing discounts against a 2pp-too-generous model before the fix.
- **Does not hit:** the component fee lines under the FEES table, which are INFO and never count as
  drift. `INTERNATIONAL_FEE` prints ABSORBED. Any OTHER unmodelled feeType IS drift, because a
  genuinely new charge would otherwise hide inside an averaged rate.

**Never write a fee constant in a new script.** Call `list.fees_model()`, which hard-exits rather
than defaulting. `score.py` is the deliberate exception: its independent model sums to 0.1555 and
corroborates the measurement.

**Caveat:** those 55 orders are mostly pre-rehab singles and none of the 16 current kits has sold.
Re-measure once kit orders land.

## Surfaces

| Surface | Role |
|---|---|
| `verify.py:244` | re-measures against live Finances |
| `list.fees_model` | the only sanctioned reader |

## See

- Source: `https://apiz.ebay.com/sell/finances/v1/transaction`
