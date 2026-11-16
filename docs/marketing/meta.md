# Facebook and Instagram (charter goal 7, `meta-clicks`)

Research on what unpaid posts should be and how to judge them (2026-11-07, owner "Yes, start it"):
`docs/marketing/organic-research-2026-11.md`.

Written 2026-09-28. The goal, its dials and its stated cost live in the charter and in the
EIGHTH amendment of `docs/owner-decisions.md`. This file is the playbook: what exists, what is
built, and how a post gets from an idea to Meta.

## How a caption reads (audit 2026-10-25, owner "Yes all")

The 2026-10-25 audit read the first 63 posts as machine made: the same opener on 47, the same
products 4 and 5 times in near identical words, and limits written like a legal notice. So:
- Open on the moment the buyer knows, in a few words, then what it does, then size and what is in
  the pack. Inches first, US spelling.
- A limit the record requires goes in once, plainly ("Smooth walls only."), never as a notice
  ("no warmth, cold or sound rating is claimed", "as the supplier names them").
- No back office words: "the supplier's", "the record", "measured by hand".
- One product at most once a week, and never in words close to its earlier posts.
  `meta_post.repeat_problems` refuses both; `autonomy.SLOP` refuses hype, back office words, British
  spelling and a line written twice.
- The opener test (`meta-named-buyer-readout`) was read on 2026-10-30: the broad opening stays (rule 7g).

## The accounts

| Surface | Name | Notes |
|---|---|---|
| Instagram | `wavebreak8` | was `sofia_mercerr`; type reads "Professional" (Business or Creator, both can publish) |
| Facebook Page | Wavebreak8 | was "Sofia Mercer - AI Nurse"; category Sporting goods store; linked to the Instagram |

Both link to `https://www.ebay.com/usr/wavebreak8`. Never `/str/wavebreak8`: it returns 410
(found by `pinterest_profile_apply.py`). The Page is managed from the owner's Facebook login. The
owner's other Pages (KlyraAi, Seasonz) are not the store's and are never posted to.
**A human helper, since 2026-09-30:** the owner's brother Guy Hugi, added to the business
portfolio (still named "Sofia Mercer") with Partial (Basic) access to the Wavebreak8 Page and the
`wavebreak8` Instagram only, no ads and no full control, through Meta Business Suite on his own
Facebook login. His role: replies to comments and messages, and Stories; any post of his own goes
through the owner first, so the 3-a-day tests stay readable. Rules passed to him by the owner: only
what the eBay listing says, only the listed price, no kit posts before 2026-11-15, no boosting,
order problems go to eBay messages. **Since 2026-10-02 (owner "yes 1 and 2")** he shared each new
Instagram post to a Story with a link sticker to that product's own eBay item
(`https://www.ebay.com/itm/<itemId>`); that is PAUSED since 2026-10-14 (owner "no 1 for now", rule
7f). Story link taps are not in goal 7's count: Meta keeps a Story's numbers for 24 hours only and
returns none under 5 viewers, and the owner chose on 2026-10-02 not to count them ("don't count
story link taps toward goal 7"). The API key Claude posts with is the owner's and is unchanged. On
2026-09-30 the owner also chose to sign
Guy in to the `wavebreak8` Instagram app on his phone, for native Story editing (Business Suite
lacks it): the owner types the password, two-factor codes stay on the owner's phone, and Guy does
not touch the password, bio or bio link, the Professional account type, the linked Facebook Page
or connected apps. **If Claude's Instagram posting ever fails with a permission or account-type
error, check those settings first.** The owner can sign his phone out from Accounts Center,
Password and security, Where you're logged in.
His separate `wavebreak_8` Instagram is not the store's account and is never posted to; the owner
chose on 2026-09-30 to delete it (Guy deletes it from his own Instagram, Accounts Center; Instagram
finishes a deletion 30 days after the request).

## Access: the Meta developer app

Posting to your own Page and your own Instagram needs a Meta app but no App Review, because the
owner holds a role on the app (development mode). App Review applies only when other people
connect their accounts.

Status 2026-09-28, from the owner's screenshots and words, NOT yet read through the API:
- Two-step verification is on for the owner's Facebook login (set in the Facebook app; the
  browser was refused as an unfamiliar device).
- App **Wavebreak8 Posting**, unpublished (development mode), no business portfolio, "No
  requirements identified". Use cases: "Manage everything on your Page" and "Manage messaging &
  content on Instagram" (API setup with Facebook login). Messaging permissions deliberately not
  added.
