# The full routing text

The root `CLAUDE.md` routes with a short table. This is the long version it replaced, with the
warnings attached to each route. Read the entry for the work at hand, not the whole file.

<!-- Moved out of the root CLAUDE.md on 2026-09-24 by the second ICM restructure (docs/goal-driven-design.md, owner go 2026-09-24), VERBATIM and unedited. The entry file routes; the shelf holds the content. Nothing here was rewritten, shortened or summarised. -->

## Navigation map (READ the target file BEFORE the matching work)
- Building/repricing/republishing a listing, or ANY eBay error code -> READ `docs/ebay-api.md`
  (do this BEFORE, gotchas prevent account damage) + `docs/building-kits.md` (scripts + pattern).
  **SINCE 2026-09-28 A NEW PRODUCT STARTS AS A PRODUCT FILE, AND NO NEW BUILDER SCRIPT IS
  WRITTEN (owner, `docs/owner-decisions.md` ELEVENTH): `python products.py new <key>`, fill it,
  `python products.py build <key>`; read `product data/products/CONTEXT.md` first.** The older kit
  rule (copy `_templates/kit_apply.py` into a new `<kit>_kit_apply.py` builder) is retired: no new
  builder script is written, and `_templates/CONTEXT.md` keeps `kit_apply.py` only as the older
  stamp. Its reason stands for every new product: start from the blank stamp, never from a copy of
  another product's builder or file, because copying the previous instance is how 21 kit specs ended
  up behind 16 live kits, and it silently carries that product's `guard_copy()` bans onto one they
  were never written for. A research record still starts from `cp _templates/kit.json "product
  data/kits/<key>.json"`. Read `_templates/CONTEXT.md` first.
- Building/revising a listing video -> READ `docs/video.md`.
- Strategy / store / promo decision, the Aug-4 conversion read, or "what's parked/done" -> READ
  `docs/strategy.md`.
- **Quoting ANY lane number (size, rank, median) -> READ `docs/lane-spec-drift.md` FIRST.**
  `ctr_scout.py` and `competitor_scout.py` define the SAME 16 lane keys and DISAGREE:
  median overlap 22.5%, measured 2026-09-22 by `lane_spec_diff.py`. cruise-kit shares ZERO
  listings between them (84 competitors against 9) and snorkel-care's median reads $39.99 or
  $20.99 depending on the file, which is enough to flip a pricing call. Four lanes agree, four
  disagree almost totally. **Name which script produced a lane number, or do not quote it.**
  Unresolved on purpose: the fix is per-lane, not per-file, and merging would invalidate
  `product data/lane_screen.json`, which was measured against the competitor_scout set.
- "Why do impressions not become clicks", or "why are we not on the page" -> `python ctr_scout.py
  --all` (Browse-sourced, no browser, runs from a cloud session, covers every tracked kit since
  2026-08-27, and prints LANE SIZE, OUR BEST MATCH RANK and the junk-filter DROPPED%). "Are we
  shaped like the sellers already winning the lane" -> `python appearance_audit.py` (image count,
  title length, price position against the filtered lane median, free shipping, returns, feedback).
  **Both are ACTIVE-side reads: competition and asking price, NEVER demand**, and both print their
  DROPPED% because a contaminated median looks perfectly plausible. Read `appearance_audit.py`'s own
  docstring for what it cannot see: whether the photography is any good is not in an API.
