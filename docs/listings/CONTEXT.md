# docs/listings/

**What this folder holds:** everything true about the live listings that is too long to sit
in the root `CLAUDE.md`. Moved here VERBATIM on 2026-09-22. Nothing was rewritten.

| File | What it is |
|---|---|
| `KITS.md` | The per-kit blocks. One per listing: ItemID, offer ids, category leaf, SKU, group key, BOM, guarantee brand, margin note and the copy bans |
| `shared-state.md` | State shared across ALL listings: the promoted campaign, volume pricing, and the full video account |

**INPUTS.** `listings.json` for live price, landed, fees and promoted bid. `fulfillment.json`
for reorder detail. This folder is PROSE and those two are the registries, so where they
disagree **the registry wins and this folder is stale.**

**READ A KIT'S BLOCK BEFORE CHANGING ITS COPY, PRICE OR GALLERY.** Several carry bans that
exist because a specific overclaim was caught and costed: ski-kit may never say "padded",
fishing-tool-kit ships 4 pieces and the count may never grow, scuba-mesh may not claim XXL
or a shoulder strap. On an account whose only two lifetime negatives are for cancellation
and non-delivery, one overclaim-driven return costs more than the sale it wins.

**WHAT A HUMAN CHECKS.** That the ad count in `shared-state.md` was counted LIVE rather than
copied forward. It has drifted every time a listing ended, because ending a listing
auto-removes its ad with no script in this repo running.
