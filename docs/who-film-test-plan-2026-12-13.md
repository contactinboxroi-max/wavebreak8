# Who-film test for Up Again: plan, 2026-12-13

Plan for a fresh session. The lead (the session that runs this) writes no film code: it gives each task to a sub-agent,
checks the files itself, runs the checks, commits by explicit path and writes the result into Progress (section 8).
The planner skill is `.claude/skills/planner/SKILL.md`. Date checked: 2026-12-13 (api.ebay.com header).

## 1. Goal and done

**Owner's words, 2026-12-13 (the Go for this job):** "make a film test that answers the biggest problem it can. Make as many
films as you need, use all the tools a professional film maker would, download them if you need to."

**User story.** As the owner of Up Again, I want one drawn-film test that tells me who our films should speak to, so that
the next films, and everything near them (what we say, who we aim at), stop being a guess.

**Why this question, said plainly (verified by the lead on 2026-12-13, sources in section 2).**
- The biggest problem is "the first stranger pays" (owner, 2026-12-13, and 2026-11-16 for the masks). Last record: 115 page
  visits, 0 PayPal orders opened, 0 paid (week of 2026-12-04 to 12-10).
- A film cannot test that. Meta gives no profile visits for one Reel, a bio link tap is never per post, the page counts visits
  per day and per source tag (ig, fb, tt, gs, dm, test), never per film, and the `buy` count has no source at all. So no
  film can be judged at the step nearest payment. That limit is written into the test, not hidden.
- What a film can test: who sees it and passes it on. Of the levers in `docs/testing.md` step 3 (market, offer, who a
  film is for, feeling, format) the highest one a film can change is **who it speaks to**. Price and offer are higher but
  a film cannot test them: the Shopping read of 2026-12-17 (calendar `up-again-shopping-read`) is the first look at price.
- One step nearer money IS per film: the caption's last line "Comment DOG and we will message you the link"
  (`docs/owner-decisions.md` lines 6874 to 6920; the reply runs while `comment_reply.DM_LIVE_UPAGAIN` is on). The number of
  comments holding the word DOG, per film, is written beside each film as a second reading (`docs/testing.md` step 8). It
  is a lead only (a handful of comments), and it never decides the win line.
- The result tells us which opening stops fewer thumbs and which audience to aim the next films at. It does not tell us who watched,
  and it does not tell us whether anyone will pay.
- Power, said first: at about 100 reached a skip rate wanders by about 5 points, so one 10 point gap is about 1.5 standard errors.
  Expect "no clear winner" to be the likeliest result. The test is built to be cheap and honest, not to be sure.

**The test, in one line.** Three new drawn stories, each made twice and differing only in who the opening words speak to
(version `owner`: the person who lives with the old dog; version `child`: a grown child whose parent lives with the
old dog). Six films in all. Every story runs both versions, so differences between stories cannot make a false winner
(`docs/testing.md` step 5).

**Acceptance criteria (each has a proof in section 6).**
- AC1. The test is written down and the owner has said yes to its win line before any film is scheduled.
- AC2. In each story the two versions are identical except the opening words and the caption's first line (same drawing, same
  sound, same timing, same end card), proved by a tool (before the video is encoded, see T2.4), not by eye.
- AC3. All six films pass `studio.check` (no repeated frames, sound within limits, length 4 to 20 s, under 10 MB, words in
  the safe zone) and the lead has read every frame sheet.
- AC4. All six are drawn by the rig: no AI footage, scheduled with `--not-ai`.
- AC5. For each film the owner's own yes is quoted in the piece's `6-yes.md` before it is scheduled, and he is asked once, with the
  question he used himself on 2026-12-13: "would you send this to a friend?"
- AC6. Scheduling follows the written order: one film a day at one fixed time, the two versions of a story at least 3 days
  apart, the first version alternating between stories, no other Up Again film within 2 hours of a test film.
- AC7. Each film is read at 24 hours, the six reads are written into `experts/brands/up-again/results.md` and the test file,
  the win line is applied exactly as written, the owner is told in three short lines.

**Done** means AC1 to AC7 are true and Progress says so with evidence. A "told us nothing" result is a finished test, if it
is written down as that.

## 2. Read first (builder: read these before touching anything)

Owner style first: short answers, plain words, no technical terms without a plain one beside them. No em or en dashes in
anything written (a hook blocks them; check new text with `chr(8212)` and `chr(8211)`). Root `CLAUDE.md`, whole file.

