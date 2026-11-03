# Buyer words: what gift buyers worry about, in their own words (owner "Yes research", 2026-11-03)

The idea came from an interview the owner forwarded on 2026-11-03 (Mark Builds Brands with William
Hicks, youtu.be/rRRhOpw8bwo): when anyone can sell the same product, you win on marketing, and the
best marketing comes from an hour reading what real buyers say, then writing to the worries and
beliefs they already have. The owner said yes to trying it on the five gift page products (charter
goals 7 and 10). This file holds the findings and the rules for using them. Posts use it from
2026-11-07 (`docs/marketing/carousel.md`, "Buyer words test"); the test is
`buyer-words-2026-11` in `product data/brand_ab.json`.

## How it was read

- **Source: AliExpress buyer reviews**, read on 2026-11-03 with `review_watch.feed` (newest first,
  up to 100 per item). Reddit was planned but this session's web tools are blocked from it, so it
  was not read. Retail pages found by web search were sellers' text and SEO pages rather than
  buyer reviews, so they were not used.
- **Our own suppliers:** the oval watch (38 distinct reviews with words) and the necklace (10).
  The rose's supplier had 4 reviews and none with words; the Roman watch and the bracelet had none.
- **Similar items with many buyers** (the same kind of item, not ours): 3 galaxy rose domes
  (75 reviews with words), 3 women's oval or Roman dial watches (98), 3 To My Daughter necklaces
  (14), 3 braided or string bracelets (62).
- Every review was read by Claude, not sent to `route.py`: the job was finding worries and
  wording, which has no answer that can be checked. Counts are of distinct review texts; each was
  read, not only matched by a keyword.
- The review texts are kept in `product data/buyer_words_reviews.json`.

## The one worry across all five

**"Will what arrives match the photo, and will it arrive in one piece in time?"** It shows up
under every gift: smaller than expected, a crushed box with no time left for a replacement, more
in the photo than in the box, arrived broken. The store already answers it: the "what ships" line
on every listing, the size in inches, and a 30 day full refund with return shipping covered (live
return policy 417870064022 on all five, `docs/shop.md` section 1). So the posts should lead with
the worry and answer it with those facts, not with how pretty the gift is.

## Per gift

### LED rose dome (`led-rose-couple-dome`)
| What buyers say | How often | What our record lets us answer |
|---|---|---|
| "I thought it was bigger", "smaller than I thought", "should have paid attention to the size" | 12 of 75 | About 8 in (20 cm) tall, base about 3.5 to 4.3 in across. The gallery has a size photo (`kit images/led_rose_size.png`). |
| Arrived broken or not working (petal broken, lights dead, came in pieces) | 7 of 75; 4 more say the box was crushed but the rose was fine; 2 never arrived | 30 day full refund, return shipping covered |
| "Cheap", "plasticky", "pictures made to look like something different" | 6 buyers | The other colors, wooden bases and figures in the supplier's photos are not what ships. Never call it glass beyond the title, real, preserved or forever. |
| Batteries: one buyer says they last 1 to 2 days, one finds the small batteries annoying | 2 buyers | 3 AAA, not included. Battery life is not on the record: never claim one. |
| What they love: how it looks lit up in the dark | many | The lights are on the record; a photo of it lit is a fair cover |

### Vintage oval watch (`vintage-oval-watch-gold`) and gold Roman oval watch (`gold-oval-dainty-watch-roman`)
| What buyers say | How often | What our record lets us answer |
|---|---|---|
| Wrist fit: most say it suits a small or slim wrist ("only for a thin hand", "almost a child's size", several give 16 to 17 cm), a few say too big for a thin wrist | 25 of 136 (5 of them about our oval watch) | Oval: band about 7.9 in (20 cm) long. Roman: about 7.5 in (19 cm) around. The buyer can measure a bracelet she already wears. |
| Our oval watch's color: "kind of yellow gold", "very yellow", "too yellow", "deeper gold but not that cheap-looking yellow" | 4 of 38 (our supplier) | It is gold tone on the warm, yellow side. Show it in daylight, not under warm light. Never real gold, gold plated or solid gold. |
| Clasp will not stay closed or does not clip | 3 US buyers of similar watches | Oval: hook clasp. Roman: not stated, so say nothing. |
| Arrived broken or not working | 4 of 98 (similar watches) | 30 day full refund, return shipping covered |
| Fogs up when washing hands | 1 (a similar watch) | Oval: splash only, not for swimming. Roman: not waterproof, keep it dry. |
| What they love: "looks vintage", "looks expensive", compliments | many | Vintage style (never antique, luxury or designer). Battery included, so it is ready to wear. |

