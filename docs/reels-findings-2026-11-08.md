# The sixth export of saves, read against the store's own numbers (2026-11-08)

The owner asked: study every video in the new export, break each one down, check whether a saved ad is a
successful one, find the beliefs in our system that do more harm than good, and say what "better" means
in More, Better, New, so the store copies what works, doubles down on its most likely to earn moves, and
iterates as fast as it can. These are findings, not authorization: every change named here needs its own
yes. The row by row verdicts are in `docs/instagram-saves.md`, "The sixth export" (rows 81 to 130).

## Read this first
- **Our ads are judged on the wrong number, and the right one is free.** Read today for the first time:
  of the people who saw the real-looking necklace ad, 32.1% watched 3 seconds, 7.0% of those reached the
  end, and the average watch is 4.0 seconds of 40. The cartoon ad: 26.0%, 15.7%, 6.0 seconds. Both get more
  link clicks than full watches (35 clicks against 13 full plays, 45 against 18), so the first 3 seconds and
  the words above the video do the selling, and the other 35 seconds are mostly unseen. This can steer a
  new version every 2 days instead of waiting a week for a sale that is rare at any rate.
- **The one organic shape that keeps winning is "The problem / The solution", real product, real hands,
  no voice, no pitch.** Glowraid's reel (103K likes, 86.7K sends, read today) has the same on-screen
  words as the lumawalk save (row 67). Our high-tier Reels reach about 110 accounts, are watched 3.2 to 5.8
  seconds, and have 0 shares across all 14 since 2026-10-16. The gap is not polish. It is that nobody here
  has the product in their hands.
- **The system has been doing New when it should be doing More and Better.** Since 2026-10-24: Etsy,
  the gift page, cold emails, two Meta ad rounds, AI video rules, and Amazon due in 7 days. The things that
  produced the 4 sales (eBay listings in lanes against China sellers) and the one format that reaches
  (one-product Reels) got the same share of attention as everything else, by rule.
