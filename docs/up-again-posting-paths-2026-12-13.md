# How Up Again (@upagaindogs) can post a carousel, a Story and a still picture, 2026-12-13

Task T0.2 of `docs/instagram-community-source-plan-2026-12-13.md`. Read only: nothing was posted, scheduled or
changed. Date checked: Sun, 13 Dec 2026 17:34 GMT (api.ebay.com header). Everything below was read from the code, the
charter and the schedule today. Two places rest on Meta's own published rules from memory, not fetched today: they are
marked "from memory".

## 1. The answer first

- **A Story: yes, works today.** The hourly poster already posts one Up Again Story a day from a film file. A picture
  card can also be posted as a Story at once with one command. Instagram has no AI label for Stories, so only films
  with no AI footage go out as a Story.
- **A single still picture: the code exists, but it is wired to the mask brand.** Up Again cannot use it as it is.
  It needs a small code change (about 60 to 80 lines in two files), a public web address for the picture, and a
  runner. No picture post for Up Again has ever gone out.
- **A carousel (several pictures in one post): no tool support at all.** `publish()` handles Reels, Stories and ONE
  picture. A carousel needs new code (about 40 lines in `brand_post.py`, about 40 in `reel_schedule.py`, plus a card
  maker of about 120 lines), or the owner posts it by hand in the Instagram app.
- **Four new posts a day: the charter does not forbid it, but it does not say it either.** Every posting number in the
  charter except one is written for the mask account, and no number is written for Up Again's Stories or pictures. If
  three or more of the four are pictures or carousels, `brand_stills_per_day = 2` would be the limit that needs a
  charter change. The clean fix is one new written line for Up Again (section 4).
- **Meta's daily allowance is not a problem:** 4 used of 100 in the last 24 hours (read today).

## 2. The three formats, the ways to post each, and what each way needs

Plain words used: the **API** is the doorway Instagram gives programs, so a program can post for us. A **container**
is the holding slot Instagram makes while it takes in a picture or film, before the post goes live. The **hourly
runner** is the cloud routine "Reel schedule runner (any brand)" that runs `reel_schedule.py run --commit` at minute 5
of every hour (`docs/owner-decisions.md` line 6459).

| Format | Way | Does it exist for Up Again today? | What it needs |
|---|---|---|---|
| (b) Story from a film | `python reel_schedule.py add up-again <name> <mp4 in repo> "" <UTC time> "<owner words>" --not-ai --story`, posted by the hourly runner (`reel_schedule.py` line 135, `send_story` at `brand_post.py` line 1579) | Yes, 21 rows already (11 still waiting, section 5) | The mp4 in the repo, the owner's words on the row, `--not-ai` |
| (b) Story from a picture card | `python brand_post.py story <card.jpg> --brand=up-again --commit` (`story()` line 1588). It turns the JPEG into a 5 second film and posts at once | Yes, but it posts NOW, it cannot wait for a time, and nothing in it checks the gap or a daily number (only the SOCIAL_POST dial). Recorded in `product data/brand_stories.json` by file name, so every card file name must be new | One JPEG, one yes per post. To post at a set time instead: make the 5 second mp4 yourself (the code that does it, `still_film()` line 1566, writes it to a temp folder and throws it away), put it in the repo and add it as a Story row as above |
| (c) One still picture | `publish(brand, "IMAGE", ...)` line 900 and the still path in `post()` line 1493 | Code exists, but only for the mask brand (see below) | Code change, public address, a runner |
| (a) Carousel | none | No | New code (section 6) or by hand in the app |

**Why the single still cannot run for Up Again as it is** (read `brand_post.py` lines 83 to 238, 331 to 340, 807 to
830, 1493 to 1546):
1. `STILLS` (line 238) has only an `old-man-winter` key. A still is a name listed in `STILLS[brand]` and in
   `QUEUE[brand]`. `QUEUE["up-again"]` is empty on purpose (line 222) and `STILLS["up-again"]` does not exist.
2. `still_caption()` (line 335) adds the mask sentence ("Grumpy old man ski masks...") unless the still carries
   `whole: True`.
