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

## Added 2026-12-04 (cloud session): try every tool from today's reels, ON THE LAPTOP
The owner, 2026-12-04: "do it for all the reels i've sent because we might have missed something", after the cloud
could not run them. Today's reels and their verdicts are in `docs/instagram-saves.md`, from the section
"Sent in chat 2026-12-04, 12:36 UTC" to the end. Read those first: what was judged is not judged again, only tried.
**Why the laptop:** in the cloud, running downloaded code was refused by the session's safety check, the rival
stores answered a "Verifying your connection" robot check, and web.archive.org reset every connection.
**Rules for every tool below:** read its code before running it; clone into a folder outside the repo; run it
without the store's keys in its environment (never from the repo folder, so `.env` is not picked up); never post,
like, comment, follow or send anything; respect any block or robot check (no disguised browser, no copied login).
Stop and ask the owner before anything that needs their login, a paid key or a payment.
1. **Marketing teardown** (`coreyhaines31/marketingskills`, `skills/reverse-engineer-marketing`; read in the cloud,
   code checked, see `docs/instagram-saves.md`). Free Quick mode on Senior Snout (seniorsnout.com), then Landscape
   mode: `node <skill>/scripts/teardown.mjs compare seniorsnout.com shopramply.com urbantailco.com --you
   upagaindogs.pages.dev`; plus `shopify`, `stack --months 24`, `history` on each product page. Rivals and prices
   already known: `research/findings/2026-12-01-q-0168.md` and `q-0173.md`. Output in a scratch folder; write
   the findings as a research finding. No paid traffic source is held: say what the timing step could not do.
2. **Trial Reel Lab** (`corbinsylk/trial-reel-lab`, code read in the cloud, safe: Python and ffmpeg). Run it on one
   Up Again film (for example `brand/reels/up-again/still-jumps.mp4`) to see the five versions and captions. Do not
   post: Trial Reels need 200 followers (`experts/04_platforms/METHOD.md`), and three of its five versions are near
   copies.
3. **IG Audit** (`corbinsylk/ig-audit`, not read yet). Read how it gets Instagram data first; run it on @upagaindogs
   only if it uses public data or the API key the store already holds, never a copied login.
4. **Post-mortem and Viral Radar** (corbinsylk; repository names not known). Look on github.com/corbinsylk; if they
   are not public, tell the owner they come only by commenting "IG" on the reel, which is the owner's choice.
5. **Last 30 Days** (`mvanhorn/last30days-skill`, judged C on 2026-12-03). Run only the parts that need no key or
   login (YouTube, the open web) on "dog stairs for old dogs"; skip Reddit and X.
6. **Not tried, on purpose:** Agent Reach (its Reddit route is a browser built to pass robot checks, row 9). The
   Notion guide's Part 4 (the framework prompt) is behind Notion's sign up: the owner can open it signed in.
The other two reels of the day (caption selling, pricing) name no tool: their ideas are already recorded (the
caption test `up-again-caption-answer-2026-12` in `product data/brand_ab.json`, the bigger bundle held behind the
price test). **Done when:** each item above is tried or its stop is written, in one line each, under the matching
row of `docs/instagram-saves.md`, and the owner is told in a few plain lines what was new.

## Added 2026-11-30 (laptop session, late): the scent blanket, two offers drafted
- **Latest:** the puppy work moved from the heartbeat toy (too loud, cheap copies at $17 to $22) to the litter
  scent blanket (q-0155, q-0156). `docs/scent-blanket-offers-draft-2026-11-30.md` holds two offers: for the
  breeder (buys per litter) and for the new owner. Drafts only; the owner has not judged them yet.
- **Next, if the owner agrees:** find a blanket of the right size and stitching from the supplier's own buyer
  reviews and photos (the feedback page works from the owner's Chrome), then the owner sets prices.

## Added 2026-11-30 (laptop session, to the end of the day): two offers drafted, waiting for the owner's judgment
On branch `claude/cranky-lichterman-96f395` (the cloud branch merged in), committed, not pushed, not on master.
- **Where it ended:** `docs/two-offers-draft-2026-11-30.md`, two offers side by side: Night One (a heartbeat toy
  for a new puppy's first nights) and His Own Two Feet (the toenail clipper bought by his wife or their child).
  Drafts only. The owner said "Can we try both?", "yes" to drafting, then "Yes, both good" on the wording.
  The guides and the units' real specs: `docs/two-offers-guides-draft-2026-11-30.md` (the AKC's plush toy
  warning changes Offer 1; the clipper unit is branded OLOEY and gives no size).
- **What the owner wants, in their words:** `docs/owner-decisions.md`, the entries of 2026-11-30 night: an edge
  only they have that stops price comparing, a less crowded arena, the narrowing on angle and offer rather than
  product; start organically and put ad money only behind what proved itself (not "no ads").
- **The day's findings, in order:** q-0145 (the clipper read on the laptop), q-0146 (unpaid clipper films are
  small), q-0148 (a wide board of 14 problems), q-0149 (deep read of five), q-0150 and q-0151 (products for the
  family carer of a person with memory loss fail on supplier cost), q-0152 (eight boxes; the knife sharpener
  leads), q-0153 (a wider hunt finds nothing better), q-0154 (the narrow groups). q-0147 is open.
- **Before either offer may be used:** see a real unit of each (the puppy toy's heart closure and plush; the
  clipper's size and box); write the Night One plan and the first cut guide from sources a professional would
  stand behind; read the clipper's supplier spec. Buying a unit is the owner's call.
- **Refused on this laptop, do not retry:** TikTok Shop US listings, Reddit in Claude in Chrome, FastMoss and
  Kalodata totals. TikTok's ordinary search, Amazon, the Ad Library, YouTube and the AliExpress API work. The
  API keys live in the main checkout's `.env`; a worktree session has to load them from there.
- **How to work with this owner now:** short plain answers, one question at a time, say back what a short
  instruction is taken to mean before building on it. Nothing live was changed all day.

## Added 2026-11-30 (cloud session): the offer research; the laptop reads what the cloud could not
On branch `claude/loving-euler-k9q8jk` until the owner says to move it to master: fetch that branch first.
- **Where the owner stands (docs/owner-decisions.md, the three entries of 2026-11-30):** asked for "a more valuable
  offer" for the mask, then stopped the guessing ("why are we guessing an offer instead of building one based off
  the actual pain points of my target audience?"). The research that followed found no measured problem behind
  the mask, a $13 impulse market past its peak, and $109.61 of ads with 0 payments on the mask page. The mask
  stays on eBay; nobody has said to stop the brand's posting. The owner then chose "2": a common product with an
  offer only we have. Said "No" to a custom mask sample: do not raise it again.
- **The candidate:** the toenail clipper for older people, the one of three hunt products where buyers name a real
  problem (`research/findings/2026-11-30-q-0143.md`, `q-0144.md`). Two buyers feel it: the older person, and the
  grown child or spouse who must do the cutting. **Not yet answered by the owner: which of the two to build for.**
- **Everything read today:** findings q-0136 to q-0144 in `research/findings/`; data in
  `product data/mask_us_reviews.json`, `mask_tiktok_listings.json`, `three_products_tiktok.json`.
- **What the cloud could not read, for the laptop's signed-in Chrome** (the owner asked whether the laptop gives
  more accurate data; the laptop does not offer its folders to cloud sessions, so this needs a session on it):
  Meta's Ad Library for the clipper (who advertises today, how many ads, since when, to whom they speak); the
  full review lists on TikTok Shop (the cloud saw each listing's newest 5); Reddit (caregivers' and older
  people's own words); the creators' films on the top TikTok Shop listing; sales over time (FastMoss, Google
  Trends); the brands' own pages (truviona.com answered 403). Amazon only if it opens with no refusal.
- **How to work with this owner now:** short plain answers, one question at the end, no option lists; say what
  is measured and what is a guess; do not build or change anything, the owner said "We keep researching".

## Added 2026-11-25 (cloud session): queue batch 24 for the voice rule test (needs this laptop)
- **The owner's words:** "Do both, you have my yes" (the 11 batch 24 rough cuts, and caption lines by the new voice
  rule). The rule: `experts/brands/old-man-winter/voice.md`. The test: `voice-rule-2026-11` in
  `product data/brand_ab.json`. The yes is written in each piece's `6-yes.md`.