- "How should this LOOK", brand colours, fonts, image layout, the store promise, or "which file
  owns the brand" -> READ `docs/brand.md` (the design system) plus `brand.py` (the tokens).
  `python brand.py` prints the active system, so a render can say which one made it. Colour is a
  ROLE lookup (`brand.col("deep")`), never a raw hex in a compose script, and a palette swap is
  the one constant `brand.ACTIVE`. **Three settled facts live in there and all are measured:**
  (1) the account has **NO eBay Store** (`GetStore` -> ErrorCode 13003), so there is no billboard,
  no store logo and no storefront page, and the profile PHOTO is the only eBay profile surface;
  (2) **white text on brand teal FAILS** (2.49:1 on the active palette C), which is what most
  pre-2026-09-19 hero images do, so text bands use `deep` (12.01:1) instead; (3) the display face
  ships IN THE REPO (`brand/fonts/`) because asking Pillow for a Windows font by name silently
  renders a different, non-condensed face on Linux.
  **Chosen 2026-09-19:** palette **C "Sea glass"**, font **Anton**, promise **"The layer around
  your gear"**, wordmark **lowercase with the gold rule**, hero = `brand.hero_clean()` for
  position 0 and `brand.hero_branded()` for positions 1+. Rendered for confirmation in
  `brand/render/LOCKED.png`. Palette A and B stay implemented, so a swap is one line.
- "Should we test this", "was that result real", "what can we actually measure", or "test the
  design / niche / listing / promise" -> READ `docs/brand-testing.md` plus
  `product data/brand_ab.json`, and run `python _read_experiments.py` for what is due.
  **The short version, and it exists to stop a repeat of the promoted-bid A/B:** only THREE things
  can happen to a question. It can be TESTED (needs per-item metrics: the tests registered in
  `product data/brand_ab.json` read Meta's per-post statistics and eBay's per-listing impressions;
  both Pinterest tests closed unread on 2026-09-29, and Pinterest declined Standard access on
  2026-10-05), MEASURED (lane and sold data, read not tested), or it is a JUDGMENT call (taste,
  picked by eye and written down). **eBay listing design is NOT testable
  at any sample size, because eBay exposes no per-image metrics** - that is a capability limit,
  not a traffic limit. The arithmetic, and the kill condition every registered test needs, are
  in that doc.
- "What does the store need today", "what has the agent actually done", or "is this repo's own
  governance sound" -> `python autopilot.py` (ranked candidates with the evidence, dry run by
  default), `python journal.py --tail 20`, `python selfcheck.py` (exits 10 on a governance failure).
  Anything about running unattended -> READ `docs/autonomy.md`. What may run without a yes is the
  charter's dials (`python charter.py`). `autonomy.ACTIVATION` (2026-10-17) has passed; crossing it
  armed only the open-ended `auto` dials, so the date by itself authorizes nothing.
- Prices / net / landed per listing -> `listings.json` (never trust prose). Reorder detail ->
  `fulfillment.json`. **"Could we actually ship what we sold" -> `python order_path_audit.py`**
  (every live variation pushed through the real resolver, exit 1 on any problem). `fulfillment.json`
  answers what the components ARE; only the audit answers whether an order resolves to them.
- "What IS this file/entity" or "what else moves if I change it" -> `docs/map/` (system map of this
  repo, built 2026-08-16). `docs/map/CLAUDE.md` routes; `docs/map/effects/CONTEXT.md` is the
  change-impact index; `docs/map/objects/_index.md` lists 24 nouns (re-counted 2026-09-22). It
  CITES this tree and never restates it, so where a card and the code disagree, the code wins and
  the card is stale. Read `docs/map/CONTEXT.md` before trusting any card: it carries the
  live/leftover/ghost marks, and the ghost half of that was CORRECTED 2026-09-17 when the desktop
  came back, so read `ghost` as "unproven for this owner" rather than "cannot run".
