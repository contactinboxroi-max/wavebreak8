# Ideas from the owner's Instagram saves

Read 2026-10-03 from the Instagram export of `wavebreak8` (`your_instagram_activity/saved/saved_posts.json`,
16 saves, captions included; the export file itself is not kept). The owner asked for anything with
money potential, for this store and for any real business opportunity outside eBay (owner,
2026-10-03). This file holds findings, not authorization: an idea worth doing gets its own yes, and
nothing here is built before 2026-11-15 unless the owner asks for it.

Every caption was read in full by Claude, not sent to `route.py`: 16 items, and each verdict is a
judgment with no checkable right answer. The 7 reels whose caption said nothing were watched the same
day with `vidiq_watch_shortform_content` (owner "watch them too"); the balance went from 140 to 133
credits, 1 a reel, not the 10 the tool lists. Tool and repository names in those rows are as vidIQ
read them off the screen. **No GitHub repository named here is installed without a review first**
(`docs/vendor.md`): each would run beside the store's eBay and Meta keys.

**Piles:** A helps this store. B a real opportunity outside eBay. C does not hold up, or is not worth
it here. Have: the store already has it.

## The verdicts

| # | Saved | Creator, link | What it says | Pile | Verdict |
|---|---|---|---|---|---|
| 1 | 2026-10-03 | `nick_saraev`, [reel](https://www.instagram.com/reel/DdZPRfiStXv/) | Three Claude Code add-ons for SEO: a Google Search Console connector, OpenSEO (free keyword research and site audits), and a skill for getting cited by AI assistants | B | All three work on a website you own. The store has none: it sells on eBay, and Instagram product tags were declined for the same reason (`docs/marketing/meta.md`). Reopen only if the owner opens a web store of their own. |
| 2 | 2026-10-03 | `jayantcreates.ai`, [post](https://www.instagram.com/p/Ddygd0nIMoz/) | Claude builds Instagram carousels as code (1080x1350), copying the structure of posts the niche saves, and posts them | A, later | The best fit in the list: the store already draws its explainer cards in code. `meta_post.py` posts single photos and Reels only, so a carousel needs a change to it (owner's yes). Two claims do not hold as written: the view numbers are the creator's own and cannot be checked, and as far as known Instagram shows save counts only to the account that posted, so "finds what your niche is saving" cannot come from Instagram's official API. Fit: one carousel against one single photo, after the two running Meta tests read (2026-10-19, 2026-10-25). |
| 3 | 2026-10-03 and 2026-03-14 | `hormozi`, [reel](https://www.instagram.com/reel/DaJxCAgOFrj/), [reel](https://www.instagram.com/reel/DUPYKArCPpN/) | A free "scaling roadmap" for commenting MAP (saved twice) | Have | A lead form for Acquisition.com. The useful part, his frameworks, is already mapped onto this store in `docs/marketing/hormozi-frameworks.md` (2026-09-18). |
| 4 | 2026-10-03 | `benkimball.ai`, [reel](https://www.instagram.com/reel/Da1vl5dtj1q/) | Claude recognising what is in an image | Have | In daily use: listing photos, video contact sheets (`docs/video.md`). |
| 5 | 2026-10-03 | `benkimball.ai`, [reel](https://www.instagram.com/reel/DduqYBaPFFr/) | A Claude skill that finds the right skill for a task | Have | These sessions already search and suggest skills. |
| 6 | 2026-10-03 | `nikihasmotion`, [reel](https://www.instagram.com/reel/Dad5GH3vi8y/) | Watched: Motion (motion.so, "by Mosaic"), added to claude.ai as a connector, makes an animated promo video from a typed request; no voice, on-screen steps only | C | An animated text promo is what the Reels rule rules out for products ("only real footage", `docs/marketing/meta.md`), and the store already renders its Reels in code (`compose_video.py reel`). The "$10,000 ad" is the wording typed into the prompt, not a result; "5 minutes" is not shown; the price is not stated. |
| 7 | 2026-10-03 | `personalbrandlaunch`, [reel](https://www.instagram.com/reel/DaYca3Aj4U7/) | Watched: a podcast clip with a 3-step Instagram plan. Search your niche on Explore, save 100 Reels over 1 million views; write 30 scripts on their hooks with your own knowledge and post one a day on one account until one takes off; then repeat that hook and topic in new formats | A, later | Free, and the store already has both halves: vidIQ's outlier search finds Reels far above their creator's usual views by topic (5 credits a search, no saving by hand), and `Skill(hooksmith)` writes openings. Fit: borrow proven hooks from home-organising Reels for the store's openings and captions, as one registered test after the running Meta tests read. The "1 million followers in 6 months" is the interviewer's question and the "$2M with one video" is the podcast's title; neither is shown. |
| 8 | 2026-10-03 | `itstundeanthony`, [reel](https://www.instagram.com/reel/DdJsVxhCCLM/) | Watched ("fact or hype" series): Caveman (`juliusbrus/caveman`), a free Claude skill that makes Claude answer in fewer words | C | His own test cut output by about 30% and 51%, not the 65% claimed. Not for this store: the saving comes from dropping words, and the owner's writing standard wants full plain sentences with every caveat (`docs/writing.md`). |
| 9 | 2026-10-03 | `itstundeanthony`, [reel](https://www.instagram.com/reel/Dd6izTYiln1/) | Watched: Agent Reach (`Panniantong/agent-reach`), open-source code that lets an AI agent read 13 sites (Reddit, X, TikTok, Instagram, YouTube and others) without paid APIs | C | Shown working on Reddit and X. Not worth the risk here: unreviewed code beside the store's keys, and most of those sites forbid automated reading in their terms. Its one use for the store, reading Reddit for product ideas, is a weaker signal than the eBay sales data the daily batch already reads. |
| 10 | 2026-10-03 | `itstundeanthony`, [reel](https://www.instagram.com/reel/DdWmIHTC322/) | Watched: brag (`latent-spaces/brag`), a Claude skill that turns a project into a 20-second animated launch video | C | Claimed "in seconds"; it took about 10 minutes and $6.17 of Claude usage (shown on screen) for one video. Animated text again, which the "only real footage" rule rules out for products. |
| 11 | 2026-10-03 | `itstundeanthony`, [reel](https://www.instagram.com/reel/DclpFAJiyuv/) | Watched: claude-watch (`taufix0123-collab/claude-watch`), a Claude skill that downloads a video, reads its frames, transcribes the sound with OpenAI's Whisper and writes a report | Have | vidIQ did exactly this for these 7 reels at 1 credit each. claude-watch needs an OpenAI account and paid key (the owner's), and downloading Instagram videos by script is against Instagram's terms. Worth a look only if vidIQ stops covering it. |
| 12 | 2026-10-03 | `aspirenest0b9`, [post](https://www.instagram.com/p/DXeiMdRiYEw/) | Five Claude Code skills to replace a Meta ads agency: competitor ad spying, gap analysis, 20 ad variations, account audit, ad scoring | C | The store runs no Meta ads (no paid boosting, `docs/marketing/meta.md`), and the spying step cannot work as described for US sellers: Meta's Ad Library API returns commercial ads only when they ran in the EU or UK. The free part worth keeping: the Ad Library website shows any advertiser's active ads by hand, a way to see which hooks other sellers of the same product use. |
| 13 | 2026-10-01 | `thesenuka`, [post](https://www.instagram.com/p/DdJd5j8iNw6/) | An ad for an Instagram coaching program | C | Sells coaching to businesses that win clients through lead generation; the store does not. |
| 14 | 2026-05-26 | `evolving.ai`, [post](https://www.instagram.com/p/DX9TVLojYTa/) | Boris Cherny's eight tips for Claude Code | Have | This repo already runs on them: `CLAUDE.md`, planning first, checks, routines. |
| 15 | 2026-05-13 | `seanwerbowskii`, [reel](https://www.instagram.com/reel/DYREDP-OMPQ/) | Watched: four free YouTube videos. Caleb Ralston, "How to Build a Personal Brand (Full Course)", 6:22:28; orenmeetsworld, "The Creative's Guide to Personal Branding (Full Playbook)", 35:36; Tristan Workman with Briar Cochran, "How to make $100K a month with content in 2026", 3:07:33; David Perell with Harry Dry, "Learn Copywriting in 76 Minutes", 1:11:37 | A, small | The Harry Dry copywriting talk fits the store; written up for it on 2026-10-03 in `docs/marketing/harry-dry-copywriting.md` (owner asked). The three personal-brand videos matter only if the owner builds a business on their own face and name (B). The "$100K a month" is a video title, not shown. |

## What the list says as a whole

- 11 of the 16 are about AI tools, all of them Claude add-ons; 3 are about growing on social media;
  2 are the same Hormozi offer. 10 ask the viewer to comment a word to get a link. None is about
  what to sell, where to source it, or eBay, so none acts on the store's bottleneck (eBay search
  impressions). The three store fits (carousels, borrowed hooks, the copywriting talk) all serve
  goal 7 or the copy.
- Do not copy the "comment a word for the link" trick: no caption of the store's may promise a
  message or a link by message (`docs/marketing/meta.md`, Marketing skills).
- 12 of the 16 were saved in 20 minutes on 2026-10-03 (16:32 to 16:51 UTC); the other 4 run from
  March to October. The owner's daily saving happens on their personal Instagram account (owner,
  2026-10-03), whose saves are not in this file; the owner may export them later (choose only
  "Saved").

## Next

- Two tests wait for the running Meta tests to read (`meta-card-vs-full-reel-2026-10` reads after
  2026-10-25), one at a time, order the owner's: a carousel against a single photo (needs a change
  to `meta_post.py`), and openings borrowed from home-organising Reels over 1 million views.
- If the owner exports the personal account's saves, sort them the same way into this file.