- **Three rules in our files rest on premises that are no longer true**, listed under "Limiting beliefs":
  the comment-word ban ("nothing sends the reply"; Meta's API does, and Guy can), the no-sample stance
  (the only way to the footage that spreads), and tests on 1 to 4 accounts a post setting standing rules.

## How far this can be trusted
- 50 saves not in the first five exports: 47 reels and 3 posts. 43 reels were heard locally
  (`reels_watch.py`, yt-dlp without cookies, faster-whisper, audio deleted; transcripts in
  `footage/saved_reels/`, out of git). 4 hide from logged-out readers and were watched by eye in the
  built-in browser, which is signed in to the owner's Instagram on this computer, pictures and on-screen
  words only. 3 reels have almost no speech and were watched the same way. The 3 posts are caption only.
  Judged by Claude, not `route.py`: each verdict is a judgment with no checkable right answer.
- Every view, spend and revenue number inside a video is the creator's own. Most of the creators sell a
  course, a tool or an agency. Like and send counts are Instagram's, read today.
- **Meta's Ad Library reads from this computer logged out** (the built-in browser), which the cloud
  machine cannot do (`docs/shop.md`). Counts below are its "~N results" lines, which mix the brand's own
  ads with other advertisers' ads that match the word.
- Our own numbers were read 2026-11-08 between about 12:30 and 13:30 UTC through the store's own tools
  (`meta_ad.py`, `meta_post.py`, and a read-only insights call). Re-read before quoting.

## Our numbers, read today

### The two black card necklace ads (campaign 120252146124420383, on since 2026-11-07, shekels)
| | Real-looking people | Cartoon people |
|---|---|---|
| Impressions, reach | 577, 506 | 443, 393 |
| Spend, link clicks, per click | 18.76, 35, 0.54 | 20.63, 45, 0.46 |
| Started playing | 358 | 244 |
| Watched 3 seconds ("hook"), share of impressions | 185, 32.1% | 115, 26.0% |
| Watched to the end ("hold"), share of 3 second viewers | 13, 7.0% | 18, 15.7% |
| Reached a quarter, half, three quarters, end | 34, 11, 5, 3 | 32, 16, 11, 6 |
| Average watch | 4.0 s | 6.0 s |
| Link clicks per 100 three-second viewers | 18.9 | 39.1 |
| Where the money went | 55 to 64 men took 12.08 of 18.76 and 25 of 35 clicks | 35 to 44: 11 clicks, 45 to 54: 17, 55 to 64: 17 |
| Placement | Facebook feed 20 clicks, Threads 6, Facebook Reels 6, Instagram feed 0 of 20 impressions | Facebook feed 29, Instagram feed 9 of 64, Facebook Reels 3 |

What it says: the cartoon holds and converts attention about twice as well; the real-looking one wins
only on raw 3 second views. Mark's 50% hook rate is for purchase-goal ads and is a comparison, not a pass
mark. Both ads lose nine in ten viewers before the card's words are read aloud. Neither number is a sale,
and 0 sales so far proves nothing at this spend (the plan's own rule). This read is free and costs no change
to the ads. Since the same day (owner "Yes, add it") `python meta_ad.py read <campaign>` prints it under each
ad, so the daily ad read carries it (`docs/mark-videos-findings-2026-11-07.md`, item 1).

### Our Reels since 2026-10-16 (Instagram insights per post, 14 readable)
| Reach tier | Posts | Average watch | Shares | Saves |
|---|---|---|---|---|
| 102 to 117 accounts | 83, 84, 85, 115, 117, 157, 161, 136 | 3.2 to 5.8 s (longest: 117 "Fishing?", 5.8 s) | 0 | 2 (post 115) |
| 71 | 164 (brand video, AI voice) | 5.2 s | 0 | 0 |
| 4 to 17 | 114, 116, 135, 162, 163 | 4.8 to 17.8 s, from 4 to 17 viewers | 0 | 0 |
Two of the three low ones with a product are re-cuts of footage already posted (114, 135). All 101 posts
since 2026-10-16 drew 0 clicks Meta can count (0 Facebook link clicks, 0 bio taps in the window) and 2,023
views: 15 Reels 1,305 of them, 86 carousels and photos 718.

## The saves, by what they are
Counts are of the 50 new ones. Row numbers are in `docs/instagram-saves.md`.
- **Real brands' own posts (7):** Glowraid (row 104), Lola Blankets (114), Unemployed Corp (113, 122),
  SunYao furniture (117), Younes Zarou (110), the cycling skit (99). These are the ones to learn from, and
  the only ones whose numbers are real.
- **Ad breakdowns and ad strategy (20):** Nick Theriot's talking-object ad (85), Alex Fedotoff's menopause
  ring breakdown (84), Leo Moore's NESB (102), Lucent Wu on Schwartz (106), Nathan Perdriau on AI scripts
  (89), Daniel Iles' post ID trick (87), Mark (82, 83, 93, 111), BMG's 7 brands (115) and its list (95),
  dusan's 8 brands (127), Eric's product images (107) and long AI video ads (100), Nawaz's Lucier statics
  (124), John Roas's MagicMind concepts (112), Zack Kravits (121), Bryan Bowman (98), Founders Houze (103).
- **AI ad and video production (16):** Franky Shaw (116, 125, 128, 129), tenfoldmarc (96), davidaistar
  (88, 91), sega.cut (94), sam.tikomate (92), elcut (109), hbaffi (108), spacecadet (119), alok (86),
  marc.kaz (126), think_macro (101), aivideobootcamp (123).
- **Email and retention (3):** wellcopymax (81, 118), Hamed (97). None applies: eBay allows no email to
  buyers outside the transaction.
- **Other (4):** Sofia's AI gag for an app (105), cookin.code's virality predictor (90), Lemma House
  (120), Kem (130). Also heard this time: the Claude store builder of row 65, which failed in November's
  first run; its verdict stands.
- 22 of the 50 ask the viewer to comment a word or send a message to get a link, a doc or a file.
- 0 of the 50 are about what to sell, where to source it, or eBay. As in every export before.

## The saved ads: do they run, and what do they really show
Checked in Meta's Ad Library (US, read 2026-11-08). A long run is a sign the ad earns, not proof.
| Save | Brand | What the library shows | What transfers here |
|---|---|---|---|
| Row 85, Nick Theriot's "Winner" | Cool Breath, trycoolbreath.com | Active ads since Jan 23, 2026 (290 days) and Jun 19, 2026: the same "nano-atomization", "3 seconds, 6 hours", 90 day money back, 40% off. A real, long-running advertiser | The shape: the old fixes speak and confess their flaw, then the product speaks. The claims ("trusted by 50,000", "medical devices") are theirs. Our products have no mechanism to explain |
| Row 104, Glowraid reel | theglowraid, a Shopify affiliate link | About 72 results, most from OTHER pages (Ordinaryty.e, Quiescalm.Aa, "GlowRaid for sale") whose ads lived 4 to 14 hours on Nov 5 to 7; the brand page's own ad started Nov 7 | The product is a current dropship hit being copied by many sellers. The brand's asset is the organic reel, not an ad |
| Row 114, Lola holiday film | Lola Blankets | About 1,800 results. The brand's ads are 2 to 27 second clips with codes (HOLIDAY35, ANIMAL35, PET35, a creator's MEGAN40) and "30,000+ 5-star reviews". The 15 second "Meet the Parents" film is a post, not an ad | A big brand keeps story for posts and offers for ads. It does not run its film as the ad |
| Row 124, Nawaz's Lucier statics | Lucier, lucier.shop | Lucier Athletes ran footballer ads Feb to Oct 2026 (one creative in 22 ads), all inactive now. Nawaz's statics are not shown running | A portfolio piece, no results. Its claims ("Chosen by 90,000+", "Asleep by 11pm") are the kind no record of ours backs |
| Rows 88, 95, 115, 127: the brands to study | RYZE, Resilia, and 15 others | RYZE about 4,900 active results, Resilia about 4,000 (20 ads on one creative since Oct 7, 2026). The caption's "1,500 Pixar ads live" and per-brand ranks cannot be checked: the library shows no impressions for US commercial ads | Subscription supplement brands with $100 and up order values and email after the sale. Their volume is a fact; nothing about their economics is ours |
| Row 84, Alex Fedotoff's ring ad | not named | Not found by keyword | A 6 minute AI "specialist" answering questions, product last, buy one get one at $49 on a $1 part. A fake doctor is out here. The order of the words (problem, why past fixes failed, mechanism, product last) is usable in a caption |
| Rows 116, 125, 128, 129, Franky Shaw | a men's mineral capsule, not named | Not found | His own words (row 128's caption): AI song ads get cheap clicks, and cheap acquisition is not great acquisition. His showcase reel drew 69.5K likes; the ads' results are not shown |

