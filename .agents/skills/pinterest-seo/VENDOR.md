# Vendored skill: pinterest-seo (from ClawHub, publisher social-media-skills)

This folder is third-party material copied into wavebreak8, not code written for this store.

- Source: https://clawhub.ai/social-media-skills/pinterest-seo (ClawHub, OpenClaw's skill registry).
  The release note calls it part of a 106-skill "social-media-skills" library. It is not on
  GitHub, so the pin is a registry version rather than a commit.
- Pin: version 1.0.0, published 2026-07-24, fetched from
  `https://clawhub.ai/api/v1/download?slug=pinterest-seo&version=1.0.0`. Zip sha256
  `66a0df43fa3315d43671a85ed7919765a037e58453207ee317d5ec8c1b625927`.
- Vendored: 2026-10-03, owner yes in chat ("Yes I want them"), after a search for skills that
  bring more and warmer leads. It pairs with the Metricool connector the owner is weighing for
  goal 6.
- License: MIT-0, per ClawHub's version record and `skill-card.md`. MIT-0 asks for no notice and
  upstream ships no LICENSE file, so `skill-card.md` is kept as the record of the terms.

## What is here, and what is deliberately absent

| local path | path in the 1.0.0 zip |
|---|---|
| `SKILL.md` | `SKILL.md` |
| `references/the-found-framework.md` | `references/the-found-framework.md` |
| `references/keyword-research-and-surfaces.md` | `references/keyword-research-and-surfaces.md` |
| `references/pinterest-seo-2026-reality.md` | `references/pinterest-seo-2026-reality.md` |
| `references/scope-and-connections.md` | `references/scope-and-connections.md` |
| `skill-card.md` | `skill-card.md` |

All six are byte-identical to the sha256 values ClawHub publishes for version 1.0.0
(`/api/v1/skills/pinterest-seo/versions/1.0.0`), verified 2026-10-03.

**Left out on purpose:**
- `evals/evals.json`: upstream's own test harness, as with `ab-testing` and `social`.
- `_meta.json`: ClawHub's packaging record (owner id, slug, version), not part of the skill.

ClawHub's own scans of this version: VirusTotal clean, its model review "benign", and its
"skillspector" scanner LOW severity, "CAUTION", 2 issues not named in the public record. Read in
full here on 2026-10-03: markdown only, no scripts, no network calls, no credentials.

## Why this one now

Pinterest is a search engine: people type what they are planning to buy. A pin worded the way
they search reaches a warmer viewer than a post in a feed. The vendored `social` skill has no
Pinterest coverage (`docs/vendor.md`), and this fills that gap with one method, FOUND: find real
search terms, lead the title with the term, make Pin, Board and Page say the same phrase, layer
keywords across surfaces, and post fresh seasonal pins 45 to 90 days ahead. Its rule "never
fabricate volume" matches the honesty bar.

## Things to know before reading these files

1. **Its numbers are upstream's, not this store's.** "631M MAU", "DA 94", "~97% of top searches
   are unbranded", "~4-month lifespan", "45-90 days ahead" and "3-5/day is strong" are unsourced
   here. Read results from the store's own Pinterest statistics (the goal 6 gauge in
   `inbox.py`), never from these files.
2. **Pin volume is the charter's.** No number in these files raises goal 6's pin limits.
3. **Search terms come from Pinterest itself, never from scripting its pages.** Since 2026-10-03
   (owner: "search pinterest yourself") Claude reads Pinterest Trends through Pinterest's own API
   with the store's key: `GET /v5/trends/keywords/US/top/<monthly|yearly|seasonal|growing>` with
   `include_keywords`, which answers growth percentages, never volumes. The search-suggestion
   endpoints (`/v5/terms/suggested`, `/v5/terms/related`) answered 401 without the `ads:read`
   permission, and adding a permission to the key is the owner's. Autocomplete and Guided Search
   are otherwise read by a person in Pinterest's own app or site. Nothing here may script
   Pinterest's pages: `docs/marketing/growth_sop.md` records why `pinterest_pins_ui.py` is parked
   on Pinterest's own rules.
4. **"Page" is the eBay listing, and the pin bends to the listing, never the reverse.** A
   listing's title, photos and price change only through their own dials and the 28-day
   life-cycle rule (`lifecycle.py`). Pin, Board and Page alignment is never a reason to revise a
   live listing, and a frozen listing gets no new pin while its charter freeze runs.
5. **It assumes things that do not exist here.**
   - WoopSocial: the store publishes pins through `marketing_pins_post.py` once Pinterest grants
     Standard access, or through a connector the owner chooses. Metricool's post tool requires
     an image and a board for a pin.
   - `ideogram` or any AI image tool: pin images come from the listing's own photos through
     the store's pin builder, never generated.
   - A claimed website and Rich Pins: the store owns no website, and eBay's pages cannot be
     claimed.
   - A `brand-profile` file: do not create one. Use `docs/brand.md` and each product's record.
   - Sibling skills it links to (`pinterest-pin-design`, `pinterest-growth`, `social-seo`,
     `caption-writer`, `scheduling-and-queue` and others) are not vendored, so those links are
     dead here.
6. **Boards and the profile are the owner's account settings.** A new board goes through the
   board step that already waits on the owner's yes (calendar item
   `pinterest-standard-access-check`).
7. **Pin copy keeps the honesty bar and the registered tests.** A keyword is never a claim the
   product's record does not show, and a running pin test in `product data/brand_ab.json` decides
   what may change on a pin inside that test.
8. **The upstream prose uses em and en dashes**, which the root `CLAUDE.md` forbids in output.
   These files are vendored input and stay byte-identical; the rule still binds everything
   written with their help.

## Precedence, and what it may touch

**The root `CLAUDE.md` and the charter win, always.** This skill is methodology: no credentials,
no scripts, no network calls of its own, no write path to Pinterest, eBay or Meta. It extends no
dial and no `--commit` rule.

To refresh: download the newer version from the same ClawHub endpoint, compare each file's sha256
with that version's record, re-read every changed file against the points above, copy the six
files over the top, and update the pin line. Do not hand-patch individual lines.
