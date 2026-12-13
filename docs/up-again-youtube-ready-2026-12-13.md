# Up Again on YouTube Shorts: is it ready? (checked 2026-12-13, task T0.3)

## The answer

Half ready. The channel is open and the permission step has already been done. No Up Again film has a YouTube
version yet, so nothing can be uploaded today. The owner has no steps left to do for the channel itself. The one
thing the owner must give is a yes on which films go to YouTube and on the first Short's exact words.

- Channel open: yes. Owner said it already exists, and the calendar item (up-again-youtube-channel, which holds
  q-0201's steps) records it: the old mask channel was renamed Up Again, handle @upagaindogs, 32 subscribers, 6 Shorts
  on it (the mask ones). Written 2026-12-12.
- Permission step (`youtube-auth`) run: yes. The three Up Again keys (`YOUTUBE_CLIENT_ID_UP_AGAIN`,
  `YOUTUBE_CLIENT_SECRET_UP_AGAIN`, `YOUTUBE_REFRESH_TOKEN_UP_AGAIN`) are all in `.env` with values (checked by name
  and length only, nothing printed; `.env` last changed 2026-12-12 22:49). The calendar says Claude ran it in the
  owner's Chrome on 2026-12-12 and a test read of the channel came back as Up Again. This check made no call to
  YouTube, so today's key still working is not proven by this check.
- Films with a YouTube version: none. The folder `footage/reels/up-again/` does not exist. 25 Up Again films are
  out on Instagram; all 25 are waiting for a YouTube cut.
- Uploads so far for Up Again: none. `product data/youtube_posts.json` holds only mask-brand rows (32), no Up Again
  rows.

## Things to know before anyone uploads

1. The Up Again keys share the mask channel's Google app (same client id and secret). Only the lasting key
   differs. The old mask key is refused by Google (calendar, 2026-12-12) and points to the same channel anyway.
2. Google "Testing mode" keys end after about 7 days (code comment, `youtube_key`). If it is in Testing mode, the key
   from 2026-12-12 stops working around 2026-12-19, and the owner would have to redo the permission step. Whether it
   is in Testing mode is not known. The first upload or `youtube-read` will show it; the error then says to run
   `youtube-auth` again.
3. The owner said no on 2026-12-12 to YouTube copies of his-chew, bed-days and her-back (the 3 best of the 25
   posted films). The tool's plan still lists all three. Do not cut or upload them, and do not re-propose without a
   new reason (calendar). The calendar says to ask the owner which films they do want on YouTube.
4. The charter limit `youtube_shorts_per_day` = 4 is worded for @OldManWinterCo, but that handle is now the Up Again
   channel, so it applies. The routine's own `youtube_due` step only runs where the Up Again keys are in the
   environment, and it uploads at most one Short a run with a release time. It also needs a cut to exist, so with no
   cuts it does nothing. After the keys are in, if the routine runs on this laptop with `.env`, uploads happen only
   once cuts exist.
5. Link counting: `cloudflare/upagain/functions/count.js` TAGS does not yet have `yt` (it lists ig, fb, tt, gs, dm,
   test). Until it is added, visits from `?src=yt` are not counted apart. Editing that file is a write to the live
   page's code (a deploy), so it follows the usual yes. This is calendar step 3.
6. `brand/reels/machine.py` has no Up Again entry (every `FILMS` key is the mask brand), so the tool's own hint
   "python brand/reels/machine.py films NAME --youtube" does not work for Up Again films. Each film's own script in
   `brand/reels/up-again/reel_*.py` must be re-run instead, with the end card saying "Link on our channel" in place of
   "Link in bio" (the text is hard-coded; 15 scripts contain "Link in bio", none has a YouTube switch yet), writing to
   `footage/reels/up-again/youtube/<film>.mp4`. The tool only accepts a file over 10 kB at that exact path.
7. Films with no script of their own under `brand/reels/up-again/`: e-he-waits, c-her-hand, night-pain-1-back
   (and likely night-pain-3-floor, overnight-A/B; not checked). These cannot be re-cut the same way and can wait.
   Scripts found: reel_bed_days, bed_fit (also bed-fit-mine), climb_again, first_night_up, floor_bed, her_back,
   his_chew, his_spot, his_system, lights_out (also lights-out-plan, lights-out-proud, still-jumps, stopped-asking,
   climb-again), never_use, stubborn_dog, takes_her_pillow, things_she_tried, will_she_use (also
   will-she-use-teach), wont_use_steps.
8. The three titles in the tool's plan that come out empty (night-pain-*, c-her-hand) have no caption on file, so
   `youtube-post` would refuse them.

## What the owner must do

Nothing for the channel or the permission step. The owner is needed for two yeses:

1. Which of the remaining films go on YouTube (not his-chew, bed-days, her-back). The plan lists best first.
2. The first Short's exact words (title and description). The lead shows them with
   `python brand_post.py youtube 1 --brand=up-again`, and the owner says yes to those words before any upload.
   Anything that touches the live page (the `yt` tag in count.js) is also a yes, shown first.

If Google refuses the stored key (see point 2), the owner repeats the permission step: Claude runs
`python brand_post.py youtube-auth "<client file>" --brand=up-again` and the owner picks the Up Again channel in the
Google window and presses Allow.

## What the lead can do once the yeses are in (exact commands)

All with `PYTHONIOENCODING=utf-8`, from the repo root. `--brand=up-again` is required each time.

1. Claim the work: `python due.py claim up-again-youtube-channel --by <task>`.
2. See what is next and under which words (read-only, posts nothing):
   `python brand_post.py youtube 10 --brand=up-again`
3. Make the cuts, one film at a time: copy the film's own `brand/reels/up-again/reel_<name>.py` end card to say
   "Link on our channel" (one switch, no history in comments), run it, write the file to
   `footage/reels/up-again/youtube/<film>.mp4`, and look at every frame of the end card before use.
   The first Short is best a film the owner has said yes to.
4. Check the plan sees the cut and gives it a release time:
   `python brand_post.py youtube 3 --brand=up-again` (the line must show the file path and a SCHEDULE time, not
   "NOT CUT").
5. Show the owner the first Short's title and description (step above), wait for the yes.
6. Upload one Short, held private and released at its slot (8 AM, 1 PM, 5 PM, 10 PM US Eastern):
   `python brand_post.py youtube-post <film> --brand=up-again` (this only prints the title and release time), then
   with the yes: `python brand_post.py youtube-post <film> --commit --brand=up-again`. It writes the row into
   `product data/youtube_posts.json` and the ledger. Undo: delete the video in YouTube Studio.
7. Read views later: `python brand_post.py youtube-read --brand=up-again` (views only; YouTube gives no sends or
   saves).
8. After the first Short is out, the routine's `youtube_due` posts the rest at the charter's number a day.
9. Add the `yt` tag to `cloudflare/upagain/functions/count.js` TAGS on the owner's yes, then close the item:
   `python due.py done up-again-youtube-channel` (its check passes now: it only tests that the three key names are in
   `.env`; so close it with `--note` saying how the cuts and first upload were checked).

## Not readable or not checked

- Nothing was unreadable. `.env` was read for key names, value presence and equality only; no value was printed.
- Not checked: whether Google still accepts the key today (no YouTube call was allowed); whether the Google app is in
  Testing mode; whether the six Shorts on the channel are all mask films; the full list of which of the 25 films map
  to which script beyond the grep above.
