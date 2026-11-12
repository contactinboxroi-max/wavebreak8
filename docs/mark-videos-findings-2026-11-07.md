# What Mark Builds Brands' videos mean for this store (2026-11-07)

The owner asked Claude to study the channel (youtube.com/@markbuildsbrands). These are findings, not authorization: each change needs its own yes. Saves rows 21, 32, 33 and 59 in `docs/instagram-saves.md` and the "Missed by this list" note in `docs/reels-findings-2026-11-06.md` asked for this weighing.

His own prompt documents (product research, landing page, landing page images), sent by the owner on 2026-11-12, are on record in `docs/mark-docs-2026-11-12.md`.

## How far this can be trusted
- **Read in full: 12 of 107 long videos, 4.43 of 32.8 hours**, chosen by title as the ones closest to the necklace ads, product choice and profit. The other 95 were judged by title only, and many are about mindset and habits. **The 1,396 Shorts were not read.** The William Hicks interview (`docs/marketing/buyer-words.md`) was not re-read.
- Source: YouTube's own transcript panel in the built-in browser. Captions are machine-made, so names can be wrong. Transcripts are not kept; this file is in Claude's own words.
- Judged by Claude, not `route.py`: this is judgment with no checkable right answer.
- **Every sales number is Mark's own and unaudited.** He sells a mentorship (Brand Builders Academy) and owns the ad research tool he recommends (GetHooked), and most videos end in a pitch. His "neuroscience" mixes a real case (Damasio's patient) with claims that have no support given, such as 95% of decisions being subconscious and Hawkins' map of consciousness.
- His advice moves over time: an older video tests 80% variations and 20% new ideas, a later one flips that, and the newest says neither is the point.

## The one thing to know
**Mark's method mostly fits how we make ads and mostly does not fit how we make money.** His profit comes from what happens after the first sale: offers after purchase, email and text messages (he says 15% to 20% of revenue), subscriptions, and order values of $100 to $400. eBay gives us none of those. On his own claimed figures, ads take about 46.5% of revenue ($40,000 of $86,000 in one week). The same share of a $34.99 necklace is $16.27, against $16.44 worst case profit (`verify.py`, 2026-11-07), which leaves about $0.17. So at his ad share the necklace about breaks even, and there is no later sale to earn the profit he earns. That fits the plan's "capped bet" wording.

## His system in short
1. **Pick from proven demand.** A painful problem in a passionate market, at least $25 gross margin and at least 3 times landed cost, fits a shoebox. He treats love and belonging as harder to sell than health. Spend under 2 hours on it.
2. **Research first: four documents.** Research, buyer, offer, necessary beliefs. He says the writing is the small part and the research the large part.
3. **The message beats the ad.** Find the message that works, then remake it in new formats.
4. **The ad is the targeting.** Meta reads the hook, the format, who appears, the words and the landing page to decide who sees it. Value in its auction comes from expected clicks times expected sales, plus user experience.
5. **Test big differences.** One idea per ad set, 3 to 5 ideas, 2 to 5 large variations each, images and video kept apart. All of Meta's automatic creative options off.
6. **Every test buys data.** One hypothesis, one changed variable, a running list of what won. Hook rate (people still watching at 3 seconds) should beat 50%.
7. **Stand out and stay clear.** Look at what everyone does and do the opposite. Plain words, 5th to 8th grade reading level. Feeling first, then the logical reason, then the ask. Ugly and clear beats pretty.
8. **The page multiplies every ad.** If ad numbers are good and sales are not, find the exact step that loses people. Try to break the path before launch.

## What we should do, in order
**1. Read hook rate on both black card ads. DONE 2026-11-08 (owner "Yes, add it"):** `python meta_ad.py read <campaign>` now prints each video ad's hook (3 second views as a share of impressions), hold (watched to the end as a share of 3 second viewers), average watch and clicks per 100 three-second viewers. First read, in `docs/reels-findings-2026-11-08.md`: real-looking 32.1% and 7.0%, cartoon 26.0% and 15.7%. As first written: nothing in the store's code read 3 second views. It costs nothing and changes nothing live. It separates "the first 3 seconds failed" from "the page failed", which clicks alone cannot do. His 50% comes from purchase-goal ads, so treat it as a comparison between our two ads and not a pass mark. Needs a session with the Meta key (not this computer).

