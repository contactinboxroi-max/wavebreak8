# Instagram as income: the plan, second version (2026-11-14, late evening)

The owner asked on 2026-11-14 what it would take for the three brand Instagram accounts (@eveningstitchco,
@oldmanwinterco, @signedlovedad) to become a reliable source of income, for a free way to make high end
content, and for the plan with its reasons. The first version (same day, commit 0163641f) was answered with
"This plan and this post are not good enough. Go all out", and later "useful repos, skills or tools in general,
you can use them". This version replaces it. What changed: the store's own ads and pages were read live, what
knitters post was looked at first hand, and three films were built instead of one.
**Nothing here is approved and nothing was posted.**

## 1. What our own numbers say (read live, 2026-11-14 about 20:25 UTC)

**We have been buying clicks, and the clicks do not read the page.**

| Ad (mask page campaign 120252255240240383) | Spent | Seen | Link clicks | Per click |
|---|---|---|---|---|
| The film | 37.59 shekels ($11.88) | 1,368 | 214 (15.6 in 100) | $0.056 |
| Still, direct | 36.34 shekels ($11.49) | 1,627 | 108 | $0.106 |
| Still, indirect | 35.80 shekels ($11.32) | 1,689 | 61 | $0.186 |

Dollars at 3.1629 shekels, the rate on file since 2026-11-07 (`product data/outside_spend.json`). The film
holds: 21.1 in 100 watch 3 seconds, 68.8 in 100 of those watch to the end, 13.0 seconds on average. Its money
went to men aged 55 to 64 (21.15 of 37.59 shekels) on the Facebook feed (33.46 of 37.59). The necklace page
campaign: 127 clicks for 80.51 shekels ($25.45).

Then the page (`python gift_counts.py`, same hour):

| Day | Visits from the mask ads | Reached the buy button | Picked a pack | Tapped buy |
|---|---|---|---|---|
| 2026-11-13 | 122 | not counted yet | not counted yet | 3 |
| 2026-11-14 | 298 | 5 | 1 | 0 |

The step counting went live at 09:11 UTC on the 14th, so some of the 298 came before it and the true share is
a little higher than 5 in 298. It is still tiny. The necklace page: 74 ad visits on the 14th, no taps.

Three causes, all checked in the code and the ad account:
1. **Every ad is set to the Traffic goal, paid per link click** (`meta_ad.py` builds `OUTCOME_TRAFFIC` with
   `LINK_CLICKS`). Meta then finds people who click, not people who buy. A 15.6 in 100 click rate is the mark of
   that. Mark's own rule is the Sales goal, tuned for purchases; the store's note on why we did not
   (`docs/mark-videos-findings-2026-11-07.md`) says eBay gives no tracking code. The own pages do: the mask page
   already reports the page view, the buy tap and the purchase to Meta. So the reason is gone.
2. **The first buy button sits 68 in 100 of the way down the mask page.** A visitor who came from a 13 second
   funny film meets a long article and leaves.
3. **The clicks are cheap enough that they could still pay.** At 5.6 cents a click the film ad breaks even
   if about 1 visitor in 370 buys a 3 pack. So the ad is not the waste. The page's first screen is.

## 2. The money math (the 3 pack keeps about $20.89, the 5 pack about $32.21: estimates in
`product data/own_page_masks.json`, not yet from a real payment)

What a visitor may cost before an order loses money:

| Of 100 visitors, buy | 3 pack | 5 pack |
|---|---|---|
| half of one | $0.10 a visitor | $0.16 |
| 1 | $0.21 | $0.32 |
| 2 | $0.42 | $0.64 |
| 3 | $0.63 | $0.97 |

The charter's goal is $250 kept a month by 2027-04-30. That is 12 three packs a month. At 1 buyer in 100 it
is 1,200 visitors a month, 40 a day. Paid alone that is thin: every cent a visitor costs comes off $0.21. So
income that lasts needs three things at once: **free visitors** from posts people send on, **a bigger order**
(the 5 pack, two lights), and **a page that sells on its first screen**. That is the whole plan below.