## Limiting beliefs: the rules that now do more harm than good
Ranked by what they cost against the $250 a month goal. Each one names the rule, the evidence, what the
saves say, the smallest change, and what it needs. Nothing below is changed by this file.

**1. "A test on 1 to 4 accounts a post can set a standing rule."** Rule 7g in `docs/marketing/meta.md`
was read 2026-10-30 as "broad wins, median reach 3 against 2, 8 posts an arm", and the broad opening then
stood on every carousel for two more weeks: 86 feed posts since 2026-10-16, 718 views in all, 0 clicks.
`docs/brand-testing.md` already says such a surface cannot answer the question. Mark's rule is the
opposite of ours: test big differences, not one line. Smallest change: a test is registered only where
one arm can show a 2x difference at the sample it will get (Reels at about 110 reach, ads at about 500
impressions); everything else is a judgment made once, written down, and moved past. Needs: the owner's
yes to edit `docs/brand-testing.md` and to strike rule 7g's standing.

**2. "Every live listing gets its turn, each at most once in 7 days."** Charter goal 7 and rule 7j. 147
posts, 18 clicks, 0 traced sales; the three listings that sold got no more attention than the 82 that did
not. `DfFZ_AYIMTO` (one channel, one offer, one buyer), `DaYca3Aj4U7` (repeat the hook that worked in new
formats), Mark's `DbMoAvlockf` (fix your economics first) and Hormozi's More, Better, New all say the same
thing. Today's cut to 2 posts a day keeps the rotation. Smallest change: the one eBay post a day goes to
one of 3 named products for 28 days (findings item 2 of 2026-11-06 proposed the oval watch, the balaclava
and the steering wheel cover). Needs: a charter change to goal 7.

