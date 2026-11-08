# Continue work: where the 2026-11-06 session stopped

If the owner says "continue work", this file is the whole brief. First `git pull origin master`, then
`python inbox.py` as `AGENTS.md` says. Then pick up under "Open with the owner". Tick items here as they
close and push each stage to master. When nothing open is left, delete this file and its row in
`CLAUDE.md` and `AGENTS.md`. Facts below are as read on 2026-11-06. Re-read any live number before
quoting it.

**Without the store's keys** (eBay, Meta, Cloudflare; `inbox.py` exits 1): use `python due.py`, ask the
owner the open choices below, and do only repo work: draft posts, pins and rules for the owner's yes.
Say plainly that posting, eBay changes and Meta numbers wait for a machine that has the keys.

## Done in that session (nothing to redo)
- `order_path_audit.py` on both 2026-11-06 listings, `vegetable-peeler-2in1` (960161271669) and
  `uv-blacklight-lamp-torch` (960161273881): all clear, by SKU and with a blank SKU. Not covered:
  whether the supplier pages are alive (`supplier_check.py --checklist`).
- `coverage_audit.py`: 85 active on eBay, 85 tracked, 0 untracked, 0 tracked but not live.
- Volume discount 1616868090404: both listings added on the retry under cards a3202da1 and
  22ccb920 (VOLUME_JOIN auto), read back at 75 enrolled. Commit c624da6.
- The Roman watch DRIFT in `verify.py` (offer 329495299011 reads OUT_OF_STOCK) is eBay's stale
  summary: buyers saw it on 2026-11-06 (Expedited, delivery 2026-11-20 to 2026-11-24). Calendar item
  `roman-watch-out-of-stock` has the history. Nothing to do.
- `META_PAGE_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` are set in the cloud environment.

