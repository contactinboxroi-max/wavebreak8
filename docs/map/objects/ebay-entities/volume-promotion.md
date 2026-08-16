---
type: object
cluster: ebay-entities
universe: live
status: verified
verified: 2026-08-16
entity: promotion 1616868090404@EBAY_US
---

# Volume promotion

Buy 2 save 5%, buy 3 or more save 10%. One promotion, `1616868090404@EBAY_US`, covering all 16
tracked kits.

## Why this shape

**A 200 from `updateItemPromotion` is not proof of enrolment.** One attempt PUT 17 ids, returned
200, and eBay stored 16, silently discarding the newest listing. `volume_pricing_apply.py` now
diffs SENT against STORED and prints "eBay SILENTLY DROPPED" when they differ. Always read that
line.

The target set is **computed** from `listings.json` by `wanted_ids` (`volume_pricing_apply.py:116`),
not hardcoded. The old hardcoded list was a standing trap: an un-appended kit was invisible and the
script falsely reported full coverage.

**The 6% offers-to-buyers floor does not apply here.** That floor governs single-unit discounts.
Here the $0.40 fee is per ORDER, not per unit, so a thinner percentage on 3 units can be more
dollars. A naive 6% test refused pro-dive at "5.4%" when a 3-unit order there nets more than a
single sale. The real guard is `MIN_UNIT_NET` (`volume_pricing_apply.py:54`) plus the rule that a
deepest-tier order must not net less than one single sale.

Citations: `volume_pricing_apply.py:41`, `volume_pricing_apply.py:54`,
`volume_pricing_apply.py:102`, `volume_pricing_apply.py:116`, `coverage_audit.py:52`.

## Connected to

- **owns:** the multi-unit discount ladder.
- **joins:** `listing` on ItemID; `listings.json` via `wanted_ids`.
- **looks-like-but-is-not:** `ad-and-campaign`, and not the offers-to-buyers discount either.

## If you change this

- **Hits:** buyer price at quantity; reconciliation is ADD plus PRUNE-ENDED, so an ItemID is
  dropped only when eBay reports it no longer ACTIVE.
- **Does not hit:** single-unit price, the promoted bid, or margins at quantity 1.

## Surfaces

| Surface | Role |
|---|---|
| `volume_pricing_apply.py` | read and write |
| `coverage_audit.py` | read |

## See

- Source: Sell Marketing item promotion
