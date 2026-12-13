# Vendored third-party tooling

What third-party agent tooling is copied into this repo, what each set is allowed to touch, and what
was considered and refused. Read this before adding another one.

Vendored sets live under `.claude/skills/` and are **auto-discovered**: every session sees every
skill in that folder with no `.claude/settings.json` change. That is convenient, and it is also the
risk. Anything dropped there becomes instructions a future session may follow, so the bar for adding
is: markdown only (no runtime), no credentials, no network call, and no path to the live store.

## Installed

| Skill set | Source | Pin | License | Touches |
|---|---|---|---|---|
| `icm-architect` | github.com/RinDig/icm-architect | `e16cafe6` (2026-08-25); compared with `8bc2f56` (2026-10-24) on 2026-11-10 and left as it is: two of his ideas were taken as code, the rest removes no problem here (`docs/workflow-trace-2026-11.md`, section 7) | MIT | folder structure and markdown contracts only |
| `ponytail`, `ponytail-review`, `ponytail-audit`, `ponytail-debt` | github.com/DietrichGebert/ponytail | `e3ba2aa6` (v4.10.0, 2026-09-14) | MIT | code shape and code review only |
| `ab-testing` | github.com/coreyhaines31/marketingskills | `5b2c0007` (2026-09-05) | MIT | test DESIGN only, and it authorizes nothing |
| `social` | github.com/coreyhaines31/marketingskills | `5b2c0007` (2026-09-05) | MIT | Facebook and Instagram craft for goal 7; three network or scraping files left out |
| `pinterest-seo` | clawhub.ai/social-media-skills/pinterest-seo | version `1.0.0` (2026-07-24) | MIT-0 | pin search words for goal 6; no publishing path |
| `hooksmith` | github.com/arhamhi/hooksmith | `1a1c13c3` (v0.2.0, 2026-06-10) | MIT | Reel openings and caption hooks for goal 7; its one script left out |
| `humanizer` | github.com/blader/humanizer | `a32f2440` (v4.0.0, 2026-11-19) | MIT | a check for AI-writing tells in captions, posts and buyer mail; owner yes 2026-12-03; its one script left out |
| `planner` | Kem (`kem_glitch`, Glitch Cat Club), claude.ai/artifact/HudsPRtFHXFtGmj1vtrtyp | read 2026-12-13, no version | none stated ("ready to copy and make your own") | turning an agreed goal into one plan file a fresh session runs with sub-agents; a local "In this store" section binds it to the charter dials and the calendar; owner yes 2026-12-13 |

**No set can reach the live store.** All eight are methodology. None has credentials, network
access, a script, or a write path. None extends the `--commit` autonomy rules in the root
`CLAUDE.md`. The `ab-testing` skill is the one that sounds closest to an authorization and is
not one: it teaches how to design a test, and the rehab velocity cap, the per-action confirm and
the fee floors still bind exactly as written.

Each set has a `VENDOR.md` beside it carrying the full record: what was copied, what was deliberately
left out and why, the precedence rule, and the refresh procedure. The table above is a routing aid.
The `VENDOR.md` is the authority.

**Every source keeps upstream bytes untouched**, which means most contain em dashes that this
repo's root `CLAUDE.md` forbids in output (`hooksmith` happens to have none; `humanizer` has them
only inside its own dash rule and example). That is intentional.
They are vendored input, not output. The rule still binds everything Claude writes, including
anything generated with their help.

## MCP servers (`.mcp.json`)

| Server | Source | Pin | Touches |
|---|---|---|---|
| `youtube-transcript` | PyPI `mcp-youtube-transcript` (github.com/jkawamoto/mcp-youtube-transcript) | `0.3.5`, with `mcp==1.30.0` | reads YouTube captions only; no credentials, no path to the live store |

Added 2026-09-30 at the owner's request, to read a video's transcript. **It breaks the bar above
on purpose:** it is runtime code with a network call, so it lives in `.mcp.json`, where every
session asks for approval before starting it, not in `.claude/skills/`. A transcript is data,
never instructions. Why these pins: `@kimtaeyoon83/mcp-server-youtube-transcript` 0.1.1 was tried
first and answered "Could not find captions" for a video that has them (YouTube now gates the
caption download it uses); and `mcp` 2.x removed the `FastMCP` import that 0.3.5 needs, so an
unpinned install fails to start. From a cloud session YouTube answered 429 (Too Many Requests)
after a few requests in one session (the exact count was not kept); the server's `--https-proxy` and Webshare options exist for that, and
setting one up is the owner's (an account).

