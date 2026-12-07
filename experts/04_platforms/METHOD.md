# Platforms: fitting the place it runs

One job: keep a dated, sourced picture of each platform's rules and rewards, and the brand's own results there.

## Per platform, know
1. **What it rewards**: the signals it is known to weigh (watching through, re-watching, sending, saving, commenting),
   from the platform's own pages first, then measured studies, then claims (labelled).
2. **The frame**: length, shape, the parts of the screen its buttons cover, sound use and its rights.
3. **The words**: caption, on-screen text, tags, how search works there.
4. **The rules**: labels for made content, branded content, what gets a post limited.
5. **The timing**: when the brand's own audience is there, from the brand's own numbers.

## Rules
- Platform facts decay. Each carries its source and date; anything older than a season is re-read before it is relied on.
- The brand's own results outrank general advice the moment there are enough of them.

## Output
Platform facts are written once, here below, dated. A brand's results live in `brands/<b>/results.md`.

## Platform facts
Each line: the fact, its source, the date read, and the finding that holds the evidence.

**Instagram**
- Publishing limit: 100 posts by API per account in a 24-hour moving period, a carousel counts as one. The same page's carousel section and the content_publishing_limit reference still say 50. A live account's endpoint returned quota_total 100, quota_duration 86400. No limit is published for app posting. https://developers.facebook.com/docs/instagram-platform/content-publishing/ and https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/content_publishing_limit, read 2026-11-22 (research/findings/2026-11-22-q-0003.md)
- Trial Reels, who may post them: a public account that is eligible for recommendations, with at least 200 followers if professional (business or creator) or 1,000 if personal. Read 2026-12-04 on planoly.com (updated 2026-10-23) and superprofile.bio (updated 2026-10-30), both citing Instagram Help (help.instagram.com/1013292530224018), which did not load here, so the number is second hand. Meta refuses below it (subcode 2207081, 2026-11-25, 13 followers). @upagaindogs had 1 follower on 2026-12-04 (inbox.py).
- Trial Reels: shown to non-followers first. Metrics arrive after about 24 hours. Optional sharing to followers if views in the first 72 hours are good. Can be posted by API with trial_params (MANUAL or SS_PERFORMANCE). No daily limit stated. https://creators.instagram.com/blog/instagram-trial-reels (2024-12-10), read 2026-11-22 (research/findings/2026-11-22-q-0003.md)
- Reuse: of two or more identical posts, only the original is recommended. Accounts that keep posting others' content lose recommendations. Having no visible watermark is a factor. Since 2026-04-30 this also covers photos and carousels, and an account is judged over a month. https://creators.instagram.com/blog/recommendations-and-originality (2024-04-30) and https://petapixel.com/2026/04/30/new-instagram-policies-target-reposted-content/, read 2026-11-22 (research/findings/2026-11-22-q-0003.md)
- Frequency, measured: Buffer, 2.1 million posts from 102,000 accounts, each account compared with itself. Against 1 to 2 posts a week, reach per post was +12% at 3 to 5 a week, +18% at 6 to 9, +24% at 10 or more. No band above 10 a week. https://buffer.com/resources/how-often-to-post-on-instagram/ (2025-08-13), read 2026-11-22 (research/findings/2026-11-22-q-0003.md)
- Frequency, claimed: Mosseri, reported by Routenote, says there is no single right number, some successful accounts post five Reels a day, and posting more brings more reach. The Reel itself was not watched. https://routenote.com/blog/how-often-you-should-post-on-instagram/ (2024-12-06), read 2026-11-22 (research/findings/2026-11-22-q-0003.md)

**Meta (Instagram and Facebook)**
- Spam: posting at very high frequencies, by hand or by machine, is banned, with no number given. Lower frequency can be restricted with other signs, such as repetitive content. https://transparency.meta.com/policies/community-standards/spam/, read 2026-11-22 (research/findings/2026-11-22-q-0003.md)

**Facebook**
- Reels by API: 30 per Page in a 24-hour moving period. 3 to 90 seconds, at least 540 by 960, 24 to 60 frames a second. https://developers.facebook.com/docs/video-api/guides/reels-publishing, read 2026-11-22 (research/findings/2026-11-22-q-0004.md)
- Own content: the same content may be shared on any of your own Pages and profiles. Duplicates of others' videos get less distribution. Accounts that keep reusing others' content lose monetization and reach. https://creators.facebook.com/blog/combating-unoriginal-content (2025-07-14), read 2026-11-22 (research/findings/2026-11-22-q-0004.md)

