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

## Sent in chat

Links the owner pastes into a session, one at a time, read the day they arrive.

| # | Sent | Creator, link | What it says | Pile | Verdict |
|---|---|---|---|---|---|
| 59 | 2026-11-04 | creator not shown by vidIQ, [reel](https://www.instagram.com/reel/DfSlroqRKgl/) | Watched (2:54; vidIQ balance 130 to 120, 10 a reel): AI animation ads "that print". Contrast, not realism, makes people click; an animated character explains how the product works (his example: a purple creature saying "I'm Hashimoto's, I've been attacking your thyroid"). Six steps: research the buyer, copy a competitor's ad proven to scale, have Claude rewrite it with the research, storyboard it with his Claude skill (DM "skill" for it), make images with Nano Banana Pro and clips with Kling 3.0 Omni in Higgsfield, 9:16, then edit lightly. A Shopify screen shows $42,690.95, not tied to any ad | C | Rows 21 and 32 again, as video: paid ads, which goal 7 does not run (no paid boosting; the Meta ad is held), made in Higgsfield, which is not adopted and held to 2026-11-15 (`docs/marketing/meta.md`). An animated character standing in for a product is what the "only real footage" rule rules out (row 41), and the store's items are gifts, jewellery and tools with no hidden mechanism to explain. The $42,690.95 is a screen, not a result shown to come from these ads. |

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
- Do not copy the "comment a word for the link" trick: no caption of the store's may promise a
  message or a link by message (`docs/marketing/meta.md`, Marketing skills).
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
