# Vendored skill set: ponytail

This folder is third-party material copied into wavebreak8, not code written for this store.

- Source: https://github.com/DietrichGebert/ponytail
- Commit: e3ba2aa6f1e6f0bc4d69eb09c9f0d0a93af56156 ("chore: release v4.10.0", 2026-09-14)
- Version: 4.10.0
- Vendored: 2026-09-17
- License: MIT (Copyright (c) 2026 DietrichGebert). See LICENSE, kept verbatim as the license
  requires.

## What is here

Four skills plus one license. Every `SKILL.md` is byte-identical to upstream at the pinned commit,
verified by sha256 on 2026-09-17.

| local path | upstream path | what it does |
|---|---|---|
| `ponytail/SKILL.md` | `skills/ponytail/SKILL.md` | the ladder, the rules, the intensity table |
| `ponytail-review/SKILL.md` | `skills/ponytail-review/SKILL.md` | over-engineering review of ONE diff |
| `ponytail-audit/SKILL.md` | `skills/ponytail-audit/SKILL.md` | the same, whole tree, one-shot report |
| `ponytail-debt/SKILL.md` | `skills/ponytail-debt/SKILL.md` | harvests `ponytail:` comments into a ledger |
| `ponytail/LICENSE` | `LICENSE` | MIT, one copy covering the whole set |

`LICENSE` and this `VENDOR.md` live in `ponytail/` and cover the three sibling folders, which is why
those hold only their own `SKILL.md`.

## What was deliberately LEFT OUT, and why

- **`hooks/` (11 files of JavaScript enforcement).** This is the layer that makes ponytail persist
  across responses and that implements the `lite` / `full` / `ultra` modes. Installing it means
  registering hooks in `.claude/settings.json`, and **that file holds this store's `autoMode.allow`
  `--commit` authorization.** An edit to it has already been denied by the classifier as
  `[Self-Modification]`, correctly, and that denial is not something to route around. **So these
  skills arrive advisory, not enforced.**
- **`ponytail-help/SKILL.md` and `ponytail-gain/SKILL.md`.** One is a command card, the other a
  benchmark scoreboard. Both describe ponytail itself instead of doing work on this codebase. `help`
  in particular documents the mode switching that the missing hooks provide, so it would document a
  feature we do not have.
- **`commands/*.toml`, the per-harness plugin manifests, `ponytail-mcp/`, `examples/`, `tests/` and
  the translations.** Install surface for other harnesses. Nothing in them is read by a skill.

To refresh: re-clone the source, copy the five files in the table over the top, re-run the sha256
check, and update the commit line above. Do not hand-patch individual lines, because that is what
makes the next refresh a merge.

## Three things to know before reading these files

1. **Precedence: the root `CLAUDE.md` wins, always.** The ladder says to delete, simplify and write
   the shortest diff. This repo also carries hard guards that are NOT over-engineering and must not
   be optimized away: dry-run-first, the `guard_copy()` bans (for example the fishing kit's "no
   padded piece count"), the 6% offers floor, the per-action confirm, and every verifier. ponytail's
   own "When NOT to be lazy" section agrees, naming input validation, error handling that prevents
   data loss, security, and anything explicitly requested. Read the two together and let this repo's
   guards go first.
2. **The upstream prose uses em dashes, and the root `CLAUDE.md` forbids them in any output.** Same
   situation as the vendored `icm-architect`: these files are vendored INPUT that Claude reads, not
   output Claude produces. Editing them would break byte-identity with upstream for a cosmetic
   reason. **The no-em-dash rule still binds everything Claude writes.**
3. **Do not quote the benchmark as a promise.** Upstream's headline figures (about 54% less code,
   up to 94% on over-built tasks, about 20% cheaper) were measured on a different codebase **with the
   hooks installed**. We took the markdown only.

## Why it was installed

Skills under `.claude/skills/` are auto-discovered, so no `.claude/settings.json` change was needed
and none was made. The case for it here is this repo's most documented failure: work that gets built
and should never have been built. 21 kit specs behind 16 live kits. Fourteen kits sharing one
banner-hero treatment while accumulating 2,356 impressions and 0 clicks. A title rewrite that moved
86 impressions to 61 with the view count still 0. A five-listing A/B run at 2 to 7 impressions per
listing per day. Each of those is the ladder failing at rung 1 or rung 2.

**Safety: this is a methodology skill and nothing more.** No eBay credentials, no network calls, no
scripts, no write path to the live store. It is unrelated to the `--commit` autonomy rules in the
root `CLAUDE.md` and does not extend them. `docs/vendor.md` is the register of everything vendored
and everything considered and declined.
