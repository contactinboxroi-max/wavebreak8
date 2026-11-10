# Vendored skill: social (from coreyhaines31/marketingskills)

This folder is third-party material copied into wavebreak8, not code written for this store.

- Source: https://github.com/coreyhaines31/marketingskills
- Commit: 5b2c0007766c6a1cf1d53fd8fc73e979e0821022 (the same pin as `ab-testing`; still the
  upstream head when read on 2026-09-28)
- Vendored: 2026-09-28, owner yes in chat ("Yes, add the social media skill")
- License: MIT (Copyright (c) 2025 Corey Haines). See LICENSE, kept verbatim as the license
  requires; it is byte-identical to `../ab-testing/LICENSE`.

## What is here, and what is deliberately absent

| local path | upstream path |
|---|---|
| `SKILL.md` | `skills/social/SKILL.md` |
| `references/short-form-video.md` | `skills/social/references/short-form-video.md` |
| `references/platforms.md` | `skills/social/references/platforms.md` |
| `references/platform-limits.md` | `skills/social/references/platform-limits.md` |
| `references/post-templates.md` | `skills/social/references/post-templates.md` |
| `references/carousel-frameworks.md` | `skills/social/references/carousel-frameworks.md` |
| `LICENSE` | `LICENSE` |

All seven are byte-identical to the pinned commit, verified by sha256 on 2026-09-28.

**Left out on purpose, and SKILL.md still links to them, so those links are dead here:**
- `references/listening.md`: curl recipes against Reddit, Hacker News, Bluesky and RSS, and
  logged-in browser automation of LinkedIn and X feeds. That is a network path, which the bar in
  `docs/vendor.md` excludes, and driving a platform's pages is what the Pinterest record already
  found platforms forbid.
- `references/listening-sources-template.md`: the input sheet for the loop above.
- `references/reverse-engineering.md`: its data step recommends scraping tools (Apify, Phantom
  Buster) over 500 to 1,000 posts. Scraping Instagram or Facebook breaks Meta's terms, and the
  store's own accounts are the only data this repo reads.
- `evals/evals.json`: upstream's own test harness, as with `ab-testing`.

## Why this one now

It was declined on 2026-09-17 because Pinterest was the only outside channel and Pinterest is not
in its platform list. Charter goal 7 (`meta-clicks`, EIGHTH amendment, 2026-09-28) made Facebook
and Instagram a channel, which removes that reason. What it adds: the 9:16 Reel structure and
the first-3-seconds rule, on-screen caption practice for silent viewing, carousel frameworks,
and caption and hashtag limits. Use it with `docs/marketing/meta.md`, which is the store's
playbook and wins where they differ.

## Things to know before reading these files

1. **Its numbers are upstream's, not this store's.** "Reels get 2x reach", "captions increase
   watch time by 25-40%", posting-time tables, frequency tables and the hashtag limits are
   unsourced claims. Read a platform limit from Meta before relying on it, and read results from
   this store's own statistics (goal 7), never from these tables.
2. **The honesty bar beats every hook formula.** Templates like "I tried [thing] for 30 days",
   "[Impressive result] in [time]", invented specifics ("$47,329", "2,847 people") and
   "write from emotion" stories must never produce a claim, result, review or experience the
   product's block in `docs/listings/KITS.md` does not show. The carousel checklist's own line
   ("no invented stats or borrowed screenshots") is the one to follow.
3. **Actions it suggests that this store does NOT do:** DMs to new connections, commenting on
   other accounts' posts, engagement pods, trending or copyrighted music, AI voice services, and
   any outside tool it names (CapCut, Descript, Opus Clip, ElevenLabs, SparkToro and others).
   Posting is the `SOCIAL_POST` dial (batch) and replying to comments on our own posts is
   `COMMENT_REPLY` (ask); nothing here widens either.
4. **It looks for a product-marketing context file that does not exist here** (the same trap as
   `ab-testing`). None of `.agents/product-marketing.md`, `.claude/product-marketing.md` or
   `product-marketing-context.md` should be created for it.
5. **The upstream prose uses em dashes**, which the root `CLAUDE.md` forbids in output. These
   files are vendored input and stay byte-identical; the rule still binds everything written with
   their help.

## Precedence, and what it may touch

**The root `CLAUDE.md` and the charter win, always.** This skill is methodology: no credentials,
no scripts, no network calls of its own, no write path to the live store or to Meta. It does not
extend the `--commit` autonomy rules or any dial.

To refresh: re-clone the source at a new pin, copy the seven files over the top, re-run the
sha256 check, re-read every changed file for the exclusions above, and update the commit line.
Do not hand-patch individual lines.
