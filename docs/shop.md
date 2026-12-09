# The gift page: wavebreak8.pages.dev/gifts (drafted 2026-10-31, eBay checkout 2026-11-01)

**No longer a sales path from 2026-11-06 (owner "1").** Goal 10 ended: 0 taps to eBay from 92 visits after
2026-11-04 (97 from the Meta ad, 6 from elsewhere; the 3 taps of 2026-11-04 came before the ad spent anything). Gift posts
and any new pins link straight to the eBay listings, and the Meta ads go straight to eBay (`docs/meta-one-necklace-plan.md`).
The page stays online only so the old gift pins and the gift guide emails already sent still open; its necklace buttons
moved to the black card listing on 2026-11-07, five days ahead of the planned 2026-11-12 (see below). Everything below is history.
**2026-11-07 (owner "Update the gift page to the black card", then "Put it live"): deployed (wrangler deployment f28651ed).** The necklace section shows the black card listing's own photos (hand-held box, the card, the in-the-pack card), wording from its record, about 13 to 17 days and Order by Dec 7, buttons to 960165860072; the old supplier's buyer photo and quote are gone. The banner and countdown put the necklace with the Dec 7 gifts; the bracelet stays at Nov 21. Read back live: 3 links to 960165860072, none to 960118141830, the new photo byte for byte.
**2026-11-07, later (owner "Change to Dec 5", then "Yes" to the page): deployed (wrangler deployment 8b18ec9d).** Every order-by date now follows the store's deadline rule (meta_post.order_by, 2 spare days): the necklace, both watches and the rose Dec 5 (the rose's rule date is Dec 6; Dec 5 is the safe side), the bracelet Nov 20. Read back live: 6 x Dec 5, no Dec 7 or Nov 21.

The owner asked for an own online shop, free, without Shopify (2026-10-31), then said "Go ahead
anyway" past the goal 3 hold on new channels, and asked for it built and advertised the way Alex
Hormozi and Markbuildsbrands would. PayPal's business signup asked for a business registration
number, which the owner does not have (the business registration was declined 2026-10-03). So on
2026-11-01 (owner "yes") the page became a gift page whose buttons open the eBay listings: eBay takes
the payment, no registration needed, and every sale counts toward goal 3. This file is the page's
one home: the offer, the money, orders, and the launch plan. LIVE since 2026-11-01 (owner "Yes, deploy
it"): wrangler deployment d1812dbc of the whole `cloudflare/pages` folder; read back the same day,
the gifts page, home page, privacy page and the eBay deletion endpoint all answer. Since 2026-11-01 (owner "Yes both") it is charter goal 10,
`gift-page-sales` (section 6), and the paid test of section 4 is approved for the owner to run.

Page: `cloudflare/pages/public/gifts/index.html`, photos in `gifts/img/` (copied from `kit images/`,
our own files). Privacy: `cloudflare/pages/public/privacy.html`, section "Our gift shop" (the page
collects nothing).

## 1. The offer, built on Hormozi's Grand Slam Offer

His rule is one starving crowd and one offer, not a catalogue. The crowd: a US buyer who needs a
Christmas gift for a woman in their life, under $40, and fears that a cheap online gift arrives
looking nothing like the photo. That fear is the one this store already answers on every listing
("Everything that ships is listed above"), so it is the offer's centre.

| His piece | On the page |
|---|---|
| Dream outcome | "A Christmas gift for her, chosen in two minutes, with no surprises when she opens it" |
| Perceived likelihood (proof) | "What ships" on every gift; the oval watch's 4.9 stars from 66 ratings at the supplier (review feed read 2026-11-01; the product file's "281 reviews" of 2026-10-19 did not match the feed) |
| Time delay | Each gift's own window as eBay showed it for an order on 2026-11-01 (`shipping_policy_apply.rendered`): oval watch 12 to 16 days, rose dome and Roman watch 15 to 17 (Expedited 5d), necklace and heart bracelet 11 to 31 (Standard). Was one 13 to 33 day line for all five until 2026-11-02 (owner "yes gift page"). Re-read if a policy moves |
| Effort | Five gifts only, each tagged with who it is for |
| Risk reversal | 30 day full refund, return shipping covered (live return policy 417870064022 on all five, read 2026-11-01), plus eBay's Money Back Guarantee |
| Urgency, real only | Per gift since 2026-11-02 (owner "yes gift page"): the two watches and the rose by 2026-12-07 (17 days before 2026-12-24), the necklace and the bracelet by 2026-11-21 (kept from the 33 day line; their latest is now 31). The bar and the clock count down to each; after a date the bar says those gifts may arrive after Christmas |

Left out on purpose: fake scarcity ("only 3 left"), fake reviews, any claim a product file bans.
Every block passes its product's `honesty` lists (0 banned words, every required line present,
0 dashes). The $5 two-gift discount of the PayPal draft is gone: the eBay listings do not offer it.

**How a buyer buys (2026-11-01, owner "make it the easiest").** Each gift has a 1 or 2 picker and
"Buy now on eBay", which opens eBay's own checkout for that gift with the quantity already set
(`pay.ebay.com/rxo?action=create&item=<id>&quantity=<n>`; a signed-out buyer meets eBay's sign-in
first). "Or see it on eBay first" opens the listing. Read and settled the same day:
- **Adding to the buyer's eBay cart from our page does not work.** `cart.payments.ebay.com/sc/add`
  and `cart.ebay.com/sc/add` with `item=iid:<id>,qty:1` both land on an empty cart (eBay's cart takes
  adds only from its own pages). Buying several different gifts in one payment means Add to cart on
  each listing, which the FAQ says.
- **Two of the same gift save 5%**: the store's free volume promotion 1616868090404 (buy 2 = 5%,
  3+ = 10%, running to 2027-07-25, all five enrolled, read 2026-11-01). The page offers 1 or 2 only,
  because four of the five carry 2 on hand on purpose (owner, 2026-10-12, the monthly selling limit),
  so a 3 would fail at checkout. If a gift sells down to 1, "2" fails at eBay checkout until restock.
