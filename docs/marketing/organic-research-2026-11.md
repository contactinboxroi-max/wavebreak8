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

## 1. Facebook against Instagram (read 2026-11-10)
**The plain answer: neither platform sent anyone to a listing.** From 2026-10-14 to the read on
2026-11-10 at 10:18 UTC, the 110 posts earned 0 Facebook link clicks and 0 Instagram bio taps.
Instagram showed the posts far more often than Facebook did: 1809 views against 301.

The split before it, 2026-09-29 to 2026-10-13: 18 Instagram bio taps (read again today, still 18)
and 0 Facebook link clicks.

### Totals by format
| Format | Posts made | Posts with numbers | Facebook link clicks | Facebook views | Instagram views | Instagram reach | Instagram saves | Instagram shares |
|---|---|---|---|---|---|---|---|---|
| Reels | 15 | 14 | not counted by Meta | 214 | 1099 | 984 | 2 | 0 |
| Carousels | 78 | 73 | 0 | 65 | 594 | 170 | 0 | 0 |
| Single photo posts (Etsy designs) | 17 | 17 | 0 | 22 | 116 | 52 | 0 | 0 |
| Feed posts together (carousels and photos) | 95 | 90 | 0 | 87 | 710 | 222 | 0 | 0 |
| All posts | 110 | 104 | 0 | 301 | 1809 | 1206 | 2 | 0 |

What the totals say, and no more:
- **Reels are where the views are, on both platforms.** A Reel's middle (median) count was 113.5
  Instagram views and 3 Facebook views; a carousel's was 7 and 1; a single photo post's was 6 and 1.
- **158 of the 214 Facebook Reel views came from one Reel** (post 136, the travel underwear bag,
  2026-11-04). The other 13 Reels with numbers had 56 Facebook views between them.
- **Saves and shares:** 2 saves in all, both on one Reel (post 115, the closet hanger, 2026-10-26).
  No post was shared.
- Facebook feed posts carry the one tap link, and 90 of them with numbers drew 87 views and 0 link
  clicks. So the one tap link has not been tested yet: almost nobody on Facebook saw it.

### What these numbers cannot say
- **A Facebook Reel has no link click that Meta counts.** The 0 Facebook link clicks is from the
  95 feed posts only. Reels are "none counted", not zero.
- **Instagram bio taps are counted for the whole account, never per post or per format.** The 0 is
  for every day from 2026-10-14 to 2026-11-10 together and cannot be tied to any post.
- **6 posts were removed and have no numbers** (posts 122, 123, 151, 152, 154, 178: five carousels
  and one Reel). Meta keeps nothing for a removed post, so every total leaves them out.
- For each feed post Meta returned an empty list of click types, which the tool reads as 0 link
  clicks. That is Meta's way of saying no click of any kind was recorded.
- Views and reach are to date, not at a fixed age: the oldest post here is 27 days old, the newest
  9 hours. Reach, saves and shares are Instagram only.
- The tool's own summary line (`python meta_post.py stats 2026-10-14 --by-format`) stopped twice
  on a passing Meta error ("An unexpected error has occurred. Please retry your request later"),
  on a different post each time. These numbers were read post by post with the same Meta calls
  and a retry, nothing written to Meta.

### Every post
"none counted" means a Facebook Reel, where Meta counts no link click. "removed" means the post is
gone and Meta keeps no numbers for it.

