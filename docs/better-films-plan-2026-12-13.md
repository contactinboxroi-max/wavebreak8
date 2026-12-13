# Better films for Up Again: plan, 2026-12-13

Written by the planner skill after the owner agreed the goal in chat on 2026-12-13. No code and no film is made in this
phase. The session that runs this plan is the lead: it writes no film code and drives sub-agents (section 5).

## 1. Goal and done

**Owner's words, 2026-12-13:** "I want you to help me define what 'better films' mean and then I want you to make
them." Answers to three questions the same day, picked from a menu (the option text is his answer): "Up Again, lift the hold"; "Sent or saved" as the
main yardstick; "AI clips with an event and a reaction" as how the films are made. So: films are for **Up Again**, the hold of 2026-12-09 is
lifted for this job, the first yardstick is **sent or saved**, the films were first picked as **AI clips with an event and a reaction**.

**Changed the same day (owner, after reading the summary of this plan): "Yes, and I do prefer the animation style".** His yes was to the drawn control and he chose the animation style, so the films are **drawn animated films** in the code drawn ink style of her-back, bed-days and his-chew, with **no AI footage**. His pick of AI clips from the menu is replaced by his own words. What this changes is listed in section 8 and applied below.

**User story.** As the owner of Up Again, I want a written, measured meaning of "a better film" and then three new
films made to it, so that more people send a film to one person or save it, which almost no film has earned: the best
arm so far is 0.14 sends plus saves per 100 reached, and bed-days (2 shares, 2 saves) is the only film with sends.

**Acceptance criteria** (each has its proof in section 6):
1. **AC1, the meaning is written once.** One file, `experts/brands/up-again/better-films.md`, holds: the yardstick
   (sends plus saves per 100 reached, then skip rate), the win line and the "told us nothing" line, both written before
   any data; a gate every film must pass before it is shown; the read date. It points to records and copies no number.
2. **AC2, the hold is lifted on record.** A dated entry in `docs/owner-decisions.md` quotes the owner's words and says
   which held calendar items stay held.
3. **AC3, three ideas, each honest before anything is made.** Three pieces, each with a filled `1-idea.md` and
   `2-chain.md`: the four answers (joke, hook, payoff, viral hook moved to dog owners), a reference with measured
   numbers or "New idea" and why, the line "who sends it to whom", the one event and the one reaction, and a test line
   (guess, one change, number, win line). The owner says yes to the ideas before any clip is made.
4. **AC4, three films made clean.** For each yes'd idea: one drawn film in the ink style (the shared dog of `dog.py`, her from `person.py`,
   the room from `ink.py`, the motion from `anim.py`), one character in one world, an event and a reaction, no AI footage;
   every frame read on a sheet, fresh readers told nothing, a phone size render; the cut passes the tool's check; the owner's yes on that exact cut is quoted in `6-yes.md`.
5. **AC5, posted only on a yes, read on a date.** Posting is scheduled (never "right now") only after AC4's yes. Each
   film has a calendar item with a `check` for its 24 hour read, and the read lands in `experts/brands/up-again/results.md`.
6. **AC6, house rules hold.** No em dashes or en dashes in anything written. Each checkpoint is committed to master
   with only its own files.

**Not in this job:** Google Shopping, the Misrepresentation review, paid ads, new products. Paid search stays held
(owner 2026-12-12). The older HELD calendar items (`up-again-make-funnel`, `up-again-climb-b-bed`,
`up-again-christmas-films`, `up-again-who-test`, and any other marked HELD 2026-12-09) stay held until the owner
says; CP1 asks once.

**Said plainly before starting:** nothing predicts views (`experts/03_virality/METHOD.md` lines 74 to 79). This plan
removes weak ideas and makes clean films. It cannot make a film go viral. Three films is a lead, never a finding.
The three best films so far (her-back, bed-days, his-chew: skip 25.7% to 30.5% at the read of 2026-12-13, over 1,000 views each) are
**code-drawn ink films, not AI clips**; five of the seven AI-labelled films, those that reached 30 or more, skipped 38.8% to 62.3% (`product data/brand_posts.json`; the other two reached 3 views or fewer). No AI film has met a 35% skip. The owner first picked AI clips, then said "Yes, and I do prefer the animation style", so the films are drawn: the style
with the best skip numbers so far. The three best drawn films are the like for like comparison. A drawn film can meet the
35% skip line the AI films never did, so the CP1 ask offers skip as a second line.

