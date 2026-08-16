---
type: process
universe: live
status: verified
verified: 2026-08-16
consumes: ["../objects/registries/listings-json.md"]
produces: []
---

# growth-send

Offers to watchers, and feedback requests. **Half of this verb is ghost and the half matters.**

## Input → Movement → Output

Detector output naming ripe listings or orders. An offer POST, or a Seller Hub click. More
conversion, in theory.

## Why this shape

**Offers to buyers: API exists and is wired up.** `watchers_send.py` posts to the Negotiation API.
The send is authorized on the CURRENT token with no extra scope: a fake listingId returns 400
"Invalid value for listingId", a field-level validation error that only happens AFTER
authorization. The API path is also SAFER than the Seller Hub modal, which ships with "Send
automated offer" CHECKED and turns one approved send into a 7-day standing auto-offer rule that a
per-send confirm does not cover.

**Feedback requests: no API at all. Settled, do not re-investigate.** Trading returns ErrorCode 2
"Unsupported API call" for both `RequestFeedback` and `SendFeedbackReminder`, which is what a
made-up verb gets. Controls in the same run passed. Seller Hub's button is UI-only, so
`feedback_prep.py` stays a detector whose last step is an owner click. This is the one growth action
that genuinely cannot leave the browser.

## Steps

1. `watchers_prep.py` or `feedback_prep.py` (detectors, read-only).
2. `watchers_send.py <key>` dry run (`watchers_send.py:89`), then `--commit` (`:123`).
3. Feedback: hand off to the owner.

## Guardrails, all required

6% net-margin hard floor computed per tier post-discount; per-action chat confirm; max 2 to 3
listings per day; detector-sourced only; **eligibility checked FIRST**. eBay Offers to Buyers does
not support multi-variation listings, and skipping that check once spent a whole approval chain on
a send eBay was never going to accept.

`watchers_send.py` refuses in five separate ways, all before any POST: unresolvable or ambiguous
positional, no OFFER_CAP entry, over the price cap, any tier under the floor, or not listed as
eligible by eBay.

## If you change this

- **Hits:** the margin floor maths, which reads the corrected fee model through `list.fees_model`.
- **Does not hit:** anything, right now. **The send has never returned a 200.** There is nothing
  eligible: 0 eligible, and pro-dive is the only watched listing and is multi-variation. The happy
  path is proven for auth and schema but NOT end to end. Expect to debug the first real send.

## Surfaces

| Surface | Role |
|---|---|
| `watchers_prep.py`, `feedback_prep.py` | detect |
| `watchers_send.py` | send |
| owner | approves every send, and clicks for feedback |

## See

- Objects: `../objects/ebay-entities/fee-transaction.md`
- Source: `docs/marketing/growth_sop.md`