| Post | Posted (UTC) | Format | Product | Facebook link clicks | Facebook views | Instagram views | Instagram reach | Instagram saves | Instagram shares |
|---|---|---|---|---|---|---|---|---|---|
| 76 | 2026-10-14 01:07 | carousel | leather-bracelet-braided-black-21cm | 0 | 0 | 14 | 5 | 0 | 0 |
| 77 | 2026-10-14 15:15 | carousel | cap-carrier-case-black | 0 | 0 | 6 | 3 | 0 | 0 |
| 79 | 2026-10-14 20:08 | carousel | mop-holder-6-colors | 0 | 0 | 8 | 3 | 0 | 0 |
| 80 | 2026-10-15 01:07 | carousel | meatball-spoon-maker-steel | 0 | 0 | 9 | 2 | 0 | 0 |
| 81 | 2026-10-15 15:12 | carousel | leather-bracelet-braided-black-21cm | 0 | 1 | 6 | 3 | 0 | 0 |
| 82 | 2026-10-15 20:08 | carousel | remote-organizer-4 | 0 | 1 | 11 | 4 | 0 | 0 |
| 83 | 2026-10-16 01:08 | Reel | travel-underwear-bag-yellow | none counted | 6 | 123 | 109 | 0 | 0 |
| 86 | 2026-10-17 20:07 | carousel | stone-bead-bracelet-purple-braided | 0 | 1 | 12 | 2 | 0 | 0 |
| 84 | 2026-10-18 01:07 | Reel | mop-holder-6-colors | none counted | 4 | 127 | 112 | 0 | 0 |
| 85 | 2026-10-18 20:07 | Reel | closet-hanger-5tier-black | none counted | 2 | 124 | 117 | 0 | 0 |
| 87 | 2026-10-19 15:10 | carousel | funny-face-balaclava-grin | 0 | 2 | 6 | 2 | 0 | 0 |
| 88 | 2026-10-20 01:07 | carousel | electric-nail-clipper-grey | 0 | 3 | 12 | 3 | 0 | 0 |
| 89 | 2026-10-20 15:08 | carousel | manicure-kit-19pc-black | 0 | 1 | 10 | 3 | 0 | 0 |
| 90 | 2026-10-20 20:09 | carousel | balaclava-hood-black | 0 | 0 | 17 | 3 | 0 | 0 |
| 91 | 2026-10-21 01:07 | carousel | fryer-basket-steel-18cm | 0 | 0 | 10 | 2 | 0 | 0 |
| 92 | 2026-10-21 15:07 | carousel | curtain-lights-100 | 0 | 0 | 8 | 2 | 0 | 0 |
| 93 | 2026-10-21 20:07 | carousel | knife_sharpener_4stage_red | 0 | 0 | 14 | 3 | 0 | 0 |
| 94 | 2026-10-22 01:07 | carousel | door_draft_stopper_36in_black | 0 | 2 | 11 | 3 | 0 | 0 |
| 95 | 2026-10-22 15:11 | carousel | heart-bracelet-braided-red | 0 | 1 | 11 | 2 | 0 | 0 |
| 96 | 2026-10-22 20:08 | carousel | window-cleaner-magnetic-blue | 0 | 0 | 9 | 2 | 0 | 0 |
| 97 | 2026-10-23 01:07 | carousel | window-squeegee-2in1-green | 0 | 0 | 6 | 2 | 0 | 0 |
| 98 | 2026-10-23 15:17 | carousel | stone-bead-bracelet-multicolor | 0 | 0 | 7 | 3 | 0 | 0 |
| 99 | 2026-10-23 20:08 | carousel | pants-hanger-multilayer-white | 0 | 2 | 6 | 2 | 0 | 0 |
| 100 | 2026-10-24 01:07 | carousel | cap-carrier-case-black | 0 | 1 | 15 | 4 | 0 | 0 |
| 101 | 2026-10-24 20:07 | carousel | leather-bracelet-tiger-eye-2stone | 0 | 1 | 4 | 1 | 0 | 0 |
| 102 | 2026-10-25 01:07 | carousel | meatball-spoon-maker-steel | 0 | 1 | 6 | 3 | 0 | 0 |
| 104 | 2026-10-25 15:09 | photo | etsy-ivory-navy-star | 0 | 0 | 10 | 4 | 0 | 0 |
| 114 | 2026-10-25 20:09 | Reel | mop-holder-6-colors | none counted | 0 | 8 | 4 | 0 | 0 |
| 105 | 2026-10-26 01:07 | photo | etsy-eight-nights-navy | 0 | 0 | 12 | 4 | 0 | 0 |
| 118 | 2026-10-26 12:10 | carousel | cross-leather-bracelet-gold | 0 | 0 | 10 | 3 | 0 | 0 |
| 119 | 2026-10-26 15:13 | carousel | drill-bit-size-gauge-29-hole | 0 | 0 | 6 | 1 | 0 | 0 |
| 120 | 2026-10-26 17:09 | carousel | cat-bowl-tilted-steel-stand | 0 | 0 | 2 | 1 | 0 | 0 |
| 115 | 2026-10-26 20:09 | Reel | closet-hanger-5tier-black | none counted | 0 | 117 | 108 | 2 | 0 |
| 121 | 2026-10-26 23:10 | carousel | laundry-clip-hanger-pink | 0 | 1 | 11 | 3 | 0 | 0 |
| 106 | 2026-10-27 01:07 | photo | etsy-hanukkah-bingo-navy | 0 | 2 | 6 | 4 | 0 | 0 |
| 122 | 2026-10-27 12:20 | carousel | mens-multilayer-cross-bracelet-black | removed | removed | removed | removed | removed | removed |
| 123 | 2026-10-27 15:09 | carousel | shoe-boxes-12pk-black | removed | removed | removed | removed | removed | removed |
| 124 | 2026-10-27 17:08 | carousel | meat-scraper-fat-trimmer-2pc | 0 | 1 | 7 | 2 | 0 | 0 |
| 116 | 2026-10-27 20:09 | Reel | travel-underwear-bag-yellow | none counted | 1 | 22 | 17 | 0 | 0 |
| 125 | 2026-10-27 23:07 | carousel | heatless-curling-headband-gray | 0 | 1 | 9 | 2 | 0 | 0 |
| 107 | 2026-10-28 01:07 | photo | etsy-blessings-navy | 0 | 1 | 5 | 3 | 0 | 0 |
| 126 | 2026-10-28 12:19 | carousel | stone-bead-bracelet-purple-braided | 0 | 0 | 7 | 3 | 0 | 0 |
| 127 | 2026-10-28 15:21 | carousel | ac-service-port-caps-brass-pair | 0 | 0 | 5 | 1 | 0 | 0 |
| 128 | 2026-10-28 17:07 | carousel | angel-wing-figurine-white | 0 | 0 | 12 | 3 | 0 | 0 |
| 117 | 2026-10-28 20:10 | Reel | fishing-pliers-colors | none counted | 3 | 118 | 110 | 0 | 0 |
| 129 | 2026-10-28 23:07 | carousel | brass-gentleman-dog-figurine | 0 | 0 | 16 | 3 | 0 | 0 |
| 108 | 2026-10-29 01:07 | photo | etsy-hanukkah-table | 0 | 1 | 9 | 2 | 0 | 0 |
| 130 | 2026-10-29 12:25 | carousel | copper-magnet-bracelet-hammered | 0 | 0 | 6 | 2 | 0 | 0 |
| 131 | 2026-10-29 15:37 | carousel | bike_mirror_2pack_black | 0 | 0 | 7 | 2 | 0 | 0 |
| 132 | 2026-10-29 17:09 | carousel | car-plastic-restorer-100ml | 0 | 0 | 8 | 2 | 0 | 0 |
| 133 | 2026-10-29 20:10 | carousel | christmas-table-runner-poinsettia-150cm | 0 | 0 | 6 | 2 | 0 | 0 |
| 134 | 2026-10-29 23:08 | carousel | circuit-tester-2in1-black | 0 | 0 | 5 | 1 | 0 | 0 |
| 109 | 2026-10-30 01:07 | photo | etsy-ivory-gold-gift | 0 | 1 | 4 | 2 | 0 | 0 |
| 137 | 2026-10-30 12:09 | carousel | tiger-eye-bracelet-double-row | 0 | 0 | 6 | 1 | 0 | 0 |
| 138 | 2026-10-30 15:13 | carousel | tool_roll_14pocket_black | 0 | 0 | 4 | 1 | 0 | 0 |
| 139 | 2026-10-30 17:08 | carousel | grip-strength-trainer-counter-red | 0 | 2 | 5 | 1 | 0 | 0 |
| 140 | 2026-10-30 20:08 | carousel | iron-powder-rust-remover-100ml | 0 | 0 | 4 | 1 | 0 | 0 |
| 141 | 2026-10-30 23:08 | carousel | o-ring-assortment-270pc-green | 0 | 0 | 5 | 1 | 0 | 0 |
| 110 | 2026-10-31 01:07 | photo | etsy-eight-nights-gold | 0 | 0 | 6 | 3 | 0 | 0 |
| 142 | 2026-10-31 12:08 | carousel | funny-face-balaclava-grin | 0 | 0 | 8 | 5 | 0 | 0 |
| 143 | 2026-10-31 15:08 | carousel | windshield_wand_4pad_blue | 0 | 1 | 7 | 2 | 0 | 0 |
| 144 | 2026-10-31 17:07 | carousel | grease-fitting-cleaner-tool-m10 | 0 | 2 | 5 | 3 | 0 | 0 |
| 145 | 2026-10-31 20:07 | carousel | fan-blade-puller-kit | 0 | 1 | 4 | 2 | 0 | 0 |
| 146 | 2026-10-31 23:07 | carousel | toilet-flapper-vormax-kit | 0 | 1 | 8 | 1 | 0 | 0 |
| 111 | 2026-11-01 01:07 | photo | etsy-hanukkah-bingo-sage | 0 | 1 | 4 | 3 | 0 | 0 |
| 147 | 2026-11-01 12:11 | carousel | mens-cross-leather-bracelet-gold | 0 | 1 | 6 | 1 | 0 | 0 |
| 148 | 2026-11-01 15:07 | carousel | car-cup-holder-door-clip-black | 0 | 0 | 9 | 3 | 0 | 0 |
| 149 | 2026-11-01 17:07 | carousel | manual-citrus-juicer-aluminum-silver | 0 | 3 | 12 | 4 | 0 | 0 |
| 150 | 2026-11-01 20:07 | carousel | epb-release-tool-battery-clips | 0 | 1 | 6 | 2 | 0 | 0 |
| 151 | 2026-11-01 23:08 | carousel | solar-dragon-garden-light-black | removed | removed | removed | removed | removed | removed |
| 112 | 2026-11-02 01:07 | photo | etsy-white-sage-dreidel | 0 | 2 | 12 | 4 | 0 | 0 |
| 153 | 2026-11-02 12:18 | carousel | balaclava-hood-black | 0 | 6 | 11 | 3 | 0 | 0 |
| 152 | 2026-11-02 15:29 | Reel | gifts-page | removed | removed | removed | removed | removed | removed |
| 154 | 2026-11-02 17:46 | carousel | daughter-love-knot-necklace-card | removed | removed | removed | removed | removed | removed |
| 155 | 2026-11-02 20:08 | carousel | ocean-wave-projector-usb | 0 | 1 | 8 | 2 | 0 | 0 |
| 156 | 2026-11-02 23:07 | carousel | brass-squirrel-figurine | 0 | 1 | 11 | 3 | 0 | 0 |
| 113 | 2026-11-03 01:07 | photo | etsy-blessings-gold | 0 | 1 | 4 | 4 | 0 | 0 |
| 158 | 2026-11-03 12:11 | carousel | curtain-lights-100 | 0 | 1 | 9 | 2 | 0 | 0 |
| 157 | 2026-11-03 15:08 | Reel | steering-wheel-cover-38cm-grey | none counted | 1 | 113 | 102 | 0 | 0 |
| 159 | 2026-11-03 17:08 | carousel | led-rose-couple-dome | 0 | 1 | 7 | 2 | 0 | 0 |
| 135 | 2026-11-03 20:13 | Reel | closet-hanger-5tier-black | none counted | 3 | 10 | 8 | 0 | 0 |
| 160 | 2026-11-03 23:08 | carousel | heatless-curl-headband-coffee | 0 | 1 | 1 | 1 | 0 | 0 |
| 166 | 2026-11-04 01:06 | photo | etsy-ivory-gold-star | 0 | 1 | 3 | 2 | 0 | 0 |
| 167 | 2026-11-04 12:08 | carousel | magnetic-cuff-bracelet-6-magnets-copper | 0 | 1 | 4 | 2 | 0 | 0 |
| 162 | 2026-11-04 15:09 | Reel | ebay-store | none counted | 1 | 13 | 8 | 0 | 0 |
| 161 | 2026-11-04 17:08 | Reel | car_seat_gap_filler_2pc_black | none counted | 8 | 114 | 102 | 0 | 0 |
| 136 | 2026-11-04 20:09 | Reel | travel-underwear-bag-yellow | none counted | 158 | 121 | 111 | 0 | 0 |
| 168 | 2026-11-04 23:10 | carousel | false-nail-tips-coffin-xxl-504pc | 0 | 1 | 3 | 1 | 0 | 0 |
| 169 | 2026-11-05 01:06 | photo | etsy-white-slate-dreidel | 0 | 6 | 7 | 3 | 0 | 0 |
| 170 | 2026-11-05 12:09 | carousel | leather-bracelet-braided-black-21cm | 0 | 2 | 10 | 2 | 0 | 0 |
| 163 | 2026-11-05 15:08 | Reel | ebay-store-theirs | none counted | 20 | 6 | 5 | 0 | 0 |
| 171 | 2026-11-05 17:07 | carousel | vintage-oval-watch-gold | 0 | 1 | 3 | 1 | 0 | 0 |
| 172 | 2026-11-05 20:07 | carousel | blue-zirconia-halo-jewelry-set-3pc | 0 | 4 | 18 | 3 | 0 | 0 |
| 173 | 2026-11-05 23:07 | carousel | donkey-figurine-resin-black | 0 | 1 | 11 | 4 | 0 | 0 |
| 174 | 2026-11-06 01:06 | photo | etsy-ivory-navy-gift | 0 | 0 | 10 | 3 | 0 | 0 |
| 175 | 2026-11-06 12:08 | carousel | heart-bracelet-braided-red | 0 | 0 | 7 | 2 | 0 | 0 |
| 164 | 2026-11-06 15:08 | Reel | ebay-store-inbox | none counted | 7 | 83 | 71 | 0 | 0 |
| 176 | 2026-11-06 17:07 | carousel | gold-oval-dainty-watch-roman | 0 | 0 | 15 | 2 | 0 | 0 |
| 177 | 2026-11-06 20:07 | carousel | el-wire-3m-7-colors | 0 | 0 | 8 | 3 | 0 | 0 |
| 178 | 2026-11-06 23:07 | carousel | emotional-support-turtle | removed | removed | removed | removed | removed | removed |
| 179 | 2026-11-07 01:06 | photo | etsy-white-slate-coin | 0 | 1 | 2 | 1 | 0 | 0 |
| 180 | 2026-11-07 12:07 | carousel | stone-bead-bracelet-multicolor | 0 | 1 | 5 | 1 | 0 | 0 |
| 181 | 2026-11-07 17:07 | carousel | vegetable-peeler-2in1 | 0 | 5 | 6 | 3 | 0 | 0 |
| 182 | 2026-11-07 20:07 | carousel | usb-christmas-tree-projector | 0 | 3 | 16 | 5 | 0 | 0 |
| 183 | 2026-11-07 23:07 | carousel | uv-blacklight-lamp-torch | 0 | 3 | 4 | 2 | 0 | 0 |
| 184 | 2026-11-08 01:07 | photo | etsy-white-sage-coin | 0 | 4 | 4 | 3 | 0 | 0 |
| 185 | 2026-11-08 12:07 | carousel | cross-leather-bracelet-gold | 0 | 0 | 7 | 2 | 0 | 0 |
| 190 | 2026-11-09 01:06 | photo | etsy-hanukkah-bingo-gold | 0 | 1 | 15 | 5 | 0 | 0 |
| 192 | 2026-11-09 15:09 | carousel | daughter-love-knot-necklace-black-card | 0 | 0 | 6 | 3 | 0 | 0 |
| 196 | 2026-11-10 01:09 | photo | etsy-ivory-navy-dreidel | 0 | 0 | 3 | 2 | 0 | 0 |

### Known before the read, still true
Every post already goes to both platforms, so leaning toward Facebook means changing format or
wording, not moving slots. On the paid side, 67 of the white card ad's 70 clicks were on Facebook
(feed 34, Reels 24, Stories 9), Threads 3, Instagram 0 from 15 impressions.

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