Note: buyers of other watches mention a band adjusting tool. Our records do not show one, so it
is never mentioned.

### To My Daughter necklace (`daughter-love-knot-necklace-card`)
| What buyers say | How often | What our record lets us answer |
|---|---|---|
| The reaction: "my daughter loves it", "in genuine tears", "I bought it for the message" | 8 of 24 | The card reads To My Daughter and ends Love, Your Dad. It is printed and cannot be changed. |
| Box arrived damaged, and a replacement would not arrive in time | 2 buyers | Order by 2026-11-21 for Christmas (the gift page's date; delivery 11 to 31 days). 30 day full refund. |
| "More decoration in the photo than in the box" | 1 | What ships: 1 necklace, 1 message card, 1 gift box. The black cards, gold chains and wooden boxes in some supplier photos are not what ships. One review praises a box that lights up: that is another option, not ours. |
| "Cheap and cheerful" | 1 | Silver plated on a copper alloy. Never sterling, 925 or hypoallergenic. |

Only 24 reviews with words: read this one as a lead, not a finding.

### Red heart bracelet (`heart-bracelet-braided-red`)
| What buyers say | How often | What our record lets us answer |
|---|---|---|
| Size of adjustable bracelets: "fits kinda big", "slips off a small wrist", "fits my boyfriend's massive wrists" | 3 of 62 | Slides to fit 6.3 to 10.2 in (16 to 26 cm). No wrist size needed. |
| Fragile when wet, thread comes loose | 2 of 62 | Not on the record either way: say nothing about strength. |
| A token for a partner ("represents my love for my partner") | several | The heart charm. Never healing, energy, crystal or natural stone. |

These reviews are of other braided bracelets (ours has none), so this is the weakest of the five.
Its net is $1.38 a sale (`docs/shop.md` section 2, quote `verify.py` fresh): it is in the test
only because it is on the gift page.

## The system (owner "expand the research system wise", 2026-11-03)

The hand read above became a weekly read of every live product, in `review_watch.py`:
- **`python review_watch.py worries`** gives every saved supplier review a worry (`review_watch.WORRIES`:
  smaller or bigger than expected, fit, color differs, not as pictured, arrived broken, poor quality,
  hard to use, power or battery, slow or lost delivery, no worry), sorted by Jev, and writes
  `product data/buyer_words.json`: per live product, each worry at 2 or more reviews and a tenth of its
  reviews with words, two examples, and whether the listing copy answers it (a size in inches or cm for
  size, the band numbers for fit, the refund line for broken, the store line for not as pictured; null
  where words cannot tell). The weekly `python review_watch.py` run refreshes it.
- **Jev was checked first, against a bar set before the run:** on the 75 rose reviews read by hand it
  found 10 "smaller than expected" (bar 9 to 15, hand count 12), and Claude agreed with 29 of 30 random
  labels (bar 24). The one miss: a parcel "not received, damaged in transport" read as broken, not lost.
- **First full read, 2026-11-03:** 1,236 reviews with words across 81 live products; 21 products have a
  worry buyers name; 7 worries the copy did not answer (ocean projector smaller than expected 8 of 75,
  cat bowl arrived broken 8 of 68, tool roll not as pictured 5 of 21, fishing pliers smaller 6 of 50,
  windshield wand fit 3 of 20, funny face balaclava fit 4 of 29, manicure set smaller 2 of 20).
- **Where it is used:** `python lifecycle.py` prints a listing's unanswered worry beside its stage, so
  its next copy or photo fix answers it (a selling KEEP listing is left alone); a new card's copy answers
  `python review_watch.py item <id>` before it is built (`docs/feedback-batch.md` step 7); posts use it
  in the buyer words test (`docs/marketing/carousel.md`).

## How a post uses this (every carousel in the buyer words test, from 2026-11-07)

1. **The cover names one worry from the tables above, as the buyer would say it, and slide 2
   answers it with the record's fact.** For example "How big is it, really?" then "About 8 in
   tall." Or "Will it fit her wrist?" then the band length and "measure a bracelet she already
   wears". Or "Will it get there by Christmas?" then the order-by date.
2. **Never quote or retell a review.** These are other stores' buyers, mostly of other items. A
   line that reads as a buyer's words is a testimonial we cannot back (`docs/marketing/meta.md`
   rule 8, `docs/marketing/carousel.md`).
3. **Every answer is a fact from the product's record**, under its bans (`python products.py show
   <key>`). A worry with no answer on the record (battery life, strength, the Roman watch's clasp)
   is not used.
4. **One worry per post**, a different one each time the same gift comes round, so no two posts
   for a gift read alike (`meta_post.repeat_problems`).