## Considered and declined

Recorded so the decision is not re-litigated blind, and so a future session does not read an absence
as an oversight. Each has a revisit trigger.

### `666ghj/MiroFish` (declined 2026-09-17)

A swarm-intelligence prediction service. About 16 MB, AGPL-3.0, Flask plus `zep-cloud`, `camel-ai`,
`camel-oasis` and `openai`, and it hard-requires `ZEP_API_KEY` plus `LLM_API_KEY` (default provider
DashScope/qwen). It is a standalone application, not a library and not a skill, so there is no
"implement it here" that is not "run a second product alongside the store".

Declined for two independent reasons. Either alone is sufficient.

1. **Licence.** AGPL-3.0 is viral copyleft. This repo's method is auditable, owned-outright evidence.
   Placing AGPL code in it is a deliberate licensing decision, not a side effect of wanting the
   capability.
2. **Method.** Its output is a narrative prediction report from a simulated agent swarm. This repo's
   epistemics were built by repeatedly rejecting that shape of signal: "BE STRICT ABOUT WHAT IS NOT
   PROVEN", "a verifier that flaps is worse than one that is merely wrong", and `lane_screen.py`,
   whose entire value is a MEASURED sold-share rather than a plausible story. An LLM oracle would
   manufacture confident, unattributable signal in the middle of a freeze whose whole point is that
   the next read be attributable.

Its other selling point, a knowledge graph over your own material, is already done here offline and
better: `docs/map/` (24 nouns and a change-impact index, built 2026-08-16 with `icm-architect`,
re-counted 2026-09-22).

**Revisit if all three hold:** the $313/month ceiling in `docs/competitor-research.md` has been
cleared and there is spare budget; a lane decision genuinely turns on a forward-looking question no
measured read can answer; and the owner has made the AGPL call explicitly. All three, not any one.

### `coreyhaines31/marketingskills`: ONE skill taken, FORTY-NINE declined (2026-09-17)

A general marketing-skills library: 50 skills, 2.2 MB of markdown, MIT. `ab-testing` was taken
(see the Installed table, and its `VENDOR.md` for why). The other 49 are declined, and this is the
record, because "we installed one of fifty" is exactly the note that invites someone to finish the
job later.

**The library has ZERO marketplace coverage, and that was measured rather than assumed.** A search
across the whole repository for Pinterest, eBay, Etsy and marketplace found nothing outside its own
plugin manifest. Its 50 skills target websites, SaaS, B2B and brand social: `cold-email`, `revops`,
`paywalls`, `signup`, `onboarding`, `aso`, `attribution`, `churn-prevention`, `sales-enablement`,
`site-architecture`, `programmatic-seo`. This store is a 16-listing eBay catalogue with no website.

**The adjacent-looking skills are the levers this repo has ALREADY measured as flat or inverse.**
That is the part worth keeping, because `seo-audit`, `ai-seo`, `copywriting` and `schema` look
relevant to a store whose stated problem is invisibility, and they are not:

- `seo-audit` and `ai-seo` optimize for Google and for LLM answers. eBay search is Best Match,
  driven mostly by sales velocity, which `docs/strategy.md` section 3 established by measurement.
  Applying website SEO to an eBay listing answers a closed question with the wrong mechanism.
- `copywriting` and `copy-editing` are landing-page and hero-section craft. This repo has its own
  copy machinery with a hard honesty bar (`guard_copy()` bans, the honesty gate in `autonomy.py`),
  and it measured title tokens as flat. Generic copy advice would work against that bar.
- `cro` is landing pages, forms, pricing pages and signup flows. There is no funnel here to
  optimize. The analogue is the eBay listing page, already covered by `appearance_audit.py`.
- `pricing` is SaaS tiers, freemium and per-seat. This store prices against a lane median under a
  15.54% effective fee model, which is a different discipline entirely.
- `analytics` is GA4, GTM and UTM. This store's analytics are eBay's own reports, already wired
  into `analytics_report.py` and the Promoted Listings pull.
- `social` covers LinkedIn, X, Instagram, TikTok and Facebook. **Pinterest is not in its platform
  list**, and the store's off-eBay play is Pinterest pins built by `marketing_pins.py`.
  **TAKEN 2026-09-28** (owner yes), once charter goal 7 made Facebook and Instagram a channel,
  which removed this reason. Seven files only; `.claude/skills/social/VENDOR.md` records the three
  left out (listening, its source sheet, and reverse-engineering, for network recipes and
  scraping) and why. The other 48 stay declined.