- **Do on the laptop (the films are only here):** calendar `copy-stoppers-batch` (copy the 11 into
  `brand/reels/old-man-winter/films/`, queue them in the test's order, captions, self test, deploy the films folder,
  commit to master, TikTok in the same order), then `voice-rule-test` (brief 2 more rule films for the owner's yes).
- **Already done in the cloud:** the 50 queued captions open on a voice line (`brand_post.VOICE_LINES`, the 11 test
  films' lines too); the owner set Instagram's instant reply (calendar `ig-instant-reply-check`).

## Added 2026-11-18 (evening, local session): the owner chose BOTH ways; the $25 ad is ON
- **The ad:** campaign 120252338503830383 (ad 120252338504590383), the approved film, run as Old Man Winter
  Co., 79.07 shekels ($25.00) for the whole run, 2026-11-19 17:00 UTC to 2026-11-22 17:00 UTC, clicks goal, US
  men 35 to 64, link tagged meta-film. Spec: `reels/ads/balaclava-3pack/meta_spec_new_page.json`. The owner
  switched it on at about 17:06 UTC on 2026-11-18 (in Meta's review then); it starts by itself at the start time. The charter's META_AD still reads never, with this one ad as the only
  exception; take the exception out when the run ends. Daily read: calendar `mask-new-page-ad-read`.
- **Do not let the owner claim the ad account into the oldmanwinterco business portfolio:** Meta's screen says
  it is permanent, and it is not needed (Meta accepted the brand Page from the ad account as it is).
- **TikTok and YouTube Shorts:** wait for the owner to open the two accounts and connect them in Metricool
  (Pinterest only there on 2026-11-18). Calendar `tiktok-shorts-accounts`.
- **Corrected the same night:** an earlier note here said the mask page sends Meta's tracker page views only.
  Wrong (a search that missed the lines). The page sends InitiateCheckout when PayPal's buttons open an order
  (`index.html`, `started()`), and `thanks.html` sends Purchase; Meta's own count shows InitiateCheckout
  arriving since 2026-11-13. So an ad on the Sales goal needs no page change, only the owner's yes.
- The question in the section below is answered ("Both").

## Added 2026-11-18 (evening): the owner's one job now is TRAFFIC TO THE MASK PAGE
- **The owner, word for word:** "now we are only focusing on traffic to the mask page". Leave the other upkeep
  alone unless it threatens an order. The owner then asked to continue in a local session.
- **The question left open, not yet answered:** which way to get visitors. Offered: (1) lift the rule of
  2026-11-15 (no new paid ad until one real payment) for ONE small Meta test, $25, the moustache ad, to the new
  page; (2) post the 41 finished films on TikTok and YouTube Shorts as well; (3) both. Paying for an ad and
  opening accounts are the owner's. The owner declined a check of which social accounts are connected in vidIQ:
  do not run it again unasked.
- **The mask page today (all on master, live deployment d898b6df):** opens on One Mask, $18.00, moustache face;
  the buyers' photos second; ends on the refund; a full screen picture viewer (swipe, pinch, arrows, small
  pictures); a 220 px tile for each face, the 5 pack on two rows; the brand name links to the page. The owner:
  "looks good". Records: `docs/owner-decisions.md`, the entries of 2026-11-18.
- **The checkout is PROVEN:** a test payment by the owner's partner, $18.00 by card with no PayPal account,
  seller shown as Wavebreak8, $16.93 refunded. It was a test, not a sale.
- **Why the page was changed:** the funnel of 2026-11-13 to 2026-11-16 read 11,635 impressions, 999 clicks,
  1,083 visits, 4 to 8 buy taps, 0 payments. Nobody has yet seen the new page in numbers: about 16 to 37
  visits a day come without ads, and the four brand Reels have 145 to 195 views each.
- **Also done 2026-11-18:** fishing pliers now bought from their backups; charter SUPPLIER_SWAP widened
  (`backups.py auto --seen`). The owner wrote to Mark Builds Brands on Instagram and waits for a reply.
- **Seen, not acted on:** angel-wing-figurine-white and peacock-figurine-metal read 0 spare days (supplier 12 to
  13 days) in `suppliers.py --live` on 2026-11-18.
- **On the laptop:** 109 loose files from other sessions sit in a git stash (owner "Set them aside");
  `git stash pop` brings them back.

## Added 2026-11-17: the mask page's new checkout is LIVE; it waits for the owner's one test payment
- **Live since 2026-11-17 about 09:55 UTC, deployment 56a67942** (owner "Deploy the website with the express
  checkout", then "You may copy it" for the two PayPal values). Record: `docs/owner-decisions.md`, last entry.
- **Where it lives:** `cloudflare/pages/functions/pay.js`, its test `node cloudflare/pages/tests/pay.test.mjs`,
  the page lines marked NEW CHECKOUT in `cloudflare/pages/public/masks/index.html`.
- **Checked live at phone width:** PayPal's buttons under the pack tiles, the pack and price line, the red
  button gone, the old button back when PayPal's script is blocked. No payment and no order was made.
- **Owed by the owner (calendar `first-payment-checkout`):** one $18.00 payment and refund, and three answers:
  card button, seller name, thank-you page. Then `python gift_counts.py` should show "paid masks-1: 1".
- **Later the same day, deployment b36d4380 (owner "yes both"):** a swipe hint on the top pictures (a "1 / 4"
  label and dots) and one height for every pack so the buttons no longer move. The owner's "create your own
  pack" idea is on HOLD (owner "Hold it for now, actually"): do not raise it.
- **On master since 2026-11-17 about 15:15 UTC (owner "yes, put it on master").** Before that a carousel
  deploy from master had put the old page back from 11:13 to about 13:33 UTC (put back, deployment a3a5e19c).
  The lesson: a live page change must reach master the same day, or the next whole-site deploy undoes it.
- **Open with the owner:** PayPal drew a third button, "Pay Later", that the owner had not been shown.
- **Undo:** the two page fixes: roll back to 56a67942. The checkout: roll back to 8ce323e2.

## Added 2026-11-16, evening: the first stranger's payment is the one job (owner "Yes")
Read `docs/first-payment-2026-11-16.md` before anything else about the mask page.
- **Found:** the mask page's buy button opens a PayPal screen headed "Log in to your PayPal account", with the
  owner's personal email address and, as read from Israel, no card button. 15 buy taps, 0 payments, 2026-11-14
  to 2026-11-16. The Reel stores read take the card on their own site.
- **Drafted, not live (moved on 2026-11-17, see the section above):** a new checkout, then in `brand/drafts/old-man-winter/checkout/` (PayPal's buttons on our
  page, the card form included; the function passes its test; no payment has gone through it). It waits for
  the owner's PayPal Business account: calendar `first-payment-checkout`, re-asked every two days.
- **LIVE the same evening (owner "Yes publish it"):** the mask page opens on four worn pictures to swipe,
  deployment 8ce323e2, about 19:29 UTC. Its read: calendar `mask-first-picture-read` (2026-11-23).
- **Parked that evening:** ten calendar entries closed, eleven moved to 2026-12-03; the list is in the record.
  Test t5 is closed unread (owner "Skip t5"): it holds no listing any more, and the lines below that say it
  holds 64 listings to 2026-11-30 are history.
- The Reels post by themselves, 2 a day (`brand_post.py`); the first one had 19 views that evening.

## Added 2026-11-16: the Reel machine's batch 6 (22 mask films from the store's own footage) waits for the owner
Read `docs/reel-machine.md`, "Where it stands" and "Batch 6". The owner's push of 2026-11-15, evening ("make it
produce 100 more times better videos ... Hold nothing back") ended in this:
- **The store now makes its own footage, free.** The owner's Gemini (Plus plan, signed in in Chrome) draws our
  exact mask faces from the listing photo and sets the picture moving with sound; Google Vids does the same on
  an allowance of its own. Nine clips, eleven scenes; every picture and clip, with what was dropped and why, is
  in `brand/reels/old-man-winter/shots.md`. Limits met: Gemini gives two clips and a handful of pictures every
  five hours (leave the owner a tenth); Vids stopped after six clips with no date; neither will move a picture
  that shows a bare face; one clip of nine moved the printed mouth, which is why every clip's faces are now
  looked at close up before a film is cut (`machine.py look <clip> 4 x y w h`).
- **22 films, 4.3 to 8.6 seconds**, two characters (Old Man Winter the grumpy local; the buddy in the grin), each
  film one joke a skier knows, each passing the tool's check for picture and sound, each watched frame by frame,
  each read once by a fresh reader. The readers' words changed most of them; their scores sat where they always
  sit and rank nothing. The 27 older films were rendered again, so all 49 pass the same check, and the six batch sheets were rebuilt.
- **No multiple was measured and none is claimed.** Views come only from posting, and nothing is posted.
- **Waiting on the owner, one decision:** which films to post on @oldmanwinterco, or a standing yes for a number
  a day. Claude's pick of six: `forty-years`, `senior`, `crew-order`, `act-normal`, `apres-sip`, `sick-day`. The
  six from batch 5 sent on 2026-11-15 were never answered. Calendar: `reel-machine-batch1-owner`.
- **Owner-only, each one click or sign-in, none needed for the next batch:** Flow's privacy window, AI Studio's
  "Acknowledge", sign-ins to Meta AI and Bing's creator.
- **HyperFrames** (from the owner's slides) was tested as a layer of moving words and not adopted; why, and the
  two fixes it needs on this computer, are in `docs/reel-machine.md`. Nothing of it is left installed.
- **Next batch, when asked:** the eleven written lines not built yet each name the shot they need
  (`docs/reel-machine.md`, "The lines"); make those shots in Vids first, then Gemini. The requests for every
  shot, the order to make them in and a draft recipe for each line (the eleven and ten more) were written on
  2026-11-16 in `brand/reels/old-man-winter/shots.md`, "Next run, written and not made". Nothing there is made.

## Added 2026-11-15, afternoon: the decision page is out and waits for one reply
https://claude.ai/artifact/5Ww7XHJezMrfErDPzW5mfV holds the day's results and eight decisions, each with Claude's
advice: no new paid ad until one payment comes through, the eBay warehouse question, the US stock gate, the
wavebreak8 posts and their clicks target, closing the buyer words test, one bracelet post in place of three, parking
the sharpener and the clipper, and the 30 charter reviews. **The owner answered "All 8" (about 15:00 UTC)** and all
eight are carried out and recorded (`docs/owner-decisions.md`, last entry): the charter is changed, the test is closed,
post 205 (the bracelet) is set for 2026-11-19, MEDIA runs auto to 2026-12-15. Still the owner's: sending eBay the question.
Not on it: the old kits question, the store flow page's refresh, and four reads due that day (calendar).
The owner's phone read of PayPal (a US VPN, one load) showed the card button under a "log in" heading, with the
owner's personal email as the seller; the owner said "Leave as is" for the page line (calendar `paypal-first-screen`).

## Added 2026-11-15: a Black Friday sale is built and waits for the owner
Read `docs/owner-decisions.md`, "2026-11-15: a Black Friday sale". Friday 2026-11-27 to Monday 2026-11-30: the
mask page's packs 20% off, the necklace page $24.99, six eBay listings 15% lower (a plain lower price: eBay's sale
badge and coupons need a paid Store plan). Nothing is live. Six PRICING cards for 2026-11-27 are proposed, not
approved. Both pages carry a dated sale block that does nothing until the owner's three PayPal buttons exist and
their ids are filled in. The steps are in the calendar under `black-friday-`: the restore cards (2026-11-17), the
buttons (2026-11-20), the start check (2026-11-27), the end check (2026-12-01).
The six cuts are approved (owner "Yes, all six"). A Black Friday ad for the mask page is BUILT PAUSED (owner "Yes,
build paused"): campaign 120252279170980383, the film with sale words, $35.00 for the whole run, on the Sales goal.
It must stay off until the mask page shows the sale; the owner switches it on (calendar `black-friday-ad`).
**ON HOLD since 2026-11-15 (owner: "Hold on that. I decided to become osek patur."):** do not ask for the PayPal
buttons, deploy nothing, leave the ad paused. Later the same hour the owner lifted the hold for the MASK PAGE buttons only ("in the meantime let's get the buttons down
for the mask page"): the owner makes two sale buttons and pastes the codes; the necklace button and the ad switch stay held.
The mask page is DEPLOYED with its two sale buttons (2026-11-15 08:46 UTC, deployment 50ddb27d, owner "Deploy now"): it shows the
sale by itself from 2026-11-27 05:00 UTC to 2026-12-01 10:00 UTC. PayPal sometimes shows a card buyer "Create an Account" (calendar
`paypal-first-screen`).
**The mask page's sale now starts Monday 2026-11-16 05:00 UTC** (owner "yes, monday"; deployment 169e11fd; calendar
`mask-early-sale`): check it shows, then read it daily to 2026-11-18. The eBay cuts stay on 2026-11-27.
The six eBay cuts are NOT held (owner "Keep eBay cuts", the same hour): they run on 2026-11-27 with the daily routine.

## Added 2026-11-14: a product hunt Mark's way, and a free trial the owner is weighing
Read `docs/product-hunt-2026-11-14.md`.
- **Found:** two products with advertisers behind them and a supplier cost that clears $30 and 3 times: a rolling
  knife sharpener (Hatori, about 360 ads, $79.95; sets land at $13.32 to $15.74) and a toenail clipper for
  seniors (Truviona, about 88 ads, $39.99 for one or two; $3.82 to $8.49 landed a piece). Neither is proven
  for us. Nothing built, nothing proposed as a card.
- **Open before either goes further:** shop prices elsewhere, a photo match with the supplier's item, and for
  the sharpener any patent or design right. 8 of his 20 searches are not run.
- **Neither is a passionate market (owner asked).** A second pass from keen crowds (12 searched, about 13 listed
  and not searched) found woodworkers: two brands in Mark's range (Fivalo about 240 ads since Sep 2024, Bevis
  about 110), each a shelf of small tools under one name. Single pieces from AliExpress fail the $30 line; the
  miter saw protractor is $2.61 short and passes as a 2 pack. Nothing found has pain, passion, proof and margin
  together.
- **Third pass, 13 more crowds (owner "search the other 13"):** one find with crowd, pain, advertiser and margin
  on paper, a neck light sold to knitters (Lumos, ads since January 2024, about 75 ads, $54.95; $12.51 landed,
  $42.44 between, 4.39 times). Weak point: Amazon sells the kind at about $20 to $30. The owner also said a gap
  a little under $30 is fine ("29.19 is close enough"); the stair tread tool still fails 3 times cost (1.95).
- **The owner's brand idea became an order the same evening:** a brand, an Instagram account and a page for the
  knitting light, the masks and the daughter necklace, with Higgsfield pictures. Drafted, nothing live:
  `docs/brands-2026-11-14.md` (the three kits, Claude's name picks Evening Stitch Co., Old Man Winter Co. and
  Signed, Love Dad, the picture list, what only the owner can do) and `brand/drafts/evening-stitch/index.html`
  (the light's page, real buyer numbers, no pictures, no PayPal button; preview with the `brand-drafts`
  server). Waiting on the owner: the names, the three Instagram accounts (the owner opens them), the light's
  price and PayPal button. The owner approved the three names the same evening ("Yes, those three"). Made since: three AI
  pictures for the light's page and the Evening Stitch profile picture on Higgsfield (3 of the account's 10
  credits, no money; the 72 hour trial did not look started), two profile pictures made locally
  (`brand/avatars/`), and the mask page, which is LIVE under the name Old Man Winter Co. since 2026-11-14 about
  16:39 UTC (owner "Yes, publish it"; its Christmas line still says December 2 while the rule reads December 4,
  the owner's call). The owner opened the three Instagram accounts the same evening; each has its
  display name, picture and bio, no link in the bio, and is not linked to any posting tool. The owner chose
  posting through Chrome and approved nine first posts (`brand/posts/first-posts-2026-11-14.md`): all nine
  are live, three on each account (Chrome's Instagram is signed in to the three accounts and to wavebreak8; the
  account switcher is on the home page, top left). To post: the create link, the newest file input, crop, two
  "next", the caption, the AI switch for an AI picture, share. A file must be under 10 MB. Later the same
  evening: the mask film went up as a Reel on @oldmanwinterco; bio links cannot be set from a computer (the
  phone app only, the owner's); @signedlovedad dropped out of Chrome's switcher; nine word tiles are drafted
  and wait for the owner's eye (`brand/posts/tiles-sheet.jpg`). The light's page is still a draft. The necklace page is not to change before the
  2026-11-16 read.
- **The trial:** Higgsfield showed the owner 72 hours of unlimited pictures and clips for $0, then $79 for the
  first month and $129 a month after. Not started. Claude's advice: a shot list first, the trial second, and
  the owner cancels; a cancel-by time goes in the calendar the minute it starts.
- **Instagram as income (owner asked, late evening; second version after "not good enough, go all out"):**
  `docs/instagram-income-plan-2026-11-14.md`. The finding that matters: every ad runs on the Traffic goal and
  the mask page's first buy button is 68 in 100 of the way down, so on 2026-11-14 the mask ads sent 298
  visits and 5 reached the button. The plan: first screen offer and a buy bar, the next ad on the Sales goal,
  then Reels. Nothing is approved: each page change, ad and post is its own yes.
- **Three Reels, studied before built (owner: the first films "feel like slop", then "Yes, go" to a night's
  work):** `docs/reel-study-2026-11-14.md` is the whole record. Glowraid's Reel from the owner's saves was
  watched frame by frame and its shape copied ("The problem", "Vs...", "The solution"); the neck light
  brand's top 12 ads all open on a real knitter; Mixkit's video licence forbids business use, Pexels' allows
  it; Higgsfield's 7 credits are spent (0 left). Openings were picked by two rounds of cold reads. First
  choices, none posted: `brand/reels/evening-stitch/every-knitter-G.mp4`,
  `brand/reels/old-man-winter/ski-trip-G.mp4`, `brand/reels/signed-love-dad/already-written-F.mp4` (second
  choices beside them). Tools: `brand/reels/studio.py` and one `reel_*.py` per brand. The sound is unheard by
  Claude. The knitter and the six skiers are AI-made, so those posts need Instagram's AI label.
  **The masks Reel is posted** on @oldmanwinterco (about 21:32 UTC, https://www.instagram.com/reel/DfvLbZGMqyU/, owner "Masks first"
  then "Yes, post it"); its 72 hour read is in the calendar (`mask-reel-72h-read`). **The necklace Reel is
  posted** on @signedlovedad (about 21:38 UTC, https://www.instagram.com/reel/DfvMMaWM7N5/, AI label off because nothing in it is
  AI-made; read due `necklace-reel-72h-read`). The knitting Reel waits for a yes, and its page is not live.
- **After the two posts the owner said "It certainly did not take you all night" (true: 45 minutes).** The
  skipped study was then done (same file, "The second pass"): the 12 most seen ads for this very mask are all
  real phone footage with one line held on screen ("Send this to your ski buddy"); the most seen card necklace
  ad opens on a daughter in tears. Two new cuts were built and rebuilt (`brand/reels/old-man-winter/send-this.mp4`,
  `brand/reels/signed-love-dad/read-it-out-loud.mp4`, neither posted). Twelve fresh readers scored whole films:
  masks about 5 of 10, necklace 3 to 4, and two rebuilds did not move the scores. The ceiling is the footage.
  A shot list for real footage is in the study file; buying samples is the owner's call.
- **2026-11-15, the Reel machine (owner: "find a way to make it repeatable ... a lot of videos ... not slop"):**
  `docs/reel-machine.md` is the method, the bar and the record; `brand/reels/machine.py` is the tool (scenes, films,
  check, read, selftest). How it came about: the owner asked for Simonas Diponas's "unlimited UGC" method (it is his
  own paid tools: UGCdrop clips, VidCloner face swaps, Tikomate accounts; none free, two of them not for this store),
  then for a free way to better content. Read that day: 155 posts for 4,677 views; the 25 Reels brought 3,088 of
  them. A search of 56 AliExpress listings of the masks found 4 seller films with moving footage. A first cut from
  them drew the owner's "why it feels such low quality?" (a 720 wide source enlarged 2.3 times) and "there are
  blips" (a frame repeated after a cut, a tenth of a second of the wrong shot). Both are now caught by
  `studio.check` before anyone looks. Looking at the seller films at full size against real buyers' photos then
  dropped most of them: their moustache face has a cigarette, ours has none. What is left is 8 scenes (5 from the
  owner's approved film, 3 seller shots of the toothless grin, sharpened once by a free model) and 8 films of 7 to
  12 seconds, one idea each, cut on the beat, each ending on two real buyers' photos and the owner's approved
  ending (the three real masks).
  Fresh readers (AI, one a film, two rounds of eight) scored them 6.1 to stop, 5.3 to watch and 4.9 to send, of
  10: no better than the films of 2026-11-14, and every reader names the AI look. Best by readers: not-his-face,
  send-this-mask, spot, dont-buy. A second version added two real buyers' photos before every ending; the scores
  moved a third of a point, inside the noise. The ceiling is still the footage.
  **Later the same day** (owner: "Make the machine produce videos that are 100 times better", then "Don't stop
  until it's actually 100 times better"): four more batches, so 27 films and 37 scenes in all, every film passing
  the tool's check. Batch 2 is five skier jokes set in a white band above the picture; batch 3 is nothing but real
  buyers' photos; batch 4 is a gift story and friends laughing, from four more seller films; batch 5 opens two
  films on real chairlift video (a stock clip already on disk), shows the mask unpacked in a hand, and shows the
  goggles lifted so it is plainly a mask. All 24 seller films found were looked at: one holds real video, the
  rest are AI-made, show other faces, or carry another company's name.
  **What "100 times" came to:** it cannot be shown on this computer. 36 fresh readers scored the films 3 to 7 of
  10 whatever was changed (batch 5 reads best: 5.8 to watch and 5.5 to send on average, `pov-wife` 7 to send), and two readers given the store's most watched Reel (post 204) scored it 6, 5, 6 and
  5, 4, 4: the same as everything else, and 2 points apart from each other. So reader scores cannot rank films.
  Only posting can, and the store's Reels would have to go from about 120 views to 12,000. Free levers checked
  and closed that day: Higgsfield has 0 credits and its trial ends 2026-11-17; no TikTok account is connected
  (its publish window is the one place a trending licensed sound could be added); Metricool has Pinterest only.
  Each of those is the owner's step.
  **The owner's answer the same evening:** "make it produce 100 more times better videos. I'm expecting 10000x
  results. If you need to download an editing software, materials, or anything else you might need, you're
  allowed to. Just use computer use. ... Hold nothing back. Let it take as long as needed." So free software and
  free materials for the Reels may be downloaded, each licence written down. Paying, accepting terms, opening
  accounts and typing passwords stay the owner's. A fresh session was started for this push the same evening.
  What it starts from: this computer has a GeForce GTX 1050 Ti with 4 GB (too small to make video with open
  models, enough to sharpen and smooth footage many times faster than the processor does), 16 GB of memory and
  17.3 GB of free disk, so downloads must stay small. The six films sent to the owner for a first posting
  (`pov-wife`, `guess-age`, `singles-wave`, `last-run`, `not-his-face`, `spot`) have no answer yet.
  **Nothing is posted.** The films wait for the owner's eye on `brand/reels/old-man-winter/batch-1-sheet.jpg` to
  `batch-5-sheet.jpg`; a post
  goes through Chrome on @oldmanwinterco with Instagram's AI label on, captions in the tool (`caption_of`). The
  sound is unheard by Claude. A trending song cannot go in the file; Metricool can attach Instagram's own sounds
  and schedule posts, but only Pinterest is connected there, so that is the owner's step if wanted.
  Also read the same day, for the calendar's `balaclava-3pack-reel-72h`: post 204 (the 3 pack film) at 72 hours
  has 286 Instagram views, reach 224, 9.5 s watched on average of 20.3, 4 likes, 1 send, 1 comment with no
  readable text, and 232 Facebook plays; posts 200 and 201 (mop holder, closet hanger) have about 120 views and
  3.3 to 3.6 s watched. The $35 ad that entry names was not built: the month stands at minus $200.74.
- **2026-11-15: the owner answered "No samples".** No third rebuild of the Reels. The mask page's first screen
  was drafted instead (plan Part 1) and went LIVE on the owner's "Yes", Sun, 15 Nov 2026 07:42:43 UTC, deployment 843dcc7d
  (`docs/owner-decisions.md`; before and after in `docs/mask-first-screen-draft-2026-11-15.jpg`). The offer (pack
  picture, picker, button, refund line) opens the page, the story follows word for word, and the bottom bar buys
  the picked pack once the main button is out of sight. The page no longer sends the "offer" count: the gauge is
  buy taps for each 100 ad visitors, read before and after that time apart (before: 0 of 188 on 2026-11-15 up to
  07:51 UTC). The mask ads run to 2026-11-18 17:00 UTC. Open: the next ad on the Sales goal; what PayPal's
  first screen shows a US buyer (12 buy taps and 0 payments on the two pages since 2026-11-12); December 2
  against December 5 on the page's Christmas line.
- **The same morning:** the owner answered "No PayPal notice" (0 sales), and the necklace still "100 reviews" was
  paused by the agreed rule (its click cost over twice the best one's), 07:31 UTC.
- **One leftover in the old research:** the To My Son cross necklace (card 22ee1362, voided 2026-10-19 only for
  the daily cap).

## Added 2026-11-12, late evening: the balaclava 3 pack ad plan changed (nothing built yet)
Read `docs/owner-decisions.md`, "2026-11-12, 21:44 UTC", and calendar `balaclava-3pack-meta-ad-build`.
- **Agreed:** one Meta campaign, three ads (the approved film and two stills), all opening a NEW own page for
  the 3 pack with a PayPal button, $50 an ad, $150 in all; plus an eBay click ad on the 3 pack that the owner
  sets up in Seller Hub (stop line $11.82 spent with no sale). The $35 Meta ad to the eBay listing is dropped.
- **Settled by the owner the same evening:** the page sells a single mask, the 3 pack at $39.99 and a 5 pack;
  $10 an ad a day for 5 days; buyer photos from the supplier's reviews on the page; Meta's tracker on the page.
- **Also settled:** the 5 pack is $59.99; a single mask's buyer picks the face.
- **THE MASK PAGE IS LIVE** since 2026-11-12 23:23 UTC: wavebreak8.pages.dev/masks (deployment 0b48b018), with
  its thank-you page, the privacy section that names Meta's tracker (pixel 1117156737882380) and the owner's three
  PayPal buttons. Sells one mask $18.00 (the buyer picks the face), the 3 pack $39.99, a 5 pack $59.99. Its record:
  `product data/own_page_masks.json`. Weekly check: calendar `mask-page-publish-checks`.
- **Necklace page, new look: LIVE** since 2026-11-13 09:55 UTC (owner "Live the necklace page", deployment
  40b2d196), in the mask page's design. The four still ads were on day 2, so test `own-page-stills-2026-11` is
  read before and after that time apart. Weekly check: calendar `own-page-publish-checks`.
- **Open with the owner:** one test payment (does the receipt name the face, does the buyer land on the thank-you
  page, does the tracker count it); then the META_AD dial change, a start date, and the build of the campaign in
  `reels/ads/balaclava-3pack/meta_spec_page.json` (film, still 1 three faces, still 3 article), PAUSED.
  `meta_ad.build` must first learn a link of its own for each ad. The eBay click ad on the 3 pack is the owner's
  to set up, no sooner than the 2026-11-15 read.
- **Found:** the one rival still running 7 days or more is Coparim Gift's grid of selfies in the masks (since
  2026-10-12).

## Added 2026-11-12 (cloud session): Mark's method against ours, and an own page test for the necklace
Read `docs/mark-gaps-2026-11-12.md` first, then `docs/necklace-page-gap-2026-11-12.md`,
`docs/own-page-test-plan-2026-11-12.md` and `docs/own-page-mark-process-2026-11-12.md`.
- **Found:** the necklace ads brought 513 outside visits and 0 sales (2026-11-07 to 11); 16 eBay rivals beat our
  page on price, seller score and delivery at once. Claude's advice: no more paid clicks to eBay listings, the 3
  pack ad included, until the 2026-11-15 read.
- **Done live:** the 3 pack's description and two pictures now say eye opening (owner "yes 7cca2946", "I allow
  it"). The single grin mask waits for test t5 (calendar `grin-mask-eye-wording`).
- **Built:** `python meta_ad.py margin <key>` (printed by every ad build) and `python meta_post.py comments`
  (daily, calendar `comments-daily-read`; 0 comments in 30 days on 2026-11-12).
- **The own page test (owner "Let's proceed anyway", `docs/owner-decisions.md`):** a draft page is in
  `cloudflare/pages/public/daughter/` (NOT deployed; its button holds the placeholder PAYPAL_LINK_NEEDED). The
  owner wants it built by Mark's written process, which makes it two pages: a five point warm-up page, then
  this offer page. Waiting on the owner: the angle and first half of the warm-up page, and what PayPal shows at
  paypal.com/buttons on the personal account.
- **What a session ON THE OWNER'S COMPUTER can do that the cloud one could not** (owner asked, 2026-11-12):
  1. Read Mark's lander video in the built-in browser's transcript panel (youtube.com/watch?v=r3Ozh7EtoEw; the
     cloud got 429 and 302) and check the two page plan against it. Also the research video
     youtube.com/watch?v=1KrsOagtWgM.
  2. Open the necklace listing (ebay.com/itm/960165860072) signed out, at phone width, and record what a visitor
     from an ad sees: the seller line, the dates, and whether rival items show on the page (the cloud got 403).
  3. Meta's Ad Library: find a long-running "listicle" page for a gift, as his step 2 asks, and the pages the
     necklace advertisers send people to.
  4. With the owner present and signed in: look at what PayPal offers (paypal.com/buttons, then paypal.me). Read
     the screen to the owner; never upgrade the account, enter a registration number or accept terms.
  5. CJdropshipping's site, signed in: search US stock for the daughter necklace (the API answers "access
     disabled"; switching it back on is the owner's, My CJ, Authorization, API).
- **Still the owner's, on any machine:** the question to eBay (984 characters, in
  `docs/necklace-page-gap-2026-11-12.md` section 4) and the question to Payoneer (`docs/shop.md`, last section).
- The branch `claude/gallant-goodall-tmbtg4` holds nothing master lacks (compared 2026-11-12: 0 commits apart).

## Added 2026-11-12, later (on the owner's computer): the five jobs above, three done
- **1, done:** both of Mark's videos read in full. The lander video: `docs/own-page-mark-process-2026-11-12.md`,
  last section. The research video: `docs/mark-gaps-2026-11-12.md`, section 8.
- **3, done:** Meta's Ad Library read signed out. Every long-running "To My Daughter" advertiser found sends
  people straight to a product page; no warm-up page for a gift was found in four searches. One of them
  (bencartz.com, ad since 2025-08-12) sells the set at $29.99, so the "about $25 under" line was taken out of
  the offer brief.
- **2, not done:** eBay refused the built-in browser too (robot check, then 403). Not worked around. The owner
  can send a phone screenshot of ebay.com/itm/960165860072 from a private window.
- **4 and 5, not done:** PayPal and CJdropshipping need the owner signed in and present.
- **Waiting on the owner from this session:**
  TEST PAYMENT DONE AND REFUNDED by the owner (evening): the button takes a guest card payment and the address. The
     seller's side (held or completed, fee, address shown) was NOT read; ask for that page from PayPal Activity.
  DATES MOVED (17:42 UTC, owner "Skip, start the ads"): the four ads now run 2026-11-12 18:00 UTC to 2026-11-16 18:00
     UTC once the owner switches them on. Still PAUSED when this was written.
  BUILT PAUSED (owner "ok. yes 48$"): campaign 120252237795100383, four still ads, $3 a day each, 2026-11-14 to
     2026-11-18, $48 in all. The owner's next: one test payment and refund, then switch on, AI label on for the
     Blank card ad. Test `own-page-stills-2026-11`; calendar `own-page-ads-daily-read`.
  REWORKED about 16:50 UTC on Mark's method (owner "Yes, rework them"): two indirect stills (100 reviews; an AI "blank card"
     picture, $0.146 spent) and two direct. Meta's AI label must be on for the blank card ad.
  FOUR STILL ADS DRAFTED (about 16:45 UTC, owner "Yes, draft them"), not built: `reels/ads/own-page/`, spec `meta_spec.json`.
     Waiting on the owner: yes to pictures, words and budget, and one test payment before any build.
  LIVE (2026-11-12 16:36 UTC, owner "Yes, publish both"): wavebreak8.pages.dev/daughter, deployment 28670718, with the
     privacy section. Next, in order: one test payment by the owner (then a refund), then 3 or 4 still ads drafted
     for the owner's yes and built paused. The running necklace ads are NOT to be pointed at it.
  REWRITTEN ON 100 REAL REVIEWS (night): the headline and all five points now rest on 100 reviews of other sellers'
     daughter necklaces, read and counted that day (`product data/daughter_necklace_reviews_2026-11-12.json`); five
     are quoted with true labels. No real footage of what arrives exists. `docs/owner-decisions.md`, last entry.
  RESTYLED (evening, owner "Yes, restyle it"): the draft now looks like Mark's article page, with true stand-ins for
     the four invented things on his (author, verified quotes, before and after, undated offer); the owner asked for
     those and Claude declined them. `docs/owner-decisions.md`, last entry.
  PAYMENT ROUTE FOUND (later the same evening): the owner made PayPal's older "Buy Now" button; both buttons of the
     draft point to it (hosted button QBEPSQ5T5VGVN). PayPal's checkout shows $29.99 and the owner's email address
     as the seller. No test payment made. What came before it:
  BLOCKED: PayPal refused the payment link on the personal account ("requires a Business account"). The page
     cannot take money until a route is found: Payoneer's answer, a PayPal.Me check with the owner, or a
     business account (owner and accountant). The draft now has a sale box (eBay price crossed out, named as
     our eBay price) and three real eBay buyers' words; `docs/owner-decisions.md`, last entry.
  0. ANSWERED ("Yes, $29.99"): the draft sells at $29.99 beside "$34.99 on our eBay store. $29.99 here.", with a
     refund badge and a Christmas countdown. At $29.99 the ad margin rule does not pass ($22.52 against $25).
     Calendar `own-page-publish-checks`.
  1. ANSWERED ("One page"): the draft `cloudflare/pages/public/daughter/index.html` is rebuilt as one page with
     the five points on it, not published; picture `docs/own-page-draft-2026-11-12.png`.
  2. The words and pictures of that page (every word needs the owner's yes), then the privacy line, the PayPal
     link and the ad. The Christmas date on it (December 3) and the delivery record line are live reads of
     2026-11-12: re-read both on the day it is published.
  3. Mark's margin number is now $30, ours is $25: keep or change (2026-11-15 page).
  4. Six listings have no spare delivery day at today's supplier quote (`python suppliers.py`): angel wing
     figurine, brass gentleman dog, electric nail clipper, ocean wave projector, peacock figurine, silver
     jubilee watch band. Shown to the owner 2026-11-12; no listing changed.
- Post 204, the 3 pack film, went out as a Reel on 2026-11-12 (commit b4c61f73).

## Added 2026-11-11: two ad tests approved, and the 3 pack film is stopped at one picture test
Read `docs/ad-tests-2026-11-11.md` first (the plan, both buyers, the script, the look, the tests), then
`docs/ad-product-research-2026-11-11.md` (why these two products).
- **Approved by the owner, not yet running:** a Meta ad for the balaclava 3 pack ($5 a day, 7 days, stop at $35 with
  no sale or a sale over $11.82) and an eBay pay-per-click ad for the suede steering wheel cover (the owner sets it
  up in Seller Hub; stop at $16.06 with no sale). Calendar `balaclava-3pack-meta-ad-build`,
  `steering-cover-priority-ad-read`.
- **The 3 pack film, approved in words:** the script (a man in the moustache mask who never reacts, three growing
  reactions, the reveal and the smile), the two lines, the look shot by shot. Order agreed: storyboard stills,
  music chosen by the owner, cuts set on the beat, clips, a free Reel first, then the $35.
- **Where it stopped:** the still pictures need our exact mask in new scenes. Higgsfield's `soul/reference`
  redrew the reference and ignored the scene (2 pictures, $0.188, balance about $7.78). The owner wants Higgsfield
  only ("I don't think we need anything else other than higgsfield"); OpenRouter's editors need $1.00 in that
  account and it has $0.46, and the owner has not agreed to add credit.
- **What a session ON THE OWNER'S COMPUTER can do that the cloud one could not** (the owner asked for this,
  2026-11-11; no computer was reachable from the cloud session): in the built-in browser, signed in as the owner,
  (1) open console.higgsfield.ai and read the list of picture models, noting the exact API name of any that edits
  a photo or takes a reference (Nano Banana, an edit model, Elements), so the key can call it; or (2) on
  higgsfield.ai make ONE test picture with a photo-editing model: upload
  `kit images/balaclava_3pack_moustache.png` and `kit images/balaclava_life_moustache_ski.png`, paste
  `reels/ads/balaclava-3pack/test/editor_instruction.txt`, and save the result beside it. Each picture spends
  the owner's credits: say the price shown and get a yes first. Judge it only on whether the mask matches the real
  photo (moustache, frown, the pale eye panel) and whether the scene is the red light.
- **Step (1) done the same evening on the owner's computer (free):** the console now opens a public catalogue,
  read without a sign-in. Two Higgsfield models take our photos with an instruction and the owner's key prices
  them: `xai/grok-imagine-image-2.0` ($0.080 at medium, 1k) and `marketing-studio/image` ($0.170 at high, 1k).
  The table is in `docs/ad-tests-2026-11-11.md`, "Higgsfield's own picture editors".
- **The editor test worked (owner "Yes, both", $0.25, balance about $7.53):** both put our mask into the red light
  scene, which the reference tool could not. Grok keeps the printed face closer; Marketing Studio looks more
  like a phone photo but its moustache and skin colour drifted. Pictures `t3_` and `t4_` in
  `reels/ads/balaclava-3pack/test/`. The owner has not yet said which one, if either, is good enough to make
  the storyboard with; $1.56 of the $2.00 storyboard cap is left.
- **The storyboard, take b, is made and waits for the owner's eye (2026-11-11):** take a was wrong at the eyes
  (owner: "The area of the eyes is all wrong though"): the mask has an eye OPENING, not a pale panel, as the 35
  buyer photos in `footage/funny-face-balaclava-grin/` show. The owner chose sunglasses over the opening ("do
  sunglasses"). Take b: four stills, $0.600, sheet `reels/ads/balaclava-3pack/storyboard/storyboard_take_b.jpg`,
  made with `make.py` on Marketing Studio Image; no white band in any of them. Storyboard spend so far $1.193;
  $0.37 of the $2.00 cap left (2 pictures); balance about $6.34. The owner passed the stills ("Yes, go to
  music").
- **Music is chosen and the cuts are set (owner "Yes, use D", 2026-11-11):** "Happy Spring" (Mixkit 535), filed
  in `reels/music/` with its licence line; picked because the owner wants the music "similar to how ORO did it"
  (orchestral, a steady rise, the peak on the payoff, a drop at the end). `hear.py --music` (new) reads it as
  sneaky comedy that turns triumphant where the mask comes off. The beat is about 153.75 a minute, a bar 1.56 s
  (`reels/ads/balaclava-3pack/music_beats.py`). The cut times live in `reels/ads/balaclava-3pack/animatic.py`:
  the film starts 28.5 s into the track and runs 16.54 s. A free preview, the stills cut to the music with no
  motion, was `storyboard/animatic_take_b.mp4`. Both tools need ffmpeg on PATH.
- **The owner's three notes on that preview (2026-11-11), built into `storyboard/animatic_take_b_v2.mp4`
  (20.28 s):** (1) "the ending beat is when he smiles": the smile now sits on the drop to the quiet piano (a
  new still, `shot4smile_b.png`, $0.124), and the frown is held through the loud part; (2) "a short narration
  telling about the offer (NOT in a slop way)": a draft spoken line is shown as a caption, no voice made, the
  words and the voice need the owner's yes; (3) "the cut to the product page feels slop ... make the offer
  part of the video like in the ORO video": the white product photo and the value card are gone, and the
  ending is the three real masks cut out of the studio photo over the party (`ending_mock_b.png`), because the
  store's rule says such a film ends on the real photo. The owner approved it ("Ending works"). Storyboard
  spend $1.317, $0.24 of the $2.00 cap left (1 picture), balance about $6.22.
- **Rough cut 4 of the film exists and waits for the owner's eye (2026-11-12):**
  `reels/ads/balaclava-3pack/rough_cut_4.mp4`, 20.28 s, made with `film.py` there (the exact command is in
  `docs/ad-tests-2026-11-11.md`, "Rough cut 4"). Shots 1 and 2 are approved ("good"). Shot 3 carries its own
  group laughter. The reveal is take 3 (owner "actually, retake the reveal", $0.629): his own navy sleeve
  and black glove pull the mask off, it starts with the sunglasses and beanie on as in shot 3, and it was
  given the smile clip's first frame as its last picture, so the smile clip (take 2) still joins it. The
  grin now starts at about 14.3 s, on the music's drop at 14.04 s, and the real masks hold for 3.98 s.
  Faults left: his hand is gloved in the reveal and bare in the smile; the bundle in his hand is an odd
  object. All clips are Kling 4.0 at 720p. `clips/make.py` APPROVED is $4.79 and is used up;
  `storyboard/make.py` CAP is $1.61 and is used up; raise either only on a yes. Balance about $1.15, which
  is two 4 second clips.
- **The voice is chosen: Bill, a bit louder (owner, 2026-11-12).** `rough_cut_6.mp4` is the current cut: Bill
  says "Three faces. One for you, two for your crew." from 16.4 s over the three real masks, and the same
  words are written on the ending (the exact command is in `docs/ad-tests-2026-11-11.md`, "Bill, louder").
  The takes are in `reels/voice/3pack_close_*.mp3` (ElevenLabs FREE plan, 6,388 of 10,000 characters, no
  commercial licence, a risk the owner accepted on 2026-11-07 for the necklace ads).
- **The film is APPROVED (owner "It's perfect", 2026-11-12):** `reels/ads/balaclava-3pack/balaclava-3pack-film.mp4`,
  20.28 s, the spoken line written on the ending and no price in the picture. It cost $6.386 on Higgsfield
  (balance about $1.15) and 132 ElevenLabs characters.
- **The film posts as a free Reel on 2026-11-12 at 15:00 UTC, post 204 (owner "I want the balaclava video
  posted as reel today", 2026-11-12).** The posting routine sends it from master; check it went out with
  `python inbox.py` (DONE TODAY) or `product data/meta_posted.json`. To make room, posts 200 to 203 (the two
  Reel tests) each moved one day later, to 2026-11-13 to 2026-11-16, post 165 moved to 2026-11-17, and the
  tests are read on 2026-11-23. Calendar `balaclava-3pack-reel-72h` (2026-11-15) reads the film against post
  198. Only after that read: the $35 Meta ad the owner approved on 2026-11-11 (calendar
  `balaclava-3pack-meta-ad-build`, now due 2026-11-15).
- **The owner is steering from a phone (Remote Control switched on for the session, 2026-11-11).** The work
  still runs on the owner's computer, which must stay awake with the app open.
- **The same error is in two LIVE listings:** the 3 pack (description and value card) and the single grin mask
  (description) say "a light fabric panel over the eyes". Told to the owner 2026-11-11; no card proposed yet.
  The fix is a COPY card for each and a new value card photo for the 3 pack.
- **Two new listing cards approved the same evening, one published (owner "yes 95680790", "yes 86963f06";
  both expire 2026-11-14):**
  - `christmas-projector-night-light-usb-white`: PUBLISHED the same evening as 960183833923 (owner "Yes, publish
    it" after seeing that every room picture is computer-made and that the supplier item has 0 sales and 0
    reviews; the description says the room photo is computer-made and promises no pattern). Card 6d5fc4e6
    replaced 95680790: the build sent no category, so it could not match a card that carries one. Fixed the
    same evening in `tickets.check` and `products.py`, with tests. After publish: `verify.py` in sync, the
    order path resolves, buyers see 2026-11-25 to 2026-11-30. Not yet in the volume discount: eBay drops a
    listing minutes old, and the daily sync retries it.
  - Seen in the volume discount dry run: the toilet flapper kit is still enrolled, and at 10% off for 3 its
    unit nets minus $0.29 for a buyer at the highest US tax since its cost rose to $14.30. Removing it is the
    owner's, in Seller Hub.
  - `cash-book-combination-lock-red` (86963f06): VOIDED (owner "Void 86963f06"). By Claude's eye all 10
    supplier pictures are computer-made, so the real-photo rule (owner "yes 8b", 2026-10-18) was not met;
    the scout's PASS that morning was a miss. A FAIL line with the code `unshown` is in the batch log and the
    eye record, written by hand because `scout.py reject` needs the run file, which is not on the owner's
    computer.
  - `review_watch.py item` cannot sort worries on the owner's computer (the Jev module is not installed
    there); the reviews were read raw instead: the night light has none.
- **Also changed live that day:** the 3 pack moved to the middle shipping setting with no spare day and orders
  paid within one day (calendar `balaclava-3pack-shipping-watch`); the cover's description gained the refund line.

## Added 2026-11-10, later: every workflow traced, and the trust and delivery plan
A second session did what the first structure audit left out. Read these two files before anything else:
- **`docs/workflow-trace-2026-11.md`**: each workflow run end to end, sixteen faults, fourteen fixed. What a
  session must know from it:
  - A running test now HOLDS its listings in code (`due.test_hold`, the test's `holds` in
    `product data/brand_ab.json`). `tickets.py` refuses a title, description, price or ad card on a held
    listing; `lifecycle.py` prints HELD. Test t5 holds 64 listings to 2026-11-30. A photo change is not refused
    in code: do not make one on a t5 listing except the test's own step on 2026-11-16.
  - `end_listing.py --dead-supplier --commit` ends a listing only when `suppliers.dead_proof` shows a part read
    DEAD today or yesterday with no ALIVE backup. A supplier that only stopped quoting US freight now needs the
    owner's yes.
  - One post a day at 15:00 UTC lives in `meta_post.SLOTS_UTC`. `python meta_post.py slots` says whether a slot
    is empty; `plan` refuses any other hour. The posting routine runs at 15:05, 17:05 and 20:05 UTC.
  - Three cloud routines had their instructions corrected on 2026-11-10 (operator, carousels, posting). The
    live text is the routines tool's answer; what changed and why is in the trace, sections 1, 4 and 5.
  - `python selfcheck.py` runs every tool's test (43) and must read 0 failures, 0 warnings. A new tool that
    writes under an auto dial with no selftest fails it.
  - Where eBay's reads go: `python scout.py reads`. `python products.py check all` and `reconcile.py` each
    spend about 84 of the day's 5,000; do not run them late in the day for curiosity (it spent the last 60 on
    2026-11-10).
  - `python scorecard.py runway` prints the feedback percentage date by date from eBay's real rows.
- **`docs/trust-delivery-plan-2026-11.md`**: the plan for the constraint. US stock loses on everything that has
  sold; the feedback figure falls to 66.7% from 2026-12-30 with no new rating and reads 100.0% from 2027-04-27;
  the recommended sequence spends nothing until a product priced $27 or more has sold twice from China and eBay
  has said what its warehouse approval takes. Two cards wait for the owner (calendar `us-stock-reinvest-hold`).
- **Waiting on the owner from that session:** card A (send eBay the approval question, Claude drafts it), card B
  (agree the gate for US stock, or test 20 oval watches now), and three things to know: the dead supplier rule
  got stricter, the side branch `claude/funny-gauss-sw3bhx` can be deleted (its records are on master), and no
  paid clicks are advised from 2026-12-17 to 2027-01-16.
- **Done later that evening (owner "Yes, write them"):** tests for the four tools that act without a yes
  (`backups.py`, `watchers_send.py`, `video_attach.py`, `meta_ad.py`, 58 cases). One named watcher offer
  (`python watchers_send.py <key> --commit`) now asks the charter and the day's cap; before, `--commit` alone sent
  it. `python meta_ad.py stop-check <spec.json>` reads each ad set's spend against the $35 stop rule.
- **Not done, in the diary:** the rule files' history moved out (2026-11-24), a week of the reads file read (2026-11-17), the runway read
  (2026-12-02).
- **Research:** eleven of the twelve listed videos and Jake's three READMEs were read; what changed is in
  `docs/structure-audit-2026-11-10.md`, "Added the same day by a second session".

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
- (Fixed later the same day: `python meta_post.py --selftest` passes; the live gift page was read and links only
  to live listings, so it needs no change. `docs/workflow-trace-2026-11.md`, section 5.)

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

## Added 2026-12-01: Up Again (older dog brand), built properly; waiting on the owner to go live
- **Method:** market first, then offer, then product, from Mark's and Alex's own words (`docs/market-method-2026-12-01.md`).
  Market: owners of older dogs (passed Alex's four tests, q-0164). Pain in their words (q-0165).
- **Offer and product:** `docs/older-dog-offer-2026-12-01.md`. Back on the Bed steps, Petfairs US warehouse 4 step foam
  stairs (UUWWU0200502, $26.48 with free shipping, 3 to 7 days), for small dogs up to 25 lb (measured, q-0171).
  $69 launch (then $89), two sets $119, 14 day "uses them or refund, keep them" promise. All the owner's decisions,
  in `docs/owner-decisions.md` 2026-12-01.
- **Site:** `cloudflare/upagain/` (page, thank you page with the first three days plan, PayPal checkout function and
  its passing test). Four real buyers' photos of the same unit, labelled. Support email: the masks page's.
- **Going live (owner: "start now", 2026-12-01):** Pages project `upagain` made, address upagain-al6.pages.dev; the
  draft (banner, noindex) is on draft.upagain-al6.pages.dev (`bash cloudflare/upagain/deploy.sh draft`). LIVE since
  2026-12-01 at https://upagain-al6.pages.dev (owner: "Yes, publish"; keys set by the owner; PayPal accepted them).
  Moved to https://upagaindogs.pages.dev on 2026-12-02; the first project was deleted on 2026-12-03.
  No paid test (owner: "Skip the test"): watch the first real order end to end. Next: traffic. Fulfilment: the owner orders at Petfairs by hand at first; a tool later.
- **Still unread:** Petfairs' dropship terms (owner: "Skip for now"); the unit's real delivery days (no test order,
  owner: "find everything online").
- **Testing and counting (2026-12-03, owner "Yes" twice):** how anything is tested has one home, `docs/testing.md`. The
  first price test ($69 against $89 from paid order 51) is written in `product data/brand_ab.json`
  (`up-again-price-89-2026-12`), and a weekly count is on the calendar (`up-again-weekly-count`, first due 2026-12-10).
  The page counts its own visits and PayPal orders opened, refused and paid since 2026-12-03 16:46 UTC:
  `python gift_counts.py --up-again`. The first address, upagain-al6.pages.dev, was deleted on 2026-12-03 (owner:
  "Just remove it completely"). The Up Again Facebook Page's website was moved to https://upagaindogs.pages.dev the same day
  and read back from Meta (calendar `up-again-facebook-link`, done).
- **Drawn films, 2026-12-04 (owner: "Get better at code animation first. scan for useful design, editing, production,
  whatever useful film-making skills and repos out there, and create a unique style."):** a motion kit
  (`brand/reels/up-again/anim.py`: timing, follow-through, a camera on every frame while the drawing changes on twos),
  one dog puppet every drawn film shares, with a walk that climbs the real steps (`dog.py`), and a 10.8 s test gag drawn
  four ways (`gag.py`; films `style-<look>.mp4`, all four in `style-side-by-side.mp4`). Waits on the owner to pick a
  look; Claude's pick was 4 (ink, dog in colour) with the blanket coloured so the bed reads in the first frame
  (`style-line-dog-blanket.jpg`). The tool scan behind it: `research/findings/2026-12-04-q-0197.md`. The eight
  books-test films (`experts/brands/up-again/briefs/2026-12-04-books-test.md`) are made after that.