## 2. Read first

Everyone who builds from this plan reads these. Line numbers are as read on 2026-12-13.

| File | Lines or section | Why |
|---|---|---|
| `CLAUDE.md` (root) | whole | house rules: no dashes, owner's yes before live writes, one lead per job, Kem's practices |
| `docs/rules/every-write.md` | top 60 lines | rules before any write to the live store |
| `experts/CONTEXT.md` | "The stages" table (six stages, what `pieces.py` checks); "Stage 1's four lenses" | the flow every piece follows |
| `experts/03_virality/METHOD.md` | 5 to 31 (the four answers and how each is tested), 33 to 42 (stop, hold, send, replay, speak), 74 to 79 (what it cannot do; "would a viewer send this to one particular person?" 65% on 80 fresh pairs, 43% on our 23 pairs) | the gate and the one test that was measured |
| `experts/brands/up-again/carried-over.md` | owner's quote at the top; section 1 Verified; section 2 Never tested; section 3 To test; "How to test" | what is settled, what is the owner's values, what is a guess. Do not re-learn it |
| `experts/brands/up-again/results.md` | 63 to 91 (books test, late re-read) and 92 to 94 | the baseline: current arm 2 sends plus saves in 1,420 reached (0.14 per 100); books arm 4 in 2,497 (4 days, one film) |
| `experts/brands/up-again/evidence.md` | "Which shapes look open"; "Shapes lost" | shapes with numbers; what already failed |
| `experts/brands/up-again/audience.md`, `product.md`, `promise.md` | whole | who it is for and what is true about the steps. The steps are shown exactly as built |
| `docs/testing.md` | 24 to 50 (the loop, steps 1 to 8) | write the test before data; one change; a handful is a lead |
| `docs/owner-decisions.md` | 6923 to 6950 (the 2026-12-09 hold) and the 2026-12-12 entries after it | what is being lifted, and the Christmas line removal |
| `docs/reel-machine.md` | 89 to 135, "Making footage in Gemini" | how a clip is made in the owner's Gemini (written for the mask brand: balaclava, goggles; the method carries, the examples do not); Gemini will not move a bare face |
| `experts/brands/up-again/pieces/climb-again/3-shots.md`, `footage/upagain/climb-again/` | whole | the worked Up Again example: a start picture of the steps, the Gemini clip, the shot record |
| `experts/brands/up-again/briefs/2026-12-03-funnel-batch.md` | line 160 (Gemini about 3 clips a day), lines 21 to 41 (settings, not rules) | the daily limit and the honesty rules |
| `experts/brands/up-again/pieces/bed-days/1-idea.md`, `2-chain.md` | whole | the best finished piece files, as the form to copy |
| `brand/reels/up-again/reel_climb_again.py` | whole | the one film script that cuts a Gemini clip (longest watch, 7.9 s). Copy for an AI clip film |
| `brand/reels/up-again/reel_bed_days.py` | whole | the drawn film that sent and saved the most. Read only if the owner picks the drawn control |
| Memory notes (open in the memory folder) | `ai-films-hit-ceiling`, `no-stitched-ai-montage`, `read-every-frame-ai-clips`, `ai-clip-hands-and-put-on`, `ai-clip-sound-and-smoothing`, `no-fake-authenticity`, `gemini-clips-free-make-as-many`, `film-four-answers`, `idea-before-execution`, `wide-before-narrow`, `post-means-schedule`, `owner-wants-short-light-answers` | the owner's corrections on AI films. Each is a past failure |

