# Vendored skill: icm-architect

This folder is a third-party skill copied into wavebreak8, not code written for this store.

- Source: https://github.com/RinDig/icm-architect
- Commit: e16cafe6a664dcf6d787a726b452adba77d913f4 ("Take the field-tested restructure fixes; leave the invariants alone", 2026-08-25)
- Vendored: 2026-08-16, refreshed 2026-09-17
- License: MIT (Copyright (c) 2026 Jake Van Clief). See LICENSE, which is kept verbatim as the license requires.
- Method paper cited by the skill: Interpretable Context Methodology (Van Clief and McDermott, arXiv:2603.16021)

## What is here

`SKILL.md`, `references/` (4 files) and `assets/templates/` (8 files) are **byte-identical to
upstream**, verified by sha256 on 2026-09-17. Only this VENDOR.md is local. Upstream's own README.md
was left out because it is install instructions for the standalone repo and would only confuse an
already-installed skill.

To refresh: re-clone the source, copy `SKILL.md`, `LICENSE`, `references/` and
`assets/templates/` over the top, re-run the sha256 check, and update the commit line above. Do not
hand-patch individual lines, because that is what makes the next refresh a merge.

## What the 2026-09-17 refresh changed

Vendored the upstream commit after `b20fb45` (2026-08-25). Not cosmetic. Six files changed and one
was added:

- **`SKILL.md` gained a new Restructure step 4, "Verify reference integrity before proposing."** The
  steps after it renumber. Before any file is proposed for a move, and especially before a
  `Dead -> _archive/` move, the method now requires enumerating what points at it: in-vault, sibling
  `../` paths, symlinks, and referrers outside the workspace (other repos, configs, scheduled jobs
  that hardcode a path). Apparent disuse is explicitly declared NOT proof of safety. A file with a
  live referrer is held, or moved only if every referrer is updated in the same change.
- **`SKILL.md` step 6 became "Migrate, copy, verify, then remove."** It adds a case-folded
  destination check (on Windows and macOS `CLAUDE.md` can silently overwrite an existing
  `context.md`, and a file-inventory map will not show the collision), then copy, hash-verify
  against the source, and only then remove. No more move-and-hope.
- **New `references/reference-integrity.md`** (1890 bytes), the move-safety gate in full.
- **`references/system-map.md`** gained the reverse walk: does every reference that existed before a
  move still resolve.
- **Four template one-liners** (CONTEXT, node, process, stage-CONTEXT) fix real drift, including a
  placeholder artifact that would have counted as stage completion.

This matters here because the store repo is 300+ scripts and a set of navigation documents that point
at each other, so "apparent disuse is not proof of safety" is a rule this tree has already paid for.


## Two things to know before reading the skill files

1. **The upstream prose uses em dashes and this repo's CLAUDE.md forbids them in any output.**
   That is not a contradiction to fix by editing these files. They are vendored input that Claude
   reads, not output Claude produces. Editing them would break byte-identity with upstream for a
   cosmetic reason. **The no-em-dash rule still binds everything Claude writes**, including any
   workspace this skill scaffolds. Do not let the punctuation in the method leak into output built
   from it.
2. **`assets/templates/CLAUDE.md` is a blank starter, not instructions for this repo.** It is a
   template whose body is placeholder text about a generic `stages/` pipeline that does not exist
   here. The only authoritative CLAUDE.md for this store is the one at the repository root. If a
   future session ever surfaces the template's content as project instructions, that is the trap,
   and the root file wins.

## Why it was installed

`Skill(icm-architect)` is now available in any session in this repo (skills under
`.claude/skills/` are auto-discovered, so no `.claude/settings.json` change was needed). It is a
methodology skill: it produces folder structures and markdown contracts. It has **no eBay
credentials, no network calls, no scripts and no write path to the live store**, so nothing in it
can touch a listing. It is unrelated to the `--commit` autonomy rules in the root CLAUDE.md and
does not extend them.
