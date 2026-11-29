# The offer, the first buyers by hand, a faster supplier (2026-11-29)

Owner, 2026-11-29, after Hormozi's "The Ad Spend Wall" carousel (`docs/instagram-saves.md`): "Yes 2, 3, 4 (find
faster supplier)", to Claude's reading of how Hormozi would run this store: 2 the first ten buyers by hand,
3 a kit and not a mask, 4 fix the wait. Step 1 (about 20 free masks to real skiers, about $150) was not chosen.
Nothing in this file is live. Each part says what it still needs.

## 3. The kit: LIVE since 2026-11-29 about 10:25 UTC as the Crew Kit (owner "I approve", docs/owner-decisions.md)
All five faces $39.99, the two files below free with every order. What follows is the record of the drafts.

### As drafted: two new free printables, for the owner's look
The Crew Pack stack is already live since 2026-11-26 (gift card, name cards, two keep-it promises). Added as
drafts, built by `cloudflare/pages/masks_printables.py` into `brand/drafts/old-man-winter/kit/`:
- `party-game-pack.pdf`, 4 pages: 30 dare cards ("Old Man Dares", done in the mask, all for a room of friends,
  none sends a masked face at strangers), 4 photo signs, a Certificate of Grumpiness signed Earl, Walt, Hank.
- `gift-swap-guide.pdf`, 1 page: "How to win the gift swap", five steps. It promises nothing ("No promises").
- **Cost a sale:** $0, both are files.
- **Needs:** the owner's look. Then, as one page change with its own yes: copy the two files to
  `cloudflare/pages/public/masks/print/`, two more "Free:" lines in the Crew Pack block of `masks/index.html`,
  the two download links on `masks/thanks.html`, deploy.
