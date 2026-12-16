# Up Again: the inputs that could carry the brand alone, tested fast, then doubled (plan, 2026-12-14)

**Owner, 2026-12-14:** "Find the highest leverage inputs for Up Again that over a long enough time period have the
highest likelihood of making all other inputs irrelevant. If any tools are required, download them or tell me if you
can't or if something can only be done on the computer. Otherwise use all available tools. These inputs should be
tested properly, with iteration loops as fast they require. Once everything is set, on a reasonably high volume of
inputs, double down the amount of input on the highest yielding ones."

Date checked with `curl -sSI https://api.ebay.com`: Mon, 14 Dec 2026. Calendar item: `up-again-leverage-plan`.

## 0. The answer in short (Claude's reading, the scoreboard decides)

**Where it stands, 2026-12-14** (`python gift_counts.py --up-again`, our own checks left out): 0 paid orders. 156 page
visits from 2026-12-03 to 2026-12-14 (other 128, ig 13, fb 8, gs 5, dm 2). 3 PayPal checkouts opened, all on
2026-12-11 (gs 1, other 2), 0 paid. 6 followers (read 2026-12-13). 25 Reels: median 136 views. Every film since
2026-12-04 is drawn in code (each imports `ink`). Of the 8 drawn films posted 2026-12-07 and 12-08, three reached over
1,000 (her-back, bed-days, his-chew, skip 25.7% to 30.5%) and five reached 109 to 123 (his-spot, never-use-them,
floor-bed, things-she-tried, his-system). So the lead is **the story, not the drawn style**. Sends 2, saves 4 on all 25.

An input can make all the others irrelevant only if it can bring buyers without a ceiling and without the owner's
hours. Four could, in principle:

