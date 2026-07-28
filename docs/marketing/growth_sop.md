# wavebreak8 growth SOP - free levers (offers to watchers + feedback + cadence)

Standing playbook for the FREE, repeatable growth moves that do NOT need a script. Every action
here is buyer-visible or account-level, so the OWNER runs it. Claude prepares copy and reminders;
owner clicks. No em dashes (project rule). No paid spend beyond the Promoted Listings already live.

---

## 1. Send Offers to Watchers (highest-ROI free lever)

eBay lets you send a private discount to everyone watching a listing. It is free, it pokes a warm
buyer who already flagged intent, and it does not touch the public price.

**When:** a listing has >= 3 watchers and no sale in 7 days. Check weekly (Sunday).

**Where:** Seller Hub > Listings > tick the row > Sell it faster > Send offers.

**HARD LIMIT, confirmed live 2026-07-28: multi-variation listings CANNOT take offers.**
eBay answers "Listings not eligible for offers" and there is no way through. Verified both
directions the same day: pro-dive (8 variations) rejected, snorkel-care (single SKU) shows
"Eligible (1)" and loads the form. This closes the lever on the ONE listing with real traffic,
since pro-dive is both the highest-watcher listing and the only multi-variation one. A v2 that
splits the tiers into two single-SKU listings would reopen it. watchers_prep.py now prints such
listings as BLOCKED rather than as candidates.

**Modal gotcha: "Send automated offer" is CHECKED by default** (7 day duration). That is a
standing auto-offer rule, not a one-time send: it keeps offering to new watchers for a week.
UNCHECK it unless a standing rule is what you actually want. "Allow counteroffers" is also on
by default.

**Use the Percent off field, never a flat dollar amount.** A percent scales every variation
tier. A dollar amount does not, and lands much deeper on the cheap tier.

**Discount rule (protect the floor):** the table below is a PRICE cap only, it is not a margin
check. Run `python watchers_prep.py`, which computes the deepest whole percent that keeps EVERY
tier at or above the 6% net floor, and use that number. Never exceed the "max %" column either.

| Listing | Price | Max offer % | Floor price | Note |
|---------|-------|-------------|-------------|------|
| pro-dive-kit (Complete) | 57.99 | 15% | ~49.29 | fattest margin, most room |
| pro-dive-kit (Mask) | 39.99 | 12% | ~35.19 | |
| snorkel-care-kit | 23.95 | 12% | ~21.08 | |
| kids-snorkel-set | 19.99 | 15% | ~16.99 | low landed, room to move |
| family-bundle | 64.99 | 12% | ~57.19 | |
| beach-dry-set-v3 | 27.99 | 10% | ~25.19 | |
| dive-nav-kit | 34.99 | 5% | ~33.24 | THINNEST margin, barely move |
| cruise-kit | 29.99 | 8% | ~27.59 | |
| pool-swim-kit | 24.99 | 5% | ~23.74 | thin |
| adventure-drybag-kit | 34.99 | 10% | ~31.49 | |
| swim-buoy-kit | 29.99 | 10% | ~26.99 | |
| dive-light-kit | 39.99 | 10% | ~35.99 | |
| kayak-deck-bag-kit | 34.99 | 7% | ~32.54 | velocity play, thin |
| scuba-mesh-gear-bag-kit | 34.99 | 12% | ~30.79 | 31.5% margin, room; pooling-conditional |

**Message tone:** short, friendly, no pressure, no em dashes. Example:
> Thanks for watching. Here is a little off to get you out on the water. Fast tracked shipping.

**Cadence guard (rehab):** send offers on at most 2 to 3 listings per day, not all at once. Looks
organic, avoids any velocity flag.

---

## 2. Feedback rehab (Cassini trust + buyer confidence)

Account is in rehab. Rising feedback % and count both lift search rank and conversion. Every
delivered order is a feedback opportunity.

**Request timing:** 5 to 7 days after delivery confirmation (buyer has used the kit, not just
received a box). eBay's "Request feedback" tool: Seller Hub > Orders > select delivered > Request
feedback. Free, one click.

**Message (paste-ready, no em dashes):**
> Hi, thanks for your order from wavebreak8. Hope the kit is working out on the water. If you have a
> minute, a quick feedback rating really helps a small shop like ours. Any issue at all, reply here
> first and we will make it right, no hassle.

**Negative-feedback firewall:** the "reply here first and we will make it right" line routes an
unhappy buyer to a message instead of a public 1-star. Honor it: refund-first per the per-listing
Guarantee (Clear-View / Stay-Dry / Dive-Ready etc). One prevented negative is worth more than ten
positives during rehab.

**Target:** hold >= 98% and grow raw count. Re-check weekly with feedback%.

---

## 3. Weekly cadence checklist (owner, ~15 min, Sunday)

1. Run `python verify.py` - confirm IN SYNC, no price/fee drift.
2. Watchers sweep: run `python watchers_prep.py` (lists >= 3 watchers + no 7-day sale, with the
   capped offer % + floor per listing) -> Send Offer (section 1 caps). Sunday reminder routine live.
