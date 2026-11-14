# Instagram as income: what it takes, the free content method, the plan (2026-11-14)

The owner asked three things on 2026-11-14: what it would take for the three brand Instagram accounts
(@eveningstitchco, @oldmanwinterco, @signedlovedad) to become a reliable source of income, a way to make free,
high end, original content if Higgsfield is not really unlimited, and the plan with its reasons, its one metric,
what becomes an ad and why anyone would buy from us. This is the full record. The chat answer was kept short on
the owner's word ("make it short and light"). **Nothing here is approved yet and nothing was posted.**

## 1. The short answer

- Instagram alone will not pay us. A small shop's account earns when three things are true together: the page
  the visitor lands on takes payments, the posts are ones people send to each other, and the best posts get
  paid reach as ads. Today the first is false, so it comes first.
- Free, high end content is possible on this computer with code. One sample film is made as proof
  (`brand/reels/evening-stitch/light-on.mp4`, made by `brand/reels/light_on.py`, no paid tool, nothing new
  installed).
- The one number to steer by: **paid orders per 100 people Instagram sends to a page.** Today it is 0 of 417.

## 2. What the research says (web searches, 2026-11-14; reported by others, not measured by us)

| Finding | Source as read | What it means for us |
|---|---|---|
| Instagram's head, Adam Mosseri, named three signals in January 2025: watch time, likes per reach, sends per reach. Sends weigh most for reaching people who do not follow the account. | buffer.com/resources/instagram-algorithms, later.com/blog/how-instagram-algorithm-works | A new account has no followers, so the post that gets sent is the post that travels. |
| Original content is favoured. Accounts that mostly repost other people's content are reported to be left out of recommendations after 2026-04-30. | the same two guides | Supplier films alone will not carry an account. Our own made films will. |
| Typical engagement is small: about 0.30% to 0.48% of followers per post; carousels 0.55%, Reels 0.52%, single pictures 0.37%. | Socialinsider and Emplifi benchmark reports, as quoted in search results | Followers are not income. 1,000 followers is about 5 people reacting to a post. |
| A link can be tapped in only three places: the bio, a Story link sticker, a direct message. Captions cannot carry one. | the same guides | Every post needs one clear path: "link in bio", or "comment a word and we send it". |
| Small shops grow by sending free product to 20 to 50 small creators a month, and by reposting buyers' own posts. A buyer's picture needs written permission before it runs as an ad. | shop guides in search results | Buyer and creator footage is the content we cannot make with code. It costs product, so it is the owner's call. |
| Higgsfield "Unlimited" is a slow one at a time queue on named models, for a limited time, with fair use limits. One guide says it runs only on higgsfield.ai, not through a connection like ours. | higgsfield.ai/blog/seedance-unlimited, aliteq.com/higgsfield-unlimited-explained, dev.to (dineshstack) | The owner's guess was right: it is not free generations for us. |

Higgsfield, read first hand through the connection the same day: plan "ultra", **7 credits left** (10 at the
start; 6 pictures cost 0.5 each), unlimited not active. 7 credits is about 14 more pictures and no video.

## 3. Where we stand (our own numbers)

- The two own pages (masks, daughter necklace): **417 ad visits, 10 buy taps, 0 payments**, read 07:55 UTC on
  2026-11-14 (`product data/autonomy/calendar.json`). The counting between the visit and the tap went live at
  09:11 UTC the same day, so the 2026-11-15 and 2026-11-16 reads will show where people stop.