| | Input | Why it could carry everything | What is measured |
|---|---|---|---|
| A | **Search capture**: Google Shopping free listings and one page aimed at what buyers type | Buyers already looking, free, compounds as the page ranks | OpenSEO, US, a month, 2026-12-14: dog stairs for bed 22,200; dog steps for bed 22,200; dog stairs 18,100; dog ramp for bed 14,800; dog steps 9,900; pet stairs 6,600; foam dog stairs 5,400; dog stairs for high bed 3,600; dog stairs for small dogs 2,900; **dog stairs for older dogs (our page's phrase) 70**. Keyword difficulty 0 to 6. Google mobile page one for "dog stairs for bed": a Shopping "Popular products" block above the results, and **#1 is funnyfuzzy.com, a small brand**, then amazon, chewy, petmakerbrand, royalramps, target, walmart. Our 5 Shopping visits gave 1 of the 3 checkouts (a handful: a lead). **The demand is measured; our ability to capture it is not** (a new domain; Shopping refused twice for Misrepresentation). Its fast number, once the listings are approved: gs visits a day |
| B | **Films whose story earns sends** | Each film recruits the next audience; no ceiling | 3 of 8 drawn films of 2026-12-07 and 08 past 1,000 reach, 5 at 109 to 123: a lead about the story (a number, a nightly cost, a person; an old dog's stubborn dignity), confounded by the books test, not verified. Verified against films as a sales channel: on the mask brand about 25,100 views gave 0 payments (`experts/brands/up-again/carried-over.md` section 1) |
| C | Paid ads, once the page's sale rate is known | Scales with money | Held: META_AD dial "never"; owner, 2026-11-16, "Paid ads can resume once I'm getting consistent sales". Arithmetic: at about $0.95 a click (OpenSEO), a sale every 43 clicks or better (2.3%) keeps a click under the $42.52 a set leaves **before PayPal's fee**, which is not read yet, so the true line is stricter |
| D | Creators | Borrowed audiences | Parked: owner, 2026-12-08, "no free sets" |

**The multiplier every input passes through: the offer and the checkout.** $69 against an Amazon twin at about $36
that the page itself names; 6 of 10 test buyers left at that line (synthetic, `docs/upagain-funnel-stress-test-2026-12-08.md`).
3 checkouts opened, 0 paid, and nothing records where those 3 stopped.

**Ranking for "most likely to make all others irrelevant over a long time":** A first (the largest measured demand,
buyer ready, free, a small brand already holds #1; our capture of it untested); B second (no ceiling, but unproven at
turning views into buyers); the
offer and checkout as the multiplier on both. C stays parked on the owner's own condition, D on the owner's words.

**So this plan builds three engines and one scoreboard:**
1. **Search capture (A):** the Merchant Center third review (owner), and a "dog stairs for bed" page.
2. **Film factory (B):** drawn films made from a spec file with no new code, so story tests can run at volume, read
   at 24 hours by the hourly runner, every film with its own link tag.
3. **Checkout watch:** plain totals of where opened checkouts stop (approved, cancelled, error, paid), no identifiers.
4. **Scoreboard:** every input's yield in one command, and the double down rule written below before any data.

## 1. Goal and done

**User story.** As the owner, I want Up Again's time and money to go to the few inputs that bring paying buyers,
found by fast, honest tests and then given twice the volume, so that one or two inputs carry the brand and the rest
can stop.

**Acceptance criteria**
- **AC1 Scoreboard.** `python upagain_inputs.py` prints, for each input (shopping, search-page, film-ig, film-fb,
  film-yt, dm-dog, other) over the last 7 and 28 days: page visits, checkouts opened, paid, and which of those is the
  deepest step with at least 5 events; then the double down verdict by the rule in section 1a. It exits 1 when it
  cannot read a source, and never prints a guess in place of a missing number.
- **AC2 Every film has its own link tag.** count.js keeps a tag of the form `d` or `y` plus three digits (`d012`,
  `y012`) and the tags `sp` and `yt`, beside its fixed list (today `?src=yt` lands in "other": TAGS at count.js:22 lacks it). The DOG message link carries `d` plus the commented film's code;
  a YouTube Short's link carries `y` plus its code. Tags fit the page's 8 character cut (`public/dog-stairs-for-older-dogs.html:616`).
- **AC3 No late reads.** Every Up Again Reel gets one stored read taken 24 to 30 hours after it posted, made by the
  hourly runner, in `product data/upagain_reads.jsonl`. (Late reads are this brand's most repeated fault: the books
  test was read 4 days late, `experts/brands/up-again/results.md` 2026-12-12.)
- **AC4 The cloud renders drawn films.** `requirements.txt` lists soundfile and opencv-python-headless; no Up Again
  film script writes to a Windows path; `python brand/reels/up-again/reel_her_back.py --at 2.0` writes its still under
  the folder named by env `WB8_SCRATCH`, else the system temp folder.
- **AC5 Film factory.** `python brand/reels/up-again/spec_film.py <spec.json>` renders a drawn film from a JSON spec
  with no new code, `studio.check` returns no problems, and `pieces.gate` passes. Proven by three specs.
- **AC6 Search page.** `cloudflare/upagain/public/dog-stairs-for-bed.html` aims at the 22,200 a month query family;
  every claim on it is on `experts/brands/up-again/product.md` or the live page already; it counts its visits and
  passes src `sp` to pay create and capture, unless the address carries `?src=test` (our own checks); it carries the
  live page's contact block; it is live only after the owner's yes.
- **AC7 Checkout watch.** The page counts, as plain daily totals by tag like every other count, each PayPal button
  outcome: `approve` (the buyer approved in PayPal), `cancel` (closed the PayPal window), `error`; pay.js already
  counts `buy` (opened), `paid` and `notus`. No order id or other identifier is stored (the privacy page,
  `cloudflare/upagain/public/policies.html` about line 60, promises "no IP address, cookie or other identifier").
  `python gift_counts.py --up-again` then shows where opened checkouts stop; `approve` without `paid` is a fault of ours.
- **AC8 Rounds and doubling are written first.** Each film round is registered in `product data/brand_ab.json` before
  its first post; the weekly reallocation is written in `product data/upagain_inputs.json` with its date and numbers.

### 1a. The double down rule (written 2026-12-14, before any data)

- **Yield** of every input is counted at **one shared step**: the deepest step (paid, else checkouts opened, else
  page visits) at which every input being compared has at least 5 events in the window. Inputs are never compared
  at different steps. Fewer than 5 at page visits: "too few to read", with the counts.
- **Cost** (owner minutes a week and dollars, logged per input in `product data/upagain_inputs.json`) is not divided
  into yield: it is a tie break, and a veto: an input that needs more than 60 owner minutes a week, or any dollar,
  is doubled only with the owner's yes. Claude's time is not counted.
- **Weekly** (calendar `up-again-inputs-week`, Mondays, from 2027-01-04): rank by yield. The top input gets **twice
  its volume** next week: films, the winning arm's share of the film slots doubles; search, one new page for a
  **distinct** question (ramp or stairs, which bed height), never near copies of one page (Google reads those as
  doorway pages), or one new Shopping title; platforms, the next platform. One film slot a day always stays for a new
  big lever (`docs/testing.md` step 3).
- **Stopped only after its own read window:** a film arm after its round; Shopping 14 days after approval or 100 gs
  visits; the search page 28 days in Search Console. An input at zero at the shared step after its window stops.
- A winner is repeated once before it is called verified (`docs/testing.md` step 7). A null result is said as null.
- **"Everything is set"**, before which nothing doubles: CP0 to CP2 done and checked; at least 14 days at 3 films a
  day (about 42 films); the search page has 28 days in Search Console; the Shopping listings are approved or
  refused a third time. Until then the scoreboard only reports.

### 1b. How fast each loop turns

| Input | Number that judges | Loop | Why that speed |
|---|---|---|---|
| Films (B) | skip rate first (verified, carried-over.md), then sends plus saves per 100 reached, then tagged visits per 1,000 views | daily read; one big lever round = 8 days, 2 arms, 1 film an arm a day, 8 films an arm, plus 1 film a day for a new lever | 3 a day keeps room under the charter's 4 posts of any kind (`up_again_posts_per_day`); 8 an arm is the most the who test's 10 point skip line has been read at |
| Shopping (A) | gs visits a day, then checkouts per gs visit | daily; one listing title change per 14 days | listings are approved or not; then each title is one lever |
| Search page (A) | Google impressions and clicks by query (`gsc.py --up-again`) | weekly; first read at 28 days | Google needs weeks to rank a new page |
| Offer and checkout | where each unpaid checkout stopped | within 24 hours of each | at about 13 visits a day a page split test needs over a year (brand_ab.json `up-again-price-89-2026-12` kill_condition: about 5,000 visits a price), so the page is fixed by measure and judge, never by an unreadable split test |

### 1c. What only the owner can do (each a plain yes or an action)

1. **Merchant Center: request the third review** (Setup and policy issues, Misrepresentation). DONE by the owner 2026-12-14 about 07:30 UTC; answer due about 2026-12-17. Allowed since
   2026-12-13; the fix it waited for went live 2026-12-12 (calendar `up-again-merchant-center`). In the owner's
   browser, or Claude in the built-in browser on the owner's computer. Not reachable from a cloud session.
2. **Three deploy cards (CP1), one yes each, not before 2026-12-30** (after the page trust read of 2026-12-29 and
   after Google answers the third Merchant Center review; calendar.json about line 3634 says to read Google's help on
   site changes during a review first): (a) the Pages deploy: count.js tags and outcome counts, the page's button
   outcomes, the new search page; (b) the DOG worker deploy, `deploy.py --upagain-on --commit` (never `--off`; without
   `--upagain-on` DOG goes off); (c) the film code backfill into KV (25 keys).
3. **One yes for 3 spec films a day** from 2026-12-24 (after the who test reads and the hand-posted carousels of
   12-21 to 12-23), with one yes a week for that week's batch card. The charter's 4 a day counts posts "of any kind"
   (`up_again_posts_per_day`, review 2026-12-27) and `reel_schedule.py` does not enforce it, so the lead counts every
   Reel, carousel and Story (the daily re-share Story aside, as the charter says) against 4 before adding a row.
4. **YouTube:** either the owner adds the three `YOUTUBE_*_UP_AGAIN` keys to this cloud environment's secrets so
   Shorts post from the cloud, or Shorts post from the computer. The key may expire about 2026-12-19
   (`docs/up-again-youtube-ready-2026-12-13.md`). The owner also picks which films go (refused so far: his-chew,
   bed-days, her-back).
5. **Later, optional:** an Up Again TikTok account on the phone (one more cross-post per film).

Parked by the owner's own words, not by this plan: paid ads (C), creators (D).

### 1d. Tools

- **Installed in this cloud container 2026-12-14:** soundfile 0.14.0 and opencv-python-headless 5.1.0. With them
  `reel_her_back.py --at 2.0` rendered a correct still here (it was looked at). T0.1 puts them in `requirements.txt`;
  the session start hook installs it in every new session (`.claude/hooks/session-start.sh:19`).
- **Available and used by this plan:** OpenSEO (keyword volume, SERP, rank tracking; credits, ask before a batch over
  2,000), `gsc.py` (Search Console), the PayPal keys (read only order status), the Cloudflare API token (KV), the
  Meta tokens (Reels, Stories, Page, DM worker), ElevenLabs (a voice, if a film round tests "a human sound in the
  first second", carried-over.md section 3).
- **Not needed:** Higgsfield and Gemini video (the drawn style is the lead and is made in code), Canva.
- **Computer or phone only:** YouTube keys (until item 4), Gemini video, Instagram posts with licensed music and the
  hand-posted carousels, Merchant Center, TikTok sign up, profile edits.

## 2. Read first

| Read | Lines | Why |
|---|---|---|
| `CLAUDE.md`, `docs/rules/every-write.md` | all | no dashes, one yes per live action, slow velocity |
| `docs/testing.md` | 24 to 50, 64 to 75 | the loop every test follows; Up Again rows |
| `experts/brands/up-again/carried-over.md` | 17 to 54, 78 to 89 | verified, never tested, how Up Again tests films |
| `experts/brands/up-again/results.md` | 63 to 94 | the books test and the three 1,000 view films |
| `experts/brands/up-again/who-film-test.md` | all | the running test; its win line is the film round's model |
| `experts/03_virality/METHOD.md` | 5 to 31 | the four answers before any film is made or shown |
| `experts/brands/up-again/product.md` | all | the only claims a page or film may make |
| `cloudflare/upagain/functions/count.js` | 22, 29 to 36, 38 to 40, 48 | the tag list, `source()`, the KV key |
| `cloudflare/upagain/functions/pay.js` | 78, 94, 110, 125 to 126 | buy, notus, paid counts; src read |
| `cloudflare/upagain/tests/count.test.mjs`, `pay.test.mjs` | all | test style: plain node with node:assert |
| `cloudflare/upagain/public/dog-stairs-for-older-dogs.html` | 600 to 640 | how the page sends src (cut to 8 at 616) and calls pay |
| `cloudflare/dm-worker/worker.js` | 27, 33, 100 to 110, 141 | the DOG link, `textFor`, where the media id is dropped (:103) |
| `cloudflare/dm-worker/deploy.py` | 18, 41 to 52 | deploy through the API; `--upagain-on` or DOG goes off |
| `gift_counts.py` | 18 to 54 | `counts()` reads KV, `main()` prints |
| `brand_post.py` | 379, 983, 1723 to 1750 | `call`, the YouTube `?src=yt`, `status` (writes the record at :1748) |
| `meta_post.py` | 712 to 790 | the only account insights reader (website_clicks), and FB Reel plays at 740 to 744: copy for Up Again |
| `reel_schedule.py` | 119 to 167, 170 to 188 | `cmd_run` posts (publish :145, facebook_reel :160) and writes brand_posts.json (:151, :165) |
| `brand/reels/studio.py` | 62, 121, 174 to 230, 332, 387 | Sound, render, check, caption, sequence |
| `brand/reels/up-again/ink.py`, `dog.py`, `anim.py` | public functions (ink :53 to 480; dog :42 to 294) | the shared drawn look and the dog rig |
| `brand/reels/up-again/reel_her_back.py` | 23 to 36, 167 to 267 | a whole drawn film: LINES, CUTS, `acting`, `shapes`, `frame`, `sound`, the `__main__` gate |
| `brand/reels/up-again/reel_bed_days.py` | 107 to 141, 611 to 658, 773, 849 to 892, 928 to 1035 | the climb, the arc, the old dog drawing |
| `brand/reels/up-again/reel_his_chew.py` | 46 to 67, 269 to 484 | the toy, the dog bed, its camera |
| `brand/reels/up-again/reel_stubborn_dog.py` | 970 | `end_card(tau)`, shared |
| `brand/reels/up-again/person.py`, `sketch.py` | public functions | her-back's person and bed-days' sketch lines, used by the scenes |
| `pieces.py` | 27, 163 to 172, 193 | stages, `new`, `--selftest`; `gate` blocks a piece without its stage files |
| `product data/brand_ab.json` | 1402 to 1422 (a film test to copy); 1422 to 1447 (a search measure) | test entries; also read `dog-comment-2026-12` and `up-again-page-trust-2026-12`, which CP1 must not confound |
| `cloudflare/upagain/public/policies.html` | about 55 to 64 | the privacy promise every count must keep |
| `.claude/hooks/session-start.sh` | 19 | installs requirements.txt each session |
| `product data/autonomy/calendar.json` | 4029 to 4039 | a calendar item with a `check` to copy |
| `docs/upagain-redo-cloud-tasks-2026-12-12.md` | 1 to 60 | why Merchant Center refused, what was fixed |

## 3. Tasks

A task owns only its files. No two tasks in one checkpoint share a file. Sub-agents never run git, never deploy,
never post, never write to calendar.json, brand_ab.json or any live system.

### Checkpoint 0: the ground (nothing live changes; all four tasks in parallel)

**T0.1 Cloud can render.** Files: `requirements.txt`; the 15 `brand/reels/up-again/reel_*.py` whose `OUT` is a
`C:/Users/...` path (`grep -l 'C:/Users' brand/reels/up-again/*.py`).
- Add `soundfile` and `opencv-python-headless` to requirements.txt.
- Replace each `OUT = Path(r"C:/Users/...")` with `OUT = Path(os.environ.get("WB8_SCRATCH", tempfile.gettempdir())) / "anim" / "<film>"`, adding the two imports. Change nothing else in those files.
- Pitfall: running a film script with the old OUT on Linux makes a folder literally named `C:` inside the repo (it
  happened 2026-12-14 and was removed). Pitfall: do not render full films in the check, only `--at` stills (minutes).
- Proof: `python brand/reels/up-again/reel_her_back.py --at 2.0` prints a path under the temp folder; `git status`
  shows no `C:` folder.

**T0.2 Reads at 24 hours.** Files: `upagain_reads.py` (new); `reel_schedule.py` (only the end of `cmd_run`, :119 to 167).
- `upagain_reads.py run`: for each `up-again` row in `product data/brand_posts.json` (posting time is the row's `at`) posted 24 to 30 hours ago with
  no line yet in `product data/upagain_reads.jsonl`, read its insights with `brand_post.call(brand, "GET",
  f"{id}/insights", metric=...)` (copy the metric list from `brand_post.py:1728` to 1731) and append one JSON line:
  film, id, at, read_at, hours, late, views, reach, skip_rate, avg_watch (milliseconds, as Meta gives it), saves,
  shares, comments, fb_plays. Also read the
  Facebook copy's plays the way `meta_post.py:740` to 744 does, when the row has `fb`.
- `upagain_reads.py --selftest`: a fixture of 3 rows at 23, 25 and 31 hours picks only the 25 hour row, with Meta
  calls stubbed.
- Late reads (added 2026-12-14 at CP0's start, so the pitfall below is buildable): a row posted on or after
  `READS_FROM` (a constant, 2026-12-14T00:00:00Z) that is past 30 hours with no read is read at once and stored with
  its real `hours` and `"late": true`. A row posted before `READS_FROM` and past 30 hours is history and is never
  read. The selftest's 31 hour row is posted before `reads_from`; a second case with a 40 hour row posted after it
  must be picked with `late` true.
- In `reel_schedule.cmd_run`, call `upagain_reads.run()` on every run, also when nothing is due to post, inside
  try/except that prints and never stops the run.
- **Lead's step, owner's yes:** the hourly scheduled task (was `trig_01EmBtmHvQj6WwZ4SUQLKJEf`, replaced 2026-12-14 by `trig_01Di7N5VJyeS8N7phFZ52h3u`) today stops when nothing
  is due and commits only brand_posts.json and brand_stories.json. Its prompt must run `reel_schedule.py run --commit`
  every hour and also commit `product data/upagain_reads.jsonl` (and, from CP1, `product data/upagain_filmcodes.json`),
  or reads are lost each run. Show the owner the new prompt, then `update_trigger`.
- Pitfall: do not call `brand_post.status`, it rewrites brand_posts.json (:1748).
- Pitfall: the hourly runner is a Claude scheduled task and has stalled twice on the weekly usage limit (calendar
  `reel-runner-without-claude`, 2026-12-04 and 2026-12-10). A read missed in a stall is taken late, marked with its
  real `hours`, and the scoreboard says it is late; it is never stored as a 24 hour read.

**T0.3 Counts as JSON.** File: `gift_counts.py` only.
- Add `--json`: prints `{"namespace": str, "since": "YYYY-MM-DD", "rows": [{"day": "YYYY-MM-DD", "event": str, "pack": str, "src": str, "n": int}]}`, our "test" rows kept and marked by src so the reader drops them. Existing output unchanged.
- Proof: `python gift_counts.py --up-again --json | python -c "import json,sys; d=json.load(sys.stdin); assert d['rows']"`; `python gift_counts.py --up-again` prints as before.

**T0.4 The scoreboard.** Files: `upagain_inputs.py` (new), `product data/upagain_inputs.json` (new).
- The ledger holds the inputs, each tag that maps to it (gs to shopping; sp to search-page; ig to film-ig; fb to
  film-fb; yt and `y` codes to film-yt; dm and `d` codes to dm-dog; anything else to other), the owner
  minutes and dollars logged per week, and a `decisions` list for the weekly verdicts.
- `python upagain_inputs.py` runs `gift_counts.py --up-again --json` (the schema in T0.3; build against a fixture so
  T0.3 and T0.4 run in parallel), joins `upagain_reads.jsonl` for film numbers, prints the AC1 table and the verdict by
  section 1a. Exit 1 when a source cannot be read; a missing `upagain_reads.jsonl` is "no reads yet", not a failure.
- `--selftest`: a fixture where shopping has 6 checkouts and films 1 must rank shopping first and say "twice the
  volume: shopping"; a fixture with fewer than 5 events everywhere must say "too few to read" for each.
- Added 2026-12-14 at CP0's start: `other` (untagged visits) is shown but never ranked, since it has no lever to
  double. The ledger holds `"set": false`; while false the verdict is printed under "Not set yet (plan 1a): report
  only, nothing doubles", and the lead flips it when section 1a's "everything is set" holds. Inputs under 5 visits
  are listed as "too few to read" and left out of the shared step.
- Added 2026-12-14 at CP0's check: the ledger holds `"counts_from": "2026-12-08"` and no window starts earlier,
  said in the window line, because count.js drops robot and test browser visits only from that date (count.js:10
  to 14). Costs not logged mean "doubled only with the owner's yes", never zero.

### Checkpoint 1: one tag per film, and the checkout watch (code now; live only on the three cards of section 1c item 2, not before 2026-12-30; all five in parallel)

Before any CP1 deploy, the lead amends the running tests in brand_ab.json so nothing is confounded: `dog-comment-2026-12`
counts `d` codes as `dm`; `up-again-page-trust-2026-12` leaves out `sp` visits; `up-again-search-answers-2026-12`
notes the new page's start date (it may take queries from the measured page).

**T1.1 count.js: film tags and checkout outcomes.** Files: `cloudflare/upagain/functions/count.js`, `cloudflare/upagain/tests/count.test.mjs`.
- In `source()` (:29 to 36) keep TAGS and also accept `/^[dy][0-9]{3}$/`, `sp` and `yt`. Anything else falls back as now.
- Accept the page's checkout outcome events `approve`, `cancel`, `error` as counted events (same key form, :40), so
  they land as plain totals like `visit`.
- Tests: `d012`, `y003`, `sp`, `yt` kept; `d12`, `x012`, `d0123`, `<script>` dropped; the three events counted; an
  unknown event refused.

**T1.2 The page reports checkout outcomes.** File: `cloudflare/upagain/public/dog-stairs-for-older-dogs.html` (the
PayPal button script only, about :600 to 640; no word, layout or offer change: the page freeze and the trust test).
- In the PayPal button's `onApprove` (before capture), `onCancel` and `onError`, send the outcome event to the
  counter with the same src the page already sends (:616). No id, no buyer data.
- Proof: a local node check that loads the script's handlers with a stubbed `fetch` and sees the three calls; the
  lead reads the diff and confirms nothing visible changed.

**T1.3 The DOG link names the film.** Files: `cloudflare/dm-worker/worker.js`, `cloudflare/dm-worker/worker.test.mjs`, `cloudflare/dm-worker/deploy.py`.
- At :103 keep the media id on each comment (`media: m.id`). Before `textFor`, read KV `code|<media id>` from a
  binding to the Up Again counts namespace (its id is in `gift_counts.py:18`; add the binding in deploy.py :41 to 45);
  if found, the link's src is `d` plus the code's three digits, else `dm` as now. Messages (:141) keep `dm`.
- Tests for both cases. Pitfall: deploy.py sets DM_LIVE_UPAGAIN to "0" unless `--upagain-on` (:18, :44); without
  `--commit` it is a dry run. Today DM_LIVE and DM_LIVE_UPAGAIN both read 1.

**T1.4 Film codes.** Files: `filmcodes.py` (new); `reel_schedule.py` (`cmd_run` only; T0.2 touched it in CP0, so
this starts after CP0's commit).
- Every Up Again Reel gets a three digit code in posting order by the row's `at` (backfill: the first posted is 001),
  stored in `product data/upagain_filmcodes.json` (film, id, code). `filmcodes.assign(row)` is called from `cmd_run`
  after a post, inside try/except.
- Writing codes to KV is **off by default** (`UPAGAIN_FILMCODES_KV=1` turns it on): until card (b) and (c) are
  approved the runner only writes the JSON file. The backfill to KV is `python filmcodes.py --sync`, the lead's step
  on card (c).
- `python filmcodes.py --selftest`: codes unique, stable on rerun, three digits; with the flag off no network call.
- Added 2026-12-14 at CP1's start: the `code|<media id>` keys share the counts namespace, and `gift_counts.py`
  splits every key into 4 parts (a 2 part key stops it with a traceback). So T1.4 also owns `gift_counts.py`:
  `counts()` leaves out keys that start with `code|`, checked in filmcodes' selftest. T1.2 and T1.5 each own one new
  test file (`cloudflare/upagain/tests/page-outcomes.test.mjs`, `search-page.test.mjs`) for their proofs. T1.5
  copies the live page from its committed copy, not the file T1.2 is editing. deploy.sh runs only pay and count
  tests (:18 to 19), so T1.1 also owns `cloudflare/upagain/deploy.sh` to add the two new test files, each guarded
  by a file check.

**T1.5 The search page.** Files: `cloudflare/upagain/public/dog-stairs-for-bed.html` (new), `cloudflare/upagain/public/sitemap.xml`.
- Copy the structure, contact block and buy button of the live page; title and first heading for "dog stairs for
  bed"; answer the questions on Google's page one ("Is a ramp or stairs easier for a dog?", "What are the best dog
  ramps for beds?") only from product.md and the two PetMD articles the live page already names; src `sp` on the
  counter call and on pay create and capture, overridden by `?src=test`; canonical to itself. Add it to sitemap.xml.
- Do not touch the live page (T1.2 owns its script; the trust test reads 2026-12-29). Put the same three checkout
  outcome calls as T1.2 (events `approve`, `cancel`, `error`, src `sp`) in this page's own PayPal button script.
- Pitfall: no claim the record does not show; no dashes; no borrowed ratings (removed 2026-12-12 for Google).
- Proof: the lead serves it with `bash cloudflare/upagain/deploy.sh draft` after CP1's tests pass (deploy.sh runs
  the tests, so not while T1.1 or T1.2 are mid edit), opens it with `?src=test`, and checks it counts as `test`.

The YouTube description link (`brand_post.py:983`, `?src=yt`) gains `y` plus the film code in CP2 (T2.4), once the
codes exist; its selftest at :2059 and the text at :1025 move with it.

### Checkpoint 2: the film factory (T2.1 to T2.3 in parallel against the interface below; T2.4 after CP1's commit)

Interface, fixed here so all three build at once:
- `brand/reels/up-again/scenes.py` exports `SCENES: dict[str, Scene]`, where a `Scene` has
  `params: dict` (its default params, each documented in the scene's docstring) and
  `draw(t_local: float, dur: float, params: dict) -> tuple[list, anim.Camera]`: the ink shapes and the camera for
  that moment (each winner sets its own camera: her-back :211, bed-days :905 and :921, his-chew :380 to 429).
  `scenes.frame(shapes, cam, t) -> numpy RGB array` calls `ink.draw(shapes, cam, tc, k)` and `ink.finish(im, t)`.
- A spec is JSON: `{"film": "slug", "piece": "slug", "seconds": float, "beats": [{"scene": name, "from": s, "to": s,
  "words": [str, str], "params": {}}], "end_card": true, "sound": {"ticks": bool, "bell_at": s}}`. Unknown keys and
  unknown scene names are refused with a plain message.
- Spec paths resolve from the repo root or as given; film and piece slugs of specs are new (never her-back, bed-days
  or his-chew: rendering would overwrite those films and their `4-cut.md`).

**T2.1 Scene library.** File: `brand/reels/up-again/scenes.py` (new). Lift the drawing from the three winners into
named scenes: `waits-by-bed` (his-chew), `owner-lifts` (her-back :167 to 214, with `person.py`), `climbs-steps`
(bed-days :611 to 658), `settles-on-bed` (bed-days :849 to 892, with its old dog drawing :215 to 299 and `sketch.py`),
`toy-bedtime` (his-chew :315 to 429). Copy, do not import the reel files. Proof: `python brand/reels/up-again/scenes.py
--stills` writes one still per scene to the scratch folder; the lead looks at each.

**T2.2 Engine.** File: `brand/reels/up-again/spec_film.py` (new). Reads a spec, times beats, draws words with
`studio.caption`, builds sound with `studio.Sound`, adds `end_card` (copied from `reel_stubborn_dog.py:970`), runs the
gate as `reel_her_back.py:249` onward does (`pieces.gate`, `pieces.unlisted`), renders with `studio.render`, then
`studio.check(mp4, cuts=...)` with cuts at beat edges. Flags `--at t`, `--sheet`, `--no-gate` (only for its own
selftest). Proof: `python brand/reels/up-again/spec_film.py --selftest` renders a 6 second spec against an in-file
stub scene library (not a file named scenes.py) with `--no-gate`, and `check` returns [].

**T2.3 Three specs and the guide.** Files: `brand/reels/up-again/specs/lifted-nightly.json`,
`stubborn-bed.json`, `chew-bedtime.json` (new; words and timing modelled on her-back, bed-days and his-chew), and
`brand/reels/up-again/specs/README.md` (how to write a spec, which scenes exist). Each spec's piece gets its folder
with `python pieces.py new up-again <piece>` and its `1-idea.md` with the four answers (the lead runs `pieces.py new`
and checks the idea files; the sub-agent writes only the JSON and README).

**T2.4 YouTube link per film.** File: `brand_post.py` (:983 link, :1025 text, :2059 selftest only). The Short's
link becomes `?src=y<code>` from `product data/upagain_filmcodes.json`, else `?src=yt`. Proof: `python brand_post.py
--selftest`.

### Checkpoint 3: round 1 live (the lead only; from 2026-12-24, after the who test read and the carousels)

- Register round 1 in brand_ab.json (copy :1422 to 1447) before any post. The lever, chosen from the three films that
  broke out: **the owner's nightly cost** (her-back: a number, a cost, a person; Briar Cochran's reading,
  `docs/upagain-briar-cochran-critique-2026-12-08.md`) **against the old dog's stubborn pride** (bed-days, his-chew).
  Who the film speaks to is whatever the who test leaves as winner, else the owner wording. 1 film an arm a day for
  8 days (8 an arm), plus 1 film a day for a new big lever, all from specs: 3 a day, leaving room in the 4 for other
  posts. Films of one arm are told as different stories, not near copies (one twin of 3 was barely shown,
  `who-film-test.md`), and the two arms post at least 6 hours apart. Win line, copied from the who test: middle skip at least 10 points lower with 100 or more
  reached on both arms; else sends plus saves per 100 reached at least twice and at least 3; the money step reported
  beside it: `d` tagged visits per 1,000 views. Kill: both arms under 100 reached in the middle, or the counts under
  the lines: "told us nothing".
- Each film: the four answers (`experts/03_virality/METHOD.md`) written in its `1-idea.md`; the batch card shown to
  the owner; scheduled with `reel_schedule.py add` only after the yes.
- Before the first post, the lead adds an "Up Again inputs" row to `docs/testing.md` section "Each area" (house
  rule: a row before the first test) and calendar items for each read.
- Same days: Shopping listings read daily (`gs`), search page impressions weekly.

### Checkpoint 4: read and double down (the lead only; first on 2027-01-04, then every Monday)

`python upagain_inputs.py`; apply section 1a; write the verdict and numbers in `product data/upagain_inputs.json`
`decisions` and in `experts/brands/up-again/results.md`; set next week's volume; show the owner in plain words.

## 4. Checkpoints and their checks

| Checkpoint | Delivers on its own | Check the lead runs |
|---|---|---|
| CP0 | films render in the cloud; reads at 24 hours; counts as JSON; a scoreboard | `python brand/reels/up-again/reel_her_back.py --at 2.0 && python upagain_reads.py --selftest && python upagain_inputs.py --selftest && python upagain_inputs.py && python gift_counts.py --up-again` and `git status --short` shows no `C:` folder |
| CP1 | per film tags, checkout outcome totals, the search page (code; live only on the three cards) | `node cloudflare/upagain/tests/count.test.mjs && node cloudflare/upagain/tests/pay.test.mjs && node --test cloudflare/dm-worker/worker.test.mjs && python filmcodes.py --selftest`; T1.2's handler check; the draft page counts as `test`. After the deploys: a visit with `?src=d001` shows as `d001` in `python gift_counts.py --up-again`; the worker's live settings read through the Cloudflare API (read only) show DM_LIVE_UPAGAIN 1 and the KV binding |
| CP2 | a film from a spec | `python brand/reels/up-again/spec_film.py --selftest && python brand/reels/up-again/spec_film.py brand/reels/up-again/specs/lifted-nightly.json` renders and prints no check problem; `python brand_post.py --selftest`; the lead watches the film |
| CP3 | round 1 registered and posting | brand_ab.json entry present before the first post; `python reel_schedule.py list` shows the batch; reads appear in `upagain_reads.jsonl` at 24 to 30 hours |
| CP4 | the first doubling | `python upagain_inputs.py` verdict written in `decisions` with date |

## 5. How to run it (for the session that runs this plan)

- Read this whole plan first. Claim the calendar item: `python due.py claim up-again-leverage-plan --by leverage-plan`.
- You are the lead: you write no code. At the start of each checkpoint give every parallel task to its own
  sub-agent, all at once. Each brief names its task, its files and only those, the bar (the task's proof above),
  the report format (files changed, commands run with their exit codes, anything not done), and says: do not run git,
  do not deploy, do not post, do not touch calendar.json or brand_ab.json.
- You alone run the checkpoint's check, commit, and write the result and evidence into Progress below.
- Anything that comes up that is not in the plan is written into the plan before anyone builds it.
- Live steps are yours, each behind its dial with one yes per action exactly as shown: deploys (`deploy.sh main`,
  dm-worker `deploy.py`), schedule rows, brand_ab.json and calendar.json writes. Sub-agents never write live, pay,
  accept terms or touch credentials.
- After each checkpoint, if the context window is half full, write which checkpoint is next in Progress and stop; a
  fresh session continues from this plan. At the 200k warning, update Progress and ask the owner to type `/compact`.
- House rules for every task: when a task edits a file, any history in the comments it touches (dates, owner words,
  old reasons) moves to `docs/owner-decisions.md`, written by the lead, never by a sub-agent. Each checkpoint gets
  its own calendar item, with a `check`, added by the lead when the checkpoint starts.
- Close the calendar item only with `python due.py done up-again-leverage-plan` once CP2 is checked; CP3 and CP4 get
  their own calendar items (`up-again-round-1-read`, `up-again-inputs-week`) written by the lead at CP2's end.

## 6. Proof

| Criterion | Test | The one line change that must make it fail |
|---|---|---|
| AC1 | `python upagain_inputs.py --selftest` | invert the rank sort in the verdict |
| AC2 | `node cloudflare/upagain/tests/count.test.mjs`; `node --test cloudflare/dm-worker/worker.test.mjs` | change the regex to `/^[dy][0-9]{2}$/`; in the worker, always use `dm` |
| AC3 | `python upagain_reads.py --selftest` | change the window to 20 to 30 hours |
| AC4 | `python brand/reels/up-again/reel_her_back.py --at 2.0`, then `git status --short` shows no `C:` | put back one Windows OUT path |
| AC5 | `python brand/reels/up-again/spec_film.py --selftest`, then a spec render with `studio.check` empty | drop one beat edge from the cuts passed to `check` (it then flags an unplanned jump) |
| AC6 | the draft page serves 200; with `?src=test` it counts as `test`, without it as `sp` | set the page's src to `spx` (dropped: falls back) |
| AC7 | `node cloudflare/upagain/tests/count.test.mjs` (the three outcome events); T1.2's handler check | remove `cancel` from the accepted events |
| AC8 | the round's brand_ab.json entry has `registeredOn` earlier than its first post's `at` | (a record check: the lead reads both dates) |

- When a test is written: make its one line change, see the test fail, undo it with the exact reverse edit, never
  by resetting files.
- Whole build: every command in section 4's checks; `python pieces.py --selftest`; `python brand_post.py --selftest`
  (T1.5 touches it); `git diff --check`; no dashes: `grep -nP '[\x{2013}\x{2014}]'` over changed files returns nothing.
- Before each commit, read the actual changed files, never only the sub-agent's report. A mismatch goes back to its
  sub-agent or is fixed; never accepted on trust.
- Before calling it done, use it the way the owner would: `python upagain_inputs.py` with live counts, one spec film
  rendered and watched, one real `d` tagged visit after deploy.

## 7. Review findings (fresh sub-agent, 2026-12-14; every finding is applied above unless said)

1. **Goal.** "3 of 3 drawn films" was false: every film since 2026-12-04 is drawn; 3 of 8 drawn films of 12-07 and
   12-08 broke out. Applied: the lead is the story, not the style (section 0, row B, CP3). Search capture is
   untested though the demand is measured: said in row A. The $42.52 is before PayPal's fee: said in row C.
2. **Rule.** Yield per owner hour plus dollar mixed units and could divide by zero; inputs read at different depths
   were not comparable; a 2 week stop would kill the search page before its 28 day read; doubling search with near
   copy pages is Google's doorway pattern. Applied in section 1a.
3. **CP3.** 4 a day for two arms left no slot for a new lever and broke the any-kind limit of 4; arms from one scene
   library risk near copies. Applied: 3 a day from 2026-12-24, different stories, arms 6 hours apart.
4. **Complete.** person.py and sketch.py; the film test entry to copy is brand_ab.json 1402 to 1422; rows hold `at`,
   not `posted_at`; `r` codes had no maker (dropped); `yt` was missing from TAGS; the namespace id is at
   gift_counts.py:18; sitemap.xml exists; the new page must pass `sp` to pay and carry the contact block; house rules
   on comment history, a testing.md row and a calendar item per checkpoint. Applied.
5. **Safe.** Storing PayPal order ids broke the privacy page's promise of no identifier, and PayPal's 3 hour window
   made a 24 hour read fail (source given by the reviewer: a PayPal community thread). Applied: plain outcome totals
   (AC7, T1.1, T1.2), paypal_orders.py dropped. Film codes into KV before the deploy yes: now behind a flag, the
   backfill a lead's card. One yes for four live changes broke "one yes, one action": three cards. Running tests
   dog-comment, page-trust and search-answers would be confounded: amended first, deploys not before 2026-12-30 and
   after Google's third review answer. Draft visits counted as `sp`: `?src=test` overrides.
6. **Buildable.** The hourly runner stops when nothing is due and commits only two files: the lead changes its prompt
   on the owner's yes (T0.2). requirements.txt alone installs nothing: checked, the session start hook installs it
   (`.claude/hooks/session-start.sh:19`), so no environment change is needed. The scoreboard exited 1 on a missing
   reads file: now "no reads yet". T1.5 deployed inside a sub-agent and raced deploy.sh's tests: the lead deploys
   after CP1. The brand_post.py edit needed the codes: moved to CP2 (T2.4). The scene interface lacked a camera and
   params; the stub must not be named scenes.py; pieces.gate blocks a stub; specs named after the winners would
   overwrite their films: all applied in CP2. AC5's break did not break: now a dropped cut.

## 8. Progress

- **2026-12-14 07:40 UTC, CP0 started.** Claimed `up-again-leverage-plan`; added and claimed calendar item
  `up-again-leverage-cp0` (its check: both selftests, the live JSON read, soundfile in requirements.txt, no
  `C:/Users` path). Plan changes written before building: late reads (T0.2), `other` never ranked and the `set` flag
  (T0.4). T0.1 to T0.4 given to four sub-agents at once. Next: the lead checks the actual files, runs CP0's check,
  commits.
- **2026-12-14, CP0 DONE** (commits 8cd03b5a T0.1, 805a4c00 T0.2, 93387ee1 T0.4, b4091fb5 T0.3). The lead read each
  diff and ran: CP0's check exit 0 (`reel_her_back.py --at 2.0` wrote `/tmp/anim/her-back/at-2.0.png`; both selftests;
  live `upagain_inputs.py`; `gift_counts.py --up-again`); no `C:` folder; `pieces.py --selftest` 0; `git diff
  --check` clean; no dashes in the 23 changed files; `due.py done up-again-leverage-cp0` ran its check and closed it.
  Breaks run by the lead: reads window 20 to 30 fails the selftest (exit 1), restored passes; inverted rank sort
  fails the scoreboard selftest (exit 1), restored passes.
  - Findings: 15 film scripts had Windows paths, all fixed. gift_counts' plain output is byte identical before and
    after. The newest Up Again row in brand_posts.json is 2026-12-08 (his-chew), so every current Reel is history:
    the first real read comes 24 hours after the next Reel. `avg_watch` is stored in milliseconds as Meta gives it.
    A failed Facebook read keeps the line with `fb_error`.
  - Live scoreboard, 2026-12-08 to 12-14: film-ig 8 visits, shopping 5 visits (1 checkout opened), dm-dog 2,
    other 75 (2 checkouts), 0 paid; "Not set yet": report only. film-fb's earlier 8 visits all fell before 12-08.
  - Open, lead's step on the owner's yes: the hourly runner's prompt (T0.2) so reads run every hour and
    `upagain_reads.jsonl` is committed. Until then a read missed is taken late on the next run that happens.
  - Next: CP1 (T1.1 to T1.5 in parallel; code only, no deploy before 2026-12-30).
- **2026-12-14 about 11:30 UTC, owner "Yes you may"** to master and the hourly reads. Master fast forwarded to
  4e75c89d (CP0 only). `update_trigger` was refused: agents may edit only routines they created. Paste-ready text:
  `docs/reel-runner-prompt-2026-12-14.md`; calendar `up-again-runner-prompt`. Owner then said "I allow you to change
  it"; asked whether to replace it instead (new routine, same minute and Haiku model, old one deleted with its run
  logs). Waiting on that answer.
- **2026-12-14, CP1 code DONE, nothing deployed** (commits 818ea23c T1.1, 2fc81d4f T1.2, f697034a
  T1.3, a80ee0fa T1.4, 5c86d819 T1.5). All five sub-agents stopped once on the 5 hour usage limit (reset 11:00 UTC)
  and were resumed. The lead read every diff and ran: count, pay, page-outcomes, search-page tests 0; `node --test`
  worker 11 of 11; `filmcodes.py --selftest` 0; `pieces.py --selftest` 0; `brand_post.py --selftest` 0; `git diff
  --check` clean; no dashes in 19 changed files; `due.py done up-again-leverage-cp1` ran its check and closed it.
  Break run by the lead: film tag regex `{2}` fails count.test (exit 1), restored identical, passes.
  - Findings: gift_counts' `counts()` already keeps only keys whose first 4 characters are digits, so `code|` keys
    never reached the split (T1.4 changed only its comment). The search page's claims each trace to a live page
    line or product.md (list in the T1.5 report); it leaves out every rating, review and the borrowed buyer photo.
    History from count.js comments moved to `docs/owner-decisions.md`.
  - **CP1 stays off master until card (a):** any `deploy.sh main` from master would publish the search page (and
    tell IndexNow) without the owner's yes. Still open before card (a): the draft check (`deploy.sh draft`, open
    with `?src=test` in a normal browser, not an automated one, since the page sends nothing from a program run
    browser), and the brand_ab.json amendments in CP1's header.
  - Next: CP2 (the film factory: T2.1 to T2.3 in parallel; T2.4 after).
- **2026-12-14 11:24 UTC, owner "Yes, make the new one and delete the old".** New routine
  `trig_01Di7N5VJyeS8N7phFZ52h3u` created with the new instructions (5 past each hour, fresh session each run, Haiku,
  no connectors needed). Deleting the old `trig_01EmBtmHvQj6WwZ4SUQLKJEf` was refused (made via the API, so agents
  may not delete it), so the new one was switched OFF to avoid two posters at one minute. Waiting on the owner to
  delete the old one; then the new one is turned on (calendar `up-again-runner-prompt`).
- **2026-12-14 11:31 UTC, owner "Done": T0.2's runner step DONE.** get_trigger shows the old routine gone; the new
  `trig_01Di7N5VJyeS8N7phFZ52h3u` ("Reel schedule runner (any brand)") is on: 5 past each hour, Haiku, runs
  `reel_schedule.py run --commit` every time and commits the reads and film codes files. First run 12:05 UTC.
  Calendar `up-again-runner-prompt` closed. Next: CP2, in a fresh chat.
- **2026-12-14 11:40 UTC, /verify of CP0, CP1 and the runner swap.** Driven at the real surfaces: film stills,
  `reel_schedule.py run` (dry), a real read only Meta read of bed-days and his-chew through `upagain_reads.run`
  (clock set to 25 hours after his-chew; every metric accepted), `gift_counts --json`, the live scoreboard and its
  refusal on a bad token, the site served locally by wrangler with a local KV and driven in Chromium (both pages:
  visit, approve before capture, cancel, error; tag sp, test, ig; no order id; stored as plain totals).
  - **Finding for CP2: `reel_bed_days.py --at 3.0` fails in the cloud** (Pillow 13: `GaussianBlur(f)` with a numpy
    float radius, since `np.float64 == (0, 0)` is an array). her-back, his-chew, first-night-up, floor-bed and
    things-she-tried render. Fix in T2.1 when lifting bed-days: pass `float(f)`.
  - Meta insights are lifetime totals at the moment of the call, so a read is a 24 hour read only when taken at 24 to
    30 hours: the hourly runner is what makes it one.
  - Not yet observed: the new poster's first scheduled run (12:05 UTC). The DOG worker's live path was not driven
    (it sends real messages); its deploy dry run shows the new binding.
- **2026-12-14 about 11:50 UTC, new chat, CP2 started.** Checks first: the hourly poster
  `trig_01Di7N5VJyeS8N7phFZ52h3u` has not run yet (the clock read 11:43 UTC; next run 12:05; `get_trigger` shows no
  last run). To check after 12:05: did `reel_schedule.py run --commit` run, and is a commit on master (reads or film
  codes files) when something was due.
  - `reel_bed_days.py` fixed (commit 8e8088cc): `GaussianBlur(float(f))`; `--at 3.0` renders the old dog and the
    steps. Calendar `up-again-leverage-cp2` added and claimed. T2.1 to T2.3 given to three sub-agents at once.
  - Brand review of the bed page (marketing:brand-review, against `promise.md`, `product.md`, the live page): no
    dashes, no medical claim, no testimonial, AI label on the hero. Findings to fix before card (a): (1) promise
    wording drifts from the owner's one wording ("Your dog uses them within 14 days, or your money back. Keep the
    steps."): the hero line drops "within 14 days" and "keep the steps"; (2) "Similar steps sell from about $30" rests
    on search summaries not opened (2026-12-08); open two listings or cut it; (3) "Maker's photo" on the Frenchie
    photos reads as Liron's own photo: say "Supplier's photo"; (4) over 25 lb: "not the right steps" in one place,
    "ask us first" in another; (5) a French bulldog can top 25 lb, so check the photo's dog against the limit;
    (6) the bed measuring text appears three times. Low: "accidents that come with age" twice.
- **2026-12-14 about 12:20 UTC, CP2 state (context at 200k, owner asked to type /compact).** Done and committed on
  `claude/adoring-albattani-eaesi8`: T2.3 specs and README (009a2a4c), T2.2 engine `spec_film.py` (99ecf782; selftest
  exit 0 run by the lead), T2.1 `scenes.py` (all five stills opened by the lead, selftest exit 0), T2.4 `brand_post.py`
  `youtube_link` (`?src=y<code>`, her-back reads y019; selftest exit 0; the two dashes in brand_post.py were already
  there), the `lifted-nightly` piece files (idea, chain, shots; Go quotes "Start Checkpoint 2, the film factory." for
  build and render only).
  - **Open, in order:** (1) the T2.2 agent (resumed) adds scene-internal cuts to the planned cuts: `lifted-nightly`
  renders but `studio.check` says "a jump at 2.33 s that is not a planned cut" (the owner-lifts scene has her-back's
  own cut at 2.3 s); its report is due; the lead then reads the diff and reruns `spec_film.py --selftest`. (2) Run the
  CP2 check: `spec_film.py --selftest && spec_film.py specs/lifted-nightly.json` (no check problem) `&& brand_post.py
  --selftest`. (3) The lead watches `lifted-nightly.mp4` (frames), writes `5-check.md`, commits mp4 and sheet. (4)
  `python due.py done up-again-leverage-cp2`; add CP3 and CP4 calendar items.
  - Said first about `lifted-nightly`: it is weaker than her-back (no wince, no smiling lie-back; ends on the bed-days
  dog settling). `stubborn-bed` and `chew-bedtime` have specs but no piece folders yet (`pieces.py new`, then their
  idea files; the gate needs `scenes.py` and `buyer-bed-dogs.jpg` listed in each 3-shots.md).
  - Not rendered yet: `stubborn-bed`, `chew-bedtime` (need `--sheet` look, piece files, then a render).
- **2026-12-14 about 12:35 UTC, CP2 done (calendar `up-again-leverage-cp2` closed by `due.py done`, check passed).**
  - Poster (`trig_01Di7N5VJyeS8N7phFZ52h3u`): ran 12:05 UTC, succeeded; nothing was due, so no post and no commit
    (master still 4e75c89d). Next line: Story `story-never-use-them` at 16:00 UTC. The first run with something due is the
    real test of its commit step; still open.
  - Engine fix 7ef6421f: scene-internal cuts count as planned cuts (selftest covers it, exit 0 run by the lead).
  - `lifted-nightly` rendered (9.8 s, 8.4 MB), tool check "no check problems", 6 frames looked at, piece files and
    `5-check.md` written, committed 8f1f0930. Not posted. Said first: the lifted dog and the climbing dog are drawn
    differently (two winners joined), and it is weaker than her-back (no wince, no smiling lie-back). Sound not listened to.
  - Calendar: added `up-again-round-1-read` (2026-12-25) and `up-again-inputs-week` (2027-01-04, every 7 days).
  - Still open: `stubborn-bed` and `chew-bedtime` have specs but no piece folders; page fixes from the brand review
    (owner not yet asked to answer); deploy card (a) draft check and the `brand_ab.json` amendments. CP1 stays off master.
- **2026-12-14 about 13:00 UTC, bed page findings 1, 6, 7 fixed (side copy, branch only; owner said yes to starting the fixes).**
  Hero, promise box and "What you get" now use the owner's one wording ("Your dog uses them within 14 days, or your
  money back. Keep the steps."); the bed measuring instruction appears once; "accidents that come with age" once.
  The three page tests pass (search-page, count, page-outcomes). Still open, each needs the owner's decision:
  (2) "Similar steps sell from about $30" (open two listings or cut), (3) "Maker's photo" to "Supplier's photo",
  (4) over 25 lb wording, (5) the French bulldog photo against the 25 lb limit. Explanatory lines that say "full
  refund" (how the promise works, FAQ, timeline) were left as they are.
- **2026-12-14 about 13:20 UTC, bed page findings 2, 3, 4 done (owner: "Yes 2 check, 3, 4 in both places, leave 5 as is").**
  - (2) Opened listings: only one could be read, Target "Precious Tails 4-Step Foam Pet Stairs", $56.99, out of stock,
    25 lb limit in its specs, washable cover. Walmart (bot check), Chewy (429) and Home Depot (403) would not open. The
    "from about $30" line stays unproven (search summaries only: a Walmart $29.99 and a Chewy/Walmart $35.99 to
    $49.99 range), so it was cut: the card now says "Some similar steps cost less than ours." (true against the one
    opened listing). The same $30 line is still on the live `dog-stairs-for-older-dogs.html` (line 411) and in its
    source notes (line 703): not touched; owner to say.
  - (3) "Maker's photo" is "Supplier's photo" on both Frenchie photos of the bed page. The same caption is on the
    older-dogs page: not touched.
  - (4) Both "not the right steps" lines now say "Ask us first; a taller set or a ramp may suit better", matching the
    existing "ask us first" in the foam card.
  - (5) French bulldog photo left as it is, as the owner said. Page tests pass. Branch only.
- **2026-12-14 about 14:10 UTC, live-site audit (read-only, 15 findings) and nine fixes on the branch (owner: "Yes 2, 8, 9, 10, 11, 13, 12, 15, 16").**
  Audit pages: `/dog-stairs-for-older-dogs`, `/policies`, `/thanks`; live matched master apart from host changes.
  Done on the branch (not live; goes live with card (a)): (2) the owner's one promise wording beside the price, in the
  promise line and in the policies bold line; (8) a Google Fonts sentence in the privacy list; (9) noscript notices
  (phone, and the email spelled "hello (at) upagaindogs.com"); (10) policies meta description and canonical, internal
  links to /policies (the bed page still links `policies.html` because `search-page.test.mjs` requires it), "Last
  updated" and the sitemap lastmod set to 2026-12-14; (11) "wide" removed from the descriptions and structured data;
  (13) PetMD credited before the claim; (12) "Dog stairs" and "older dog" used; (15) `404.html` added, no hours or
  reply time (owner: "Anytime I don't really care", so none stated); (16) sticky bar hidden from keyboards, payment
  errors announced, star spans given role img. Four page tests pass; no dashes.
  - Not done (owner did not choose them): 1 "these same steps", 3 the Amazon score, 4 buyer photo permission, 5 AI
    label outside the caption, 6 over 25 lb on the live page, 7 "chosen by us" note, 14 SKU and "free return"; and the
    live page's "$30" line and "Maker's photo" captions.
  - Open for card (a): set the policies "Last updated" date to the deploy day; `pay.js` still names the PayPal order
    "Back on the Bed Steps" (outside the page files).
- **2026-12-14 about 14:30 UTC, owner: "Wait".** Asked "Publish the page", then "Should I?", lead advised waiting (Google's
  Misrepresentation review of 2026-12-07 is open; the page's words are frozen until it answers), owner answered "Wait".
  Nothing published. Card (a) stays for 2026-12-30 or after Google answers, one yes, with the draft check first.
- **2026-12-14 about 15:10 UTC, state before /compact (context at 300k).**
  - `stubborn-bed` rendered (11.4 s), tool check "no check problems", 6 frames looked at, `5-check.md` written, committed
    0e27e6b6. Not posted. Weak, said first: the climb seems to happen twice (she climbs in beat 1, is at the foot of
    the steps in beat 2), the dog and room change look between beats, no run-up.
  - `chew-bedtime`: the first render was refused by the gate ("Research names no research/findings/ file"); added
    `research/findings/2026-12-02-q-0196.md` (as his-chew cites it) to its `1-idea.md` (committed) and started a new
    render in the background (`/tmp/render3.out`, about 5 minutes). Next: if `/tmp/render3.out` says exit 0, look at
    `brand/reels/up-again/chew-bedtime.mp4` (6 frames), write `5-check.md` honestly (weaker than his-chew: no
    stop-and-leave beat; same two lines of words the whole film), commit mp4, sheet, `4-cut.md`, `5-check.md`.
    If the file is missing, rerun `python brand/reels/up-again/spec_film.py brand/reels/up-again/specs/chew-bedtime.json`.
  - New plan `docs/film-skills-test-plan-2026-12-14.md` (reviewed by a fresh agent, findings applied) and calendar item
    `film-skills-test` (due 2026-12-21, closes when the plan holds a `RESULT:` line). Owner confirmed the goal
    ("Yes goal"). Not started: run it in a fresh chat.
  - Open: owner's answers on the live site (items 1, 3, 4, 5, 6, 7, 14 of the audit left; the live "$30" line and
    "Maker's photo" captions untouched); card (a) waits for Google's review (owner: "Wait"); CP1 stays off master;
    hourly poster first real post still unseen (next line: Story `story-never-use-them` at 16:00 UTC).

- 2026-12-14 about 14:00 UTC: `chew-bedtime` rendered (11.4 s, "no check problems"), 6 frames looked at, `5-check.md` written (weaker than his-chew: no stop-and-leave beat, same words all film, climb seems to happen twice). Committed 5942b9e0, not posted. Owner on the voice-over test: "No unless it's the highest lever", so none is planned. Left uncommitted on purpose: `stubborn-bed/6-yes.md` and `chew-bedtime/6-yes.md` (empty templates; posting needs its own owner yes). Next: film-skills test in a fresh chat (claim `film-skills-test`); poster's first real post (story-never-use-them, 16:00 UTC) then check it committed.

- 2026-12-14 about 14:40 UTC: hooksmith run on the openings of the two new films (owner "Yes"). `stubborn-bed`: no change (its opening is bed-days' measured one; hooksmith's "no He/She opener" rule is untested for us, a later test). `chew-bedtime`: words now change once at 4.4 s ("He can't jump anymore." then "He still brings the toy to bed."); re-rendered, "no check problems", 5 frames looked at; flaw noted in 5-check (dog stretched at 5.0 s). Not posted.

- 2026-12-14 about 15:30 UTC: owner on the three engine films (`lifted-nightly`, `stubborn-bed`, `chew-bedtime`): "Leave them". They stay unposted: no test uses them (re-makes of measured films, weaker than the originals), and a `chew-bedtime` words test was not chosen. Do not schedule them without a new owner yes.
