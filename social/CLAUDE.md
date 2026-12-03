# social: running a brand's account as a loop

The top layer of social media work. One job: keep each brand account turning one loop. This file holds the
method and points to each step's home; it holds no brand facts and no numbers.

## The first law: wide before narrow
Every specific (an audience, a promise, a shape, a length, a joke) is a guess until posted numbers back it. A new
account starts wide: several different guesses tested side by side, none made a rule. It narrows only when the
numbers show one leading, and only with the owner's yes. Early rules stay abstract (how to judge, not what to make);
a rule that names a specific is written only after that specific has won.

## The loop
| Step | Question | Lives in |
|---|---|---|
| 1. Who | Who might the account be for, and how do they share? | `experts/brands/<b>/audience.md` (method `experts/01_audience/`) |
| 2. Promise | Why would they follow? While wide: several candidate lines; when narrowed: one. | `experts/brands/<b>/promise.md` |
| 3a. Decide | Which piece next, which candidate does it test, why should it travel, what does the viewer ask at each beat? | stages 1 and 2 of the piece (`experts/CONTEXT.md`), a brief in `experts/brands/<b>/briefs/` for a batch |
| 3b. Make | Build the film or still and pass its checks | stages 3 to 6 of the piece (`experts/CONTEXT.md`); `docs/reel-machine.md`, `brand/reels/machine.py`, `brand/reels/stills.py` |
| 3c. Post | Put it out on the agreed pace | `brand_post.py` (Instagram, and the same films as Facebook Reels on the Page since 2026-11-22); TikTok through the browser |
| 4. Signal | Did it travel? | `python brand_post.py status` |
| 5. Learn | Which candidate is leading, and what changes next? | `experts/brands/<b>/results.md` |
| 6. Research | What do we not know that would make the next pieces better? Ask it; the research machine answers it and lands it in steps 1 to 3 | `research/CLAUDE.md`; `python research.py ask films,audience "..."`; read with `python research.py for films` |

## Rules of the loop
- The rules every test follows, in any area, live in `../docs/testing.md` (owner, 2026-12-03); the bullets below are
  only how they apply to a brand account.
- Posts are bets. Many small, different ones beat one polished one. While wide, spread posts across the candidates
  rather than filling one.
- Signal is read in this order: first how many stay past the first seconds (the skip rate: lower is better), then
  shares and saves for each 100 reached (it was sent or kept), then comments from real viewers (not the owner's own
  accounts), then views. Likes are not read as a signal. Views alone say the platform tried it, not that people wanted
  it. Why this order: `experts/brands/old-man-winter/results.md`, 2026-11-26 (owner "Yes" the same day).
- Learn runs on a date, not on memory: the recurring calendar entry `account-learn`
  (`product data/autonomy/calendar.json`, shown by `due.py`). Each run writes a dated entry in `results.md`: what was
  posted since the last entry, the numbers by candidate, and what the next briefs change. A handful of views is a
  lead, never a finding; say the count.
- Every brief names the candidate it tests and the `results.md` entry it builds on.
- Narrowing (dropping a candidate, or making one the promise) needs the owner's yes and a lead that is more than a
  handful. Widening again (a new candidate) needs only a brief.

## Where the limits are
The owner's stop lines and pace live in the owner's decisions and the charter, never copied here.
