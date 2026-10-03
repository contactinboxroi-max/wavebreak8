# Ideas from the owner's Instagram saves

Read 2026-10-03 from the Instagram export of `wavebreak8` (`your_instagram_activity/saved/saved_posts.json`,
16 saves, captions included; the export file itself is not kept). The owner asked for anything with
money potential, for this store and for any real business opportunity outside eBay (owner,
2026-10-03). This file holds findings, not authorization: an idea worth doing gets its own yes, and
nothing here is built before 2026-11-15 unless the owner asks for it.

Every caption was read in full by Claude, not sent to `route.py`: 16 items, and each verdict is a
judgment with no checkable right answer. Seven reels say nothing in their caption ("comment a word
for the link") and stay unread until watched (`vidiq_watch_shortform_content`, 10 credits each).

**Piles:** A helps this store now. B a real opportunity outside eBay. C does not hold up. Have: the
store already has it. ? not readable from the caption.

## The verdicts

| # | Saved | Creator, link | What it says | Pile | Verdict |
|---|---|---|---|---|---|
| 1 | 2026-10-03 | `nick_saraev`, [reel](https://www.instagram.com/reel/DdZPRfiStXv/) | Three Claude Code add-ons for SEO: a Google Search Console connector, OpenSEO (free keyword research and site audits), and a skill for getting cited by AI assistants | B | All three work on a website you own. The store has none: it sells on eBay, and Instagram product tags were declined for the same reason (`docs/marketing/meta.md`). Reopen only if the owner opens a web store of their own. |
| 2 | 2026-10-03 | `jayantcreates.ai`, [post](https://www.instagram.com/p/Ddygd0nIMoz/) | Claude builds Instagram carousels as code (1080x1350), copying the structure of posts the niche saves, and posts them | A, later | The best fit in the list: the store already draws its explainer cards in code. `meta_post.py` posts single photos and Reels only, so a carousel needs a change to it (owner's yes). Two claims do not hold as written: the view numbers are the creator's own and cannot be checked, and as far as known Instagram shows save counts only to the account that posted, so "finds what your niche is saving" cannot come from Instagram's official API. Fit: one carousel against one single photo, after the two running Meta tests read (2026-10-19, 2026-10-25). |
| 3 | 2026-10-03 and 2026-03-14 | `hormozi`, [reel](https://www.instagram.com/reel/DaJxCAgOFrj/), [reel](https://www.instagram.com/reel/DUPYKArCPpN/) | A free "scaling roadmap" for commenting MAP (saved twice) | Have | A lead form for Acquisition.com. The useful part, his frameworks, is already mapped onto this store in `docs/marketing/hormozi-frameworks.md` (2026-09-18). |
| 4 | 2026-10-03 | `benkimball.ai`, [reel](https://www.instagram.com/reel/Da1vl5dtj1q/) | Claude recognising what is in an image | Have | In daily use: listing photos, video contact sheets (`docs/video.md`). |
| 5 | 2026-10-03 | `benkimball.ai`, [reel](https://www.instagram.com/reel/DduqYBaPFFr/) | A Claude skill that finds the right skill for a task | Have | These sessions already search and suggest skills. |
| 6 | 2026-10-03 | `nikihasmotion`, [reel](https://www.instagram.com/reel/Dad5GH3vi8y/) | "Motion editors are cooked": Claude making motion video | ? | The caption names no tool; the creator's link is a referral to motion.so. Possibly useful for Reels, which the store already renders in code (`compose_video.py reel`). |
| 7 | 2026-10-03 | `personalbrandlaunch`, [reel](https://www.instagram.com/reel/DaYca3Aj4U7/) | "Comment Ava for the full episode" | ? | Nothing in the caption. |
| 8 | 2026-10-03 | `itstundeanthony`, [reel](https://www.instagram.com/reel/DdJsVxhCCLM/) | "Comment skill", credits @aifornontechies | ? | One AI tool, unnamed. |
| 9 | 2026-10-03 | `itstundeanthony`, [reel](https://www.instagram.com/reel/Dd6izTYiln1/) | "Comment agent for the setup guide" | ? | One AI tool, unnamed. |
| 10 | 2026-10-03 | `itstundeanthony`, [reel](https://www.instagram.com/reel/DdWmIHTC322/) | "Comment brag", credits @dubibubiii | ? | One AI tool, unnamed. |
| 11 | 2026-10-03 | `itstundeanthony`, [reel](https://www.instagram.com/reel/DclpFAJiyuv/) | "Comment skill", credits @duncanrogoff | ? | One AI tool, unnamed. |
| 12 | 2026-10-03 | `aspirenest0b9`, [post](https://www.instagram.com/p/DXeiMdRiYEw/) | Five Claude Code skills to replace a Meta ads agency: competitor ad spying, gap analysis, 20 ad variations, account audit, ad scoring | C | The store runs no Meta ads (no paid boosting, `docs/marketing/meta.md`), and the spying step cannot work as described for US sellers: Meta's Ad Library API returns commercial ads only when they ran in the EU or UK. The free part worth keeping: the Ad Library website shows any advertiser's active ads by hand, a way to see which hooks other sellers of the same product use. |
| 13 | 2026-10-01 | `thesenuka`, [post](https://www.instagram.com/p/DdJd5j8iNw6/) | An ad for an Instagram coaching program | C | Sells coaching to businesses that win clients through lead generation; the store does not. |
| 14 | 2026-05-26 | `evolving.ai`, [post](https://www.instagram.com/p/DX9TVLojYTa/) | Boris Cherny's eight tips for Claude Code | Have | This repo already runs on them: `CLAUDE.md`, planning first, checks, routines. |
| 15 | 2026-05-13 | `seanwerbowskii`, [reel](https://www.instagram.com/reel/DYREDP-OMPQ/) | "Four videos that make you good at content" | ? | The four videos are named only in the reel. |

## What the list says as a whole

- 13 of the 16 are about AI tools, mostly Claude, and 10 hide the actual tool behind "comment a
  word". None is about what to sell, where to source it, or eBay, so none acts on the store's
  bottleneck (eBay search impressions). The one store fit, carousels, serves goal 7.
- Do not copy the "comment a word for the link" trick: no caption of the store's may promise a
  message or a link by message (`docs/marketing/meta.md`, Marketing skills).
- 12 of the 16 were saved in 20 minutes on 2026-10-03 (16:32 to 16:51 UTC); the other 4 run from
  March to October. If the owner's daily saving happens on another Instagram account, those saves
  are not in this file.

## Next

- Watch the 7 "?" reels: 70 of the 140 vidIQ credits (plan refills on 2026-11-03). Waits on the
  owner's yes.
- Propose the carousel test after 2026-10-25, when `meta-card-vs-full-reel-2026-10` has read.
