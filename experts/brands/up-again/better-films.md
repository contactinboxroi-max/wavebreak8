# Up Again: what a "better film" means (written 2026-12-13, before any new film is made)

**Status of the win line below: CONFIRMED by the owner, 2026-12-13** ("I accept the two lines"). It is fixed before any data; a change is written here and dated before the first film posts. Owner's request, 2026-12-13: "I want you to help me define what 'better films' mean and then I
want you to make them." The plan this file serves: `docs/better-films-plan-2026-12-13.md` (sections 1 and 3, task T1.1).

**Said plainly first.** Nothing predicts views (`../../03_virality/METHOD.md`, "What this cannot do"). The checks below
stop weak ideas and clumsy films early; they cannot make a film go viral. Three films is a lead, never a finding
(`../../../docs/testing.md`, step 7). The one measured predictor we have, "would a viewer send this to one particular
person?", picked the more viewed film 65% of the time on 80 fresh pairs and only 43% on our own 23 pairs (same file,
same place). So it is a prompt for thinking, not a promise.

How this file relates to the rest: what is verified, what is the owner's values, and what is only a guess already live in
`carried-over.md` (sections 1, 2 and 3). This file does not repeat them. It adds only what is new for this job: the
yardstick, the comparison, the win line, the gate, and the read date.

## Yardstick

1. **Sends plus saves per 100 people reached, read at 24 hours.** "Sent or saved" is the owner's pick from the menu of
   2026-12-13 (plan, section 1). A send is a share; a save is a save. Both come from `python brand_post.py status
   --brand=up-again` (the fields `shares` and `saved`, with `reach`).
2. **Skip rate, same read.** Instagram's `reels_skip_rate` from the same command. It is the number to read first on
   whether a film is pushed (`carried-over.md`, section 1, first bullet, with its limits: 39 films, another product, a
   lean and not a law).
3. **The money count stays as written** in `carried-over.md`, "How to test", bullet "The money count": link taps and
   profile visits per 1,000 views, because views are not sales. It is written down for every film and does not decide
   the win line.

## The comparison, named

