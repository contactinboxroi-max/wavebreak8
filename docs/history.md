# History moved out of the daily guides

Moved 2026-10-15 (owner: "can you also fix" the lower-priority item of that day's scan), VERBATIM and
unedited, so the routines that read `docs/feedback-batch.md` and `docs/marketing/meta.md` every day load
the procedure, not the record. Each block is headed by the file and line range it came from (as of commit
3d6346d); a one-line pointer stays where it was. Nothing here is a live rule.

## docs/feedback-batch.md lines 73-86

```text
   **SINCE 2026-10-02 SLOW-DELIVERY ROWS ONLY (owner "Yes, run it now" to Claude's proposal under
   goal 3's rule).** 2026-09-29 to 2026-10-02 the slow rows passed 6 of 90, the faster rows 3 of
   469; on 2026-10-01 the slow rows ran out after 22 and the run checked 140 faster rows for 0
   passes. `scout.demand_items` now yields only rows with `shipDays` of `SLOW_DAYS` or more. When
   they run out, scan deeper with `python demand_scan.py --per-cat 100 <cats>`, the categories
   where slow rows cluster first (party supply 16086 and holiday decor 170090: 17 and 14 of 25),
   never faster rows. All 6 passes were US-located sellers with long delivery; China-located rows
   passed 0 of 10, so the filter is the delivery promise, not the country. The day's 40 can fall
   short when slow rows run out, and a deep scan uses eBay's 5,000 daily reads. The 2026-10-08
   readout reads this too. **ENDED THE SAME DAY (owner, 2026-10-02: "Just find profitable listings that
   we can deliver on time"):** the slow-only run found 1 pass in 84 (the slow rows in party, holiday
   and sign categories were mostly branded or licensed copies) and the everyday categories held
   only 4 slow rows in 960 read. Back to slow rows FIRST, then the faster ones; the test of a
   product is the $1.00 floor and on-time delivery, both already checked in step 3.
```

## docs/feedback-batch.md lines 147-149

```text
   Why (written for the old order, A first): winning sellers mostly deliver in 4 to 9 days from the US, so where only they sell our
   later date loses; where slow shippers already sell, it matters less. The 2026-10-09 read of the
   groups against each other (calendar `candidate-groups-readout`) was settled early, 2026-09-29.
```

## docs/feedback-batch.md lines 194-205

```text
   - **AD TEST, ENDED: read 2026-10-13, 12% won by its rule** (2.9401 times the 2% arm's search
     impressions per listing-day, 6.4576 against 2.1964; 0 sales in both arms). A lead, not a
     finding: the window cleaner carried 236 of the 12% arm's 381 impressions (without it, 1.4046),
     the four bracelets showed no lift, and eBay's all-pages impression total put 12% at 0.8667
     times 2%. Results in `product data/brand_ab.json`. The text below is the record of how it ran.
     **AD TEST, cards proposed 2026-09-30 to 2026-10-06 (owner "yes, test ads on tomorrow's
     cards", 2026-09-29; `product data/brand_ab.json` `ebay-ad-rate-new-singles-2026-09`; read early, on 2026-10-13: moved from 2026-11-04 to 2026-10-18, owner "Yes 1 and 2", 2026-10-04, because a 2026-11-04 read is too late for goal 3, then to 2026-10-13, owner "Yes all", 2026-10-10; calendar `ad-test-early-readout`).** A pass
     whose profit at 12% is still $1.00 or more for the highest-tax buyer is IN the test; the
     in-test cards alternate by the order they are proposed, across days, starting with 12%
     (`python scout.py confirm <key> --name <product-key> --title "..." --ad 0.12`), then 2%, then 12%. A pass under
     $1.00 at 12% goes at 2% and is OUT of the test. Say in the owner message which cards are
     12% test, 2% test, or out. Never change the ad on a listing after it is live.
```

## docs/marketing/meta.md lines 96-98

```text
- Week 1 is photo posts: none of the 12 singles has real footage on file, and the charter allows
  photo posts for products without it. Its test is time of day (`brand_ab.json`,
  `meta-time-of-day-2026-09`).
```

## docs/marketing/meta.md lines 234-257

```text
## Higgsfield (AI video from a photo), read 2026-09-29, NOT adopted

The owner asked about integrating it; the answer was "not now". Revisit on 2026-10-13 (calendar
`higgsfield-revisit`), after 14 days of photo posts give a click baseline.

- **Price** (costbench.com, "last verified" 2026-08-19; higgsfield.ai/pricing loads by script and
  could not be read): Free $0 (about 2 videos a month, 5 s, watermark, 720p); Starter $19 a month,
  270 credits, about 15 "Seedance 2.0 Fast" videos; Plus $59, 1,200 credits, about 53 videos;
  Ultra $129, 3,000 credits, about 133 videos. Roughly $1.10 to $1.30 a video, against $1 to $2
  profit a sale on most singles. Subscription credits expire after 90 days (same source).
- **API** (docs.higgsfield.ai): prepaid US dollar balance, separate from the plans; charged only
  on a successful generation; API credits expire one year after they are added; output kept at
  least 7 days, so it must be downloaded. Photo plus prompt in, short video out. No per-model
  price is published in the docs.
- **Rights** (Higgsfield help center and Terms of Use section 4.4): the user owns the outputs and
  commercial use, including ads and brand social media, is not restricted.
- **Not checked:** whether Meta requires an AI label on generated product video, and whether eBay
  allows AI-generated listing video. Check both before any use.
- **Why not now:** it does not act on the bottleneck (eBay search impressions); it conflicts with
  "Only real footage" above, which is the owner's to change; every clip would need checking
  against the product's honesty record (a generated clip can show what the record bans, such as
  a fleece lining on the balaclava); an account, terms and payment are the owner's.
- **If tested:** some products get a clip made from their real first listing photo, checked
  against their record, the rest stay photo posts; compare clicks per view.
```