3. The still goes out only in the two still slots, 10:40 AM and 6:40 PM US Eastern (`STILL_SLOTS_ET`, line 67), and
   only when something runs `brand_post.py due --commit --brand=up-again`. Nothing runs that for Up Again: the hourly
   runner runs `reel_schedule.py` only.
4. `post()` then also sends the picture to the Facebook Page as a photo with the mask page's link logic
   (`facebook_caption`, line 1360). The owner's Facebook yes for Up Again (2026-12-03) names Reels only.
5. Instagram takes a picture only from a public web address: `publish()` builds it as
   `FILMS_URL/<name>.jpg` (line 905). `FILMS_URL` (line 236) is `https://films.wavebreak8.pages.dev`, the store-named
   Cloudflare Pages project `wavebreak8`. Putting an Up Again picture there needs a deploy to that project and the
   owner's yes, and it sits against "touch nothing in the eBay store".
   An address that is not store-named already exists: the Up Again page's own project `upagaindogs`
   (`cloudflare/upagain/deploy.sh`; `bash cloudflare/upagain/deploy.sh draft` puts files on a preview address without
   touching the live page, `main` is the live page and needs the owner's yes). Whether Instagram can fetch from the
   preview address was not tested.

**What the cheapest code change looks like (one change serves both the still and the carousel):** add a row kind
`image` and a row kind `carousel` to `reel_schedule.py` (a row holding a list of files and a caption), and one new
function `publish_carousel()` beside `publish()` in `brand_post.py`. Rows then go through the same hourly runner, the
same owner's-words check and the same record as the films. It avoids touching `QUEUE`, `STILLS` and the still slots.

## 3. Limits that apply today to Up Again

### 3a. What actually stops a post, in the code

| Limit | Where | Value |
|---|---|---|
| The row has the owner's words | `reel_schedule.py` line 123 | Without them: "SKIP: no owner words on the line" |
| One post per brand per run | `reel_schedule.py` line 131, `did_brands` | The runner is hourly, so two things due in the same hour post one hour apart |
| Gap after the brand's last Reel | `MIN_GAP_MIN = 30` (line 28), measured against the Reel record only | 30 minutes. A Story is recorded in another file and does not delay a Reel |
| Facebook copy of a Reel | `reel_schedule.py` line 89, charter `facebook_reels_per_day` | 8 a day (US Eastern day), Reels only |
| Stories need `ai: false` | `reel_schedule.py` line 136 | An AI-made film is skipped as a Story |
| Meta's own daily allowance | `brand_post.py` line 888 (`content_publishing_limit`) | `quota_total` 100 per 86,400 seconds (24 hours). `quota_usage` was 4 when read today with a read-only request |

`python brand_post.py check --brand=up-again` printed, today: `KEY ok: Page Up Again, Instagram upagaindogs (6
followers, 25 posts)`, then `NOTHING GOES OUT (next film: None): the queue is empty`. That is expected: the queue is
empty on purpose, because a scheduled row is how an Up Again film posts. Note `check` does not print Meta's allowance
when the queue is empty (it reads it only when a post could go out), so the 4 of 100 above came from one extra read-only
request to the same Meta address `check` uses.

**Important:** `reel_schedule.py run` never calls `brand_post.gates()`. So the charter numbers `brand_reels_per_day`,
`brand_stills_per_day` and `social_post_min_gap_minutes` are NOT enforced on Up Again's route today. They would be
enforced only if Up Again posted through `brand_post.py due`. The written charter is therefore the owner's protection,
the code is not.

### 3b. The charter, limit by limit (read with `python charter.py`, 2026-12-13)

| Name | Applies to Up Again? | Value and exact words |
|---|---|---|
| `facebook_reels_per_day` | **Yes.** It names "a brand's Facebook Page" and says "Since 2026-12-03 only Up Again posts there" | `= 8`: "At most this many Reels go to a brand's Facebook Page in one day (US Eastern)." Up Again puts up 4 Reels a day at most, so 8 is never reached. Reels only: Stories and pictures are not counted here |
| `youtube_shorts_per_day` | **Not by its words.** It names "@OldManWinterCo", the mask channel, with mask release hours. Up Again's channel is separate (own keys ending `_UP_AGAIN`, `brand_post.py` line 983). The code would use the same number for any brand (`youtube_hours`, line 1033; `youtube_due`, line 1221) | `= 4`: "At most this many YouTube Shorts go out in one day on @OldManWinterCo." No number is written for Up Again's channel; calendar item q-0201 starts Shorts but sets no pace |
| `brand_reels_per_day` | **Not by its words.** It names "a brand Instagram account (Old Man Winter Co.)". The code takes it for any brand in `gates()` and `supply`, but Up Again's route never runs `gates()` | `= 8`: "At most this many Reels go out in one day on a brand Instagram account (Old Man Winter Co.)." |
| `brand_stills_per_day` | **Not by its words** (names Old Man Winter Co. and its 10:40 AM and 6:40 PM slots). It is the only number that counts pictures, and the SOCIAL_POST text puts carousels in these same slots ("each one in one of the brand_stills_per_day picture slots") | `= 2`: "At most this many still posts (a picture, not a Reel) go out in one day on a brand Instagram account (Old Man Winter Co.), at 10:40 AM and 6:40 PM US Eastern ... besides the Reels of brand_reels_per_day." |
| `social_post_min_gap_minutes` | **Yes, by its words.** It says "Facebook and Instagram posts" with no brand named. Enforced only in `gates()` (line 863), not on Up Again's route, where the runner's own 30 minutes applies | `= 50`: "Facebook and Instagram posts go out at least this many minutes apart." The charter does not say whether a Story counts as a post. Safest reading: keep 50 minutes between any two Up Again posts, Stories included |
| `SOCIAL_POST` (dial) | **Yes.** | `auto`: "From 2026-12-02 ONLY the Up Again brand account (@upagaindogs) posts: the Old Man Winter Co. mask account and its routines are stopped ... and the Wavebreak8 accounts stay stopped since 2026-11-18." The long rest of the text is how the mask account ran: its 1 Story a day and its carousels in the picture slots are history, not Up Again's numbers. Every check still runs: banned words, Meta's own limit |
| `COMMENT_REPLY` (dial) | **Yes.** | `auto`: replies to comments on the store's Facebook and Instagram accounts "without a yes, for plain replies: thanks, a joke answered in the brand's voice, a question the product's record or the live page answers. Never a claim the record does not show, never another buyer's story ..." A comment about an order, a complaint, a refund, money, or anything angry or legal goes to the owner. On @upagaindogs a comment that is the word DOG on its own gets one fixed message with the page's link (from 2026-12-08, at most 50 a day, once per comment) |

Also fixed by the owner for the six who-test films (`experts/brands/up-again/who-film-test.md` line 67): "No other Up
Again film is posted within 2 hours either side of a test film." The six sit at 01:00 UTC (8:00 PM US Eastern) from
2026-12-15 to 12-20, so on those six days keep other Up Again films out of about 23:00 UTC to 03:00 UTC (6:00 PM to
10:00 PM Eastern). The 16:00 UTC Story is nine hours away. Whether a carousel or Story counts as a "film" under that
sentence is the owner's call: the safe reading is to keep them out of that window too.

### 3c. Does the charter allow 4 new posts a day for Up Again?

**Allowed as written for most mixes, but not stated, and one number can bind.**
- The Reels cap (8) and the Facebook cap (8) leave room for four Reels a day. Nothing is written for Stories at all.
- If three or more of the four are single pictures or carousels, `brand_stills_per_day = 2` is the limit that would
  need a charter change (and its wording names the mask account, so by its words it does not cover Up Again either way).
- `social_post_min_gap_minutes = 50` needs three gaps for four posts (150 minutes), easy to fit between 11:00 AM and
  10:00 PM Eastern, but the who-test window above shrinks the evenings on 12-15 to 12-20.
- Today's schedule already puts 2 posts on 12-15 to 12-20 (one test film, one re-share Story) and 1 Story a day
  from 12-21 to 12-24. If the "4 new" are on top, the Instagram total is 5 to 6 a day. No written number forbids that.
- **Recommended charter change (needs the owner's yes in chat, shown in plain words, committed to master the same
  day):** one line saying how many Up Again posts a day, of any kind (Reel, carousel, single picture, Story), and the
  minimum gap, so the mask-named numbers stop being the only authority. That makes the owner's "4 new posts a day"
  unambiguous. This is the D3 decision of the plan.

## 4. Meta's allowance

Read today: `quota_usage` 4, `quota_total` 100, `quota_duration` 86400 seconds (the last 24 hours rolling). From
memory, Meta's published rule is that a carousel counts as ONE post toward the 100 and Stories count as posts. Even
six to eight posts a day is far from 100.

## 5. Every Up Again row of `product data/reel_schedule.json` (47 rows, read today)

26 Reel rows and 21 Story rows. 30 are posted, 17 are waiting (6 Reels, 11 Stories). Times are UTC from the file;
"US Eastern" is UTC minus 5 hours (winter time, as `reel_schedule.py` counts it). The hourly runner posts at about
minute 5 of the hour. The six who-test films are rows 32, 34, 36, 38, 40 and 42 (01:00 UTC). The daily re-share Story
rows are the 16:00 UTC Story rows. Every row has the AI label off (`ai: false`) except rows 1 and 2, which are on.
(The six who-test files are named for who is in them: `owner` is the owner's own dog, `child` is "Mom's dog".)

| # | Time (UTC) | US Eastern | Kind | Name | File | State | AI label |
|---|---|---|---|---|---|---|---|
| 1 | 2026-12-02 21:00 | 12-02 16:00 | Reel | climb-again | climb-again-a.mp4 | posted | on |
| 2 | 2026-12-03 01:00 | 12-02 20:00 | Reel | e-he-waits | e-he-waits.mp4 | posted | on |
| 3 | 2026-12-04 01:00 | 12-03 20:00 | Reel | will-she-use | will-she-use.mp4 | posted | off |
| 4 | 2026-12-04 03:00 | 12-03 22:00 | Reel | will-she-use-teach | will-she-use-teach.mp4 | posted | off |
| 5 | 2026-12-04 15:00 | 12-04 10:00 | Reel | stubborn-dog | stubborn-dog.mp4 | posted | off |
| 6 | 2026-12-04 17:00 | 12-04 12:00 | Reel | lights-out | lights-out.mp4 | posted | off |
| 7 | 2026-12-04 18:00 | 12-04 13:00 | Story | story-will-she-use | will-she-use.mp4 | posted | off |
| 8 | 2026-12-05 01:00 | 12-04 20:00 | Reel | bed-fit | bed-fit.mp4 | posted | off |
| 9 | 2026-12-05 03:00 | 12-04 22:00 | Reel | bed-fit-mine | bed-fit-mine.mp4 | posted | off |
| 10 | 2026-12-05 15:00 | 12-05 10:00 | Reel | lights-out-plan | lights-out-plan.mp4 | posted | off |
| 11 | 2026-12-05 16:00 | 12-05 11:00 | Story | story-stubborn-dog | stubborn-dog.mp4 | posted | off |
| 12 | 2026-12-05 17:00 | 12-05 12:00 | Reel | lights-out-proud | lights-out-proud.mp4 | posted | off |
| 13 | 2026-12-06 15:00 | 12-06 10:00 | Reel | still-jumps | still-jumps.mp4 | posted | off |
| 14 | 2026-12-06 16:00 | 12-06 11:00 | Story | story-bed-fit | bed-fit.mp4 | posted | off |
| 15 | 2026-12-06 17:00 | 12-06 12:00 | Reel | stopped-asking | stopped-asking.mp4 | posted | off |
| 16 | 2026-12-07 01:00 | 12-06 20:00 | Reel | his-spot | his-spot.mp4 | posted | off |
| 17 | 2026-12-07 03:00 | 12-06 22:00 | Reel | her-back | her-back.mp4 | posted | off |
| 18 | 2026-12-07 15:00 | 12-07 10:00 | Reel | never-use-them | never-use-them.mp4 | posted | off |
| 19 | 2026-12-07 16:00 | 12-07 11:00 | Story | story-will-she-use-teach | will-she-use-teach.mp4 | posted | off |
| 20 | 2026-12-07 17:00 | 12-07 12:00 | Reel | floor-bed | floor-bed.mp4 | posted | off |
| 21 | 2026-12-08 01:00 | 12-07 20:00 | Reel | things-she-tried | things-she-tried.mp4 | posted | off |
| 22 | 2026-12-08 03:00 | 12-07 22:00 | Reel | his-system | his-system.mp4 | posted | off |
| 23 | 2026-12-08 15:00 | 12-08 10:00 | Reel | bed-days | bed-days.mp4 | posted | off |
| 24 | 2026-12-08 16:00 | 12-08 11:00 | Story | story-lights-out | lights-out.mp4 | posted | off |
| 25 | 2026-12-08 17:00 | 12-08 12:00 | Reel | his-chew | his-chew.mp4 | posted | off |
| 26 | 2026-12-09 16:00 | 12-09 11:00 | Story | story-bed-fit-mine | bed-fit-mine.mp4 | posted | off |
| 27 | 2026-12-10 16:00 | 12-10 11:00 | Story | story-lights-out-plan | lights-out-plan.mp4 | posted | off |
| 28 | 2026-12-11 16:00 | 12-11 11:00 | Story | story-her-back | her-back.mp4 | posted | off |
| 29 | 2026-12-12 16:00 | 12-12 11:00 | Story | story-bed-days | bed-days.mp4 | posted | off |
| 30 | 2026-12-13 16:00 | 12-13 11:00 | Story | story-his-chew | his-chew.mp4 | posted | off |
| 31 | 2026-12-14 16:00 | 12-14 11:00 | Story | story-never-use-them | never-use-them.mp4 | waiting | off |
| 32 | 2026-12-15 01:00 | 12-14 20:00 | Reel | takes-her-pillow-owner | takes-her-pillow-owner.mp4 | waiting | off |
| 33 | 2026-12-15 16:00 | 12-15 11:00 | Story | story-his-spot | his-spot.mp4 | waiting | off |
| 34 | 2026-12-16 01:00 | 12-15 20:00 | Reel | first-night-up-child | first-night-up-child.mp4 | waiting | off |
| 35 | 2026-12-16 16:00 | 12-16 11:00 | Story | story-floor-bed | floor-bed.mp4 | waiting | off |
| 36 | 2026-12-17 01:00 | 12-16 20:00 | Reel | wont-use-steps-owner | wont-use-steps-owner.mp4 | waiting | off |
| 37 | 2026-12-17 16:00 | 12-17 11:00 | Story | story-things-she-tried | things-she-tried.mp4 | waiting | off |
| 38 | 2026-12-18 01:00 | 12-17 20:00 | Reel | takes-her-pillow-child | takes-her-pillow-child.mp4 | waiting | off |
| 39 | 2026-12-18 16:00 | 12-18 11:00 | Story | story-lights-out-proud | lights-out-proud.mp4 | waiting | off |
| 40 | 2026-12-19 01:00 | 12-18 20:00 | Reel | first-night-up-owner | first-night-up-owner.mp4 | waiting | off |
| 41 | 2026-12-19 16:00 | 12-19 11:00 | Story | story-still-jumps | still-jumps.mp4 | waiting | off |
| 42 | 2026-12-20 01:00 | 12-19 20:00 | Reel | wont-use-steps-child | wont-use-steps-child.mp4 | waiting | off |
| 43 | 2026-12-20 16:00 | 12-20 11:00 | Story | story-stopped-asking | stopped-asking.mp4 | waiting | off |
| 44 | 2026-12-21 16:00 | 12-21 11:00 | Story | story-his-system | his-system.mp4 | waiting | off |
| 45 | 2026-12-22 16:00 | 12-22 11:00 | Story | story-will-she-use-2 | will-she-use.mp4 | waiting | off |
| 46 | 2026-12-23 16:00 | 12-23 11:00 | Story | story-stubborn-dog-2 | stubborn-dog.mp4 | waiting | off |
| 47 | 2026-12-24 16:00 | 12-24 11:00 | Story | story-bed-fit-2 | bed-fit.mp4 | waiting | off |

Facts for D7 and the pace rule from this table:
- The re-share Story posts at 16:00 UTC (11:00 AM US Eastern) every day from 12-05 (the first, on 12-04, was at 18:00
  UTC) and ends on 12-24. Eleven are still waiting (12-14 to 12-24). From 12-25 nothing is scheduled.
- Every Story re-uses an existing film file (18 different films across the 21 rows; three are used twice:
  will-she-use, stubborn-dog, bed-fit). Stories are not new content yet; the community Stories of the plan are new rows or new
  cards.
- Reels have 6 waiting rows, all who-test, one a day at 01:00 UTC from 12-15 to 12-20. After 12-20 no Reel is
  scheduled.
- Free hours for new posts on 12-15 to 12-20 (outside the 2 hour test window, 50 minutes from the Story): any time from
  about 03:00 to 23:00 UTC except 15:10 to 16:50 UTC around the Story. After 12-20 the only fixed post is the Story.

## 6. Carousel options, in plain words

A carousel is one post that holds several pictures the viewer swipes through (Instagram allows 2 to 10 through the
API; from memory, not checked today).

| Option | In plain words | Size of the work | Who must say yes |
|---|---|---|---|
| **1. New code (tool support)** | Add a way for the schedule to hold a post with several pictures and post it. Meta's way (from memory): make one container per picture (each marked as a carousel item, each from a public web address), make one parent container of type CAROUSEL that lists the children and carries the caption, wait until it is ready, then publish it. | `brand_post.py`: one new function `publish_carousel()` of about 25 lines. `reel_schedule.py`: a row kind `carousel` with a list of files and a branch in `cmd_run` and `cmd_add`, about 40 lines. A record row in `product data/brand_posts.json` with `kind: carousel` so views, saves and sends can be read. Plus a test. About 70 to 100 lines in two files, plus the card maker (below). | No yes needed to write the code (`CLAUDE.md` allows building tools that save the owner time); each post still needs the owner's yes on the exact card, and live posting stays behind SOCIAL_POST |
| **2. The public address for the pictures** | Instagram fetches each picture from a web address. FILMS_URL is the store-named `wavebreak8` project: a deploy there needs the owner's yes and sits against "touch nothing in the eBay store". Cleaner: a folder on the Up Again project `upagaindogs` (its own `public/` folder), draft or main branch, or a new Up Again-only project. | One folder plus a deploy command; no code beyond the address in the new function | Owner's yes before any deploy, and before any new Cloudflare project. Deploying `main` changes the live Up Again page, `draft` does not (not tested whether Instagram can fetch from the draft address) |
| **3. By hand in the Instagram app (or Meta Business Suite)** | The owner picks the pictures, writes the caption and posts or schedules it in the app. No code, no public address. | None for us. Each carousel costs the owner several minutes | The owner. Downside: the tool does not know the post exists, so the record, the read dates and "sends and saves" have to be added by hand (or the numbers read from the app). Business Suite's own scheduling of carousels is from memory, not checked. `CLAUDE.md` names Metricool for timed posts; whether it is connected to @upagaindogs was not checked |
| **4. A Story made of the cards instead** | The same cards posted one by one as Stories (works today, section 2) | No new code | Cannot swipe like a carousel; no sticker (below) |

Two limits that apply to any carousel by code (from memory, Meta's rules): every card is cropped to the shape of the
first card, so make all cards the same size (the repo's 1080 by 1350 is fine); and whether the AI label setting
(`is_ai_generated`) is accepted on a carousel was NOT checked. A carousel of words and real photos needs no AI label
(`product.md`: AI scenes are labelled), but a card using an AI-made picture needs the label, so test that before the
first one.

**Facebook:** there is no multi-picture Facebook path in the code (`facebook_photo()` line 1390 posts one picture). The
owner's Facebook yes covers Reels only. A carousel would be Instagram only unless D8 is widened.

**Stickers:** Instagram's question, poll and quiz stickers cannot be added through the API as far as I know (from
memory). The plan's "Story question list" would need the question written as plain words on the card, with the owner
adding a real question sticker by hand in the app if wanted. A reply to a Story card arrives as a message; the existing
reply tool answers comments, and Story replies would be handled as messages (`cloudflare/dm-worker`, not read for this
task).

## 7. What a carousel card maker must copy from `brand/reels/stills.py`

`brand/reels/stills.py` (215 lines) is mask specific and cannot run for Up Again as it is:
- `KEY = {"old-man-winter": "funny-face-balaclava-3pack"}` (line 33) and `STILLS = {"old-man-winter": [...]}` (line 36)
  are the only brand it knows. `main()` loops over `STILLS.items()`.
- Paths `GEM` (`footage/gemini/stills`), `KIT` (`kit images`) and `PAGE` (`cloudflare/pages/public/masks/img`) (lines
  28 to 30) all hold mask pictures, and the `masks` branch of `render()` (line 144) imports a mask hero image.
- `sys.path.insert(0, str(REPO / "reels/ads/balaclava-3pack"))` (line 23) and `from animatic import cut_out` are
  mask product code.
- `words_bad()` (line 169) reads the product record `product data/products/<KEY[brand]>.json` and its `honesty.banned`
  list, so it needs an Up Again key (`up-again-dog-stairs`, `BRANDS` line 79). The product record is described in
  `brand_post.py` line 77 as "does not exist yet". Check `product data/products/up-again-dog-stairs.json` before
  relying on it (not checked for this task).
- It writes the cut into `pieces.write_cut()` and gates on `pieces.gate(brand, name, 3)` and `pieces.unlisted()`
  (lines 195 to 203). Plan: "nothing writes `4-cut.md` for carousels or Stories", so a card maker must write it.

**Parts to copy into a new Up Again card maker** (suggested file `brand/reels/up-again/cards.py`, not created):
1. `font()` imported from `brand/reels/studio.py` line 29 (loads `Inter-SemiBold.otf` and `Inter-Regular.otf` from
   `brand/fonts` or `C:/Windows/Fonts`). Import it, do not copy it.
2. `centred(d, top, text, f, fill, shadow)` (lines 109 to 116): draws each row of a multi-line text centred, with an
   optional soft shadow. Copy as is. It uses `W = 1080`, `H = 1350` (line 27, Instagram's tallest feed picture, 4:5).
3. `fit(im, w, h)` (line 92) and `shade(im, top, bottom)` (line 98): fill the frame from a photo and darken the top and
   bottom so white words read on any photo. Copy as is.
4. The text layout of `render()` (lines 162 to 166): headline at the top (74 px), line under it (46 px), small label in
   the corner (24 px), for example "Real product photo" or "AI-made picture" (`AI` and `REAL`, lines 31 to 32).
5. `words_bad(brand, s)` (lines 169 to 179), rewritten for Up Again: the banned words of the Up Again product record, the
   store copy rules (`autonomy.copy_violations`), no dash (`DASHES`, line 34), and a row length limit. Note the limit
   in the code is `len(row) > 44` while its message says "30 letters": the check and the message disagree, so decide
   the right number when copying.
6. Also use `studio.SAFE` (`studio.py` line 323, `(120, 100, W-120, 1320)`) for the safe zone, per the plan's rule
   "Reel words: use studio.SAFE"; the Reel check at `studio.py` line 214 already flags words outside it.
7. Add what `stills.py` lacks and a carousel needs: several cards per post with the same size and style, a shared
   numbering, a last card that carries no link for stage 1 pieces (plan AC5), a "write 4-cut.md" step, and a contact
   sheet of all cards (the `sheet.jpg` code at lines 206 to 211 does that for stills).
8. The plan's health rule (AC6): every health tip card must say "ask your vet". Nothing in `stills.py` enforces it; the
   Up Again `words_bad()` should.

## 8. What I could not read or check

- Meta's current published rules on carousels (item counts, AI label on a carousel, Stories counting in the 100 a day,
  stickers by API) were not fetched: marked "from memory".
- Whether Instagram can fetch pictures from `draft.upagaindogs.pages.dev` was not tested.
- Whether `product data/products/up-again-dog-stairs.json` exists was not checked.
- Whether Metricool or Meta Business Suite is connected to @upagaindogs was not checked.
- `cloudflare/dm-worker` (how a Story reply arrives) was not read.
- The hourly cloud routine itself was not inspected (only the description in `docs/owner-decisions.md` line 6459 and the
  code it calls).
- The 12-13 posting itself: row 30 shows posted; `brand_posts.json` and `brand_stories.json` agree (the last Story
  record is `story-his-chew`, 2026-12-13 16:06 UTC).