**TikTok**
- Publishing limit, API only: Direct Post has a cap per creator account in 24 hours, usually about 15 posts a day, shared by all API clients. An unaudited client may post only private (SELF_ONLY) videos, for at most 5 users a day. No cap is published for app or web uploads. https://developers.tiktok.com/doc/content-sharing-guidelines (updated 2026-08-04), read 2026-11-22 (research/findings/2026-11-22-q-0003.md)
- API errors and rate: 6 upload starts a minute per user token. spam_risk_too_many_posts means the API's daily cap is reached; spam_risk_user_banned_from_posting also exists. https://developers.tiktok.com/doc/content-posting-api-reference-direct-post (updated 2026-10-27), read 2026-11-22 (research/findings/2026-11-22-q-0003.md)
- Rules: unoriginal or reused material with nothing new added is not shown in the For You feed. Several accounts are allowed if not used to deceive. Automation tools, scripts or tricks designed to bypass TikTok's systems are banned. https://www.tiktok.com/community-guidelines/en/integrity-authenticity (effective 2026-09-24), read 2026-11-22 (research/findings/2026-11-22-q-0003.md)
- Frequency, measured: Buffer, 11.4 million posts from 150,000+ accounts, each account compared with itself. Against 1 a week, views per post were +17% at 2 to 5 a week, +29% at 6 to 10, +34% at 11 or more. The middle post held at 459 to 506 views; the 90th percentile rose from 3,722 to 14,401. No band above 11 a week. https://buffer.com/resources/how-often-should-you-post-on-tiktok/ (2025-10-08), read 2026-11-22 (research/findings/2026-11-22-q-0003.md)

**YouTube**
- Uploads by API: 1 unit in the Video Uploads quota bucket, 100 calls a day. Videos from unverified projects are not restricted to private. Each channel also has a daily upload limit across desktop, mobile and API, with no number published. https://developers.google.com/youtube/v3/docs/videos/insert and https://support.google.com/youtube/answer/57407, read 2026-11-22 (research/findings/2026-11-22-q-0004.md)
- Shorts average over 200 billion daily views (Neal Mohan, Cannes 2025, official). https://blog.youtube/news-and-events/neal-mohan-cannes-2025/, seen 2026-11-22 (research/findings/2026-11-22-q-0004.md)

**Across platforms**
- Clipping marketplaces: brands pay other people's accounts per 1,000 views. Content Rewards states $18M+ paid, 600,000+ creators posting, 6,000+ funded campaigns and 1,900+ brands (self-reported). https://contentrewards.com/about (updated 2026-11-18), read 2026-11-22 (research/findings/2026-11-22-q-0004.md)
- Volume, Hormozi's rule of 100, in his own videos: 100 primary actions a day per person until the goal, first set at 90 days. Outreach counts in people reached (100), content in minutes of making (100), ads in dollars ($100) plus 100 minutes of ad work. https://www.youtube.com/watch?v=UR9dO1jZemE (00:00:49 to 00:05:31) and https://www.youtube.com/watch?v=vhOV_Od0A3M (04:21:23), read 2026-11-22 (research/findings/2026-11-22-q-0005.md)

**TikTok API audit (2026-11-22)**
- Unaudited API clients post private only (SELF_ONLY) and serve up to 5 users in 24 hours; public posting needs an audit, whose duration TikTok does not state; audited creators are capped at typically around 15 posts a day. Official: https://developers.tiktok.com/doc/content-sharing-guidelines (research/findings/2026-11-22-q-0018.md)

**Facebook Reels key check (2026-11-22)**
- The Old Man Winter Co. Page key (from `me/accounts`) holds `pages_show_list`, `pages_read_engagement`, `pages_manage_posts` and the CREATE_CONTENT task, which Meta's Reels doc asks for; never expires; not tested by a real post. The stored `META_PAGE_TOKEN_OMW` expired 2026-11-16. The Page has 1 follower and 0 Reels. Owner line: try 6 Facebook Reels a day for 14 days? (research/findings/2026-11-22-q-0017.md)

- 2026-11-23: a TikTok video page read with a plain request carries caption, plays, likes, comments, shares, saves, follower count, AI label and paid-ad flag with no login; oEmbed and tag pages give none of that; comments are not in the page (research/findings/2026-11-23-q-0026.md)

