# Organic post research (started 2026-11-07)

The owner asked whether our unpaid posts should be made like our ads, then asked to widen the
research to unpaid posts, to settle what a post should be judged on, and whether to lean toward
Facebook (owner "Yes, start it", 2026-11-07). These are findings, not authorization: every change
to posts, tests or the charter needs its own yes. Judged by Claude, not `route.py`: there is no
checkable right answer here.

## The problem, in numbers
- **Posts send almost nobody to eBay.** 2026-10-23 to 2026-11-06 (15 days): 80 posts went out
  (`product data/meta_posted.json`; about 1 a day links to Etsy, not eBay) and the 84 live listings
  got 44 views from outside eBay (`analytics_report.py`, the OFFEB column). That count holds every
  outside source (Instagram, Facebook, Pinterest, Google), so posts earned 44 at most, about 0.55
  a post.
- **31 of the 44 went to the funny face balaclava**, posted once in that window, with the one sale
  in the window. The source is unknown: its 2 pins made in the window sent 0 outbound clicks
  (Metricool); older pins, Google and anything else are not ruled out.
- At the last read of visits to sales (0.92%, 4 sales from 433 page views, a thin base), 44 visits
  is about 0.4 sales.

## What a post is judged on (proposed, not yet the charter's)
The charter's main number for goal 7 is clicks (Facebook link clicks plus Instagram bio taps);
rule 7f in `meta.md` says posts are judged by eBay visits and sales. Proposed for the owner at the
2026-11-15 goal review:
- **Judge the channel on outside-eBay views per listing in the 3 days after its post.** eBay counts
  them when people arrive. It works for both platforms, while Instagram bio taps can never be tied
  to one post. eBay does not split them by source, so read them beside Facebook link clicks.
- **Sales stay the final judge** over months, but are too rare to steer posts by.
- **Clicks can mislead:** at the 2026-11-06 read, 47 of the white card necklace ad's 70 link clicks
  came from people 65+, and that test ended at 93 clicks and 0 sales.
- **Reach, watch time, saves and shares are for tests and diagnosis only.** At about 0.55 visits
  a post, one test cannot be read on visits.

## 1. Facebook against Instagram (waiting on a read)
Last split on record, 2026-10-13: 38 posts, 18 clicks, all Instagram bio taps, 0 Facebook link
clicks. This computer has no Meta key, so calendar item `meta-facebook-split-read` (due 2026-11-08)
runs `python meta_post.py stats 2026-10-14 --by-format` on a machine that has one and writes the
numbers here. Known before the read: a Facebook feed post's link is one tap to the listing, while
a Facebook Reel has no link click Meta counts; Instagram carousels reached 0 to 4 accounts each,
Reels about 110; every post already goes to both, so leaning toward Facebook means changing format
or wording, not moving slots. On the paid side, 67 of the white card ad's 70 clicks were on
Facebook (feed 34, Reels 24, Stories 9), Threads 3, Instagram 0 from 15 impressions.

## 2. The necklace advertisers' own pages (read 2026-11-07, logged out)
The six sellers whose daughter necklace ads the plan studied (`docs/meta-one-necklace-plan.md`).
Facebook shows a logged-out visitor one post a page, which may be a pinned post rather than the
newest, so the last column is a sign, not a count.

| Seller | Ad read | Facebook followers | The one post shown, and its response |
|---|---|---|---|
| Krestella | 25725940487007909, started 2025-10-31, still active | 256 | 2025-11-13 post, 3 reactions |
| Family & Gifts | 1164769302432724, read as started 2026-11-01 | 2K | 2024-12-18 cover photo, 1 reaction, 1 comment: a buyer saying emails about an exchange went unanswered |
| CM Retail Store | 1055754946683133, started 2025-07-14 | 126 | 2025-04-15 profile picture, 1 reaction |
| Tophstore | 2342623496186844, started 2025-11-14 | 1K | 2025-10-15 video, 46 s, 10 reactions |
| Bencartz | 1319394236560848, started 2025-08-13 | 2.4K | 2025-06-16 necklace video, 46 s, 9 reactions |
| That Certain Gift | 2332451224167644, start not shown | 34K | 2026-10-31 post, 1 reaction, 1 comment, 2 shares |
| Wavebreak8 (ours) | | 25 | 2026-11-07 post 182 |

**What it says:** the sellers who pay longest for this gift show no sign that unpaid posts carry
their business. Their ads do. So nothing here proves that ad-style posts work unpaid. Krestella's
Instagram handle is a private personal account, not the seller; the others' Instagram accounts
were not found.

## 3. Necklace videos that spread without ads (YouTube Shorts, read 2026-11-07)
Searched "to my daughter necklace from dad" (Shorts filter) and "daughter necklace gift #shorts".
Seven watched as still frames at 2 to 3 points each (no sound). Views are lifetime, as YouTube
showed them at read time.

