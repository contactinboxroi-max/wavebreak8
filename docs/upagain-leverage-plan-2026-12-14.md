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
2026-12-11 (gs 1, other 2), 0 paid. 6 followers (read 2026-12-13). 25 Reels: median 136 views. The three drawn films
her-back, bed-days and his-chew reached over 1,000 each, skip 25.7% to 30.5%; the other 18 read stayed at 101 to 142
reached (`docs/better-films-plan-2026-12-13.md`). Sends 2, saves 4 on all 25.

An input can make all the others irrelevant only if it can bring buyers without a ceiling and without the owner's
hours. Four could, in principle:

| | Input | Why it could carry everything | What is measured |
|---|---|---|---|
| A | **Search capture**: Google Shopping free listings and one page aimed at what buyers type | Buyers already looking, free, compounds as the page ranks | OpenSEO, US, a month, 2026-12-14: dog stairs for bed 22,200; dog steps for bed 22,200; dog stairs 18,100; dog ramp for bed 14,800; dog steps 9,900; pet stairs 6,600; foam dog stairs 5,400; dog stairs for high bed 3,600; dog stairs for small dogs 2,900; **dog stairs for older dogs (our page's phrase) 70**. Keyword difficulty 0 to 6. Google mobile page one for "dog stairs for bed": a Shopping "Popular products" block above the results, and **#1 is funnyfuzzy.com, a small brand**, then amazon, chewy, petmakerbrand, royalramps, target, walmart. Our 5 Shopping visits gave 1 of the 3 checkouts (a handful: a lead) |
| B | **Drawn films that earn sends** | Each film recruits the next audience; no ceiling | 3 of 3 drawn films past 1,000 reach against 0 of 18 others: a lead, confounded by date and the books test, not verified. Verified against it: on the mask brand about 25,100 views gave 0 payments (`experts/brands/up-again/carried-over.md` section 1) |
| C | Paid ads, once the page's sale rate is known | Scales with money | Held: META_AD dial "never"; owner, 2026-11-16, "Paid ads can resume once I'm getting consistent sales". Arithmetic: at about $0.95 a click (OpenSEO), a sale every 43 clicks or better (2.3%) keeps a click under the $42.52 a set leaves |
| D | Creators | Borrowed audiences | Parked: owner, 2026-12-08, "no free sets" |

**The multiplier every input passes through: the offer and the checkout.** $69 against an Amazon twin at about $36
that the page itself names; 6 of 10 test buyers left at that line (synthetic, `docs/upagain-funnel-stress-test-2026-12-08.md`).
3 checkouts opened, 0 paid, and nothing records where those 3 stopped.

**Ranking for "most likely to make all others irrelevant over a long time":** A first (largest, measured, buyer
ready, free, a small brand already holds #1); B second (no ceiling, but unproven at turning views into buyers); the
offer and checkout as the multiplier on both. C stays parked on the owner's own condition, D on the owner's words.

**So this plan builds three engines and one scoreboard:**
1. **Search capture (A):** the Merchant Center third review (owner), and a "dog stairs for bed" page.
2. **Film factory (B):** drawn films made from a spec file with no new code, up to 4 a day, read at 24 hours by the
   hourly runner, every film with its own link tag.
3. **Checkout watch:** every checkout opened and not paid is read for where it stopped, within a day.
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
  `y012`) and the tag `sp`, beside its fixed list. The DOG message link carries `d` plus the commented film's code;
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
  every claim on it is on `experts/brands/up-again/product.md` or the live page already; it counts its visits as
  `sp`; it is live only after the owner's yes.
- **AC7 Checkout watch.** pay.js stores each PayPal order id with its day, pack and tag when a checkout opens, and
  marks it at capture. `python paypal_orders.py` lists every order opened more than 24 hours ago and not paid, with
  PayPal's own status for it (read only), so "where they stopped" is a fact.
- **AC8 Rounds and doubling are written first.** Each film round is registered in `product data/brand_ab.json` before
  its first post; the weekly reallocation is written in `product data/upagain_inputs.json` with its date and numbers.

### 1a. The double down rule (written 2026-12-14, before any data)

- **Yield** of an input is counted at the deepest step that has at least 5 events in the window: paid, else
  checkouts opened, else page visits. Fewer than 5 at every step: the input is "too few to read" and says its counts.
- **Cost** is owner minutes plus dollars, logged per input in `product data/upagain_inputs.json` (Claude's time is
  not counted; the owner's is the scarce one).
- **Weekly** (calendar `up-again-inputs-week`, Mondays, from 2027-01-04): rank inputs by yield per owner hour plus
  dollar. The top input gets **twice its volume** next week (films: the winning arm's share of the daily slots
  doubles; search: the next page in the keyword family, or the next listing title; platforms: the next platform);
  an input at zero at every step after 2 full weeks is stopped; 1 of the 4 daily film slots always stays for a new
  big lever (`docs/testing.md` step 3).
- A winner is repeated once before it is called verified (`docs/testing.md` step 7). A null result is said as null.
- **"Everything is set"**, before which nothing doubles: CP0 to CP2 done and checked; at least 14 days at up to 4
  films a day (about 56 films); the search page has 28 days in Search Console; the Shopping listings are approved or
  refused a third time. Until then the scoreboard only reports.

### 1b. How fast each loop turns

| Input | Number that judges | Loop | Why that speed |
|---|---|---|---|
| Films (B) | skip rate first (verified, carried-over.md), then sends plus saves per 100 reached, then tagged visits per 1,000 views | daily read; one big lever round = 4 days, 2 arms, 2 films an arm a day, 8 films an arm | 4 a day is the charter's `up_again_posts_per_day`; 8 an arm is the most the who test's 10 point skip line has been read at |
| Shopping (A) | gs visits a day, then checkouts per gs visit | daily; one listing title change per 14 days | listings are approved or not; then each title is one lever |
| Search page (A) | Google impressions and clicks by query (`gsc.py --up-again`) | weekly; first read at 28 days | Google needs weeks to rank a new page |
| Offer and checkout | where each unpaid checkout stopped | within 24 hours of each | at about 13 visits a day a page split test needs over a year (brand_ab.json `up-again-price-89-2026-12` kill_condition: about 5,000 visits a price), so the page is fixed by measure and judge, never by an unreadable split test |

### 1c. What only the owner can do (each a plain yes or an action)

1. **Merchant Center: request the third review** (Setup and policy issues, Misrepresentation). Allowed since
   2026-12-13; the fix it waited for went live 2026-12-12 (calendar `up-again-merchant-center`). In the owner's
   browser, or Claude in the built-in browser on the owner's computer. Not reachable from a cloud session.
2. **One yes for one deploy card (CP1):** count.js tags, pay.js order log, the DOG worker's film tag (redeployed
   with `--upagain-on`, or DOG goes off), and the new search page. Shown in full before deploy.
3. **One yes for 4 a day** of drawn spec films after the who test is read (about 2026-12-22), with one yes a week for
   that week's batch card. The charter already allows 4; the owner chose 1 a day for the who test (2026-12-13).
4. **YouTube:** either the owner adds the three `YOUTUBE_*_UP_AGAIN` keys to this cloud environment's secrets so
   Shorts post from the cloud, or Shorts post from the computer. The key may expire about 2026-12-19
   (`docs/up-again-youtube-ready-2026-12-13.md`). The owner also picks which films go (refused so far: his-chew,
   bed-days, her-back).
5. **Later, optional:** an Up Again TikTok account on the phone (one more cross-post per film).

Parked by the owner's own words, not by this plan: paid ads (C), creators (D).

### 1d. Tools

- **Installed in this cloud container 2026-12-14:** soundfile 0.14.0 and opencv-python-headless 5.1.0. With them
  `reel_her_back.py --at 2.0` rendered a correct still here (it was looked at). T0.1 puts them in `requirements.txt`
  so every new cloud session has them.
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
| `pieces.py` | 27, 163 to 172, 193 | stages, `new`, `--selftest` |
| `product data/brand_ab.json` | 1422 to 1447 | an Up Again test entry to copy |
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
- `upagain_reads.py run`: for each `up-again` row in `product data/brand_posts.json` posted 24 to 30 hours ago with
  no line yet in `product data/upagain_reads.jsonl`, read its insights with `brand_post.call(brand, "GET",
  f"{id}/insights", metric=...)` (copy the metric list from `brand_post.py:1728` to 1731) and append one JSON line:
  film, id, posted_at, read_at, hours, views, reach, skip_rate, avg_watch, saves, shares, comments. Also read the
  Facebook copy's plays the way `meta_post.py:740` to 744 does, when the row has `fb`.
- `upagain_reads.py --selftest`: a fixture of 3 rows at 23, 25 and 31 hours picks only the 25 hour row, with Meta
  calls stubbed.
- In `reel_schedule.cmd_run`, after posting, call `upagain_reads.run()` inside try/except that prints and never stops
  the run. Check how the hourly task commits (its prompt and `cmd_run`) and make sure `upagain_reads.jsonl` is in what
  it commits.
- Pitfall: do not call `brand_post.status`, it rewrites brand_posts.json (:1748).
- Pitfall: the hourly runner is a Claude scheduled task and has stalled twice on the weekly usage limit (calendar
  `reel-runner-without-claude`, 2026-12-04 and 2026-12-10). A read missed in a stall is taken late, marked with its
  real `hours`, and the scoreboard says it is late; it is never stored as a 24 hour read.

**T0.3 Counts as JSON.** File: `gift_counts.py` only.
- Add `--json`: prints `{"namespace": str, "since": "YYYY-MM-DD", "rows": [{"day": "YYYY-MM-DD", "event": str, "pack": str, "src": str, "n": int}]}`, our "test" rows kept and marked by src so the reader drops them. Existing output unchanged.
- Proof: `python gift_counts.py --up-again --json | python -c "import json,sys; d=json.load(sys.stdin); assert d['rows']"`; `python gift_counts.py --up-again` prints as before.

**T0.4 The scoreboard.** Files: `upagain_inputs.py` (new), `product data/upagain_inputs.json` (new).
- The ledger holds the inputs, each tag that maps to it (gs to shopping; sp to search-page; ig and `r` codes to
  film-ig; fb to film-fb; yt and `y` codes to film-yt; dm and `d` codes to dm-dog; anything else to other), the owner
  minutes and dollars logged per week, and a `decisions` list for the weekly verdicts.
- `python upagain_inputs.py` runs `gift_counts.py --up-again --json` (the schema in T0.3; build against a fixture so
  T0.3 and T0.4 run in parallel), joins `upagain_reads.jsonl` for film numbers, prints the AC1 table and the verdict by
  section 1a. Exit 1 when a source cannot be read.
- `--selftest`: a fixture where shopping has 6 checkouts and films 1 must rank shopping first and say "twice the
  volume: shopping"; a fixture with fewer than 5 events everywhere must say "too few to read" for each.

### Checkpoint 1: one tag per film, and the checkout watch (code here; the deploy is the lead's step after the owner's yes; all four in parallel)

**T1.1 count.js keeps film tags.** Files: `cloudflare/upagain/functions/count.js`, `cloudflare/upagain/tests/count.test.mjs`.
- In `source()` (:29 to 36) keep the TAGS list and also accept `/^[dy][0-9]{3}$/` and `sp`. Anything else falls back as now.
- Tests: `d012`, `y003`, `sp` kept; `d12`, `x012`, `d0123`, `<script>` dropped.

**T1.2 Checkout watch.** Files: `cloudflare/upagain/functions/pay.js`, `cloudflare/upagain/tests/pay.test.mjs`, `paypal_orders.py` (new).
- At create (:78), put KV `order|<paypal order id>` = `{day, pack, src, status: "opened"}`; at capture (:110) set
  status "paid", at notus (:94) "notus". Counting stays as it is.
- `python paypal_orders.py`: lists KV `order|` keys through the Cloudflare API (copy `gift_counts.counts`), and for
  each not paid after 24 hours reads `GET /v2/checkout/orders/{id}` from PayPal (read only, PAYPAL keys from the
  environment) and prints id, day, src, PayPal status (CREATED means never approved; APPROVED means approved and our
  capture did not run: a fault of ours). `--selftest` with stubbed calls.
- Pitfall: never print keys or buyer names or emails; print status only.

**T1.3 The DOG link names the film.** Files: `cloudflare/dm-worker/worker.js`, `cloudflare/dm-worker/worker.test.mjs`, `cloudflare/dm-worker/deploy.py`.
- At :103 keep the media id on each comment. Before `textFor`, read KV `code|<media id>` from a binding to the Up
  Again counts namespace (add the binding in deploy.py); if found, the link's src is `d` plus the code's three digits,
  else `dm` as now. Same for messages only when a media id is known (:141), else `dm`.
- Tests for both cases. Pitfall: deploy.py sets DM_LIVE_UPAGAIN to "0" unless `--upagain-on` (:18, :44); the lead's
  deploy command must carry it.

**T1.4 Film codes.** Files: `filmcodes.py` (new); `reel_schedule.py` (`cmd_run` only; T0.2 touched it in CP0, so
this waits for CP0's commit).
- Every Up Again Reel gets a three digit code in posting order (backfill the 25 posted ones in `posted_at` order,
  first is 001), stored in `product data/upagain_filmcodes.json` (film, id, code) and written to KV `code|<id>` through
  the Cloudflare API. `reel_schedule.cmd_run` calls `filmcodes.assign(row)` after a post, inside try/except. The
  YouTube description link (`brand_post.py:983`) becomes `?src=y<code>` in T1.5's sibling change below; until then
  leave it.
- `python filmcodes.py --selftest`: codes are unique, stable on rerun, three digits.

**T1.5 The search page.** Files: `cloudflare/upagain/public/dog-stairs-for-bed.html` (new); `cloudflare/upagain/public/sitemap.xml` (if it exists); `brand_post.py` line 983 only (the `y<code>` link).
- Copy the structure of the live page; title and first heading for "dog stairs for bed"; answers the questions on
  Google's page one ("Is a ramp or stairs easier for a dog?", "What are the best dog ramps for beds?") only from
  product.md and the two PetMD articles the live page already names; its counter call passes src `sp`; canonical to
  itself; buy button the same as the live page's.
- Do not touch the live page: the page trust test reads on 2026-12-29 (brand_ab.json `up-again-page-trust-2026-12`).
- Pitfall: no claim the record does not show (root CLAUDE.md); no dashes; no borrowed ratings (the Merchant Center fix
  of 2026-12-12 removed them).
- Proof: `bash cloudflare/upagain/deploy.sh draft` serves it on the draft address (check deploy.sh whether a draft
  deploy needs the owner's yes; if it does, it is the lead's step too).

### Checkpoint 2: the film factory (three tasks in parallel against the interface below)

Interface, fixed here so all three build at once:
- `scenes.py` exports `SCENES: dict[str, Callable[[float, float, dict], list]]`: a scene takes local time, its
  length and its params and returns ink shapes; and `frame(shapes, t) -> numpy RGB array` (using `ink.draw` and
  `ink.finish`).
- A spec is JSON: `{"film": "slug", "piece": "slug", "seconds": float, "beats": [{"scene": name, "from": s, "to": s, "words": [str, str], "params": {}}], "end_card": true, "sound": {"ticks": bool, "bell_at": s}}`.

**T2.1 Scene library.** File: `brand/reels/up-again/scenes.py` (new). Lift the drawing from the three winners into
named scenes: `waits-by-bed` (his-chew), `owner-lifts` (her-back :167 to 214), `climbs-steps` (bed-days :611 to 658),
`settles-on-bed` (bed-days :849 to 892), `toy-bedtime` (his-chew). Copy, do not import the reel files. Proof: `python
brand/reels/up-again/scenes.py --stills` writes one still per scene to the scratch folder; the lead looks at each.

**T2.2 Engine.** File: `brand/reels/up-again/spec_film.py` (new). Reads a spec, times beats, draws words with
`studio.caption`, builds sound with `studio.Sound`, adds `end_card` from `reel_stubborn_dog.py:970` (copy it), runs the
same gate as `reel_her_back.py:249` onward (`pieces.gate`, `pieces.unlisted`), renders with `studio.render`, then
`studio.check(cuts=...)` with cuts at beat edges. Flags `--at t`, `--sheet`. Proof: against a stub `scenes.py` with
one flat scene, a 6 second spec renders and `check` returns [].

**T2.3 Three specs and the guide.** Files: `brand/reels/up-again/specs/her-back.json`, `bed-days.json`,
`his-chew.json` (new), `brand/reels/up-again/specs/README.md` (new). Words and beat timing copied from each film's
LINES and CUTS. README: how to write a spec and which scenes exist.

### Checkpoint 3: round 1 live (the lead only; from the who test read, about 2026-12-22)

- Register round 1 in brand_ab.json (copy :1422 to 1447) before any post. The lever, chosen from the three films that
  broke out: **the owner's nightly cost** (her-back: a number, a cost, a person; Briar Cochran's reading,
  `docs/upagain-briar-cochran-critique-2026-12-08.md`) **against the old dog's stubborn pride** (bed-days, his-chew).
  Who the film speaks to is whatever the who test leaves as winner, else the owner wording. 2 films an arm a day for
  4 days, all from specs. Win line, copied from the who test: middle skip at least 10 points lower with 100 or more
  reached on both arms; else sends plus saves per 100 reached at least twice and at least 3; the money step reported
  beside it: `d` tagged visits per 1,000 views. Kill: both arms under 100 reached in the middle, or the counts under
  the lines: "told us nothing".
- Each film: the four answers (`experts/03_virality/METHOD.md`) written in its `1-idea.md`; the batch card shown to
  the owner; scheduled with `reel_schedule.py add` only after the yes.
- Same days: Shopping listings read daily (`gs`), search page impressions weekly.

### Checkpoint 4: read and double down (the lead only; first on 2027-01-04, then every Monday)

`python upagain_inputs.py`; apply section 1a; write the verdict and numbers in `product data/upagain_inputs.json`
`decisions` and in `experts/brands/up-again/results.md`; set next week's volume; show the owner in plain words.

## 4. Checkpoints and their checks

| Checkpoint | Delivers on its own | Check the lead runs |
|---|---|---|
| CP0 | films render in the cloud; reads at 24 hours; counts as JSON; a scoreboard | `python brand/reels/up-again/reel_her_back.py --at 2.0 && python upagain_reads.py --selftest && python upagain_inputs.py --selftest && python upagain_inputs.py && python gift_counts.py --up-again` and `git status --short` shows no `C:` folder |
| CP1 | per film tags, the checkout watch, the search page (code; live after the owner's yes) | `node cloudflare/upagain/tests/count.test.mjs && node cloudflare/upagain/tests/pay.test.mjs && node --test cloudflare/dm-worker/worker.test.mjs && python paypal_orders.py --selftest && python filmcodes.py --selftest`; after deploy: a visit with `?src=d001` shows as `d001` in `python gift_counts.py --up-again`, and `python cloudflare/dm-worker/deploy.py` status reads DOG on |
| CP2 | a film from a spec | `python brand/reels/up-again/spec_film.py brand/reels/up-again/specs/her-back.json` renders and prints no check problem; the lead watches the film |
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
- Close the calendar item only with `python due.py done up-again-leverage-plan` once CP2 is checked; CP3 and CP4 get
  their own calendar items (`up-again-round-1-read`, `up-again-inputs-week`) written by the lead at CP2's end.

## 6. Proof

| Criterion | Test | The one line change that must make it fail |
|---|---|---|
| AC1 | `python upagain_inputs.py --selftest` | invert the rank sort in the verdict |
| AC2 | `node cloudflare/upagain/tests/count.test.mjs`; `node --test cloudflare/dm-worker/worker.test.mjs` | change the regex to `/^[dy][0-9]{2}$/`; in the worker, always use `dm` |
| AC3 | `python upagain_reads.py --selftest` | change the window to 20 to 30 hours |
| AC4 | `python brand/reels/up-again/reel_her_back.py --at 2.0`, then `git status --short` shows no `C:` | put back one Windows OUT path |
| AC5 | `python brand/reels/up-again/spec_film.py specs/her-back.json` with `studio.check` empty | delete the second beat of the spec (check flags an unplanned cut or length) |
| AC6 | the draft page serves 200; a draft visit counts as `sp` | set the page's src to `spx` (dropped: falls back) |
| AC7 | `python paypal_orders.py --selftest`; `node cloudflare/upagain/tests/pay.test.mjs` | skip the KV put at create |
| AC8 | the round's brand_ab.json entry has `registeredOn` earlier than its first post's `at` | (a record check: the lead reads both dates) |

- When a test is written: make its one line change, see the test fail, undo it with the exact reverse edit, never
  by resetting files.
- Whole build: every command in section 4's checks; `python pieces.py --selftest`; `python brand_post.py --selftest`
  (T1.5 touches it); `git diff --check`; no dashes: `grep -nP '[\x{2013}\x{2014}]'` over changed files returns nothing.
- Before each commit, read the actual changed files, never only the sub-agent's report. A mismatch goes back to its
  sub-agent or is fixed; never accepted on trust.
- Before calling it done, use it the way the owner would: `python upagain_inputs.py` with live counts, one spec film
  rendered and watched, one real `d` tagged visit after deploy.

## 7. Review findings

(Filled by the plan review below.)

## 8. Progress

(Empty at the start. The session that runs this plan writes here: next step, checks, findings, changes of plan,
dead ends.)
