# Continue work: where the 2026-11-09 session stopped

If the owner says "continue work", this file is the brief. First `git pull origin master`, then
`python inbox.py` as `AGENTS.md` says (exit 1 means could not check: then `python due.py`). The live to-do list is
the calendar, not this file: `python due.py` shows what is overdue and what comes due this week (16 overdue when
this was written). This file only says where the last session stopped and what waits on the owner. Re-read any
live number before quoting it. Replaced on 2026-11-09 after a fresh-session memory test found the 2026-11-06
version stale (its anti-fog, 6-posts-a-day and necklace-ad items had all closed).

**Without the store's keys** (eBay, Meta, Cloudflare; `inbox.py` exits 1): use `python due.py`, ask the owner the
open choices below, and do only repo work. Say plainly that posting, eBay changes and Meta numbers wait for a
machine that has the keys.

## Added 2026-11-10: the structure audit
- The owner asked for the store's structure and workflows to be checked against the profit goal with Hormozi's
  ideas. The result is `docs/structure-audit-2026-11-10.md`: seven cards wait on the owner (calendar
  `structure-audit-cards`, 2026-11-14, for the 2026-11-15 page). Nothing live changed.
- Fixed that day: `goals.py` now counts eBay's pay-per-click ad fee in profit (November read plus $3.66, it is
  minus $2.67 and will fall as eBay bills the rest).
- The seventh export of saves is filed (rows 131 to 139), and the ORO Newstead film the owner called "an awesome
  ad" is studied in `docs/oro-newstead-ad-2026-11-10.md`. Its one idea for us, a free Reel built around the black
  card, is not built and needs a yes.
- Frames of a reel can be read in the built-in browser without a download: pause the video, seek it by script and
  draw six frames to a sheet, then take a picture of the sheet (the ORO study did 140 frames this way).

- The same day the owner approved two of its cards. Card 1: goal 5 is judged on kept profit (eBay profit minus
  Meta ads and the rows in `product data/outside_spend.json`; add a row the day a session spends money on a tool).
  Card 2 ("Yes, stop all four"): Etsy work, Pinterest pins, cold emails and Amazon are stopped; 1 post a day, the
  eBay post at 15:00 UTC. Card 3 ("Yes, as shown"): for 2026-11-11 to 2026-12-08 the daily search runs once, a
  sibling of a listing that sold is looked for first, and fixes go first to listings whose rival ships from China
  (`docs/feedback-batch.md`, "CARD 3"; calendar `card3-fix-order`). Four cards remain for the 2026-11-15 page.
- Found and not fixed: `python meta_post.py --selftest` fails since the white necklace listing ended on 2026-11-07
  ("daughter-love-knot-necklace-card is not live"), because the gift page's list still names it. The live gift page
  may still link to that ended listing; a page change is shown to the owner first.

## Where the 2026-11-09 session stopped
- **The drop-off Reel** (AI real people, the card read on the real photo; `reels/ads/dropoff/`,
  `docs/black-card-two-scripts-2026-11-09.md`) posts as post 198 on 2026-11-10 at 15:00 UTC with Meta's AI info
  label, under a one-time exception to the 7-day rule (`docs/owner-decisions.md`). Calendar `dropoff-reel-72h`
  (2026-11-13) reads it; if it is received well, it is built as a new PAUSED ad on 2026-11-14 after the running
  test ends (owner "Wait for Nov 13").
- **The two running black card ads** (campaign 120252146124420383) end 2026-11-14 09:35 UTC. Calendar
  `black-card-budget-move` (2026-11-10) applies the owner's approved budget move only if its condition holds.
- **Six more ads sit PAUSED** in campaign 120252181065820383 (3 videos, 3 stills, the approved opening lines;
  `docs/next-ad-research-2026-11-09.md`). They still carry the first voice (Liam). Versions with ElevenLabs Roger
  and the Wedding 01 music were rendered but not uploaded; the owner then judged that ad lifeless and moved to the
  drop-off. Do not upload or switch these on without the owner.
- **The cartoon version** ("The card he couldn't write", felt style) is scripted, not made; the owner chose real
  people first.
- **Research behind all of it:** `docs/ai-ad-craft-research-2026-11-09.md` (how good AI ads avoid "slop"),
  `docs/human-animator-research-2026-11-09.md`, `docs/ai-ads-findings-2026-11-09.md`.
- **Tools added that day:** `hear.py` (words and sound of a video, local; its "robotic" label also fires on real
  voices), the live look-alike check in `scout.py confirm`, still-picture ads in `meta_ad.py build`, and the
  drop-off build scripts. Higgsfield spent about $10.77 on the drop-off after the owner's top-up.

## Waiting on the owner
- The 2026-11-15 review (calendar `nov15-decision-page`): nothing New until then except what the owner approves
  by name (the 2026-11-09 ads and Reel were approved that way).
- Owner only: remove Pinterest pin 1124774075719155231 by hand; if Etsy's auto-renew is on, switch it off (the 18
  listings expire about 2027-02-23 and a renewal costs $0.20 each). The cold-email routine and the third Pinterest
  demo video are no longer asked for (stopped 2026-11-10), and the two charter questions about goals 6 and 9 are
  moot for the same reason.

## Standing limits
- The oval watch eBay ad is read on 2026-11-11 (calendar `watch-ad-readout`); do not change it before.
- vidIQ is off by the owner's word. Instagram audio downloads need the owner's yes each time, never with cookies.
- Study ads properly (frames at 4 then 2 a second, and the sound) and claim only what was checked; my own ad
  checklist did not predict watching on our 20 Reels (`docs/next-ad-research-2026-11-09.md`).
- Short answers: lead with the answer, keep every number and caveat. No em or en dashes anywhere.