3. Feedback sweep: run `python feedback_prep.py` (lists orders shipped 12 to 60 days ago whose buyer
   has not left feedback, + paste message) -> Request feedback (section 2 copy). Daily reminder live.
4. Cross-link: if any listing description still lacks the "You may also like" block, run
   `python cross_links_apply.py <key> --commit` for ONE listing (rehab: one per day max).
5. Pinterest: post 2 to 3 pins from docs/marketing/pinterest_pins.md, rotate boards (owner account).
6. Note anything odd (a listing with views but zero watchers = title/thumbnail problem, flag for a
   copy/image pass).

---

## 4. Free levers already automated / live (do NOT redo manually)

- **Promoted Listings General @ 12%** - all 14 live listings enrolled (campaign 92119803014).
- **Volume pricing** (buy 2 = 5%, 3+ = 10%) - all 14 enrolled 2026-07-28, via
  volume_pricing_apply.py (promo 1616868090404@EBAY_US).
  GOTCHA: this promo does NOT auto-pick up new listings, and the script used to be create-only,
  so 7 kits sat unenrolled for two days without any warning. Run the dry-run after EVERY new
  listing - it now prints the coverage gap. Same drift class as promoted enrollment: check both.
- **Video** - all 14 carry a video (Seller Hub attach).
- **Pinterest specs** - docs/marketing/pinterest_pins.md (owner posts; a later
  marketing_pins_post.py can push via API once an account is connected).
- **Cross-link blocks** - docs/marketing/cross_link_blocks/ (owner injects via cross_links_apply.py).
- **feedback_prep.py** - detector: lists delivered-ish orders whose buyer has not left feedback yet
  + the paste message. Since 2026-07-28 Claude may drive the send (see guardrails below).
- **watchers_prep.py** - detector: lists listings with >= 3 watchers + no 7-day sale. Since
  2026-07-28 Claude may drive the send (see guardrails below). REWRITTEN 2026-07-28 after both
  of its outputs turned out to be unusable:
  * it now marks multi-variation listings BLOCKED (eBay will not accept an offer on them at all),
    instead of ranking pro-dive first every week as the top candidate;
  * it now prints a MARGIN-CHECKED depth (deepest whole percent keeping every tier >= 6% net)
    instead of only the price cap. The old "max offer 15%" on pro-dive computed to $0.67 net
    (1.4%) complete / $1.11 (3.3%) mask. Math regression-tested against the table below.
  Net effect today: 1 watched listing, 0 sendable. The lever is closed until a single-SKU
  listing accumulates watchers, or pro-dive is split into single-SKU listings.
- **Claude-driven send guardrails** (CLAUDE.md CRITICAL rules is the source of truth): 6% net-margin
  hard floor per tier, per-send chat confirm showing buyer price + net + margin, rehab cadence of
  2-3 listings/day max, detector-flagged listings only. Any guardrail unevaluable -> STOP, hand off.

  Floor was set at 8% then lowered to 6% on 2026-07-28, because 8% blocked the 8% offer the owner
  wanted on pro-dive. Be honest about what that was: the floor got fitted to a decision already made.
  It still does the job that matters (blocks 10% and 15%), but if a future floor change is proposed
  to unblock one specific send, say so out loud rather than quietly re-fitting it again.

  pro-dive (157159947957) reference, fees 13.5% FVF + 12% promoted + $0.40:

  | disc | Complete $57.99 (landed 35.65) | Mask $39.99 (landed 23.81) |
  |------|-------------------------------|----------------------------|
  |   0% | $7.15 / 12.3%                 | $5.58 / 14.0%              |
  |   5% | $4.99 /  9.1%                 | $4.09 / 10.8%              |
  |   6% | $4.56 /  8.4%                 | $3.79 / 10.1%              |
  |   8% | $3.70 /  6.9%                 | $3.20 /  8.7%              |
  |  10% | $2.83 /  5.4%                 | $2.60 /  7.2%              |
  |  15% | $0.67 /  1.4%                 | $1.11 /  3.3%              |

  Root problem is not the floor: pro-dive only makes 12.3% at full price, so it has almost no
  discount room. Landed $35.65 on a $57.99 kit is the thing to fix.
- **Remote reminder routines** (CCR cloud, reminder-only, cannot run the scans): feedback-request
  daily 8am, crosslink-daily 9am, watchers-offer Sunday 8am. They nudge; owner runs the local script
  + clicks. Manage at claude.ai/code/routines.

## 5. What stays OWNER-only (never automate)

Replying to buyers, posting to Pinterest, revising a live description, any price change, any
purchase/reorder, any publish/republish. Claude drafts and reminds; owner clicks.

CHANGED 2026-07-28 (owner-authorized): sending watcher offers and requesting feedback moved OUT of
this list. Claude may drive those two under the CLAUDE.md guardrails. Everything above is unchanged
and still owner-only. Note the per-send chat confirm is Claude's own baseline for buyer-facing sends
and cannot be pre-authorized away in a file - each send gets its own explicit go.
