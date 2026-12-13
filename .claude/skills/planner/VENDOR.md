# Vendored skill: planner (from Kem at Glitch Cat Club)

This folder is third-party material copied into wavebreak8, not code written for this store.

- Source: the page "The planning skill" by Kem (`kem_glitch`, Glitch Cat Club,
  www.glitchcatclub.com), shared as a Claude artifact (claude.ai/artifact/HudsPRtFHXFtGmj1vtrtyp).
  No version or commit exists; read and copied on 2026-12-13.
- Vendored: 2026-12-13, owner "Integrate this" in chat. It is the planning step behind Kem's
  practices already in the root `CLAUDE.md` (`docs/instagram-saves.md`).
- License: none stated. The page says "Seven parts, ready to copy and make your own."

## What is here

| local path | source |
|---|---|
| `SKILL.md`, up to the line `End by telling me to clear the context and run the plan in a fresh session.` | the skill text from the page's "Copy the skill" block, byte for byte (sha256 of that part 6510a23d...) |
| `SKILL.md`, section "In this store" | written for wavebreak8 on 2026-12-13; the only local change |

**Left out on purpose:** the page's explanation parts (where it fits, why each part, where to put it,
"Only at a limit" on a thousand-agent setup). They are advice to the reader, not part of the skill.

## Why this one

It turns an agreed goal into one plan file that a fresh session can run with sub-agents, in
checkpoints, with proof that each test can fail. It is markdown only: no script, no network, no
credentials, no path to the live store. The "In this store" section keeps it under the charter dials
and the calendar. Use it with `/planner` (Claude Code) or `$planner` (Codex), after the goal is agreed.

## Refresh

No upstream to pin. If the page changes, read it again and compare the skill block with `SKILL.md`.