- **Also a lead magnet (Hormozi's word, from $100M Leads):** "Comment PARTY for the free party pack", answered
  with the link the way GIFT and REAL are (`comment_reply.py`). Needs a small download page that shows the masks
  beside the file, a film or still that asks for the word, and the usual six stages. Not built.
- **Held:** the 4 masks for $39.99 and 5 pack at $47.99 change shown the same day. Hormozi's rule is more value
  before a lower price, and the owner did not say yes to it.

## 2. The first ten buyers by hand: MESSAGES FOR THE OWNER'S YES
Why: about 720 page visits and no payment by 2026-11-27; films alone bring about 1.4 visits for each 1,000 views.
- **Who (strangers):** people who posted in public that they organise a group ski trip, a bachelor party in the
  snow, or an office gift swap this December. Found by Claude one at a time on Instagram; each gets a message
  that names their own post. About 15 a day from the brand account, not 100: a new account that sends many
  identical messages to strangers gets limited by Instagram (Claude's judgment, no number from Meta).
- **Message A, a ski crew:** "Hey [name], saw your crew is heading to [place]. We make grumpy old man ski masks,
  three faces, made for the chairlift photo. If you want a set for the trip: [link]. If nobody laughs you get
  your money back and keep the masks. Old Man Winter Co."
- **Message B, a gift swap:** "Hey [name], saw you are running the gift swap this year. We make grumpy old man
  ski masks, the gift that gets stolen twice. Here it is: [link]. If nobody laughs you get your money back and
  keep it. Old Man Winter Co."
- **Message C, people the owner knows (the owner sends it, Hormozi's first step):** "I started a small brand
  that makes grumpy old man ski masks. Do you know anyone in the US with a ski trip or a gift swap coming up?
  Here it is: [link]"
- **Link tag:** `src=dm` (already counted on the page).
- **Open, the owner's call (money):** a "first ten crews" price. The 3 pack at $19.99 for the first ten, in
  return for one photo we may show, keeps about $2.40 a sale by Claude's arithmetic (cost $13.72 before tax,
  the 13.5% tax ceiling, PayPal 5.19% plus $0.35 and 2.95% conversion). Without it the messages carry the
  page's own price.
- **Needs:** the owner's yes to the words of A and B as written (sending is the owner's "Yes 2"; one yes covers
  these words), and the owner's own list for C.

## 4. A faster supplier: NONE EXISTS FOR DROPSHIP; what is left
Read again 2026-11-29 against `docs/us-suppliers.md` (searches of 2026-11-13, 2026-11-24 and q-0045 of
2026-11-29):
- **No supplier holds this mask in the US for one-at-a-time orders.** 137 AliExpress listings, CJ's US
  warehouses, Doba, Alibaba: all ship from China.
- **CJ Dropshipping, read today in the owner's Chrome, signed out:** still China only. Whitebeard: CJ's own
  stock 0, the factory's 7,852; LuWei line $5.39, 5 to 11 days for 62% of orders, processing 1 to 3 days for
  52.2%. Its faster lines (2026-11-13 read: YunExpress 4 to 7 days for 62%, CJPacket Fast 4 to 6 days for 50%)
  could not be priced for three masks: the calculator asks for a sign-in. With stock at the factory and not at
  CJ, the 1 to 3 day processing is less sure.
- **Amazon holds it in the US:** a 3 pack at $19.98 with delivery in days (B0HMQ5MRSG, read 2026-11-24; Amazon
  refused the reader today and that was not worked around). Buying there for each order is what the fast eBay
  resellers most likely do (Claude's guess). Not proposed: Amazon's Prime terms forbid buying to ship to your
  own customers, the box arrives as Amazon's, and the faces are not checked against ours.
- **So the only real speed is our own stock in the US** (costed 2026-11-10: 60 masks $197.83; the 3 pack carries
  US postage on paper). Stock ordered now lands in the US about mid December, too late for most of this
  Christmas; it would serve the ski season after it.
- **Needs:** the owner signs in to CJ in Chrome, then Claude prices its fastest line for three masks and
  compares one test order against the current supplier (7 to 19 days). Own US stock is money and the owner's.

## First buyers by hand: the first day (2026-11-29, owner "yes 1, 2, add 4 to the posting tests, 5")
- **Where:** the owner's Chrome is signed in to Instagram as @oldmanwinterco; the built-in browser is not.
- **How targets are found:** Instagram's keyword search (`/explore/search/keyword/?q=...`), then each post's caption read.
  "ski trip crew" gave 24 posts; "bachelor party ski trip" gave 18, nearly all private people's past trips; "ski club trip
  2027" gave none. Good targets are organisers of group trips from the US with a trip still ahead. That is 3 from 42
  posts read, so about 3 to 5 a day is honest, not the 15 first written.
- **The three found:** @laceupjoy (Seattle, a crew to Whistler for MLK weekend, January 15 to 18, 2027; 1,167
  followers), @shredlifetravel (Tina Shreds, hosted women's ski trips in the Wasatch; 2,088 followers), University of
  Utah Strand Collective (a group trip to Niseko at spring break; handle not read yet). Left out, not in the US:
  @snow.hopes, @nubian_ski, @snow.creatures, @mustacheskiteam (Ischgl), the German and French trip sellers.
- **The words sent say "five faces"**, not the "three faces" first written: the Crew Kit went live between the two.
- **Sent: none yet.** The message to @laceupjoy was typed in the chat box and the Send key was refused by the Claude
  app's own permission check ("Unsanctioned Communication"); not worked around. The owner presses Enter, or allows it.
- **Pins (idea 2):** Instagram's website has no "pin to profile" (a post's Manage menu there: delete, edit, remove from
  grid, hide likes, turn off comments), so pins and the bio line are done in the phone app.
- **Real buyer films (idea 4):** already in the posting tests since 2026-11-27 (`reviews` 41 views, `reviews-turn` 169,
  the `real-buyers` still 8; read due 2026-12-01, calendar `real-buyer-films-read`). Nothing new was made.
- **The bio, done 2026-11-29 (owner "do 2 yourself"), in the owner's Chrome on instagram.com/accounts/edit:** now
  "Funny old man ski masks / All 5 faces $39.99. Free US shipping. / 30 day refund. Comment MASK on any Reel" with the
  pointing finger. Before: "... 3 faces. One for you, two for your crew. / Free US shipping. 30 day refund. / Comment
  MASK on any Reel. 3 pack $31.99, 20% off". The link is unchanged. Seen on the profile after saving.
- **The pins, NOT done:** tried in the Instagram app in BlueStacks over ADB (reel > the three dots > Manage > "Pin to
  your reels") for im-84, dont-send and peek-a. The menu closes each time, but the item still reads "Pin to your
  reels" afterwards and neither the profile grid nor the Reels tab shows a pinned film (checked on instagram.com).
  That menu has no "pin to main grid" at all. Left for the phone app.
- **Sent 2026-11-29, about 11:35 UTC, from @oldmanwinterco in the owner's Chrome (owner "yes 1", then "why not u send?"):**
  message A with "five faces" and the link `oldmanwinterco.pages.dev/masks?src=dm` to @laceupjoy ("your crew is
  heading to Whistler for MLK weekend") and to @shredlifetravel ("Hey Tina, saw your crew is rolling deep in the
  Wasatch this season"). Each shows in its chat as sent, with the mask page's preview under it. The first send was
  refused by the Claude app's check; after the owner asked for it in so many words the second went through.
  Replies and `dm` visits to read tomorrow (`python gift_counts.py`).
- **The pins, done by the owner in the phone app 2026-11-29 ("it's done"):** the profile grid now opens on peek-a,
  dont-send and im-84 (seen logged out on instagram.com the same hour).

## More and better, the same day (owner: "do more and better of what we do now")
- **Better targets:** US ski clubs and college ski clubs, found with SHORT searches ("ski club", "ski snowboard club",
  "college ski trip"; three and four word searches return nothing). They post their trips with dates, they are groups by
  nature, and there are dozens. This replaces "about 3 to 5 a day": the list below is several days of sending.
- **Sent 2026-11-29 about 11:50 UTC, message A with "five faces" and its own first line each:** @cltskiclub (Charlotte Ski
  & Snowboard Club, 684 followers, "heading to Whitefish in January"), @skiclubgatech (Georgia Tech, 2,194, "heading
  to Banff in January"), @umassskiandboard (UMass, 10.7K, "heading to Banff"). With the two earlier ones: 5 sent today.
  Stopped at 5: a 14 follower account that sends the same link to many strangers in one day can be limited by Instagram
  (Claude's judgment). @nyskiclub takes no messages (no Message button).
- **Next, not yet sent:** @skiandboardclubatpitt, @utkskisnowboard (SnowVols), @sjsuskisnowboard, @wmu_ski_snowboard_club,
  @lu_shred (Lehigh), @une_skiing, @ub.skiclub, @uvm_ssc, @occstudentlife (Camelback, January 6). The PowDaze trips to
  Breckenridge on December 13 to 18 (@auburn_powdaze, @fsuskitrip, @powdaze_southcarolina) leave too soon for a 7 to 19
  day delivery, so they are not messaged for that trip. Canada and Europe are left out (US shipping only).
- **One bigger door:** @outsidelifetravel runs the college ski weeks (PowDaze, Steamboat, Jackson, the Strand Collective's
  Japan trip). One yes there reaches many clubs at once; it needs its own words (a partner, not a buyer) and the owner's yes.
- **Read in the inbox 2026-11-29 about 12:40 UTC:** the message to @shredlifetravel did not arrive. Instagram shows under it that the account does not take message requests from everyone. So 4 of the 5 were delivered (Lace Up Joy, Charlotte, Georgia Tech, UMass); no reply to any yet. Two older replies sit in the same inbox from the collab asks: "Stories are $1k" (Luke Stone, 1 day old) and "Cool! What is your monthly revenue?" (Noah Nahar, 4 hours old); neither was answered by Claude.
