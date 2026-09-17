# Vendored third-party tooling

What third-party agent tooling is copied into this repo, what each set is allowed to touch, and what
was considered and refused. Read this before adding another one.

Vendored sets live under `.claude/skills/` and are **auto-discovered**: every session sees every
skill in that folder with no `.claude/settings.json` change. That is convenient, and it is also the
risk. Anything dropped there becomes instructions a future session may follow, so the bar for adding
is: markdown only (no runtime), no credentials, no network call, and no path to the live store.

## Installed

| Skill set | Source | Pin | License | Touches |
|---|---|---|---|---|
| `icm-architect` | github.com/RinDig/icm-architect | `e16cafe6` (2026-08-25) | MIT | folder structure and markdown contracts only |
| `ponytail`, `ponytail-review`, `ponytail-audit`, `ponytail-debt` | github.com/DietrichGebert/ponytail | `e3ba2aa6` (v4.10.0, 2026-09-14) | MIT | code shape and code review only |

**Neither set can reach the live store.** Both are methodology. Neither has credentials, network
access, a script, or a write path. Neither extends the `--commit` autonomy rules in the root
`CLAUDE.md`.

Each set has a `VENDOR.md` beside it carrying the full record: what was copied, what was deliberately
left out and why, the precedence rule, and the refresh procedure. The table above is a routing aid.
The `VENDOR.md` is the authority.

**Both sets keep upstream bytes untouched**, which means they contain em dashes that this repo's root
`CLAUDE.md` forbids in output. That is intentional. They are vendored input, not output. The rule
still binds everything Claude writes, including anything generated with their help.

## Considered and declined

Recorded so the decision is not re-litigated blind, and so a future session does not read an absence
as an oversight. Each has a revisit trigger.

### `666ghj/MiroFish` (declined 2026-09-17)

A swarm-intelligence prediction service. About 16 MB, AGPL-3.0, Flask plus `zep-cloud`, `camel-ai`,
`camel-oasis` and `openai`, and it hard-requires `ZEP_API_KEY` plus `LLM_API_KEY` (default provider
DashScope/qwen). It is a standalone application, not a library and not a skill, so there is no
"implement it here" that is not "run a second product alongside the store".

Declined for two independent reasons. Either alone is sufficient.

1. **Licence.** AGPL-3.0 is viral copyleft. This repo's method is auditable, owned-outright evidence.
   Placing AGPL code in it is a deliberate licensing decision, not a side effect of wanting the
   capability.
2. **Method.** Its output is a narrative prediction report from a simulated agent swarm. This repo's
   epistemics were built by repeatedly rejecting that shape of signal: "BE STRICT ABOUT WHAT IS NOT
   PROVEN", "a verifier that flaps is worse than one that is merely wrong", and `lane_screen.py`,
   whose entire value is a MEASURED sold-share rather than a plausible story. An LLM oracle would
   manufacture confident, unattributable signal in the middle of a freeze whose whole point is that
   the next read be attributable.

Its other selling point, a knowledge graph over your own material, is already done here offline and
better: `docs/map/` (19 nouns and a change-impact index, built 2026-08-16 with `icm-architect`).

**Revisit if all three hold:** the $313/month ceiling in `docs/competitor-research.md` has been
cleared and there is spare budget; a lane decision genuinely turns on a forward-looking question no
measured read can answer; and the owner has made the AGPL call explicitly. All three, not any one.

### `Alishahryar1/free-claude-code` (declined 2026-09-17)

An API proxy that runs Claude Code / Codex / Cline class harnesses against a catalog of free and paid
providers. About 13 MB, 900 tree entries, 418 files under `src/`, 313 tests, plus a 1.6 MB tiktoken
blob.

Declined because there is nothing in it to consume. It contains **zero** agent-consumable artifacts:
no rules, no skills, no instruction files. Its only "subagent" hit is a transcript module. Its value
(multi-harness routing, provider fallback, terminal-output filtering) lives inside its own proxy
request path and is obtained by INSTALLING AND RUNNING it, not by copying files into a repo.

Two further reasons. It targets harnesses this repo does not currently use: the store's scheduled
routines are claude.ai routines, and this editing surface is VS Code Copilot. And it arrives with its
own credential and provider-terms surface, which is not a thing to pull into a repo whose `CLAUDE.md`
already spends paragraphs on credential handling.

**Revisit if** the owner decides to move the store's routine sessions to a different harness for cost
reasons. That is an environment decision taken outside this repo and on the owner's own machine. If
it happens, it does not become repo content.

## Adding a new vendored set

1. Prefer a set that is markdown only. If it ships runtime code, hooks or a plugin manifest, vendor
   the prose and leave the runtime behind, or decline the set.
2. Pin a commit SHA. Never a branch.
3. Keep files byte-identical, and verify with sha256 against the pinned commit rather than by eye.
4. Write a `VENDOR.md` beside it: source, pin, date, licence, what was copied, what was deliberately
   left out and why, the precedence rule, and what it can touch.
5. Add a row to the table above and one nav-map line in the root `CLAUDE.md`.
6. **Never edit `.claude/settings.json` to install one of these.** If a set needs a settings change,
   that change belongs to the owner.