Three new films that differ in several ways at once cannot tell us which change mattered. So the comparison below is a
yardstick for the three together, not a ranking of ideas. The drawn films are the fair comparison, because the new films
are drawn in the same code ink style, with no AI footage (owner, 2026-12-13: "Yes, and I do prefer the animation
style"). Each number sits beside its file. None is copied from memory.

| What | Reach | Sends plus saves | Per 100 reached | Skip rate | Where it comes from |
|---|---|---|---|---|---|
| Current arm of the books test (4 films) | 1,420 | 2 | 0.14 | 35.2% (middle of the arm) | `results.md`, the 2026-12-09 read, lines 67 and 70 (same 35.2% again on line 88) |
| her-back | 1,074 | 2 saves | 0.19 | 25.7% | `product data/brand_posts.json`, key `up-again`, film `her-back`, read 2026-12-13 09:57 UTC; per 100 is saves divided by reach |
| bed-days | 1,041 | 2 shares and 2 saves, so 4 | 0.38 | 30.5% | same file, film `bed-days` |
| his-chew | 1,255 | 0 | 0 | 28.7% | same file, film `his-chew` |

Three things to know about those rows.
- The three film rows were read on 2026-12-13, days after posting, not at 24 hours. At the earlier reads in `results.md`
  their skip rates were slightly different (bed-days 30.2% on line 68 and 30.4% on line 88; his-chew 28.4% on line 68 and
  28.6% on line 88). Skip rate drifts a little as more people see a film. A new film is judged at its own 24 hour read
  only, so a drawn film read later is not counted as a win.
- For scale: no Up Again film has reached 10 sends plus saves. The best is bed-days at 4 (`brand_posts.json`), all in one
  film (`results.md` line 91 says the same, with a different word: "all 4 ... come from one film").
- Every other Up Again film on record reached under 200 people and had 0 sends and 0 saves (`brand_posts.json`, the
  other 22 films).

## Win line (confirmed by the owner, 2026-12-13: "I accept the two lines")

Two separate lines for each film, both read at its own 24 hour read, and only when its reach is 100 or more (below that
the film told us nothing, next section). Counts, not a ratio alone, because a ratio flips on one view when reach is small.

1. **Pushed:** skip rate of 31% or lower. Why 31%: of the 21 Up Again films that reached 100 or more people, the three
   at 30.5% or lower reached over 1,000; every one of the other 18, at 31.5% or higher, stayed between 101 and 142
   reached (`product data/brand_posts.json`, read 2026-12-13). That is 3 films against 18: a lead, not a rule. It says
   skip rate is what lets a film reach strangers at all.
2. **Passed on:** at least 2 sends plus saves **and** at least 0.5 per 100 people reached. That is 2 at 400 reached, 5 at
   1,000 and 10 at 2,000. For scale: the current arm is 0.14 per 100 and bed-days, the best so far, 0.38 (table above).

**The job wins** if at least 2 of the 3 films are passed on. Pushed is reported on its own, as how many of the three,
because a film that is pushed and not passed on is a different result from one that is neither.

Link taps and profile visits per 1,000 views are written down for every film and do not decide a win: at about 2 link
taps a week the numbers are too small to judge. If a stranger ever pays from a film's link, the owner is told that day,
whatever these lines say.

## Told us nothing

Written now, before any data (`../../../docs/testing.md`, step 4). The job **told us nothing** when either holds:
- **Reach under 100 on a film.** That film is not read, as will-she-use-teach (reach 23, `results.md` lines 42 to 43) was
  not read.
- **Fewer than 2 of the 3 films are readable** (reach 100 or more at the 24 hour read).

A result that told us nothing is said as that, never softened into a small win, and never used to make a rule.

## Gate

Every film passes all of these before the owner is shown it. A film that fails one is fixed, or the failure is said first
so the owner is never the first to find it. These are checks, not a shape: the gate does not say what the joke, the
promise or the picture must be, and the three films should differ on those on purpose (wide before narrow).

1. **The four answers**, one honest line each: the joke, the hook (the first frame, silent), the one payoff on the
   product, and the proven viral hook moved into dog owners' world (`../../03_virality/METHOD.md`, lines 5 to 18).
2. **Who sends it to whom**, named: the one person who gets it sent, and who sends it.
3. **One event and one reaction.** One character and one world.
4. **The shared dog** of `brand/reels/up-again/dog.py`: a small old dog, up to 25 lb, in no pain; no jump, no fall, no
   limp. The people, the room and the motion come from `person.py`, `ink.py` and `anim.py`. No new character.
5. **Every frame of the contact sheet read**, and the sheets given to fresh readers who are told nothing, with their
   words and every fault written into the piece's `5-check.md`, never as "plausible". A phone size render is checked.
6. **No made "real moment" passed off as real, and no medical claim** (`carried-over.md`, section 2).
7. **The steps shown exactly as built:** 4 steps, as the `3-shots.md` of her-back checks them against
   `product.md`.
8. **Words inside `studio.SAFE`**, checked by the cut tool, which wrote `4-cut.md`.
9. **The ending as in the earlier drawn films**, for example the card in her-back's `3-shots.md` row for the ending. It
   does not hold so long that the film goes dead (her-back's cold reads).
10. **No AI footage.** No photo except the ending card of the earlier films. The film is not labelled AI because it is
    not AI-made (the cloud runner's `--not-ai`, plan T4.1).
11. **The owner's yes on that exact cut,** quoted in the piece's `6-yes.md`. Posting is scheduled, never "right now".

## What stays open and untested

Each is a guess with the number that would judge it. None is a rule. The full list and its sources are in `carried-over.md`,
section 3; only the lines this job touches are named here.

| Guess | Judged on | Where it is already tracked |
|---|---|---|
| A drawn film built around one person who would send it, with one event and one reaction, earns more sends plus saves than the drawn films so far | sends plus saves per 100 reached at 24 hours, against the table above | new here, tested by this job |
| A drawn film can reach 31% skip or lower, and then 0.5 sends plus saves per 100 | skip rate and sends plus saves per 100 at 24 hours | the three drawn best films reached skip 30.5% or lower; only bed-days came near 0.5 per 100 (the table above) |
| The opening picture and the opening words | skip rate | `carried-over.md`, section 3, first two rows (open) |
| Length | skip rate and average watch seconds | `carried-over.md`, section 3, length row; `evidence.md`, "Shapes lost", the 2026-12-02 and 2026-12-03 lines |
| A chain of questions where one grows | average watch seconds against length | `carried-over.md`, section 3 |
| The feeling (funny pride, tender worry, guilt) | skip rate at 24 hours | `carried-over.md`, section 3 (already read once, told us nothing) |
| Real proof on the last card | link taps per 1,000 views | `carried-over.md`, section 3 |
| The product as the joke, or a film about a person the viewer knows | sends per 100 reached | `carried-over.md`, section 3 |

Each new film writes its own test line in its `1-idea.md` under "Tests": the guess, the one change, the number, and the
win line (this file's, unless the owner changes it). Because the three films differ in many ways at once, a read of the
three together says whether the drawn films earn sends and saves. It does not say which idea or setting caused it.

What is not decided here: the three ideas (they come after the owner's yes to this file), the posting times, the
caption, and which older held items stay held (plan, section 1 and checkpoint 1).

## Read date

**24 hours after each film's own post time.** The post time is the scheduled time in `product data/reel_schedule.json`
once a film is scheduled; the read is due that time plus 24 hours. The lead adds one calendar item per film with a
`check` (a dated read line with a "per 100" figure for that film in `results.md`), claims it, and closes it with
`python due.py done <id>` (plan, T4.2).
- The read is `python brand_post.py status --brand=up-again`, plus Meta's per day link taps and profile visits
  (`results.md`, the 2026-12-09 entry shows the form) and `python gift_counts.py --up-again` for page visits.
- The result is written in `results.md` as one of: **won**, **lost**, or **told us nothing**, with the counts.
  A late read (past 24 hours) is marked late. It can show a lead but is not counted as a win, the same call made on
  the books arm (`results.md`, line 89 to 91).
- The owner is told the count, and that it is a lead from three films. No new rule is made from it. A film that wins is
  repeated before it moves to "Verified" in `carried-over.md`; one that loses goes to `evidence.md`, "Shapes lost".