- Token made in the Graph API Explorer with 11 permissions: `business_management`,
  `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`, `pages_read_user_content`,
  `pages_manage_engagement`, `read_insights`, `instagram_basic`, `instagram_content_publish`,
  `instagram_manage_insights`, `instagram_manage_comments`. The owner read the user token as
  "Expires: Never", with data access expiring in about 3 months.
- The owner says the Page token from `me/accounts` is saved as `META_PAGE_TOKEN`. A session
  sees it only if it started after the save.
- The older app `sofia-diagnostic` (business "Sofia Mercer") is left untouched; deleting it is
  the owner's call.

**Read through the API 2026-09-28 (07:23 UTC), read-only:** `debug_token` on `META_PAGE_TOKEN`
and `me?fields=instagram_business_account{...}`, Graph API v21.0. Nothing was posted or changed.

| Field | Read |
|---|---|
| Valid | true |
| Type | `PAGE` |
| App | Wavebreak8 Posting |
| Page | Wavebreak8, ID 995117643693711, category "Sporting Goods Store" |
| Expires | never (`expires_at` 0) |
| Data access expires | **2026-12-27 06:40 UTC** |
| Linked Instagram | `wavebreak8`, ID 17841445624740969, 36 followers, 0 posts at read time |
| Scopes | the 11 above, plus `public_profile` (Meta adds it) |

On 2026-12-27 the key stops reading and posting until the owner renews data access in Meta;
renewing it is the owner's (`CREDENTIAL`). `python meta_post.py check` repeats the read.

### The second key: `META_PAGE_TOKEN_OMW`, for the Page Old Man Winter Co. (made by the owner 2026-11-16)

**Read through the API 2026-11-16 (14:22 UTC), read-only, from the laptop:** `debug_token` on
`META_PAGE_TOKEN_OMW` and `me?fields=instagram_business_account{...}`, Graph API v21.0. Nothing was
posted or changed. The key is in the laptop's `.env` under that name (245 characters). Whether it is
also in the cloud environment's settings was not checked from here; a cloud session must check.

| Field | Read |
|---|---|
| Valid | true |
| Type | `PAGE` |
| App | Wavebreak8 Posting (app id 1611787170537696) |
| Page | Old Man Winter Co., ID 1506129595908671, category "Clothing (Brand)" |
| Expires | **2026-11-16 16:00 UTC, the same day it was made** |
| Data access expires | 2027-02-14 14:15 UTC |
| Linked Instagram | `oldmanwinterco`, ID 17841460421299786, 0 followers, 5 posts, bio link `https://wavebreak8.pages.dev/masks/` |
| Scopes | 13, plus `public_profile`: the first key's 11 and `ads_management`, `ads_read` |
| Pages and Instagram accounts ticked | both Pages (1506129595908671, 995117643693711) and both Instagram accounts (17841460421299786, 17841445624740969); businesses 1787299382565098 and 992265356494587 |

**This key stops working at 16:00 UTC on 2026-11-16.** It is the short-lived kind: a Page key made
from a short-lived user key lasts about as long as that user key (an hour or two), where the first
key (`META_PAGE_TOKEN`, `expires_at` 0) was made from a long-lived one. Do not build on it.

**What works in its place, read the same minute, read-only:** `META_ADS_TOKEN` (type `USER`,
`expires_at` 0, made 2026-11-04, data access until 2027-02-14 14:15 UTC) lists both Pages in
`me/accounts`, and the Page key Meta hands out there for Old Man Winter Co. reads valid, type
`PAGE`, **`expires_at` 0 (never)**, data access until 2027-02-14 14:15 UTC. So a tool can ask Meta
for the Old Man Winter Co. Page key at run time from `META_ADS_TOKEN` and store nothing new. That
needs no work from the owner and no new credential. BUILT 2026-11-16 as its own small tool,
`brand_post.py` (`token()` there asks `me/accounts` each run); `meta_post.py` still posts only to
Wavebreak8 with `META_PAGE_TOKEN`. If the
owner would rather keep a stored key, the owner makes it again from a long-lived user key
(`CREDENTIAL`, owner-only) and saves it over `META_PAGE_TOKEN_OMW`.

**The first key, read the same minute:** `python meta_post.py check` prints "META KEY valid: page
Wavebreak8 995117643693711, instagram wavebreak8 (146 posts), data access until 2027-02-14".
`debug_token`: valid, `PAGE`, `expires_at` 0, 40 followers. Its data access date moved from
2026-12-27 to 2027-02-14 14:15 UTC when the owner made the new key (the table above is the
2026-09-28 read). On 2027-02-14 all three keys stop until the owner renews data access.

**The key goes into the environment settings as `META_PAGE_TOKEN`, never into chat.** Creating
it is the owner's (it accepts Meta's terms); replacing it is `CREDENTIAL`, owner-only. Some Meta
user tokens expire after 60 days; a Page token made from a long-lived user token does not, and
the daily message must say plainly when a read fails rather than go quiet.

