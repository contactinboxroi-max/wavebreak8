# Every workflow traced end to end, and what was fixed (2026-11-10)

Asked for by the owner on 2026-11-10 after the structure audit (`docs/structure-audit-2026-11-10.md`): trace each
workflow by running and reading it, not by reading the store's notes about itself, and fix what is found. Each
section says what starts the workflow, what it reads and writes, what checks it, what failed and what was done.
Judged by Claude, not `route.py`. Repo work only: nothing on a live eBay listing or a Meta ad was changed. Three
cloud routines had their instructions corrected to match decisions the owner had already made (section 7).

## The plain answer
- **Sixteen faults were found by running things. Fourteen are fixed, in code with a test wherever code could
  hold the fix.** The worst three: a whole day
  of the daily routine's work (a live listing's end included) sat on a side copy of the repo for six days; the
  routine that ends a listing for a dead supplier took a session's word for "dead" on an action that cannot be
  undone; and the routines' own instructions still said 6 posts a day, an Etsy post each night and a second
  product search, all three against the owner's decisions of 2026-11-10.
- **The self-check now runs every tool's test** (39 tools, 18 seconds) and reads 0 failures, 0 warnings. Before,
  it ran 12 of them and carried 3 warnings every day, which is how a failing test stood for three days unseen.
