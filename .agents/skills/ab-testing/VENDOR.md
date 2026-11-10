# Vendored skill: ab-testing (from coreyhaines31/marketingskills)

This folder is third-party material copied into wavebreak8, not code written for this store.

- Source: https://github.com/coreyhaines31/marketingskills
- Commit: 5b2c0007766c6a1cf1d53fd8fc73e979e0821022
- Vendored: 2026-09-17
- License: MIT (Copyright (c) 2025 Corey Haines). See LICENSE, kept verbatim as the license
  requires.

## What is here, and what is deliberately absent

| local path | upstream path |
|---|---|
| `SKILL.md` | `skills/ab-testing/SKILL.md` |
| `references/sample-size-guide.md` | `skills/ab-testing/references/sample-size-guide.md` |
| `references/test-templates.md` | `skills/ab-testing/references/test-templates.md` |
| `LICENSE` | `LICENSE` |

All four are byte-identical to the pinned commit, verified by sha256 on 2026-09-17.

**THIS IS ONE SKILL OUT OF FIFTY.** The source repo is a general marketing library (2.2 MB of
markdown across 50 skills: ad-creative, cold-email, revops, paywalls, signup, aso, and so on).
Everything else was declined, and `docs/vendor.md` records why. `evals/evals.json` was left out
because it is upstream's own test harness for the skill, not something this repo consumes.

## Why this one, and it is not a judgement call

**The sample-size guide would have stopped the promoted-bid A/B before it ran, and this repo
paid six weeks for not having it.** The store ran a 5-listing 12%-vs-25% bid test from
2026-08-03, read it at day 24, and closed it INCONCLUSIVE. The root CLAUDE.md carries the
lesson as prose ("DO NOT RUN A 5-LISTING A/B ON 2 TO 7 IMPRESSIONS PER LISTING PER DAY"). The
guide carries it as arithmetic:

- Detecting a 50% lift on a 1% baseline needs **16,000 per variant**. Detecting a 100% lift
  (1% to 2%) needs **4,200 per variant**.
- The store's 15 non-pro-dive kits convert impressions to views at **0.67%**, which is BELOW
  that 1% row, so the required sample is larger still.
- The A/B's arms actually received **243 and 190 impressions** over 24 days.

**The arms were roughly an order of magnitude too small to detect even a doubling of the rate
they were measuring**, and the outcome metric came back 0 views against 3. No design fix could
have saved that test; only not running it could.

## The immediate use, which is the 2026-10-16 read

The read that decides this store's direction is the same shape of measurement, and the guide is
what says what it can carry. The 14 kits took **2,356 impressions in the 30 days to 09-14** and
0 clicks. At that base:

- A move to roughly **1% CTR** (about 24 clicks) is detectable.
- A move to a few tenths of a percent is NOT, and no amount of staring at it will reveal one.

That is why the read's primary metric is clicks and not views, and why CLAUDE.md says to be
honest about the weak point rather than to upgrade an ambiguous result into a positive one. Use
this guide before proposing the NEXT test, not after it fails.

## Two things to know before reading these files

1. **The skill looks for a product-marketing context file that does not exist here.** Its
   "Initial Assessment" step checks for `.agents/product-marketing.md`,
   `.claude/product-marketing.md`, or the legacy `product-marketing-context.md`. None of those
   is in this repo and none should be created for it. The step is written as "if it exists, read
   it", so it no-ops. If a future session ever invents one of those files to satisfy a vendored
   skill, that is the trap.
2. **The upstream prose uses em dashes, and the root `CLAUDE.md` forbids them in any output.**
   Same situation as the vendored `icm-architect` and `ponytail`: these are vendored INPUT that
   Claude reads, not output Claude produces. Editing them would break byte-identity with
   upstream for a cosmetic reason. **The no-em-dash rule still binds everything Claude writes.**

## Precedence, and what it may touch

**The root `CLAUDE.md` wins, always.** This skill teaches how to DESIGN a test; it does not
authorize running one. The rehab velocity cap, the per-action confirm, the 6% offers floor and
the `--commit` rules all still bind, and a statistically valid test is not a reason to skip a
confirm.

**Safety: methodology only.** No credentials, no network calls of its own, no scripts, no write
path to the live store. It is unrelated to the `--commit` autonomy rules and does not extend
them. One external URL appears in it (an online sample-size calculator); nothing here fetches it.

To refresh: re-clone the source at a new pin, copy the four files over the top, re-run the
sha256 check, and update the commit line above. Do not hand-patch individual lines, because that
is what makes the next refresh a merge. **Do NOT "refresh" by vendoring the other 49 skills**:
read `docs/vendor.md` first, because that decision was made on purpose.
