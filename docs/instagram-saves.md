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

A second export of the same account was read 2026-10-10 (`saved_posts.html` and
`saved_collections.html`, covering 2026-10-02 to 2026-10-09; not kept either): 19 saves not in the
first, sorted in the second table below the same way, also by Claude and not `route.py`. The
owner gathered 16 of them in a private collection named "After 3/10", made 2026-10-03; 2 of the 19
appear only in that collection. The 6 reels whose caption said little were watched the same day
(balance 68 to 62, 1 a reel); 4 saves are photo carousels, which vidIQ cannot read (refunded), so
only their caption is known.

A third export was read 2026-10-25 (`saved_posts.html` and `saved_collections.html`, generated
2026-10-25 05:53 UTC; not kept): 17 saves made 2026-10-10 to 2026-10-25 and not in the first two, in
the third table below. The owner gathered 15 of them in a private collection named "After 10/10";
the 2 left out are rows 36 and 40. vidIQ charged 10 credits a reel this time, not 1, so only the 5
reels most likely to matter were watched (balance 62 to 12); the rest are judged from the caption
and say so.

A fourth export was read 2026-10-30 (`saved_posts.html` and `saved_collections.html`, generated
2026-10-30 14:32 UTC; not kept): 9 saves made 2026-10-27 to 2026-10-30 and not in the first three, in
the fourth table below, all 9 in a private collection named "After 27/10". vidIQ held 12 credits at
10 a reel (renews 2026-11-03), so only one reel was watched (balance 12 to 2); the rest are judged
from the caption and say so.

**Piles:** A helps this store. B a real opportunity outside eBay. C does not hold up, or is not worth
it here. Have: the store already has it.

## The verdicts