**The high ones:**
| Video | Account (subscribers) | Views | Length | What it shows |
|---|---|---|---|---|
| dqhHei851G0 (2025-08-23) | The Charmoury (6.03K) | 13,460,296 | 12 s | Gloved hand with tweezers drops charms into a glass locket, one per family member, captioned as a ranking game that ends on a joke (the dog) |
| DF5d2Cd4UzQ (2025-08-25) | Amaxuan (914) | 3,871,929 | 26 s | Hands open a tiny book pendant and its engraved pages, captioned as a letter for a daughter |
| x6BZQ4caa3Y (2024-09-01) | Worldnetgifts (1.04M) | 3,366,646 | 9 s | Two halves of a mother and daughter heart hang, then gloved hands open an envelope pendant |
| WCLZUQs5xFU (2025-10-05) | Gifts & Goods (659K) | 54,350,059 | 12 s | Best friend split pendants hang in front of plush toys, captioned to tag a best friend |
| VtnQuzXbeHk (2026-07-26) | Allure Jewels (23.2K) | 1,812,317 | 8 s | Fingers hold a mother and child pendant, then it is worn on skin, captioned that moms are not ready for it, trending song |

**The low ones watched:**
| Video | Views | Length | What it shows |
|---|---|---|---|
| LxevaJoPRAk, Dear Daughter Jewelry | 21 | 11 s | Our ad's own idea: a headline about the words a dad never says, the boxed necklace with its card, then a brand end card with the website |
| 9LvGIdlvMA0 (a love knot pendant like ours) | 123 | 5 s | Listing photos as a slideshow, then a sale card: up to 50% off, order now |

The other 30 results of the first search, mostly titled as a dad's gift in listing words, drew 21
to 21,919 views, the middle about 188. None titled as from a dad passed 21,919.

**What the high ones share (hypotheses from 5 videos):**
1. The real product, close, in hands, doing something: opening, filling, revealing, being worn.
   No slideshow.
2. No pitch in the video: no price, no discount, no order now, no end card. At most "link in bio"
   in the title.
3. 8 to 26 seconds.
4. One line on screen that is a game, a tease or a tag, written for the person who would wear it
   or send it to someone, not for a buyer being persuaded.
5. Account size did not decide it: 914 and 6.03K subscriber accounts reached 3,871,929 and
   13,460,296.

The two low ones are the opposite on 1, 2 and 4, and the 21 view one carries our ad's message.

**How far to trust it:** 7 videos watched, picked from search results, so the winners are the ones
that survived (survivor bias). YouTube Shorts is not Instagram or Facebook. Views are not sales,
and whether any winner was boosted with money is unknown. TikTok answered with a puzzle bot
check, which is never solved here, so it was skipped. Instagram search needs a login. vidIQ
stays off (owner, credits back 2026-12-03).

## What it means for our posts (each needs a yes)
- **The answer to the owner's first question is firmer now: organic posts should not be made like
  the ads, in concept as well as look.** An ad pays to reach a chosen buyer and asks for the sale.
  The unpaid posts that spread give the viewer a reason to watch to the end or to tag someone, and
  never pitch. Keep from the ads: one product, the real thing, true details.
- **This matches our own data:** the Reels that reached about 110 accounts were one product in real
  footage; the ones about the store or a page reached 3 to 17
  (`docs/reels-findings-2026-11-06.md` item 3). Our Reels still end on a price and an end card,
  which the high ones never do.
- **APPROVED 2026-11-07, then moved up (owner "run both"):** the Reel with and without the price
  line and sales end card in the video, the caption unchanged, on the same 2026-11-09 cuts as the
  named buyer test, each Reel carrying one arm of each. Calendar `reels-no-pitch-test`.
- **The necklace's version is the card's words revealed in a hand,** like the book and envelope
  videos. No sample for now (owner, 2026-11-07): scenes are copied as ideas or made with code or
  AI. So an AI-made hand may open the box, but the card's printed words come only from its real
  photo (charter goal 7), for example a slow camera move on that photo, and the video ends on it.
- **A tag line fit for this gift,** such as a daughter tagging her dad, is Claude's idea; none was
  seen in this sample.

## Seen in passing: our own Facebook page
Read logged out 2026-11-07: 25 followers, category Sporting Goods Store, intro "Outdoor gear that
just works.", location Nashville, TN. No doc records the Nashville location; it is probably left
from the page's earlier life, while eBay shows the seller in Israel (`docs/meta-one-necklace-plan.md`,
"What hurts"). A buyer who checks the page sees a US city. Changing the Page's details is the owner's.