**2. Walk the path on a phone. DONE 2026-11-07.** The owner walked it and saw nothing out of the ordinary (one walk from Israel; `docs/meta-one-necklace-plan.md`, "What hurts"). It does not show what a signed-out US buyer sees.

**3. Write the fourth document: what the dad must believe before he buys. Partly done.** The plan's buyer section records his fears (looks cheap, not like the photo, late). A list of beliefs to install or remove does not exist yet. Claude can draft it from `docs/marketing/buyer-words.md` and `docs/necklace-ad-breakdowns.md`. Nothing live changes.

**4. Keep the next round of ideas ready, for after the Nov 19 read only.** All copy needs the owner's yes, and none of these is proven for this product:
- A plain photo with a long, honest story in the ad text: the picture stops the scroll, the words sell. Images are his fast and cheap test, and our photo ad drew clicks at about 10 cents.
- A talking character, his animation format: the words a dad never said speak for themselves, then the card says them. Not a real person, and it shows only what ships.
- The same winning words in a new format, if either current ad shows a clear lead.

**5. Answer comments on the ads.** He replies to every comment to answer worries, and pins real customers' words. We could do the first now that the ads run. Needs a yes on who replies and how. Never written or invented testimonials.

## One thing for the owner to look at
**The Nov 10 budget move.** The approved rule pauses the weaker ad at 10 shekels spent (about $3.16) if its click cost is at least twice the other's. Mark's own early cut in his case study came after $300 to $400, his automatic cut rule uses 3 times the account average, and he says swings are normal at low spend and to read 7 days. Against that, his budgets are far larger and he cuts fast by habit, so this does not prove the rule wrong. Nothing changed; it stays as approved unless the owner says otherwise.

## Where he would disagree with the plan, and why the plan stays
| Mark says | We do | Why it stays |
|---|---|---|
| Run broad, ages 18 to 65+, both genders | Men 35 to 64 | His advice assumes Meta learns from purchases. eBay gives no tracking code, so our ads aim at clicks, and the last test, set to both genders aged 25 to 65+, got 17 of its 93 clicks from men 35 to 64 |
| Sales goal, optimize for purchases | Traffic goal | Same reason |
| Never under $50 a day, $10 per ad a day | About $5 per ad set a day | Profit was $16.91 in October. This test can show direction, not find a winner, and the plan says so |
| Order value $100 to $400 | $34.99, one item | eBay has no upsell path |

## What he confirms we already do
- One product, one buyer, one message (`docs/meta-one-necklace-plan.md`).
- Ad straight to the product page: his case study did this on a free theme. We went there after the gift page got 82 visits from Meta and 0 taps to eBay.
- One idea per ad set, and Meta's creative features off.
- Keeping ads apart so one cannot starve the other: our video got 0.24 shekels against the photo's 20.03 in one ad set.
- **His margin rules pick the same product.** 2 of 93 offers pass both $25 gross and 3 times landed cost (`verify.py --full`, 2026-11-07): the black card necklace ($27.52, 4.68 times) and the oval watch ($29.41, 3.92 times). Tiger eye bracelet passes only 3 times; the Milanese band passes only $25. The middle offer is $7.06 gross and 1.86 times. So no other listing has the margin for paid ads by his rule.
- Real-looking against cartoon tests his "proven format" against his "contrast", since 24 of 25 long-running ads open on people.

## Not for us
- **Against our rules or honesty:** posting about your own brand on Reddit, spare ad accounts to carry on after bans, identifying anonymous visitors, hiding purchases from Meta's tracking to keep ad costs down, animated before and after images chosen because they pass review more easily. The trick of pushing a buyer back down into grief just before the ask is also left out: meeting the dad where he is stays, deliberately hurting him does not.
- **Cannot be done on eBay:** offers after purchase, order bumps, email and text follow up, subscriptions, pre-sale article pages, his "dry test" (a page collecting sign ups, with a 10% target, before a supplier exists), calling customers for research. eBay limits contact with buyers, so reviews stay our customer words.
- **Not worth paying for:** GetHooked. It is his own product, and the Ad Library reads in the plan did the same job for this gift.
- **Held by goal 3 until 2026-11-15:** a Shopify store or any other new channel.
