# Up Again community and "the source" plan, 2026-12-13

Plan for a fresh session. The lead (the session that runs this) writes no film or card code: it gives each task to a
sub-agent, checks the files itself, runs the checks, commits by explicit path and writes the result into Progress
(section 8). Planner skill: `.claude/skills/planner/SKILL.md`. Date checked: 2026-12-13 (api.ebay.com header,
17:05 GMT). Start the session with `python inbox.py` (run it in the background, it takes minutes).

## 1. Goal and done

**Owner's words, 2026-12-13, in order:** "I want to build loyal audience with a strong sense of community on my
Instagram page". Then: "I want to become the source for people with problems related to my brand". Then, on the
first draft of the problems: "I feel like these problems only speak to already most aware people or people who have
the product already. I want to cover all awareness stages". Scope answers the same day: both (content by awareness
stage and the community routine), "in stages but with carousels posts as well"; success is "Sends and saves";
where: "Instagram and YouTube Shorts".

**User story.** As the owner of Up Again (@upagaindogs), I want people who own an old dog, at every level of
awareness, to find our page useful and to come back and talk, so that we become the place old-dog owners go with a
bed problem, and the first stranger who buys already trusts us.

**What is true today (read 2026-12-13, sources in section 2).** 6 followers, 25 posts, no follower target set
(`python inbox.py`, goal 0). 2 sends and 4 saves on the 25 films (bed-days 2 sends and 2 saves, her-back 2 saves;
`product data/brand_posts.json`, read 2026-12-13). Three films passed 1,000 views, all stage 2 life stories.
The films that answer a doubt about the product did worst. Last page record: 115 visits, 0 orders opened, 0 paid
(`who-film-test-plan-2026-12-13.md` section 1).

