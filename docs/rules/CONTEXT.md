# docs/rules/

The full text and evidence behind each one-line rule in the root `CLAUDE.md`. **Before any write to
the live store, read `every-write.md`, then the one file for that action.** Nothing else here needs
reading for that write. This split exists so a publish reads about a fifth of what the single
`docs/rules.md` cost (efficiency item 1, owner go 2026-09-24).

| Action | Read |
|---|---|
| Any write at all | `every-write.md` |
| Publish, republish, end or replace a listing | `publish.md` (and `price-promo.md` for its volume pricing or bid) |
| Change a price, a promoted bid, an ad or volume pricing | `price-promo.md` |
| Plan a purchase or reorder (paying is the owner's) | `purchase.md` |
| Reply to a buyer | `buyer-reply.md` |
| Offer to watchers, or a feedback request | `growth-send.md` |
| A `--commit` was denied, or an endpoint is new from a cloud session | `cloud-writes.md` |

**Some text here is historical and kept for its evidence.** The 2026-08-04 autonomy expansion was
time-boxed to about 2026-09-15. What may run without a per-action yes is now the charter's dials
(`python charter.py`), enforced in `autonomy.authorize()`. Where this text and the charter disagree
about what needs a yes, the charter is the live rule.

Every line came from `docs/rules.md` unchanged; each block is headed by the line range it came
from, and the ranges cover that file's rules exactly once, in order. Since 2026-10-18 (owner "yes
3") passages proven no longer true are trimmed, keeping every caveat that is still true
(`docs/writing.md`); never shorten it for readability.