- **A discount for two DIFFERENT gifts** needs eBay's order discount, which is Store gated (a paid
  eBay Store subscription, `docs/strategy.md`). Paying is the owner's decision, so it is not built.

## 2. The money

Prices are the live eBay prices (offers read 2026-11-01). Net is `verify.py`'s figure for a buyer at
the highest US tax, after eBay's fee and the 12% ad rate; quote it fresh from `verify.py`, not here.

| Gift | eBay item | Price | Net (verify.py, 2026-10-31) |
|---|---|---|---|
| daughter-love-knot-necklace-card | 960118141830 | 34.99 | 12.91 |
| led-rose-couple-dome | 960118070398 | 27.49 | 8.66 |
| vintage-oval-watch-gold | 960087098697 | 39.49 | 16.95 |
| gold-oval-dainty-watch-roman | 960125990065 | 24.49 | 7.49 |
| heart-bracelet-braided-red | 960011480439 | 13.90 | 1.38 |

**The PayPal route, kept for later.** If the owner registers a business, the same page can take
PayPal instead (PayPal Israel rate card read 2026-10-31: 5.19% + $0.35 with VAT on a US buyer, plus
2.95% to convert USD to ILS). At its draft prices it netted $20.79 on the necklace and $21.71 on the
oval watch. The PayPal page is in git history at commit 9ef70315; switching back takes about 10
minutes once the owner sends the PayPal Client ID.

## 3. Orders

A sale through the page is an ordinary eBay order: `order_prep.py`, tracking and the delivery
note all work as for any other eBay sale. Never put the gift page link in an eBay listing, an eBay
message or anything sent to an eBay buyer: eBay's off-platform rule, and on this account a policy
hit is terminal (`docs/account-standing.md`). Linking from the page to eBay is fine.

## 4. Advertising

**Proposed 2026-11-06, waiting on the owner's yes: one necklace, one dad, Meta ads straight to eBay: `docs/meta-one-necklace-plan.md`.**

**Hormozi's order: free first, paid only once it converts.** His Core Four: warm outreach, content,
cold outreach, paid ads.
1. Warm: the owner messages people they know who have family or friends in the US, with the link.
2. Content: the page link goes in the Instagram bio and on the gift posts in the daily Meta batch
   (goal 7). Pinterest pins point at the gifts page (goal 6): Pinterest is where US buyers search
   "gifts for her" in November.
3. Cold: gift guide writers, one personal email each, owner-sent.

**Cold email plan, proposed 2026-11-04, held for the owner's 2026-11-15 review (owner "save it for the
review"; calendar `cold-email-plan-review`).** Nothing in it runs before the owner's yes then.
- **Who:** people who publish to an audience: gift guide bloggers, small Instagram and TikTok gift creators
  (the email in their bio), gift newsletter writers, writers of guides that fit one gift ("gifts for daughter
  from dad" for the necklace). Never shoppers, never eBay buyers (eBay's off-platform rule), never bought or
  scraped lists. Owner asked 2026-11-04 for 100 emails a day to likely buyers; Claude advised against it
  (Israel's anti-spam law needs the recipient's consent before advertising, with damages of up to NIS 1,000 a
  message without proof of harm; Gmail suspension; eBay's rule) and the owner moved to this plan.
- **Timing:** Christmas guides were mostly written September to October, so now only "last minute" guides and
  updates (watches and rose order by December 7, necklace and bracelet by November 21). Valentine's Day is the
  bigger window: start about December 20 with the necklace, the rose and the watches.
- **The email:** about 60 words (owner "The email is too long", 2026-11-04; shape in docs/marketing/outreach-routine.md step 7), was under about 120 words, one real line from the writer's own guide, ONE gift matched to it, the
  price, the order-by date, the 30 day refund, the gift page link, no attachments; for creators, that eBay's
  own affiliate program (eBay Partner Network) can pay them on sales at no cost to the owner. Ends: "If it's
  not a fit, just say so and I won't write again." No free samples unless the owner decides (the owner's money).
- **Follow-up:** one reminder after 7 days, then stop.
- **Pace:** 10 a day, up to 20 to 30 if replies come; Claude writes each, the owner approves each day's batch in
  one word (owner "I want no manual work", 2026-11-04). Gmail's own cap is 500 a day; 20 to 30 for a new cold
  sender is common advice, not a Google rule. The Gmail connector wraps every link in a google.com/url redirect.
- **Measure:** a list of who got which gift and who replied. The gift page counts nothing, so a mention shows
  only as eBay sales or the writer saying so.
- **Stop rule:** 30 emails with no reply changes the email; 30 more with none stops it.
- **First step if approved:** a lawyer's check of Israel's anti-spam law for personal emails to businesses.

**Markbuildsbrands' method (rows 21, 32, 33 of `docs/instagram-saves.md`):** write the research,
buyer, offer and beliefs documents first (sections 1 and 4 here), then run two kinds of Meta ads:
"direct" (the product and the offer) and "indirect" (a small story). His emotion is the one the buyer
already feels; here it is the worry of giving a gift that disappoints.

Drafts, all using our real photos:
- Direct 1 (necklace photo): "To My Daughter, Love, Your Dad. A love knot necklace on its card, in
  its box. $34.99, free US shipping. Order by Nov 21."
- Direct 2 (watch on a wrist): "A small gold tone watch she will actually wear. $39.49. 30 day full
  refund."
- Indirect 1: "Last year's gift looked nothing like the photo. This year, every gift says exactly
  what is in the box."
- Indirect 2 (rose photo): "She will turn the light on every night. Pink rose dome, batteries not
  included, we say so up front."

**Winning shapes to copy (read 2026-11-04 for the AI animation ad, owner "Find a way to get it done").**
Meta's Ad Library hides results from this cloud machine (logged out it says "No ads match" for "daughter
necklace dad"), and its API refuses the store's app (code 10, subcode 2332004, "App role required"; it
also covers US ads only when political). A headless browser made to look like a person's was blocked as
getting around a bot check and was not tried again. So the swipe came from vidIQ's outlier search (2
calls, 5 credits each): Instagram Reels and TikToks since 2025-11-01 that drew far more views than the
creator's median. That proves attention, not sales. Three shapes repeat:
- **Spoken to the one who gets it** over slow real close-ups, often with an AI voice: "Mom, this is for
  you" (hug necklace, 1.1M views, 152.6x), "A letter for my wife" (book necklace, 844.3K, 42.9x), "It
  doesn't cost much to make her happy" (photo necklace, 1.4M, 134.2x).