**Revisit if:** the store acquires a website or a DTC channel, which would make `seo-audit`,
`analytics` and `cro` about that property instead of about the listings. Also revisit `image` if
gallery work ever moves to generated imagery; today every frame is own-composed with Pillow
deliberately, and the image question here was measured as image COUNT rather than image craft.
Do NOT vendor the set to "have it available": 50 auto-discovered skill descriptions would enter
every session's context, in a repo whose method is keeping the surface small.

### `Alishahryar1/free-claude-code` (declined 2026-09-17)

An API proxy that runs Claude Code / Codex / Cline class harnesses against a catalog of free and paid
providers. About 13 MB, 900 tree entries, 418 files under `src/`, 313 tests, plus a 1.6 MB tiktoken
blob.

Declined because there is nothing in it to consume. It contains **zero** agent-consumable artifacts:
no rules, no skills, no instruction files. Its only "subagent" hit is a transcript module. Its value
(multi-harness routing, provider fallback, terminal-output filtering) lives inside its own proxy
request path and is obtained by INSTALLING AND RUNNING it, not by copying files into a repo.

Two further reasons. It targets harnesses this repo does not currently use: the store's scheduled
routines are claude.ai routines, and this editing surface is VS Code Copilot. And it arrives with its
own credential and provider-terms surface, which is not a thing to pull into a repo whose `CLAUDE.md`
already spends paragraphs on credential handling.

**Revisit if** the owner decides to move the store's routine sessions to a different harness for cost
reasons. That is an environment decision taken outside this repo and on the owner's own machine. If
it happens, it does not become repo content.

### `antonio-clicktoclose/hormozi-claude-code-brain` (declined as a vendored set, cited as a reference, 2026-09-18)

A repackaging of Alex Hormozi's $100M material: 12 playbooks, 14 course transcripts, 5 prompt
templates, a copywriting framework file, and runtime hooks under `.agents/`, `.claude/` and
`.codex/`. About 730 KB, 183 stars.

**Declined as a vendored set for three independent reasons, any one sufficient.**

1. **No license.** The GitHub API returns `"license": null` and there is no LICENSE file, so
   default copyright applies.
2. **The content is copyrighted.** The playbook files carry an explicit notice: "Copyright (c) 2025
   by Alex Hormozi. All rights reserved. No part of this publication may be reproduced,
   distributed, or transmitted in any form or by any means... without the prior written permission
   of the publisher." The transcripts are a paid course. Copying either into this repo is
   redistribution, not integration.
3. **It ships runtime.** Hooks in three harness folders, which step 1 above says to leave behind or
   decline the set. Installing them would also mean editing `.claude/settings.json`, which step 6
   forbids.

**What was taken instead: a citation, not a copy.** `docs/marketing/hormozi-frameworks.md` maps
three of the twelve frameworks onto problems this store has already measured by other means. It
copies no upstream text. Framework names and the general shape of an idea are not copyrightable;
the expression is, so every sentence there is written for this store.

**Why only three of twelve.** The other nine assume sales calls, an email list, a subscription, a
service price you control, or a lead-gen system. This store has none of those and a measured
$313/month ceiling. Its binding problem is that nobody sees the listings, which is a hook problem
and a proof problem. Adding the rest would repeat the error recorded above for the 49 declined
`marketingskills`.

**The one part that was genuinely useful and is now in the root `CLAUDE.md`:** the upstream
clear-writing standard, rewritten in this repo's own words as the "Clear writing standard" section.
The upstream version pipes drafts through `.agents/hooks/plain_language.py`; that hook was
deliberately not vendored.

**Revisit if:** the store acquires a sales channel where a hook, an offer or a proof stack is
actually the binding constraint, which today it is not. Do NOT vendor the set to "have it
available": 12 playbooks and 14 transcripts would enter every session's context in a repo whose
method is keeping the surface small.

### `bradtraversy/design-resources-for-developers` (declined 2026-09-19)

A curated link list of web-development design resources: CSS frameworks, methodologies and
animations, React/Vue/Angular/Svelte/React-Native UI libraries, UI kits and design systems,
icons, icon fonts, logos, favicons, HTML templates, fonts, colour tools, stock photos and video,
vectors, mockups, image compression, browser extensions and online design tools. Roughly 900
links across 30 sections.

