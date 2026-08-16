---
type: object
cluster: ebay-entities
universe: live
status: verified
verified: 2026-08-16
entity: Sell Marketing ad_campaign 92119803014
---

# Ad and campaign

One COST_PER_SALE campaign, id `92119803014`, holding 17 ads as last live-counted. Each ad binds a
listing to a bid percentage.

## Why this shape

Bids are **not uniform**. 11 listings sit at 12%, 5 at 25% under the live A/B. Reading a margin
without first reading the arm gives an answer wrong by up to 13 points.

**The ad GET lags its own writes.** A POST returned 200, its own GET-VERIFY agreed, and a
`verify.py` run seconds later reported DRIFT on exactly the listings just written, each showing its
pre-write value. Three runs a minute later were clean. So both `verify.py:145` and
`promoted_bid_ab.py` re-query and print FLAKY rather than DRIFT when two reads disagree. A verifier
that flaps is worse than one that is merely wrong, because it teaches everyone to re-run until
green.

Citations: `verify.py:75`, `verify.py:94`, `verify.py:145`, `promoted_bid_ab.py:93`,
`coverage_audit.py:51`.

## Shape

- Campaign `92119803014`, `campaignCriterion: null` (so there is no auto-enroll rule).
- Ad ids are 13 digits and change when an ad is removed and re-added.

## Connected to

- **owns:** the bid.
- **joins:** `listing` on ItemID; `listings.json` on `promotedPct`.
- **looks-like-but-is-not:** `volume-promotion`, a different Marketing resource with a different
  guard.

## If you change this

- **Hits:** ad spend and placement immediately; `verify.py` bid drift until the registry syncs;
  the A/B readout if the listing is in an arm.
- **Does not hit:** price, and not the volume promo. Ending a listing **auto-removes its ad**, so
  running `unpromote.py` as part of an end is unnecessary and once nearly deleted an unrelated ad.

**One deliberate exception:** neck fan `156815585795` is live and UNPROMOTED on purpose, because it
has no working supplier. It has silently re-promoted itself once under a new ad id. Check its ad
status whenever you touch the campaign.

## Surfaces

| Surface | Role |
|---|---|
| `promoted_apply.py` | add only, cannot change a bid |
| `promoted_bid_ab.py` | change a bid |
| `unpromote.py` | remove one ad |
| `verify.py`, `coverage_audit.py` | read |

## See

- Source: `GET /sell/marketing/v1/ad_campaign/92119803014/ad?limit=500`
