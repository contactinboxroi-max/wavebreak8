# Up Again funnel stress test, 2026-12-08

**Owner, 2026-12-08**, with reel/DgcjTCqCGGJ: "Study this reel, gather the information you need, use the tools a
tester would use to stress test my funnel as the different customer archetypes that come across my videos according
to this reel. Find all the reasons a potential buyer won't buy and fix them so that he feels stupid not buying."
Then: "As well as people coming across my page not through the videos".

## The answer
The page's biggest leak is the ratings box. 6 of the 10 test buyers left at "About the ratings", which names the same
steps on Amazon (ZOMISIA, about $36) against our $69, so it hands a shopper the cheaper twin. The other 4 left over
fit (a 26 in bed and a 28 lb dog, with only "write to us" as an answer), a dachshund's back (the page's own ramp
answer), a gift for Mom (nothing said who claims the promise), and not trusting an unknown shop (a Gmail address,
"from Israel" only in the policies). Around those sat about 20 smaller reasons. A draft of the page fixes every one the
page can fix. It is on the preview address only and waits for the owner's answers to the 12 decisions below.

The 10 test buyers were synthetic: AI walk-throughs given the real screens, the real films and the real search
results of 2026-12-08. They show where a buyer may stop. They do not show what real buyers do. Only real visits
judge, and the test for that is written below before any data.

Draft: https://draft.upagaindogs.pages.dev/dog-stairs-for-older-dogs?src=test (files and how to publish:
`cloudflare/upagain/drafts/2026-12-08-funnel/README.md`). Nothing on the live page changed.

## The reel
reel/DgcjTCqCGGJ, `gentlerainman` (Mark Satterfield, sells copywriting), posted 2026-12-02; 175,787 views, 5,016
likes, 1,211 comments (read 2026-12-08 through Meta business discovery). Watched through vidIQ for the spoken words,
and its frames read in the browser. A sales page needs six parts, in this order:
1. A headline that names the outcome the buyer wants.
2. The problem, as the buyer lives it.
3. What it costs to do nothing.
4. The solution, set honestly against the other choices.
5. Reasons to believe.
6. A clear next step: what you get, what it costs, how to start, and what happens after.

His test: read the page as a stranger who does not trust you and has other options. His caption asks viewers to
comment "copy" for a link (1,211 comments; decision 10).

How the live page stood against the six: it had 1 (the headline) and 6 in part (price and buttons). It had nothing
for 2 or 3. For 4 it had only a ramp answer that argues against itself. For 5 it had borrowed ratings, which work
against it.

## What was measured (real numbers)
- **Visits since 2026-12-03** (`python gift_counts.py --up-again 2026-12-03`, read 2026-12-08 about 14:40 UTC, our own
  checks left out): 87 (Facebook 8, Instagram 5, other 74), 0 PayPal orders opened, 0 paid. Some of the 21 "other"
  visits on 2026-12-08 may be our own checks without the test tag; not separated.
- **Google:** the page has shown in 0 searches so far (`python gsc.py --up-again`, 2026-12-08). A web search for the
  shop finds nothing about Up Again.
- **What sits beside us** (US web search results 2026-12-08, prices as the search engine read them, not opened):
  4 step foam steps at $29.99 (YeYeBest, Walmart), $33.24 (Heeyoo, Chewy), $39.99 (Niubya, Walmart), $42.99 (Made4Pets,
  Walmart), $47.50 (NonoPets, Chewy, out of stock), $71.89 (Frisco, Chewy). The same steps as ours: ZOMISIA on Amazon,
  $36.99 with 4.6 from 994 ratings (`docs/older-dog-offer-2026-12-01.md`).
- **First screen, live against draft** (Playwright: an iPhone 13 in Instagram's browser at 390 x 664, a small iPhone
  in Instagram at 375 x 553, a Pixel 7 in Facebook's browser on slow 4G with a 4x slower CPU, a computer at
  1280 x 800):

