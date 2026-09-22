# PROPOSAL: restructure the root CLAUDE.md. PLAN ONLY, NOTHING HAS MOVED.

Status: awaiting owner approval. No file has been created, moved or edited by this plan.
Method: ICM Restructure mode (Van Clief and McDermott, arXiv:2603.16021), vendored here as
`.claude/skills/icm-architect`. Steps 1 to 5 are done below. Step 6 (migrate) needs the go.
Written 2026-09-22.

## 1. Inventory

Root `CLAUDE.md` is **2,044 lines, about 45,000 tokens**, auto-loaded in full every session.
23 top-level sections. The five largest hold 62% of the file:

| lines | section |
|---|---|
| 423 | Live listings |
| 308 | CRITICAL rules |
| 196 | New-session bootstrap |
| 147 | Running from a CLOUD session |
| 134 | Fulfillment / reorder |

**The shelf already exists.** `docs/` holds 12 markdown files (3,440 lines) plus a full ICM
system map under `docs/map/` with its own CONTEXT.md, schema and templates. So this is not
"build an ICM". The ICM was built on 2026-08-16 and the entry file was never emptied into it.
That is the single finding that makes this a low-risk change rather than a redesign.

## 2. The hidden form

Already correct and unchanged by this proposal: an **umbrella**. One reference layer
(`docs/`, `brand.py`, the registries) under several pipelines (build a kit, fulfil an order,
scout a lane, run a growth send). The repeating unit is a LISTING. Work enters as a lane
decision and leaves as a published listing or a shipped order.

## 3. Classification, all 23 sections

**CATALOG, stays hot.** Identity and routing. This is what an entry file is for.

| section | lines | action |
|---|---|---|
| What this is | 5 | keep verbatim |
| Navigation map | 128 | keep verbatim. This is the routing table, the core of the method |
| New-session bootstrap | 196 | KEEP the commands and exit codes (~35 lines). Move the fee-model correction, the verify.py field-by-field history and the coverage_audit narrative to `docs/` |

**CONTRACT, stays hot.** Rules that bind behaviour. Their own heading says "always inline".

| section | lines | action |
|---|---|---|
| CRITICAL rules | 308 | KEEP every RULE. Move the HISTORY behind each rule (the July build-out counter-evidence, the A/B revert story, the settings-change retest) to `docs/decisions/`. Rules stay, the archaeology moves. Target ~120 hot lines |
| Clear writing standard | 67 | keep verbatim. Governs every output including this reply |
| WHAT TO DO WITH ALL OF IT (the freeze) | 34 | keep verbatim. Live until 2026-10-16 |
| UNATTENDED OPERATION | 50 | compress to ~10. `docs/autonomy.md` (239 lines) already holds the detail |

**FACTORY, moves to `docs/`.** Stable reference, read when the matching work happens.

| section | lines | destination |
|---|---|---|
| Live listings | 423 | `docs/listings/<kit>.md`, one card per kit. Hot file keeps a compact ID table |
| Running from a CLOUD session | 147 | `docs/environments.md` |
| iPad / desktop | 58 | `docs/environments.md` |
| Fulfillment / reorder | 134 | order flow stays hot (~20). Supplier audit history to `docs/fulfillment-history.md` |
| JEV pilot | 99 | `docs/jev.md` |
| Aspect trap | 39 | `docs/ebay-api.md` (exists) |
| Browse works | 19 | `docs/ebay-api.md` |
| Two Seller-Hub flows | 36 | `docs/ebay-api.md` |
| FEEDBACK REQUESTS have no API | 9 | `docs/ebay-api.md` |
| Environment essentials | 46 | `docs/environments.md` |

**PRODUCT, moves to `docs/`.** Dated findings. True when measured, and evidence rather than rules.

| section | lines | destination |
|---|---|---|
| PROMOTED LISTINGS REPORT | 85 | `docs/traffic.md` |
| BUNDLE THESIS FAILED | 39 | `docs/strategy.md` (exists) |
| DELIVERY ESTIMATE cut | 48 | `docs/strategy.md` |
| Account standing | 43 | `docs/account-standing.md`. Hot file keeps the 3-line current state |
| FEEDBACK BADGE deadline | 26 | `docs/account-standing.md`. Hot file keeps the deadline and the date |
| CONTAINER CLOCK LIES | 17 | keep hot. Small, and it applies to any session that stamps a date |

**DEAD: none.** No section is superseded or duplicated. Nothing is proposed for `_archive/`
and nothing is deleted. Every word survives at a new address.

## 4. Reference integrity (the move-safety gate)

- **92 files reference `CLAUDE.md`** across `.py`, `.json` and `.md`.
- **Zero reference it by line number, section anchor or heading.** Every referrer cites it as
  prose ("CLAUDE.md says X", "CLAUDE.md's floor").
- **No code parses it.** `selfcheck.py:231` only tests that a `CLAUDE.md` or `CONTEXT.md`
  EXISTS in a folder. Nothing reads its contents.
- Most prose citations point at the CRITICAL rules and the margin floors, **which stay hot**.
- Case-folded collision check: no proposed destination collides with an existing file under
  case folding. `docs/listings/` and `docs/decisions/` are new directories.

**Conclusion: no referrer breaks.** The only real risk is a prose citation becoming harder to
find, mitigated by leaving a one-line pointer with a path at every section that moves.

## 5. Target

Root `CLAUDE.md`, roughly **350 to 420 lines** from 2,044, about an 80% cut in what loads
every session. Nothing deleted.

**DEVIATION FROM THE METHOD, STATED OPENLY.** ICM invariant 2 targets an entry file under ~60
lines that routes and holds no content. This proposal deliberately misses that by 5x, because
this entry file also carries SAFETY rules whose own heading reads "always inline": the margin
floors, the velocity cap, the honesty bar, the per-action confirm. Moving a safety rule one
hop away from the file that always loads is exactly the failure this repo keeps paying for.
The method's own guardrail ("don't over-structure") and its walk test are the real gates, and
both pass at 400 lines. A 60-line version would pass the invariant and fail the store.

## 6. Walk test, to be run AFTER migration and reported before the change is committed

- Cold open: can an agent answer "where am I" and "where do I go for task X" from the entry
  file plus at most two reads?
- Does every reference that resolved before the move still resolve?
- Is any fact stored in two places? One home, link from the other.
- Token check on entry file plus one contract plus its inputs.

## What this proposal does NOT do

- Does not touch `docs/map/`, which is already ICM-conformant.
- Does not resolve the ctr_scout vs competitor_scout lane drift. Separate open question.
- Does not change a single rule, threshold, price, ID or date. Addresses only.