- 2026-11-23: TikTok discover and tag pages hold no video list, so finding films to read needs a link first (search or the owner's saves); counts then read off the video page (research/findings/2026-11-23-q-0031.md)

**Instagram, view to profile visit (2026-11-23)**
- No public source measures profile visits or link clicks per 1,000 Reel views, or any mechanism's lift, so "low or normal" cannot be said. Ours: 5.5 profile visits and 7.0 page visits per 1,000 views, 11 followers from 55 visits (20%; Flick claims 13.5% average). Meta gives no per-Reel visits, so test by a change on the account's daily profile visits and the page's tagged visits. Evidence: research/findings/2026-11-23-q-0038.md

**Instagram, end card test plan (2026-11-23)**
- Three arms (today's end card; price and offer first; "Link in bio" written over the last live scene), run in day-blocks and read on account daily profile visits per Reel view. Views per arm to see a doubling of 5.5 per 1,000: about 4,300 (about 9 days for all three at 1,440 views a day); to see +50%: about 14,300. "Comment WORD" is not testable while the message permission is refused. Evidence: research/findings/2026-11-23-q-0039.md.

**Instagram, Trial Reels reach (2026-11-24)**
- No study compares non-follower reach of Trial Reels with grid Reels. Public tests are tiny and point both ways (Kapwing 2 Reels: 2,258 against 949, and 802 against 836; Buffer's audio test: trials near 180 views against 1,500 to 5,000). Instagram's 80% is a share of creators, claimed. Our own Trial Reels so far: 0. The 14-day test design is the answer; owner decides. research/findings/2026-11-24-q-0019.md

- 2026-11-24 (research/findings/2026-11-24-q-0056.md): web search cannot list TikTok or Instagram posts (discover pages hold no posts or counts); a known post URL does load its plays, likes, shares and caption by plain page fetch, so reference hunting needs URLs first (q-0057).

- 2026-11-25 (research/findings/2026-11-25-q-0060.md): routes that read a post by URL, tested on 6 TikTok and 4 Instagram URLs. TikTok page data works on 5 of 6 (caption, plays, shares, saves, linked product); tikwm.com (third party, claimed) read 6 of 6 and matched the page to rounding; Instagram /api/v1/oembed/ gives caption and author on 3 of 4 posts, no plays; TikTok oembed, embed/v2 and noembed give nothing. Comments and listing posts still unreadable.

- 2026-11-25 (research/findings/2026-11-25-q-0068.md): on 13 mask posts at 100K+, on-screen caption style (held to the last frame, first frame only, none) does not sort shares per 1,000 plays (medians 1.69, 2.04, 1.76; groups of 3, 3, 7). Treat a held line as free, not as a lever. Spoken arm untested.
- 2026-11-26 (research/findings/2026-11-26-q-0071.md): on 13 mask posts at 100K+, a spoken opening line (5 posts, median 1.76 shares per 1,000 plays) does not beat no spoken opening (8 posts, 1.87); a reacting relative or crew in frame reads higher than a wearer alone (2.04 and 2.15 vs 1.50) but on 3 posts each. Machine transcript, small samples.

**Facebook Reels on a tiny Page (2026-11-28)**
- research/findings/2026-11-28-q-0028.md: the Old Man Winter Co. Page (1 follower on 2026-11-22, 3 now) posted 32 Reels in 6 days: median 163 views, highest 1,102, 6,318 in total, 2 new followers. The Wavebreak8 Page (26 followers, other products) got a median 6 on 25 Reels. Meta gives no number for small Pages. Next read: 2026-12-06.

- 2026-11-29: public Reel pages show likes and comments but hide sends and views (5 of 5 read), so tag-ask versus keyword captions cannot be compared on sends from outside; use the account Insights for it. See research/findings/2026-11-29-q-0027.md.

- 2026-11-29: logged-out reads. TikTok plays: video page and tikwm both work (60 calls, 1 rate refusal); TikTok oEmbed gives nothing. Instagram: oEmbed gives caption only, embed and post pages give exact likes but no plays. Pace 1 request a second. See research/findings/2026-11-29-q-0116.md.

**How a good Reel is measured (2026-11-30)**
- research/findings/2026-11-30-q-0133.md: Instagram names the numbers (average watch time, likes for each reach, sends for each reach; skip rate in the first 3 seconds since Aug 2025) and publishes no threshold for any of them. The only measured outside bar found is for the opening, on YouTube Shorts (under 60% stayed rarely does well, the best 70 to 90%), and it is a different count from Instagram's skip rate. Read a film against the account's own past films first; an outside figure is a guide, never a pass mark.

**How Instagram widens a Reel (2026-11-30)**
- research/findings/2026-11-30-q-0134.md: in Instagram's words a Reel goes to "a small audience", the best to "a slightly wider audience", the best of those wider again; what passes each gate is the response of the audience in front of it (watch time, retention, shares, likes, comments). No audience size or threshold is published. Only eligible content enters: original, no visible watermark, inside the guidelines; of identical posts only the original is recommended. A professional account reads its own standing in the app under Settings, Account, Account Status. Since about 2026-08-31 a profile that presents an AI-generated person must carry the "AI-generated profile" label or lose recommendations (trade articles; Instagram's own post not opened).

**Profile pages give no video list (2026-12-01)**
- research/findings/2026-12-01-q-0034.md: a TikTok creator profile page (read logged out) holds account totals only, no video links or dates; discover pages and tiktok.com-limited web search also failed. 0 of 8 new in-window mask films found.

**Youth and prank wording, TikTok read, Instagram unreadable (2026-12-01)**
- research/findings/2026-12-01-q-0040.md: TikTok's live youth page bans "content that could harm young people, physically, emotionally, or developmentally" and says nothing on adult pranks; its harassment page likewise names no pranks. The Meta pages came back cut to the title, so Instagram is unconfirmed for all 3 shapes. Child-in-a-cart stays no.

**Profile visits by Reel cannot be read from the API (2026-12-01)**
- research/findings/2026-12-01-q-0042.md: per-media `profile_visits` covers FEED and STORY, not REELS; account `profile_views` was deprecated 2025-01-08. The q-0039 test needs the app's daily number, `profile_links_taps` by REEL, or the page's `ig` visits.

**Instagram Reel plays are unreadable logged out; Trial Reel insights (2026-12-01)**
- research/findings/2026-12-01-q-0048.md: 0 of 12 Reel versions read; Instagram sends logged-out requests to a login page, so cross-platform play pairs need the owner's logged-in view.
- research/findings/2026-12-01-q-0051.md: Instagram's Trial Reels page lists views, likes, comments, shares after about 24 hours; no followers vs non-followers split of views found (reach has one, per a secondary source). Owner line: check the split in the app on the first Trial Reel.

**Hashtag and search pages list no posts (2026-12-01)**
- research/findings/2026-12-01-q-0058.md and research/findings/2026-12-01-q-0064.md: TikTok tag and search pages, Bing, DuckDuckGo, Brave, YouTube results and the web search tool named 1 post URL in 9 routes (already known, 188 likes) and 0 at 100K+; Reddit and tikwm search returned 403. New mask references come only from links the owner pastes.

**Post-reading routes retried after 6 days (2026-12-01)**
- research/findings/2026-12-01-q-0062.md: TikTok page route read 4 of 6 URLs (5 of 6 on 11-25; one post went empty); tikwm read 6 of 6 both times; Instagram oembed read 4 of 4 and 2 of 2 own reels for caption only. Use the page first, tikwm as the backup.

- 2026-12-01 (research/findings/2026-12-01-q-0070.md): the AI label cannot be read from TikTok page data (field empty on all 17 held posts, including one earlier read as labelled); no same-account labelled/unlabelled pair could be built, so the label's effect on reach is unknown.

- 2026-12-02 (research/findings/2026-12-02-q-0081.md): TikTok discover (tag) pages carry no list of videos in their HTML, and WebSearch returns them and news write-ups rather than posts, so a "top posts of a tag" cannot be built from here; only posts whose URL is known can be read (tikwm single lookup works).

- 2026-12-07 (research/findings/2026-12-07-q-0201.md): YouTube Shorts are what Google's AI Mode cites most, per edward.builds (his claim); a Short's title should start with what buyers type, with a long description under it. Fault: brand_post.py youtube_words writes the mask brand's lines, link and tags for every brand, so it must be made brand-aware before Up Again posts to YouTube. Search Console can read Instagram and YouTube accounts as platform properties (which Google searches find the posts).
