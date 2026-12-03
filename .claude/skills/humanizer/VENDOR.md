# Vendored skill: humanizer (from blader/humanizer)

This folder is third-party material copied into wavebreak8, not code written for this store.

- Source: https://github.com/blader/humanizer
- Commit: a32f24407364c74c812b43c15926d638bee1e072 (2026-11-19, skill version 4.0.0; the upstream
  head when cloned on 2026-12-03)
- Vendored: 2026-12-03, owner yes in chat ("yes"), after the verdict on `lukegarvai`'s carousel of
  30 Claude add-ons (`docs/instagram-saves.md`, the 2026-12-03 section).
- License: MIT (Copyright (c) 2025 Siqi Chen). See LICENSE, kept verbatim as the license requires.

## What is here, and what is deliberately absent

| local path | upstream path |
|---|---|
| `SKILL.md` | `SKILL.md` |
| `LICENSE` | `LICENSE` |

Both are byte-identical to the pinned commit, verified by sha256 on 2026-12-03 (`SKILL.md`
e32d1aa5..., `LICENSE` caa1be9c...). `SKILL.md` was read in full before it was copied.

**Left out on purpose:**
- `scripts/validate-package.py` and `.github/`: the upstream repository's own checks. Runtime,
  which the bar in `docs/vendor.md` excludes, and not part of the skill.
- `.claude-plugin/`, `.cursor-plugin/`, `package.json`, `agents/openai.yaml`, `AGENTS.md`: install
  settings for plugin stores and other companies' agent apps.
- `README.md` and `CHANGELOG.md`: the repository's front page and history, not part of the skill.

## Why this one

A checklist of the tells that make text read as written by AI (not X but Y, one-line closers,
forced threes, dashes, sales words, chatbot leftovers, re-explaining what the reader knows), each
with a before and after. Use it on Up Again captions and Facebook Page posts before they go out,
and on buyer mail. Its dash rule (section 8) agrees with this repo's.

## Things to know before reading this file

1. **The root `CLAUDE.md` and `docs/writing.md` win where they differ.** The writing standard
   governs what Claude writes; this skill is one check inside it.
2. **It adds no fact.** Its step 2 says to add "a specific detail you know to be true". Here that
   detail must come from the brand's brief or the product's record
   (`experts/brands/up-again/`, `product data/products/<key>.json`, `docs/listings/KITS.md`),
   never from memory or a guess.
3. **Reel openings and on-screen words belong to `Skill(hooksmith)`.** Short punchy fragments
   are a hook's form; this skill's section 2 would flatten them. Use humanizer on caption bodies,
   posts and mail, not on the first line a viewer sees.
4. **Not for this repo's evidence files.** Do not run its file mode on `docs/` unless the owner
   asks. Those files are dense and dated on purpose (`docs/writing.md`, scope).
5. **Section 22 is about text that stands alone.** In chat with the owner, a question that asks
   for a yes is required by the rules, not chatbot residue.
6. **It widens no dial.** Posting and replying stay as the charter sets them.

## Precedence, and what it may touch

**The root `CLAUDE.md` and the charter win, always.** This skill is methodology: no credentials,
no scripts, no network calls, no write path to Meta, Instagram or eBay. It extends no `--commit`
rule.

To refresh: re-clone the source at a new pin, copy the two files over the top, re-run the sha256
check, read every changed line against the points above, and update the commit line. Do not
hand-patch individual lines.
