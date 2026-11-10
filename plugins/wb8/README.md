# wb8: the wavebreak8 store mod

A Claude Code mod for sessions started in the wavebreak8 repository (owner, 2026-10-24).
Every reading comes from the repo's `mod_status.py`, so the session must start in the repo root.

1. **Rule guard.** Refuses, before they run: text that adds an em or en dash (files, commits,
   commands), `send_later` chat reminders, `reprice_apply.py --commit`, and a live writer's
   `--commit` when the charter dial reads ask or batch and no approved card names the listing.
2. **Store pane** (`/store`; where the app shows no side pane, the same reading prints in the chat): goals, eBay Browse reads left, scheduled jobs, open cards and
   unshipped orders. Quick parts refresh every 5 minutes. Goals are asked for every 30
   minutes but re-read from eBay at most every 3 hours (`mod_status.goals`: one reading costs 93 of eBay's
   5,000 daily order-service calls), so a goal line can be up to 3 hours old; `/store-daily` reads fresh. A part that cannot be
   read says "could not read", never "none".
3. **Needs-your-yes band** above the prompt: one Yes button per proposed card, which sends
   "yes <card>" as the owner's own reply.
4. **Commands:** `/store`, `/store-daily` (inbox.py --owner), `/store-cards` (tickets.py list),
   `/store-verify` (verify.py).
5. **New-order alert:** a toast and a device notification, once per unshipped eBay order.

## Install

At the prompt of a terminal session started in the repo:

```
/plugin install wb8 --marketplace contactinboxroi-max/wavebreak8
```

The repository is private: the install needs a GitHub credential for it on that machine.

## Limits

The guard sees shell commands that name a writer script, not a write made inside inline Python.
It covers the sessions that load the mod, not scheduled jobs that do not.
