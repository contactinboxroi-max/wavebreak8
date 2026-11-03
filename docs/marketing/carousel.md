# Carousels for Instagram and Facebook (owner, 2026-10-04)

The owner's words that day: carousels instead of the one-photo posts, starting that day, 3 posts a
day; a commercial brand with the mascot as its face, not a personal brand. A Reel only
when a supplier video that shows exactly what ships is on file (`docs/marketing/meta.md`, the
product file's `supplierVideo.showsWhatShips`); every other product gets a carousel (charter goal
7, owner "yes, two as well", 2026-10-04).
Code: `compose_carousel.py` draws, `meta_post.py` posts. Brand colours and type: `docs/brand.md`.

## The face of the brand: the mascot

The wave mascot (`compose_video._mascot_frame`, the owner's design of 2026-09-30) is the brand's
face, the way a store has a logo and a character rather than a founder. It appears on the FIRST
slide (small, bottom left, with a speech bubble) and the LAST slide (large, centre), never on the
slides between, so the product owns the middle. It speaks in the first person, short and friendly
("Swipe, I'll show you how it hangs."). It is a cartoon, never presented as a person, a buyer or
a review: nothing it says may read as a testimonial (`docs/marketing/meta.md` rule 8).

## The format

- 1080 x 1350 (Instagram's 4:5 portrait), JPEG. 5 or 6 slides; Meta allows 2 to 10.
- Palette C from `brand.py`: sky to white background for photo slides, `deep` for word slides and
  the end card, `gold` for the price pill, the slide counter on dark slides, numbers and ticks.
  White text only on `deep`. Headlines in Anton capitals, body in Arial bold.
- Every slide carries the slide counter (top right) and, except the end card, the wordmark (top
  left). Every slide but the last says "swipe" bottom right.

## Design styles under test (owner, 2026-10-25: "test more designs that look high quality")

A job's `"style"` picks the look; the words, photos and honesty checks are the same in all three.
- none (classic): the look above, Anton capitals, rounded photo cards, the mascot large.
- `"studio"`: calm and premium. Warm paper ground, the photo edge to edge, a DM Serif Display headline
  in sentence case, spaced small capitals for the label (`"kicker"` on the cover, a few words naming the
  need, never a claim), hairlines instead of boxes, gold only as a short rule, the mascot small.
- `"label"`: honest and fact-forward, like a product label. A deep strip with the wordmark, the photo
  in a ruled frame, Inter headlines, steps and facts in a ruled table.
Samples: `closet-hanger-studio`, `closet-hanger-label` against `closet-hanger-1`. The owner approved the
looks and the test on 2026-10-25 ("Yes 1 and two"): from 2026-10-26 12:00 to 2026-11-06 23:00 UTC every new
carousel takes the next look in the order classic, studio, label (test `meta-carousel-design-2026-10` in
`product data/brand_ab.json`, read 2026-11-09, calendar `meta-carousel-design-readout`). Its "tests" field
reads "design: <classic, studio or label>, the look of the slides against the classic look, Instagram reach,
saves and shares per post at 72 hours (owner 'Yes 1 and two', 2026-10-25)".

## Buyer words test, every carousel, 2026-11-07 to 2026-11-11 (owner "Yes research", then "scale tests and make them as fast as possible", 2026-11-03)

Every carousel (not Reels, not Etsy posts) in a slot from 2026-11-07 12:00 to 2026-11-11 23:00 UTC
takes one arm, set by its slot: **buyer words** when the slot's UTC day of the month plus its UTC hour
is odd, **usual** when it is even, so both arms get every slot time across the days. Classic look, no
`"style"`, in both arms; gift page posts (17:00, `"via": "gifts-page"`) are in the test like any other.
- **buyer words:** the cover names one worry a buyer has before buying this product, in a buyer's own
  words, and slide 2 answers it with a fact from the product's record. The worry comes from
  `python review_watch.py worries report` (`product data/buyer_words.json`) when it names one for the
  product, for a gift from its table in `docs/marketing/buyer-words.md`, otherwise the size or what is
  in the pack ("How big is it, really?", "What comes in the box?"). The rules under "How a post uses
  this" in that file bind it: never quote a review, every answer from the record.
- **usual:** the cover and slide 2 as "The story" below.

Its "tests" field is exactly "buyer words: <buyer words or usual>, the cover names a buyer's worry and
slide 2 answers it, against the usual problem cover; Facebook link clicks, Instagram reach, saves and
shares per post at 72 hours (owner 'scale tests', 2026-11-03)", then the gift page suffix when it has
`"via"`. Test `buyer-words-2026-11` in `product data/brand_ab.json`, read 2026-11-14. From 2026-11-12
to the read, gift page posts take buyer words and every other carousel the usual story.

## The slide types (`kind` in the job file)

| kind | What it is | Used for |
|---|---|---|
| `cover` | listing photo in a rounded card, headline under it, the mascot and its bubble | slide 1, the thumbnail: it must stop the scroll alone |
| `statement` | words only on `deep`: a big question or claim, a gold rule, 1 to 3 short lines | the problem |
| `photo` | listing photo card, headline, then ticks (`lines`) or numbered gold discs (`steps`) | how it works, sizes, what is in the pack |
| `end` | the mascot large, "Want one?", the price pill, "Tap the link in our bio." | always the last slide |

A photo is `fit: "cover"` (fills the card) by default; a diagram or size chart is
`fit: "contain"`, so no part or measurement is cut off.

## The story: product story (5 or 6 slides)

1. **Cover**: the problem the buyer recognises, as a headline ("Closet rod full again?" style or
   "5 shirts. One spot on the rod."), the best real photo, the mascot inviting the swipe.
2. **Statement**: the problem, then the fix in one line.
3. **Photo with steps**: how it works, 3 numbered steps from the listing's own description.
4. **Photo with ticks**: sizes and what is in the pack, the record's required lines word for word.
5. No "What it is not" slide (audit 2026-10-25, owner "Yes all": it read as an empty card). The
   record's limiting lines go on slide 4 as its last ticks, at most two, in plain words ("Smooth
   walls only."). So a carousel is 5 slides.
6. **End** card with the price on file.

Sizes go inches first for the US buyer ("7.1 in (18 cm)"), in US spelling ("color").

## The honesty rules (enforced by `meta_post.carousel_problems` before anything is sent)

- Every picture is a crop of the listing's own photos (`kit images/`, the product file's gallery).
  A photo that shows more than one unit is followed by a slide saying what is in the pack.
- Every word on every slide passes the same check as a caption: no word the product's record bans,
  no global ban, no en or em dash, and exactly one price, equal to the price on file. A banned word
  stays banned even inside a warning, so say it another way ("windows with two layers of glass").
- Read the product's record (`python products.py show <key>`) before writing a slide; its
  `required` lines belong on the slides.

## Making one

1. Write `product data/carousels/<job>.json` (the key, then the slides as above; jobs are named
   `<product>-<n>`).
2. `python compose_carousel.py render <job>` and look at every slide and the contact sheet
   (`product data/carousels/<job>_sheet.jpg`).
3. `python compose_carousel.py deploy` publishes the slides on `wavebreak8.pages.dev/c/<job>/`
   and checks each answers as a JPEG. A deployment replaces the whole site, so it is always the
   whole `cloudflare/pages/public` folder from master plus the new slides.
4. Add the post to `product data/meta_batch.json`: `carousel` (the job), `images`
   (`compose_carousel.py urls <job>`), `caption`, `when`, `tests`. `python meta_post.py plan` runs
   every gate; the posting routine sends it at its slot.
5. Commit the job, its slides and the batch to master the same day.

## The schedule

Six slots a day since 2026-10-26 (owner, 2026-10-25): 01:00, 12:00, 15:00, 17:00, 20:00 and 23:00 UTC
(9pm, 8am, 11am, 1pm, 4pm and 7pm US Eastern; the routine `wavebreak8 Meta posting` runs at 5 past
each; `wavebreak8 daily carousels` runs at 10:41 and again at 13:41 UTC to fill what the first run left).
From 2026-10-03 to 2026-10-25 there were three, at 01:00, 15:00 and 20:00. Reels where footage is on file, carousels for
everything else. How a post did is judged by eBay visits and sales (`analytics_report.py`, the OFFEB
column, read on Mondays by the daily operator; owner 2026-10-14, `docs/marketing/meta.md` rule 7f),
with clicks and views for goal 7 (Instagram counts bio link taps for the whole account, never per
post).