- **The four tools that acted without a yes and had no test were tested later the same day** (owner "Yes, write
  them"): 58 cases. Writing them found one more fault, fixed: a single watcher offer went out on `--commit` alone,
  with no check of the dial, a freeze or the day's cap (section 8).

## 1. Finding products
| | |
|---|---|
| Starts it | The cloud routine "wavebreak8 daily operator", 08:49 UTC, step 9: `python scout.py daily --log`. Its rules: `docs/feedback-batch.md` |
| Reads | eBay's search (5,000 reads a day), AliExpress, the scan files `product data/demand_scan_*.json`, last year's Christmas sellers `product data/candidates/christmas_2025_gifts2.json` (to 2026-12-05), `product data/batch_log.md`, the charter's floor and cap |
| Writes | `batch_log.md`, `scout_seen.jsonl`, `scout_eye.jsonl`, the eye sheets, a card for each pass (`tickets.jsonl`), new scan files, and now `product data/ebay_reads.jsonl` |
| Checks it | `scout.py --selftest`, the $7.00 floor inside `tickets.propose`, the jobs watch (a change to `batch_log.md` within 30 hours), goal 3's "checked yesterday" line |

**Found.**
1. The routine's instructions said "if fewer than 5 cards stand, run the search again", against card 3 ("one run a
   day", owner 2026-11-10). The rule file said one thing, the instructions another.
2. Nothing recorded where eBay's 5,000 reads went. The biggest spender was already found and fixed on 2026-11-09
   (the list refill re-read about 4,000 listings a day, `demand_scan.pointless`). Three smaller ones were found
   today: a listing read by its number cost 2 reads where 1 does; an ended listing cost 2 (116 of the 214
   listings in the new Christmas file had ended, 232 reads on 2026-11-10); and the daily consistency check
   (`reconcile.py`) spends about 84 reads a day outside the search's reserve.
3. On 2026-11-04 the routine saved its day to the side branch `claude/funny-gauss-sw3bhx` and never to master:
   19 products checked, their seen list, 7 eye verdicts, and the cards for ending the cross bracelet. Master then
   recorded that end as made "outside this repo's tools (no tool record)". The record existed.

**Fixed.**
- `scout.item_row`: 1 read for a listing read by its number, 1 for an ended one. eBay's own error table was read
  first (11003 not found, 11004 not for sale, 11006 has options and needs the group read). Six tests.
- `scout.reads_ledger`: every run writes eBay's count before and after to `ebay_reads.jsonl`; `lifecycle.py
  --live`, `reconcile.py` and `products.py check all` write there too. `python scout.py reads` prints it by day.
- The routine's instructions now send the "second run" question to `docs/feedback-batch.md`, and end with a proof
  step: its commits must be on master, or the message starts "TODAY'S RECORDS ARE NOT ON MASTER".
- The stranded records are on master: the 19 log lines, 28 seen lines, 7 eye verdicts, the two cards, a path fix
  for the cloud browser, and the bracelet's record corrected. Not brought over: that day's 8 scan files (89,000
  lines; their 7 day use has passed) and its dashboard files.

**Not established.** Why only 18 and 31 products were checked against 40 on 2026-11-09 and 11-10 beyond the
above. The reads file answers it after a week: diary `ebay-reads-ledger-read`, 2026-11-17.

## 2. Building and publishing a listing
| | |
|---|---|
| Starts it | The owner's yes on a card, recorded by `python tickets.py approve`, then `python products.py build <key> --commit` |
| Reads | The product file, the card, eBay's stored listing, and what buyers see for delivery (1 eBay read) |
| Writes | The live listing; `listings.json` and `fulfillment.json` from the product file; the card log; the journal |
| Checks it | The card must match exactly (`tickets.check`); the floor; the honesty guard; a re-read of what eBay stored; the delivery promise; then daily `reconcile.py` and `verify.py` |

**Ran today.** `verify.py --full`: in sync, no drift. `products.py check all`: 84 live records, 53 match; 31
answered "delivery promise could not be read: not a pass" because eBay's reads for the day ran out during the
run. That run spent the day's last 60 reads (Claude's doing; they come back at 07:00 UTC, before the routine).

**Found.** `products.py` (1,014 lines, the tool that publishes), `title_set.py`, `price_set.py` and
`description_apply.py` have no test of their own. The gate each must pass (`tickets.py`) is tested. **Not fixed.**
They need a yes for every write, so they rank below the four in section 8.

## 3. Being shown and fixed
| | |
|---|---|
| Starts it | `python lifecycle.py --live` (the diary, weekly); a fix card when a listing reads FIX DUE; each test in `product data/brand_ab.json` on its read date |
| Reads | eBay's traffic report (showings and views), orders, each listing's price, title and first photo, its search rank, the tests file |
| Writes | `product data/lifecycle_status.json`; a `fixes` row in the product file; the reads file |
| Checks it | `lifecycle.py --selftest` (30 cases), and from today `analytics_report.py --selftest` (5) and `due.py --selftest` (11) |

**Found.** `lifecycle.py` printed 13 fixes as due while 11 of them sat inside test t5, which is judged on how
often eBay shows those very listings. A fix would have changed the number the test reads. Card 3 was written on
that list. Nothing in code knew a test holds its listings.

**Fixed.** A running test now carries its own hold (`holds` in `brand_ab.json`: until, kinds of change, plain
words). `due.test_hold` reads it; `tickets.py` refuses a title, description, price or ad card on a held listing
and says why; `lifecycle.py` prints HELD under each due fix and counts them; the daily message says "13 fixes
due, 11 of them held by a running test". Test t5 holds its 64 listings to 2026-11-30. **Limit, said plainly:**
a photo change is not refused in code, because t5's own step on 2026-11-16 is a photo change.

The reader of showings and views (`analytics_report.traffic`), which decides every fix kind and judges tests t3
and t5, had no test. It has one now.

## 4. Orders, suppliers, tracking, feedback
| | |
|---|---|
| Starts it | The daily operator, step 4: `new_orders.py`, `order_prep.py --place --commit`, `order_guard.py --auto`; the supplier check routine at 06:24 UTC (`suppliers.py --live`); `feedback_prep.py`; the order alert of the wb8 mod, every 5 minutes in an open session |
| Reads | eBay orders and messages, AliExpress orders, prices, stock and freight, `product data/deliveries.json` |
| Writes | An unpaid AliExpress order; tracking on eBay; `supplier_status.json`; `order_links.json`; `feedback_requests.json`; cards and the journal |
| Checks it | `order_guard.py` and `order_prep.py` selftests; a re-read after every tracking upload; the jobs watch on the supplier file; goal 1 and goal 2 in the daily message |

**Ran today.** No unshipped order. 4 delivered, 1 on the way (due by 2026-12-09). 85 supplier parts read ALIVE
today. 5 listings have fewer spare delivery days than the rule (the daily message already says so; not looked
into here). No buyer is waiting to be asked for feedback.

**Found.** `end_listing.py --dead-supplier --commit` runs under a dial that needs no yes and cannot be undone,
and it ended the listing on the flag alone: whatever session ran it decided "dead, no backup".

**Fixed.** `suppliers.dead_proof`: the end goes through only when the records show a part of that listing read
DEAD today or yesterday and no recorded backup reads ALIVE. Anything else is refused and goes to the owner. 13
tests. **This is stricter than before in one case:** a supplier whose product still reads alive but who has
stopped quoting US freight is no longer ended without a yes. The routine's instructions say so now.

## 5. Posts and ads
| | |
|---|---|
| Starts it | The carousel routine (10:41 and 13:41 UTC) fills `product data/meta_batch.json`; the posting routine runs `python meta_post.py due --commit`; `meta_ad.py` from the diary |
| Reads | The product files, the queue, the charter's limit, Meta's own numbers |
| Writes | Facebook and Instagram posts; `meta_posted.json`; slide pictures under `cloudflare/pages/public/c/`; Meta ads built paused |
| Checks it | `meta_post.py plan` (every gate, before anything is queued) and `--selftest` (43 cases); the jobs watch |

**Found.**
1. `meta_post.py --selftest` had failed since 2026-11-07: the gift page's item list in the code still named the
   ended white card necklace. Nothing ran that test.
2. **The live gift page is fine.** Read today: its five buttons go to 960165860072 (the live black card listing),
   960118070398, 960087098697, 960125990065 and 960011480439, all live. No link to the ended 960118141830. The
   page needs no change.
3. The carousel routine's instructions still said 6 posts a day, an Etsy post at 01:00 and a gift page post at
   17:00. The tool refused those posts, so nothing wrong went out, but the routine built and threw away work.
4. The jobs watch read "carousels 32 hours overdue" on a day the routine ran twice: it watched a folder the
   routine often has no reason to touch.
5. The posting routine ran 6 times a day for 1 post.
6. `meta_ad.py` had no test (it has 12 cases since that evening), and its stop rule ($35 an ad set with no sale)
   was applied by a session reading the numbers; `stop-check` now does the arithmetic and a person still pauses. The running ads end by their own dates on 2026-11-14 inside the $69.98 budget.

**Fixed.** The item list names the live listing. `meta_post.SLOTS_UTC` is the one home of "one post a day at
15:00 UTC", tested against the charter; `python meta_post.py slots` tells the carousel routine whether there is
anything to do, and `plan` refuses a post set for another hour. The two routines' instructions were rewritten
to the decisions of 2026-11-10; the posting routine runs at 15:05, 17:05 and 20:05 UTC. The jobs watch judges
the carousel job by a filled queue. The self-check runs the test. Item 6 is in section 8.

## 6. The daily reading and the diary
| | |
|---|---|
| Starts it | Every session (`python inbox.py`); the daily operator, steps 3 and 10; GitHub's own scheduler runs `jobs_watch.py` at 13:07 and 22:07 UTC |
| Reads | Everything above through `goals.py`, the diary, the cards, the self-check |
| Writes | Nothing (the self-check adds a note to the journal when it finds something) |
| Checks it | The selftests of `inbox.py`, `goals.py`, `due.py`, `jobs_watch.py`; `selfcheck.py` |

**Found, by timing each part on this computer.** One reading of the goals took 181 seconds: 59 for eBay's 86
listing reads, 95 for Meta's post numbers (every early post read twice), the rest small. The twelve selftests
took 12 seconds. So the "well over 10 minutes" of 2026-11-10 was not the code alone (eBay or Meta answering
slowly is the likely rest: not established). The session view printed each goal's whole charter text: 6,977 of
its 13,626 characters, at every session start. The self-check ran 12 of the tools' tests and warned about 456
folders, nearly all caches. The planner `autopilot.py` has left no trace of a run since 2026-09-22 (its state
files were last changed that day), and four of its notes had lapsed unseen, three in October and one on
2026-11-01.

**Fixed.** Meta's numbers are read beside eBay's, each post once: a full reading took 168 seconds and then 135,
self-check included. The session view names each goal in a line (`python charter.py` has the full text): 7,062
characters where it was 13,626. The self-check
runs every tool's test, checks only the folders git tracks (two real ones lacked a contract: `cloudflare/` and
`reels/`, both written), reads the life cycle field's own checker, and checks that every file `CLAUDE.md`
points at exists (66 do). The four lapsed notes are re-dated to the day after the 2026-11-15 review.

## 7. The AI side, by Kem's and Jake's rules
**What runs with nobody watching, and what proves each run was right.**
| Runs | When (UTC) | Proof it ran right | Gap |
|---|---|---|---|
| Daily operator | 08:49 | `batch_log.md` changes on master within 30 hours (jobs watch); the owner's message; from today its own "on master" step | It proves it ran, not that each step was right: each step's proof is the tool's own exit code |
| Supplier check | 06:24 | `supplier_status.json` changes within 26 hours | none found |
| Carousels | 10:41, 13:41 | The queue holds the coming day's post | A carousel's truth to the record rests on the routine looking at its own slides |
| Posting | 15:05, 17:05, 20:05 | `meta_posted.json` changes within 26 hours; the tool reads the post back | none found |
| AliExpress key renewal | Mondays 06:00 | Nothing direct. A failure shows a day later as a stale supplier read | Indirect only |
| Jobs watch on GitHub | 13:07, 22:07 | Nothing watches the watcher | Accepted: it exists to be outside the Claude account |
| Tracking upload, supplier order, supplier swap, restock, watcher offers, volume discount, dead supplier end | inside the operator | Each tool's rule in code; all 12 tools tested since the evening of 2026-11-10 | none found |

**Numbers the owner steers by, and their tests.** Profit and kept profit: tested, both ad fee kinds
(`goals.py`). Sales count, orders, the "checked yesterday" line: tested. Feedback percentage and its path:
tested from today (`scorecard.py runway`). Showings and views: tested from today. Prices and profit a sale:
`verify.py` and `charter.py` tested. The eBay reads count: tested from today. Not tested: `sales_report.py`
and the weekly scorecard's profit estimate beyond one case.

**Sentences a routine could read two ways.** Fixed today: the second search run; "6 posts a day"; "counts as
dead". Still there: the rule files carry their own history inline. `docs/feedback-batch.md` is 52,445
characters and `docs/marketing/meta.md` 31,481, each a stack of dated rules where an old one sits beside the
one that replaced it. The daily operator loads `CLAUDE.md`, its own 17,530 characters and the batch file before
it starts: about 19,000 tokens against the 8,000 Jake's method gives one step. Not fixed (section 8).

**Jake's `icm-architect`, his current version (8bc2f56, 2026-10-24) against our copy (e16cafe6, 2026-08-25).**
Three changes since: a new form for lecture notes, "every step ends at a check", and one entry file with
one-line pointers. Adopted, as code and not as a copy of his files: a check at the end of each routine (the
`slots` answer, the "on master" proof), and his walk test as `selfcheck.check_entry_routes_resolve`. Not
adopted: the single entry file (ours are twins kept in step by a check that has not failed), his new forms
and his drawing scripts (nothing here needs them). Our vendored copy stays as it is.

**Kem's three rooms** (private data, text from strangers, sending things out). The carousel and posting
routines read only this repo and send only through gates in code. The daily operator reads supplier titles
and buyer reviews, which are strangers' text, and can act without a yes through seven dials; what stops a bad
instruction in that text is that each of those actions is decided by code. That is the right shape, and it is
exactly why the four untested ones mattered; they are tested now (section 8).

## 8. Not done, each with its date in the diary
| What | Why it matters | When |
|---|---|---|
| DONE 2026-11-10: tests for `backups.py` (13 cases), `watchers_send.py` (19), `video_attach.py` (14), `meta_ad.py` (12) | They act without a yes. A new untested one fails the self-check. Found while writing them: `python watchers_send.py <key> --commit` sent one offer with no check at all; it now asks the charter (`tickets.allowed`) and the day's cap. Added `python meta_ad.py stop-check <spec.json>`: each ad set's spend against the $35 stop rule by arithmetic (read that evening: $16.81 and $19.81 on the two running ad sets) | done |
| Move the history out of `docs/feedback-batch.md` and `docs/marketing/meta.md`, so a routine reads only today's rule | An old rule beside a new one is how the routines went stale | `rule-files-history-split`, 2026-11-24 |
| Read a week of `ebay_reads.jsonl` | Whether the search now checks 40 products a day | `ebay-reads-ledger-read`, 2026-11-17 |
| `autopilot.py`, `learn.py`, `metrics.py`: keep or remove | A planner that has not run in seven weeks is checked every day | the 2026-11-15 page, as a question |
| The side branch `claude/funny-gauss-sw3bhx` | Its useful records are on master. Deleting it is the owner's call. It leaves the daily message by itself on 2026-11-18 | owner |
| 20 one-off scripts from the kits (`*_apply.py`, `*_gallery_revise.py`) | Untested code that can write live. None is called by a routine | not scheduled |

## Added 2026-11-12: the operator's step 6 (watcher offers) corrected
The first-run check of the three routines (calendar `routines-first-run-check`) passed all four checks for 2026-11-11.
One sentence was still out of date and was not among those corrected on 2026-11-10: step 6 read "SUNDAYS ONLY:
`python watchers_prep.py` ... Send nothing without the owner's yes", against the GROWTH dial (auto since 2026-11-08).
On 2026-11-12 the run's permission check refused the send ("[Real-World Transactions]"). Step 6 now reads: every day,
`python watchers_send.py --eligible` on its own, then `python watchers_send.py --eligible --commit` on its own, never
joined or piped; a refusal is quoted word for word and no other route is tried. `.claude/settings.json` gained its
own auto mode line for the send. Owner "Yes, both", 2026-11-12 (`docs/owner-decisions.md`). First proof: the run of
2026-11-13.