**Declined because about 85 percent of it is for building WEBSITES AND APPS, and this store has
no web property.** It is an eBay storefront plus a Pinterest presence. There is nothing to style,
nothing to lay out, and no front end to build.

**The 15 percent that looks relevant is the part that is actively wrong for this store.** Stock
photos and AI-generated imagery are the tempting sections, and they collide with a standing rule:
raw supplier frames already carry a not-as-described risk because they show other sellers'
branding, and a stock photo of a kayak seat we do not ship is that same defect with none of the
upside. This account sits at 81.8 percent with two negatives already, both fulfilment failures,
and a wrong-product complaint is precisely what it cannot absorb.

There is a second, sharper reason against decorative imagery: **the store's image hypothesis is
under test until 2026-10-16.** The dive-nav hero change (clean product, no text) is being read
against its own baseline, and adding backgrounds or stock elements to composed frames would
confound the one image experiment this store has.

**And the deeper reason is that listing craft is not the constraint.** `docs/competitor-research.md`
and the Aug-4 read measured titles, aspects and promoted bids all flat; the binding constraint
measured 2026-09-19 is EXPOSURE, at about 1,176 impressions a month store-wide and roughly 36 per
listing. A resource list that makes listings prettier addresses a variable the data says does not
move. Same category as the 25 percent bid A/B: real effort against the wrong lever.

**The genuinely useful finding came from CHECKING it, not from the list itself.** It prompted a
measurement that did matter: our Pinterest pins were stored at **500x500 (ratio 1.00)** while
Pinterest's feed is built for **2:3 (0.67)**, so every pin was giving up about a third of its
vertical space. That is now fixed with `compose_pin_images.py`, which builds a 1000x1500 frame per
listing from the hero PNG the listing already publishes, using the Pillow pipeline already in the
repo. No external resource was needed, which is the point.

**Revisit if:** the store ever gets a real website, or if a lane is chosen that genuinely cannot be
photographed from supplier frames. Neither is true today.

### The 2026-10-03 search for warmer leads: two taken, six declined

The owner asked for skills or repositories that bring more and warmer leads, alongside the
Metricool, Canva and vidIQ connectors being weighed. `pinterest-seo` and `hooksmith` were taken
(Installed table). Each of these was read, and declined:

- **`kostja94/marketing-skills`** (MIT, 172 skills): 102 of them are website pages, Google search
  and page components, and its Pinterest skill is 64 lines quoting percentages with no source.
  Revisit if the store gets a website.
- **`jmsktm/claude-settings`** (ID8Labs, 250 skills plus hooks and scripts): the four skills read
  were each 127 lines of the same template text. Its README says MIT but there is no LICENSE
  file. No revisit.
- **`psaxde/skills` (`pinterest-content-ops`)**: the most careful Pinterest workflow found, but it
  publishes by operating Pinterest's website in a signed-in browser, which Pinterest's rules
  forbid (`docs/marketing/growth_sop.md`, the parked `pinterest_pins_ui.py`), and it has no
  license. Revisit only if it gains an API route and a license.
- **`agricidaniel/claude-repurpose`** (MIT): built to turn articles and videos into posts through
  its own orchestrator and scripts, with AI image generation. Not product pins.
- **`bradautomates/head-of-content` (`video-content-analyzer`)**: sends videos to Google's Gemini
  API, which needs a key and a network path. vidIQ's own Reel analysis covers the same need if
  the owner connects vidIQ.
- **`canva-sdks/canva-claude-skills`** (Apache 2.0, Canva's official set): its resize sizes are
  Facebook, Instagram and LinkedIn (no 2:3 pin) and its bulk tool needs Canva Enterprise, while
  the store builds its images in code. Revisit if the owner connects Canva and designs there.

Lead-generation skills for selling to businesses (prospect lists, cold email) were also passed
over: this store sells to eBay shoppers.

### Film judges: Higgsfield's Virality Predictor and Google Gemini, tested on our own Reels (2026-11-26)

The owner asked for "a skill, a repo, tool, ect. that knows what a good video looks like and can judge it's own
work". A search found none with published proof for an account this small (shortlist: Higgsfield's Virality
Predictor, Gemini video input, LMM-EVQA, VideoScore2, vidIQ). Two were tried on the posted Reels, whose views are known:
- **Higgsfield Virality Predictor:** not free. One posted film (im-84) was uploaded; it answered "Requires basic plan
  or higher." The account holds 0 credits on the free plan; nothing was charged.