| Screen | Live now | Draft |
|---|---|---|
| iPhone in Instagram | photo; the sticky bar covers the headline; the price only in the bar, beside a struck $89 | headline, subline, "$69 · Your dog uses them, or your money back." in full |
| Small iPhone in Instagram | photo only; the headline below the fold; the price only in the bar | headline, subline and the price line in full |
| Android in Facebook | headline; the price only in the bar | headline and the price line |
| Computer | one narrow column: the photo, the headline under the bar | photo on the left; headline, price, promise, arrival dates and the choice box on the right |

  The sticky bar on the draft stays away until the headline has scrolled past and while the choice box or the pay box
  is on screen. It is back further down (checked at three quarters of the page). Every photo in the swipe row loads
  when it is reached (checked on both iPhones, both pages).
- **Speed** (the Pixel 7 on slow 4G; each run a new browser, nothing cached):

| | Live now | Draft |
|---|---|---|
| Main photo shown, 5 rounds, page order alternating | median 1.82 s (1.81 to 4.18) | median 1.66 s (1.53 to 1.85) |
| All runs of 2026-12-08 | 7 runs, 2 near 4 s (3.94, 4.18) | 6 runs, none over 1.85 s |
| Downloaded in the first 3.5 s (no slowing) | 915 KB | 735 KB |
| Pay buttons ready | median 5.25 s (4.99 to 7.95) | not measurable: the preview has no PayPal connection |

  On a normal load the two are close. The difference is the stall: twice the live page took about 4 s. The live page
  waits for Google's fonts before it paints (the likely cause, not proven); the draft paints first and lets the fonts
  arrive after, and its first photo is 43 KB (74 KB on sharper phone screens) in place of 152 KB. The pay buttons are PayPal's own script; the draft does not change them.

## The 10 test buyers
Six came from the films: each first watched a real Up Again film, then the profile or the Facebook Page, then the
page. Four never saw a film. Each was given the real screens and texts of 2026-12-08 (films, profile,
Facebook Page, the page on their device, the card form) and searched the web as a buyer would.

| Buyer | Came from | Left at | Their heaviest reason |
|---|---|---|---|
| Karen, 58, Tampa; Otto, 16 lb dachshund, a back scare | film will-she-use, Instagram | the dachshund answer in the Questions | the page's own vet quote says a ramp over stairs for back trouble |
| Tom, 52, Fort Collins; Daisy, 28 lb cocker; bed 26 in | film stubborn-dog | the fit lines | out of range twice, and the page offers only "write to us" |
| Barbara, 71, Allentown | film things-she-tried, Facebook | the card form | a stranger with her card: Gmail, no name, "from Israel" only in the policies |
| Jess, Chicago; buying for her mom's dog | film her-back, Facebook on slow 4G | the promise and the bed height | a gift is never mentioned: who claims the promise, who measures the bed |
| Mike, 41, Plano; Rosie, 22 lb beagle mix | film bed-fit-mine | "About the ratings" | the same steps on Amazon for about $36 |
| Linda, 64, Dayton; Biscuit, Yorkie mix | film her-back | "About the ratings", then the card form | no proof of its own, and the ratings point to Amazon |
| Dana, 45, Charlotte; Mochi, 17 lb Shih Tzu | Google Shopping, iPhone | "About the ratings" | $69 beside $29.99 to $47.50 tiles, and the page names the cheaper twin |
| Kevin; his wife sent him the link | a texted link | "About the ratings" | "same steps, about half price, in the shop's own words" |
| Robert, 67; Copper, 21 lb, hip arthritis | Google search, a computer | "About the ratings" | the Amazon twin, then the ramp answer for arthritis |
| Alicia, a careful checker who was burned before | Google search, checks the shop | "About the ratings" | the Amazon twin, and nothing about the shop anywhere |

All 10 reports, whole: `cloudflare/upagain/drafts/2026-12-08-funnel/test-buyers.md`.