| What | Where | Why |
|---|---|---|
| The testing loop | `docs/testing.md` lines 24 to 50 (the eight steps) and line 67 | the order of levers, one change, write before data, say what it is, count down to money; line 67 says Meta gives no profile visits per Reel |
| What "better film" means and the win line already accepted | `experts/brands/up-again/better-films.md` (Yardstick, Win line, Told us nothing, Gate) | the yardstick this test reuses; the owner accepted it 2026-12-13 |
| The earlier plan this one replaces for CP2 to CP4 | `docs/better-films-plan-2026-12-13.md` (sections 3, 5, 6) | task shapes that worked; its Progress ends on a "NOT paused" line |
| The three stories | `experts/brands/up-again/pieces/first-night-up/`, `takes-her-pillow/`, `wont-use-steps/` (each holds `1-idea.md`, `2-chain.md` and blank `3-shots.md`, `5-check.md`, `6-yes.md`) | the ideas, parked, Go sections blank; each `1-idea.md` already names a `research/findings/` file and passes except Go |
| The piece stage rules | `pieces.py` `stage_problems` (line 64 on), `BLANK` (line 31: any `{...}` left in a piece file fails), `rows()` (line 58: EVERY table in a file is read as beats or shots) | why the shapes in section 3 are what they are |
| The model 3-shots file | `experts/brands/up-again/pieces/her-back/3-shots.md` | four columns: Shot, File (a real path), Checked against, Seen |
| The DOG reply | `docs/owner-decisions.md` lines 6874 to 6920, `comment_reply.py` (`DM_LIVE_UPAGAIN`) | the per film near-money count |
| The idea research and rules | `experts/brands/up-again/carried-over.md` (line 36 for the check, line 76 for near copies), `experts/brands/up-again/promise.md`, `evidence.md` | what is verified about this audience; near copies conflict with the platform method |
| The film rig | `brand/reels/up-again/dog.py`, `person.py`, `ink.py`, `anim.py`; `brand/reels/studio.py` (SAFE at line 323, `check` at 174, `check_sound` at 218, `caption` at 332, `music` at 372) | what can be drawn and checked |
| The film script to copy | `brand/reels/up-again/reel_her_back.py` (267 lines; docstring lines 1 to 17 is the shot plan form; ends on a buyer photo card "Link in bio" for 2.4 s) | copy its structure for each story |
| The piece stages | `pieces.py` lines 130 to 175 (`gate`, `unlisted`, `write_cut`, `new`); templates in `experts/_templates/piece/` | the reel script calls `pieces.gate` (stages 1 to 3 must pass before a render) and writes `4-cut.md` |
| Posting | `reel_schedule.py` lines 1 to 30 (usage and rules), `brand_post.py` lines 1723 to 1746 (insight fields) | `add ... --not-ai`, one per brand per run, 30 minute gap, Facebook copy goes out too |
| Counts | `gift_counts.py --up-again`, `cloudflare/upagain/functions/count.js` line 18 (the tag list), `docs/upagain-orders.md` line 70 | page visits by day and tag; context only |
| Results log | `experts/brands/up-again/results.md` lines 35 to 46 | how reads are written; the two near-copy cases |
| Viral method | `experts/03_virality/METHOD.md` | the four answers every film needs before it is made or shown |

**Facts the lead verified (2026-12-13), do not re-learn them.**
- 25 Up Again films on record, last posted 2026-12-08. 21 reached 100 or more, 3 reached 1,000 or more: her-back 1,074 (skip
  25.7%), bed-days 1,041 (30.5%), his-chew 1,255 (28.7%). Pace on posting days was 2 to 5 a day.
- A true 24 hour read has been rare; several were read 1.5 to 4 days late. This plan gives every read a calendar item with a check.
- Near copies: mixed. will-she-use-teach reached 23 against 108 for its twin; two posts 30 minutes apart reached 3 views each;
  three other pairs did not hurt each other. A guess, not a finding. The plan spaces the versions by 3 days for that reason.
- Not yet checked online: tool download sizes below are from memory.
- The older who-test (`pieces/who-*`, `brand/reels/up-again/drafts/who-2026-12-10/`) reused two posted films with only a caption
  card changed, failed its cut check (5 to 7 repeated frames) and the owner would not send either. Those files, and the held
  calendar item `up-again-who-test`, belong to another job: do not edit, move or delete them. This plan makes new films.
- The rig draws one old tan dog and one woman (side on, a turn to face us), one bedroom at night, a bed, a pillow, the
  4-step product, a throw blanket. It cannot draw a second dog, a child, other rooms, outdoors, a talking mouth, a camera shake. Every
  story below stays inside that. The version difference is words only, so no new character is needed.
- Toolkit already installed: Python 3.12, numpy, Pillow, opencv, scipy, moviepy, pydub, soundfile, faster-whisper, edge-tts,
  piper-tts, ffmpeg inside `imageio_ffmpeg` (not on PATH; no ffprobe). Not installed: Blender, Inkscape, Krita, Audacity, DaVinci,
  Pencil2D, ImageMagick. Nothing in the repo can hear a film (see "Hearing" in section 3).

## 3. Tasks

Each task owns the files listed and no other. A sub-agent never runs git, never posts, never touches the calendar, the live store
or `product data/reel_schedule.json`, never pays, never downloads. The lead does those.

### The craft kit (what a professional would do, and what we do instead)