**Five awareness stages used in this plan** (the owner's word; plain meaning in brackets):
1. Unaware (has an old dog, does not see a bed problem).
2. Problem aware (lifts the dog every night, does not know there is a fix).
3. Solution aware (knows steps or ramps exist, has not picked).
4. Product aware (knows ours, doubts it works).
5. Most aware (ready to buy, or already bought).

**Acceptance criteria (each has a proof in section 6).**
- AC1. A stage map of every posted Up Again film (25 at time of writing) and the 6 scheduled who-test films exists,
  each row with its stage, its opening words and its source.
- AC2. A brief (`experts/brands/up-again/briefs/`) holds the content plan by stage with, written before any data,
  the one judging number (sends plus saves per 100 reached), the win line, the kill line and the read dates, and
  quotes the owner's yes.
- AC3. A community file (`experts/brands/up-again/community.md`) holds the club line, the weekly dog ritual, the
  Story question list, the reply rules, the tribute rule and the permission rule for any follower's dog photo, and
  quotes the owner's yes.
- AC4. Every piece (film, carousel, Story) has the owner's own yes in its `6-yes.md` before it is scheduled, passes
  its checks, and names a source or says "we do not know yet" for every tip it gives.
- AC5. Stage 1 pieces carry no product card and no link. Stage 2 to 5 pieces follow the brief's rule for the
  product line.
- AC6. Nothing in any new piece claims the steps treat or prevent arthritis, back injury or hip problems, or tells
  an owner what is wrong with their dog. Every tip about health says "ask your vet".
- AC7. Instagram posting and YouTube Shorts follow the written pace; the six who-test films are not disturbed.
- AC8. Reads happen on dates held in `product data/autonomy/calendar.json`, are written into
  `experts/brands/up-again/results.md`, the win line is applied exactly as written, and the owner gets three short
  lines. Beside the judging number the secondary numbers are written (followers, real people who commented twice or
  more, DMs, Story replies, club submissions): they never judge, they show whether a community is forming.

**Done** means AC1 to AC8 are true and Progress says so with evidence. A "told us nothing" result is a finished test
if it is written down as that (`docs/testing.md` step 7).

## 2. Read first (builder: read these before touching anything)

Owner style first: short answers, plain words, a plain word beside any technical term. No em or en dashes in
anything written (a hook blocks them; check new text with `chr(8212)` and `chr(8211)`). Root `CLAUDE.md`, whole
file. `docs/rules/every-write.md` before any write to a live account, then the file for the action (`docs/rules/CONTEXT.md`).

| What | Where | Why |
|---|---|---|
| The rules of the loop | `social/CLAUDE.md` lines 6 to 10 (wide before narrow), 24 to 40 (signal order: skip rate, then shares and saves per 100 reached, then real comments, then views) | Judging order for this plan |
| How any test is run | `docs/testing.md` lines 24 to 50 (the 8 steps): write the guess, the one number, the win line and the kill line before data | AC2 |
| The flow of a piece | `experts/CONTEXT.md` (six stages), `experts/CLAUDE.md` laws: no film before its brief has the owner's yes | AC4 |
| Who the buyer is, their words, doubts | `experts/brands/up-again/audience.md` lines 10 to 98; line 74 (comment study: 7% name a fix, 8% state a problem, 3% tag someone, 82% feeling or their own dog); lines 93 to 100 (gaps: tagging, gift buying, guilt, jokes) | Source for every tip |
| Product limits and banned claims | `experts/brands/up-again/product.md` lines 37 to 44 (not medical, up to 25 lb, small old dogs, AI scenes labelled) | AC6 |
| Candidate reasons to follow | `experts/brands/up-again/promise.md` lines 13 to 26 (A bedtime, B what we do, C stubborn dog, D getting a dog to use the steps; narrowing empty) | The plan adds candidates, it does not narrow |
| What posted films did | `experts/brands/up-again/results.md` lines 11 to 94; baselines: her-back 1,391 views skip 25.7%, bed-days 1,413 skip 30.5%, his-chew 1,579 skip 28.7%; sends plus saves per 100 reached: current arm 0.14, books arm 0.04, later re-read books 4 in 2,497 reached (about 0.16); best single film bed-days (2 sends plus 2 saves) in about 1,041 reached, about 0.38 per 100; 2 sends and 4 saves on all 25 | Baseline for the win line |
| The film record | `product data/brand_posts.json` key `up-again` (25 rows: id, film, at, views, reach, reels_skip_rate, saved, shares, comments) | AC1 |
| The running who-test | `experts/brands/up-again/who-film-test.md` line 3 (confirmed 2026-12-13; six films one a day 2026-12-15 to 12-20; rule: no other Up Again film within 2 hours of a test film) and `docs/who-film-test-plan-2026-12-13.md` sections 1 and 6 | AC7 |
| The posting tool | `brand_post.py` docstring lines 1 to 20 (commands check, due, status, board, story), line 62 `STORY_ET`, line 236 `FILMS_URL` (pictures go by public address `https://films.wavebreak8.pages.dev`, a store-named project), line 900 `publish()` (REELS, STORIES and one IMAGE only: no carousel path), line 1493 `post()`, lines 1579 to 1612 `send_story` and the `story <card.jpg> [--commit]` command (turns one JPEG into a 5 second film and posts at once; recorded in `product data/brand_stories.json`, deduplicated by file name, so every Story or card file name is unique across all pieces), lines 972 to 1030 (YouTube Shorts record `product data/youtube_posts.json`), lines 2175 to 2181 commands `youtube-auth <client file> --brand=up-again`, `youtube-post [film] [--commit]` (API upload, records the upload) and `youtube-read` (views only) | CP0 task T0.2, CP3, CP4 |
| Scheduling | `reel_schedule.py` docstring lines 1 to 30: `python reel_schedule.py add <brand> <film> <file> <caption> <at-UTC ISO> "<the owner's words approving it>" [--not-ai] [--story]`; list is `product data/reel_schedule.json`; `python reel_schedule.py list` shows it; each Up Again Reel also goes to the Up Again Facebook Page (charter `facebook_reels_per_day`); `DOG_ASK` line 31 is the caption's last line; `QUEUE["up-again"]` in `brand_post.py` is empty on purpose, so a scheduled row is how an Up Again film posts. A re-share Story already runs daily at 16:00 UTC through 2026-12-24 (`python reel_schedule.py list`) | CP3, AC7 |
| Piece folders | `python pieces.py new up-again <piece>` and `python pieces.py check up-again <piece>` from the repo root (`experts/pieces.py` does not exist). A piece needs all six stage files including `4-cut.md`; `brand_post.py` refuses a piece whose six stages are not done. Film and still tools write `4-cut.md` themselves, nothing does for carousels or Stories. Brief template: `experts/_templates/brief.md`; house style for a brief line is `**Owner's yes:**` (see `experts/brands/up-again/briefs/2026-12-13-better-films.md`) | CP1, CP3 |
| The reply tool | `comment_reply.py` (the DOG word and the link by message; dial COMMENT_REPLY is auto) | Community reply rules |
| Existing still and card code | `brand/reels/stills.py` | Copy for carousel cards |
| Film code to copy | `brand/reels/up-again/reel_her_back.py:32` (LINES), `reel_his_spot.py:43`, `reel_climb_again.py:23` (OPENINGS), `reel_first_night_up.py:38` (OPENERS), `reel_takes_her_pillow.py:38`, `reel_wont_use_steps.py:39`; `docs/reel-machine.md`; `brand/reels/machine.py`; checks in `studio.check` | Copy for stage 1 films |
| Carousel status | `docs/marketing/carousel.md` line 3: the Wavebreak8 carousel routine is STOPPED since 2026-11-18. That is the eBay store account, not Up Again, but do not revive its old guide: rebuild against the current charter and code | Decision D6 |
| Charter and pace | `python charter.py` (goal 0 Up Again first; `SOCIAL_POST` auto and only @upagaindogs posts since 2026-12-02; `COMMENT_REPLY` auto; `youtube_shorts_per_day`, `brand_reels_per_day`, `brand_stills_per_day`, `social_post_min_gap_minutes` 50: some wording names the mask brand, so read whether each limit applies to Up Again before using it) | AC7 |
| YouTube readiness | calendar item q-0201 (owner "Yes" to start on YouTube Shorts with buyer words, 2026-12-07; overdue: the owner opens a YouTube channel named Up Again, handle @upagaindogs if free) | CP4 |
| Writing for the owner | `docs/writing.md` | Every message to the owner |

**The stage map as of 2026-12-13 (the lead verifies it in T0.1, it is not trusted as written).** Posted, 25:
- Stage 1: `night-pain-3-floor` ("Where does your old dog sleep now?"), `his-spot` ("He used to sleep right there."),
  `climb-again` ("He used to just jump.").
- Stage 2 (14): `night-pain-1-back` and `overnight-A-every-night` ("Who lifts their old dog onto the bed every night?"),
  `overnight-B-2am` ("Does your old dog wake you at 2 a.m. to get on the bed?"), `her-back` ("She's lifted him every night
  for two years."), `floor-bed` ("She moved her bed to the floor for him."), `his-chew` ("He can't jump anymore. He still
  does bedtime his way."), `bed-days` ("She's 14. Everyone says her bed days are over."), `still-jumps`,
  `stopped-asking`, `stubborn-dog`, `lights-out`, `lights-out-plan`, `lights-out-proud`, `his-system` ("He's 14 and he has
  a system.").
- Stage 3 (1): `things-she-tried` ("Things she tried before the steps:").
- Stage 4 (5): `will-she-use`, `will-she-use-teach`, `bed-fit`, `bed-fit-mine`, `never-use-them` ("Everyone said he'd
  never use them.").
- Stage 5: none, only "Link in bio" end cards. Not checked: `c-her-hand`, `e-he-waits` (3 views each).
- Exact words for will-she-use, bed-fit, stubborn-dog, lights-out, still-jumps, stopped-asking were not read from the
  film code; T0.1 reads them.
- Scheduled six (who-test): openers "He won't use the steps." / "Mom's dog won't use the steps.",
  "Your dog, your bed." / "Mom's dog, mom's bed.", "His climb up, alone." / "Mom's dog climbs up alone." The piece
  folders are `who-pillow-*` and `who-toy-*`; which folder matches which opener is not checked.

**Gaps this plan fills:** stage 1 pieces with no product on them; stage 3 (steps against ramp against lifting, honest);
stage 5 (welcome, "show us your dog"); community posts and Stories; carousels (a format never used on this account).

**Owner decisions needed before building (the lead asks, one `AskUserQuestion`, CP0):**
- D1. The club line (a name for the group, or none for now).
- D2. Whether stage 1 pieces may carry no product card at all (this plan assumes yes).
- D3. The pace for new pieces per day, after the lead reads which charter limits apply to Up Again.
- D4. The follower dog photo rule (this plan assumes: only with the owner's written yes in a DM, credit by first name
  if they allow it, never any prize or payment for sending).
- D5. The YouTube channel: the owner opens it and runs the one-time permission step `python brand_post.py youtube-auth
  <client file> --brand=up-again` (steps only the owner can do; calendar q-0201 says how). Then the lead and owner pick
  the path: API upload (`youtube-post --commit`) or YouTube Studio in the owner's Chrome.
- D6. How a carousel gets posted. T0.2 reports the options. The tool cannot post one today (`publish()` line 900
  handles REELS, STORIES and one IMAGE). New code is needed (task T3.0), plus a public address for the pictures
  (`FILMS_URL`, line 236, belongs to the store-named Cloudflare Pages project: a deploy there needs the owner's yes
  and sits against "touch nothing in the eBay store", so ask), or the carousels go by hand in the Instagram app.
- D7. The Story slot. A re-share Story already posts daily at 16:00 UTC through 2026-12-24 (`python reel_schedule.py
  list`). Do the new Stories go at other hours, or replace those rows? Rows are moved or removed only with the
  owner's yes.
- D8. The posting pace for Facebook: each Up Again Reel also goes to the Up Again Facebook Page (the owner named only
  Instagram and YouTube). Say so in plain words and confirm.

## 3. Tasks

Each task owns its files; no two tasks in a checkpoint share a file. A sub-agent never runs git, never writes to a
live account, never pays, never accepts terms. Every live post, bio change, YouTube upload and DM is the lead's step
behind its charter dial and the owner's yes, one action exactly as shown.

### CP0: facts and decisions (read only, plus three new files)
- **T0.1 Stage map.** Files: `experts/brands/up-again/stage-map.md` (new). Read `product data/brand_posts.json`
  `up-again`, each `brand/reels/up-again/reel_*.py` opener, `who-film-test.md`. Write one row per posted film and per
  scheduled film: film, posted date, stage, opening words (read from the code or the piece's `3-shots.md`, never
  guessed), views, skip rate, saves, shares, source. Mark any row whose words could not be read. The table
  header line starts `| Film`, every data row starts `| ` and the six scheduled rows contain the word "scheduled"
  (command C1 counts these). Proof: command C1 in section 6. Parallel with T0.2 and T0.3.
- **T0.2 Posting paths.** Files: `docs/up-again-posting-paths-2026-12-13.md` (new). Question: how can Up Again post
  (a) a carousel (several pictures in one post), (b) a Story, (c) a still picture, and what limits (charter, Meta
  quota, `brand_post.py check` read only) apply? Read `brand_post.py` lines 1 to 20, 62, 236, 900 to 1000, 1493 to
  1612, `reel_schedule.py` lines 1 to 60, `python reel_schedule.py list`, `python charter.py`, `python brand_post.py check
  --brand=up-again`. Also list every row of `reel_schedule.json` for Up Again (the daily 16:00 UTC re-share Story
  rows and the six who-test films) with its time, so D7 and the pace rule have facts. Report the options in plain
  words: tool support exists, would need code (state which file and size), or is by hand in the app. Note that
  `brand/reels/stills.py` is mask-brand specific (paths `GEM`, `KIT`, `PAGE`, the `balaclava-3pack` import) and cannot
  be run for Up Again as it is. Never post. Pitfall: `python brand_post.py --help` is not a help screen, an unknown word runs the real check path; use
  only the listed commands and set `PYTHONIOENCODING=utf-8`. Parallel.
- **T0.3 YouTube readiness.** Files: `docs/up-again-youtube-ready-2026-12-13.md` (new). Read calendar q-0201,
  `brand_post.py` lines 972 to 1060 and 2175 to 2181, `product data/youtube_posts.json` if present. The folder
  `footage/reels/up-again/youtube/` (where `youtube_file()` looks) does not exist yet; `brand/reels/machine.py` has no
  Up Again entry (its `FILMS` holds only the mask brand), so no Up Again YouTube cut can be made by `machine.py`.
  Report: is a channel open, has `youtube-auth` run, which films have a YouTube cut, what the owner must do. Parallel.
- **Lead step in CP0:** after T0.1 to T0.3, ask D1 to D8 in one `AskUserQuestion` call (if that tool is not
  available, ask in one chat message), quote the answers into Progress. If D3's charter read shows a limit that must change, show the change in plain words and wait for a yes
  (`CLAUDE.md`: the owner changes the charter in chat).

### CP1: the content plan by stage (brief for a yes)
- **T1.1 The brief.** Files: `experts/brands/up-again/briefs/2026-12-14-source-by-stage.md` (new). Start from
  `experts/_templates/brief.md` (front matter `brand`, `date`, `status`). Content: exactly 2 pieces per stage (10 in
  all, so every stage gets the same number in the same weeks, `docs/testing.md` step 5), each naming its format (drawn
  film, carousel, Story), the candidate it tests (`promise.md`), the question the viewer asks at each beat, the source
  of each tip (an `audience.md` line or a named outside page, with date) and the product line rule. Shape: stage 1 two
  films, no product card, no link; stage 2 two films that repeat the shape of her-back and bed-days; stage 3 two
  carousels (steps, ramp or lifting: each "when it is wrong" line is about space, price or size only, never a claim
  that a ramp or lifting harms a dog or a back, including "over 25 lb these steps are not for you"; and a slipping
  answer anchored only to the product page's own line "non slip bottom stays put on wood and tile"); stage 4 two
  carousels that answer the repeated doubts (`audience.md` lines 78 to 90) instead of films, because the stage 4
  films did worst; stage 5 two Stories (welcome to the club, "show us your dog on the steps"; no review, rating or
  tag asked in the same breath, and featuring never depends on buying). **Say in the brief** that format is tangled
  with stage (stage 1 and 2 films, 3 and 4 carousels, 5 Stories), so a stage lead can never be told apart from a
  format lead: it is a lead to repeat, never a rule.
  The brief uses these exact line starts (the proofs grep them): `**Judging number:**`, `**Win line:**`,
  `**Kill line:**`, `**Read dates:**`, `**Told us nothing:**`, `**Owner's yes:**`.
  Written before any data: **Judging number** is sends plus saves per 100 reached, read per format because the
  surfaces differ: Instagram film and carousel give shares and saves; a Story gives shares and replies but no saves
  metric; a YouTube Short is read for views only (`youtube-read`), never for sends or saves. So the number is pooled
  per stage over Instagram films and carousels only; Story replies and YouTube views are written beside it and never
  judge. Secondary numbers, read and written but never judging: followers (`brand_account` gauge in `python
  inbox.py`), real people who commented twice or more, DMs received, Story replies, club submissions. **Win line
  (proposed, the owner changes it):** a stage leads if its Instagram pieces reach at least 100 each and its sends plus
  saves per 100 reached is at least 0.5 with at least 3 in total (the best arm so far is 0.16 and the best single
  film bed-days about 0.38, so 0.5 is about 1.3 times the best film and 3 times the best arm: say both). **Kill
  line:** every stage at 0 or 1 in total. Say the power in the brief. Also say that Stories and carousels posted
  before 2026-12-21 can add noise to the who-test's skip-rate read, and that they do not move any test-film time.
  Must not edit `promise.md`; new candidates E (the club) and F (the plain answer) are proposed inside the brief only.
- **T1.2 Source cards.** Files: `experts/brands/up-again/sources.md` (new). For each tip in the brief, the exact
  source line and its date, so nothing is said without a source. Read pages with the built-in browser or a sub-agent
  reading the URL; never quote more than a short phrase; `audience.md` sources S1 to S16 are already read. Where a
  health-adjacent tip appears, the only text allowed is "ask your vet" plus what owners describe. Runs after T1.1's
  idea list exists, so it waits for T1.1 (reason: it needs the tips).
- **Lead step:** show the owner the brief in plain words (five stages, what each piece is, the win line, the kill
  line). Wait for a yes; quote it into the brief. No piece is made before it.

### CP2: the community routine (file for a yes)
- **T2.1 Community file.** Files: `experts/brands/up-again/community.md` (new). Exactly these seven headings (the
  proof greps them): `## Club line`, `## Weekly dog`, `## Story questions`, `## Reply rules`, `## Tribute rule`,
  `## Photo permission`, `## Never`; plus a line `**Owner's yes:**`. Content: the club line (D1); the weekly ritual
  ("Old dog of the week": a follower sends a photo, age and one stubborn habit by DM or Story reply; the written yes
  before use; first name only unless they say; the post format). **With zero submissions the ritual posts nothing,
  and an AI, stock or drawn dog is never shown as "a follower's dog".** A list of 14 Story questions for two weeks
  (one a day, each drawn from `audience.md` words, none that asks about a sick dog). A Story question sticker is not
  available through the API, so a "Story question" card posted by `story` collects answers only as ordinary Story
  replies; say how submissions are read by hand in the app. Reply rules: every comment answered in a person's words
  within a day, the dog's name used, the "Comment DOG" link kept separate (copy the current wording from
  `comment_reply.py`, do not change it); public replies stay within the tool's own limits (300 characters, no money
  or day figures, no promises) and anything about money, orders, a complaint, or anything angry or legal is HELD and
  goes to the owner (the COMMENT_REPLY dial holds it). Any free-text DM to a follower is drafted by the lead,
  approved by the owner exactly as shown, and sent by hand in the app: `comment_reply.py` sends only the fixed DOG
  message. The tribute rule (an owner shares a dog that died: a kind reply, no product, no link, never reposted
  without their yes). `## Never`: no giveaway, no prize or discount for comments, follows, tags or reviews; no buying
  feedback; no claim about a dog's health; no review, rating or tag asked in the same breath as a feature; featuring
  never depends on buying. Runs after the owner's yes in CP1 and after D1 to D4 are answered.
- **T2.2 Reply drill.** Files: `experts/brands/up-again/reply-drill.md` (new). Runs after T2.1 (needs its reply
  rules). Exactly 12 numbered sample comments (real kinds from `audience.md`: a grief comment, a "does it work for my
  60 lb dog", a joke, a vet question, a price or refund complaint) with the reply we would write and the rule it
  follows. A price, refund or complaint row reads "HELD: tell the owner". The vet-question row reads "ask your vet",
  no advice. The lead reads these as the standard for live replies.
- **Lead step:** show the owner the community file in plain words; wait for a yes; quote it in.

### CP3: make, check, schedule (one piece at a time)
- **T3.0 Carousel posting (only if D6 says build it).** Files: `carousel_post.py` (new, repo root; or the part of
  `brand_post.py` the owner names) and `brand/carousels/up-again/make_cards.py` (new). The posting code needs
  Meta's `media_type=CAROUSEL` with child containers and a public address for each picture (D6), a dry run by
  default, a `--selftest`, and a record in `product data/brand_posts.json` with a kind so `status` can read saves and
  shares. The card maker copies the `font()` and `centred()` helpers from `brand/reels/stills.py` (it cannot be run
  for Up Again as it is). Its check: each card is 1080 by 1350, words inside `studio.SAFE`, no dash, no banned word
  (`words_bad` in `stills.py`). The lead writes no code: this is its own sub-agent. Runs first in CP3, because the
  carousel pieces wait for it (reason: they need its card maker). If D6 says "by hand", skip T3.0 and the lead
  posts each carousel by hand in the app after the owner's yes.
- **T3.n Piece builds.** Each piece is its own folder `experts/brands/up-again/pieces/<piece>/` made with
  `python pieces.py new up-again <piece>` from the repo root; `python pieces.py check up-again <piece>` shows what is
  missing and `brand_post.py` refuses a piece whose six stages are not done, so every piece needs `4-cut.md`. One
  task per piece, parallel, no shared files; a piece's caption lives in its own `5-check.md` (never one shared
  captions file); only the lead writes the schedule row:
  - Drawn films (stage 1 and 2): code in `brand/reels/up-again/reel_<piece>.py`, copy `reel_her_back.py` for the
    ink dog shape. Run it as `python brand/reels/up-again/reel_<piece>.py`: its `__main__` block ends with
    `check(out, cuts=CUTS)` (see `reel_her_back.py` near line 249), which is `studio.check` (no repeated frames,
    sound within limits, length 4 to 20 s, under 10 MB, words in the safe zone). Frame sheet read by the lead. Drawn
    by the rig, scheduled with `--not-ai`.
  - Carousels (stage 3, 4): cards under `brand/carousels/up-again/<piece>/` made by `make_cards.py`; every card ends
    on its source line; last card names the club line. The sub-agent writes `4-cut.md` and names the check it ran.
  - Stories (stage 5 and daily questions): cards under `brand/stories/up-again/<piece>/`, every file name unique
    across all pieces (the Story record deduplicates by file name). The sub-agent writes `4-cut.md`.
- **Lead step per piece:** the owner's yes quoted in `6-yes.md` ("would you send this to a friend?" is the question he
  used on 2026-12-13); then schedule it with `python reel_schedule.py add up-again <film> <file> <caption> <at-UTC
  ISO> "<the owner's words>" [--not-ai] [--story]`, which also posts each Reel to the Up Again Facebook Page (D8).
  Pace: no new Reel within 2 hours either side of any who-test film; new Reels start after 2026-12-21 01:00 UTC (the
  last test film posts 2026-12-20 01:00 UTC and its 24 hour read ends then). Carousels and Stories before that go only
  at hours clear of a test film and never move a test-film time. Check the daily 16:00 UTC re-share Story rows (D7).
  Every live write is the lead's step behind its dial; show the specifics; wait. Commit by explicit path: the piece
  folder, its script, `product data/reel_schedule.json` and the brief.

### CP4: YouTube Shorts
- **T4.1 YouTube cuts.** Files: one cut per film at `footage/reels/up-again/youtube/<name>.mp4`, the path
  `youtube_file()` reads (the folder does not exist yet). `machine.py` cannot make an Up Again cut, so each film's own
  `brand/reels/up-again/reel_<name>.py` is re-run with the end ask "Link on our channel" and writes there. One task
  per film, each in its own file. Only for films already out on Instagram.
- **Lead step:** starts only after D5 (the channel exists and `youtube-auth` has run). Upload by `python brand_post.py
  youtube-post [film] --commit --brand=up-again` (API, records the upload in `product data/youtube_posts.json`) or,
  if D5 says so, in YouTube Studio in the owner's Chrome (read the claude-in-chrome skill first); title opens with what
  buyers type (q-0201). Blocked until the channel exists: write the block in Progress and carry on with CP5.

### CP5: read and learn
- **T5.1 Calendar items.** Files: `product data/autonomy/calendar.json` (`due.py` has no add command: edit the JSON
  by script, the file uses CRLF line endings, keep them; the item for this plan, `up-again-community-source-plan`, is
  already in it, due 2026-12-14). Items to add: `community-plan-24h-<piece>` per piece, `community-plan-day30` (its
  `check` is that `results.md` holds the heading `source-by-stage day 30`), and two repeating items that run the
  routine itself (never `send_later`): `community-replies-daily` (read-only `python comment_reply.py list upagaindogs 2`,
  then the lead answers as `community.md` says) and `community-dog-weekly` (posts the weekly dog only if a submission
  with the written yes exists, else records "none this week"), each with a `check`.
- **T5.2 Day 30 read.** Files: `experts/brands/up-again/results.md` (append only, heading `source-by-stage day 30`),
  `experts/brands/up-again/briefs/` (the brief's result block). Run `python brand_post.py status --brand=up-again`,
  `python brand_post.py youtube-read --brand=up-again`, the page count (`gift_counts.py --up-again`, needs `.env`
  loaded first), the Stories and comment counts from Meta, and the secondary numbers (followers, repeat commenters,
  DMs, Story replies, submissions). Apply the win line exactly as written. Tell the owner in three lines.

## 4. Checkpoints

| # | Delivers (works on its own) | Check that proves it | Commit |
|---|---|---|---|
| CP0 | Stage map, posting paths, YouTube readiness, D1 to D6 answered | stage map row count equals `brand_posts.json`; D answers quoted in Progress | by explicit path |
| CP1 | Brief with the owner's yes (win line and kill line before data) | brief greps in section 6 pass; yes quoted | by explicit path |
| CP2 | Community file and reply drill with the owner's yes | grep checks in section 6; yes quoted | by explicit path |
| CP3 | The first week of pieces scheduled, each with its yes | per-piece checks; `python pieces.py check up-again <piece>`; `python reel_schedule.py list` shows them; who-test slots untouched | per piece, by explicit path (piece folder, script, `reel_schedule.json`, brief) |
| CP4 | Shorts out for the films already on Instagram (if D5 done) | `product data/youtube_posts.json` rows; `youtube-read` shows views | by explicit path |
| CP5 | Reads on calendar, day 30 result written | `python due.py` shows the items; result block in `results.md` | by explicit path |

Build one checkpoint at a time: run its check, commit it, write the result and the evidence into Progress, then the
next. After each checkpoint, if the lead's context is half full, write which checkpoint is next and stop; a fresh
session continues from this plan (`CLAUDE.md`: one job per chat, state in files).

## 5. How it runs

Read the whole plan before starting. `python due.py claim <id> --by <task>` the calendar item that names this plan.
Run as the lead: you write no film or card code. At the start of each checkpoint give every task that can run in
parallel to its own sub-agent, all at once. Each sub-agent's brief names its task, its files and only those, the bar to
meet and the format to report back in (paths changed, what was checked, what could not be read), and says do not run
git. You alone run the checkpoint's check, commit and write the result into Progress. If something comes up that is not
in the plan, write it into the plan before anyone builds it. A read that would pour a big raw page into the chat goes
to a sub-agent that returns only the answer. Never ask the owner a question already answered in `docs/owner-decisions.md`
(root `CLAUDE.md`: never learn the same thing twice). Wavebreak8 the eBay store, the mask brand and any eBay listing are
out of scope: touch nothing there.

## 6. Proof

| AC | Test (commands are in the block below) | One-line change that must make it fail |
|---|---|---|
| AC1 | Command C1 exits 0: posted rows on or before 2026-12-13 in `brand_posts.json` equal the rows in `stage-map.md` (the who-test films land in the record from 2026-12-15, hence the date cut); the six scheduled rows carry the word "scheduled" | delete one row from `stage-map.md` |
| AC2 | Command C2 prints 5, and the owner's yes line shows a quoted yes dated on or after 2026-12-14; the brief states the secondary numbers and the format-against-stage caveat | remove the `**Kill line:**` line |
| AC3 | Commands C3 and C4 print 7 and 12, and `**Owner's yes:**` is quoted in `community.md` | rename one heading |
| AC4 | `python pieces.py check up-again <piece>` passes for every piece; each `6-yes.md` holds a quoted yes; `sources.md` has a line for every tip (the lead reads the piece against it); `python brand/reels/up-again/reel_<piece>.py` ends with `studio.check` passing for films; the card check of T3.0 passes for pictures | empty one `6-yes.md` |
| AC5 | The lead reads every stage 1 frame sheet, card and caption, including the Facebook copy and the `DOG_ASK` last line (`reel_schedule.py` line 31): no product card, no link, no price on stage 1 | add the end card to one stage 1 film |
| AC6 | Command C5 over all new copy is read line by line by the lead; each hit is a quoted owner word or is removed; no line says a ramp or lifting harms a dog or a back; every health-adjacent line says "ask your vet" | add "prevents arthritis" to one caption |
| AC7 | `python reel_schedule.py list` (not `brand_post.py board`, which shows only the empty `QUEUE`) plus the six who-test posting times: no new Reel within 2 hours of a test film and none before 2026-12-21 01:00 UTC; pace within the charter read in CP0; Facebook copy confirmed (D8) | schedule a film 30 minutes after a test film |
| AC8 | `python due.py` lists each read and the two routine items, each with a `check`; the result block names the number, the count and the win line applied, per format as section 3 says; secondary numbers written | delete a calendar item |
| Style | Command C6 prints False for every new file | paste one em dash |

Commands (run from the repo root; replace the file names):

```
C1  python -I -c "import json,sys;n=sum(1 for r in json.load(open('product data/brand_posts.json',encoding='utf-8'))['up-again'] if r['at']<'2026-12-14');m=sum(1 for l in open('experts/brands/up-again/stage-map.md',encoding='utf-8') if l.startswith('| ') and 'scheduled' not in l.lower() and not l.startswith('| Film') and not l.startswith('|---'));sys.exit(n!=m)"
C2  grep -c -E "^\*\*(Judging number|Win line|Kill line|Read dates|Told us nothing):" experts/brands/up-again/briefs/2026-12-14-source-by-stage.md
C3  grep -c -E "^## (Club line|Weekly dog|Story questions|Reply rules|Tribute rule|Photo permission|Never)" experts/brands/up-again/community.md
C4  grep -c -E "^[0-9]+\." experts/brands/up-again/reply-drill.md
C5  grep -n -i -w -E "arthritis|hip|hips|spine|back injury|cure|cures|treat|treats|prevent|prevents|heal|medicine" <each new copy file>
C6  python -I -c "import sys;t=open(sys.argv[1],encoding='utf-8').read();print(chr(8212) in t or chr(8211) in t)" <file>
```

A test must be seen to fail: after writing a check, make its one-line change, confirm it fails, then undo with the
exact reverse edit (never `git reset` or `checkout`). Before each commit, check the actual files, never the
sub-agent's report. Whole-build checks: the commands above, `python verify.py` is not needed (no eBay listing is
touched), `python due.py`, `python inbox.py` (the staleness line should read zeros). Before calling it done, use it the
way a person would: open @upagaindogs in the built-in browser (the owner signs in; never type a password) and read
the profile, the Story ring, the first carousel and one reply thread. Check that comment replies still work with `python comment_reply.py --selftest` and the read-only `python comment_reply.py list upagaindogs 7`, not by posting a test comment. The "Comment DOG" link reply is
covered by the same selftest.

## 7. Review findings (from the fresh reviewer, section 7 of the planner)

A fresh sub-agent read the whole plan and checked its citations on 2026-12-13. It returned 28 findings; the lead
spot-checked the five that carry most weight (no `experts/pieces.py` but `pieces.py` at the repo root; `reel_schedule.py add`
is the scheduling command; `brand_post.py` has `youtube-auth`, `youtube-post`, `youtube-read` at lines 2175 to 2181;
`post()` is at line 1493 and `publish()` at 900; `machine.py` has no Up Again entry) and found each true. Every
finding is below with what was done. The reviewer found no wrong citation among the stage map, `audience.md`,
`product.md`, `promise.md`, the six opener lines, `gift_counts.py --up-again` or `social/CLAUDE.md`, and no dash in
the file.

| # | Finding | Done |
|---|---|---|
| 1 | Nothing measures loyalty or community; weekly dog could post a fake follower dog | Secondary numbers added to AC8 and T1.1; zero-submission and no-fake-dog rule added to T2.1 |
| 2 | "0 sends on 25 films" was stale (bed-days 2 sends and 2 saves; her-back 2 saves) | Corrected in sections 1 and 2 |
| 3 | Win line "3 times best" is arm level; best film is 0.38; Stories have no saves; YouTube has no sends or saves read | T1.1 says both comparisons; judging number is pooled over Instagram films and carousels only; Story replies and YouTube views written beside it |
| 4 | "Same number per stage" contradicted the shape; format tangled with stage | T1.1 now exactly 2 pieces per stage; the caveat must be written in the brief |
| 5 | `post()` line wrong; `story` command and its file name dedupe not mentioned | Section 2 posting row corrected and extended |
| 6 | Daily 16:00 UTC re-share Story rows through 2026-12-24 not mentioned | T0.2 lists them; new decision D7 |
| 7 | Scheduling command not named; Facebook Page copy; `QUEUE` empty so `board` is the wrong proof | Section 2 Scheduling row; CP3 lead step; AC7 uses `reel_schedule.py list`; new decision D8 |
| 8 | `experts/pieces.py` is wrong; `4-cut.md` for carousels and Stories | `python pieces.py new/check up-again <piece>`; sub-agents write `4-cut.md` for pictures; AC4 proof is `pieces.py check` |
| 9 | Carousels need new code and a public picture address; the lead writes no code; the store-named hosting project | New task T3.0; D6 widened to cover the build, the address and the owner's yes |
| 10 | `machine.py` cannot make an Up Again YouTube cut; `footage/reels/up-again/` does not exist | T0.3 and T4.1 rewritten: re-run each film's own `reel_*.py` to the path `youtube_file()` reads |
| 11 | YouTube API path (`youtube-auth`, `youtube-post`, `youtube-read`) not named | D5, T4.1, T5.2 name them |
| 12 | Greps did not match house style (`**Owner's yes:**`) and the builder was not told the line starts | T1.1 and T2.1 state exact line starts; C2 and C3 match them |
| 13 | AC1 command could not fail and would drift once who-test films post | C1 is an assertion limited to rows before 2026-12-14 |
| 14 | Window: last who-test film posts 2026-12-20 01:00 UTC, its read ends 2026-12-21 01:00 UTC | CP3 and AC7 say "after 2026-12-21 01:00 UTC and 2 hours clear" |
| 15 | No calendar item runs the routine itself | T5.1 adds `community-replies-daily` and `community-dog-weekly` with checks |
| 16 | T2.2 not parallel with T2.1; CP2 against CP1 broke one-checkpoint-at-a-time | T2.2 runs after T2.1; AC3 greps the drill; CP2 runs after CP1's yes |
| 17 | No safe check for the DOG reply | Section 6 uses `comment_reply.py --selftest` and read-only `list` |
| 18 | Free-text DMs are not under the dial; no tool reads DMs or Story replies; no question sticker via API | T2.1: lead drafts, owner approves each, sent by hand; submissions read by hand in the app |
| 19 | Price complaint rows are HELD by the dial; reply limits missing | T2.1 and T2.2 add HELD and the 300 character, no figure, no promise limits |
| 20 | Steps against ramp or lifting is close to a health or comparative claim; slip answer not in the product record; grep noisy | T1.1 limits "when it is wrong" lines to space, price or size; slip anchored to the page's own line; C5 uses word boundaries |
| 21 | Featuring near "never incentivise feedback" | `## Never` and the stage 5 rule: no review, rating or tag asked, featuring never depends on buying |
| 22 | AC5 covered frames and cards, not captions or the Facebook copy | AC5 reads captions and the `DOG_ASK` line |
| 23 | New Stories and carousels may add noise to the who-test read | Stated in T1.1 and CP3: they never move a test-film time; noise named in the brief |
| 24 | `studio.check` had no command | `python brand/reels/up-again/reel_<piece>.py` (its `__main__` ends with `check(...)`) |
| 25 | No picture check; `stills.py` is mask-brand specific | T3.0 builds `make_cards.py` and the card check (size, safe zone, no dash, no banned word) |
| 26 | Caption location unknown; shared captions file would share a file | Each caption lives in its piece's `5-check.md`; only the lead writes the schedule row |
| 27 | "Commit after the push of its record" unclear | Commit by explicit path: piece folder, script, `reel_schedule.json`, brief |
| 28 | Brief template not named; `AskUserQuestion` may not exist | `experts/_templates/brief.md`; fall back to one chat message |

Not changed, said plainly: the plan keeps the owner's choice of both stages and all formats even though two formats
(carousels, YouTube) cannot be posted by the tool yet; those are decisions D5 and D6, not assumptions.

## 8. Progress

**2026-12-13, evening, before CP0 (the owner answered D1 to D8; the lead of the next session starts at CP0 with
these in hand and does not ask them again):**
- D1 club line: "Up Again Dog Club - UADC for short".
- D2: "Yes", stage 1 pieces carry no product card.
- D3: pace of "4" new posts a day (the owner asked what "new pieces" meant and was told it means posts). The lead still
  reads `python charter.py` for the limits that apply to Up Again and says so in one line if any must change.
- D4: "Acceptable" (follower dog photos only with a written yes in a DM, first name unless allowed, no prize or payment).
- D5: "It already exists" (the YouTube channel). Not known: whether `youtube-auth` has run. T0.3 checks.
- D6: "Yes" (build the carousel posting step, T3.0). Still open: the public address for the pictures. Ask in one line
  before anything is hosted.
- D7: "Other hours": the daily 16:00 UTC re-share Story rows stay.
- D8: "I confirm." Each Up Again Reel also goes to the Facebook Page.
- Recorded in `docs/owner-decisions.md` (section "2026-12-13, evening: Up Again community and the source plan").
- Next step: new chat, start with `python inbox.py` (background), `python due.py claim up-again-community-source-plan
  --by community-source-plan`, then CP0 tasks T0.1 to T0.3 in parallel. Nothing in CP1 to CP5 has started. No piece has
  the owner's yes yet.

**2026-12-13, CP0 done (lead, same evening).** Session claimed calendar item `up-again-community-source-plan` as
`community-source-plan`. Date checked 17:28 GMT. `python inbox.py` read: goal 0 OK (6 followers, 25 posts); the rest is
the eBay store, out of scope. Three sub-agents ran T0.1 to T0.3; the lead re-ran their checks.
- Files: `experts/brands/up-again/stage-map.md` (C1 prints 25 25, six scheduled rows, no dash),
  `docs/up-again-posting-paths-2026-12-13.md` (271 lines, no dash), `docs/up-again-youtube-ready-2026-12-13.md`
  (99 lines, no dash).
- **Change to the plan, found in T0.1:** read by opening words, no posted film is stage 4. will-she-use,
  will-she-use-teach, bed-fit, bed-fit-mine and never-use-them are stage 3. Counts: stage 1 = 3, stage 2 = 16,
  stage 3 = 6, stage 4 = 0, stage 5 = 0. So the line "the films that answer a doubt about the product did worst"
  means stage 3 films (about 130 views each, none above 160), and stage 4 has never been tested at all. The T1.1
  stage 4 carousels stay (they fill a gap), but the brief says the reason is "never tested", not "did worst".
  Also corrected: the six scheduled who-test films come from the pieces `takes-her-pillow`, `first-night-up` and
  `wont-use-steps`, not from `who-pillow-*` and `who-toy-*` (older 2026-12-10 drafts, left alone).
- **Posting paths (T0.2):** a Story posts today (`brand_post.py story <card.jpg> --brand=up-again --commit`, at once, no
  time setting; the hourly runner already posts the 16:00 UTC re-share Story, 11 waiting through 12-24). A single feed
  picture has code but it is wired to the mask brand. A carousel has no tool support: new code about 70 to 100 lines
  (`brand_post.py` `publish_carousel()`, a `reel_schedule.py` row kind) plus a card maker about 120 lines. 47 schedule
  rows for Up Again, 17 waiting. Meta allowance read 4 of 100 used. Not checked: Meta's current carousel rules (from
  memory), whether Instagram can fetch pictures from the `upagaindogs` Pages preview address.
- **Charter read for D3 (4 posts a day):** only `facebook_reels_per_day` (8), `SOCIAL_POST` (auto), `COMMENT_REPLY`
  (auto) and `social_post_min_gap_minutes` (50) apply to Up Again by their own words. `brand_stills_per_day` (2)
  names the mask account; the code applies it to Up Again only through `gates()`, which the Up Again route never
  calls. 4 a day is neither allowed nor forbidden in words. If 3 or more of the 4 are pictures or carousels, the 2
  a day still limit would bite. Needs one new written line for Up Again (a daily number for any kind of post plus the
  gap), and the owner's yes in chat. NOT changed. Waiting for the owner.
- **YouTube (T0.3):** channel open (@upagaindogs, same channel as the old mask one), `youtube-auth` ran 2026-12-12
  (keys in `.env`; not re-proved today). No Up Again film has a YouTube cut. The owner said NO on 2026-12-12 to YouTube
  copies of his-chew, bed-days and her-back: do not cut them. If the Google app is in Testing mode the key may expire
  about 2026-12-19. Adding `yt` to `cloudflare/upagain/functions/count.js` TAGS is a live-page deploy: needs a yes.
  CP4 stays blocked on the owner's yes about which films go to YouTube.
- **Questions for the owner still open (asked at the end of CP1):** the charter line for Up Again; where the carousel
  pictures are hosted (`upagaindogs` Pages project suggested, not the store-named one).
- Next: CP1, T1.1 the brief, then T1.2 source cards, then show the owner.

**2026-12-13, CP1 done (lead).** T1.1 wrote the brief, T1.2 wrote `experts/brands/up-again/sources.md` (88 entries: 65
sourced, 12 our own words, 11 we do not know yet). The lead applied the source corrections to the brief (wrong pointer
in P1, stale promise line in P7 now copied from live page line 366, the P5 "heavier than you can hold" clause replaced
by the page's own "you have to be there every time", "about 23 in", "small dogs up to 25 lb", VET-C on the ramp card,
footprint 28 by 16 in, price read from the page on the day). C2 prints 5, no dash.
- **Owner's answers, 2026-12-13 (AskUserQuestion, each in plain words):** plan "Yes, go ahead"; win and kill lines
  "Accept as written"; daily limit "Yes, write that line"; carousel path "Up Again site project". The yes is dated
  2026-12-13, not 2026-12-14 as the AC2 proof wording expects: left as it really happened.
- **Charter changed:** `product data/autonomy/charter.json` new limit `up_again_posts_per_day` = 4 (any kind, 50 minutes
  apart), diff 6 added lines, `python charter.py` shows it. Recorded in `docs/owner-decisions.md`.
- **Flagged by the sub-agents, not yet decided:** stage 5 (two Stories) has no judging number, it is read on the
  secondary numbers; stages 3 and 4 may be unreadable if carousels reach under 100; the daily 16:00 re-share Story is
  assumed to be on top of the 4 a day.
- **Still to ask before it happens:** every deploy to the `upagaindogs` project (pictures for carousels), any live post.
- Next: CP2, T2.1 community file, then T2.2 reply drill, then the owner's yes. T3.0 (carousel posting code) has no
  dependency on CP2 and can run beside it as a separate sub-agent on its own files.

**2026-12-13, CP2 and T3.0 in progress (lead, context at 200k: saved here, owner asked to compact).**
- T2.1 done: `experts/brands/up-again/community.md` (205 lines; C3 prints 7, one `**Owner's yes:**` line, now PENDING, no
  dash). The lead read its word-list hits (all are bans, not claims). Open points the agent raised: (a) `HOLD` regex in
  `comment_reply.py` is wide, a grief comment such as "my heart is broken" shows as HELD so a tribute reply goes to the
  owner first; (b) whether one yes can cover the 14 question cards (the owner decides); (c) whether the 16:00 re-share
  Story counts inside the 4 a day (assumed no, not asked); (d) the weekly dog is a Story card, no feed picture path for
  Up Again; (e) no tool reads Story replies or DMs, by hand in the app; (f) it added rules beyond the plan (crop faces,
  one yes per photo and per use, no Highlight unless named, public reply never carries the link, every reply written
  fresh): easy to cut.
- T2.2 running: `experts/brands/up-again/reply-drill.md` (C4 must print 12).
- T3.0 done (ran beside CP2, no shared file): `carousel_post.py` (257 lines) and
  `brand/carousels/up-again/make_cards.py` (263 lines). Both `--selftest` print PASS (the lead re-ran them). Dry run is
  the default; nothing live was touched. Public address pattern `https://upagaindogs.pages.dev/carousels/<piece>/card-N.jpg`
  (override env `CAROUSEL_BASE_URL`); cards must be copied to `cloudflare/upagain/public/carousels/<piece>/` and deployed
  (owner's yes, asked before each deploy). Caption is read from a `## Caption` section in the piece's `5-check.md`. Piece
  spec is `brand/carousels/up-again/<piece>/spec.json`. The lead made a 2 line edit in `brand_post.py` `status()` so a
  carousel row is read with still metrics (views, reach, shares, saved, likes, comments) and no film length lookup.
  Not tested: Meta accepting the sequence, Instagram fetching from pages.dev, whether `views` is accepted for carousels.
  `make_cards.py` bans the word "treat" (so "dog treats" is refused).
- **Next steps, in order:** (1) check `reply-drill.md` (C4 12, dash check, read it), commit CP2 files by path;
  (2) show the owner the community file in plain words, get the yes, write it on the `**Owner's yes:**` line;
  (3) CP3: per piece `python pieces.py new up-again <piece>`, one sub-agent per piece (4 films P1 to P4 with
  `brand/reels/up-again/reel_<piece>.py` copying `reel_her_back.py`, 4 carousels P5 to P8 each with `spec.json`, 2 Stories
  P9 and P10 as one JPEG each, unique file names); each piece the owner's yes in `6-yes.md`; schedule per the brief
  (12-21 to 12-23); (4) first carousel needs a deploy to `upagaindogs`: ask the owner first; (5) CP4 blocked on which
  films go to YouTube (owner said no to his-chew, bed-days, her-back); (6) CP5 calendar items.

**2026-12-13, T2.2 done (lead).** `experts/brands/up-again/reply-drill.md`: C4 prints 12, no dash, every written reply
under 300 characters and passes the tool's own `text_problems()` (agent ran it). Findings to put to the owner with the
community file: (1) `comment_reply.py` bans words an Up Again reply needs: the singular "dog", "DOG" in capitals, "25",
"years", "pain", "lucky" (the list is the union of every product's), so a public reply cannot say "comment DOG" or
"up to 25 lb"; plurals "dogs" and "lb" pass; options: leave it and write around, or change the list (a code change,
owner's call); (2) a HELD comment cannot be sent by the tool even after the owner's yes, so an approved tribute reply is
sent by hand in the app; (3) an angry or legal comment outside the HOLD list shows OPEN, only the lead's judgment stops
it; (4) a photo-only offer of a dog needs a look and a DM, though community.md says a no-words comment is SKIP.
Fix community.md for (2) to (4) before asking the owner for the yes.

**2026-12-13, CP2 owner yes (lead).** `community.md` fixed for the T2.2 findings (HELD is sent by hand; angry or legal comments outside the HOLD list are judged by the lead; a photo-only offer of a dog is a submission; the reply tool's banned words are named). C3 prints 7, one `**Owner's yes:**` line, no dash. Owner answers: file approved as written; one yes covers all 14 Story question cards; photos kept 12 months after last use; on the banned words he chose to change the tool's word list. NOT yet made: the exact change must be shown and a yes given first. Next: that change, then CP3 piece builds.

**2026-12-13, reply tool word list changed (lead).** Owner saw the exact change and said "Yes". `comment_reply.py`: new `UA_BANS` (cure, treat, prevent, heal, medicine, arthritis, spine, hip, in their forms), used by `reply()` for `upagaindogs` when no list is passed; other accounts keep the union list. `--selftest` all pass, plus a new check; `reply()` dry run on upagaindogs refuses "treats arthritis" and accepts "dog". `community.md` and `reply-drill.md` updated; C3 7, C4 12, no dash. Next: CP3 piece builds.

**2026-12-13, CP3 started (lead).** `python pieces.py new up-again <piece>` run for P1 to P10. Ten builders launched in parallel (4 films, 4 carousels, 2 Stories), each told to write only its piece folder plus its build location, never post, schedule, deploy or commit; owner's yes left PENDING in each `6-yes.md`. Builder rules file (scratchpad, not in repo): no dash, vet rule, live page facts, stage product rule. Lead steps after reports: read every frame sheet and card, C5 grep, every health line has "ask your vet", `python pieces.py check up-again <piece>`, show each piece to the owner for a yes in `6-yes.md`, then commit by path, then schedule. Carousels need a deploy of pictures to `upagaindogs` (ask the owner first). Stories P9 `welcome-uadc-2026-12-21.jpg` and P10 `show-us-your-dog-2026-12-23.jpg`.

**2026-12-13, CP3 builds and a new owner ask (lead), state saved at the 200k warning.**
- Built, not yet seen by the owner, every `6-yes.md` PENDING, nothing committed yet (untracked): films P1 `foot-of-the-bed`, P2 `new-bed-ignored`, P3 `air-mattress-year` (scripts and mp4 and sheets in `brand/reels/up-again/`, studio check ok); carousels P5 to P8 in `brand/carousels/up-again/<piece>/`; Stories P9 `welcome-uadc-2026-12-21.jpg` and P10 `show-us-your-dog-2026-12-23.jpg` in `brand/stories/up-again/<piece>/`. P4 `any-spot-will-do` builder (agent a92342875842f3028) was still running. Builders' reports are data, not approval.
- FLAG for the owner: `reel_schedule.ig_caption` appends "Comment DOG and we will message you the link." to every Up Again Instagram caption while `comment_reply.DM_LIVE_UPAGAIN` is True, so stage 1 films P1 and P2 (no link, no ask by the brief) would carry it. Needs an owner decision (exempt these films, or accept it) before 12-21. Also P8 price card: re-check the page price on the day (price test may move $69 to $89).
- P7 dropped the page's treat on the first step sentence (make_cards.py bans the word treat): card says nothing on how to teach.
- NEW OWNER ASK: the carousels are "too basic and boring"; study high reach carousels via BlueStacks, break them down like a marketing company, make them Up Again's own. State file: `docs/up-again-carousel-study-2026-12-13.md` (how BlueStacks was driven, first findings) and `docs/up-again-carousel-known-2026-12-13.md`. Do not rebuild P5 to P8 until the study is done and the owner has seen the new design direction. Photo carousels with a story caption (theseniordogsquad) look like the niche shape; our own carousels are text only on paper with no dog.
- Next: (1) finish the study (see its Not yet done list), (2) show the owner a design direction for the four carousels and get a yes, (3) rebuild, (4) look at every film sheet and card, quote the owner's yes in each `6-yes.md`, commit by path, schedule per the brief (12-21 to 12-23), (5) CP4, CP5.

**2026-12-13, P4 built (lead).** `any-spot-will-do`: `brand/reels/up-again/reel_any_spot_will_do.py`, mp4 11.40 s (9.0 s story + 2.4 s end card), studio check ok, `6-yes.md` PENDING, untracked. Builder notes: third word line "He disagrees." added (set `SAY = None` to drop); steps hidden by the camera until beat 3; turn on the bed may read as two circles; caption has no DOG line and no Link in bio (builder recommends leaving both out because `reel_schedule.ig_caption` adds the DOG line itself). All ten builders are now done. Nothing committed except notes; builds are untracked files on disk.

**2026-12-13, DOG line decision (lead).** Owner "Exempt them": P1 and P2 are scheduled with `--no-dog-ask`. Tool change in `reel_schedule.py` (flag stored as `no_dog_ask` on the row; tested: with the flag the caption is unchanged, without it the DOG line is still added). Carousel study continues.

**2026-12-13, carousel redo started (lead).** Study written: `docs/up-again-carousel-study-2026-12-13.md` (11 carousels: 8 business from the repo, 3 dog niche read on BlueStacks; the dog photo story with a title per slide travelled, a plain text myth card did not; reach caveat from `docs/instagram-saves.md` line 92). Builder agent a63dfd321a9983fcc is extending `make_cards.py` (drawn ink dog art, cover, two size text, keep-this slide, send-to line) and rebuilding P5 to P8; nothing posted. Lead looked at all four film sheets (P1 to P4: pictures read fine; P4 frame at about 5.5 s may read as a small hop onto the bed, the brief says no jump, so ask the owner) and the two Story cards: P9 and P10 are text only with the lower half blank, so they get the drawn dog too once the tool exists. No yes from the owner on any piece yet.

**2026-12-13, CP3 review round (lead).** Committed: carousels P5 to P8 with the extended card maker (`9967af57`), films P1 to P4 (`723e7044`), Story cards P9 P10 (`a394bb28`, then the drawn dog version). Hooksmith and humanizer pass done (they were missing from the plan): P5 and P6 covers named the old dog viewer; P7 (41) and P8 (37) strong and kept; P3 (38) and P4 (36) strong; P1 (about 24) and P2 (about 26) weak, first line on screen from 0.0 s suggested. Owner answers (chat): carousels "They all look great but do we really need more than 1 disclaimer? Remove all but 1 disclaimer" (not yet a yes to any piece; asked again after the change); P1 and P2 re-render with a first-frame line: "Re-render both (Recommended)". Running: carousel builder cuts the vet lines to one per carousel; P1 and P2 re-renders. Still pending: owner yes in every `6-yes.md`; P4 small hop question; deploy and posting yes.

**2026-12-13 23:45 Israel, carousel yes and the upload route (lead).** Owner yes for P5, P6, P7, P8 as shown, for scheduling only (recorded in each `6-yes.md`, `cd64a267`). Owner refused a website deploy ("No don't deploy. Upload them to Instagram as carousels without deploying to the website"), so the posting tool `carousel_post.py` (needs public picture addresses) is out. Owner chose "Schedule in the app for the plan's days" with the rule: no Schedule option in the app, then stop and post nothing. Tried in BlueStacks (ADB 127.0.0.1:55736 still works; emulator clock is Israel time): the P5 cards pushed to /sdcard/Pictures as ua-p5-card-N.jpg, multi-select works, editor and caption screens work, but the app's New post > More options has NO Schedule option. Stopped before Share; nothing posted. Slots from the brief if scheduled by another route: P5 12-21 18:00 UTC, P7 12-22 18:00, P6 12-22 21:00, P8 12-23 18:00. Also: the Humanizer caption edits were lost in the one-disclaimer rebuild and restored (`1eac0850`); the P1 and P2 re-renders were killed by the owner's stop, their half written mp4s were replaced by the committed versions (sizes match), and the scripts and piece notes keep the new first-frame lines, so the mp4 and the script now disagree until the re-render runs; owner said restart both.

**2026-12-14 (lead).** Owner yes for P1 foot-of-the-bed and P2 new-bed-ignored as re-rendered ("I approve P1 and P2, you can schedule them."), recorded in their `6-yes.md`. Both are on `product data/reel_schedule.json` with --not-ai --no-dog-ask: P1 2026-12-21 14:00 UTC (16:00 Israel), P2 2026-12-23 14:00 UTC (16:00 Israel). Pushed to origin/master so the hourly cloud routine "Reel schedule runner (any brand)" sees them (92e2b3d2); `reel_schedule.py run` locally says NOTHING DUE. Carousels P5 to P8: the cloud runner posts Reels and Stories only; a carousel through the API needs public picture addresses (refused: no deploy) and the API cannot add Instagram music, so they stay hand posts in the app with the four calendar items (`up-again-carousel-post-<piece>`), recorded with `carousel_post.py record`. Owner asked on 2026-12-14 whether a cloud scheduler exists: answered, options put to the owner.

**2026-12-16 (lead).** P4 `any-spot-will-do` owner yes as built ("Fix P3 opening, approve P4"), scheduled 2026-12-22 14:00 UTC (`0b4efb20`). P3 `air-mattress-year` opening reworked at the owner's choice: the dog now lies beside her on the air mattress under the empty bed (was: on the bed's edge, which left why she was on the floor unexplained); studio check ok; owner yes ("Approve P3 and add the reads"), scheduled 2026-12-21 23:30 UTC. All four films are now on `product data/reel_schedule.json`. CP5 T5.1 done: calendar items `community-plan-24h-<piece>` for all ten pieces (12-22 to 12-24, each check greps a line in `results.md`), `community-plan-day30` (2027-01-20), `community-replies-daily` (from 12-21) and `community-dog-weekly` (from 12-27), both logging to `experts/brands/up-again/dog-permissions.md` (file made on the first round). The posting timer question is the existing calendar item `reel-runner-without-claude`, due 2026-12-18. Next: the hand posts of P5 to P8 and the Story posts P9, P10 per their calendar items; then the reads.