- **"DON'T let [dads / moms] see this Christmas gift"** as the first words (two ornament sellers, 1.1M
  at 3.7x and 721.6K at 5.1x).
- **A cartoon or AI character says the buyer's problem, then the real product** (cartoon baby "Mama,
  I'm bored" for a toy, 332.1K, 39.5x; an animated character for skin pads, 549.6K, 474.6x; a 3D skit for
  a tongue scraper, 1.9M, 88.2x; an AI baby for an insurance app, 982K, 279.8x).

**Proven to sell, the closest proof outside eBay (owner "Copy ads proven to sell", 2026-11-04).** Oak and
Luna's "FATHER'S DAY GIFT? You're welcome." (runneth.com, 5 versions) was dropped: the owner's phone,
logged in, showed Oak and Luna runs no ads in the United States. admakeai.com/top-ads/jewelry-watches
lists jewelry ads by how long the brand kept paying (from Meta's library). The pick is Rellery's two
ads, about 7 months each to June 2026 (Meta ids 2968282460045345 and 677038638794445): one big promise
line over a close photo, then a strip of three facts ("waterproof - tarnish free - lifetime
guarantee"). Ours keeps the shape with facts the necklace record backs. How long an ad runs is a sign
it pays, not proof: no one outside sees another seller's sales. The still made from it (2026-11-04,
owner "yes picture and find AI"): "To My Daughter. Love, Your Dad." in black bands, the listing's card
photo, "Card + gift box included - Free US shipping - 30 day full refund" (free shipping: policy
424678066022, `docs/delivery.md`). A proven AI ad, same day: PetLab Co.'s "The unexpected signs your
dog's gut is in trouble... and the chew that helps" (Meta id 1442193653953183, 227 days to October, 21
versions on admakeai.com): a real dog with glowing animated germs drawn over its belly. The animated
ads runneth.com lists ("I'm yeast", "I'm your dog's bad breath") all draw a hidden problem; none sells a
gift.

**The two ads, made 2026-11-04 (owner "yes"), for the paid test decided 2026-11-11:** Direct is the still,
`reels/ads/necklace-still-direct-2026-11-04.jpg`. Indirect copies PetLab's shape, 14 s, silent:
`reels/ads/necklace-ai-indirect-2026-11-04.mp4`. 0 to 5 s an AI scene (a closed red gift box, a cartoon
cloud with question marks, no product, no people; marked "AI-made scene" on screen) under "The sign a gift
will disappoint: the photo shows more than the box holds."; 5 to 10 s the listing's card photo, "Ours ships
exactly what is in this photo."; 10 to 14 s the still as an end card with "Order by Nov 21". Rebuild with
`reels/ads/make_still.py` and `make_ai_ad.py`. The AI clip (`necklace-ai-cloud-clip-wan3-2026-11-04.mp4`)
cost 100 vidIQ credits for 5 seconds of wan-3 at 720p, charged on submit before the price shows (20 a
second; balance 110 to 10, renews 2026-12-03); the owner had been told it would stop above 40. In Ads
Manager the owner turns on Meta's AI label for the video.
A no-AI version the same day (owner "Can you make the code version"):
`reels/ads/necklace-drawn-indirect-2026-11-04.mp4`, the opening drawn in code by `reels/ads/make_code_scene.py`
(the mascot looks up at a worried cloud raining question marks over a closed gift box), then the same real
shots (`make_ai_ad.py <scene> <out> drawn`). Free, about 2 minutes to render, no AI label needed.

**Free AI clip test, 2026-11-04:** the same prompt on the free Hugging Face LTX-Video demo with the
owner's HF_TOKEN made `reels/ads/necklace-ai-cloud-clip-ltx-free-2026-11-04.mp4` (512x896, 5 s, cost
0). The box stays closed, with no people, jewelry or text, but it is clearly weaker than the vidIQ
clip: one white thought bubble cut off at the edge, almost no motion, a beige lid and no living room.
The demo showed no quota numbers, so how many free clips a day it allows is unknown. The vidIQ clip
stays in the ad.
Owner's verdict after watching both side by side: the free clip is "complete slop", only the vidIQ one
looks normal. Free AI clips are not used.

**The drop-off test (owner "Yes", 2026-11-04):** the picture ad and the AI video, $5 a day for 7 days, owner-run
in Meta, ending before 2026-11-21; it reads where people drop off (ad clicks, gift page visits, taps on "See it on
eBay", eBay views, sales), not which ad sells. The owner asked whether Claude can run the ad: no (goal 10, Claude
never pays, creates or changes the ad; PURCHASE never). The visit and tap counter is LIVE since 2026-11-04 (owner "Deploy", deployment 5da54951): the page beacons
POST /count (`cloudflare/pages/functions/count.js`) on each visit and each tap on "Buy now on eBay" or "See it on
eBay", and a plain daily total is kept in KV namespace wb8-gift-counts (7f4b570e7a3d4dae8679252da058839b), bound as
COUNTS through the Pages project API, not a wrangler.toml, so the plain-text VERIFICATION_TOKEN that the eBay deletion
endpoint needs is untouched (read back the same, and the endpoint answered its challenge after the deploy). No IP,
cookie or identifier; the privacy page says so. The owner added "Workers KV Storage: Edit" to the Cloudflare key.
The ad links to https://wavebreak8.pages.dev/gifts/?src=meta#necklace so its visits count apart. Read:
`python gift_counts.py`. Shopify was asked about the same day: about $5 a month on Starter plus 5% a sale with a
third-party gateway, and Shopify Payments does not appear to serve stores based in Israel, so it waits on a
business registration, as PayPal did; Claude advised testing on eBay first.