| Stage | Done here by | Download? |
|---|---|---|
| Script and storyboard | `1-idea.md`, `2-chain.md`, `3-shots.md` per piece (shot list with file and second) | no |
| Animatic (rough timing before drawing) | `python reel_<name>.py --at <seconds> ...` stills at every shot start, laid out as a strip; the lead reads it before the full render | no |
| Character and pose sheets | dog.py and person.py; the frame sheet of the render | no |
| Animation | the rig (twos or threes, follow-through, camera push) | no |
| Sound design and foley | synthesised in the script (tick, thump, bell, pad, hiss), one licensed music file from `reels/music` | not planned |
| Edit, timing, colour | the script's CUTS list, fixed palette in ink.py | no |
| Captions | `studio.caption` inside `studio.SAFE` | no |
| Quality check | `studio.check` and `check_sound` (inside every reel script run), `pieces.py check`, `who_diff.py` (new, task T2.4) | no |
| Cold readers | sub-agents told nothing, shown the sheet only: what is it about, what does the dog want, would you send it, to whom | no |
| Hearing | nothing in the repo can hear a film; loudness, peak and silence are measured, the owner is the only ear. Say so in each `5-check.md` | no |

**Downloads: none planned, because the rig already covers every stage above.** A download is allowed only if a check shows
a real gap (for example a story that needs a drawn prop the rig cannot make, or a sound the synth cannot make). Then the lead
asks the owner once, naming each file, its source and its size, and installs nothing without that yes. Candidates, from the
toolkit audit (sizes are from memory, not checked online): Audacity (audacityteam.org, GPL, about 30 MB) for recorded sound;
Pencil2D (pencil2d.org, GPL, about 30 MB) or Krita (krita.org, GPL, about 100 MB) for a hand-drawn extra; Inkscape
(inkscape.org, GPL, about 110 MB) for a new prop; Freesound.org CC0 files for real sounds. Check the license of anything that goes into a film.

### The three stories, with the version rule

All three come from the parked pieces. Each story has one drawing and two sets of opening words.

- **Version rule (the only thing that differs).** (a) The opening line, the first words on screen, shown from 0 s to about 2 s.
  (b) The first line of the post caption. Same word count within 2 words. Both inside `studio.SAFE` words and the safe zone.
  Everything else (every drawn frame outside the opening line's area, the sound, the timing, the cuts, the end card) must be
  byte-equal in the audio and pixel-equal in the frames outside the line's box. `who_diff.py` proves it.
- `owner` opener addresses the person who lives with the dog. `child` opener addresses an adult whose parent lives with the
  dog ("mom" or "dad", American English, the writer picks one and keeps it in all three). Draft pair per story, to be
  tightened by the sub-agent but not drifted from (they must fit `studio.SAFE` words): `takes-her-pillow`: owner "Your dog,
  your bed." / child "Mom's dog, mom's bed."; `first-night-up`: owner "His first night up, alone." / child "Mom's dog, first night up."; `wont-use-steps`: owner "He won't use the steps." (the story's own
  first line, so the opener IS this line) / child "Mom's dog won't use the steps." In `takes-her-pillow` the line "She said he's too old for the bed." stays
  in both versions unchanged (it is the joke); the opener sits before it and is short.
- The captions' first lines keep the same split. No price line, no sale line, no claim the product's record does not show
  (read `docs/listings/KITS.md` block for the product before the caption). End card: a buyer's own photo of the steps, "Link in bio", 2.4 s, as in her-back.

#### CP1 tasks (stages 1 to 3 for each story; three sub-agents in parallel, no shared file)

- **T1.1 `takes-her-pillow`**, owns `experts/brands/up-again/pieces/takes-her-pillow/` files `1-idea.md`, `2-chain.md`, `3-shots.md`.
  The story: the words "She said he's too old for the bed.", then he is on her pillow and she lies on the edge. The funny one.
- **T1.2 `first-night-up`**, owns `.../pieces/first-night-up/` files `1-idea.md`, `2-chain.md`, `3-shots.md`. The story: the dog climbs
  the steps alone for the first time and she pats the pillow. The tender one, no joke.
- **T1.3 `wont-use-steps`**, owns `.../pieces/wont-use-steps/` files `1-idea.md`, `2-chain.md`, `3-shots.md`. The story: opens on
  "He won't use the steps.", ends on "He took one." The existing optional last line "What did yours do first?" is kept only
  if it fits inside the safe zone and the 20 s limit.

