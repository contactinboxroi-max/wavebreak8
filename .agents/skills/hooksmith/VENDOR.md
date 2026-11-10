# Vendored skill: hooksmith (from arhamhi/hooksmith)

This folder is third-party material copied into wavebreak8, not code written for this store.

- Source: https://github.com/arhamhi/hooksmith
- Commit: 1a1c13c313fe7c314233fccb2aa6bd2e8564373e (2026-06-10, skill version 0.2.0; still the
  upstream head when read on 2026-10-03)
- Vendored: 2026-10-03, owner yes in chat ("Yes I want them"), after a search for skills that
  bring more and warmer leads. It pairs with the vidIQ connector the owner is weighing for goal 7.
- License: MIT (Copyright (c) 2026 Hooksmith contributors). See LICENSE, kept verbatim as the
  license requires.

## What is here, and what is deliberately absent

| local path | upstream path |
|---|---|
| `SKILL.md` | `skills/hooksmith/SKILL.md` |
| `references/hook-frameworks.md` | `skills/hooksmith/references/hook-frameworks.md` |
| `references/hook-families.md` | `skills/hooksmith/references/hook-families.md` |
| `references/text-hook-templates.md` | `skills/hooksmith/references/text-hook-templates.md` |
| `references/anti-patterns.md` | `skills/hooksmith/references/anti-patterns.md` |
| `references/examples.md` | `skills/hooksmith/references/examples.md` |
| `references/command-generate.md` | `skills/hooksmith/references/command-generate.md` |
| `references/command-audit.md` | `skills/hooksmith/references/command-audit.md` |
| `references/command-rewrite.md` | `skills/hooksmith/references/command-rewrite.md` |
| `references/command-rehook.md` | `skills/hooksmith/references/command-rehook.md` |
| `references/command-identity.md` | `skills/hooksmith/references/command-identity.md` |
| `references/command-caption.md` | `skills/hooksmith/references/command-caption.md` |
| `LICENSE` | `LICENSE` |

All thirteen are byte-identical to the pinned commit, verified by sha256 on 2026-10-03.

**Left out on purpose:**
- `skills/hooksmith/scripts/load-context.mjs`: a Node script. It reads local files only and makes
  no network call, but it is runtime, which the bar in `docs/vendor.md` excludes. `SKILL.md`
  says to run it "when available", so its absence is handled.
- `skills/hooksmith/agents/openai.yaml` and `skills/teach-hooksmith/agents/openai.yaml`: display
  settings for another company's agent app.
- `skills/teach-hooksmith/`: a second skill whose only job is writing `HOOKS.md`. `hooksmith
  init` does the same, and a second skill description would load into every session.
- `README.md` and `examples/`: the repository's front page and case studies, not part of the
  skill. The examples the skill uses are in `references/examples.md`, which is here.

## Why this one now

Charter goal 7 puts Reels first, and the opening seconds decide whether a viewer stays long
enough to care about the product. Hooksmith builds the opening as one system: the on-screen
text, a spoken line where there is one, an open question, a second hook inside the first 3 to 10
seconds, and the payoff. It also scores weak openings on a 50-point rubric and writes caption
hooks. Use it with `docs/marketing/meta.md` and the vendored `social` skill; `meta.md` wins
where they differ.

## Things to know before reading these files

1. **The honesty bar beats every hook.** Its own anti-patterns forbid invented views, results,
   tests and timelines. Here that is the floor: no hook, on-screen text or caption may claim
   anything the product's record (`product data/products/<key>.json` or its block in
   `docs/listings/KITS.md`) does not show. The "Achievement" and "Experience" families need a
   true result or a real test, which most products here do not have.
2. **No comment prompt may promise a message or a link by message.** Its examples ("Comment HOOK
   and I will send the checklist") assume someone sends that message. Nothing in this store sends
   private messages to commenters, and replying to comments is the `COMMENT_REPLY` dial in the
   charter. Until the owner sets a rule for private replies, a caption may invite a comment or a
   save, nothing more.
3. **Its numbers and examples are upstream's** ("Fix low hook rate in 23 seconds", "4x
   stronger"), shown as patterns. They are not this store's results. Read results from Meta's own
   statistics (goal 7).
4. **Most of this store's Reels have no face and no voice.** The formats are set by charter goal
   7. The on-screen text and the caption carry the hook; the spoken hook and the identity stack
   apply only if the owner adds a voice. Templates written for a person ("Come behind the scenes
   doing...", "If I started [your profession] from scratch...") do not fit a product account.
5. **Do not create `HOOKS.md` at the repo root.** `init` writes one at "the current project or
   content root". The store's context already lives in `docs/marketing/meta.md`, `docs/brand.md`
   and each product's record. If the owner wants a `HOOKS.md`, it goes in `docs/marketing/` on
   the owner's say.
6. **It widens no dial.** Posting is the `SOCIAL_POST` dial and replies are `COMMENT_REPLY`, both
   as the charter sets them; no paid boosting (goal 7).

## Precedence, and what it may touch

**The root `CLAUDE.md` and the charter win, always.** This skill is methodology: no credentials,
no scripts (the one upstream script is left out), no network calls, no write path to Meta,
Pinterest or eBay. It extends no `--commit` rule.

To refresh: re-clone the source at a new pin, copy the thirteen files over the top, re-run the
sha256 check, re-read every changed file against the points above, and update the commit line.
Do not hand-patch individual lines.