## Open with the owner (no answer yet)
0. **FIRST: the one necklace, one dad, Meta ads plan** (owner asked 2026-11-06; `docs/meta-one-necklace-plan.md`, revised the same day
   after the owner's "Yes, all six" research: black card supplier, men 35 to 54, new ad opening). **APPROVED 2026-11-06**
   (owner "Yes, start it"). Step 1 done: Ad 1 ACTIVE on the eBay link. First read: 70 link clicks at 0.30 shekels, only 14 from
   men 35 to 64 (47 from people 65+), 0 sales (calendar `meta-necklace-ad-daily-read`). Next: steps 3 and 4 (product file
   card, then the video ad for the owner to watch), then the 2026-11-12 swap. Calendar items `black-card-*`. **2026-11-07 (owner "Swap now"): swap done, black card live as 960165860072, both ads built PAUSED (campaign 120252146124420383, `meta_ad.py`). Since done: both ads switched on, AI label re-ticked and re-published (In review 2026-11-07 about 18:20 UTC, calendar `black-card-review-check`), Instagram posts 152 and 154 removed, gift page necklace section moved to the black card, phone walk clean.**
1. **Which of findings items 2 to 6 to do** (`docs/reels-findings-2026-11-06.md`; calendar
   `reels-findings-choice`, due 2026-11-07). Start none without a yes. What was shown:
   - 2: for 28 days (2026-11-09 to 2026-12-06), three products get daily posts and the Reel slots
     first; every other listing stays at once in 7 days; still 6 posts a day. Needs a charter change
     to goal 7. Suggested: `vintage-oval-watch-gold`, `funny-face-balaclava-grin`,
     `steering-wheel-cover-38cm-grey` (28 days to 2026-11-05: 86 views with its ad, 131 views and 1
     sale, 23 views and 1 sale; worst case $16.95, $3.81, $8.03). The balaclava is titled as a
     Halloween costume, so its pull may fade. None has supplier video, so Reels would animate the
     real listing photo (allowed since 2026-11-04).
   - 3: see item 2 below, which widens it.
   - 4: nothing before the 2026-11-11 ad read. After it, if paid goes on: eBay's ad first; any Meta
     ad gets a one-gift page, shown to the owner before it goes live.
   - 5 (clock: Black Friday 2026-11-27): "last chance" posts and pins on the real order-by dates,
     inside the 6 a day: necklace and bracelet on 2026-11-19 to 11-21 ("Order by Nov 21"); both
     watches and the rose on 2026-11-27, 2026-11-30 and 2026-12-05 to 12-07 ("Order by Dec 7").
     Charter change: gift-page links run to 2026-12-07 for the watches and the rose (now ends
     2026-11-21). Pins within Metricool's 20 a month (count what is left first). Optional: one sale
     price on one gift, the owner's call; show its exact profit (`price_set.py`) before any change.
   - 6: read-only check of whether Meta's API allows an automatic reply to a comment word. **DONE 2026-11-08:**
     yes, one private reply per commenter within 7 days, on Instagram (`/<PAGE_ID>/messages` with the comment id;
     `instagram_manage_comments` and `pages_messaging`, the Human Agent feature, Advanced Access) and on Facebook
     (`pages_messaging`). The store's app holds no messaging permission, so it is new access and probably App Review.
     `docs/reels-findings-2026-11-08.md`, belief 4.
   - Recommended to the owner: 5 and 3.
2. **The owner's point: no finding covers how we make content or what good content looks like.**
   Agreed: item 3 covers only the opening seconds. Proposed to widen item 3 into three steps; the
   owner was asked "Should I start step 1 now?":
   - Step 1: DONE 2026-11-06 on the owner's "continue work". Result under item 3 of the findings
     file: high reach goes to one-product Reels with no AI voice; all 3 AI-voiced ones stayed under
     18 accounts. The owner pushed back and was right: only one product Reel had an AI voice, so the
     voice is not shown to hurt. The suggestion to drop post 165 was withdrawn; it goes out as
     approved so the brand video test can read. Calendar `brand-videos-readout`
     (2026-11-10) reads posts 162 to 165. The original ask: our last 12 Reels drew 5, 119, 114, 12, 9, 113, 5, 118, 22, 117, 8 and 124
     views. Find what the 109 to 124 group did differently from the 5 to 22 group (product, opening,
     length, words on screen, hour, test label). Sources: `python meta_post.py stats`,
     `product data/meta_posted.json`, `product data/meta_batch.json`, the jobs in `compose_video.py`.
     Report in plain words, with the caveat that 12 posts is a thin base.
   - Step 2 (needs a yes): a short "good post" rule in `docs/marketing/meta.md` "How a post is
     made". For a Reel: name a buyer and their problem in the first 2 seconds, show the problem or a
     failed fix, then the product doing the job in real footage, end on the result, under 15
     seconds. For a carousel: the first slide is the problem, not the product.
   - Step 3 (needs a yes): next week's Reels split between the new style and today's, read by
     average watch time (`docs/brand-testing.md`, `product data/brand_ab.json`).
   - Limits: only 4 products have usable supplier video; AI may show people since 2026-11-06 (charter goal 7), never as real buyers or reviews; a
     voice needs the owner's yes.
2b. DONE 2026-11-06: `docs/instagram-saves.md`, "Second look at the set-aside saves", with the Meta ad read
   (cheap clicks, 0 taps from the gift page to eBay). Next: the owner's choice. The original ask:
   **Re-read the saves the gap list set aside on reasons no longer true** (owner: "there's so much
   in the reels you're not mentioning", "Mark says differently"). First Mark's AI ad rows 21, 32, 59
   and 77, then every row whose verdict rests on "no paid ads" or "only real footage". For each:
   what it says, what today's rules allow, and what it would take here. Full transcripts are only on
   the owner's computer (`footage/saved_reels/`); in the cloud, work from `docs/instagram-saves.md`.
   The owner also said they do not know what good looks like: give each idea its own number for
   good (for an ad, a sale that costs less than that gift's profit).
2c. DONE 2026-11-06 on the owner's computer: `docs/instagram-saves.md`, "Every transcript read, and the hidden
   reels watched". 53 transcripts, not 55; the order of the gaps stands, item 3's fix changes.
3. **Dead supplier part**: Anti-fog spray 20ml in `pro-dive-kit` (daily message, goal 2). Offered,
   no answer. Path: `backups.py` for a backup; if none keeps the kit honest and over the floor, the
   LISTING_END_DEAD_SUPPLIER dial (auto) ends it and the owner is told.
4. **Owner only**: remove Pinterest pin 1124774075719155231 by hand.

## Added 2026-11-08 (the owner's computer): the sixth saves export, read
`docs/reels-findings-2026-11-08.md` and `docs/instagram-saves.md` rows 81 to 130. Read that day and not yet acted
on, each needing its own yes: the 7 limiting beliefs and their smallest changes (a test only where it can read; one
eBay post a day to 3 named products; one sample of the necklace for real-hands footage; a comment word answered by
Guy by hand; posts judged on sends and saves, the channel on outside eBay views; a New moratorium at the
2026-11-15 review), the 2 day hook-and-hold loop on the two necklace ads (it changes the plan's "change nothing
before the read", so the owner's call), and making today's read-only hook and hold read a command. Read the same
day: both ads' hook (32.1%, 26.0%), hold (7.0%, 15.7%) and clicks per 100 three-second viewers (18.9, 39.1).
Meta's Ad Library reads from this computer logged out (`docs/environments.md`).
**Later that day (owner "ok. agreed.", `docs/owner-decisions.md`):** nothing New until the 2026-11-15 review (no new
channel, tool, format, AI model, sample or supplier message); the eBay fixes and the ads run as approved; the owner
asks eBay support about the US warehouse approval and reads the ads on 11-14; the extra questions went onto the
11-15 page's calendar item (`nov15-decision-page`). The 7 beliefs above are no longer open asks: they wait for that page.

## Standing limits from that session
- Do not change the Meta necklace ad or the oval watch eBay ad before their 2026-11-11 read.
- vidIQ is off by the owner's word (0 credits until 2026-12-03).
- Reel transcripts are only on the owner's computer in `footage/saved_reels/` (ignored by git). The
  yes for scripted Instagram audio downloads covered that one export and never allows cookies; the
  owner's 2026-11-08 "Study the videos from my saved reels" covered the sixth export the same way.
- The owner asked for short answers twice: lead with the answer, keep every number and caveat.
- No em or en dashes anywhere.