## BUILT 2026-09-28: `meta_post.py`

- `python meta_post.py check`: the read-only key check as a command (valid, Page, Instagram,
  data-access date).
- `plan` runs every gate on `product data/meta_batch.json` and `plan --propose` makes one
  SOCIAL_POST card per post; the owner's one reply approves them. A SOCIAL_POST card's yes lasts
  to the day after its own slot (`tickets.approve`), not 3 days, so a week's batch stays covered.
- **Since 2026-09-29 the SOCIAL_POST dial reads auto** (docs/owner-decisions.md): no card is
  needed and every other gate still runs; an approved card, if one exists, is still used up.
- `due --commit` posts at most ONE approved post whose time has come, to both accounts, after
  every gate (card, freeze, the product's own bans, price on file, no dashes, the 60-minute gap,
  the daily cap from the charter, `social_posts_max_per_day`, 2 since 2026-11-08, Instagram's own quota read from Meta), reads both back, then records
  `product data/meta_posted.json`, the journal and the card. A routine runs it at each slot.
- Undo: `delete <n>` removes the Facebook post; Instagram has no API delete, so the owner
  removes that one by hand.
- Week 1 (photo posts, testing time of day; that test closed 2026-10-13): `docs/history.md`.

## How goal 7 is read (since 2026-09-30, owner "Yes")

`python meta_post.py stats` reads, live from Meta: clicks (Facebook link clicks on the posts plus
Instagram bio link taps; Instagram counts taps for the whole account, never per post) and views
(each post's own views on both). `goals.g_meta_metrics` counts from the first post: the first 14
days only measured; since 2026-10-13 the targets are 40 clicks and 2,500 views by 2026-11-15 (owner
"Yes targets", charter goal 7), then the 28-day
rule, and posts made in the last 7 full days against the batch posts scheduled in them. A
Facebook post's clicks are lifetime, so they land in the 28-day stretch its post was made in.
Since 2026-10-02 (owner "mark it as gone"): a post marked removed in `meta_posted.json`
(`deleted` on Facebook, `instagram_gone` on Instagram) is skipped, because Meta keeps no numbers
for it and one read of it made the whole goal unreadable; the goal's line says how many were
left out. A dropped batch post does not count as scheduled.

## NOT BUILT YET, on purpose

- `inbox.py` running `meta_post.py check`, so the daily message says when the key stops working;
- `autonomy.CLASSES` entries for `SOCIAL_POST` and `COMMENT_REPLY` (posting runs on the charter's
  SOCIAL_POST dial, auto since 2026-09-29, through `meta_post.py`'s own gates, and comment replies
  are one yes each; neither runs on autonomy);
- ~~a tall Reels mode in `compose_video.py`~~ BUILT 2026-09-30 (owner-approved storyboard):
  `python compose_video.py reel <job>` renders 1080x1920 with sound from `REEL_JOBS`, whose beats
  are the storyboard (clip window, step, caption, sound). The supplier clip sits in a drawn brand
  scene with walkthrough captions, the store's mascot (a small wave with eyes, original shapes)
  and pop / swish / pling sounds generated in code, so no licensed audio. First job `mop_grey`.
  Source clips and finished videos are gitignored, so clips are re-fetched per `docs/video.md`
  (the grey clip: `video.aliexpress-media.com/play/4000234312089.mp4`). `meta_post.py` posts Reels
  since 2026-09-30 (a batch post with `video`).

## How a post is made

1. **Real footage first; AI only within charter goal 7** (AI scenes from 2026-11-04, AI people from 2026-11-06, an AI-made
   product within its limits from 2026-11-07, always labelled; read the goal for the current rule). The listing-video rule applies: a Reel shows the real products, ideally
   in motion, never a slideshow of marketing cards. A product with no such footage gets a carousel
   (rule 7c, `docs/marketing/carousel.md`). One exception, owner 2026-11-01: the gift page video
   `reels/brag-output/brag.mp4` (`docs/owner-decisions.md`).
2. **Honesty.** Read the product's block in `docs/listings/KITS.md` before writing a caption.
   Supplier footage is used only where it shows exactly what ships. No em or en dashes.
3. **One test per post.** Label every post with the one thing it tests (the opening seconds,
   in-use against on its own, length, time of day). Register the test the way the pin tests are
   (`docs/brand-testing.md`, `product data/brand_ab.json`) and read it by the same rules.
   One exception (owner "run both", 2026-11-07): the Reels cut from 2026-11-09 carry two tests at
   once, the opening (named buyer) and the ending (no pitch), rotated so each test has half the
   Reels each way; the tests field names both (calendar `reels-named-buyer-test`, `reels-no-pitch-test`).
4. **The weekly batch.** Claude plans every post (picture or Reel, caption, which account, when);
   the owner watches each new Reel cut first, since Claude checks video as still frames only (the
   contact sheet `compose_video.py` writes beside every render, `docs/video.md` step 3). The
   SOCIAL_POST dial reads auto since 2026-09-29, so posts go out without a per-post yes and are
   reported after. Posts go out at least `social_post_min_gap_minutes` apart, at most
   `social_posts_max_per_day` a day and never past Meta's own daily limit, which is read from Meta
   and never assumed. The scheduled number is that week's work target; the daily check counts posts
   made in the last 7 days against the batch posts scheduled in them (dropped posts left out).
4b. **Words stay where Instagram shows them.** On a phone Instagram crops about 52 px off each side
   of a 1080x1920 Reel and covers y 1590 down (username, caption) and the right edge from y 1183
   (like, comment, share, save). The owner found words there hard to read on post 152 (2026-11-02).
   The page and brand videos (`reels/brag-output/work/render.py` and the drafts that reuse it) refuse
   to draw words outside the safe area (`safe()`, the measured lines are beside it); other Reels keep
   their words inside it by hand (`compose_video.py _full_words`).
5. **Kits wait.** `charter.frozen(key, "SOCIAL_POST")` refuses the 15 kits while their freeze runs.
6. **Comments.** Each reply is one yes (`COMMENT_REPLY`, ask). Never paid boosting, bought
   followers or engagement, or any incentivised review.
7. **Since 2026-10-02 (owner "Yes to all"): one topic at first, our own pictures.** The first topic
   is the 9 home products (mop holder, closet hanger, pants hanger, magnetic window cleaner, window
   squeegee, door draft stopper, remote holder, curtain lights, knife sharpener); rules 7b to 7f add
   the others, and since 2026-10-04 (rule 7c) there are 3 posts a day, as carousels or Reels. Our
   own pictures, not the supplier's catalog photo: `meta_post.py` accepts any of the listing's own
   photos. A Reel is the full-screen cut (`compose_video.py reel <job>_full`): the footage fills the
   screen with the words on it and the mascot only on the end card; the eBay listing videos keep the
   framed look. Why: Instagram leaves accounts that mostly post other people's content out of
   recommendations (since 2026-04-30, as reported), and an account with one topic gives it one
   audience to find.
7b. **Since 2026-10-04 (owner "option 2"): bracelets are a second topic, gifts.** The five bracelets
published 2026-10-04 were planned as photo posts 45 to 49 (2026-10-12 to 2026-10-16); those were
replaced by carousels (rule 7c), and since 2026-10-14 the bracelets are among the in-season products
of rule 7f. No Reels (no bracelet supplier has a clip that shows only what ships). The Instagram bio
still says "home, car and outdoors": changing it is the owner's (Instagram's API cannot edit a bio),
suggested text "Small everyday fixes and gifts for home, car and outdoors. Ships to the US with
tracking. Tap the link below."
7c. **Since 2026-10-04 (owner): carousels replace the one-photo posts, from that day, 3 posts a
   day.** A Reel only when a supplier video that shows exactly what ships is on file; every
   other product gets a carousel, with the mascot
   as the brand's face. The design system, the slide types, the honesty checks and how to make
   one: `docs/marketing/carousel.md`. The routine `wavebreak8 daily carousels` fills the next
   day's slots (01:00, 15:00, 20:00 UTC) left empty after the approved Reels (rule 7f).
7d. **Since 2026-10-05 (owner "Yes 1 and 2"): the travel underwear bag joins the topics.**
   travel-underwear-bag-yellow may be posted like the home products of rule 7: its full-screen
   Reel (`compose_video.py reel bag_yellow_full`, once the owner has watched it) and carousels.
   Only the yellow bag is shown: never 0 to 2.9 s or 15.4 to 18.9 s of its supplier clip (a blue
   bag; a water drop demo the record does not back). `docs/owner-decisions.md`, 2026-10-05.
7e. **Since 2026-10-07 (owner "Yes 1 and 2"): four of that day's listings join the topics.**
   The telescopic gap brush (gap-brush-telescopic-white), the meatball spoon set
   (meatball-spoon-maker-steel) and the 18 cm fryer basket (fryer-basket-steel-18cm) are posted
   like the home products of rule 7, as carousels: none has a supplier clip fit to use (the
   brush's carries burned-in captions and a cartoon character; the other two have none). The cap
   carrier (cap-carrier-case-black) joins with carousels only: its clip's usable seconds are a
   still shot and a size drawing, so the Reel cut from them was a photo showcase and the owner
   rejected it the same day, then asked to post it once as a test of photo-showcase Reels (post 61,
   2026-10-08 20:00 UTC; `product data/brand_ab.json` meta-photo-showcase-reel-2026-10). That test
   was read 2026-10-13 and did not pass, so no photo-showcase Reel is made (the 2026-10-01 rule
   stands). The car plastic restorer stays out of the topics.
   `docs/owner-decisions.md`, 2026-10-07.
7f. **Since 2026-10-14 (owner "Yes all"): in season, Reels first, and every post leads to its listing.** The funny
   face balaclava (funny-face-balaclava-grin), the hood balaclava (balaclava-hood-black) and the two nail tools published
   that day (manicure-kit-19pc-black, electric-nail-clipper-grey) join the topics, as carousels (none has a clip that
   shows what ships). Never call a balaclava a Halloween item. Each day's first empty slot goes to an in-season product
   (these four, the curtain lights or a bracelet). Approved Reels are scheduled into slots ahead and carousels fill only
   the slots left; a new Reel cut is watched by the owner first (rule 4). Instagram captions end with the price line and
   then "Link in bio: all our items on eBay, newest first." After each post, `meta_post.py due` prints a STORY line with
   the listing link (Instagram's API cannot add a link sticker; the bio link opens the whole store). Sharing the post to
   the Story with that sticker by hand is PAUSED (owner "no 1 for now", 2026-10-14), so the posting routine's report
   does not ask for it. Posts are judged by eBay visits and sales, not views:
   `analytics_report.py` (the OFFEB column), read on Mondays by the daily operator. `docs/owner-decisions.md`, 2026-10-14.
7g. **2026-10-19 to 2026-10-25 (owner "Yes posts test", 2026-10-18): carousels alternate a broad opening
   against one that names one kind of buyer.** Test `meta-named-buyer-2026-10` in `product data/brand_ab.json`
   holds the full design. Every carousel added for the slots from 2026-10-19 15:00 UTC to 2026-10-25 20:00
   UTC takes the arm opposite the previous test carousel, the first one named_buyer. Arm broad: as before, the
   cover names the problem and the caption opens "For anyone who...". Arm named_buyer: the cover title and the
   caption's first sentence both name one specific kind of buyer the product's record supports ("Renting? No
   drill needed.", "For renters who cannot drill into the wall: ..."); never a word implying a grade or use the
   record does not back (professional, salon, nail tech, for men or for women unless the listing says so), never
   Halloween. Nothing else changes. The post's "tests" field reads "buyer named: <arm> (named_buyer or broad),
   the opening words name one kind of buyer against 'For anyone who', Instagram reach per post at 72 hours
   (owner 'Yes posts test', 2026-10-18)". Read on 2026-10-29 (calendar `meta-named-buyer-readout`); this rule
   ends after the 2026-10-25 20:00 UTC slot, and carousels go back to the broad opening unless the owner
   approves the named one at the read. **ENDED, read 2026-10-30:** broad led by the rule (median reach 3
   against 2, 8 posts per arm, on 1 to 4 accounts per post), so the broad opening stays.
7m. **SINCE 2026-11-10: ONE POST A DAY, AT 15:00 UTC (owner "Yes, stop all four"; the charter's
   `social_posts_max_per_day` is 1).** The slot hours live in one place, `meta_post.SLOTS_UTC`, tested against the
   charter. `python meta_post.py slots` prints the empty slots to the end of tomorrow, and `meta_post.py plan`
   refuses a post set for any other hour, because the posting routine now runs only at 15:05, 17:05 and 20:05 UTC
   (the two later runs are second tries). Every slot list in the rules above and below (01:00, 12:00, 17:00, 20:00,
   23:00) is history. The carousel routine asks `slots` first and stops when the queue is full.
7h. **STOPPED 2026-11-10 (owner "Yes, stop all four", 2026-11-10; `docs/owner-decisions.md`): no Etsy design post, and the 01:00 UTC slot stays empty.**
   The carousel routine does not fill it, `meta_post.py` refuses any `etsy-` post (charter goal 9 `stopped`), and
   the day's limit is 1 post, the eBay post at 15:00 UTC. As it ran until then:
   **Since 2026-10-25 (owner "Yes 1 to 7 plus drafts", 2026-10-24, idea 6): the 01:00 UTC slot is an Etsy
   design.** One of the 3 daily posts is a single photo post of one Etsy design (key `etsy-<slug>` from
   `product data/etsy/listings.json`): its picture one of that listing's own Etsy images, its Facebook link
   the Etsy listing, its Instagram caption ending "On Etsy: search Wavebreak8." (the bio link opens the eBay
   shop). `meta_post.py` reads the design's price and pictures from Etsy and refuses one that is not active;
   `social_sync.py` counts a design in that file as live unless it is marked `retired`. The caption: who it is
   for, what is in the download, how it prints, "A download, nothing is mailed.", then "$<price> on Etsy."
   It never says editable, personalized or custom, or that anything ships (`meta_post.ETSY_BANS`). The
   carousel routine leaves these posts as they are and fills an empty 01:00 slot with the Etsy design posted
   longest ago. Posts 104 to 113 (2026-10-25 to 2026-11-03) were written on 2026-10-24. Goal 7 counts their
   Facebook link clicks with the eBay posts' (charter `meta-clicks`).
7i. **Since 2026-10-25 (owner "Yes 1 to 4"): Reels first, every week.** Over the 28 days to 2026-10-25 the
   account reached 517 accounts, 507 of them through Reels; each carousel from 2026-10-19 reached 0 to 4.
   No Reel went out from 2026-10-18 because no new cut was made after the 2026-10-14 round. Now: on every
   day a product with usable footage has had no Reel for 7 days, the 20:00 UTC slot is a Reel, from new cuts
   Claude makes each week (calendar `reel-cuts-weekly`) and the owner watches in one go. The products: mop
   holder, closet hanger, travel bag and, since this yes, the fishing pliers (`pliers_blue_full`, its line
   spool and lures are props and the end card says so). Not usable (watched 2026-10-25): the steering wheel
   cover's clip (the cover standing still, a photo showcase), and the fan blade puller, wave projector and
   heating pad clips (each product file says why). Cuts play at real speed (`_realtime`): the owner found
   the old slow motion choppy, and clips that repeat frames are smoothed (`smooth=True`). Every post from
   2026-10-26 carries 3 to 5 hashtags, Instagram only (`hashtags` in the batch, `meta_post.hashtag_problems`).
   `meta_post.py due` now sends the newest due post and drops older ones that missed their slot, so a missed
   run no longer pushes every later post one slot back. A voiced Reel is next: the owner chose an AI voice
   (2026-10-25) and is checking for ElevenLabs credits; Meta asks for its "AI info" label on realistic AI
   audio, so how the label is set is settled before the first voiced post. Settled 2026-10-25: a REEL_JOBS
   job with "voice" makes `meta_post.py` send `is_ai_generated` on the Facebook Page Reel and the Instagram
   Reel (Meta added it in June 2026 for every API version, so v21.0 needs no upgrade), and Instagram's own
   read-back must show the label on, or the run stops. ElevenLabs' free plan carries no commercial
   licence, so a voice made on it is for watching only; posting one needs a paid plan, the owner's to buy.
   Paid ads differ: the Marketing API has no AI info field, so the owner ticks it in Ads Manager, and a new
   creative loses it. `meta_ad.py revideo` for the Dec 5 date on 2026-11-07 left both running necklace ads
   without the label for about 7.5 hours (10:44 to about 18:20 UTC); the ad text kept saying "Scenes with people
   are AI-made". Ticking it and publishing again sent both back to "In review". So tell the owner before any swap on a live ad.
   The first voiced cuts (owner "All three", 2026-10-25) were Jessica, Liam and Matilda; the owner chose
   Liam, so `bag_yellow_voice_liam` (18.9 s) is the one kept in `compose_video.py`: one line per beat
   (`BAG_VOICE`), fetched once with `python compose_video.py voice <job>` into `reels/voice/`, then
   `reel <job>`; the end card holds until the voice ends. Scheduled as post 116 (2026-10-27 20:00 UTC)
   on the owner's "Yes 2", in place of the cut without a voice; the key's ElevenLabs account reads free
   (no commercial licence) and the owner accepted that risk.
7j. **Since 2026-10-26 (owner, 2026-10-25: "Let's do 6 a day", then "All live listings"): 6 posts a day,
   from every live listing.** Slots 01:00 (Etsy, rule 7h), 12:00, 15:00, 17:00, 20:00 (Reels first, rule 7i)
   and 23:00 UTC, at least 1 hour apart (charter `social_posts_max_per_day` 6). Any live eBay listing that is
   not frozen may fill a slot, each at most once in 7 days; the topics of rules 7 to 7f no longer limit which.
   Told with it: each carousel since 2026-10-19 reached 0 to 4 accounts, so more carousels add little reach
   on their own; the daily carousel routine now makes about twice as many, and on 2026-10-25 it stopped on
   the account's usage limit, so it runs a second time at 13:41 UTC to fill what the first left.
7k. **Since 2026-10-28 (owner "Yes all", then "Yes wording", 2026-10-27): two claims, filled in at send
   time and never typed.** A caption asks for them with a token and `meta_post.fill` puts in the line as it
   reads when the post goes out, or drops it when it cannot be said that day (`python meta_post.py claims
   <key>` shows both lines today):
   - `[delivery record]` becomes, for example, "Our last 3 delivered orders arrived 7, 8 and 13 days after
     purchase." from `product data/deliveries.json`. Dropped when fewer than 2 orders have arrived, when any
     of the last 3 was late, or while any order is late.
   - `[deadline Hanukkah]` and `[deadline Christmas]` become "Want it by Christmas? Order by November 21.",
     worked out from that listing's own live eBay latest date with 2 spare days, so eBay's latest date
     lands by 2026-12-04 (the first night) or 2026-12-24. Dropped once the date has passed, and on a colour
     group (eBay shows no dates for one). Read 2026-10-27: Standard listings Hanukkah 2026-11-01 and
     Christmas 2026-11-21, Expedited 2026-11-16 and 2026-12-06.
   Every post for a gift product carries `[deadline Christmas]` (and `[deadline Hanukkah]` until
   2026-11-16) on both arms of any test, so it is never the variable. Gift products: the daughter necklace,
   the LED rose dome, the watch, every bracelet and the rope chain, the slipper socks, the heated steering
   wheel cover, the heating pad and the figurines. `[delivery record]` may go on any eBay post. From the
   day a holiday's last eBay deadline passes, that holiday's Etsy captions carry "Print it tonight." A
   typed claim is checked against the same numbers and refused on any difference.
7l. **2026-11-02 to 2026-11-21 (owner "Yes 2-5", 2026-11-01): one gift post a day goes via the gift
   page.** The 17:00 UTC slot gets one of the five gifts on wavebreak8.pages.dev/gifts (`meta_post.PAGES
   ["gifts-page"]["anchors"]`), the one posted longest ago that the 7 day rule allows, as an ordinary
   carousel of that gift with `"via": "gifts-page"`. Every gate runs as for any post of that gift; only
   the link changes: Facebook links the page at that gift (`/gifts/#necklace` and so on) and Instagram
   says "Link in bio: our Christmas gift page." With 5 gifts and the 7 day rule that is about 5 such posts
   a week; a day with no gift allowed fills the slot as usual. Its clicks count in goal 7 like any post.
   It stops after 2026-11-21, the Christmas order-by date (`PAGES["gifts-page"]["via_until"]`).
8. **No team or family engagement as customers.** On 2026-10-02 every one of the 9 comments on
   the store's posts came from the owner, Guy, Guy's second account or family, and two read as
   customer testimonials no order backs (deleted the same day, journal). A testimonial that
   misstates someone's experience, or comes from the business's own people without a disclosure,
   breaks the FTC rule on reviews and testimonials (16 CFR 465.2 and 465.5, in force since
   2024-10-21). Guy answers real people; nobody from the store likes or comments as a buyer.

## Before a paid ad (owner "Let's do it", 2026-11-12; why: `docs/mark-gaps-2026-11-12.md`)
1. **The margin line goes on the card.** `python meta_ad.py margin <key>` and show its line to the owner with the
   ad, pass or not. `build` prints it too. It advises; the yes is still the owner's.
2. **Each ad names the belief it speaks to**, from that product's "what he must believe" list. No list, no ad:
   write the list first.
3. **Stills before film.** Several plain image ads, one idea each, each in its own ad set, before money goes
   into a film. Film the idea that wins.
4. **Read the running test before starting on another product.**
5. **The small-ask pass, on every new ad script and every new Reel script** (owner "A", 2026-11-14; from Mark's
   micro commitments reel, `docs/instagram-saves.md` row 144). Before the script goes to the owner, go through it in
   steps of 5 to 10 seconds and write beside each step the one small thing the viewer is asked to do there: look
   at something, think of something, answer in their head, keep watching for the next thing. A step with no ask
   gets one, or is cut. The biggest ask (tap, buy) comes last. A still ad gets the same pass on its lines, top
   to bottom. Show the owner the script with the asks marked. It is a writing prompt, not a score: Claude's last
   ad checklist predicted nothing on our own 20 Reels (2026-11-09), so no script is ranked or rejected by it, and
   whether it helps is read from a registered test (`docs/brand-testing.md`), not assumed. An ask never claims
   what the product's record does not show.

## Links that work

Instagram captions do not make links clickable. Clicks come from Facebook post links, the
Instagram bio link, and Stories.

Since 2026-09-29 (owner "bio and link set") the Instagram bio link is one fixed address, all the
store's items newest first: `https://www.ebay.com/sch/i.html?_ssn=wavebreak8&_sop=10`, set by the
owner, not read by Claude (eBay refuses automated reads). The bio reads "Small everyday fixes for
home, car and outdoors. Ships to the US with tracking. Tap the link below." Instagram captions end
"Link in bio: all our items on eBay, newest first." and open with a hook line (who it is for, then
what they get), owner "yes captions" the same day. "Newest" means newest listing, not newest post,
so an older product sits lower on that page. Instagram product tags were weighed and declined:
Meta allows them only for products sold on a website the seller owns, never a marketplace.
Instagram's API cannot add a Story link sticker (2026-10-14), and adding it by hand is paused (rule
7f), so a Story goes without it for now.

**Since 2026-10-27 (owner "Done items 1 to 3") the bio carries 5 links:** all our items on eBay (the address
above), the Etsy shop `https://www.etsy.com/shop/Wavebreak8`, and three of the week's Reel products
(travel underwear bag 960018643329, fishing pliers 158373481301, closet hanger 158368615328). Etsy
captions on Instagram now end "Link in bio: our Etsy shop." The owner swaps the three product links;
each Monday Claude lists that week's Reel products (calendar `instagram-bio-reel-links`).

## Marketing skills

The vendored `social` skill (`.claude/skills/social/`, taken 2026-09-28) is the craft reference
for Reels, carousels and captions; its `VENDOR.md` lists what it must not be used for. Since
2026-10-03 the vendored `hooksmith` skill (`.claude/skills/hooksmith/`) is the reference for a
Reel's opening seconds and its caption hook; its `VENDOR.md` says why no caption may promise a
message or a link by message. Every new Reel script also gets the small-ask pass ("Before a paid ad", rule 5). The
owner's claude.ai account also shows Anthropic's "Marketing", "Customer Support" and "Design"
plugins, all added about 2026-09-23 (account level, not vendored here). Their skills load in these
code sessions (seen 2026-10-18; none appeared in the 2026-09-28 session). Like everything in
`docs/vendor.md`, each is a playbook and authorizes
nothing: the charter dials, the honesty bar and the freezes bind anything made with them. The
plugins' connectors to services the store does not use (HubSpot, Klaviyo, Intercom, Ahrefs and
the rest) stay unconnected.

## Higgsfield (AI pictures and video): in use through its API since 2026-11-04

Read 2026-09-29, revisited 2026-10-13 (not worth a test then). The owner loaded $10 prepaid on 2026-11-04
(owner "Done"); `higgsfield_video.py` checks the free price estimate before every paid run. It made the people
clips of both necklace ads on 2026-11-07. What a clip may show is charter goal 7. The old read, prices and
rights: `docs/history.md`.
What makes an AI ad look professional and sell, and what is wrong with our two necklace ads (read
2026-11-09): `docs/ai-ads-findings-2026-11-09.md`.
Which ad to make next (one hand-on-box body, 3 openings by angle, read 2026-11-09):
`docs/next-ad-research-2026-11-09.md`.

## Answering comments: `comment_reply.py` (built 2026-11-16)

The owner, 2026-11-16: "Yes comment replies without my yes" (charter dial COMMENT_REPLY, ask to auto;
`docs/owner-decisions.md`). The tool reads every comment on an account's Facebook and Instagram posts and
sorts each one:

- **OPEN:** a plain comment. Claude writes a reply in a session and the tool sends it with no yes.
- **HELD:** it names an order, a refund, a return, money, a scam, damage, a complaint or the law. The tool
  refuses to answer it. It goes to the owner.
- **answered:** one of ours already sits under it. **SKIP:** no words (a sticker or a picture).

`python comment_reply.py list` reads; `reply <account> <comment id> "<text>"` is a dry run and `--commit`
sends one. A reply may carry no dash, no banned product word, no figure of money or days, no promise, and
300 characters at most; a question about price or delivery is answered by pointing to the page. At most 20
replies a day. Each send is in the ledger with the command that deletes it.

Accounts: `wavebreak8` (key `META_PAGE_TOKEN`) and `oldmanwinterco` (key `META_PAGE_TOKEN_OMW`, the Page Old
Man Winter Co., id 1506129595908671, Instagram id 17841460421299786; made by the owner 2026-11-16). On
2026-11-16 the selftest passes (20 checks) and `list` was read live on wavebreak8: one comment in 30 days,
with no words. **No reply has been sent yet, and oldmanwinterco has not been read with its own key** (the
session that built this started before the key was saved). The words that hold a comment are a list, so a
complaint worded another way can read as OPEN: whoever writes a reply reads the comment first.

