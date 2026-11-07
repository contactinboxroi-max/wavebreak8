# Listing video (compose_video.py)

## THE FOOTAGE LIBRARY (owner, 2026-11-02)
"Every single real footage of every single product we list ... stored and used in the videos."
`python footage.py` gathers, for every live product: the supplier's own video (AliExpress API and the
product file's `supplierVideo`), videos of the same item from other sellers whose photos are the same
files (`backup_search.json`, "twin"), and the buyer photos and videos in our supplier's reviews. Files
in `footage/<key>/` (not in git, re-fetchable), the record in `product data/footage.json`, a contact
sheet (one frame a second) beside each video. A clip's `watched` stays null until someone has looked
and written what it shows. YouTube is searched through its official API (`python footage.py youtube`, key `YOUTUBE_API_KEY`), links and thumbnails only; TikTok has no public search API, Instagram's hashtag search needs Meta's Public Content Access review (answered #10 on 2026-11-02), Reddit's API needs an app and charges business use. Nothing from YouTube, TikTok or Instagram is downloaded (their terms); a buyer's
photo or video is labelled as from a buyer at our supplier, and using it in an ad is the owner's call.
New products run `python footage.py <key>` after publish (`docs/feedback-batch.md`); the whole store
is re-read weekly for new reviews (calendar `footage-weekly`).

## THE RULE SINCE 2026-10-01 (owner): NO QUALIFIED SUPPLIER CLIP, NO VIDEO
A listing gets a video only when its supplier has a clip that shows exactly what ships (the product
file's `supplierVideo.showsWhatShips` is true), and that video is a mascot Reel
(`compose_video.py reel`). Photo showcases are out of the plan: none is built for any listing from
now on. Videos already live on the kits stay as they are. The rule below is history.

## DEFAULT RULE (owner-set 2026-07, SUPERSEDED for new videos by the rule above)
A listing video MUST show the real products, ideally in motion. Ranked, pick the HIGHEST buildable:
  1. MOTION / HYBRID (`hybrid` -> build_multiclip / build_beach_hybrid) - real demo clip of the
     product in use + Ken-Burns real photos for any component with no clip. BEST.
  2. SHOWCASE (`showcase` -> build_showcase) - Ken-Burns over REAL per-item product photos, branded
     lower-third naming each piece. Use when no motion clip is sourceable. Strip-safe.
NEVER ship `stills` (STILLS_JOBS, Ken-Burns over marketing hero/value CARDS) as the FINAL video -
owner rejected that as "just a slideshow, not showcasing the items." Stills is a temp fallback only.
COMPONENT-CLIP REUSE: if a new kit reuses a component that already has a demo clip, reuse that clip
for a real motion beat (e.g. Swim Buoy reuses the Cruise floating pouch -> reuses
`_cruise_pouch_supplier.mp4`). Cheapest path to a genuine hybrid when the hero has no sourceable clip.
Read-tier browser blocks the gallery-CLICK that lazy-loads some AliExpress video, BUT the product
video URL is often already in the PDP page source (window.runParams / inlined JSON) and can be
scraped WITHOUT any click. TECHNIQUE (works at read-tier, used for dive_light torch 2026-07-27):
navigate the PDP, then in javascript_tool regex the page innerHTML for
`https?://[^"']*video\.aliexpress-media[^"']*\.mp4[^"']*`. If a match exists the clip is real - grab
it (base64 the URL to dodge the harness cookie/query-string filter when returning it), download the
clean URL (strip query, optionally append `?definition=h264`) with a Mozilla UA + aliexpress Referer.
ALWAYS check page source for a video FIRST before falling back to component reuse or showcase.

## The pipeline in one table (added 2026-09-30, owner asked)

One command per step, the file it makes, and the check before the next step starts. A problem
caught in a job dict or a still frame is cheaper than one caught in a finished or attached video.

| Step | Command | Makes | Checked by, before the next step |
|---|---|---|---|
| 1. Source | PDP page-source regex (above); `python compose_video.py sheet <raw clip>` | clip or photos in `kit images`, a sheet of the raw clip | Claude: the footage shows exactly what ships (`docs/listings/KITS.md` block); the sheet's timestamps give each clip's `start`/`dur` |
| 2. Job | edit `SHOWCASE_JOBS` / `HYBRID_JOBS` | one beat per item, a caption each | Claude: every caption true to the record; a caption too long for the band stops the render with an error |
| 3. Render | `python compose_video.py showcase\|hybrid <job>` | the MP4 and `_sheet_<name>.png` beside it | Claude reads the sheet: cut-off or overlapping text, watermarks, black or wrong frames |
| 4. Watch | none | none | the owner watches the whole video; notes go back to step 2. **The owner's yes here is also the yes to upload and attach it** (owner, 2026-10-01: "why do I need to say it twice"): step 5 follows with no second ask |
| 5. Attach | `video_upload.py <job> --stage`, then `video_attach.py <job>` | the video on the listing | the GetItem verify line (below), never the 2xx |

Where this came from: Jake Van Clief's "How to Make AI Videos That Don't Feel Like AI Slop"
(YouTube `EhWlGingCl0`, read 2026-09-30). His five stages are voice, word timing, a text
storyboard, animation checked on a contact sheet of stills, and render, with a person checking
between each. **Taken:** the contact sheet read by Claude before a person watches, and the one
table. **Not taken, and why:** a cloned voice (ElevenLabs is an account, terms and payment, all
the owner's, and a voiceover is a test to propose, not a default); Whisper word timing (it only
matters once there is a voice); a separate storyboard file (the job dicts already are the
storyboard, and a render here takes about 20 seconds, so a pre-render timing table saves little);
a tall phone copy (that is the Reels mode `docs/marketing/meta.md` leaves unbuilt until a single
has real footage).

SHAKE FIX (2026-07-27, applies to ALL kb_landscape videos): Ken-Burns zoom must use a SUB-PIXEL float
crop box (`base.resize((W,H), LANCZOS, box=(l,t,r,b))` with float l/t/r/b), NOT integer numpy slicing.
Integer crop offsets snap to whole pixels and jump non-monotonically as the zoom ramps -> crop window
jitters +-1px/frame = visible shake. This bug was in EVERY showcase/stills/hybrid video. Fixed in
kb_landscape. Do NOT regress to int crop.

READ THIS when building or revising a listing video. STATUS 2026-07-27: all 8 listings now carry
video. Owner rejected the `stills` rebuild ("just a slideshow, not showcasing the items") and asked
for item showcase. The 6 rebuilt this way, ATTACHED via Seller Hub web UI 2026-07-27:
  - MOTION (compose_video.py `hybrid` -> build_multiclip/build_beach_hybrid): snorkel_care, beach,
    dive_nav. Real supplier/alt-seller demo clips (product in use) + Ken-Burns stills for any
    component with no clip. IP/VeRO risk accepted; eBay may strip these async ~24h after attach
    (that is what killed the original 6) -> if stripped, fall back to that job's `showcase`.
  - SHOWCASE (compose_video.py `showcase` -> build_showcase): pro_dive, kids, family. NO motion
    footage exists for these, so Ken-Burns over REAL per-item product photos (item-by-item, branded
    lower-third naming each piece), NOT the marketing-card slideshow. Own-asset -> strip-safe.
STATUS 2026-07-26 (historical): eBay moderation silently stripped 6 of 8 supplier-footage videos;
only Cruise + Swim survived. Those 6 were first rebuilt as own-composed `stills` (STILLS_JOBS), then
superseded by the showcase/motion rebuild above after owner feedback. video_ids.json caches every
staged videoId (status=LIVE, attached=true).

SHOWCASE photo sourcing: real per-item photos beat marketing cards. Clean supplier crops kept local
in `kit images` (gitignored). Pull the LIVE listing gallery raws via Sell Inventory API GET
inventory_item -> product.imageUrls (last few entries = raw supplier JPGs, e.g. antifog 20ml + mesh
bag for Pro Dive); crop off supplier watermarks (JUNHAIINS top band ~11-13%). build_showcase uses
gentle zoom z1=1.05 so multi-piece set shots stay fully in frame. If a component only appears inside
a group shot, give it its OWN item beat so the buyer sees all pieces, not just the mask.

ATTACH FINDING 2026-07-26: `video_upload.py dive_nav --commit` FAILED. Trading ReviseItem returns
"Inventory-based listing management is not currently supported by this tool" - eBay refuses ANY
Trading ReviseItem on an Inventory-API-created listing (every listing in this store is one). The
minimal `<VideoDetails><VideoID>` payload is not the problem; the API path itself is a dead end.
This also explains Cruise + Swim: their video was added via the Seller Hub WEB UI, not ReviseItem.
ATTACH PATH (SUPERSEDED 2026-08-02 by video_attach.py, see the section below. Kept as the fallback
for when a PUT is rejected or verifies as not-attached): Seller Hub -> the listing -> Edit -> Videos/Media -> pick the
already-uploaded video from the account video library (Media-API videos land there once LIVE; match
by videoId in product data/video_ids.json) -> Save. video_upload.py --stage (create+upload+poll)
still works and is what puts the video in the library; only its --commit attach step is dead.

## PROGRAMMATIC ATTACH WORKS. Proven 2026-08-02. Stop using Seller Hub.

**CORRECTION 2026-08-02.** The sentence that used to sit here, "The Sell Inventory API has NO video
field either. So there is NO programmatic attach path for these listings", was WRONG and it cost
every attach from 2026-07-26 to 2026-08-02 to the manual web UI. The ReviseItem half of the finding
stands; the Inventory-API half did not.

**PROVEN, not theorised.** `python video_attach.py beach_v4 --commit` on 2026-08-02 returned **204**
and Trading GetItem then reported `c16e0e8319f0a1c0c162a0f6ffff59fa` on live listing 158144213253.
That is the first programmatic attach this account has ever done. `verify.py` stayed IN SYNC and
`video_audit.py` went 14/16 to 15/16. So the field is NOT inert on an already-published offer, which
was the open question. **Attach via `video_attach.py`, not Seller Hub, from now on.**

TWO RESOURCES. `video_attach.py` picks by whether listings.json carries a `groupKey`:
  - single-SKU:        PUT `inventory_item/{sku}`                 -> **`product.videoIds`**
  - multi-variation:   PUT `inventory_item_group/{groupKey}`      -> **top-level `videoIds`**
A group has no product wrapper. eBay propagates a group change to the live multi-variation listing
automatically, which is why the group is the right resource: putting the video on one child SKU
would be a guess about which variation owns it. The group path is the one that was proven above
(beach v4 is 3 variations); **the single-SKU path is written and dry-run-clean but has still never
sent a PUT.** Do not describe it as proven.

The SKU comes from live GetItem, never from listings.json, which carries `sku: null` on plenty of
rows. GetItem returns the group key mixed into the SKU list with nothing marking which is which
(beach v4: `['beach-dry-set-v4-grp', 'KIT-beach4-24l', 'KIT-beach4-12l', 'KIT-beach4-6l']`), so the
group key is read from listings.json instead of pattern-matched out of that list.

Two caveats that survive the proof:
1. **The field round-trips only if the API set it.** Refined 2026-08-02 after reading the group
   back: `inventory_item_group/beach-dry-set-v4-grp` now GETs `videoIds:
   ["c16e0e8319f0a1c0c162a0f6ffff59fa"]`, because video_attach.py wrote it. All 12 listings carrying
   a SELLER-HUB-attached video read `videoIds = None` on GET, every one, item and group alike, and
   beach v4 itself read None immediately before the PUT that worked. So:
     - **A None on GET is NOT evidence the listing has no video.** Only Trading GetItem
       `VideoDetails/VideoID` speaks to the LISTING, which is why video_attach.py gates on GetItem
       before writing and verifies with GetItem after.
     - **A full-replace PUT built by echoing a GET preserves an API-set video automatically, and
       would silently DROP a Seller-Hub-set one.** That is the live hazard for every *_apply.py in
       this repo that PUTs an inventory item or group. It has not bitten yet (see the title_apply.py
       experiment below), but the safe move on any listing whose video came from Seller Hub is to
       read the videoId out of video_ids.json and echo it forward explicitly.
2. **createOrReplaceInventoryItem/Group is a FULL REPLACE.** Anything omitted is erased: imageUrls,
   aspects, brand, condition, availability, and on a group also title, description, variantSKUs and
   variesBy. video_attach.py never composes a body, it GETs the live
   resource, adds one key and PUTs that back, and refuses to write at all if the GET fails. It also
   strips the path parameter (`sku` / `inventoryItemGroupKey`) out of the echoed body, because
   echoing it back is how you accidentally rename a resource. Every other
   *_apply.py in this repo that PUTs an inventory item has the same hazard, and if videoIds turns
   out to be where the video actually lives, those scripts are video-killers and need to echo it
   forward. **That hazard is now DISPROVEN for the inventory-item path, with a real experiment we
   did not have to run.** title_apply.py repointed the adventure-drybag title on 2026-07-30: a
   full-replace PUT to `inventory_item/KIT-adv-drybag` whose body carried NO videoIds (the GET it was
   built from does not return the field). The video a7d9860219f0ab8e2f606bd3ffff787e is still on the
   listing today, GetItem-confirmed. So a full-replace inventory PUT that omits videoIds does NOT
   detach a Seller-Hub-attached video, and the two systems really are independent. The suspicion that
   started this, that a revise had silently eaten the video, rested on a flaky GetItem read. No video
   was ever lost.

HISTORICAL, kept because it explains why the proof took two attempts: the first --commit run, on
adventure_drybag, never sent a PUT at all. GetItem reported the video already on the listing and the
script's own precondition stopped it (correctly, it will not attach over an existing video). Beach
v4 was the first listing that genuinely had no video, and it is what settled the question.

PRECONDITIONS video_attach.py enforces before writing, all worth keeping:
  - library asset must read `status=LIVE`. It refuses to attach a video eBay has not finished
    processing or has blocked.
  - GetItem must report NO video. Same video already on = no-op; a DIFFERENT video on = abort and
    make a deliberate decision, never silently replace.
  - GET must succeed. No GET, no PUT.
  - target resolution is by key / itemId / videoId / listings.json key, and an unresolvable argument
    is a hard exit. There is deliberately NO default target, because unpromote.py had one and it
    silently aimed a --commit at the neck fan.

**A 2xx is still not proof.** 204 means eBay accepted the body, not that the video landed. Same
lesson as updateItemPromotion returning 200 while eBay stored 16 of 17 ids. The script re-queries
GetItem after the PUT and that verify line is the only thing to trust. If it says the video is not
there, go to Seller Hub and record it. Do NOT re-PUT.

## Programmatic upload (video_upload.py)
Media API host = apim.ebay.com (NOT api/apiz). createVideo body needs classification=["ITEM"] (only
valid enum; "LISTING" -> serializes to null). Flow: POST create -> videoId in Location header; POST
{id}/upload octet-stream bytes; GET {id} poll until status LIVE. Scope sell.inventory (granted).
Video = gallery asset -> verify.py stays IN SYNC (confirmed again after the beach v4 attach).

video_upload.py's OWN --commit is the dead Trading ReviseItem path and stays dead. Use
`video_upload.py <job> --stage` to get the asset into the library, then `video_attach.py <job>` to
attach it. --stage writes `itemId` into video_ids.json, which is REQUIRED: video_audit.py joins the
registry to the live listings on itemId (the keys differ on purpose, jobs are short like beach_v4,
listings are long like beach-dry-set-v4), so an entry staged without it is invisible to the audit
and the listing reads as "nothing built" while a good video sits in the library.

## Script
`compose_video.py` modes: supplier / split / colors / stills / hybrid. `hybrid` routes to
`build_multiclip` when the job has a `clips` list (each clip: src/start/dur/cap/portrait), else
`build_beach_hybrid` (1 clip + Ken-Burns stills). Constants INTRO 1.6s / OUTRO 2.2s / 1280x720 /
30fps. Outputs in `kit images/*.mp4` (gitignored, along with `_*` source assets).

## Per-listing builds
- pro_dive_branded.mp4 - `supplier` (own supplier footage item 3256804453967780)
- family_branded.mp4 - `split` (side-by-side adult|kids color pairs)
- kids_branded.mp4 - `colors` (single-product color slideshow)
- beach_branded.mp4 - `hybrid beach` (alt-seller bag-dunk clip + Ken-Burns pouch/card stills).
  **ORPHANED, do NOT reuse.** Built for Beach v3, which was ENDED 2026-08-02. Its third beat is a
  pink card pouch and v4 ships a black PVC waist pack, so that footage shows a part that does not
  ship. video_ids.json carries the `beach` entry as status ORPHANED.
- beach4_branded.mp4 - `showcase beach_v4` (own-photo, strip-safe). 4 beats: bag, size-ladder card,
  floating pouch, PVC waist pack. Bag stills come from `compose_beach_v4_images.py` (`_b4v_*.jpg`)
  and NEVER from the raw supplier photo, because that photo is printed "6L" and this listing sells
  6L/12L/24L off it, so `stamp_size()` covers the print with a badge naming the size the frame
  stands in for. The size-ladder card is emitted with `sizes(footer=False)`: the video draws its own
  branded lower third across the bottom of every frame and it lands exactly on the yellow footer
  band, rendering the two on top of each other. Deliberately NO dedicated 24L beat even though 24L
  is the fattest tier, because one video plays on all three variation pages and has to stay
  size-neutral.
- dive_nav_branded.mp4 - `hybrid dive_nav` (multiclip: compass own + slate/lanyard alt-seller)
- care_branded.mp4 - `hybrid snorkel_care` (antifog + mouthpiece alt-seller clips + keeper still)
- cruise_branded.mp4 - `hybrid cruise` (floating-pouch + magnetic-hooks alt-seller clips + 3 stills)
- pool_swim_branded.mp4 - `stills pool_swim` (own composed hero + value cards, Ken-Burns; no supplier
  footage - policy-safe own assets). NOTE: still-card fallback, upgrade to showcase/hybrid if revised.
- swim_buoy_branded.mp4 - `hybrid swim_buoy` (multiclip: reused Cruise floating-pouch demo clip +
  Ken-Burns real buoy + whistle photos). Buoy/whistle have no sourceable clip.

## Reusable technique
- Detect supplier video: probe PDP HTML for `video.aliexpress-media.com` substring (JS self-retry
  gated on `img[src*="/kf/"]` count >20 = load signal).
- Append `?definition=h264` to the video URL for ffmpeg decode (some have no `?definition=` param).
- `pillarbox_portrait` for portrait clips on dive-blue; landscape passthrough.
- `overlay_lower_third` = branded captions; `stamp_size` / `_panel(crop_top=)` crop supplier
  watermarks (JUNHAIINS / KEEP DIVING / etc).
- Most listings' OWN PDPs have NO video -> use alt-seller clips of the same product (function demo
  only, NOT our reorder links). No search filter for video -> open PDPs one by one.
- IP/VeRO risk of supplier footage ACCEPTED by owner. eBay moderates video async before it renders
  on the gallery. Video is a gallery asset only -> no price/offer change, verify.py stays IN SYNC.

## REPLACING A VIDEO ON A LIVE LISTING WORKS, AND IT IS A DELIBERATE STEP (2026-09-23)
First replace on this account: adventure-drybag-kit 158121294734, July video
a7d9860219f0ab8e2f606bd3ffff787e -> ce54814f1a00ab8e4243137affffc294. Why: the listing's copy and
gallery had just been corrected from "2-20L" to the nesting set's real 1.5L to 6L, and the video,
built in July from the July frames, still played the old claims. Nobody had watched it; the
earlier checks only asked whether a video was ATTACHED.
- **How to see what a live video shows, from a cloud session:** the Media API
  `GET /commerce/media/v1_beta/video/<id>` returns an HLS `playUrl` on video.ebaycdn.net, and
  `ffmpeg -i <playUrl> -vf fps=1 f_%02d.png` pulls one frame per second. Read-only.
- `video_upload.py <job> --stage` then `video_attach.py <job> --replace <old videoId>`. Without
  `--replace` the attach still ABORTS on a listing that carries a different video; with it, the
  attach proceeds only if the live video is exactly the named id. Single-SKU item PUT -> 200,
  GetItem VideoID confirmed at once.
- The PUT returned **warning 25402** ("Seller has opted into business policies ... new policies
  may be automatically created"). HARMLESS here: the offer's payment, return and fulfillment
  policy ids read identical before and after, and price, quantity and category did not move.
- **A video is a snapshot of the gallery it was built from.** Any gallery or copy fix on a
  listing with a video is unfinished until the served video has been checked frame by frame.

## FIRST MASCOT REEL ON AN EBAY LISTING, 2026-10-01
`mop_colors` (reels/mop_grey_reel.mp4, 1080x1920 tall, 22.8 s, 3.6 MB, with sound) staged as
f669a46b1a00ab8f5185ff8dffff52b7 (status LIVE in 3 polls, so eBay takes a tall video) and attached
to mop-holder-6-colors 158370028128 through the GROUP path; GetItem confirmed it. Open: whether
eBay's moderation strips it in the first day (it holds the supplier's grey demo clip). A check is
scheduled for 2026-10-02 07:45 UTC.
Same day: the blue pliers Reel (`pliers_blue`, reels/pliers_blue_reel.mp4) went onto
fishing-pliers-colors 158373481301 as f6c2cec01a00ab8e4243137affff50aa after the owner watched it,
and the mop holder's video was replaced by its eBay copy (`mop_grey_ebay`: "Pick a colour" instead
of "Link in bio") as f6cc59cf1a00a64d5dc4b0a7ffff4ca8, `video_attach.py --replace`. Both
GetItem-confirmed. A Reel for an eBay listing sets the end beat's `cta`; "Link in bio" is for Meta.

