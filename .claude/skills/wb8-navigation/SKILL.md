---
name: wb8-navigation
description: Route wavebreak8 tasks to the correct store docs, scripts, product records, and workflow instructions.
---
# Wavebreak8 task routing
When a task needs a project-specific path or workflow, use this table.

## Where to go
| For | Read first |
|---|---|
| The owner says "continue work" | `docs/continue-work.md`, the whole brief of where the last session stopped |
| Building, repricing or publishing a listing, any eBay error | `docs/ebay-api.md`, `docs/building-kits.md`; a new product starts as a product file: `python products.py new <key>` (`product data/products/CONTEXT.md`) |
| The daily new-product batch (the sales goal) | `docs/feedback-batch.md`, then `scout.py` and `tickets.py` |
| Orders, carts, suppliers | `docs/fulfillment.md`; `order_path_audit.py`, `order_guard.py`, `suppliers.py`, `backups.py` |
| One listing's IDs, parts and honesty bans | `product data/products/<key>.json` for a single product (`python products.py show <key>`), else `docs/listings/KITS.md`, `docs/listings/shared-state.md` |
| Running unattended: the gate, the ledger, the planner | `docs/autonomy.md`; `autopilot.py`, `journal.py`, `selfcheck.py`; does everything match the product files: `reconcile.py` |
| Strategy, lanes, sourcing, suppliers | `docs/strategy.md`, `docs/lanes.md`, `docs/sourcing-system.md`, `docs/us-suppliers.md` |
| What limits the store (trust and delivery): US stock costed, the feedback path, the sequence | `docs/trust-delivery-plan-2026-11.md`; the path printed live: `python scorecard.py runway` |
| What each workflow reads, writes and is checked by; which routine proves what | `docs/workflow-trace-2026-11.md` |
| Any lane number | `docs/lane-spec-drift.md` first |
| The feedback badge and seller standing | `docs/account-standing.md` |
| Traffic, ads, delivery estimate | `docs/traffic.md`, `docs/delivery.md` |
| Which stage a listing is in (test, fix, keep, end) | `lifecycle.py`; the rule: `docs/owner-decisions.md` TENTH amendment, fix kind as of 2026-10-28 |
| Facebook and Instagram (goal 7) | `docs/marketing/meta.md`; carousels: `docs/marketing/carousel.md`; Reel openings and caption hooks: `Skill(hooksmith)`; caption bodies and posts checked for AI-sounding words: `Skill(humanizer)`; gift buyers' worries in their own words: `docs/marketing/buyer-words.md` |
| Posting the finished films to a brand Instagram account (how many a day: charter `brand_reels_per_day`) | `brand_post.py`; the yes: `docs/owner-decisions.md`, 2026-11-16 "yes plan", 2026-11-21 "6 reels a day" |
| Up Again (goal 0 since 2026-12-02): dog stairs for small old dogs, @upagaindogs and its Facebook Page | `experts/brands/up-again/` (start with its brief in `briefs/`); `python brand_post.py check --brand=up-again`; the yes: `docs/owner-decisions.md` 2026-12-02 |
| Running a brand's social account: the loop (who, promise, bets, signal, learn) above deciding, making and posting | `social/CLAUDE.md` |
| Deciding and making one film or still: its six stages (idea, chain, shots, cut, check, yes), each a file the next one needs | `experts/CONTEXT.md`; `python pieces.py` |
| Research: the non-stop machine, its queue, its findings and where each lands in the business; read an area's latest answers before working in it | `research/CLAUDE.md`; `python research.py`, `python research.py for <area>` |
| Deciding what film to make and why it should travel (audience, product, virality, platform) | `experts/CLAUDE.md` |
| Can a film's views be predicted before posting: the blind test on 55 creators and our own films | `docs/reel-predictor-2026-11.md`; tools `predictor/` |
| The best bets of the giants in copy, marketing, brand, product, content, social, production, and Mark's rules, as one chain | `experts/00_bets/METHOD.md`; evidence `docs/best-bets-research-2026-11-21.md` |
| Making Reels in batches from moving footage: scenes, recipes, the checks a film must pass, each batch's record | `docs/reel-machine.md`; `brand/reels/machine.py` |
| How Reels-only stores that hold no stock are run: nine read first hand, the posting plan, what the API can do | `docs/instagram-brand-research-2026-11.md` |
| A second brand: when it may start, and the products scouted for it | charter `second_brand_min_sales`; `docs/second-brand-scout-2026-11-18.md` |
| Ideas from the owner's Instagram saves, and their verdicts | `docs/instagram-saves.md` |
| Pinterest pins: stopped 2026-11-10, the record | `docs/marketing/growth_sop.md`, `docs/marketing/pinterest_pins.md`; pin search words: `Skill(pinterest-seo)` |
| The gift page (wavebreak8.pages.dev/gifts): no longer a sales path since 2026-11-06; its history and the first Meta ad | `docs/shop.md` |
| Cold emails to gift writers: stopped 2026-11-10 (dial OUTREACH_EMAIL reads never), the record | `docs/marketing/outreach-routine.md`, `product data/outreach.json` |
| Buyers outside the US (Canada, Australia, UK, EU) | `docs/international.md`, `intl_screen.py` |
| Brand, images, video | `docs/brand.md`, `docs/video.md` |
| Proposing, running or reading a test, in any area (films, the Up Again page and price, orders, ads, a new product) | `docs/testing.md`, the one home; eBay and Pinterest worked out: `docs/brand-testing.md`; `Skill(ab-testing)` |
| Which machine can do what, credentials, routines | `docs/environments.md`, `docs/aliexpress-api.md` |
| Any LLM call or model choice (never for copy or money) | `route.py` |
| What a file is, what a change would hit | `docs/map/CLAUDE.md` |
| The wb8 Claude mod (rule guard, store pane, cards band, order alert) | `plugins/wb8/README.md`, `mod_status.py` |
| Writing or reviewing code / restructuring docs | `Skill(ponytail)` / `Skill(icm-architect)`; vendored tools: `docs/vendor.md` |
| Anything else, with the warnings behind each route | `docs/navigation.md` |