## Every reason found, and what the draft does
| Reason a buyer stops | In the draft |
|---|---|
| Borrowed stars, and "About the ratings" names the cheaper twin | taken off (decision 1); a Reviews section says there are none of our own yet, and that every buyer is asked 10 days after delivery (owner, 2026-12-07) |
| Struck $89, "$20 OFF", "first 50 families": read as a fake sale | taken off (decision 2); one line under the headline: "$69 · Your dog uses them, or your money back." |
| $69 beside $30 to $48 steps | decision 3; a card under "Your other choices, honestly" says what the extra pays for |
| Unknown shop: a Gmail address, no name, "from Israel" only in the policies | hello@upagaindogs.com everywhere; "Who we are" beside the pay buttons (decision 4); a name or face is decision 9 |
| First photo looks stock or AI, with no label | labelled "Made with AI from the maker's photo"; the found home photo labelled "A real home photo of these steps", its alt text saying it was taken by an owner who bought them elsewhere |
| The sticky bar covers the headline | the bar waits until the headline has scrolled past |
| Ramp answer against arthritis and backs | under the sizes: "Back or joint trouble? Read this first.", linking to the ramp answer; a ramp is one of "Your other choices, honestly", with PetMD's advice |
| Bed over 23 in or dog over 25 lb: only "write to us" | said plainly where the sizes are: "Then these are not the right steps; a taller set or a ramp is." |
| A gift: who gets it, who claims the promise | "Sending them to someone? At checkout, choose a different shipping address. You or they can claim the promise with the order number." |
| "3 to 8 days" is a range, not a date | "Order today, it arrives between Fri, Dec 11 and Wed, Dec 16. Free." (worked out in the visitor's browser from 3 to 8 days) |
| What the promise really means: who judges, how the money comes back | "How the promise works": 14 days from delivery, email the order number, a full refund through PayPal, keep the steps, nothing to send back. Wider terms are decision 5 |
| No dog is ever shown using these steps | decision 6 |
| No Apple Pay or Google Pay | decision 7 (PayPal's settings) |
| Slow first paint on slow phone data | fonts no longer hold the first paint; a smaller first photo (measured above) |
| No problem and no cost of waiting (parts 2 and 3) | "Sound familiar?": waiting by the bed, lifting at bedtime and in the night, the missed jump; "Twice a night is 730 lifts a year" |
| No honest comparison (part 4) | "Your other choices, honestly": keep lifting, the bed on the floor, a ramp, other foam steps |
| What happens after paying (part 6) | "What happens after you pay": six steps from the receipt to the refund window |
| "Everything you get" read as padding | split into "In the box" and "With your order" |
| A footprint range; no step height; no foam grade | each step 7 in deep and about 4.5 in high; about 28 x 16 in; foam 35D high density |
| "Tap the button" on a computer | "choose" |
| On a computer: one narrow column, only the photo on the first screen | two columns: the photo stays in view while the right side shows headline, price, promise, dates and the choice box |
| On small iPhones the price is below the first screen | shorter photo and no tagline on short screens: the price line is on the first screen at 375 x 553 |
| On a computer, PayPal's card form opens a second window | not changed: that is PayPal's standard buttons; the in-page card form needs PayPal's advanced card fields, an account change that is the owner's |

## Decisions for the owner
Decisions 1 and 2 reopen choices the owner made. The new evidence: in a test of 10 buyers, 6 left at the ratings box,
and at least 5 named the struck $89 or "first 50" as a reason not to buy (a fake sale, or pressure). The buyers were synthetic, so this is a lead to act on, not
proof.

1. **Take the borrowed ratings off the page:** the stars line, "About the ratings" and its quotes, and the name
   ZOMISIA in the Questions. This reopens "no this" (2026-12-01: the rating line stays as it is) and "1" twice (2026-12-06 to 2026-12-07,
   for the Google Shopping review). The only honest alternatives are to keep showing the twin's name, or take it all off.
   Keeping the stars and hiding where they come from would show another seller's ratings as ours, and Claude declined
   that on 2026-12-03. Google's review of the Shopping listings is due about 2026-12-10; this can wait until it
   clears. Recommended: yes.
2. **Take off the struck $89, "$20 OFF", "SAVE $20" and "first 50 families, then $89".** This reopens "1. keep
   struck-through" and "2. keep it" (2026-12-01; Claude had said once that US rules treat a made-up "was" price as
   deceptive, and $89 has never been charged). The price test still moves to $89 at paid order 51; only how the $69
   arm is shown changes. Recommended: yes.
3. **The price.** $69 against $30 to $48 for similar steps, and $36.99 for the same ones on Amazon. One set costs
   $26.48 at Petfairs (2026-12-01), so $69 keeps $42.52 before PayPal's fee; $49 would keep $22.52 (arithmetic, same
   cost). Recommended: keep $69 while the price test runs. With decision 1, the page no longer names the twin, and the
   "Other foam steps" card says what the extra pays for.