**Higgsfield balance: $7.97 on 2026-11-11, read by the owner in the account and told in chat.** The key on file
cannot read a balance (only a price estimate and a run), so the owner's reading is the only source; every paid run
after it is written under this line with its cost, so the balance can be worked out. Claude had said "about $9
left" the same day from the first $10 and one $1.12 run, missing the drop-off Reel's about $10.77 after a top-up
whose size is not on record. Runs since the reading: 2026-11-11, two test pictures on `higgsfield-ai/soul/reference` at $0.094 each ($0.188), balance about $7.78; the same day, one picture on `xai/grok-imagine-image-2.0` ($0.080) and one on `marketing-studio/image` ($0.170), balance about $7.53; the same day, four storyboard stills on `marketing-studio/image` ($0.593), balance about $6.94; the same day, the four stills made again with sunglasses ($0.600), balance about $6.34; the same day, the smile still ($0.124), balance about $6.22; the same day, two test clips of the chairlift shot, `kling-video/v3.0/pro/image-to-video` ($0.385) and `kling-video/v4.0/image-to-video` at 720p ($0.503), balance about $5.33; the same day, four more clips on `kling-video/v4.0/image-to-video` at 720p ($2.136) and the mask-on still ($0.137), balance about $3.06; the same day, the reveal and the smile again ($1.132) and one more still ($0.148), balance about $1.78; 2026-11-12, the reveal clip a third time ($0.629), balance about $1.15.

**Higgsfield prices, read 2026-11-04 from its free estimate endpoint with the owner's key (`higgsfield_video.py`;
5 second clips, before any discount):** Seedance 2.5 $1.03 at 480p, $2.31 at 720p, $5.69 at 1080p (9:16, worked from
its per-token rate); Kling 3.0 Pro (`kling-video/v3.0/pro/image-to-video` or `/text-to-video`) $0.56 with sound off,
$0.84 with sound on; Kling 2.6 Pro $0.70; Kling 2.5 Turbo Pro $0.35, Standard $0.21; Higgsfield's own picture model
`higgsfield-ai/soul/standard` $0.094 a picture. Nano Banana Pro was not found under the IDs tried. The pasted setup
message named Seedance 2.5; Claude first quoted about $0.42 for Kling 3.0 from a third-party site, and the live
estimate is $0.56. Picture first, then animate (the method in row 59 of docs/instagram-saves.md, which also fits
the products: a product clip must start from its own real listing photo).
The first paid Higgsfield run (owner "yes Kling", 2026-11-04): a picture from `higgsfield-ai/soul/standard`
($0.094, `reels/ads/necklace-ai-cloud-still-soul-2026-11-04.png`, a worried cloud this time), animated with Kling 3.0
Pro, sound off ($0.560, `reels/ads/necklace-ai-cloud-clip-kling3-2026-11-04.mp4`); $0.654 of the $10 balance. Checked
frame by frame: the box stays closed, no people, no jewelry, no text. The ad built from it, full frame:
`reels/ads/necklace-ai-indirect-kling-2026-11-04.mp4` (`make_ai_ad.py <clip> <out> full`).
The owner approved it the same day ("Ok. Approved"): the drop-off test runs the still
(`necklace-still-direct-2026-11-04.jpg`) and this Kling video; the vidIQ and code-drawn versions stay on file unused.
The owner asked about adding the vidIQ video as a third ad and raising the test to $50; Claude advised against
(about 11 clicks an ad would name no winner, and it adds nothing to the drop-off question), and the owner said "Ok
keep it": two ads, $35, stop rule unchanged.

**Built in Meta, PAUSED, 2026-11-04 (dial META_AD; Marketing API v23.0, ad account act_ from META_AD_ACCOUNT_ID).
FULLY BUILT and all PAUSED: campaign, ad set and both ads (the ads were added the same evening, once the owner
published the Meta app).**
- Campaign 120252098000960383 "Necklace drop-off test 2026-11", OUTCOME_TRAFFIC, special_ad_categories [].
  Read back: status PAUSED, effective_status PAUSED.