**3. "No sample. Scenes are copied or made with code or AI."** Owner, 2026-11-06 and 2026-11-07. The
footage that spreads is a real product in a real hand doing one thing: Glowraid (86.7K sends), lumawalk
(9,252 sends), the Shorts research's 5 winners (`docs/marketing/organic-research-2026-11.md`). Our Reels
are 4 supplier clips re-cut; re-cuts reach 4 and 8. AI may now make the product (goal 7, 2026-11-07), but
it cannot carry the card's printed words, must end on the real photo, and risks showing what does not
ship. A black card necklace sample is $6.58 and 9 to 14 days away; a 20mm band $7.54. Smallest change: one
sample of the one product the store is betting on, filmed on a phone in the problem/solution shape, tested
against the supplier-clip Reel on average watch time and sends. Needs: the owner's money and hands.

**4. "No caption may promise a message or a link by message, because nothing sends the reply."**
`.claude/skills/hooksmith/VENDOR.md` rule 2 and `docs/marketing/meta.md`. The premise is checked now
(findings item 6): Meta's API allows one private reply per commenter within 7 days, on Instagram
(`/<PAGE_ID>/messages` with the comment id; permissions `instagram_manage_comments` and `pages_messaging`,
the Human Agent feature, and Advanced Access per the page) and on Facebook (`pages_messaging`). The
store's app deliberately holds no messaging permission, so this is new access and probably App Review.
Also true today: Guy answers comments by hand. 22 of the 50 saves route the viewer through a comment
word; Glowraid routes through the bio. Smallest change: on Reels of one product, "Comment LINK and we
will send it" answered by Guy by hand with that product's eBay link, counted by replies sent and that
listing's outside eBay views in the next 3 days. Needs: the owner's rule for private replies (the vendor
note's own condition), and Guy's time.

**5. "Posts are judged by clicks to eBay."** Charter goal 7's main number. Facebook link clicks read 0
on all 101 posts since 2026-10-16; Instagram bio taps are counted for the account, never a post. So the
number cannot tell a good post from a bad one, and today it decided the channel's cut. What Instagram
distributes on is watch time, sends and saves, and the saves that spread are measured in sends (86.7K,
28.1K, 24K). Smallest change: a post is judged on sends plus saves per 100 reached and on average watch
over length; the channel is judged on outside eBay views on the posted listing in 3 days
(`organic-research-2026-11.md` already proposes this for the 2026-11-15 review). Needs: the goal review.

**6. "The honest content is the content we can make from what we have."** Not a written rule, the
sum of rules 1, 7 and 7c: supplier clips, our drawn cards, the mascot, AI moving a photo. Every carousel
reached 0 to 4; the 2026-10-25 audit found the same opener on 47 of 63 posts. The saves that spread are
one joke, one scene, hand-made (rows 104, 105, 113, 122, 99). Smallest change: fewer posts, each made by
a person with the thing in hand (belief 3), and the machine kept for the eBay work.

**7. "New channels find buyers."** Since 2026-10-24: Etsy (18 listings, 0 sales), the gift page (92
visits, 0 taps), cold emails (9 sent, 0 replies), Pinterest (304 views, 3 clicks), two Meta ad rounds (0
sales so far), Amazon due 2026-11-15. The saves push New in every row (new tools, new formats, new
stores), and every one of them sells New. The 4 sales came from eBay listings. Smallest change: a New
moratorium until one More or Better loop has produced a second sale from a move that can be repeated.
Needs: the 2026-11-15 review.

## What "better" means here
"Better" is a measured step on the thing that already works, on the number that the surface really
reports, at a sample the surface can give in days. It is never a prettier version judged by eye.
| What works | Its leading number today | Better means | Read when |
|---|---|---|---|
| One-product Reels | reach about 110, 3.2 to 5.8 s watched, 0 shares, 2 saves in 14 | the high tier again, watched past 5.8 s, and the first sends (2 or more per 100 reached) | 72 hours after posting |
| The necklace ads | hook 32.1% and 26.0%, hold 7.0% and 15.7%, 18.9 and 39.1 clicks per 100 three-second viewers | hook above 32%, hold above 16%, clicks per 100 viewers above 39, at about 500 impressions | 2 days at 15.81 shekels a day |
| eBay listings in lanes against China sellers | median 9 showings a week after week one; 2.22 a day in CN-twin lanes against 1.20 in US-twin lanes | more showings a week on the same listing after one change; the US-priced skip already built today | weekly, `twin_gap.py` |
| The black card necklace itself | 0 sales, 85.7% seller line | the first sale under $15.88 of ads | the plan's rules |
Not "better": a new caption formula read on 8 carousels, a third design look, a fourth AI model.

## More, Better, New, applied to every line the store runs
Hormozi's order: first More of what works, then Better versions of it, and New only when More and
Better are exhausted. Where each line sits today:
| Line | Has it produced a sale or reach | Its place | What that means this week |
|---|---|---|---|
| eBay listings, daily batch | 4 sales | More, then Better | the $7 floor and the US-priced skip (done today); more cards in CN-twin lanes; the page gaps test |
| One-product Reels | reach 110, 0 sales | Better first | the named-buyer and no-pitch arms already approved for 2026-11-09; add belief 3's real-hands cut when a sample exists |
| Necklace Meta ads | 80 clicks, 0 sales | Better | judge versions on hook and hold every 2 days, the cartoon's body kept, the opening swapped; sales decide at the plan's dates |
| Carousels | 0 to 4 reach | Stop | done today (2 posts a day) |
| Etsy, Pinterest, cold emails, gift page, Amazon | 0 sales | New | hold at the 2026-11-15 review until a More or Better loop pays |
| New tools from the saves (Astra, Starpop, makewinners, Virality Predictor, rea-video, Open Higgsfield, Loopy) | not ours | New | none adopted; each is a tool for a step we have not shown works |

## The fastest honest loop (proposed, needs a yes)
A 2 day cadence, one big variable a round, on the two things that work:
1. **Ads:** every 2 days, read hook, hold and clicks per viewer on both ads (the read above, made a
   command). Keep the body of the better one. Replace only the first 3 seconds and the first line of text
   of the weaker one with a different idea (not a reworded one). The AI label must be re-ticked after any
   creative change (2026-11-07's 7.5 hour gap). This changes the plan's "change nothing before the read",
   so it is the owner's call; the money stays as approved.
2. **Reels:** the 2026-11-09 cuts carry two arms already. Add one real-hands cut per product the day a
   sample arrives. Read at 72 hours on reach tier, average watch and sends. The loser's opening is
   replaced, never its product.
3. **The path from a Reel to its listing:** belief 4, by hand through Guy, measured in 3 days.
4. **Stop rule for the loop itself:** 4 rounds (8 days) with no round beating the last on its leading
   number means the format is exhausted, and the next change is the product or the buyer, not the hook.

## Do not copy
Fake authority figures (rows 84, 100), invented counts ("trusted by 50,000", "chosen by 90,000+"), a
cart timer or "selling out" with no real date, the Daniel Iles post ID trick on an ad whose text must
change (it freezes the copy), the comment-word promise until someone really sends the reply, reposting
another account's video, and any "fake customer" simulation as evidence.