## 3. The plan: four parts, in this order

**Part 1. Make the page sell on the first screen (this week, before any new content matters).**
- A short offer at the very top of each page: the picture, the price, the button, the refund promise. The long
  story stays below for those who want it.
- A buy bar that stays at the bottom of the phone screen while the visitor scrolls.
- Measure: of 100 ad visitors, how many reach the buy button. Today about 2. Target 40.
- Each page change is its own yes. The necklace page waits until after its 2026-11-16 read.

**Part 2. Stop paying for clickers.** The next ad for an own page is built on the Sales goal, tuned to the buy
tap first (there are no purchases yet for Meta to learn from) and to the purchase once a few exist. Same
budget, same stop rule ($35 with no sale). It needs a small change in `meta_ad.py`, which builds paused; the
owner switches on. Mark's warning stands: at about $5 a day Meta learns slowly, so this shows direction only.

**Part 3. Each account becomes a small show, not a shop window.** One repeating series per brand, made with
code for free, built to be sent to a friend (section 4). Three posts a week on each: the series film, one
proof post, one tile or carousel of the same joke. The week's nine are made in one batch, approved in one
reply, posted through Chrome.

**Part 4. Things that pile up over time.** Buyers' own photos (with their written yes), a free knitting
chart given for an email address once the owner wants a list, free samples to small creators (costs product,
the owner's call), and the light's page going live.

## 4. The three series, each with its first film made

All three are drawn frame by frame by code on this computer, sound included, with no paid tool:
`brand/reels/studio.py` holds the shared tools, one file per film. The first sample of the evening
(`light_on.py`) is deleted; these replace it.

| Brand | The series | First film | Why someone sends it |
|---|---|---|---|
| Evening Stitch Co. | **Knitted words.** A swatch knits itself, stitch by stitch, into something every knitter says. | `brand/reels/evening-stitch/just-one-more-row.mp4` (19 s). "Every knitter's favorite lie" knits into JUST ONE MORE ROW while the clock runs from 9:04 PM past 1 AM and the room goes dark. A stitch drops unseen. The neck light clicks on and shows the hole. The rows rip back and knit again in the light. | It is their own joke, and it is satisfying to watch. |
| Old Man Winter Co. | **Grumpy reviews.** Old Man Winter reviews ski trip things, one star each. | `brand/reels/old-man-winter/grumpy-reviews.mp4` (13 s). Four real buyers in the masks (the photos already posted) review the lift line, apres-ski and your goggle tan with one star, then the mask with five. | It is a joke to tag the ski crew in. |
| Signed, Love Dad | **How dads say I love you.** The things a dad says instead. | `brand/reels/signed-love-dad/dads-dont-say.mp4` (13 s). "Did you check your tires? Text me when you land. You need money?" write themselves in gold, then the card that says the rest (the supplier's real photo, ribbon and flowers named as not included). | Daughters send it to dads. Dads see themselves. |

The knitting film also gives a second post for free: its 26 by 43 stitch chart
(`brand/posts/evening-stitch/chart-just-one-more-row.png`). A chart is what knitters save. It has not been
knitted by anyone, and it says so.

Checked before building, in the owner's Chrome on Instagram (keyword "knitting humor", 2026-11-14): among the
first 24 posts were two about black yarn and failing eyesight, one about saying "just one more row" 45 minutes
ago, one about late night knitting, and several "tag that person" jokes. Their likes were small (7 to 501) and
that search ranks by words, not by size. So the jokes are the crowd's own. It proves nothing about reach.

The openings follow the store's hook rules (`Skill(hooksmith)`): one viewer named in the first second, an
open question the film answers, no invented proof, nobody insulted.

What was not checked: I cannot hear, so all three sound tracks are unheard by me. No film has been through
Instagram's compression. The dad lines and the reviews are our own writing, read by no buyer yet.

## 5. The one metric, and the gauges that feed it

**Paid orders per 100 people Instagram sends to a page** (posts and ads together). Today 0.

| Gauge | Today | First target | Read with |
|---|---|---|---|
| Of 100 ad visitors, reach the buy button | about 2 | 40 | `gift_counts.py` |
| Of 100 visitors, tap buy | 0 on the 14th, 2.5 on the 13th | 5 | `gift_counts.py` |
| Of 100 visitors, pay | 0 | 1 | PayPal, the thank-you page |
| Sends per 100 people reached, per post | unread | best post of the week | Instagram insights (needs business accounts) |
| Film watched to the end | 68.8 in 100 of 3 second viewers (the mask ad film) | hold it above 50 | `meta_ad.py read` |

## 6. What becomes an ad

A post becomes an ad when all are true: it is 3 days old and 200 people saw it; it has the most sends per
reach of that account's last 10 posts; it can run honestly (AI pictures labelled, no cigarette face, buyers'
written yes for their photos); and the page it sends to has passed the first screen fix. It runs as the same
post, on the Sales goal. Each ad is its own yes. If no post reaches 200 people in two weeks, free reach is too
thin for a new account, and the choice becomes a small paid push or free samples to creators: the owner's.

## 7. Why would people buy from us

Not on price or speed: the same goods are cheaper and faster on Amazon (the neck light is $20 to $30 there
against our proposed $39.99). So the offer has to be more than the item:
- **A brand that is one of them.** A knitter buys from the account that made her laugh about frogging at 1 AM.
- **A bundle Amazon does not have.** The crew pack of masks. Two lights, one to keep and one to give. With
  the light, the "knitted words" charts as a free extra that costs us nothing to give.
- **No risk.** 30 days, full refund, return shipping paid, as the mask and necklace pages already promise.
  The light's page would need the same from the owner.
- **Honesty nobody else shows.** Real numbers with dates, what unhappy buyers said, AI pictures labelled.

If the first screen is fixed and good visitors still do not pay, the honest reading is that this is not
enough at these prices, and the price or the product changes before more content is made.

## 8. The next 90 days, with stop lines

| By | What must be true | If not |
|---|---|---|
| 2026-11-21 | First screen fix live on the mask page; first Sales goal ad built paused; three accounts on business | Nothing else moves until these do |
| 2026-12-14 | 40 in 100 ad visitors reach the button; the first payment; 36 posts out; sends being read | Change the page again, not the content |
| 2027-01-14 | 1 paid order per 100 visitors on at least one page; one post running as an ad | Change the price or the product on that page |
| 2027-02-14 | One brand keeps at least $100 a month after its ad cost | Close the weakest account and put its hours into the strongest |

The masks and the necklace are Christmas gifts and their order cut off is in early December, so their
real test ends there. The knitting light has no season.

## 9. What was researched, and what could not be

- Read first hand: the ad account, the page counts, the page's code, Instagram's own search, Higgsfield's
  balance (7 credits, unlimited not active; its "unlimited" is a slow queue on its website for a set time).
- From web searches the same day (reported by others): Instagram's head named watch time, likes per reach and
  sends per reach as the top signals in January 2025, sends weighing most for people who do not follow you;
  original content is favoured; typical engagement is about half of one follower in 100 per post; a link can
  be tapped only in the bio, a Story sticker or a message; a buyer's picture needs written permission before
  it runs as an ad. Sources: buffer.com/resources/instagram-algorithms,
  later.com/blog/how-instagram-algorithm-works, Socialinsider and Emplifi benchmarks, higgsfield.ai/blog.
- Could not be done: a ranked study of the best performing Reels in each crowd. The tool for it (vidIQ) has
  0 credits until 2026-12-03.
- Free tools the owner allowed that are worth adding next, none installed yet: Kokoro (a free spoken voice,
  business use allowed, as reported) for narrated films.

## 10. What waits for the owner

1. Yes or no to Part 1 on the mask page: a short offer on the first screen and a buy bar that stays.
2. Yes or no to Part 2: the next own page ad on the Sales goal.
3. Which of the three films may be posted (each is its own yes), after the owner has listened to them.
4. On the phone: the three accounts to business accounts, and the bio links.
5. Still open from earlier: the word tiles, the Christmas date on the mask page, the light's price and
   PayPal button.