| # | Saved | Creator, link | What it says | Pile | Verdict |
|---|---|---|---|---|---|
| 1 | 2026-10-03 | `nick_saraev`, [reel](https://www.instagram.com/reel/DdZPRfiStXv/) | Three Claude Code add-ons for SEO: a Google Search Console connector, OpenSEO (free keyword research and site audits), and a skill for getting cited by AI assistants | B | All three work on a website you own. The store has none: it sells on eBay, and Instagram product tags were declined for the same reason (`docs/marketing/meta.md`). Reopen only if the owner opens a web store of their own. |
| 2 | 2026-10-03 | `jayantcreates.ai`, [post](https://www.instagram.com/p/Ddygd0nIMoz/) | Claude builds Instagram carousels as code (1080x1350), copying the structure of posts the niche saves, and posts them | A, done | Adopted 2026-10-04: carousels replaced the one-photo posts (`docs/marketing/carousel.md`, `compose_carousel.py`), so the test proposed here was overtaken. As first written: the best fit in the list: the store already draws its explainer cards in code. `meta_post.py` posts single photos and Reels only, so a carousel needs a change to it (owner's yes). Two claims do not hold as written: the view numbers are the creator's own and cannot be checked, and as far as known Instagram shows save counts only to the account that posted, so "finds what your niche is saving" cannot come from Instagram's official API. Fit: one carousel against one single photo, after the two running Meta tests read (2026-10-19, 2026-10-25). |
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

## The second export (read 2026-10-10)

| # | Saved | Creator, link | What it says | Pile | Verdict |
|---|---|---|---|---|---|
| 16 | 2026-10-03 | `jens.heitmann`, [reel](https://www.instagram.com/reel/Db1USzsMNnZ/) | Turn a YouTube tutorial into a Claude Code agent: `bradautomates/claude-video` reads the frames and transcript, Google's Gemini watches the same link, the two reads are reconciled, and skill-creator writes the skill | Have | The watching half is what vidIQ already does for these saves. Gemini needs a Google key the store does not hold; the same author's video analyser was passed over in `docs/vendor.md` for that reason. Turning a tutorial into a new skill is new tooling, held until 2026-11-15. |
| 17 | 2026-10-03 | `therealbrianmark`, [post](https://www.instagram.com/p/Dd_4l5rmr_-/) | Not read (a carousel). Caption: comment GAME, and grow your fitness business | C | A lead magnet for fitness business coaching. Nothing in the caption touches the store. |
| 18 | 2026-10-04 | `marketing.shekhar`, [post](https://www.instagram.com/p/DeCCVM8mcdW/) | Open each of your last 5 Reels' retention graph (View insights, the share still watching at each second), find the drop that repeats, fix only that, and test the fix as a trial Reel shown to non-followers first | A, small | Free, and no screenshots needed: read 2026-10-10 through Meta's API, which gives Instagram's average watch time per Reel and Facebook's per-second graph. Instagram, the store's 6 Reels (average watch, length, views): mop holder 2026-09-30, 11.6 s (11,619 ms) of 22.8 s, 46 views; closet hanger 2026-10-02, 7.9 s (7,858 ms) of 20 s, 38; travel bag 2026-10-07, 4.1 s (4,085 ms) of 20 s, 81; mop holder 2026-10-08, 4.1 s (4,076 ms) of 22.8 s, 47; cap carrier 2026-10-08, 2.1 s (2,141 ms) of 14.8 s, 29; closet hanger 2026-10-10, 2.9 s (2,925 ms) of 20 s, 8 (posted that day). On the four newest, viewers leave in the first 2 to 4 seconds, so the opening is the weak part: row 7's borrowed-openings test works on exactly that. The two oldest reached only 26 and 20 accounts, possibly including the store's own people (rule 8), so their longer watch may not be buyers'. A sign, not proof, at 8 to 81 views a Reel. Facebook's graph exists but each Reel had 0 to 4 plays there, too few to read. Whether a trial Reel can be posted through the API is not checked. Fit: change no Reel until the card-vs-Reel test reads (2026-10-13, moved from 2026-10-25 on 2026-10-10, owner "Yes all"), then test the opening, reading average watch time beside clicks. |
| 19 | 2026-10-04 | `contenize`, [reel](https://www.instagram.com/reel/Dcf-XBpEf77/) | A call to action is fine when it serves the viewer's next step, bad when it interrupts | Have | The store's captions and the carousel end card already end on the viewer's next step ("Tap the link in our bio"), with no pitch mid-post. |
| 20 | 2026-10-04 | `thesenuka`, [post](https://www.instagram.com/p/Dd7lurVgeVW/), [post](https://www.instagram.com/p/DeCsSdOiH7N/), [post](https://www.instagram.com/p/DeFN881gcm_/) | Three ads for a done-for-you Instagram service and a coaching program | C | Same as row 13: lead generation for businesses that sell to clients; the store does not. |
| 21 | 2026-10-04 | `markbuildsbrands`, [reel](https://www.instagram.com/reel/Dd7NiuDBr2A/) | Watched: AI ads in four steps. Aim the ad at buyers' shame, guilt or apathy (David Hawkins' "Map of Consciousness"); research the buyer with Claude; copy a winning ad from another industry and have Claude rewrite it; make the image with Nano Banana Pro or the video with Kling, Veo or Seedance through Higgsfield, then run it in Ads Manager | C | Paid ads, and the store runs none (goal 7, no paid boosting). The examples on screen ("12 years of acne ... went in 9 days") are the kind of claim no listing record backs. AI-made product images can show what does not ship. Higgsfield is already due for its revisit on 2026-10-13. |
| 22 | 2026-10-04 | `ollysung`, [reel](https://www.instagram.com/reel/Dd7JCsZNnAf/) | Watched: a dashboard that splits every Reel of one brand's creator campaign into hook, setup, method, benefit and call to action, plots each by views and shows which format wins; on screen "AI cost est $2.01"; credited to "Jev, the newest AI model" | Have | Finding Reels that beat their creator's usual views is what vidIQ's outlier search does, and row 7's borrowed-hooks test already covers using them. The store holds a Jev key too (TypeSafe AI's model, `docs/jev.md`), where it runs as a logged second opinion after failing one of its three bars; whether the reel's Jev is the same model is not shown, and the dashboard is the creator's own (comment CONTENT for it). |
| 23 | 2026-10-04 | `sharransrivatsaa`, [reel](https://www.instagram.com/reel/Ddpqq7dJhQw/) | Watched: ten life lessons at 46 ("to do great things, you must do fewer things", "make reversible decisions fast") | C | General advice, no money idea. "Two billion dollar businesses" is his own claim, not shown. |
| 24 | 2026-10-04 | `peter.visuals`, [post](https://www.instagram.com/p/DeE4NydD18h/) | Not read (a carousel). Caption: "Your content should open 3 doors." | Unknown | The three doors are on the slides, which vidIQ cannot read. |
| 25 | 2026-10-05 | `hormozi`, [post](https://www.instagram.com/p/DeFqRSLDDo8/) | Not read (a carousel, no caption) | Unknown | Nothing to judge from the export. |
| 26 | 2026-10-05 | `aipagedaily`, [post](https://www.instagram.com/p/DeF4ffvGdAk/) | Anthropic's free 37-minute talk by Isabella He on building a first managed AI agent ([YouTube](https://www.youtube.com/watch?v=19HDQ9HppOA)) | C, for now | The video was not watched or checked. The store's unattended work already runs as Claude Code routines (`docs/autonomy.md`); moving it to another way of running agents is new building, held until 2026-11-15. |
| 27 | 2026-10-05 | `hormozi`, [post](https://www.instagram.com/p/DdQCadgFA_O/) | Three ways to charge more: speed (deliver faster), risk (take it on or remove it), ease (remove effort) | Have | The value equation already mapped onto the store (`docs/marketing/hormozi-frameworks.md` section 2): speed is its time delay, risk its perceived likelihood, ease its effort. The store cut delivery time on 2026-09-16 and ships free. |
| 28 | 2026-10-06 | `jayantcreates.ai`, [reel](https://www.instagram.com/reel/DeJi6Z3FBeT/) | "Claude Content Skills": 52 free skills (MIT, on GitHub) that write Reels from hook formulas, build carousels, make a Reel with a voiceover, answer comments, plan the month and research what goes viral in the niche | Have | The repository is not named (comment INSTAGRAM for it). The store has each part: the `social` and `hooksmith` skills, the carousel system, the daily carousel routine and vidIQ research. Two parts are ruled out here: a voiceover Reel (only real footage) and answering comments by machine (Guy answers real people, rule 8 in `docs/marketing/meta.md`). |
| 29 | 2026-10-06 | `sharransrivatsaa`, [post](https://www.instagram.com/p/Dd2bdvhGfje/) | Not read (a carousel). Caption: "15 Lessons I'd tell my 20-yr old self" | C | Most likely more of row 23. |
| 30 | 2026-10-07 | `lostandlucky` (Jake Van Clief), [reel](https://www.instagram.com/reel/DeJ2RkAmsWE/) | Watched: one paid community went from $5,000 to $62,270 a month in 7 months (his own dashboard on screen). Three things: sell what someone last paid you for, as teaching; post short videos that answer the questions people ask (his figures: 50,700 members, 37,000 of them in 90 days with no ads); hold a take that goes against the usual one, with the how right behind it | B | A business built on the owner's own skill and name, like the personal-brand videos of row 15. The revenue and member numbers are his and cannot be checked. Under goal 3 a new channel or business idea is held until 2026-11-15 unless the owner says go ahead anyway. |
| 31 | collection only | `charles.zhengg`, [reel](https://www.instagram.com/reel/DeON0MOB5oi/) | Watched: `goodnight000/api-anything` copies a website's hidden network calls so an agent can use the site without a browser or a paid API; claims half the time and half the cost; he uses it for LinkedIn outreach and Reddit marketing | C | Row 9 again, with more risk: copying a site's private calls breaks most sites' terms, and eBay already refuses automated reads of its pages. The store reads eBay through eBay's own APIs. Unreviewed code beside the keys. |
| 32 | collection only | `markbuildsbrands`, [reel](https://www.instagram.com/reel/DaybwWNRvN5/) | Watched: AI image ads. "Direct" ads show the product, "indirect" ones look like a story; write research, buyer, offer and beliefs documents first; copy ads with a Gemini Gem; make images with Nano Banana Pro in Higgsfield; ask Claude for new ad ideas | C | Same as row 21: paid ads, which the store does not run, and AI images of the product. |

## The third export (read 2026-10-25)

| # | Saved | Creator, link | What it says | Pile | Verdict |
|---|---|---|---|---|---|
| 33 | 2026-10-10 | `markbuildsbrands`, [reel](https://www.instagram.com/reel/DcwPrU-RNCJ/) | Not watched. Caption: AI image ads, DM "spoon" for the prompts | C | Same creator and topic as rows 21 and 32: paid ads with AI pictures of the product, which the store does not run. |
| 34 | 2026-10-12 | `lostandlucky`, [reel](https://www.instagram.com/reel/DeWuGEKDTJi/) | A fresh chat for each task, big documents boiled down to one page, and each job sent to the cheapest model that can do it | Have | `route.py` sends checkable sorting work to cheaper models, and `CLAUDE.md` routes to one home per fact instead of whole documents. |
| 35 | 2026-10-14 | `kem_glitch`, [reel](https://www.instagram.com/reel/DeHK65INHqh/) | Watched: to make an AI workflow reliable, mark each step as done by a person, the model or plain code, save each step's output to its own file, write a check for each step and run it about 5 times. His test: two vague sentences made three models answer differently | Have | The store already works this way: `route.py` takes a `check=` and logs every answer, and the posting and listing tools gate every step in code (`meta_post.py`, `tickets.py`). The point worth keeping: when a routine's results drift, look for the vague sentence in its prompt first. |
| 36 | 2026-10-15 | `markbuildsbrands`, [reel](https://www.instagram.com/reel/DeiSjYyI5Tf/) | Not watched. Caption: "just keep going" when nothing is working yet | C | Encouragement, no idea to act on. Not in the "After 10/10" collection. |
| 37 | 2026-10-17 | `sam.gaudet`, [post](https://www.instagram.com/p/DeXU5pvD0-s/) | Not read (a post). Caption: comment "Finder" to make better videos with AI | Unknown | Nothing to judge from the export. |
| 38 | 2026-10-18 | `uncover.ai`, [post](https://www.instagram.com/p/Dent3k7GI56/) | A software founder found ChatGPT sending him users after he wrote comparison articles answering buyers' questions (source: a Reddit post) | C | Works for a website you own, like row 1. The store sells on eBay and Etsy and has no site; reopen only if the owner opens one. |
| 39 | 2026-10-19 | `design.deb`, [post](https://www.instagram.com/p/DeYTSCWk0el/) | Carousels that do well: a hook slide that stops the thumb in 2 seconds, one idea per slide, a payoff slide worth saving, one look throughout | Have | `docs/marketing/carousel.md` already follows this. The store's carousels are not losing on design: from 2026-10-19 to 2026-10-25 each reached 0 to 4 accounts, because Instagram showed them almost only to followers, while Reels reached 109 to 124. More carousel polish will not fix reach. |
| 40 | 2026-10-19 | `lostandlucky`, [reel](https://www.instagram.com/reel/DepfpMrjOda/) | Engelbart's 1962 report: the best software helps people think, not only automates | C | An idea, no action for the store. Not in the "After 10/10" collection. |
| 41 | 2026-10-22 | `speedy_devv`, [reel](https://www.instagram.com/reel/DeyusrQMOmi/) | Watched: a folder of written rules (hook in the first second, voice timing, every picture on its word) lets Claude make animated explainer videos with no filming; claims 35 million views in 20 days; sells getkeyframes.com | C, one point kept | Animated explainers are what the "only real footage" rule rules out for products, and the store already keeps its Reel rules in code (`compose_video.py` REEL_JOBS). The view counts are his and cannot be checked. Kept: Instagram shows more people the Reels they watch to the end. The store's 3 newest Reels were watched 3.2, 3.6 and 4.6 seconds on average out of 20 to 23 (read 2026-10-25), so most viewers leave in the first 4 seconds. |
| 42 | 2026-10-23 | `kem_glitch`, [reel](https://www.instagram.com/reel/DehIT3lNgHC/) | Not watched. Caption: "Agentic engineering" | Unknown | The caption says nothing; the creator's other reels here are about building with Claude, not selling. |
| 43 | 2026-10-24 | `kem_glitch`, [reel](https://www.instagram.com/reel/De4PXaltWfP/) | Not watched. Caption: which effort, which model, what is a task, how to check, how to route | Have | The questions `route.py` answers for the store. |
| 44 | 2026-10-25 | `thesenuka`, [post](https://www.instagram.com/p/DeXPi1mATeC/) | An ad for an Instagram coaching program | C | Same as rows 13 and 20. |
| 45 | 2026-10-25 | `kem_glitch`, [reel](https://www.instagram.com/reel/DeZUVT1t5vQ/) | Not watched. Caption: 5 AI agents writing to the same file at once | C | Running several agents in parallel is new tooling with no store problem behind it. |
| 46 | 2026-10-25 | `itstundeanthony`, [reel](https://www.instagram.com/reel/De1zlGniBQp/) | Watched ("fact or hype"): VoiceStudio, a free open-source voice generator and voice cloner that runs on your own computer, installed through Claude Code; he cloned his voice from a 15-second clip and called it "fact" | C, for now | The store's Reels have no voice, only captions, music and sound effects. The install he showed was for an Apple Silicon Mac, not this cloud machine. A spoken Reel would be a new test, and cloning the owner's own voice is the owner's choice; held with row 48. |
| 47 | 2026-10-25 | `jens.heitmann`, [reel](https://www.instagram.com/reel/DeqOspGMGVA/) | `morluto/rea`, said to have over 300,000 GitHub stars: point it at another company's app, have it trace how a feature works, then build that feature into your own project | C | Unreviewed code beside the store's keys (`docs/vendor.md`), the star count is not checked, and copying another app's workings breaks most apps' terms. Nothing in the store needs it. |
| 48 | 2026-10-25 | `nathan.perdriau`, [reel](https://www.instagram.com/reel/Dekxh3PAGCI/) | Watched: a 15-second ad for magnetic tool mats, then his breakdown. It works because the first line calls out one kind of buyer (people who work on their cars), shows the product doing its job, cuts every 2 to 3 seconds and ends on "selling out fast", which he calls fake scarcity | A | The closest save yet to the store's own Reels. Already true of ours: real product in use from the first frame, beats of 2.6 to 3.2 seconds. Not yet: a spoken opening (the ad is a voice talking over the footage; ours are silent apart from music and sound effects) and a named buyer in a Reel's first line (rule 7g tests that on carousels, read 2026-10-29). Never copied: the fake scarcity. Saying stock is running out when it is not misleads buyers (FTC Act section 5) and breaks the honesty rule. Fit: once the named-buyer test reads, try its winning opening on the next Reel cuts, read by average watch time; a spoken-opening test needs the owner's yes. |
| 49 | 2026-10-25 | `kem_glitch`, [reel](https://www.instagram.com/reel/DclKZARteCP/) | Watched: Simplified Technical English (a plain-writing standard) as a Claude rule. A line in CLAUDE.md or a skill fades as a chat grows; his fix is two Claude Code hooks, one that adds the rules to every message and one that scores every reply and tells the next one what slipped. His own test: 68% less to read | Have, mostly | The store's mod (`plugins/wb8`) already runs a rule guard on writes, and `docs/writing.md` is the owner's standard. His numbers are his own test. A hook that scores Claude's replies to the owner against `docs/writing.md` would be new tooling, held to 2026-11-15 unless the owner asks. |

## The fourth export (read 2026-10-30)

| # | Saved | Creator, link | What it says | Pile | Verdict |
|---|---|---|---|---|---|
| 50 | 2026-10-27 | `liamjohnston.ai`, [post](https://www.instagram.com/p/De8I3VcjtKq/) | Not read (a post). Caption: comment "Hook" for his Claude skill and a guide to it | Have | The store already writes openings with `Skill(hooksmith)`. The skill itself is not named. |
| 51 | 2026-10-27 | `angus.sewell`, [reel](https://www.instagram.com/reel/De-HXzJtpku/) | Not watched. Caption: "My actual system", comment "test" for the prompts | Unknown | The caption does not say what the system does. |
| 52 | 2026-10-27 | `kem_glitch`, [reel](https://www.instagram.com/reel/DezGALzNCuf/) | Not watched. Caption: settings that cut the cost of an AI model's built-in web search | C | No store problem behind it: the store's model cost is set in `route.py`, and its searches read eBay and AliExpress through their own APIs. |
| 53 | 2026-10-28 | `hormozi`, [post](https://www.instagram.com/p/DfBatfzl4sF/) | Comment "100LEADS" for a free scaling roadmap | Have | The same Acquisition.com lead form as row 3. |
| 54 | 2026-10-30 | `hormozi`, [reel](https://www.instagram.com/reel/DfFZ_AYIMTO/) | Comment "MAP" for the roadmap; caption: no one is coming to save you, own where you are | Have | Row 3 again, with general advice in the caption. |
| 55 | 2026-10-30 | `olli.rasmussen`, [post](https://www.instagram.com/p/DfFWZz-gOjz/) | Not read (a carousel). Caption: 10 free GitHub repositories that replace paid apps, naming free versions of CapCut, Notion, Loom and Semrush; comment "GITHUB" for the links | C | The store pays for none of the four named, and any repository would need a review before it runs beside the store's keys (`docs/vendor.md`). The other six are on the slides, not read. |
| 56 | 2026-10-30 | `kem_glitch`, [reel](https://www.instagram.com/reel/DdyqnietB8C/) | Not watched. Caption: let the chat compact itself instead of writing handover notes between sessions | Have | Claude Code already compacts a long session on its own, and the store keeps what must outlive a session in files (`CLAUDE.md`, the calendar, the ledgers), not in a chat. |
| 57 | 2026-10-30 | `itstundeanthony`, [reel](https://www.instagram.com/reel/DfIM7fyIZXI/) | Watched ("fact or hype"): Handy, a free open-source speech-to-text app, a free version of the paid Wispr Flow (vidIQ heard "Whisperflow"); shown with 34.5K GitHub stars; he had Claude install it on a Mac, it typed what he said at once, and it spelled his mother's name right where Wispr Flow did not; he called it "fact" | Owner's choice | Not for the store: it runs on a person's own computer, not this cloud machine. It may suit the owner, who could speak messages to Claude instead of typing them. The test was one name, his own; the star count is not checked. Installing it is the owner's call on the owner's computer. |
| 58 | 2026-10-30 | `kem_glitch`, [reel](https://www.instagram.com/reel/DeRkynPNA6l/) | Not watched. Caption: what no one says about Haiku 5.5 | Have | Which model does which job is `route.py`'s question. |

## The fifth export (read 2026-11-06)

`saved_posts.html` and `saved_collections.html`, generated 2026-11-06 01:07 UTC, not kept. 21 saves not in the first
four, 17 of them only in the collections "After 27/10", "After 10/10" and "After 3/10". vidIQ held 0 credits (renews
2026-12-03) and the owner said not to use it, so every reel was heard locally: `python -I reels_watch.py <unpacked
export>` (yt-dlp with no cookies, faster-whisper, audio deleted; the owner's yes of 2026-11-06, with the terms risk of row
11 stated, covers this export only). 53 of 62 were heard (corrected 2026-11-06, was "55 of 64"; see "Every transcript read" below); of the 9 that failed, 7 hide from logged-out viewers. Text stays in
`footage/saved_reels/`, out of git. Judged by Claude, not `route.py`: each is a judgment with no checkable right answer. The
ranked result is `docs/reels-findings-2026-11-06.md`.

| # | Creator, link | What it says | Pile | Verdict |
|---|---|---|---|---|
| 60 | `nicktheriot_`, [post](https://www.instagram.com/p/DfSsNg7GSeo/) | Same ad as row 62 | Have | See row 62. |
| 61 | `realskytan`, [post](https://www.instagram.com/p/DfIyn6xCsUH/) | One line heard, on grip strength; the caption points to a video tool | C | Nothing to act on. |
| 62 | `nicktheriot_`, [reel](https://www.instagram.com/reel/DfNAU-zFM8B/) | An ad said to have spent $54,658 in 30 days: an embarrassing moment, three failed fixes, why they fail, the product, a vivid ending | A | A next angle. Its FDA and 99% claims are never copied. |
| 63 | `imangadzhi`, [post](https://www.instagram.com/p/DfFP5cKA1-d/) | Ad for a free 5 day challenge on building an AI business | C | Goal 3's hold on new channels. |
| 64 | `kallawaymarketing`, [reel](https://www.instagram.com/reel/De_5mQ0R8PE/) | A hook: context at once, a reason to lean in, then a turn the other way | A | Findings item 3. |
| 65 | `devmatshop`, [reel](https://www.instagram.com/reel/DfW-bEBxlGk/) | Not heard. Caption: an AI store builder | C | An own store waits on a business registration (`docs/shop.md`). |
| 66 | `jospoulakis`, [reel](https://www.instagram.com/reel/DfSsvgERAs_/) | A store page said to convert at 7%: sale code, reviews, bundle, upsell, cart timer; sells a page builder | A, small | Bundles fit item 5; a countdown is used only on a real date. |
| 67 | `lumawalk.us`, [reel](https://www.instagram.com/reel/Dezzyo3tUHZ/) | A real seller: 14 seconds of real footage, problem then solution, comment for the link; 13.5K likes, 9,161 shares | A | Closest save to our Reels. Items 3 and 6. |
| 68 | `creativewithchris`, [reel](https://www.instagram.com/reel/DfQb8EWzK8E/) | Three jobs: a niche pain story, creators who look like the buyer, then an offer or bundle | A | Items 3 and 5. |
| 69 | `ai.nxtlvl`, [reel](https://www.instagram.com/reel/DfU2nIgt8XK/) | 9 free GitHub versions of paid apps | C | Same as row 55. |
| 70 | `iamchrischung`, [reel](https://www.instagram.com/reel/DfXQp-_sNoz/) | A hook: pain first, then proof, then curiosity | A | Item 3. |
| 71 | `johnroas`, [reel](https://www.instagram.com/reel/DfYIHB5gEW8/) | An unofficial concept ad: a tired mother's story, the product last, buy two get one | A, small | Story shape only; no results shown. |
| 72 | `marketingby_ola`, [reel](https://www.instagram.com/reel/De0pMKdy7cZ/) | Give the page one job and nothing else to do | A, small | Item 4. |
| 73 | `brookesheltonofficial`, [reel](https://www.instagram.com/reel/DdJ7QxRyHGs/) | Many specific ads, ugly can win, count every funnel step; sells a course; her Meta history is not checked | A, small | Item 3; the counter is live. |
| 74 | `dusan_here`, [reel](https://www.instagram.com/reel/DfPKbUqOjz3/) | Black Friday ads: bad news, handwritten, checkout look, last chance | A | Item 5. |
| 75 | `ericdoesecom`, [reel](https://www.instagram.com/reel/DcbThtxRJCa/) | Six brands' Meta ad libraries to copy from | A, small | Only by hand: the library hides results from this machine (`docs/shop.md`). |
| 76 | `okaashish`, [post](https://www.instagram.com/p/DfXii-mD8kS/) | Not read. Caption: Claude video plugins | Unknown | Any repository gets a review first. |
| 77 | `markbuildsbrands`, [reel](https://www.instagram.com/reel/DfVBBrVxhQQ/) | Not heard, frames and caption only: how to pick a funnel; the ad and the funnel must match | A | Item 4. Re-read by ear if it opens. |
| 78 | `angus.sewell`, [reel](https://www.instagram.com/reel/DfU4a07t00W/) | Predict sales with an army of AI "fake customers" | C | A simulated buyer is not evidence, as with MiroFish (`docs/vendor.md`). |
| 79 | `marketingmeii`, [reel](https://www.instagram.com/reel/DecLfuoMoLq/) | Make the category the villain, with a real argument behind it; strong for cold traffic | A | Our indirect line already does this. A next angle. |
| 80 | `dakota.hermes`, [reel](https://www.instagram.com/reel/DfXrim6xnyH/) | Eight desires by five stages of awareness make 40 angles; each gets its own ad set, 3 to 5 versions, and 2 to 3 times the target cost | A | Item 4. |

Hearing older saves changed these: row 51 (`angus.sewell`) reads retention by phrase and posts two trial Reels, A small, item 3.
Row 59's creator is `markbuildsbrands`. Rows 3 and 54 are not only a lead form: `DaJxCAgOFrj` is an offer checklist (scarcity,
urgency, bonus, a guarantee with an "or else"), `DUPYKArCPpN` a landing page checklist, `DfFZ_AYIMTO` the rule behind item 1.
Rows 21, 32 and 59 read "C, the store runs no paid ads", which stopped being true on 2026-11-01 and 2026-11-03.

## Second look at the set-aside saves (2026-11-06, owner "Ok")

The owner said the gap list skipped much of the saves, Mark's AI ads first. Every row set aside on a reason that
has since changed, judged against today's rules, with a number for good. Findings, not authorization.

**The Meta necklace ad, read 2026-11-06 15:40 UTC** (campaign 120252098000960383, on since 2026-11-05 15:06 UTC;
spend in shekels, the account's currency): Ad 1 "Direct still" 20.03 shekels, 830 impressions, 727 people, 64 link
clicks (0.31 shekels a click, about 10 cents at the budget's 3.1633 rate), 55 landing page views. Ad 2 "Indirect
Kling video" 0.24 shekels, 6 impressions, 0 clicks: Meta put the money on the still, so the AI video has had no
test. Gift page (`gift_counts.py`, src=meta): 25 visits on 2026-11-05 and 57 on 2026-11-06, 0 taps to eBay.
So clicks cost about a fifteenth of the $1.50 findings item 4 assumed, and the loss is on the page, not the ad.
At 10 cents a click the necklace's $12.91 pays for about 130 clicks a sale.

| Rows | What changed | What today's rules allow | What it would take | Good looks like |
|---|---|---|---|---|
| 21, 32, 33, 59 (Mark, AI ads), 80, 77 | Paid ads run since 2026-11-05 (owner pays). The test already splits Mark's direct and indirect angles. | AI may animate a product's own listing photo, labelled (goal 7, 2026-11-04); never an invented product, people using it, or a claim the record lacks. Row 59's animated character standing in for a product is outside today's rule: the owner's call. | After the 2026-11-11 read: each angle in its own ad set so Meta cannot starve one (row 80), 3 to 5 versions each; the landing step fixed first (below). Money and switching on stay the owner's. | A sale costs less than the gift's net (necklace $12.91). Before sales: taps from the page to eBay above 0. |
| 72, 77 (one job, ad matches page) | The ad read above: 82 visits, 0 taps. | A page change is shown to the owner first (goal 10); the ad is not changed before its 2026-11-11 read. | A page for the one gift, or the ad straight to the eBay listing, for the next test. | Taps to eBay per visit above 0. |
| 6, 10, 41 (animation, animated text) | "Only real footage" loosened 2026-11-04 to animating a product's real photo. | That animation, labelled. Animated text about the store reached 3 to 7 people (posts 152, 162, 163). | One-product Reels from the animated listing photo, for products with no footage (all three of item 2's). | Reach above 110, watched above 6 seconds. |
| 28, 46, 48 (voice) | A voice is no longer ruled out: AI voices have run since 2026-10-25 with the owner's yes. | AI voice with the AI label; the owner's own recorded voice needs no label. Cloning the owner's voice is still AI, so labelled. | 3 one-product Reels with a voice against the same products' silent cuts. Only 1 product Reel has had one (116, 17 people). | The same: above 110 people, above 6 seconds. |
| 7, 18, 51 (agreed, never run) | Nothing changed; they were simply not done. | Allowed. | Openings borrowed from Reels over 1 million views (7); find the second most viewers leave at and fix only that (18); trial Reels shown to non-followers first, if the API allows (51, not checked). | Watched above 6 seconds. |
| 1, 38 (search for a site you own) | The gift page, wavebreak8.pages.dev, is a site the owner owns since 2026-11-01, verified in Search Console. | New channel work is held to 2026-11-15 (goal 3). | After 2026-11-15: pages that answer gift buyers' questions, linking to the listings. Ranks slowly, so for after Christmas. | Search Console impressions and clicks (owner's browser only). |

Unchanged: rows 9, 31, 47 (unreviewed code beside the keys), 16, 26, 49 (new tooling held to 2026-11-15), 30 (a
business on the owner's own name), 78 (simulated buyers are not evidence).

## Every transcript read, and the hidden reels watched (2026-11-06, owner "Yes, request the connection", "Watch the rest of the reels")

Read on the owner's computer by Claude, not `route.py` (judgment, no checkable right answer). Hidden reels were watched
by eye in a signed-in browser, pictures and on-screen words only, no sound and no download. Findings, not authorization.

**The count was wrong.** `footage/saved_reels/` holds 55 files, but 2 are housekeeping (`failed.txt`, `meta.txt`): 53
transcripts plus 9 failures is 62 tried, not 55 of 64 (the 64 could not be traced). One ad is there twice (`DfNAU-zFM8B`,
`DfSsNg7GSeo`), so 52 different videos. 3 hold almost no speech: `Dezzyo3tUHZ`, `Dad5GH3vi8y`, `DfIyn6xCsUH`. 26 of the 53 are
about AI tools and change nothing here. Only 4 different videos sell a physical product, and none is on eBay.

**The 9 that failed.** Not all need a login: 7 read "empty media response", `Dd6izTYiln1` is limited by audience, and
`DfXii-mD8kS` has no video format. 6 of the 9 are Mark's, so his method was the part hardest to check.
| Row | Reel | State now |
|---|---|---|
| 77 | `DfVBBrVxhQQ`, Mark, 46 s | **Watched 2026-11-06.** Labels on screen pair a direct ad with a product page, and an indirect ad with a listicle, advertorial or quiz |
| 33 | `DcwPrU-RNCJ`, Mark, 127 s | **Watched to about 95 s.** Finds winning ads, writes research and buyer documents first ("foundation"), breaks a winner down, then generates. Same method as 21 and 32 |
| 36 | `DeiSjYyI5Tf`, Mark, 84 s | Caption only: keep going when nothing works. Not needed |
| 21, 32, 59 | Mark | Watched earlier with vidIQ; notes stand |
| 9 | `Dd6izTYiln1` | Watched earlier; note stands |
| 65, 76 | `DfW-bEBxlGk`, `DfXii-mD8kS` | Not opened: an AI store builder and Claude video plugins, no bearing on the Meta plan |

**What the notes missed, by findings item** (`docs/reels-findings-2026-11-06.md`):
- **Item 3, openings. The fix changes.** `Dekxh3PAGCI` does not say to name the buyer in words: it credits the setting in the
  first shot for picking out the buyer, and its spoken opening names the product's idea. `Dezzyo3tUHZ`, the closest save, was
  watched: real footage, no voice, the on-screen words "The problem" over a dog on a dark road, then "The solution" (13.6K likes
  and 9,252 sends read today). So the voice matters less than thought: of the 4 product videos 3 are spoken, and the one with
  by far the most likes is nearly silent. "Six saves agree on narrow" is really 4, and all 4 are about ads
  (`DfQb8EWzK8E`, `DfXrim6xnyH`, `DdJ7QxRyHGs`, `Dekxh3PAGCI`). The 2 about unpaid hooks (`De_5mQ0R8PE`, `DfXQp-_sNoz`) ask for context
  and pain at once, not a named buyer. So step 2's rule should read: make clear in 2 seconds what this is about and whose
  problem, by setting and words on screen, naming the buyer where it helps. `DfXQp-_sNoz`'s proof line must come from the
  product record; its "my team told me not to share this" is invented suspense, never copied.
- **Item 2, spread thin. Its proof from videos was thinner than stated.** In `DaYca3Aj4U7` doubling down is step 3, after a first
  viral video; we have none, so its own order is borrowed hooks first. `Ddpqq7dJhQw` is one line in ten life lessons. The missed one
  is `DfFZ_AYIMTO`: pick one channel, one offer, one buyer, and ignore the rest. That is about channels, and it is what the owner
  asked for on 2026-11-06 (`docs/meta-one-necklace-plan.md`). Item 2's real support is the store's own numbers.
- **Item 4, paid test.** `DfXrim6xnyH` says Meta spends on only a few ads in a shared ad set; our ad read shows it (20.03 shekels
  against 0.24), which for our size settles its disagreement with `DdJ7QxRyHGs`. Also missed: a new hook on the same pitch is a new ad
  but the same angle, and it expects most angles to fail. `DUPYKArCPpN`: one promise, a picture that proves it, a button that says
  what you get, and a longer page usually converts less. The gift page, 5 gifts and an FAQ, is the opposite (85 Meta visits, 0 taps).
- **Item 5, Black Friday.** `DfPKbUqOjz3`'s "bad news" format fits our real order-by dates and costs nothing; its handwritten one would
  need the owner's own hand. It speaks of ads, not unpaid posts, and shows no results. `DfNAU-zFM8B` gives reasons to own several
  (bag, bedroom, car), which could pair with the 5% off 2 (our idea, untested). A deal across different gifts needs a paid eBay Store, but
  one listing holding two gifts would not (also our idea; it needs a card and must clear the floor).
- **Item 6.** `Dcf-XBpEf77` is about long teaching videos on YouTube, and its second speaker corrects the first: only a bad call to
  action hurts. `Dekxh3PAGCI` praises a buy line at the end of a 15 second product video. The warning is weak for product Reels.
- **Row 78.** `DfU4a07t00W` itself calls fake customers a stand-in for real data and uses them to find confusion. Still not
  evidence, but usable as a checklist read before paying for a test. **Row 67:** the transcript heard one line; the problem and solution
  are in the picture and on-screen words, now seen.

**Do not copy:** `DfFZ_AYIMTO`'s help people free and collect testimonials (breaks the feedback rule); `DfSsvgERAs_`'s cart timer unless a
real date; `DeON0MOB5oi` and `DeqOspGMGVA`, reverse engineering.

## The sixth export (read 2026-11-08, owner "Study the videos from my saved reels")

`saved_posts.html` and `saved_collections.html`, generated 2026-11-08 06:01 UTC, not kept. 50 saves not in the first five
exports (47 reels, 3 posts), saved 2026-11-06 01:08 to 2026-11-07 06:52 UTC or gathered in two new private collections,
"After 06/11" (15) and "After 06/11 vol 2" (34). 43 reels were heard on this computer (`python -I reels_watch.py`, yt-dlp
without cookies, faster-whisper, audio deleted; the owner's 2026-11-08 ask covers this export); 4 hide from logged-out
readers and were watched by eye in the built-in browser, which is signed in to the owner's Instagram here; 3 have almost no
speech and were watched the same way; the 3 posts are caption only. Likes and comments are Instagram's on 2026-11-08.
Judged by Claude, not `route.py`. The patterns, the ad checks and the store's own numbers beside them:
`docs/reels-findings-2026-11-08.md`.

| # | Creator, link | What it says | Pile | Verdict |
|---|---|---|---|---|
| 81 | `wellcopymax`, [reel](https://www.instagram.com/reel/DfCczGfRX5M/) | Order confirmation emails rated 0 to 10: use the email to teach and push the next order (1,833 likes) | C | eBay sends the confirmation and a seller cannot replace it. The one piece that transfers, a note to the buyer the day tracking goes up, exists since 2026-10-27. |
| 82 | `markbuildsbrands`, [reel](https://www.instagram.com/reel/Dfa5CobIxyv/) | Hidden, watched by eye: "why ad no work", funnel against ads, CPC, CTR, calls to action; DM ZERO for a zero to $1,000 a day dropshipping doc (106 likes) | Have | The same diagnosis as `docs/mark-videos-findings-2026-11-07.md` (the page multiplies every ad). The doc is a lead magnet. |
| 83 | `markbuildsbrands`, [reel](https://www.instagram.com/reel/Dfa4qCCIG0P/) | Hidden, watched by eye: ads people cannot scroll past, Hawkins' map of consciousness, "use this for good" (42 likes) | C | Rows 21 and 32 again; the map has no support given. |
| 84 | `alexfedotofff`, [reel](https://www.instagram.com/reel/DfCj7X8BBeH/) | A breakdown of a 6 minute AI ad for a menopause ring: a couple's fight, an AI "specialist" answering questions, the product in the last minute, buy one get one at $49 on a $1 part (252 likes) | C, one point kept | A fake specialist is out (honesty, the FTC). The word order is usable in a caption: the problem, why past fixes failed, how it works, the product last. The brand was not found in the Ad Library. |
| 85 | `nicktheriot_`, [reel](https://www.instagram.com/reel/Dehcffikbsl/) | The ad itself, 42 s: a toothbrush, a mouthwash and a mint confess why they fail, then the spray speaks ("3 seconds, 6 hours"), "trusted by 50,000 cigar guys", 90 day guarantee, link below (382 likes, 494 comments) | A, the shape | Cool Breath (trycoolbreath.com) has run ads on this product since Jan 23, 2026 (Ad Library, read 2026-11-08), so the offer earns. The shape, old fix confesses and the product answers, fits the closet hanger or the mop holder in words. Never the invented counts. |
| 86 | `alok.ai_`, [reel](https://www.instagram.com/reel/DfWuPg8p5Ho/) | An open source local AI studio in place of Higgsfield: 600 models, "uncensored" (22,119 likes) | C | Higgsfield is not adopted here, a local model needs a GPU machine, and "uncensored" is not a feature for a store. |
| 87 | `daniel_iles`, [reel](https://www.instagram.com/reel/DdRoMCZDvJo/) | Reuse one post ID across every ad so likes and comments pool; he claims about 20% lower cost; the catch: the copy is frozen (4,242 likes) | A, small | `meta_ad.py build` makes a new creative per ad. When a version wins, its later copies can use the existing post. The 20% is his. It conflicts with a fast hook loop (a new opening is a new post), so it is for the scaling step only. |
| 88 | `davidaistar`, [post](https://www.instagram.com/p/Dep7FguiDWP/) | Caption only: Disney and Pixar style AI ads on Meta, 65 brands tracked, 1,500 such ads live on Oct 7, 2026, ranks "by impressions inside the brand's ad account"; sells Starpop.ai | C, checked | The Ad Library shows no impressions for US commercial ads, so the ranks come from elsewhere. RYZE (about 4,900 active results) and Resilia (about 4,000) do run at that volume. Our cartoon ad is already this shape's test; its hook and hold are in the findings. |
| 89 | `nathan.perdriau`, [reel](https://www.instagram.com/reel/DfMXXwZgiCz/) | AI scripts revert to the mean because models learned from thousands of weak product pages; name the few best copy books when asking (255 likes) | Have, mostly | `docs/marketing/harry-dry-copywriting.md` and `hormozi-frameworks.md` are that, and the captions still came out alike (audit 2026-10-25). Kept as a check: name the source when asking for copy. |
| 90 | `cookin.code`, [reel](https://www.instagram.com/reel/DfS0VWCCjNr/) | A "Virality Predictor" Claude plugin that scores a video on "brain data" and predicts its retention graph; claims 700,000 views on 10 posts (3,141 likes, 6,361 comments) | C | No evidence shown. A predicted retention graph is not a retention graph; Instagram gives ours for free (row 18). |
| 91 | `davidaistar`, [reel](https://www.instagram.com/reel/DdKe8zLxeIJ/) | 22 AI ad styles read out: trap, claymation, fake podcast, talking object, Rick and Morty, Lego (3 likes, 2,803 comments) | C | A menu of looks. "Fake podcast" and the fake doctor are the invented authority this store never uses. |
| 92 | `sam.tikomate`, [reel](https://www.instagram.com/reel/De5wbTGDg_F/) | 72 "UGC" videos for one app through "ChatGPT Astra" at about 10 cents each (583 likes) | C | AI people presenting a product they never held is the AI-as-real-buyer line goal 7 forbids. The tool was not checked. |
| 93 | `markbuildsbrands`, [reel](https://www.instagram.com/reel/DeZwtvLx2fv/) | Hidden, watched by eye: "Facebook is finding exactly the kind of people your copy attracts", over Ads Manager's text options (2,562 likes, 1,266 sends) | Have | "The ad is the targeting", `docs/mark-videos-findings-2026-11-07.md` item 4. Today's read agrees: the real-looking ad's money went 64% to men 55 to 64. |
| 94 | `sega.cut`, [reel](https://www.instagram.com/reel/De-fAeOPYGE/) | Keep AI characters consistent: a three panel reference on grey, a location sheet, and lens, light and film stock in the prompt (84,756 likes) | A, small | For the cartoon line only: a second cartoon version should carry the same dad and daughter. A craft note for `docs/video.md`. |
| 95 | `bmgdigitalai`, [reel](https://www.instagram.com/reel/Dd_ePRmohal/) | 18 brand names to study, read in 14 seconds: Resilia, Primal Queen, Marsman, Hers, Smoochie, Javy, Hims, RYZE and others, several misheard (1,853 likes) | C | Supplement and health subscription brands with repeat revenue. See row 115. |
| 96 | `tenfoldmarc`, [reel](https://www.instagram.com/reel/DfYxof3zbJA/) | Claude ran 24 hours to make a "cartoon ad studio" skill (research, an ElevenLabs voice, Kling, editing); "part two shows how it performed", not yet (39 likes) | C | The store made its cartoon ad in one session. No results shown. |
| 97 | `hameddd1998`, [reel](https://www.instagram.com/reel/DfF7DcuT90G/) | Email in 2026: store credit not a discount, animated, objection focused, one call to action, photo reviews, realistic promises (391 likes) | C | No email channel here. "One call to action" and "realistic promises" are already rules. |
| 98 | `bryanwbowman`, [reel](https://www.instagram.com/reel/DfFsmzYuM70/) | What separates Shopify stores, the top 90% to the top 1%: reviews, a clear headline, a free shipping bar, six email flows, post purchase offers from data, tests judged by revenue per visitor, one flagship offer built for margin, pages per customer, a brand people feel (2,666 likes) | B | A Shopify checklist. Two lines fit eBay: one flagship offer built for margin (the necklace plan) and judging by revenue per visitor (ours is 0.51% buying). |
| 99 | `cyclefreakss`, [reel](https://www.instagram.com/reel/DfWfA2cSzAk/) | A 13 second street skit ("where'd you buy this from?") ending on comment BIKE for the link (654,143 likes, 22,052 comments) | A, as proof of a shape | One joke, one product, 13 seconds, a comment word. Nothing is said about the product; the link is an affiliate's. |
| 100 | `ericdoesecom`, [reel](https://www.instagram.com/reel/DfVTVvDv01t/) | A recipe for long AI video sales letters: an authority persona, a numbers hook, 3 seconds of symptoms, 30 of "not your fault", 30 of mechanism, the product in the last 30 seconds, made on makewinners.ai, run under an authority Facebook page (385 likes) | C | A fake authority under a fake page breaks the honesty rule and Meta's. The word order is row 84's. |
| 101 | `think_macro_`, [reel](https://www.instagram.com/reel/DezCrecDDSm/) | 9 free GitHub twins of paid apps: Open Higgsfield, VoiceStudio, OpenSEO and others (13,109 likes) | C | Rows 55 and 69. Any repository gets a review before it runs beside the keys (`docs/vendor.md`). |
| 102 | `leoxmoore`, [reel](https://www.instagram.com/reel/DexghrTT_Ny/) | NESB, from Kyle Milligan: every claim new, easy, safe and big (713 likes) | A, small | A checklist for the necklace's beliefs table (`docs/meta-one-necklace-plan.md`): "safe" is our 30 day refund; "big" is where honesty caps us. "Don't be non-compliant" is his own caveat. |
| 103 | `foundershouze`, [reel](https://www.instagram.com/reel/DfAc3mvz68W/) | A skit: the client whose nephew will film it for free, then pays more (40,799 likes) | C | Agency humour. |
| 104 | `theglowraid`, [reel](https://www.instagram.com/reel/DfWgDl3MzQZ/) | 18 s, no voice: "The problem" (a boy shooting foam darts at the TV news), "Vs" (the box opens), "The solution" (the boy shooting zombies projected on the wall); "Player One ready" is the only sound; link in bio (104,020 likes, 1,073 comments, 3,898 reposts, 86.7K sends) | A, the closest save to what our Reels should be | The same on-screen shape as row 67, a real product at home, 18 seconds. Ad Library: about 72 results, most from other sellers' pages whose ads lived 4 to 14 hours on Nov 5 to 7, so the product is being dropshipped by many. For us the shape, not the product. |
| 105 | `sofiabuildsapps`, [reel](https://www.instagram.com/reel/Dd0z4BCsG27/) | 15 s, no voice, an "AI-generated profile" by Instagram's own label: a cardboard box floats off a motorway bridge, then a hand opens it on a card "Validate your app idea before building, visit skoora.ai" (28,280 likes, 3,466 comments, 24K sends) | C, one point kept | An impossible object as the hook, a product card as the payoff, nothing spoken. An AI box that opens on our real card photo is inside today's rules (goal 7). |
| 106 | `itslucentwu`, [reel](https://www.instagram.com/reel/DfddzNlyIJ9/) | Schwartz: copy cannot create desire, it points desire that exists at the product; open with the buyer's exact words from reviews; sells Loopy (430 likes) | Have | `docs/marketing/buyer-words.md` is this; the buyer words carousel test reads 2026-11-14. |
| 107 | `ericdoesecom`, [reel](https://www.instagram.com/reel/DfQsoudP8AH/) | 11 product page images: an outcome headline, before and after, a symptom checklist, how it works, social proof, us against them, how to use, a timeline, authority, proof again, the guarantee; drawn by an image model (241 likes) | A, small, with limits | We carry a median 4 fewer photos than the listing that sells the same item (`docs/traffic.md`). "How to use", "what is in the box" and "the guarantee" are honest cards; before and after, authority and timeline are not for our records; AI-drawn product images are banned from listings (goal 7). The page gaps test (`t5-page-gaps-2026-11`) is the place. |
| 108 | `hbaffi`, [reel](https://www.instagram.com/reel/DfdSsJjxTxW/) | 3D animation written as code by Claude from a skill file (449 likes) | C | Row 10 again; a code-drawn object is not our product. |
| 109 | `elcut_studio`, [reel](https://www.instagram.com/reel/DcxEioZMFQr/) | An unasked concept ad for an AI automation agency, Midjourney and Seedance (11,324 likes) | C | A showreel. |
| 110 | `youneszarou`, [reel](https://www.instagram.com/reel/DfPN6BoRXKU/) | An 11 second visual gag, "thank you bro" (3,476,555 likes) | C | No product. The only lesson is that one visual surprise carries 11 seconds. |
| 111 | `markbuildsbrands`, [reel](https://www.instagram.com/reel/DbMoAvlockf/) | Hidden, watched by eye: "how to make money with ecom in 2026", the game is not fair, fix your economics (1,762 likes) | Have | Findings item 1 of 2026-11-06 (profit per sale too low) and today's $7.00 floor. |
| 112 | `johnroas`, [reel](https://www.instagram.com/reel/DfeZykrCrb-/) | 15 unofficial ad concepts for MagicMind as Meta feed mockups ("Every long project has a scene like this", a film still) (10 likes) | C | Concept work with no results, as row 71. |
| 113 | `unemployed_corp`, [reel](https://www.instagram.com/reel/Dfcua4XA49_/) | 30 s, silent, 3D animation: a split screen, "POV: me" asleep at 6:18 and 8:52 against "my employed friend" dressing, commuting, eating at a desk; "grab ur unemployment in bio" (41,508 likes, 1,521 reposts, 28.1K sends) | A, as a shape | Identity comedy for a clothing brand with no product in frame; the brand's name is the joke. Not ours to copy for tools and gifts, but it is what "a reason to send it to a friend" looks like (`docs/marketing/organic-research-2026-11.md`). |
| 114 | `lolablankets`, [reel](https://www.instagram.com/reel/DexUraNSxCt/) | 15 s film scene, "Meet the Parents": the daughter introduces her boyfriend, the dad asks "Is that a Lola?", "Great taste", logo (20,480 likes, 10.6K sends) | C for us, one point kept | A big brand's ads (about 1,800 Ad Library results) are codes and 2 to 27 second clips; the film is a post. Story for posts, offers for ads. |
| 115 | `bmgdigitalai`, [reel](https://www.instagram.com/reel/DfPvyKKoutG/) | 7 brands to study: Resilia (singing ads), Lymphoria (over 8,000 ads live), Marsman (angles), Hers (branding), Smoochie (AI UGC), Javy (landing pages), Hims, Penrose (singing ads by dating angle) (229 likes) | C | See row 95. The one fact checked, Resilia at about 4,000 active results, holds. |
| 116 | `frankyshaw`, [reel](https://www.instagram.com/reel/DcG3ukdxDSu/) | 94 s Pixar style family argument about minerals, then the capsule; "AI animated ads, infinite length, under an hour"; sells his v5 course (8,696 likes) | C | The cartoon shape is already our second ad. His claims for it are unmeasured and the brand is not named. |
| 117 | `sunyaowholehomefurniture`, [reel](https://www.instagram.com/reel/DeTMs6QJ02k/) | A China furniture maker: a dozen transforming pieces, "one tenth of your local price", comment your country for the catalog (276,239 likes, 58,211 comments) | C | A supplier's own ad. 58,211 comments show the comment-word machine at scale, and that is the only point. |
| 118 | `wellcopymax`, [reel](https://www.instagram.com/reel/DdWPWPHx0HO/) | "10 out of 10 marketing emails": store credit instead of dollars off (his test: click rate doubled, 10 orders against 1), a "you're fired" subject, a newspaper email, an evening exclusive, a crossword for a code (2,255 likes) | C | No email channel. eBay's coupon tools are the only version and they are owner-only. |
| 119 | `spacecadet.nyc`, [reel](https://www.instagram.com/reel/Dfc1FrKhSVT/) | An AI short film episode, "Dummy" (176,937 likes) | C | Entertainment. |
| 120 | `lemmahaus`, [reel](https://www.instagram.com/reel/Db_PCxuRHuC/) | A 155 s comedy sketch for an AI monitoring startup: an agent replied to 30,489 emails (104,491 likes) | C | A business-to-business ad. One true line: an agent without checks fails silently, which is why every write here has a gate. |
| 121 | `zackkravits`, [post](https://www.instagram.com/p/DcJsaewAckk/) | Caption only: comment GAP for 5 desire frameworks and a free ManyChat month (16,252 likes, 9,188 comments) | C | ManyChat is the tool behind most comment words. The store would send the reply itself or through Guy (findings, belief 4). |
| 122 | `unemployed_corp`, [reel](https://www.instagram.com/reel/DfdJOVNgzl-/) | 21 s: "My son just got into Harvard Law", "mine's a surgeon", "I'm unemployed", at the dinner table (84,598 likes) | A, as a shape | See row 113: the second of theirs over 40,000 likes with no product shown. |
| 123 | `aivideobootcamp`, [post](https://www.instagram.com/p/Dem0WzdgTyo/) | Caption only: "the same quality as a $15,000 a month agency, for $9" (2,185 likes) | C | A course ad. |
| 124 | `nawazmaqsood97`, [reel](https://www.instagram.com/reel/Ddpia8gq4fl/) | Silent: static ads for Lucier night lenses, "Fall asleep like it's not even a decision", before and after toggles, "Chosen by 90,000+", 4.8 stars (1,646 likes) | C | Lucier's own library shows footballer ads Feb to Oct 2026, inactive now; these are a strategist's portfolio. The claims are not ours to make. |
| 125 | `frankyshaw`, [reel](https://www.instagram.com/reel/DchHyRFxLmO/) | 96 s cartoon: Earl the cowboy against a biohacker's "stack" (food, sunlight, work), then "over 100 minerals from Wyoming earth, one capsule" (4,605 likes) | C | See row 116. Row 79's "the category is the villain" in cartoon form. |
| 126 | `marc.kaz`, [reel](https://www.instagram.com/reel/DfaJnkCsrUp/) | rea-video: reverse engineer any video shot by shot (filmed, AI or code; captions, cuts, audio) (2,130 likes) | C | Rows 47 and 11. A repository beside the keys needs a review; the by-eye and by-ear read done here is the free version. |
| 127 | `dusan_here`, [reel](https://www.instagram.com/reel/DfanhLcuJWQ/) | 8 brands to study: Resilia, Lymphoria, Marsman, Hims, Smoochie, Javy, Hirst (statics), Penrose (313 likes) | C | As row 115. |
| 128 | `frankyshaw`, [reel](https://www.instagram.com/reel/DdMT9LHRDkY/) | Hidden, watched by eye: "Has this ever happened to you?", a clerk and an ID photo. His caption: AI song ads retain attention and get cheap clicks, "but cheap acquisition and great acquisition are different" (6,399 likes, 7,663 sends) | C, one line kept | His own warning against judging an ad on clicks, which matches our 80 clicks and 0 sales. |
| 129 | `frankyshaw`, [reel](https://www.instagram.com/reel/DcRrXjsRyig/) | 90 s cartoon: a museum of 2040's "average male" in a glass case against 1940's, kids and a teacher, then the minerals (69,579 likes, 11.9K sends) | C | The best liked of his four, still a showcase with no ad results. Brands as "mini TV studios with recurring characters" is for budgets that are not ours. |
| 130 | `kem_glitch`, [reel](https://www.instagram.com/reel/DfcijNnNVGs/) | 170 s: the AI journey; prompting is not magic, more connections mean more risk ("the lethal trifecta"), context management, foundations, checks before autonomy, one change at a time, measured (272 likes) | Have | `docs/autonomy.md` and `route.py`. The last line is the loop proposed in the findings. |

Also heard this time: `DfW-bEBxlGk` (row 65, failed in the first run): a Claude-built store platform, "Shopify on steroids",
50 A/B tests at once. Its verdict stands (an own store waits on a business registration, `docs/shop.md`).

## The seventh export (read 2026-11-10, owner "new saved reels attached to this message")

`saved_posts.html` and `saved_collections.html`, generated 2026-11-10 09:03 UTC, not kept. 9 saves not in the first six
exports, all reels, saved 2026-11-08 05:55 to 2026-11-09 07:46 UTC or gathered in a new private collection, "After 08.11"
(8 of the 9; row 136 is outside it). 8 were heard on this computer (`python -I reels_watch.py`, yt-dlp without cookies,
faster-whisper, audio deleted; the owner's 2026-11-10 ask covers this export); 3 of those have no speech and were watched
by eye in the built-in browser after the owner signed it in to Instagram; 1 hides from logged-out readers and was
watched by eye, pictures only. Likes and sends are Instagram's on 2026-11-10. Judged by Claude, not `route.py`. The same
day's wider read of the store against these creators: `docs/structure-audit-2026-11-10.md`.

| # | Creator, link | What it says | Pile | Verdict |
|---|---|---|---|---|
| 131 | `ericdoesecom`, [reel](https://www.instagram.com/reel/DctiNrcvJri/) | Heard, 79 s: "long form AI yapper ads". Stretch a winning script to 2 minutes, keep the product out until 1 minute 30, an AI-made young woman talking to the camera in bed, made on makewinners.ai; sells his course | C | An AI person presented as a real person talking about a product she never held is the line goal 7 forbids ("never people presented as real buyers"). "The highest converting ad format" is his claim, with no numbers. Rows 92 and 100 again. |
| 132 | `saveo.house`, [reel](https://www.instagram.com/reel/De8qirotK5Q/) | Heard, 30 s: an AI serial where viewers vote on what happens next; "200,000 followers in 8 days, 32 million views"; one idea, one character in every shot, one voice; comment GUIDE | C, one point kept | The numbers are theirs and unchecked. A serial needs a posting team's time and sells nothing of ours. Kept: one character in every shot, which is also what the ORO film does (row 138). |
| 133 | `anisfavoritefinds`, [reel](https://www.instagram.com/reel/De-u_5QsKhg/) | Watched by eye, 11 s, no speech: a hand shows a dog water bottle whose lid is a bowl, a small dog looks up; comment BOTTLE for the link (15.9K likes, 304 comments, 6,286 sends) | A, as proof of a shape | An affiliate's Reel: a real hand, the real product, one use, a pet, 11 seconds. The same recipe as rows 67 and 104. Only the first seconds were watched. |
| 134 | `wearheelit`, [reel](https://www.instagram.com/reel/Dfcjnn6Rq8w/) | Watched by eye, 13 s, no speech: on-screen words "The idea" (a runner pours fuel on his shoes and runs with burning heels at night), then "The result" (a runner with red lights on the heels); comment RUN (9,211 likes, 125 comments, 3,486 sends) | A, the third save of one shape | Two labels on screen, a joke for the problem, the real product for the answer, no voice. Rows 67 (lumawalk) and 104 (Glowraid) are the same shape. The burning shoes look AI-made; the product shot looks real. Three frames were watched, not the whole Reel. |
| 135 | `ericdoesecom`, [reel](https://www.instagram.com/reel/DekACmlP-GA/) | Heard, 59 s: fewer wasted AI video runs: a character sheet for every person, four views of the setting, the prompt laid out as the model's own guide says, pictures uploaded in the order the prompt names them; ends on makewinners.ai | A, small | The same craft note as row 94, for the day an AI clip is made again. Our drop-off Reel cost about $10.77 in Higgsfield runs (`docs/continue-work.md`). |
| 136 | `orbismedia_`, [reel](https://www.instagram.com/reel/DaqOpxvPJQn/) | Heard, 39 s: Higgsfield's top plan gives 133 Seedance videos for 189 Canadian dollars a month; with his own tool and your own API key the same money makes 385; he offers the tool free | C, for now | The prices are his and unchecked. His tool is unreviewed code that would hold a paid key (`docs/vendor.md`). Worth a look only if AI video becomes a weekly cost, which the 2026-11-15 review decides. |
| 137 | `ericdoesecom`, [reel](https://www.instagram.com/reel/DfiRWzdvsyx/) | Heard, 53 s: three AI openings "from videos over a million views": a truck hits a bridge and drops the product box into a hand; the product on the back of a muffin tin; a crowd rushing to the product in a shop. Pair with a holiday offer | C, one point kept | A crowd buying our product in a shop is invented proof, never used. The truck is the "impossible object" opening of row 105, allowed if it ends on the real photo. The view counts are his. The ORO film (row 138) is the same idea done as part of a story. |
| 138 | `oronewstead`, [reel](https://www.instagram.com/reel/DdNp2_qp4qg/) | Studied properly (owner: "This was an awesome ad I saved"): a 65 s AI film for Brisbane apartments. A newspaper hits an old man in the face, he reads "ORO arrives in Newstead" and walks through a building site, off a pier onto a ferry and through traffic without looking up, to the building, then enjoys everything in it (51.6K likes, 31.2K sends) | A, the shape only | Runs as a paid ad since 2026-09-13 and still active. Full study: `docs/oro-newstead-ad-2026-11-10.md`. The economics are not ours (homes from $2.6M); the shape (a real printed thing drives the story, one character, one joke, music, a loop) fits one free Reel around the black card. |
| 139 | `markbuildsbrands`, [reel](https://www.instagram.com/reel/DfiDFfyxJry/) | Hidden, watched by eye, pictures only: Mark to camera, a numbered list starting "1. Creative is king"; DM ZERO for his zero to $1,000 a day document (27 likes, 10 sends) | Have | A pointer to his 36 minute YouTube course, already weighed in `docs/mark-videos-findings-2026-11-07.md`. Only the first point was seen. |

Six of the nine are about making ads with AI (rows 131, 135, 136, 137, 138, 139), one is an AI serial (132) and two are
real product Reels (133, 134). None is about what to sell or eBay.
The two real product Reels (rows 133 and 134) and the ORO film are the ones with numbers that are not the creator's own.

## Sent in chat

Links the owner pastes into a session, one at a time, read the day they arrive.

| # | Sent | Creator, link | What it says | Pile | Verdict |
|---|---|---|---|---|---|
| 59 | 2026-11-04 | creator not shown by vidIQ, [reel](https://www.instagram.com/reel/DfSlroqRKgl/) | Watched (2:54; vidIQ balance 130 to 120, 10 a reel): AI animation ads "that print". Contrast, not realism, makes people click; an animated character explains how the product works (his example: a purple creature saying "I'm Hashimoto's, I've been attacking your thyroid"). Six steps: research the buyer, copy a competitor's ad proven to scale, have Claude rewrite it with the research, storyboard it with his Claude skill (DM "skill" for it), make images with Nano Banana Pro and clips with Kling 3.0 Omni in Higgsfield, 9:16, then edit lightly. A Shopify screen shows $42,690.95, not tied to any ad | C | Rows 21 and 32 again, as video: paid ads, which goal 7 does not run (no paid boosting; the Meta ad is held), made in Higgsfield, which is not adopted and held to 2026-11-15 (`docs/marketing/meta.md`). An animated character standing in for a product is what the "only real footage" rule rules out (row 41), and the store's items are gifts, jewellery and tools with no hidden mechanism to explain. The $42,690.95 is a screen, not a result shown to come from these ads. |
| 140 | 2026-11-13 | `hormozi`, a 10 picture carousel sent as screenshots (no link) | Read in full: "My favorite upsell of all time", the menu upsell. Do not ask "do you want the premium version?" (a yes or no invites no). Four steps: 1 unsell what they do not need (builds trust), 2 prescribe what they do need, with how to use it, 3 ask A or B, not whether, and say which you prefer, 4 make paying easy ("card on file?"). His example is a supplement counter. Slide 10 is a waitlist for his sales teams class (3,094 likes, 791 sends) | Have on the mask page; one small step open | A spoken method for a seller at a counter; on a page it becomes a choice of packs. The mask page already does steps 3 and 4: three packs, the 3 pack chosen already, one PayPal button. The necklace page has one thing to sell, so there is nothing to offer beside it. Open: step 1 on the mask page, one honest line saying who needs only one mask, and whether the 5 pack should be the chosen one (a test, not a claim). No "most popular" label: no sales record shows it. Nothing built; the pages are inside a running test. |

## What the lists say as a whole

- First export: 11 of the 16 are about AI tools, all of them Claude add-ons; 3 are about growing on
  social media; 2 are the same Hormozi offer. 10 ask the viewer to comment a word to get a link.
- Second export: of the 19, 7 are about growing on Instagram (4 of them selling coaching or a
  done-for-you service), 5 are AI tools, 5 are business or life advice (one unread) and 2 are
  paid AI ads. 7 ask for a comment or a message to get a link.
- Across all 52, none is about what to sell, where to source it, or eBay, so none acts on the
  store's bottleneck (eBay search impressions). The store fits so far (carousels, now adopted;
  borrowed hooks; the copywriting talk; the retention graphs) all serve goal 7 or the copy.
- Fourth export: of the 9, 6 are about building with AI, 2 are the same Hormozi lead form and 1 is
  free software; none is about what to sell, and none acts on the store's goals. 7 ask for a comment
  to get a link. The one watched, a free dictation app (row 57), is a convenience for the owner, not
  the store.
- Third export: of the 17, 10 are about building with AI, 5 about marketing or ads (one a coaching
  ad), 2 are advice. Row 48 is the only one about selling a physical product, and it is about the
  first seconds of a Reel, the store's weak spot by its own numbers (3 to 5 seconds watched of 20).
- Sixth export: of the 50, 20 are about ads or ad strategy, 16 about making ads or video with AI, 7
  are real brands' own posts, 3 are email, 4 other. 22 ask for a comment or a message to get a link.
  The 7 brand posts are the first saves with numbers that are not the creator's own, and the two that
  sell a physical product (Glowraid, Lola Blankets) keep story and the product for the post and put the
  offer in the ad. None is about what to sell or eBay.
- Do not copy the "comment a word for the link" trick: no caption of the store's may promise a
  message or a link by message (`docs/marketing/meta.md`, Marketing skills). **Its premise was checked
  2026-11-08:** Meta's API does send one private reply per commenter within 7 days (`docs/reels-findings-2026-11-08.md`,
  belief 4), with permissions the store's app does not hold; until the owner sets a rule for private
  replies the ban stands.
- 12 of the first 16 were saved in 20 minutes on 2026-10-03 (16:32 to 16:51 UTC, from the first
  export; the second export's clock shows the same saves at 8:32 to 8:51, so the two exports do not
  agree on the time zone and only the dates are relied on here); the other 4 run from March to
  October. The owner's daily saving happens on their personal Instagram account (owner,
  2026-10-03), whose saves are not in this file; the owner may export them later (choose only
  "Saved").

## Next

- Wait for the running Meta tests to read (all three on 2026-10-13 after 15:08 UTC, moved
  2026-10-10, owner "Yes all"), then, one at a time and in the owner's order: openings borrowed from
  home-organising Reels over 1 million views (row 7), and the store's own Reels' retention graphs
  read for where viewers leave (row 18; Meta's API gives the numbers, read 2026-10-10: on the
  four newest Reels Instagram viewers leave in the first 2 to 4 seconds, so the opening test
  comes first).
- If the owner exports the personal account's saves, sort them the same way into this file.