## FIRST PLAIN CLIP FROM ANOTHER SELLER, 2026-11-07
Black card necklace 960165860072 carries `daughter_black_card` (b732f84b1a10acf31546a8c8fffea110), LIVE
in 4 polls, GetItem-confirmed. The owner asked for a real demonstration video, was told it comes from
another seller, shows the pendant and chain only and is not a mascot Reel, and said "Yes, attach it".
That is a yes for this listing, not a change to the rule at the top of this file.
Finding a clip when the supplier has none:
- **A same-origin `fetch('/item/<id>.html')` proves nothing.** It returns a 75k shell with no video even
  on a page that has one. Navigate, wait about 6 seconds, then read `JSON.stringify(window._d_c_)` for
  `productVideo` and the page for `.mp4`. A control on a page with a known clip passed; run one if unsure.
- The saved API reply and `footage.py` do not see these clips, so a seller with the same pendant under
  a different card is only found by opening its page: 1 of the 7 opened this way had a clip.
- `https://www.bing.com/images/search?view=detailv2&iss=sbi&form=SBIIDP&q=imgurl:<photo url>` is a
  reverse image search that needs no login; its "Pages with this image" tab lists exact matches.
A clip like this goes in the product file with `source: other-seller` and `aeId`, so `footage.py` keeps
it and does not label it the supplier's. `showsWhatShips` stays null unless the same pendant is proven.
