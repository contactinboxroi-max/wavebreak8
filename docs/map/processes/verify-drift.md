---
type: process
universe: live
status: verified
verified: 2026-09-26
consumes: ["../objects/registries/listings-json.md", "../objects/ebay-entities/listing.md"]
produces: []
---

# verify-drift

Diff what the repo believes against what eBay says. Run first thing every session.

## Input → Movement → Output

`listings.json` plus live eBay. Six checks plus an offline landed floor. A profit table and a
drift verdict.

## Why this shape

**Read the banner's scope line, not the words "IN SYNC".** For weeks `verify.py` reported "IN SYNC.
No drift." while a wrong title on 5 of 16 listings and a 13-point-optimistic margin both read as
green, because it diffed PRICE and nothing else. The banner now names its scope so a green line can
never again be read as a guarantee about fields it never looked at.

Four reads retry before reporting, on measured evidence, and print FLAKY rather than DRIFT when a
later read disagrees: titles (GetItem flakes), bids (the ad GET lags its own writes), the offer GET
and the group GET (added 2026-09-26: 5 of 20 offer reads in a row failed with 25001 or 25713 while
the same offer answered 200 seconds later, and a group 200 can carry no variantSKUs). A verifier
that flaps is worse than one that is merely wrong.

## Steps

1. Titles, via Trading GetItem, with one re-query (`verify.py:86`, `:175`).
2. Bids, via the campaign ad GET, with one re-query (`verify.py:147`, `:236`).
3. Fees, re-measured against live Sell Finances on the apiz host (`verify.py:304`, `:259`).
4. SKUs, **positionally** against offers (`verify.py:429`).
5. Groups, via the `offer -> offer.sku -> group.variantSKUs` chain, because a 200 on the group GET
   is not evidence, with retries on a failed read and a re-read when the chain does not resolve
   (`verify.py:466`, `:506`).
6. Landed floor, offline, `landed >= summed component cost` (`verify.py:578`, `:623`).

Price and `listingStatus` ride free on the offer GET the price loop already makes
(`verify.py:685`), and that read retries too (`verify.py:102`, `:129` for the group).

## If you change this

- **Hits:** the store's only automated safety net.
- **Does not hit:** untracked listings. `verify.py` iterates `listings.json`, so it structurally
  cannot see a listing that is not in it. `coverage_audit.py` is the other direction and found 8
  untracked listings once. If one must go, `end_untracked.py` (`end_untracked.py:116`) is the
  commit side and auto-removes the ad, so do NOT run `unpromote.py` as part of an end.

**Do not tighten the landed check to equality.** It would print 11 false drift rows today, because
`cost` in `fulfillment.json` means three different things.

## Surfaces

| Surface | Role |
|---|---|
| every session | runs it first |
| `store_status.py:93` | wraps it for the phone-sized check |

## See

- Objects: `../objects/registries/listings-json.md`, `../objects/ebay-entities/fee-transaction.md`
- Source: `verify.py`