- Structuring a folder, a repo or a body of notes so a later agent can walk it ("ICM this", "map
  this repo", "what would a change hit") -> `Skill(icm-architect)`, vendored from
  github.com/RinDig/icm-architect, files byte-identical to upstream. READ
  `.claude/skills/icm-architect/VENDOR.md` first: it records the pinned commit and the two local
  gotchas (the upstream prose uses em dashes, which does NOT relax this file's no-em-dash rule for
  anything Claude writes, and `assets/templates/CLAUDE.md` is a blank starter, NOT instructions for
  this store). Methodology only: no credentials, no network, no script, no path to the live
  listings, so it neither extends nor touches the `--commit` autonomy rules above.
- Writing or reviewing ANY code here, or "is this over-engineered" / "what can we delete" / "audit
  this codebase" -> `Skill(ponytail)`, vendored from github.com/DietrichGebert/ponytail at v4.10.0,
  files byte-identical to upstream. A lazy-senior-dev ladder: does this need to exist at all, is it
  already in this tree, stdlib, native platform feature, installed dependency, one line, and only
  then the minimum code. Three sibling skills: `ponytail-review` (one diff), `ponytail-audit` (whole
  tree, one-shot report, applies nothing), `ponytail-debt` (harvests `ponytail:` deferral comments
  into a ledger). READ `.claude/skills/ponytail/VENDOR.md` first. **PRECEDENCE: this file and its
  safety guards win every time.** The ladder never shortens a dry-run, a `guard_copy()` ban, the 6%
  offers floor, a per-action confirm, or a verifier, and ponytail's own "When NOT to be lazy" section
  agrees. Upstream's hooks are deliberately NOT installed (that would mean editing
  `.claude/settings.json`, which holds the `--commit` authorization), so persistence and the
  lite/full/ultra modes are absent, and the advertised ~54%-less-code figure was measured WITH them.
  Do not quote it as a promise. Methodology only, same no-credentials/no-network/no-write-path
  profile as `icm-architect`.
- What third-party agent tooling is vendored here, what it may touch, and what was considered and
  declined (`MiroFish`, 49 of marketingskills' 50 skills, `free-claude-code`) -> READ `docs/vendor.md`.
- Writing a caption, card text, Reel words or a pin title, or "how do I make this line better" ->
  READ `docs/marketing/harry-dry-copywriting.md` (added 2026-10-03, owner asked): Harry Dry's three
  questions (can I see it, can it be checked, could only we say it) and his working habits, mapped
  onto this store. Craft habits, not rules: the product record and every existing rule win.
- "Why do the listings not get clicked", or "is the hero image the problem", or "what raises the
  feedback badge", or "what would Hormozi do for free external traffic", or "where does the store
  disagree with Hormozi" -> READ `docs/marketing/hormozi-frameworks.md` (added 2026-09-18; a
  fourth block added 2026-09-26; a fifth, his advice talk and Amazon parked, 2026-10-03).
  Frameworks mapped onto problems this store ALREADY measured: the hook (the primary image plus the
  title, which is the same hypothesis the 2026-09-16 dive-nav hero test is running), the value
  equation (which independently predicts the feedback deadline), and the proof checklist (whose
  "Raw > Processed" dimension is a second arrival at the image reading). The 2026-09-26 block maps
  the free lead-gen channels (lead magnet, content, partner outreach, referral, affiliate) for
  external traffic with free AI. **It is a source of
  HYPOTHESES, never evidence, and it authorizes nothing.** It copies no upstream text, because the
  playbooks are all-rights-reserved; see `docs/vendor.md` for the decline record. **It is NOT an
  exception to the kits freeze (charter `kits-frozen`, to 2026-11-15) or to the build stop to
  2026-11-15 in the root `CLAUDE.md`.**
- **LEAN ON `route.py` WHERE IT FITS. Owner instruction, 2026-09-22, and it is a standing
  default rather than a one-off.** It was added because on 2026-09-22 Claude used the router
  ZERO times across a long session while reading the file twice, having filed it as plumbing
  that SCRIPTS call. `route.py`'s own second sentence names its fourth destination as
  "CLAUDE, the agent reading this file", so it was written for the agent and was read past.
  **THE TRIGGER, so this is a rule and not a mood:** a task that CLASSIFIES, FILTERS,
  EXTRACTS or SUMMARISES over many items, where you can STATE what a correct answer looks
  like. That last clause is the gate, not a nicety: `route.ask(..., check=)` is the only part
  of the router that optimises QUALITY rather than price, and without it you have a price
  optimiser and should say so.
  **SAY WHICH WAY YOU WENT, OUT LOUD, EITHER WAY.** "This is a router job, sending it" or
  "keeping this because X". A silent decision not to delegate is how the whole system went
  unused for a session. The reverse also counts: on 2026-09-22 the lane-spec comparison
  deliberately used the keyword filter for BOTH spec sets and left Jev out, because the
  comparison had to hold the filter constant, and that correct call went unstated.
  **DO NOT ROUTE `copy` OR `money`.** The router already REFUSES both, raising rather than
  answering, because buyer-facing words and anything touching price or margin are not a $0
  model's call. Do not route around that refusal by picking a rung by hand.
  **THE LOG IS THE EVIDENCE AND IT IS THE ONLY EVIDENCE.** Every call appends to
  `product data/route_log.jsonl`. If a session claims it leaned on the router, that file
  says whether it did. Cap is `route.DAILY_CAP` ($1/day), summed off the log before the call.