4. **Say "run by one person from Israel; the steps ship from a US warehouse" on the page itself, beside the pay
   buttons** (now only in the policies). 5 of the 10 found "from Israel" only in the policies, after "Ships from the
   USA" on the page. Recommended: yes.
5. **The promise's terms**, kept exactly as they are now unless the owner widens them: a longer window, any-reason
   returns, or "no photo or video needed" written out. The draft only explains the current terms. Recommended: keep.
6. **A real video of a small old dog using these exact steps.** No buyer saw one, and none exists of ours. Claude
   would look for one online and show the file, its source and size before any download. Recommended: yes, to look.
7. **Apple Pay and Google Pay at checkout:** switched on in the owner's PayPal settings, the owner's own step.
   Optional.
8. **Instagram bio and Facebook Page link straight to upagaindogs.com/dog-stairs-for-older-dogs**, so no redirect
   sits in between. The owner changes the bio in the app. Optional.
9. **The owner's first name, or a photo, in "Who we are".** At least 4 buyers asked for a name or a face. Optional; the
   owner's privacy.
10. **From the reel: put the offer in the captions and ask viewers to comment a word for the link** (his "copy"
   drew 1,211 comments). The Up Again account has no automatic reply for a word yet. Later, as its own test.
11. **Publish the draft** with the answers to 1 to 10 applied. Publishing changes more than the Questions section
   while the search test measures (read 2027-01-06), so that test's before arm is mixed; its comparison inside the
   page still holds.
12. **If the draft is not live by December 14:** take the line "Order by December 14 for Christmas." off the live
   page on December 15, and change nothing else (calendar `up-again-xmas-line-off`). The draft hides that line by
   itself from December 15.

## The owner's answers (2026-12-08; the words: `docs/owner-decisions.md`, same day)
1. Keep the reviews, take the two names off; the line beside the ratings reads "994 ratings of these same steps, from
   another store" (option A). Recommended B, the ratings off; the owner chose A.
2. Yes. 3. Keep $69. 4. No country on the page, and none on the policies page either. 5. Keep the terms.
6. Yes, look. 7. Yes. 8. Yes. 9. The first name Liron, with the owner's photo. 10. Yes, the word DOG, on its own.
11. Publish after the owner has seen the page. 12. Yes.
In the draft and on the preview since about 16:00 UTC; the policies and thank-you pages now use hello@upagaindogs.com
too.

## The test, written before any data
`product data/brand_ab.json`, `up-again-page-trust-2026-12`: the page as a whole, before against after, judged on
money kept per 100 visits, with PayPal orders opened per 100 visits as the step nearest the payment. Before: 87 visits,
0 orders opened, 0 paid (2026-12-03 to 2026-12-08). Read when the new page has had as many visits, and not before 21
days after publishing. Directional only, and it says so.

## After publishing
- Set `up-again-page-trust-2026-12` to MEASURING with publishedOn and readAfter, and put its read on the calendar.
- In `up-again-price-89-2026-12`, change "why" and "one_variable" to the words the page then uses for the $69 arm.
- Run `node cloudflare/upagain/tests/pay.test.mjs` (deploy.sh runs it) and open the live page at 375 px, 390 px and
  on a computer.

## What this did not test
Real buyers; the PayPal pay window on the draft (the preview has none); Apple Pay; how Google will rank the new
text; the films themselves (the buyers watched them only as the way in).
