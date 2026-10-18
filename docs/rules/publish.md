# Rules: publish, republish, end or replace a listing

Read `every-write.md` first. For volume pricing or a bid after publishing, also `price-promo.md`.

<!-- Split out of docs/rules.md on 2026-09-24 (efficiency item 1, owner go), VERBATIM. Lines keep their original indentation: a line that starts inside a list belonged to the rule named in the note above it. docs/rules.md was itself moved verbatim out of the root CLAUDE.md the same day. -->

<!-- docs/rules.md lines 68-71 -->
Guardrail 1 of the EXPANDED AUTONOMY rule in `every-write.md`:
  1. **Publish/republish** - one listing at a time; new listings at most the charter's
     `new_listings_per_day` (5), approved in one reply (NEW_LISTING) and published one at a time; an
     end or republish is LISTING (ask). Show the listing, price, margin, and exactly what changed
     before asking for the go.

<!-- docs/rules.md lines 190-192 -->
- **PROMOTE every new/replaced listing.** `products.py build --commit` adds the ad at the card's
  rate right after publishing (one yes covers both, owner 2026-10-01), into the existing
  COST_PER_SALE campaign 92119803014. If that step fails it prints `python promoted_apply.py <key>
  --commit` (bid from listings.json promotedPct, auto-skips already-advertised), which runs only
  when the charter's PROMO dial allows it.

<!-- docs/rules.md lines 315-322 -->
From the PROMOTE rule: ending or replacing a listing.
  **ENDING a listing AUTO-REMOVES its ad. Do NOT run `unpromote.py` when replacing a listing.**
  Confirmed 2026-08-02: v3's ad was already gone from the campaign before anything was run. Running
  it anyway caused a NEAR-MISS: `unpromote.py "beach-dry-set-v3" --commit` silently IGNORED the
  positional name and fell through to DEFAULT_ITEM, targeting the **NECK FAN 156815585795** instead.
  It was a no-op only by luck (that ad had already been removed on 2026-07-29); with any other name
  it would have deleted an ad nobody asked to touch. FIXED the same day: a positional is now
  resolved against listings.json and an unresolvable argument is a hard exit, never a fallback to
  the default. The default applies ONLY when no target argument is given at all.