- "Which model should answer this", or adding ANY new LLM call to this repo -> `python route.py`
  (prints the live ladder, the keys it can see and today's paid spend) and READ `route.py`.
  Task class picks the rung, cheapest first: `bulk` starts FREE, `reason` starts on a cheap
  paid band, and **`copy` and `money` route to `claude`, which RAISES rather than answering**,
  because buyer-facing words and anything touching price or margin are not a $0 model's call.
  Jev stays FIRST on `junk-filter`, the one job it was measured on.
  **`junk-filter` NO LONGER USES THE FREE RUNG. DROPPED 2026-09-22 ON MEASUREMENT, and do not
  re-add it without new evidence.** Across 5 free attempts it passed the validator ONCE, and
  the 4 failures burned 215s of wall clock before the paid rung ran anyway. The same 5 calls
  cost $0.0146 paid, against a $1/day cap that needs about 340 calls to reach, so the free rung
  was buying a one-cent saving with minutes of waiting. Rows: `product data/route_log.jsonl`.
  **ALMOST NO MODEL ID IS HARDCODED, ON PURPOSE.** A rung is `openrouter/free` or
  `openrouter/auto` plus a `cost_tier` band, so OpenRouter picks the model from ~30 task types
  ranked by the trailing-7-day spend of its whole user base, and a deprecated free model is
  their problem rather than a rotting list here. **The first version of this file DID hardcode
  three free model ids and hand-sorted its own price tiers, and that was wrong twice over:** a
  list nothing verifies rots (the listings.json lesson), and it ranked tiers on INPUT price
  while `~deepseek/deepseek-v4-flash-latest` is $0.03/Mtok in and **$1.00 out**. Do not
  re-introduce a named model without a reason the market signal cannot serve; `model=` exists
  for that case.
  **PASS `check=` WHENEVER YOU CAN STATE WHAT A CORRECT ANSWER LOOKS LIKE.** It is the only
  part of this router that optimises QUALITY rather than price: a rung whose answer fails the
  check is treated as a failure and the ladder climbs. Without it you have a price optimiser,
  so say so rather than claiming the routing is smart. `route.choose()` is the worked example,
  rejecting any verdict set that does not cover every title.
  Two ceilings, and they differ: `provider.max_price` REFUSES a request server-side, and
  `route.DAILY_CAP` ($1/day) is summed off the log before the call. Neither degrades quietly,
  same reasoning as `list.fees_model()`. Cost comes off OpenRouter's own `usage.cost`, never a
  price table here. Every call appends rung, the model actually SERVED, latency and cost to
  `product data/route_log.jsonl`, **including rejected answers, which are the rows that say a
  band is too cheap. That log is still the only thing that can score a rung. Nothing here
  measures quality on its own.**
- Planning or proposing ANY test, or "how long should we run this", or "was that result real" ->
  `Skill(ab-testing)`, vendored from github.com/coreyhaines31/marketingskills (ONE skill of fifty,
  see `docs/vendor.md`), files byte-identical to upstream. **Use it BEFORE a test runs, not after it
  fails.** Its `references/sample-size-guide.md` is the arithmetic behind this file's own prose rule
  "DO NOT RUN A 5-LISTING A/B ON 2 TO 7 IMPRESSIONS PER LISTING PER DAY", and it is the reason the
  promoted-bid A/B could never have answered its question. **It authorizes nothing**: the rehab
  velocity cap, the per-action confirm and the fee floors all still bind.