- This month so far: Meta ads $135.44, and eBay profit minus $2.75 (`python inbox.py`, 2026-11-14).
- The three accounts opened today. Nine first posts and one Reel are live, nine word tiles wait for a yes.
  **Their reach is not read yet**, and sends cannot be read at all until each account is switched to a
  business account (free, in the phone app, the owner's step).
- The knitting light's page is a draft and is not live. Its price, its PayPal button and a second supplier are
  open (`docs/brands-2026-11-14.md`).

So the leak is after the click, not before it. More posts will not fix a page that 417 people left.

## 4. The free content method: a small studio made of code

Everything below runs on this computer with tools already on it (Python with Pillow, numpy, OpenCV, ffmpeg).
Nothing was installed for the sample.

| Kind | How it is made | Cost |
|---|---|---|
| Films (Reels) | Drawn frame by frame in code: light that spreads, slow camera push, words that rise, numbers that count up, dust and film grain. Sound made in code too (click, chord, bells), so there is no music licence to keep. | free |
| Word tiles and carousels | `brand/posts/make_tiles.py`, `compose_carousel.py` | free |
| Real pictures, restyled | Supplier and buyer photos cut out from their background (rembg, already here) and set in the brand's own colors | free |
| Music, when wanted | The two Mixkit tracks already licensed in `reels/music/README.md` | free |
| A spoken voice, if the owner wants one | Kokoro, a free voice that may be used for business (Apache 2.0 licence, as reported). Not installed; about 350 MB | free |
| Hero pictures code cannot draw | Higgsfield, from the 7 credits left | about 14 pictures, then nothing |

The sample, "the light turns on" (10 seconds, 1080 x 1920): the knitting picture sits in the dark with the
words "Dark yarn. Dim room. Where did that stitch go?", a click, the two lamps come on and the light spreads
over the stitches ("There it is."), then the number counts up to 188 with "of this light's 200 newest buyer
ratings are 5 stars" and five stars. The picture is AI-made and says so on screen. Frames:
`brand/reels/evening-stitch/light-on-sheet.jpg`.

What was not checked: I cannot hear, so the sound is unheard by me (the owner's ear decides, as with every
film), and the film has not been through Instagram's own compression.

What code cannot make: a real hand holding the real product. One sample of each product filmed on a phone
would lift every film above anything a tool can draw. It costs one unit and a delivery wait, so it is the
owner's call.

Each brand gets its own repeating film idea, so the accounts do not look alike:
- **Evening Stitch Co.**: "the dark test". The same reveal with a different dark yarn each time (navy, black,
  bottle green), and a count the stitches game in the dark half.
- **Old Man Winter Co.**: buyers' own photos cut out and dropped into ski trip scenes, in loud red and white,
  with one deadpan line each. Never the cigarette face in an ad.
- **Signed, Love Dad**: the card's own words appearing one line at a time, as if written, on black and gold.

## 5. The plan

1. **First, the page.** Read the counts on 2026-11-15 and 2026-11-16 (already in the calendar) and fix the
   step where people stop. No new ad money goes to a page before it has taken a payment, beyond what the
   owner has already approved.
2. **Three posts a week on each account, all from the code studio**: one film, one proof post (a number, a
   buyer's words, what unhappy buyers said), one post made to be sent to a friend. I make the week's nine
   in one batch, the owner approves the batch in one reply, I post them through Chrome.
3. **Read every Monday**: for each post, people reached and sends (needs the business accounts), and for each
   page, visits and payments (`python gift_counts.py`).
4. **The best post of the week may become an ad** (rule in section 7). Each ad is its own yes.
5. **Four weeks, then a decision on 2026-12-12** for each account: keep, change or stop. The masks and the
   necklace are Christmas gifts and their order cut off falls in early December, so their test is really
   three weeks. The knitting light has no season.

Why this plan and not "post more and grow followers": followers react at about half a percent, the link sits
only in the bio, and our own 417 visits already showed the problem is the page. Free code content lets us try
many ideas for nothing and spend money only on the ones buyers already chose.

## 6. The one metric

**Paid orders per 100 people Instagram sends to a page** (posts and ads together). Today: 0 of 417.
First target: the first payment. Then 1 in 100, read weekly. With numbers this small one week proves little,
so the decision date is four weeks out, not one.

One early signal picks which posts deserve attention, because orders come too slowly to judge a single post:
**sends per 100 people reached.**

## 7. What becomes an ad

A post becomes an ad only when all four are true:
1. It is at least 3 days old and at least 200 people saw it.
2. Its sends per reach is the best of that account's last 10 posts.
3. Its product's page has taken at least one payment (or it runs on test money the owner already approved).
4. It can legally and honestly run: AI pictures labelled, no cigarette face, any buyer's picture has that
   buyer's written yes.

It runs as the same post, not a copy, so its likes and comments stay with it. If no post reaches 200 people
in the first two weeks, that is the finding: free reach is too thin for a new account, and the choice
becomes a very small paid push or free samples to small creators. Both cost money, so both are the owner's.

## 8. Why would people buy from us

Not on price and not on speed. The same goods sell for less on Amazon and AliExpress (the neck light is $20
to $30 on Amazon against our proposed $39.99) and our delivery is slower. What we have:
- **A brand for one crowd.** A knitter's light from a knitting brand, not reading light number 400 in a list.
- **Honesty nobody else shows.** Real numbers with their dates, what the unhappy buyers said, AI pictures
  labelled, buyers' own photos.
- **A promise that removes the risk.** The mask and necklace pages give 30 days, full refund, return shipping
  paid. The light's page would need the same from the owner.
- **One sharp reason each.** Evening Stitch: you can see dark yarn at night without lighting the room.
  Old Man Winter: the joke gift for the ski crew, in packs. Signed, Love Dad: one version of the card, so the
  wrong one cannot be sent (4 buyers in 100 rival reviews got the wrong version).

If the page reads still show nobody paying after the fix, the honest conclusion is that these reasons are not
enough at these prices, and the product or the price changes before any more content is made.

## 9. What waits for the owner

- Yes or no to the plan, and to the sample film as the style.
- On the phone: switch the three accounts to business accounts (free) and add the bio links. Without the
  switch, sends per reach (section 6) cannot be read.
- Whether to buy one sample of each product to film (the biggest lift code cannot give).
- Still open from earlier today: which word tiles to post, the Christmas date on the mask page, the light's
  price and PayPal button.