- Ad set 120252098001670383 "Necklace drop-off test 2026-11 US 25-65+": 2026-11-05 00:00 to 2026-11-11 23:59
  New York time (Meta shows it as 2026-11-05 07:00 to 2026-11-12 06:59 Israel time, the account's zone), 7 days.
  Built for 2026-11-12 to 11-18; moved earlier the same night (owner "Run now", about 00:10 Israel time on
  2026-11-05, overriding the hold to 11-11): same 7 days, same budget, read back with everything still PAUSED;
  LINK_CLICKS, billed on IMPRESSIONS, lowest cost with no cap, website destination, United States, ages 25 to 65+,
  Advantage audience off, automatic placements. Read back: status PAUSED, effective_status PAUSED.
- Budget: the ad account bills in Israeli shekels (ILS), not dollars, so 500 would have meant 5.00 shekels
  (about $1.58). The daily budget is 15.81 shekels (1581 agorot): $5.00 at 3.1633 shekels a dollar
  (frankfurter.dev 2026-11-04; open.er-api.com read 3.1641), rounded down so it never passes $5 a day.
  7 days is 110.67 shekels, about $34.99. Meta charges in shekels, so the dollar figure moves with the rate.
- Uploaded to the ad account: the still `necklace-still-direct-2026-11-04.jpg` (image hash
  5dd6dc032497dce4b49ecc8b1788cc8c), the Kling video (video 2527630987729020, ready) and its thumbnail, the frame
  at second 11 (the real photo end card, image hash bda317ef8efb93b78547c38869373a39).
- First try at the ads failed with Meta's exact error: `(#100) Invalid parameter, error_subcode 1885183, "Ads
  creative post was created by an app that is in development mode. It must be in public to create this ad."` The
  owner published the Meta app "Wavebreak8 Posting" (2026-11-04, about 23:59 Israel time) and the ads were built.
- Ad 1 "Direct still": ad 120252098102980383, creative 1158701519838602. Ad 2 "Indirect Kling video": ad
  120252098103420383, creative 2686157908533455 (video 2527630987729020, thumbnail the frame at second 11). Both went
  IN_PROCESS, then PENDING_REVIEW (Meta's review), then PAUSED.
- Read back 2026-11-04: campaign, ad set, Ad 1 and Ad 2 all status PAUSED and effective_status PAUSED. Nothing ACTIVE.
  On both creatives every Meta automatic creative feature reads OPT_OUT (none opted in), so Meta cannot alter the
  product photo or the texts.
- The two ads (both: link https://wavebreak8.pages.dev/gifts/?src=meta#necklace, SHOP_NOW, Page
  Wavebreak8 995117643693711, Instagram wavebreak8 17841445624740969, headline "To My Daughter Necklace"):
  Ad 1 "Direct still": "To My Daughter, Love, Your Dad. A love knot necklace on its card, in its box. $34.99,
  free US shipping. Order by Nov 21." ($34.99 is the live eBay price of 960118141830, `verify.py --full`
  2026-11-04.) Ad 2 "Indirect Kling video": "Last year's gift looked nothing like the photo. This year, every
  gift says exactly what is in the box." All three texts pass the necklace's honesty bans, no em or en dashes.
- **2026-11-06 (owner "Yes, point it at the eBay listing"): Ad 1 now links to https://www.ebay.com/itm/960118141830**
  (creative 1501697121774663), after the gift page passed 0 of 82 Meta visits to eBay. Ad 2 unchanged. `docs/owner-decisions.md`.
- AI label: no Marketing API field for Meta's AI disclosure was found, so the owner turns on "AI info" for
  Ad 2 in Ads Manager (its first 5 seconds are AI-made).

**Where his method breaks the owner's own rules, and what the drafts do instead:**
- AI made product pictures break "only real footage of what actually ships" (principle 10). The
  drafts use our own photos only.
- His paid ads break "free plans and no paid boosting until profits can be reinvested"
  (principle 9). Running any paid ad is the owner's money and the owner's decision.
- Shame and guilt hooks that promise results ("12 years of acne ... in 9 days") break the honesty
  bar. The drafts promise only what the product file shows.

**The paid test, approved 2026-11-01 (owner "Yes both"); the owner sets it up and pays in Meta Ads
Manager, Claude never does.** Held again on 2026-11-04 (owner "Hold the Meta ad, wait for the watch"): decided with the oval watch ad readout on 2026-11-11, see `docs/owner-decisions.md` 2026-11-04. First held to 2026-11-08 (owner "Hold until 11-08", same day):
the free steps run first, and the ad, if it runs, goes 2026-11-09 to 11-16, before the 2026-11-21
order-by date. Its website URL is `https://wavebreak8.pages.dev/gifts/#necklace`, which opens the
page at the necklace (the article's `id="necklace"`), so the ad lands on the gift it shows. Live
since 2026-11-01 (owner "Deploy it"): wrangler deployment cefdbda6, read back the same day (gifts,
home, privacy and the eBay deletion endpoint answer; the live gifts page matches the repo).
Hormozi's math sets the stop rule: an ad sale must cost less
than that sale's net. Proposed: $5 a day for 7 days on Direct 1 and Indirect 1 (the necklace, net
$12.91), set up and paid by the owner in Meta Ads Manager. Stop at $35 spent with 0 sales; keep
going only while cost per sale stays under the advertised gift's net.

**Google (owner "Yes 2-5", 2026-11-01).** wavebreak8.pages.dev is a verified URL-prefix property in
the owner's Google Search Console (owner: "Verified, sitemap submitted", 2026-11-01), with
`sitemap.xml` (home, gifts, privacy) submitted and a real `robots.txt`. The ownership file is served by
`cloudflare/pages/functions/google79cc187e8c1026ef.html.js` (Pages 308-redirects any public `.html`,
which Google does not accept); never delete it, or the site unverifies. Search Console is read in the
owner's browser only; this repo has no access to it. A new page rarely ranks within 3 weeks, so this
is for after Christmas as much as before it.

## 5. Owner only

1. Say yes to the deploy: the gifts page and the privacy update go live on the existing free
   Cloudflare Pages project, with the home page and privacy page kept in the same deployment
   (`docs/ebay-api.md`).
2. Any paid ad: the owner's money and the owner's Meta Ads Manager.
3. Later, optional: a business registration and a PayPal business account, for the PayPal route.

## 6. Charter goal 10 (owner "Yes both", 2026-11-01; `python charter.py`, gauge `listing_sales`)

Goal 10, the gift page: 5 sales across the five gift listings above from the day the page goes live
to 2026-12-24, read from eBay orders (they count toward goal 3 as well). Dial SHOP_DEPLOY ask (each
change to the live page shown first). Stop rule: if the page has been live 14 days with 0 sales on
the five, one thing changes (the offer or the traffic, never a lower price); if the next 14 days
also bring 0, the page comes down. Paid ads only with the owner's yes and the stop rule in section 4.

## 7. Buyer reviews and photos (read 2026-11-01, owner asked for real customer photos)

None of the five gifts has sold on eBay, so the store has no buyer photo of its own. The supplier's
review feed (`feedback.aliexpress.com/pc/searchEvaluation.do?productId=<id>`) read the same day:

| Gift | Ratings | Photo reviews that show what ships |
|---|---|---|
| vintage-oval-watch-gold | 66, 4.9 stars, 98.5% positive | several; best: US, 5 stars, 2026-02-17, 3 photos, evaluation 60095502355475428 |
| daughter-love-knot-necklace-card | 24, 4.5 stars, 88% positive | 1: US, 5 stars, 2026-09-15, option Style2 Normal box (the one that ships), evaluation 60099007991378984 |
| led-rose-couple-dome | 4, 5 stars | 0: its only photo is the blue option; pink ships |
| gold-oval-dainty-watch-roman | 0 | 0 |
| heart-bracelet-braided-red | 0 | 0 |

Rules for using them, all from the store's own bars:
- Never as "our customers": they bought from the supplier. Label every one "a buyer of this same
  item at our supplier" (FTC rule on reviews, 16 CFR 465.2, `docs/marketing/meta.md` item 8).
- Read every review before quoting it: one 5 star watch review says "waterproof and stainless
  steel", both banned for that product. Skip the four identical 2026-02-06 watch reviews from one
  country (copies), and photos of other options (the necklace's LED boxes, the blue rose).
- The photos belong to the buyers who took them. Copying them onto the page is not done without
  the owner's decision on that risk; quoting the star count and a short line is the safe default.

**On the page since 2026-11-01 (owner "Quotes and photos").** One labelled quote each on the oval
watch (evaluation 60095502355475428) and the necklace (60099007991378984), with the supplier's
rating and its read date. The owner accepted the photo risk. Photos picked (viewed, show what
ships, no faces): necklace `kf/A6121744f40b6439f8881433403335173E.jpg`, watch
`kf/A8cc6578f17ce491197cecf035b02722a8.jpg` (60095502355475428) and
`kf/Aab3baf9910f04c4ca674e3dca67623c3v.jpg` (60099229034005650, translated review). Claude did not
download them: the image server refuses scripted downloads and getting around that is a bot block
bypass, so the owner saves them by hand and Claude adds them.

**More reviews searched 2026-11-01 (owner "try finding quotes for the other products").** The three
supplier photos are on the page (owner saved them by hand). For the rose, roman watch and heart
bracelet nothing usable exists: the rose's 4 ratings are stars only, all on the blue and red
options; the roman watch and the bracelet have 0. `backups.py find` on all five parts found no
other store with the same photo files (so no "same item" elsewhere to quote; recorded in
`product data/backup_search.json`). A browser search showed look-alike domes, but a look-alike's
reviews are not this product's and are not used. Opening one AliExpress item page then raised
AliExpress's bot check (CAPTCHA); browsing stopped there, it is not bypassed. Proof for these three
comes from this store's own buyers once they sell.

**The gift page Reel is queued (owner "Yes, queue it", 2026-11-01):** post 152 in
`product data/meta_batch.json`, 2026-11-02 15:00 UTC, the first free slot. `meta_post.py` gained
page posts (`PAGES["gifts-page"]`): the Facebook line links the page, Instagram says "Link in bio:
our Christmas gift page.", the caption is checked against every gift's bans and may name only their
live prices, and the only allowed video is `reels/brag-output/brag.mp4`. `social_sync.py` counts the
page live while all five gifts are. The owner adds wavebreak8.pages.dev/gifts to the Instagram bio
before it posts.

## Taking payment on our own page without a registered business: researched 2026-11-12 (owner "Yes, research that")
Web searches only, no account opened, nothing asked of any company. No route was confirmed.
| Route | What was read | Verdict |
|---|---|---|
| Payoneer Checkout (the owner already has Payoneer) | Payoneer publishes no eligibility rule that the searches found. Its own sign-up FAQ says an unregistered business signs up as Individual, a registered one as Company; its Checkout page is aimed at businesses. A Shopify forum reply says Checkout is available in Israel | Unknown. Only Payoneer's support can say whether the owner's Individual account may use Checkout |
| Gumroad (it is the seller of record and pays an Israeli bank in shekels) | Its help page "Things you can't sell" lists dropshipping and physical goods the seller did not create | No. Our products are a supplier's |
| Other "seller of record" services (Lemon Squeezy, Paddle, Polar and the like) | Built for digital goods and software; no source found one that takes dropshipped physical goods | No |
| PayPal personal account | PayPal Israel's user agreement says a personal account can receive payment for goods or services, and its help page suggests personal for casual sellers. Community answers say an account used mainly for selling must become a business account, and that the full checkout on a website points to business. On 2026-10-31 the business signup asked the owner for a registration number | Not a dependable base for a store: PayPal can require the upgrade, and money can be held while it checks |
This corrects what Claude told the owner earlier the same day ("a personal PayPal account is not a route"): PayPal
allows casual sales on one; it is steady selling that needs the business account.
**A payment tool does not change the tax question.** Whether steady selling needs a registered file in Israel
is an accountant's answer, whichever tool takes the money.
**One free next step, the owner's:** ask Payoneer's support whether the existing Individual account can use
Payoneer Checkout on a one-product page, and what it needs.
Sources: [Payoneer sign-up FAQ](https://payoneer.custhelp.com/app/answers/detail/a_id/30809/~/signing-up-to-payoneer-faq),
[Shopify forum on Payoneer Checkout in Israel](https://community.shopify.com/t/is-payoneer-checkout-available-in-israel-and-how-to-connect-it/209297),
[Gumroad, things you can't sell](https://gumroad.com/help/article/155-things-you-cant-sell-on-gumroad),
[Gumroad, getting paid](https://gumroad.com/help/article/13-getting-paid),
[PayPal Israel user agreement](https://www.paypal.com/il/webapps/mpp/ua/useragreement-full),
[Stripe on seller of record](https://stripe.com/en-lv/resources/more/seller-of-record).

## 2026-11-24 research: the mask page against its rivals on a phone
Finding `research/findings/2026-11-24-q-0009.md`. Five Amazon rivals of this mask (all $7.99 to $19.98, 1 to 12 ratings) show one price, a delivery date and Add to cart on the first screen. Our /masks first phone screen shows only the 3 pack price in the sticky bar, the sticky bar hides part of the Black Friday line, and delivery reads "7 to 19 days". Ahead of them: 259 ratings and 3,000+ sold. A standalone gag store was not read (Etsy, eBay, Walmart, Target refused). Change to the page waits for the owner's yes.

## 2026-11-28 research: seven own-domain mask stores on a phone
Finding `research/findings/2026-11-28-q-0046.md`. Of 7 stores read (6 refused), only 1 shows a price on the first phone screen, 0 a delivery date, 0 a film; 5 show a star or sold claim, some with counters that changed between reads (not copied). Our /masks first screen already shows three prices, a dated shipping line, real buyer photos and 4.6 from 259 ratings. Gaps left: no film on the first screen; lingo's 2 pack is $10.00 a mask against our 3 pack $10.66 (owner's price call).

## 2026-11-26: mask page fixes (owner "Write the fixes"); 1 to 6 LIVE the same morning, 8 approved, 7 not (owner "Yes 1 to 6 and 8.", docs/owner-decisions.md)
From Mark's carousel of 2026-11-26 (`docs/instagram-saves.md`, last section): his ad test passes, his page test
fails. The mask ad of 2026-11-18 to 2026-11-22: 12.4% clicked (his bar 3%), 0.234 shekels a click; then 369 visits,
1 buy tap, 0 payments. All sources since 2026-11-13 (`python gift_counts.py`): 2,045 visits, 32 buy taps (the
owner's test and our own checks among them), 1 payment, the owner's partner's test, refunded. His bar: about 10%
of visitors add to cart, about 30% of those buy.

The draft (`drafts/masks-v3`) went live 2026-11-26 and was deleted. Phone first screen checked at 390 x 844 in Chromium, as a
plain visitor and as a paid ad visitor.

**In the draft:**
1. **Real buyers' photos first, for everyone.** The live page's note of 2026-11-21 says the script puts them first
   for every visitor not from an ad; no code does, so every visitor opens on an AI-made picture (seen on the live
   file at 390 x 844). The draft puts them first; a paid ad visitor still opens on the ad's chairlift picture.
2. **The prices on the first phone screen.** The three pack tiles (One Mask $18.00, 3 Pack $31.99, 5 Pack $47.99 in
   the sale) now sit fully above the bottom bar; live, they start under it. Done by: the joke line above the headline
   ("Back in my day, we walked up the mountain.") removed, the top pictures narrowed from 86% to 64% of the width
   (the next picture shows more, which also says "swipe"), and two lines shortened to one each.
3. **The top strip leads with the Christmas date:** "Free US shipping · Order by Dec 5 for Christmas" in place of
   "Arrives in 7 to 19 days · 30 day full refund" (both still said under the buttons and in the questions).
4. **The rating line:** "More than 3,000 sold" reads "3,000+ sold". Same fact.
5. **Whose name the buyer sees at checkout,** under the pay buttons: "At checkout you will see our shop's name,
   Wavebreak8. Old Man Winter Co. is its brand." (The owner, 2026-11-18: PayPal showed the seller as Wavebreak8.)
   A buyer who chose Old Man Winter Co. and meets another name at the card step has a reason to stop.
6. **Count where a started payment stops:** the pay buttons send "cancel" when the buyer closes the card or PayPal
   window and "payfail" on an error. Needs both words added to `EVENTS` in `functions/count.js` on publish (the
   counter refuses unknown words). Today 32 started payments end with no trace of why.

**Not in the draft, each needs a yes of its own:**
7. **A free gift that answers the next worry (Mark's reason 5).** The worry: will it come before Christmas. Every
   order gets a printable card on the thank-you page to wrap and put under the tree ("Your old man is on his way"),
   so a late parcel still has a gift on the day. Costs nothing; claims nothing about delivery.
8. **Films that speak to the buyer, not only the laugher (Mark's trap).** One Reel a day whose first line names the
   person buying the gift (the one who has the skier friend), against the films that only make a skier laugh.
   It is the reels-named-buyer question, never read on this brand.

Publish (on the yes): copy the draft's changes into `public/masks/index.html` without the `<base>` line, add the
two words to `count.js`, run `cloudflare/pages/tests`, deploy to both projects (`deploy.sh wavebreak8` and
`deploy.sh oldmanwinterco`), read the live page back on a phone screen. Black Friday's script change (2026-11-27
05:00 UTC) is untouched by the draft.

## 2026-11-26: the Crew Pack offer, DRAFTED (owner "Lets fix our offer the way Alex hormozi would", then "Yes")
Hormozi's rule: raise the value, not cut the price (the owner said no to $24.99 the same day). Draft in
`cloudflare/pages/drafts/masks-v4/` (index.html and thanks.html, each with a `<base>` line that comes out on publish;
`make_printables.py` writes the two PDFs, which go to `public/masks/print/` on publish). Price unchanged.
- **Named stack** under the pay buttons: "The Old Man Winter Crew Pack": three faces (Earl, Walt, Hank, the names the
  page already gives them), two free printables, two guarantees, free US shipping, 7 to 19 days.
- **Printables:** a gift card to wrap ("Your old man is on his way.", To and From lines), and three name cards
  (Earl, Walt, Hank). Downloaded from the thank-you page. A 5 pack buyer gets cards for three of his five faces.
- **"Laugh or it's free":** if nobody laughs, a full refund within 30 days of delivery, keep the masks.
- **"By Christmas or it's free":** ordered by December 5 and arrived after December 24, a full refund, keep the
  masks. The line goes from the page after December 5 with the other Christmas lines.
- **Cost:** each such refund loses the product, about $15.57 for a 3 pack (`product data/own_page_masks.json`
  money, Claude's estimate) plus PayPal's fee. Refunds are the owner's act in PayPal.
- Checked at 390 x 844 in Chromium: no script errors, the Christmas countdown still runs.

- 2026-11-30 (research/findings/2026-11-30-q-0137.md): what US buyers of this mask worry about, from 95 verified reviews: fit first (8 of 83 worded: too big, loose, the printed face does not line up), then "not like the ads" (5), thin fabric (3), never delivered (2). What they want is the laugh from family and co-workers (23), not skiing (2). The mask page answers "not like the ads" with buyers' photos; a fit answer in numbers (a head size) is still missing.

- 2026-12-06 (research/findings/2026-12-06-q-0199.md): the Up Again page (upagaindogs.pages.dev) checked against Edward Sturm's on-page SEO list: no buyer search words in the title or heading, one page at the root with no keyword address, no sharing (og:) or canonical tags, /robots.txt and /sitemap.xml missing (both return the home page), and the site is not in Google Search Console. Searches Google suggests: "dog stairs for older dogs", "dog steps for bed", "bed stairs for older dog". The fix waits for the owner's yes.

- 2026-12-07 (docs/owner-decisions.md, the domain job): the Up Again page's own address is upagaindogs.com, bought by the owner. The page's tags, sitemap and robots.txt name it; www forwards to it; Search Console (Domain property) read its sitemap on the first try and accepted Request indexing; Bing has its sitemap. upagaindogs.pages.dev still serves the page until Google's Merchant Center review passes, then it forwards (calendar up-again-domain-address-move).

- 2026-12-07 (research/findings/2026-12-07-q-0201.md): with upagaindogs.com, the Up Again page can be claimed in ChatGPT Business Hub (verified by a DNS record; a blue check, insights, and a self-uploaded product feed, so ChatGPT shopping no longer waits on the merchants application); keep the Amazon ratings line out of the profile and feed. Smaller: image file names with buyer words, the 6 FAQ answers shown open (weak evidence), one honest stairs-or-ramp page. Each waits for the owner's yes.
- 2026-12-07: Up Again claimed in ChatGPT Business Hub (domain verified by DNS TXT, category Pet store); its product list is https://upagaindogs.com/chatgpt-products.csv (3 colors, $69, no ratings; pay.test.mjs keeps it at checkout's price). Calendar up-again-chatgpt-business-hub.
- 2026-12-07 (owner asked what is measured, not claimed, about being cited by AI answers): strongest first. Google's own pages: no special optimization for AI Overviews or AI Mode, a page needs only to be indexed with a snippet, crawling open, unique useful content (developers.google.com/search/docs/appearance/ai-features); product answers draw on Merchant Center data (the Shopping Graph). Controlled split tests: SearchPilot, 115 tests on 38 large sites, AI impressions from Search Console's generative AI report (Search Engine Journal, 2026-11-30): 12 raised them (median 18%), 5 lowered, 98 no clear change; 7 of the 12 wins added or surfaced content, no losses in that group; tests under 100 AI impressions a day were dropped, so our page cannot run such a test. Lab test: Aggarwal and others, KDD 2024 (arxiv.org/abs/2311.09735): adding cited sources, quotations and statistics raised visibility up to 40% (37% on Perplexity). Correlation only: Ahrefs, 38% of AI Overview citations come from top-10 pages (76% in July 2025), YouTube 5.6% of cited links. Claims only: Neil Patel, Edward Sturm. Bet this points to: Merchant Center approval (in review), then the page's answers to buyers' searched questions added and shown open, with real numbers and a named source; measured, not tested. Waits for the owner's yes.
- 2026-12-09 (owner: where the Up Again brand can stand on its own, "not on eBay": Meta, YouTube, other social, AI engines, marketplaces). What each keeps on one $69 set, cost $26.48 delivered (2026-12-01; read again before ordering), before any payment fee: own page reached from Instagram, Facebook, YouTube, Google Shopping free listings, ChatGPT or Perplexity answers that link out: $0 to the channel, $42.52 kept. ChatGPT Instant Checkout (sale inside the chat): 4% reported for Shopify merchants from 2026-01-26 (press, not an OpenAI rate card; nothing found for others), about $2.76, $39.76 kept. Amazon US: 15% pet referral ($10.35) plus $39.99 a month (Professional) or $0.99 a sale (Individual), $31.18 to $32.17 kept, beside the ZOMISIA twin at $36.99 with Prime. Walmart Marketplace: 15% pet ($10.35), no monthly, $32.17 kept; whether an Israeli seller is accepted was not found. Closed, as recorded 2026-11-29: Meta Shops (closed to Israeli businesses), TikTok Shop (needs a US company with a US person owning 25%), YouTube Shopping for our own store (needs the Partner Program). Read beside it: on the own pages since 2026-11-13, 32 buy taps and 1 payment (a test, refunded); PayPal's card fields are not eligible for this Israeli account (2026-12-08, decision 7), and what a US buyer sees on the PayPal screen has never been read. Channels with their own checkout (Amazon, Walmart, ChatGPT Instant Checkout) would not pass through it.
- 2026-12-09, correcting the line above (read the same day): Up Again's checkout is not the mask pages' leak. Its page loads PayPal's script with enable-funding=card; the card button is eligible (paypal.Buttons({fundingSource: CARD}).isEligible() true) and, tapped in the owner's Chrome from Israel, it opened PayPal's card form on the page itself, card number, expiry, code and billing address, with no PayPal log in. Nothing was typed; the form was closed. A US buyer's screen is still not read, but there is no sign it differs. The 32 buy taps with 1 payment were mostly the mask pages' older PayPal buttons (read 2026-11-14: a log in screen, no card button). Up Again's own number is 0 buy taps in its visits since 2026-12-03 (gift_counts.py --up-again, our checks left out): buyers leave before checkout, at the page or the offer, not at the payment.