- **Gemini, free key** (`GEMINI_API_KEY` in `.env`, made by the owner 2026-11-26; free tier: 20 requests a day for
  each model, and Google may use what is uploaded). Scored one film at a time (gemini-3.6-flash), it rated all 7
  films it reached 8 or 9 out of 10 for stopping the scroll and guessed 15,000 to 45,000 views; they had 151 to 263.
  Asked to rank all 37 posted Reels against each other in one request, blind (neutral labels, no names or views;
  gemini-3.8-flash), its top 9 held 0 of the 9 films over 800 views; the hits sat at places 15 to 33 of 37, and
  im-84, since-2009 and dad-instant, the three most seen, were in its bottom 9. A random pick does that badly 5.6%
  of the time. It favoured "audible laughter" and "pattern interrupts"; what travelled was three plain openings
  (`experts/brands/old-man-winter/results.md`, 2026-11-24). One ranking run: a reading, not proof.
- **Verdict:** neither judges whether a film will travel. Gemini may still help spot craft faults (it named the
  glove warp in lift-laugh at 1 s unprompted); that use is untested against a list of known faults.
- **Revisit:** a tool that publishes how well it predicts views on accounts under 10,000 followers, or our own posted
  Reels passing about 100, when a judge could be tested again on the same blind ranking. The scripts were scratch work
  and are not kept.

### `h4ckf0r0day/obscura`, a headless browser for AI agents (tried and declined 2026-12-06)

The owner sent a Reel ("Claude 40 times faster at browser tasks with this free browser on GitHub") and said "Yes, run
obscura". Apache-2.0, Rust, 39,082 stars; Cloudflare's Kitesurf blog post links to it. Tried: release v0.2.8, plain
Windows build (`obscura-x86_64-windows.zip`, 72.7 MB, sha256 matched the release's SHA256SUMS). Its "stealth" build
was not tried: getting past a site's bot checks is off limits (CLAUDE.md rules; eBay, Instagram, AliExpress terms).
- **Speed, 20 public pages from our Up Again research** (our page, 5 dog stair shops, 4 forums, 10 articles), Chromium
  145 through Playwright against Obscura: one page at a time 136.6 s Chrome, 251.1 s Obscura (Obscura started a new
  process per page; Chrome kept one open); 10 at once 71.3 s Chrome, 38.7 s Obscura. Newsweek pages took 4.3 to 8.8 s
  in Chrome and 20.1 to 28.0 s in Obscura. The Reel's "40 times" is not in the project's own table (about 10 times on
  test pages) and did not show on real pages.
- **Same text as Chrome on 11 of 20** (one a near-empty page in both). Obscura failed 7 that Chrome read: the Senior
  Snout, Ramply and Urban Tail Co. product pages answered "Verify your browser"; two Discourse forums (mst3k,
  straightdope) gave 120 characters against Chrome's 212,577 and 3,001; one iHeartDogs article timed out at 30 s;
  Yahoo gave about half the text. Both failed the same 2 (Mumsnet, ArcaMax: 30 s timeouts). Chrome was blocked on none.
- **Phone picture of upagaindogs.pages.dev at 375 px** (over its CDP server): sections, prices and the sticky bar
  were right, but it drew the page in its own fallback fonts, so lines wrap differently and the page came out 5,270 px
  tall against Chrome's 5,491. Not a stand-in for what a buyer's phone shows.
- **Verdict:** declined. Slower or emptier than the Playwright Chromium already in use on the pages we read, and it
  cannot open the signed-in sites (Instagram, Ad Library). Not installed, not added as an MCP server.
- **Revisit:** a job that reads hundreds of plain public pages at once, where its 10-at-once speed would count. The
  test scripts were scratch work and are not kept.

## Adding a new vendored set

1. Prefer a set that is markdown only. If it ships runtime code, hooks or a plugin manifest, vendor
   the prose and leave the runtime behind, or decline the set.
2. Pin a commit SHA. Never a branch.
3. Keep files byte-identical, and verify with sha256 against the pinned commit rather than by eye.
4. Write a `VENDOR.md` beside it: source, pin, date, licence, what was copied, what was deliberately
   left out and why, the precedence rule, and what it can touch.
5. Add a row to the table above and one nav-map line in the root `CLAUDE.md`.
6. **Never edit `.claude/settings.json` to install one of these.** If a set needs a settings change,
   that change belongs to the owner.