**Changed 2026-12-13 (the films are drawn):** the rows about Gemini (`docs/reel-machine.md` 89 to 135, the funnel brief line 160, `pieces/climb-again`, `reel_climb_again.py`) and the memory notes about AI clips apply only if an AI clip is asked for later. Read instead: `brand/reels/up-again/reel_her_back.py` (whole), the docstrings at the top of `dog.py`, `ink.py`, `person.py`, `anim.py`, and for each of her-back, bed-days and his-chew its `pieces/<name>/3-shots.md`, `5-check.md` and `6-yes.md` (the cold reads and the owner's yes).

**Do not load:** the mask brand's folders (their lessons reach a piece only through `carried-over.md`), other pieces
unless comparing, the tools' code.

**Existing code and files to copy:** `python pieces.py new up-again <piece>` copies the blank stage files from
`experts/_templates/piece/`. Brief form: `experts/_templates/brief.md`. Calendar item form: any entry of
`product data/autonomy/calendar.json` (`id`, `due`, `what`, `why`, `then`, `check`, `repeat_days`, `done`); copy
`up-again-books-c-posted` or `up-again-who-test`, which carry a `check`; `up-again-books-test-24h` does not.

## 3. Tasks

A sub-agent owns exactly the files named. No two tasks in one checkpoint share a file. No sub-agent runs git, writes
to the live store, posts, pays or touches the calendar; the lead does those.

**Checkpoint 1: the meaning**
- **T1.1 (sub-agent), owns `experts/brands/up-again/better-films.md` (new).** Write the definition by the three lists
  of `carried-over.md` (verified, owner's values, to test), in plain words. Required content:
  - Yardstick 1: sends plus saves per 100 reached, read at 24 hours. Yardstick 2: skip rate, same read. Money count
    stays as in `carried-over.md` "How to test".
  - Comparison, named: the current arm of the books test (middle skip 35.2%, 0.14 sends plus saves per 100 reached) and the three drawn best films by number (her-back, bed-days, his-chew), all from `results.md`. Three different new ideas change many things at once; say it is a lead, not a finding. The three drawn best films are the same medium, so they are the fair comparison.
  - **Superseded 2026-12-13 by the owner's confirmed two lines (pushed: skip 31% or lower; passed on: at least 2 sends plus saves and 0.5 per 100 reached; the job wins at 2 of 3 passed on), written in `better-films.md`. The bullet below is the first proposal, kept for the record.** Proposed win line, for the owner to change before any data, written as counts, not a ratio (a ratio flips on one view at 100 reached): a film wins when, at its 24 hour read with reach of 100 or more, it has at least 2 sends plus saves (and at least 10 if reach is 1,000 or more); skip rate is read and written down; propose it to the owner as a second line (35% or under, which the three drawn best films reached) and let him decide in CP1; the job wins if at least 2 of the 3 films win. "Told us nothing": reach under 100 on a film (will-she-use-teach reached 23), or fewer than 2 films readable.
  - The gate before any film is shown (pass all, else fix or say so first): the four answers; "the one person who gets
    it sent" named; one event and one reaction; one character and one world; the dog is the shared dog of `dog.py` (a small old
    dog, up to 25 lb, in no pain: no jump, no fall, no limp); every frame of the sheet read and fresh readers told nothing; no made "real moment"; no medical
    claim; the steps shown exactly as built (4 steps, as the `3-shots.md` of her-back checks them); words inside `studio.SAFE`; the ending as in the earlier drawn films.
  - What stays open and untested, as guesses with their judging number. Point to files for every number; copy none.
  - Pitfalls: do not hard-wire a specific promise or shape as a rule (`wide-before-narrow`). Do not restate
    `carried-over.md` lines; point at them.
  - Proof: the AC1 command in section 6 exits 0.
  - Parallel with T1.2 (no shared file).
- **T1.2 (sub-agent), owns `docs/owner-decisions.md` (append one entry only).** Entry titled
  "2026-12-13: better films for Up Again (owner)": quote the owner's request and his three answers verbatim as in
  section 1 (the lead supplies his exact chat words before this task runs); state what is lifted (the 2026-12-09 "no new films" hold, for this job, to three films) and what is not
  (paid search; the older held items). Copy the form of the 2026-12-09 entry at line 6923. Proof: the AC2 command in
  section 6 exits 0. Parallel with T1.1.
- **Lead step, after both:** show the owner the definition in plain words (`docs/writing.md`), ask in one message
  (a) yes or changes to the win line, saying plainly that no AI film has yet met the 35% skip the drawn films reach, (b) whether the older held items stay held. Wait. Then commit by explicit path.

**Checkpoint 2: three ideas (waits for CP1's yes)**
- **T2.0 (lead alone, first).** Run `python research.py for upagain-films` and `python research.py for upagain-audience` (the plain `films` and `audience` areas are the mask brand's); read the
  newest findings. `pieces.py` stage 1 fails unless its Research section names a `research/findings/` file. Write `experts/brands/up-again/briefs/2026-12-13-better-films.md` from `_templates/brief.md`:
  the three open candidates, each a different angle (wide before narrow), the shapes open in `evidence.md`, one line
  per idea on why it should be sent. Run `python pieces.py new up-again <piece>` three times, using real piece names,
  before the sub-agents start (it copies five blank stage files; `4-cut.md` is written by the cut tool).
- **T2.1, T2.2, T2.3 (three sub-agents, in parallel).** Each owns one folder `experts/brands/up-again/pieces/<piece>/`
  and writes only `1-idea.md` and `2-chain.md`, leaving the `Go` section of `1-idea.md` blank for the lead, and putting the test line (guess, one change, number, win line) under `Tests`. Each brief names its candidate, the reference or "New idea", and the
  gate of `better-films.md`. Pitfalls: a reference needs large measured numbers (100K+ likes) and the poster's
  followers beside it (`03_virality/METHOD.md` lines 50 to 63); never a copy of content, footage or music; no
  invented numbers; no first person over AI people; the idea must be drawable with the shared rig (the dog, her, the room, the motion; no new
  character) as one event and one reaction. Read the piece files of her-back, bed-days and his-chew first. A prop or pose the rig lacks costs new drawing code: say so in the chain. Proof: after the owner's yes (below), `python pieces.py check up-again <piece>` shows stages 1 and 2 done.
- **Lead step:** the lead reads each chain aloud against the five things a film must earn (METHOD.md lines 33 to 42),
  answers the four answers itself before the owner sees them (`film-four-answers`), then shows the owner the three
  ideas only, in plain words. Wait for a yes per
  idea. Drop any idea with no yes. For each yes, write his quoted, dated words into that `1-idea.md` `Go` section, then run the stage 1 and 2 proof. Commit by explicit path.

**Checkpoint 3: films made (waits for CP2's yes; one task per yes'd idea)**
- **T3.n (one sub-agent per yes'd idea, all in parallel), owns `experts/brands/up-again/pieces/<piece>/3-shots.md`,
  `4-cut.md` (written by the tool), `5-check.md`, `brand/reels/up-again/reel_<piece>.py`,
  `brand/reels/up-again/<piece>.mp4`, `brand/reels/up-again/<piece>-sheet.jpg` (the cloud runner needs both committed;
  `footage/` is not in git) and `footage/upagain/<piece>/` (stills and sheets).** Worked example to copy: `brand/reels/up-again/reel_her_back.py` (267 lines, the shortest drawn film)
  with `experts/brands/up-again/pieces/her-back/3-shots.md` and `5-check.md`; its header says how to run it (`python reel_<piece>.py` makes the film, the sheet and the check; `--at <seconds>` makes stills). Read the docstrings of `dog.py`, `ink.py`, `person.py`, `anim.py` first.
  Steps: write `3-shots.md` (every drawn element, what it was checked against, what was seen); write `reel_<piece>.py` from the copy; run it; read every frame on the sheets; give the sheets to fresh sub-agent readers told nothing (the frame at 0.5 s alone, then a frame every half second, as in her-back's `5-check.md`) and write their answers and every fault into `5-check.md` under "Seen" and "Faults to show the owner", never as "plausible"; the sound is made in the script, and the build cannot hear it, so `5-check.md` says so under "Guessed". The caption goes into `6-yes.md` by the lead (her-back's `6-yes.md` shows the form).
  Pitfalls: no AI footage and no photo except the ending card of the earlier films; no jump, fall or limp; the steps drawn as built; words inside `studio.SAFE`; an end card that holds too long goes dead (her-back's cold reads); hands and arms drawn must attach (her-back's cold reads). Proof: `python pieces.py check up-again <piece>` shows stages 1 to 5 done and the tool wrote `4-cut.md`.
  **No waits:** nothing here uses Gemini or the owner's Chrome, so the three tasks run fully in parallel.
- **Lead step, per film:** check the files yourself (never the report), play the rough render at phone size, apply the
  gate, then show the owner the finished cut with the four answers and every fault found. Show the caption as well. Wait for a yes. Quote it,
  dated, into that piece's `6-yes.md`. A "no" with reasons goes into `evidence.md` "Shapes lost" with his words.
  Commit by explicit path (include the mp4 and sheet), then `git push origin master`.

**Checkpoint 4: posted and read (waits for CP3's yes per film)**
- **T4.1 (lead only; live write).** Schedule each yes'd film with `python reel_schedule.py add up-again <film> <file> <caption> <at-UTC> "<owner's words>"` (it writes `product data/reel_schedule.json`), at the next slot; add `--not-ai` (drawn, no AI footage, so no AI label; `reel_schedule.py` line 7); "post means schedule", live only on "right now". Read first `python charter.py` (the Up Again goal 0 line and the SOCIAL_POST dial) and `docs/owner-decisions.md` 2026-12-09; the yes on the exact cut is the owner's. `brand_post.py check --brand=up-again` is only the live key check. Never post a piece whose six stages are not
  done.
- **T4.2 (lead only; calendar).** For each posted film add a calendar item by hand to `product data/autonomy/calendar.json` (`due.py` has only claim, free, done) due 24 hours after its post time with a
  `check` (a command that exits 0 once a dated read line holding a "per 100" figure for that film is in `results.md`). Copy the form of `up-again-books-c-posted` or `up-again-who-test`; they have a `check`. Claim and close with
  `python due.py claim <id> --by better-films` and `python due.py done <id>`.
- **T4.3 (sub-agent, at the read, owns `experts/brands/up-again/results.md`, append only).** The lead runs `python brand_post.py status --brand=up-again` first (it rewrites `product data/brand_posts.json`) and passes the output; the sub-agent writes for each film: reach, skip rate, average watch, shares, saves,
  sends plus saves per 100 reached, link taps and profile visits per 1,000 views (Meta per day for those two, and `python gift_counts.py --up-again` for page visits; `status` does not print them). Compare with the win line written
  in CP1, in plain words: won, lost, told us nothing, with the count. No new rule from three films.

## 4. Checkpoints

| # | Delivers | Check that proves it | Waits on |
|---|---|---|---|
| 1 | `better-films.md` and the hold entry | T1 proofs; the owner's yes on the win line | nothing |
| 2 | three ideas, owner's yes per idea | `python pieces.py` shows stages 1 and 2 done for each; the owner's yes in chat | CP1 |
| 3 | one finished cut per yes'd idea, each with the owner's yes | tool wrote `4-cut.md`; `5-check.md` names its frame sheet; `6-yes.md` quotes the owner | CP2 |
| 4 | films scheduled, calendar reads, results written | `python due.py` shows the read items; after the read, the results entry exists | CP3 |

Each checkpoint: run its check, commit only its own files to master, write the result and evidence into Progress,
then start the next. A checkpoint that waits for the owner stops the session with a one line ask.

## 5. How it runs

Read this whole plan before starting. Start with `git fetch origin` and `git status -sb` (local master has fallen behind origin before), then `python inbox.py` and `python due.py`. First add by hand to `product data/autonomy/calendar.json` one item per checkpoint (CP1 to CP4), each naming this file and carrying a `check` where a computer can verify it (copy `up-again-who-test`), and claim the current one with `python due.py claim <id> --by better-films`. The working tree is dirty with other jobs' files and some records (`brand_posts.json`, `calendar.json`) change when a tool runs: commit by explicit path, never `git add -A`, and commit this plan file itself with CP1. `inbox.py`, `due.py` and `brand_post.py status` rewrite record files, so only the lead runs them. Run as the lead: you write no code and no film. At the start of each checkpoint, give every task that can run in
parallel to its own sub-agent, all at once. Each sub-agent's brief names its task, its files and only those, the bar to
meet (the gate in `better-films.md` and the pitfalls above), and the format to report back in (files written, commands
run with their output, faults found, nothing else), and tells it not to run git and not to post. You alone run the
checkpoint's check, commit, and write the result into Progress. If something comes up that is not in this plan, write
it into this plan before anyone builds it. After each checkpoint, if your context window is half full, write which
checkpoint is next in Progress and stop; a fresh session continues from this plan. At the 200k warning, update
Progress and ask the owner to type `/compact`. Never learn the same thing twice: use what `carried-over.md` already
verified. Never choose for the owner: show the idea, the cut and the faults; he says yes or no.

## 6. Proof

The dash check used below builds the two characters from numbers, so this file itself holds none.

| AC | Test that proves it | One line change that should make it fail |
|---|---|---|
| AC1 | `python -I -c "t=open('experts/brands/up-again/better-films.md',encoding='utf-8').read();[t.index(h) for h in ('Yardstick','Win line','Told us nothing','Gate','Read date')];assert chr(8212) not in t and chr(8211) not in t"` exits 0 | rename the heading "Win line" to "Line" in the file: the command must fail; then rename it back |
| AC2 | `python -I -c "t=open('docs/owner-decisions.md',encoding='utf-8').read();assert '2026-12-13: better films for Up Again' in t"` exits 0 | change the date in the entry's heading: the command must fail; then change it back |
| AC3 | after the owner's yes is written into each `1-idea.md` `Go`, `python pieces.py check up-again <piece>` shows stages 1 and 2 done | blank the "Payoff" line of one `2-chain.md`: `pieces.py` must stop showing it done; then restore the line |
| AC4 | `python pieces.py check up-again <piece>` prints "all six stages done" for each piece; each `5-check.md` names a frame sheet under "Seen" | remove the quoted yes from one `6-yes.md`: `pieces.py check` must stop saying all six are done; then restore it |
| AC5 | `python due.py` lists each film's read item with a `check`; after the read, `results.md` holds a dated line for the film with a "per 100" figure and the item's `check` exits 0 | remove that line after the read: the item's `check` must fail; then restore it |
| AC6 | `git log --stat` shows each checkpoint committed with only its own files; the dash check of AC1 over every file the plan wrote exits 0 | add one em dash to a plan file: the dash check must fail; then remove it by the exact reverse edit |

If a test cannot fail on its one line change (for example the tool does not check that line), the lead says so in
Progress and replaces the test with one that can, before trusting it.

Commands that check the whole job: `python pieces.py check up-again <piece>` for each piece, `python brand_post.py check --brand=up-again` (live key only),
`python due.py`, `python inbox.py`, and the dash check over this plan, `better-films.md`, the new brief and the new
piece files. Manual steps: the owner's yes in chat at CP1, CP2, CP3 (per cut) and CP4 (the schedule). Undo each test
change with the exact reverse edit, never by resetting files. Before each commit check the actual files, never the
sub-agent's report. Anything that does not match goes back to its sub-agent or is fixed. Run the checks; if one fails,
fix it and run it again; commit only when all pass. Before calling the job done, use the real entry point the way the
owner does: `python inbox.py --owner` must read cleanly, and a scheduled film must show in
`python brand_post.py status --brand=up-again`.

## 7. Review findings

A fresh sub-agent read this plan and checked its claims against the repo on 2026-12-13. Findings, each applied above as edited:
- Stale claim "0 sends on all 25" and unsourced "AI clips skipped 36% to 63%": corrected (section 1; the 36% was stubborn-dog, not AI-labelled).
- Win line named no comparison and used a ratio that flips on one view: now a named comparison and counts (T1.1). No AI film has met a 35% skip, so skip is read, not a win condition.
- No calendar items for this job; the template item had no `check`: items added by hand first, templates named (section 5, T4.2).
- `research.py for films` and `for audience` read the mask brand: use `upagain-films` and `upagain-audience` (T2.0).
- `pieces.py` stage 1 needs the owner's quoted `Go` and a Research file: sub-agents leave `Go`; the lead writes it after the yes; AC3 proof moved after it. The test line goes under `Tests`.
- `brand_post.py check` does not list pieces: AC4 and CP3 use `python pieces.py check up-again <piece>`.
- Posting command and files missing: `reel_schedule.py add` form, the mp4, sheet and caption, push after commit (T3, T4.1).
- Tool and star claim unverified: the cut tool is `brand/reels/studio.py`; star removal is a step with output written to `5-check.md` (T3).
- One Chrome and one Gemini allowance cannot serve three agents: the Gemini step runs one at a time (T3 waits).
- Record files rewritten by tools, dirty tree, local master behind: the lead runs the tools, commits by explicit path, fetches first (section 5).
- The owner's three answers were paraphrased: now stated as the menu options he picked (section 1).
- Worked example and tool notes for a first-time builder: `climb-again` piece and footage added to Read first; `reel-machine.md` is mask-specific and says so.
- `status` does not print link taps or profile visits: sources named (T4.3). AC5 check strengthened.
- Open and not fixed: `docs/rules/every-write.md` is the store's rule; brand posting is gated by `python charter.py`, `docs/owner-decisions.md` 2026-12-09 and `post-means-schedule` (T4.1 now points there).

## 8. Progress

(The session that runs this plan writes here: next step, checks, findings, changes of plan, dead ends.)

- 2026-12-13, later: owner replied "Yes, and I do prefer the animation style" to the summary. Medium changed from Gemini AI clips to drawn animated films (his words quoted in section 1). Edited: section 1 (his change, AC4, the plain note), T1.1 (gate, comparison, skip as an offered second line), T2 (pitfall), T3 (rewritten for the drawn rig, no Gemini wait), T4.1 (`--not-ai`), the CP3 row, and a note in section 2. The review's Gemini findings (one Chrome, daily allowance, star removal) no longer apply. Nothing else started.
- 2026-12-13, NOT paused (an earlier line here said the owner paused it; he did not, and said so): after three ideas were shown he chose one film made twice (who it speaks to); that already exists as the who-test drafts of 2026-12-10 (another job's uncommitted files); he watched the two toy cuts, said "I don't know", then "No" to would he send either. That is a verdict on those two cuts only. Nothing posted or scheduled. CP2 waits for the owner's word on what to make next. Ideas written, nothing drawn: first-night-up, takes-her-pillow, wont-use-steps.
- 2026-12-13, CP2 in progress: T2.0 done (research read, brief `experts/brands/up-again/briefs/2026-12-13-better-films.md`, pieces first-night-up, takes-her-pillow, wont-use-steps created); T2.1 to T2.3 done by three sub-agents, files checked by the lead (dash check False on all, pieces.py check leaves only the empty Go in stage 1, evidence numbers match evidence.md). Waiting for the owner's yes per idea. Next after the yes: write his quoted, dated words into each yes'd `1-idea.md` Go, run `python pieces.py check up-again <piece>`, commit by explicit path, `python due.py done better-films-cp2`, claim cp3. Open choices put to him: the optional last line 'What did yours do first?' in wont-use-steps; 'Years on the floor' versus 'Years beside her bed.' in first-night-up.
- 2026-12-13, CP1 closed: the owner answered "Run beside it" (films run next to the Google Shopping test), "I accept the two lines" and "keep the held items held". `better-films.md` now reads CONFIRMED and holds the two lines; the owner-decisions entry holds all his answers. The proof commands of AC1 and AC2 exit 0. Next: CP2, T2.0 (lead alone): `python research.py for upagain-films` and `for upagain-audience`, then the brief and `pieces.py new` x3. The old line below that says 'Until he answers, do not start CP2' is answered.
- 2026-12-13, later: the owner asked for the one problem that makes the others smaller; Claude named "the first stranger pays for Up Again" and he said "Yes" (written into the owner-decisions entry). This job is now one lever for that problem, not the goal. Open and asked of him: pause the three films until the Google Shopping read of 2026-12-17, or run them beside it. Until he answers, do not start CP2. His answers on the win line, skip as a second line and the older held items are still open.
- 2026-12-13, CP1 work done, waiting for the owner's yes on the win line. Done: local master merged with origin (a rebase failed on an OneDrive unlink error; the tree was restored from the autostash, now stash@{0}, safe to drop once the other jobs' files are confirmed unchanged); calendar items better-films-cp1 to cp4 added, cp1 claimed; `better-films.md` written by T1.1 and checked by the lead against `brand_posts.json` (numbers match; one first person phrase fixed); owner-decisions entry written by T1.2 and checked (AC1 and AC2 commands exit 0, and each fails on its one line change). Corrections to this plan from T1.1's check: bed-days skip reads 30.5% on 2026-12-13 (30.2% was an earlier read); only five of the seven AI films reached 30 or more (two reached 3 or fewer). Not committed yet: commit by explicit path after the yes: this plan, `better-films.md`, `docs/owner-decisions.md`, `product data/autonomy/calendar.json`. Next: the owner's answer on (a) the win line, (b) skip as a second line, (c) the older held items; then write his answer into the owner-decisions entry, commit, `python due.py done better-films-cp1`, start CP2 (T2.0).
- 2026-12-13: plan written and reviewed (section 7). Nothing started. Next step: CP1 pre-steps in section 5, then T1.1 and T1.2 in parallel, then the owner's ask.
