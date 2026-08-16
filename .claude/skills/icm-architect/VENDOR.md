# Vendored skill: icm-architect

This folder is a third-party skill copied into wavebreak8, not code written for this store.

- Source: https://github.com/RinDig/icm-architect
- Commit: b20fb45063a564cf607b03526e206f519d174def ("Add System map form for auditing folders later agents will edit", 2026-08-14)
- Vendored: 2026-08-16
- License: MIT (Copyright (c) 2026 Jake Van Clief). See LICENSE, which is kept verbatim as the license requires.
- Method paper cited by the skill: Interpretable Context Methodology (Van Clief and McDermott, arXiv:2603.16021)

## What is here

`SKILL.md`, `references/` (3 files) and `assets/templates/` (8 files) are **byte-identical to
upstream**. Only this VENDOR.md is local. Upstream's own README.md was left out because it is
install instructions for the standalone repo and would only confuse an already-installed skill.

To refresh: re-clone the source, copy `SKILL.md`, `LICENSE`, `references/` and
`assets/templates/` over the top, and update the commit line above. Do not hand-patch individual
lines, because that is what makes the next refresh a merge.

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
