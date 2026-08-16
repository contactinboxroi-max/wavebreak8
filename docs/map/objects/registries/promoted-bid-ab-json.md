---
type: object
cluster: registries
universe: live
status: verified
verified: 2026-08-16
entity: product data/promoted_bid_ab.json
---

# promoted_bid_ab.json

State and baseline for the live 12% versus 25% promoted-bid A/B. Readout due around 2026-09-02.

## Why this shape

The arm membership is NOT in this file. It is hardcoded in the script as `TEST_ARM`
(`promoted_bid_ab.py:102`), `PULLED` (`:125`), `CONTROL_ARM` (`:130`) and `EXCLUDED` (`:137`).
That is deliberate and load-bearing: **deleting a key from `TEST_ARM` is a leak, not a pull.**
Every bid function iterates that dict, so a removed listing keeps burning its 25% bid with nothing
in the repo able to reach it. Pulled listings stay named in `PULLED`, and `check_pulled`
(`:228`) re-reads the live bid every run and prints STRANDED until eBay agrees.

`lastAction` in this file is written but nothing reads it.

Citations: `promoted_bid_ab.py:95`, `promoted_bid_ab.py:102`, `promoted_bid_ab.py:125`,
`promoted_bid_ab.py:228`, `promoted_bid_ab.py:287`.

## Shape

- Baseline impressions per arm member, plus `lastAction`.
- Arm membership lives in the script, not here.

## Connected to

- **owns:** the A/B baseline.
- **joins:** `listings-json` on `key`; `ad-and-campaign` on the live bid.
- **looks-like-but-is-not:** the arm definition.

## If you change this

- **Hits:** the readout only.
- **Does not hit:** any live bid, and not arm membership either. Both of those live elsewhere.

## Surfaces

| Surface | Role |
|---|---|
| `promoted_bid_ab.py` | read and write |
| nothing else | none |

## See

- Source: `product data/promoted_bid_ab.json`
- Movement: `processes/enroll-promo.md`