For each, the sub-agent: (1) in `1-idea.md` fills ONLY the `## Go` section with the owner's words above, in quotation marks, with
the date 2026-12-13 (the `Research` section already names a finding: keep it); replaces the old win line in `Tests` with one line
pointing to `experts/brands/up-again/who-film-test.md`; (2) writes the four answers from `experts/03_virality/METHOD.md` (the joke,
the hook as a silent first frame, the one payoff on the product, the proven viral hook moved into our audience's world) as one
honest line each into `1-idea.md`, a weak answer fixed or said first; (3) in `2-chain.md` adds the two opening lines and two
caption first lines as BULLETS under a heading "Versions" (never a table: `rows()` would read it as beats and fail stage 2);
(4) fills `3-shots.md` as the model does, four columns: `Shot` (put the second marks in this cell), `File` (a real path that exists:
the reel script `brand/reels/up-again/reel_<name>.py` does not exist yet, so list the existing files the shot reuses, such as
`brand/reels/up-again/ink.py`, `dog.py`, `person.py` and the buyer photo the end card uses; ask the lead if a path is unclear),
`Checked against`, `Seen` (cite existing posted-film stills, not a new render). `pieces.unlisted` later rejects a file the cut uses
that is not listed, so list the buyer photo. No `{...}` braces anywhere in any piece file (the blank filter).
Pitfalls: the rig cannot draw a child or a talking mouth; the end card is 2.4 s; total length 7 to 14 s (her-back is 9.8 s); no dashes.
Proof for each: `python -c "import pieces;print(pieces.gate('up-again','<piece>',3))"` prints `[]`; and the dash check on the three files.

#### CP2 tasks (renders; four sub-agents in parallel, each owns different files)

- **T2.1** owns `brand/reels/up-again/reel_takes_her_pillow.py` and its outputs `brand/reels/up-again/takes-her-pillow-owner.mp4`, `takes-her-pillow-child.mp4`, `takes-her-pillow-owner-sheet.jpg`, `takes-her-pillow-child-sheet.jpg`.
- **T2.2** the same for `reel_first_night_up.py` and `first-night-up-owner|child.mp4` and sheets.
- **T2.3** the same for `reel_wont_use_steps.py` and `wont-use-steps-owner|child.mp4` and sheets.
- **T2.4** owns `brand/reels/up-again/who_diff.py` only. Usage: `python who_diff.py <story>`. Do NOT compare the encoded mp4s pixel for pixel:
  `studio.render` encodes with x264 CRF plus a rate cap, so changed pixels in the line box shift the encoder and pixels outside
  the box drift for a boring reason. Instead the reel script exposes `frame(t, version)` (the shared drawing function), `sound()` (the
  waveform array) and `LINE_BOX = (x0, y0, x1, y1)` (the bounding box of every opening line drawn, in 1080x1920 pixels). who_diff imports the story's
  module, calls `frame(t, "owner")` and `frame(t, "child")` at every frame time, compares them as numpy arrays outside `LINE_BOX`
  (must be exactly equal; the grain is seeded by frame number in `ink.finish`, so it is deterministic), and compares the two
  waveforms exactly. For the two mp4 files on disk it checks only: equal duration, equal frame count, mean grey difference outside the box
  under 1 level. Exit 0 when all hold, exit 1 and print the first different second and area otherwise. It needs
  `--selftest` on fixture arrays (no render): equal inputs pass; one changed pixel outside the box fails; a changed sample
  in the waveform fails; a change inside the box passes.

Each reel script (T2.1 to T2.3): copy `reel_her_back.py` (set its hard-coded `OUT` scratch folder to your own scratchpad path,
the lead gives it; do not leave another session's path); take a `--version owner|child|both` flag (default both; `--sheet` and `--at` still work per version); call
`pieces.gate("up-again", "<piece>", 3)` before drawing; use one shot function for both versions so the drawing cannot drift;
only the opening line text and its caption differ; export `frame(t, version)`, `sound()` and `LINE_BOX` (the box covers the
opening line for as long as it is on screen, 0 to about 2.5 s; the line must be gone by 3.4 s); run `studio.check` on each file;
write `4-cut.md` through `pieces.write_cut` with the owner version's path as `out` and the problems of BOTH files joined (it holds one output per piece: say in
the note that the child version is the same cut with other opening words). Pitfalls: `studio.SAFE` words only; the sound
must be built before the version split (same seed); the render must be deterministic (set any random seed once at the top,
no time-based values), otherwise `who_diff.py` fails for a boring reason; her-back is 8.0 MB so a longer film can pass 10 MB: keep under 9 MB.
Proof: `python reel_<name>.py` exits 0 and prints the check passing for both files; `python who_diff.py <story>` exits 0.

#### CP2 lead steps (after the four tasks return; never on a report alone)

- Read every frame of every sheet yourself, then read the opening second of each film silent (the hook). Write `5-check.md`
  with "Seen" and "Guessed" as in the template. Say what could not be checked (the sound).
- Fresh readers: for each story give two new sub-agents only the owner-version sheet and the child opener, told nothing
  about the test. Ask: what happens, what does the dog want, would you send it and to whom, what is the weakest second.
  Write their answers into `5-check.md`. A story whose readers cannot say what happens is redrawn once or dropped.

#### CP3 (lead only: the owner's look, and scheduling)

- ONE message to the owner, short, no recap: the three owner-version films (one file each, one question each, "would you send
  this to a friend?"); for each story one still of the child opener beside the owner opener, with the plain line "the child version
  is the same film with other opening words"; and the win line (the 3 lines of T0.2) for his yes or change. His answers, quoted and
  dated, go into each `6-yes.md` and into `who-film-test.md` ("Confirmed by the owner, <date>: ...") BEFORE anything is scheduled.
- Stories with a "no" are dropped from the test (or redrawn once if he says what to change). Fewer than 2 stories left: stop and
  write that as the result.
- Then, and only then, show the schedule as one table (film, UTC time, caption) and ask for one yes to exactly that table.
  Add each film with `python reel_schedule.py add up-again <film> <file> <caption> <at-UTC> "<owner's words>" --not-ai`
  after `python reel_schedule.py check`. Never "post now": scheduling only.
- Schedule shape (3 stories S1, S2, S3; O = owner version, C = child version), one film a day, one fixed UTC time (the lead
  picks it from the Up Again slot list in `brand_post.py`, the same on all days): day 1 S1-O, day 2 S2-C, day 3 S3-O, day 4 S1-C,
  day 5 S2-O, day 6 S3-C. Same story's two versions are 3 days apart; the first version alternates. With 2 stories: day 1 S1-O, day 2 S2-C, day 4 S1-C, day 5 S2-O.
  Start no earlier than the day after the owner's yes. Nothing else from Up Again within 2 hours either side of a test film; the
  other daily slots fill as usual (the 4 a day pace, `product data/autonomy/charter.json` and memory: fill by moving). Known
  imbalance, written into the test file: with 3 stories the owner version goes first twice and the child version once, and the second
  version of a story posts into a possible near copy penalty (will-she-use-teach reached 23 against 108 for its twin). With 2 or 4 stories the order balances.
- One calendar item per film `who-films-read-<film>` due 24 hours after its time, with a check that exits 0 when
  `experts/brands/up-again/results.md` holds a line for that film with its reach (command in section 6, AC7). Claim and close with `due.py`.

#### CP4 (reads and the result; the lead, after the sixth read)

- At each read time run `python brand_post.py status --brand=up-again` and take the film's reach, views, skip rate (reels_skip_rate),
  shares, saved, comments, average watch time. Write them to `results.md` as the line form in AC7 (section 6), exact, no rounding; any extra
  numbers (comments, watch time) go on a following indented line.
- For each film also write the number of comments holding the word DOG (read them from the film's comments; the Up Again caption's last line asks
  for it) and, if the reply was live, how many link messages went out (`comment_reply.py`). Second reading, never decides.
- Per day and per film window also write what exists, as context only: page visits by tag (`python gift_counts.py --up-again`) and
  the account's profile visits and link taps for that day if Meta gives them. They cannot be tied to one film and never decide.
- Apply the win line from `who-film-test.md` exactly as written. Write the result block there. Add an entry to `docs/owner-decisions.md`
  ("2026-12-13: who-film test (owner)" extended with the result and the dates).
- Tell the owner in three short lines: which version won or "told us nothing", the counts, and the one thing it does not answer (payment).
- Close the calendar items with `python due.py done <id>`. If the result is "no difference", say plainly: who it speaks to is not the lever,
  the next lever is the offer and price, and the Shopping read is where that starts.

### T0 (CP0, before any film): the test written down

- **T0.1** (sub-agent draft, lead verifies and owns the commit) owns `experts/brands/up-again/who-film-test.md` with these headings,
  all filled before any data: **Guess**, **The one change**, **Compared with**, **The number that judges it**, **Win line**,
  **Told us nothing**, **Order and spacing**, **Read dates**, **What it cannot answer**, **Result** (empty until CP4).
  Content to write (the lead gives the sub-agent these lines, then checks them):
  - Guess: the owner version and the child version skip differently; we do not know which is lower.
  - Judged by: per story, the skip rate (`reels_skip_rate`) at 24 hours, read when reach is 100 or more on both versions.
    Secondary, written but not deciding: sends plus saves per 100 reached, as in `better-films.md`.
  - Win line: a version "wins a story" when its skip rate is at least 10 points lower than the other version's, with 100 or more
    reached on both. The audience "wins the test" when the same version wins at least 2 of 3 stories (both of 2) and no story is won
    by the other version. Anything else is "no clear winner", reported as that.
  - Told us nothing: reach under 100 on either version of a story makes that story unreadable; fewer than 2 readable stories
    ends the test as "told us nothing". A gap under 10 points is "no difference", not a small win. A handful is a lead, never a
    finding: a winner is repeated (a second round of new stories) before it becomes a rule (`docs/testing.md` step 7).
  - Honest limit, written in: 100 reached gives a skip rate that can wander by about 5 points either way, so a 10 point gap on
    one story is weak; the test relies on the same direction in several stories.
  - What it cannot answer: whether anyone pays. No film can be tied to a visit or an order (`docs/testing.md` line 67; the bio
    link is one URL and the `buy` count has no source). The money counts are written beside each film as context.
- **T0.2** (lead) the calendar items `who-films-cp1` to `who-films-cp4` already exist (added 2026-12-13, with the plan). Check each is
  still right when you reach it, set the real due dates when CP3 closes, and add one line in `docs/owner-decisions.md` recording the owner's words of
  2026-12-13 as the Go. `better-films-cp2`, `cp3`, `cp4` are folded into this plan: close them with `due.py done --note` naming this plan
  when the matching checkpoint here closes, not before.
- **The owner is asked once, inside the CP3 message** (3 lines, plain words): "Win line for the who-film test: one version wins a story when its skip
  rate is 10 points lower, with 100 or more reached each; it wins the test when it wins 2 of 3 stories and loses none. Yes, or
  change it?" Until then `who-film-test.md` says "Proposed, not yet confirmed". His reply, quoted and dated, goes in as "Confirmed
  by the owner, <date>" before any film is scheduled. Nothing is measured before that, so the line is still fixed before data.

## 4. Checkpoints

Each delivers something that works alone, has a named check, and is committed (explicit paths only, never `git add -A`; the tree
holds other jobs' files) before the next starts.

| CP | Delivers | Check | Who |
|---|---|---|---|
| CP0 | the test written down as "Proposed", calendar items checked | the heading part of the AC1 command (without the "Confirmed" assert) | T0.1 sub-agent, T0.2 lead |
| CP1 | three pieces with stages 1 to 3 done | `python pieces.py check up-again <piece>` for the three, dash check | T1.1 to T1.3 parallel (different folders) |
| CP2 | six drawn films, the diff tool, sheets read, cold readers done | AC2 and AC3 commands, then the lead's frame reading | T2.1 to T2.4 parallel, then the lead |
| CP3 | the owner's yes per film and on the win line, six films scheduled | AC1, AC4, AC5 and AC6 commands, `python reel_schedule.py list` | lead only |
| CP4 | six reads, the result, the owner told | AC7 command | lead, over about 8 days |

T1.x run in parallel because each owns one folder. T2.1 to T2.3 wait for their own CP1 task to pass (the gate needs stages 1 to 3);
T2.4 depends on nothing and can start at the beginning of CP1, but it needs the `LINE_BOX` name from the reel scripts, so
its selftest uses its own fixtures and its real run waits for CP2. CP3 waits for the owner. CP4 waits for the clock.

## 5. How it runs

1. Read this whole plan. Run `python inbox.py` first (exit 1 means could not check). Claim the calendar item:
   `python due.py claim who-films-cp1 --by who-films`. Read root `CLAUDE.md` and `docs/rules/every-write.md` before CP3.
2. You are the lead and write no code. At the start of each checkpoint give every task that can run in parallel to its own
   sub-agent, all at once, each brief naming its task, its files and only those, the bar to meet, the report format (under 150 words:
   what changed, the proof command and its exit code, anything not done) and "do not run git, do not post, do not touch the calendar".
3. After each sub-agent returns, open the files yourself and run the proof command. Anything that does not match goes back to the
   sub-agent or is fixed. A report is never evidence.
4. Commit each checkpoint by explicit path, with the Co-Authored-By line the session gives you. Then write the result, the evidence and
   the date into Progress (section 8), update the calendar item with `due.py done`, and only then start the next.
5. If something comes up that is not in the plan, write it into the plan before anyone builds it.
6. Owner touches are only these: one message with three films, three questions and the win line (CP3), one yes on the
   schedule table (CP3), the final three lines (CP4). Anything else is a decision you make and write down. Keep every message short:
   the owner asked, more than once, for short answers. Never write "I don't know" back to him as a question. Offer one recommended action.
7. After each checkpoint, if the context window is half full, write which checkpoint is next into Progress and stop. At the 200k
   warning, update Progress and ask the owner to type `/compact`.
8. Live writes: scheduling goes through `reel_schedule.py add` only after the owner's yes to the exact table (charter goal 0: no
   film joins the queue without his yes). Never pay, accept terms, rotate credentials, post now, or download without the owner's yes
   naming file, source and size. The held items (`up-again-make-funnel`, `up-again-climb-b-bed`, `up-again-christmas-films`,
   `up-again-who-test`) stay held; paid search stays held.
9. Never learn the same thing twice: the facts in section 2 are verified; reopen one only with new evidence, said first.

## 6. Proof

Run from the repo root. Each criterion has a check, and the one-line change that must make it fail. When a check is written,
make the change, see it fail, then undo it with the exact reverse edit (never by resetting files).

| AC | Check | One-line change that must fail it |
|---|---|---|
| AC1 | `python -I -c "t=open('experts/brands/up-again/who-film-test.md',encoding='utf-8').read();[t.index(h) for h in ('Guess','The one change','Compared with','The number that judges it','Win line','Told us nothing','Order and spacing','Read dates','What it cannot answer','Result')];assert 'Confirmed by the owner' in t;assert chr(8212) not in t and chr(8211) not in t"` run BEFORE the first `reel_schedule.py add`; the lead states the order in Progress (commit of the confirmed test file, then commit of the schedule) | delete the line "Confirmed by the owner" |
| AC2 | `python brand/reels/up-again/who_diff.py takes-her-pillow`, then `first-night-up`, then `wont-use-steps`: exit 0 each; and `python brand/reels/up-again/who_diff.py --selftest` | in one reel script change one dog pose in the child version only |
| AC3 | `python brand/reels/up-again/reel_<name>.py` exits 0 and prints the check passing for both files, for all three scripts; the lead's read of all six sheets is written in each `5-check.md` | set one film's last shot to run past 20 s |
| AC4 | `python -I -c "import json;E=json.load(open('product data/reel_schedule.json',encoding='utf-8'))['entries'];W=[e for e in E if e['film'].startswith(('takes-her-pillow-','first-night-up-','wont-use-steps-'))];assert len(W)==6 and all(e.get('ai') is False and e.get('approved') for e in W),W"` (the file is `{"entries": [...]}`; the flag is `"ai": false`; the owner's words are in `"approved"`; with fewer stories, 2 rows per story) | schedule one without `--not-ai` |
| AC5 | `python -c "import pieces;[print(p,pieces.gate('up-again',p,6)) for p in ('takes-her-pillow','first-night-up','wont-use-steps')]"` prints `[]` for each (`pieces.py check` itself exits 0 even when stages are open, so read its output or use `gate`) | put back the placeholder "{the owner's words ...}" in one `6-yes.md` |
| AC6 | a short script the lead writes in the scratchpad reads `reel_schedule.json`: same UTC time on all days, two versions of a story at least 3 days apart, first version alternates, no other Up Again row within 2 h; prints OK or the row at fault | move one film one day closer to its twin |
| AC7 | `python -I -c "import re;t=open('experts/brands/up-again/results.md',encoding='utf-8').read();[re.search('who-film '+f+r': reach \d+',t) or (_ for _ in ()).throw(AssertionError(f)) for f in ('takes-her-pillow-owner','takes-her-pillow-child','first-night-up-owner','first-night-up-child','wont-use-steps-owner','wont-use-steps-child')]"` (`results.md` is free prose, so the lead writes each film as one line in exactly this form: `- who-film <film>: reach N, views N, skip N%, shares N, saved N, DOG comments N, read <UTC time>`) and the Result block of `who-film-test.md` is filled and names the win line it applied. (With fewer stories, the list shortens to the stories scheduled.) | leave one film's reach out of `results.md` |

**Whole-build checks.** `python pieces.py --selftest`; `python brand/reels/up-again/who_diff.py --selftest`;
`python due.py` (the items show, none wrongly closed); the dash check on every new file; `python inbox.py` still exits 0 and its staleness
line still reads zeros; `git status` shows only the files this plan owns as new, and the other jobs' modified files untouched.
**Before calling it done:** use it through the real entry point: `python reel_schedule.py list` shows six films, each with the owner's
words; open one film from the repo path the schedule names and watch it start to end.

## 7. Review findings

Fresh reviewer, 2026-12-13, 12 findings. Each was checked by the lead against the files; all 12 are applied above.
1. AC4's check could not run (`reel_schedule.json` is `{"entries": [...]}`, flag `"ai": false`, words in `"approved"`): fixed in section 6.
2. `who_diff.py` on encoded mp4s would fail for x264 rate control: it now compares pre-encode frames and waveforms (T2.4).
3. `3-shots.md` shape broke the gate (four cells, cell 2 a real path): fixed in the T1 text.
4. A "Versions" table would be read as beats: bullets, and no `{...}` braces (T1 text).
5. Research and Go confusion: only Go is filled; all three pieces hold blank 3, 5, 6; old win line replaced by a pointer (T1 text, section 2).
6. The child films were never seen by the owner: CP3 shows a still of each child opener and says they are the same film with other words;
   the win-line yes moved into the same message (one fewer touch).
7. The 4 a day pace and the order imbalance are now written in the schedule shape and in the limits.
8. Power and what is measured: written into section 1 (about 1.5 standard errors; likeliest result "no clear winner"; it tests
   which opening stops fewer thumbs, not who watched). Reviewer's catch: a per film near-money count exists (comments holding DOG);
   added as a second reading, and the earlier claim "no film step near money" is narrowed to visits and orders.
9. "Mum" is British: "mom" (US buyers).
10. AC1, AC5 and AC7 checks tightened (`gate` returns lists; `pieces.py check` exits 0 even when stages are open).
11. `write_cut` holds one output per piece, the scratch `OUT` path, `LINE_BOX` span: stated in the reel script text.
12. Draft opener pairs per story given, with the joke line in `takes-her-pillow` kept unchanged.

## 8. Progress

**2026-12-13, CP0 and CP1 done (lead read every file, ran every proof).** Order change: T0.1, T1.1 to T1.3 and T2.4 ran at
the same time (different files); nothing in the plan depends on CP0 finishing first.
- CP0: `experts/brands/up-again/who-film-test.md` written, all ten headings, "Proposed, not yet confirmed". The heading proof prints
  ok. Lead changed one agent line: a late read is marked late and still used (the agent had made it "not counted").
- CP1: `pieces.gate('up-again', p, 3)` prints `[]` for takes-her-pillow, first-night-up, wont-use-steps; `pieces.py --selftest` exit 0;
  no dash in the 17 files. Go sections hold the owner's words of 2026-12-13.
- T2.4: `who_diff.py --selftest` exit 0 (7 cases). Its real path (import a reel script, `studio.RNG` reseed, `sound(version)`) is
  untested until CP2 has scripts.
- Change from the draft openers (accepted): first-night-up owner "His climb up, alone." / child "Mom's dog climbs up alone." ("first
  night" is never shown, it would claim how soon a dog uses the steps). Others as drafted: takes-her-pillow "Your dog, your bed." /
  "Mom's dog, mom's bed." (size 64 both); wont-use-steps "He won't use the steps." / "Mom's dog won't use the steps." (two lines, size 72).
- Facts found: `docs/listings/KITS.md` has no Up Again block, the agents used `experts/brands/up-again/product.md`. `reel_<name>.py` is not
  listed in any `3-shots.md`: each T2.x agent MUST add its own row (script path) or `pieces.unlisted` rejects the cut. wont-use-steps
  needs a new held face turned to the viewer and a paw held in the air; first-night-up needs the round floor bed (see
  `reel_his_chew.py`); takes-her-pillow needs her lying at the edge and him on the pillow (new drawing, listed in its 2-chain.md).
- `python inbox.py`: exit 10 (goals behind, not a failure), its freshness line already showed problems from other jobs.
- NEXT: CP2. Three reel scripts, one agent each (T2.1 to T2.3), then the lead reads every frame sheet, then cold readers.

**2026-12-13 later, CP2 started (state at the 200k context warning).**
- CP0 and CP1 committed as dbb89d32. `who-films-cp1` stays claimed and open: its check needs "Confirmed by the owner" in who-film-test.md, which is added after his yes in the CP3 message.
- CP2 agents launched in parallel, each owns one reel script plus one row added to its own 3-shots.md plus 4-cut.md: T2.1 takes-her-pillow (agent aec1dce0fdf352434), T2.2 first-night-up (agent a3e5ac9773addc300), T2.3 wont-use-steps (agent ab20df134ae9a2d76). T2.3 (ab20df134ae9a2d76) handed back INCOMPLETE twice: script written, 3-shots row added (gate prints []), full render of both versions running in the background, log `C:/Users/Hugil/AppData/Local/Temp/claude/s/513853739471/scratchpad/wus/run.log` (ends with an "exit N" line). Not run: studio.check, who_diff, gate 4, sizes.
- T2.3 own weak points: tread 66 px vs paws about 100 px, so he ends sitting upright on step one, not standing; rump over the tread lip; hind legs stretched on the climb; top step may be cropped at the right.
- NEXT: when each agent returns, the lead runs the three proofs itself (`python brand/reels/up-again/reel_<name>.py`, `python brand/reels/up-again/who_diff.py <story>`, gate 4), reads EVERY frame sheet, writes `5-check.md` (Seen and Guessed; the sound cannot be heard), then cold readers (two fresh sub-agents per story, told nothing, sheet only). Then CP3 (owner message), never schedule before his yes.

**2026-12-13 CP2 done (lead ran the proofs, read every sheet).**
- Six films built: `brand/reels/up-again/{takes-her-pillow,first-night-up,wont-use-steps}-{owner,child}.mp4` (7.5 to 7.9 MB each, under 9 MB) with their sheets. Lengths 11.0 s, 11.9 s, 10.8 s (324 frames).
- `studio.check` passes for all six files (lead ran it on the mp4s with each script's planned cuts). `pieces.gate('up-again', p, 5)` prints `[]` for all three.
- `who_diff.py <story>` exit 0 for all three (frames equal outside the line box, sound equal) and `--selftest` exit 0. Changed the tool after its first real run: the encoded-file check failed takes-her-pillow at 2.06 grey levels against a limit of 1.0, but each mp4 differs from its own drawn frames by 2.55 (encoder noise), so the limit is now "no larger than the encoder's own error". Exact frame and sound checks are unchanged.
- wont-use-steps: the script did not declare its end-card cut at 8.4 s as planned (check flagged it as a jump); lead fixed `check(out, cuts=[T_END])`.
- Lead read all 16 sheets per story pair and the end cards. Cold readers (2 fresh sub-agents per story, told nothing about any test): all six could say what happens and what the dog wants. Weak points are in each `5-check.md` (the speaker "she" is never shown; steps seen but not named; quiet films; wont-use-steps middle is slow and its payoff small; one reader saw the person in first-night-up as a boy).
- Agents T2.1 and T2.2 hit the usage limit mid-report; their files were verified by the lead, not taken from their reports.
- NEXT: commit CP2, close `who-films-cp2`, then CP3: one message to the owner with the three owner films, the win line, then his yes before anything is scheduled.

**2026-12-13 CP3 done (owner yes recorded, six films scheduled).**
- Order kept: AC1 command passed first (who-film-test.md confirmed, commit bb4aa274), then the six `reel_schedule.py add ... --not-ai` calls. `reel_schedule.py check` was OK for both Instagram and the Facebook Page.
- Owner, asked "would you send it to a friend?": would not (no friend with that problem); then "Schedule the films for the test anyway"; "Yes on the 6 films at 1 a day."; win line "Keep it" (declined 5 points with 500 reached). Quoted in each `6-yes.md` and in `who-film-test.md`.
- AC4: six entries, `"ai": false`, `approved` set. AC5: `pieces.gate('up-again', p, 6)` prints `[]` for all three. AC6: lead's script prints OK (one fixed 01:00 UTC time, twins 3 days apart, no other Up Again Reel within 2 h). Schedule: 2026-12-15 takes-her-pillow-owner, 12-16 first-night-up-child, 12-17 wont-use-steps-owner, 12-18 takes-her-pillow-child, 12-19 first-night-up-owner, 12-20 wont-use-steps-child.
- Calendar: six items `who-films-read-<film>` (due 24 h after each post, with a check on results.md), `who-films-cp4` moved to 2026-12-22.
- Open, told to the owner: only a daily Story is queued on those days, so the page has 1 Reel a day against its 4 a day target; he has not asked to fill the gaps.
- NEXT: CP4. At each 24 h read run `python brand_post.py status --brand=up-again`, write the results.md line, apply the win line exactly as written.
