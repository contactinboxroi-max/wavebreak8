# social: running a brand's account as a loop

The top layer of social media work. One job: keep each brand account turning one loop. This file holds the
method and points to each step's home; it holds no brand facts and no numbers.

## The loop
| Step | Question | Lives in |
|---|---|---|
| 1. Who | Who is the account for, and how do they share? | `experts/brands/<b>/audience.md` (method `experts/01_audience/`) |
| 2. Promise | Why do they follow? One line every post is an instance of. | `experts/brands/<b>/promise.md` |
| 3a. Decide | Which film next, and why should it travel? | `experts/CLAUDE.md`, a brief in `experts/brands/<b>/briefs/` |
| 3b. Make | Build the film and pass its check | `docs/reel-machine.md`, `brand/reels/machine.py` |
| 3c. Post | Put it out on the agreed pace | `brand_post.py` (Instagram); TikTok through Metricool |
| 4. Signal | Did it travel? | `python brand_post.py status` |
| 5. Learn | What changes in the next films because of it? | `experts/brands/<b>/results.md` |

## Rules of the loop
- Posts are bets. Many small ones on the promise beat one polished one.
- Signal is read in this order: shares and saves for each 100 reached (it was sent or kept), then comments from real
  viewers (not the owner's own accounts), then views. Views alone say the platform tried it, not that people wanted it.
- Learn runs on a date, not on memory: the recurring calendar entry `account-learn`
  (`product data/autonomy/calendar.json`, shown by `due.py`). Each run writes a dated entry in `results.md`: what was
  posted since the last entry, the numbers, which instance of the promise, shape or length led, and what the next briefs change.
  A handful of views is a lead, never a finding; say the count.
- Every brief carries a "Learned" line naming the `results.md` entry it builds on. A brief that ignores the last entry
  says why.
- A promise changes only with the owner's yes, and only after the numbers give a reason.

## Where the limits are
The owner's stop lines and pace live in the owner's decisions and the charter, never copied here.
