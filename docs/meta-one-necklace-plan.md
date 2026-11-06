# One necklace, one dad, Meta ads: the plan (2026-11-06)

Asked for by the owner on 2026-11-06: a clear path for selling 1 product to 1 buyer type on 1 channel, based
on proof. **Proposed, not started.** Nothing below runs without the owner's yes. Facts were read on 2026-11-06.
Re-read any live number before quoting it. Reel notes behind this: `docs/instagram-saves.md`, "Every transcript
read, and the hidden reels watched".

## The answer
- **Product:** the To My Daughter love knot necklace, eBay item 960118141830, $34.99, which makes $12.91 to
  $13.95 a sale (`verify.py`, at a 12% eBay ad fee, highest US sales tax for the lower figure).
- **Buyer:** a US dad with a grown daughter, buying a Christmas gift because the card says what he does not say
  out loud. His age is a guess until the ad's age breakdown is read (step 1).
- **Channel:** Meta ads, straight to the eBay listing, no page in between.
- **Honest odds:** this is a capped bet, not a sure thing. There is strong proof people buy this gift and strong
  signs that Meta ads sell it, but **nobody I could find sells it through Meta to an eBay listing**, and the store's
  profit per sale is far thinner than theirs. Total risk: about $69.98 (the running $34.99 plus a new $34.99).

## What is proven and what is not
| Question | What the proof says | How strong |
|---|---|---|
| Do people buy this exact gift at this price, these weeks? | eBay's sold data for last year, 2025-11-16 to 2025-12-05: 11 To My Daughter necklace listings, 204 sold, average $33.72 (`product data/sold_scout.json`; only listings those searches surfaced, so a floor) | Strong, for eBay shoppers. Says nothing about Meta |
| Do sellers keep paying Meta to reach this buyer? | Read by eye in Meta's Ad Library: Bencartz since 2025-08-13 (450 days, 8 copies of one ad), Krestella since 2025-10-31 (371 days), Tophstore since 2025-11-14 (357 days), Family & Gifts since 2026-08-10 (88 days), Treasured Expressions since 2026-10-19 (18 days) | A strong sign it pays them, not proof. No outsider sees their sales |
| Does their math work for us? | Krestella charges $59.95 on its own store, no eBay fee. We net $12.91 at worst | **No proof.** Their room to pay for a customer is far larger |
| Are clicks cheap enough? | The running ad: 64 link clicks for 20.03 shekels, about 10 cents each (read 2026-11-06 15:40 UTC). So $12.91 pays for about 130 clicks, and we break even if about 0.77% of clickers buy | Measured, but 2 days old |
| Was the gift page the block? | 85 visits from Meta on 2026-11-05 and 11-06, 0 taps to eBay (`gift_counts.py`, read 2026-11-06). Mark's funnel reel: a direct ad goes to a product page | Our own number, and it agrees with the reel. Fixed today by the owner's yes |
| Are those clicks real buyers? | Unknown. 64 link clicks from 830 showings is 7.7%, which looks high, and nobody tapped through. Meta was told to find clickers | **Open, and the biggest risk.** Step 1 tests it |
| Can Meta be told to find buyers instead of clickers? | No. eBay's pages cannot carry Meta's tracking code, and Meta's own help page says an ad set settles after about 50 results a week, which $5 a day of sales could never reach | Firm. So the ad's words and picture are the only way to pick the buyer |
| Do Meta's systems read the ad to choose viewers? | Three saved reels say so. Andromeda and Lattice are real Meta systems, but the parts of Meta's own posts I read do not say this. The claim that one creator trained Meta's AI is unchecked | Unconfirmed. Used because it costs nothing to follow |

**What hurts on our landing page and cannot be fixed by an ad:** seller score 77.8% positive from 25 (read live
today), located in Israel, delivery shown as 2026-11-19 to 2026-12-09 for an order today, against 2026-11-11 to
11-14 on Krestella's page. A phone visitor also has to get through eBay's sign-in or guest checkout inside
Facebook's browser, and eBay showed me its bot check page for a few seconds on first load.

**A sale can be traced without tracking code:** the necklace had 1 page view and 5 search showings in the 28 days to
2026-11-05, so almost any view or sale during the test comes from the ad.

## The buyer (Mark's "foundation", written before any picture)
- **Who:** a dad, United States, with a grown daughter. He is not a jewelry person and wants it to be right.
- **What he wants:** to tell her something he struggles to say. Buyers' own reviews of this item at the supplier:
  8 of 24 talk about the reaction or say they bought it for the message (`docs/marketing/buyer-words.md`; only 24
  reviews, so a lead). The text of all five advertisers' ads sells the words and the bond, not the metal.
- **What he fears:** it looks cheap, it looks nothing like the photo, it arrives late.
- **What we can truly say:** 1 necklace, 1 printed message card, 1 gift box. Silver plated on copper alloy, zircon.
  The card is printed and cannot be changed. Free US shipping, 30 day full refund, order by Nov 21 for Christmas.
- **What we never say or copy:** anything on the product's banned list (`product data/products/daughter-love-knot-necklace-card.json`);
  fake discounts (they show 45% to 70% off); invented review counts; "made my daughter cry" as if it were our
  customer; a reaction filmed to look like a buyer; the wooden box or black card, which do not ship.

## The steps
| # | When | Who | Exactly what | Done when |
|---|---|---|---|---|
| 1 | Today | **Owner**, 2 minutes | Ads Manager, Ads tab: is "Direct still" active or in review? Meta's public library showed only the video ad this afternoon, after the photo ad's link changed at about 15:46 UTC. That may only be Meta's review, but until it clears, money may flow to the video and the gift page | Photo ad reads Active. If rejected, tell Claude |
| 2 | Daily to Nov 11 | Claude, in a session with the Meta key (the key is not on the owner's computer) | Read spend, link clicks and cost per click for each ad, split by age, gender and placement. Read eBay's views from outside eBay, watchers and orders for the necklace. **Change nothing** (Meta's help page: edits restart its learning) | A line a day in the daily message |
| 3 | Nov 7 to 8 | Claude | Register the test first (`product data/brand_ab.json`, `docs/brand-testing.md` section 5). Write the opening with `Skill(hooksmith)` | Registered before any data |
| 4 | Nov 7 to 8 | Claude | Make one new ad, "the card's words". Silent, big captions, 35 to 40 seconds (the five advertisers' videos run 37 seconds to 1 minute by the library's player). The captions are the card's own printed words, in order. Pictures: the listing's real photos, moved slowly by AI (Kling from the real photo, allowed since 2026-11-04, $0.56 for each 5 seconds, up to 4 clips, $2.24, AI label on), plus an AI wrapped box scene with no product. Ends on the real photo, $34.99, free US shipping, 30 day refund, order by Nov 21. Every frame checked against the product file. **The supplier's clip cannot be used: it shows a wooden box and a black card that do not ship** | Owner has it to watch |
| 5 | Nov 8 | **Owner** | Watch it, then say yes or no | Yes |
| 6 | Nov 8 | Claude | Build it paused in its **own ad set**, so Meta cannot starve it as it starved the video (20.03 shekels to the photo, 0.24 to the video). Link: the eBay listing. Traffic goal, link clicks, 15.81 shekels a day (about $5), 7 days, about $34.99. United States. Age and gender from step 2's data; if clicks skew to people unlikely to be him, narrow it. Drop any placement step 2 shows as empty clicks | Read back paused |
| 7 | Nov 9 | **Owner** | Turn on Meta's AI label on the ad, then switch it on. Only the owner pays and switches on (charter dial META_AD) | Running Nov 9 to Nov 15 |
| 8 | Nov 11 | Claude, automatic | The photo ad ends. Read it: any sale? cost per sale? how many clicks became eBay views? Also the oval watch's eBay ad, already due that day | Read reported |
| 9 | Nov 16 | Claude, then owner | Read the new ad and apply the rules below | Owner's decision |
| 10 | Nov 19 | Claude | Re-read eBay's shown date. eBay counts business days, so "order by Nov 21" may need to move | Date confirmed or corrected |
| 11 | Nov 21 | Claude, then owner | The Christmas date passes for this necklace. Stop any ad that says Christmas. Only if it sold: a new version with no Christmas line (Bencartz and Tophstore also sell birthdays and graduations) | No ad promises a date we cannot keep |

**Orders during the test:** the usual path (`order_prep.py`, tracking on eBay, supplier paid within 24 hours). 2 on
hand, restocked to 2 when it falls to 1 (owner, 2026-11-05). The supplier read ALIVE today, 10 to 17 days, $6.27 shipping.

## The rules for each read
Written now so a result cannot be argued with later.
- **The stop rule stays:** $35 spent with 0 sales, or a sale costing more than $12.91 in ads. Claude pauses it (dial META_AD).
- **What the photo ad can tell us:** about 280 more clicks are left if the price holds. If 0.77% of clickers really
  bought, that means about 2 sales, and 0 sales would happen only about 12% of the time. So 0 sales is a fair sign
  the clicks do not pay, though not proof. At $34.99 each ad also meets the $25.82 to $38.73 that `DfXrim6xnyH`
  asks for before judging an angle.
- **Clicks that do not arrive:** if eBay's outside views are under half of Meta's link clicks, the clicks are junk or
  are being lost on the way. Read the placement split before spending more.
- **A sale at under $12.91 in ads:** that is the proof asked for. Keep it running to Nov 21 at the same budget. Any
  raise is the owner's, one step at a time, and only while each sale still costs under $12.91.
- **0 sales on both, Nov 16:** Meta to eBay did not work for this necklace at this budget. Stop. Options then: (a)
  eBay's own paid ad on the necklace, where the buyers in the sold data already are, due for decision Nov 11 anyway;
  (b) a one-gift page we own, carrying Meta's tracking code, so Meta can learn who taps through, which needs a
  privacy page change, the owner's yes and more money; (c) stop paying for ads.
- **Directional is the honest word.** One sale is a good sign, not proof of a machine that scales.

## Not checked or not possible
- No sound: I watched hidden reels and competitor ads as pictures and on-screen words. The owner should hear
  `DfVBBrVxhQQ` (46 seconds) and `DcwPrU-RNCJ` (127 seconds) if they want the spoken part checked.
- Live Meta spend and the age split: no Meta key on this computer. Those numbers are the 15:40 UTC read.
- I read the listing from Israel, so its page says delivery varies. The dates above come from eBay's own read for a US buyer.
- Meta library search for the oval watch returned nothing to read, twice, so the watch has no equal comparison. It stays the
  runner up: $16.95 a sale and a later date (Dec 7), but no clear buyer type and 86 page views with 0 sales from its eBay ad.
- People: both competitor ads I watched (Krestella, Bencartz, frames of the first half) show a daughter, a dad or a reaction, and Tophstore's headline promises one. Ours will not, for now. AI people are
  against the rule, and free stock footage must not imply the people endorse a product and has no guaranteed model
  release (Pexels' own rule). So a failure would mean our version failed, not that the shape did.

## Sources
- Meta's [learning phase help page](https://www.facebook.com/business/help/112167992830700) (read directly).
- Meta [Andromeda](https://engineering.fb.com/2024/12/02/production-engineering/meta-andromeda-advantage-automation-next-gen-personalized-ads-retrieval-engine/) and [Lattice](https://ai.meta.com/blog/ai-ads-performance-efficiency-meta-lattice/) posts.
- Traffic against sales goals: [Jon Loomer](https://www.jonloomer.com/?p=43411), [Influee](https://influee.co/blog/meta-campaign-objectives) (secondary sources).
- [Pexels' rules](https://help.pexels.com/hc/en-us/articles/360042332714-What-are-the-rules-for-using-Pexels-photos-or-videos).
- Meta Ad Library ids: Krestella 25725940487007909, 801917625885099; Bencartz 1319394236560848; Tophstore 2342623496186844; Family & Gifts 3029547913917276; Treasured Expressions 1357319159623450.
