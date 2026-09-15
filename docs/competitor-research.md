# Competitor research, measured 2026-09-15

Date verified externally against the eBay `Date` header, per the container-clock rule in
CLAUDE.md.

Scripts: `competitor_scout.py` (census and profiles), `competitor_inputs.py` (which of
their inputs correlate with sales). Both are read-only and use a `client_credentials`
token. Neither touches a listing.

## 0. The method note that matters most

CLAUDE.md says Browse "says NOTHING about demand" and that sold data is Terapeak-only,
therefore browser-only. **That is true of `item_summary/search` and false of the item
detail endpoint.** `GET /buy/browse/v1/item/{itemId}` returns, on the existing token with
no extra scope:

| field | what it gives |
|---|---|
| `estimatedSoldQuantity` | units sold on that listing, cumulative over its life |
| `itemCreationDate` | listing age, so sold count normalises to a rate |
| `sellerItemRevision` | how many times the seller has revised it |
| `priorityListing` | whether they are paying for promotion |

So demand ranking no longer needs a browser. Terapeak is still the only source for a sold
PRICE distribution, so this replaces Terapeak for CHOOSING lanes, never for pricing.

Two nearby endpoints were probed and are **403 Access denied** on this account:
`buy.browse.item.bulk` (20 ids per call) and `buy/marketplace_insights` (90 day sold
search). Both appear in the rate limit table with a 5000/day quota, which is a trap worth
recording: **the rate limit table lists resources the app is throttled for, not resources
it is authorized for.** Same family as this repo's existing "a passing probe does not
predict a real write".

## 1. Who is actually there

603 distinct sellers across our 16 lanes. No competitor spans our lane set: the most
cross-lane seller in the census after us appears in 3 of 16. Our breadth is genuinely
unusual, and it is worth nothing on its own.

The recurring shape is a catalogue dropshipper:

| seller | lanes | sporting-goods listings | feedback | ship days | promoted |
|---|---|---|---|---|---|
| etermaesuly | 2 | 7484 | 100.0% | 20 | 20% |
| tomn-24 | 2 | 2770 | 99.9% | 8 | 0% |
| best-invest4u | 2 | 2639 | 99.8% | 8 | 0% |
| cockadoodledoo | 2 | 2500 | 99.8% | 4 | 100% |
| shippedbysuzie | 2 | 2313 | 99.3% | 7 | 100% |
| outdoorcampingshop | 2 | 2002 | 100.0% | 4 | 100% |
| greatstar_official_store | 2 | 519 | 99.7% (39,976) | 7 | 100% |
| **wavebreak8** | **12** | **15** | **81.8% (23)** | **52** | **100%** |

We are last on every column that a buyer can see.

## 2. Their daily inputs, measured

`sellerItemRevision` divided by listing age is the closest available measurement of a
competitor's ongoing manual input. Median across 323 sampled listings is **1.6 to 1.9
revisions per listing per month**, about one edit every 17 days. The outliers give
themselves away: cockadoodledoo runs 17.3 revisions per listing per month across ~2500
listings, which is roughly 43,000 edits a month and therefore a repricer, not a person.

**So the median competitor's per-listing daily input is close to zero.** Their operation
is portfolio scale plus a pricing script. There is no craft to out-work.

## 3. What actually separates sellers who sell from those who do not

323 ranked competitor listings, split on whether the listing has ever sold a unit. 86 had
(26%), 237 had not.

| input | sells | never sold | separation |
|---|---|---|---|
| top rated seller | 9.3% | 1.7% | **5.5x** |
| listing age (days) | 254 | 55 | **4.6x** |
| description length | 6463 | 4144 | 1.6x |
| returns accepted | 79% | 65% | 1.2x |
| price | $24.63 | $35.00 | **0.70x (sellers are cheaper)** |
| revisions per month | 1.57 | 1.88 | 0.84x (sellers edit LESS) |
| item specifics | 9 | 11 | 0.82x (sellers carry FEWER) |
| promoted listing | 83.7% | 75.9% | flat |
| gallery images | 7 | 7 | flat |
| title length | 79 | 75 | flat |
| delivery estimate | 7d | 7d | flat |
| located in US | 93% | 87% | flat |

**Promotion is table stakes, not a lever.** Three quarters of the listings that have never
sold anything are also promoted. The store's promoted-bid A/B was testing a variable that
does not separate winners from losers in this market.

**Item specifics and gallery images are non-levers**, which retrospectively validates the
2026-08-02 decision to leave five flagged aspects empty rather than invent spec claims.

**Editing is a non-lever, slightly inverse.** Whatever daily input competitors put into
revising listings is not what produces their sales.

Read every row as correlational. The confound runs backwards for age and revisions: a
listing that sells gets older and gets edited because it sells. The one input fixed before
any sale is delivery estimate, and it is flat here **only because every competitor sits in
a 4 to 10 day band**. There is no variance among them to measure. We sit at 52 days,
entirely outside their range, so this table cannot speak to our own delivery gap. Section 4
does.

## 4. Our delivery estimate is the finding the repo never diagnosed

Measured on every live listing via the same endpoint:

```
snorkel-care-kit   ... fishing-tool-kit      est. delivery 2026-10-09 to 2026-11-06
                                             = 24 to 52 days out, item located IL
```

Competitors at the Best Match head of our own lanes: **median 7 days**, 4 to 10.

This is not handling time. The fulfillment policy in use (`417882274022`, "WB8 Intl Free")
sets handling to **2 days**. The window comes from the shipping service
`EconomyShippingFromOutsideUS`, whose transit estimate eBay renders directly in search
results, next to our thumbnail, beside a competitor's "arrives Sep 19".

Traffic for the 30 days to 2026-09-14, all 16 kits plus 2 untracked, as `analytics_report.py`
reported it: 1238 impressions, 22 views, 0 transactions.

**CORRECTED 2026-09-15, same day, by the session that pulled the Promoted Listings report:
that 1238 is the ORGANIC HALF ONLY. `analytics_report.py` does not count promoted
impressions at all.** The PL report adds **3219 ad impressions** over the identical window,
so real store exposure was about **4457 impressions, 12 ad clicks, 0 sales**. Every figure
in this section was drawn on roughly a quarter of the store's real exposure.

The correction strengthens the conclusion rather than weakening it: 4457 impressions
producing zero sales is a worse click problem than 1238 producing zero, not a better one.
The kits are now 44 to 61 days old, so the "cold start" explanation has expired either way.

Impressions are being delivered. The click is being lost at the moment the buyer compares
a 52 day estimate against 7, from an 81.8% feedback seller against 99.7%.

## 5. What the winners look like

Best selling listing at the head of each lane, by units per month:

| lane | winner | price | units/mo | ours |
|---|---|---|---|---|
| dive-light | masterlion88 "90000LMS ... 80M" | $19.95 | 9.9 | $39.99 |
| scuba-mesh | onestopproductz "Oceanic Mesh Backpack 82L" | $38.95 | 6.4 | $34.99 |
| adventure-drybag | skywaysinc "Dry Bag Roll Top" | $18.43 | 4.3 | $34.99 |
| beach-dry | eperfect2012 "2 Pcs Floating Phone Pouch" | $11.99 | 3.9 | $23.99 |
| snorkel-care | getwetstore "GearAid Sea Drops" | $15.90 | 3.1 | $23.95 |
| fishing-tool | beyondbraid "Beyond Fishing 5-Pc Kit" | $24.99 | 3.1 | $24.99 |

Two patterns, both against the store's founding strategy:

1. **The winners are mostly single products, not curated bundles.** The one genuine
   multi-item kit that ranks, a 14 piece cruise set, does 0.49 units a month.
2. **The winners are branded.** GearAid, Oceanic, Aegend, VEVOR, Beyond Braid, Scuba
   Choice. A generic bundle competes on price alone, and we are above the lane median in
   8 of 16 lanes.

Worth stating plainly because it is uncomfortable: the dive-light lane leader sells
"90000LMS" at half our price and outsells everything by 3 to 1. That is precisely the fake
lumen claim our listing's moat is honesty against. Honesty is not being rewarded in that
lane at this price gap. The answer is not to start overclaiming, on this account least of
all. It is to stop paying a price premium for a virtue the lane does not pay for.

## 6. The number that decides everything

Using each lane's BEST performing competitor as our ceiling, and the corrected fee model
with current promoted rates:

| | units/mo | net/mo |
|---|---|---|
| if we became the #1 selling listing in all 16 lanes | 37.4 | **$313** |
| at the median of the cohort that sells at all | ~7 | **~$63** |

Five of the 16 lanes are dead on measurement: family-bundle and surf-changing-mat had zero
sellers in the sample, pool-swim 4%, kids-snorkel 7%, kayak-deck 12%.

**The current catalogue cannot produce a business at perfect execution.** Every hour spent
optimising titles, aspects, videos and promoted bids inside these 16 lanes is competing for
a share of $313 a month. This is the finding that should govern what gets automated.

## 7. What is worth automating, and the honest multiple

The constraint is not operational throughput. The store already out-tools its competitors
per listing. The constraint is **lane selection**, and that is exactly what just became
automatable.

**1. Demand screening at scale. This is the real 10x.**
`competitor_inputs.py` costs 1 search plus N item details per lane. At 25 samples that is
26 calls, against a 5000 per day Browse quota, so **192 lanes per day**. Careful manual
Terapeak work is 3 to 5 lanes a day. That is a **40x to 60x** multiple, and it screens on
the metric that was previously unavailable without a browser: the share of ranked listings
that have ever sold, and the lane's best units per month. The 16 current lanes were each
chosen from a Terapeak window one at a time, and 5 of them are dead. That error rate is
what this removes.

**2. A repricer, which is the one thing the market's best operators actually run.**
The selling cohort's median price is $24.63; the never-sold cohort's is $35.00; ours sits
with the second group. `verify.py` already computes the margin table and `list.fees_model()`
already refuses to guess a fee rate, so a loop that tracks each lane's median against the
existing floors is a small script, not a project. Note it must respect the rehab velocity
cap, which makes it a weekly job, not a daily one.

**3. Nothing else on this list.** Title tokens, aspect coverage, gallery counts, video and
promoted bid all measured flat or inverse against sales. They are already better on our
listings than on the listings that outsell us.

### What automation cannot fix

- **Delivery estimate.** 52 days against a 7 day market is a fulfillment model difference,
  not a tooling gap. It is fixable only by changing shipping service or stocking, and a
  faster service we cannot actually meet buys a late shipment defect on an account at 81.8%.
- **Seller standing.** Top rated status is the single strongest separator at 5.5x and is
  earned over time, not scripted.
- **Listing age.** 4.6x, and the only input that buys it is having listed earlier.
- **AliExpress carting.** Still browser-only, unchanged.

## 8. Operational findings surfaced while measuring

**ALL THREE WERE CLOSED ON master THE SAME DAY** by a parallel session (PR #5). They are kept
here as the record of what this measurement run saw, not as open items. The first one's CAUSE
was identified by that session and it is more important than the symptom: see the note under
item 1.

Three, all independent of the research:

1. **The promoted bid A/B is dead and its readout is void.** All five test arm listings
   read a live bid of 12.0% against a registry of 25.0%. `verify.py` flags 5 DRIFT rows.
   Nothing in this repo wrote those changes. This is the same silent reversion already
   documented for the neck fan, now on a second target, which makes it a pattern rather
   than an incident. The experiment due to read out on 2026-09-02 never ran a test arm for
   an unknown part of its window. Given section 3, do not restart it.
   **CAUSE FOUND by the parallel session, and it is bigger than the A/B:** the adIds were
   UNCHANGED, so a bid was edited in place rather than an ad re-enrolled; the campaign is
   `adRateStrategy: FIXED` so eBay did no dynamic re-bidding; and no script here did it (both
   bid paths call `sync_registry`, which never ran). The owner believes a SECOND AGENT has
   write access to this store. **So the lesson is not about promoted bids: something outside
   this repo writes to the store and does not write back to listings.json.** The same visit
   also rewrote the dive-light title in item 2. The A/B is now closed as INCONCLUSIVE and all
   17 ads read a uniform 12%.
2. **dive-light-kit's title drifted.** Registry says "Scuba Diving Flashlight Kit IP68 100M
   Rechargeable Dive Torch + Safety Strobe"; live reads "Underwater Scuba Diving Flashlight
   IP68 100M Waterproof Dive Torch + LED Strobe". Trading GetItem is authoritative, so live
   wins and the registry needs syncing.
3. **Browse reports our feedback percentage as 81.8% today.** CLAUDE.md records 83.3% as of
   2026-08-02 and ~15 files still quote 85.7%. **Do NOT read this as a measured drift.** The
   Browse `seller.feedbackPercentage` field and whatever produced 83.3% may not share a
   denominator (neither 83.3% nor 81.8% is an integer fraction of 23), so comparing them is
   not sound. What IS sound is the cross-seller comparison in the store-level section below,
   because all 61 stores there are read from the same Browse field.

---

# Store-level follow-up, same day

`seller_profile.py` answers the question the listing-level work could not: what do the
STORES that sell have in common, and where does wavebreak8 sit. It samples each seller's
OWN catalogue (Sporting Goods, cat 888) rather than only the listings that landed in our
lanes, scores each store on the share of its sampled listings that have ever sold, and
compares the top third against the bottom third. wavebreak8 is measured through the exact
same path.

**Scope, and it is narrower than the question usually asked.** The census is 690 sellers
from 16 lanes in water sports and adjacent; catalogue samples are drawn from cat 888. This
is evidence about **sporting goods sellers on eBay US**, not about successful eBay stores
in general. The catalogue sample is Best Match inside each store, so absolute levels are
flattered, identically for every store including ours, so the comparison holds.

## What separates the top third from the bottom third

60 competitor stores, 10 listings sampled each.

| store-level input | top third | bottom third | wavebreak8 |
|---|---|---|---|
| listings that ever sold | 90% | 20% | **0%** |
| catalogue size (cat 888) | 1,534 | 350 | **15** |
| lifetime feedback count | 6,284 | 1,198 | **23** |
| median listing age | 124d | 41d | 50d |
| branded, not generic | 55% | 0% | 10% |
| median price | $43.12 | $35.70 | $34.99 |

Everything that separates is **accumulated**: catalogue, feedback history, listing age.
None of it is crafted per listing.

Note the price row against the listing-level finding in section 3 above, which said the
listings that sell are CHEAPER ($24.63 vs $35.00). Both are true and they are not in
conflict. **Within a lane, the listings that sell sit at or below the lane median. Across
a store, the operations that work carry higher price points.** Being expensive relative to
your own lane is what loses; selling cheap products as a business model is a different and
worse problem.

## What does not separate, and is therefore not a lever

Identical across both thirds, and we already match every one of them: promoted listings
(100%), returns accepted (100%), item specifics (14 vs 14), gallery images (8 vs 7),
revisions per month (3.45 vs 3.38), top rated flag (0% vs 0%).

The top-rated row contradicts the 5.5x separation measured at listing level in section 3.
Ten-listing store samples are underpowered for a rare flag, so treat neither number as
settled. What survives both readings is that top-rated status is not something a script
produces.

## Where we actually stand, against the whole distribution

This is the part that matters, and it is worse than "below average".

| input | ours | market min | market median | market max | competitors worse than us |
|---|---|---|---|---|---|
| delivery estimate | 51d | 3d | 5.25d | 37d | **0 of 60** |
| feedback percent | 81.8% | 98.1% | 99.7% | 100% | **0 of 60** |
| lifetime feedback count | 23 | 64 | 1,681 | 152,503 | **0 of 60** |
| catalogue size | 15 | 14 | 535 | 18,009 | 1 of 60 |

**On three of the four we are outside the entire observed distribution of surviving
sellers, not at the bottom of it.** Not one of 60 competitor stores has feedback below
98.1%. Not one is slower than 37 days.

## Delivery: a band, not a gradient

| delivery band | stores | median share of listings that ever sold |
|---|---|---|
| 0 to 5 days | 26 | 55% |
| 5 to 10 days | 26 | 65% |
| 10 to 20 days | 6 | 65% |
| 20 to 40 days | 2 | 20% |
| 40+ days | 0 | wavebreak8 sits here alone, at 51 |

Anything inside 20 days performs the same. Past 20 it falls off. **So the target is not
3 day delivery, which we cannot reach. It is getting under roughly 20 days**, which is a
different and much cheaper problem than matching a US warehouse.

## Being outside the US is not the disqualifier

9 of the 60 stores are mostly non-US and they are not dead: median 40% of listings ever
sold, against 70% for the US stores. Lower, and a real business.

| store | sold share | delivery | catalogue | feedback |
|---|---|---|---|---|
| cozyhomeshop | 90% | 19d | 1,702 | 412 |
| nourhurshid | 70% | 16d | 2,974 | 2,847 |
| mederice_28 | 60% | 13d | 2,101 | 138 |
| wasith_stores | 50% | 7d | 989 | 283 |
| gardensupplies_online17 | 40% | 14d | 1,294 | 16,149 |
| etermaesuly | 30% | 37d | 7,484 | 1,769 |
| dvdv01 | 30% | 13d | 586 | 2,676 |
| svish_store | 10% | 7d | 1,034 | 391 |
| leosportry | 10% | 26d | 5,972 | 1,343 |

The successful ones ship in 13 to 19 days and carry 586 to 2,974 listings. The two slowest,
at 26 and 37 days, are the two weakest. With n=9 that is suggestive rather than
established, but **none of the nine is anywhere near 51 days**, and every one of them clears
98% feedback.

**So the model is viable from Israel. The current configuration of it is not.** The three
things that put us outside the distribution are delivery time, feedback percent and
catalogue size, and none of the three is a listing-craft problem.

## A defect worth recording about this script

The first version inferred our standing from the sign of (top third minus bottom third).
Where the two thirds agree, that sign is noise, and it printed "at or above the top third"
for a store writing 1,464 character descriptions against a market writing 7,900. Fixed: a
spread under 15% is reported as NOT A SEPARATOR and no standing is claimed. **A comparison
that manufactures a direction out of noise is the same failure class as the aspect audit
manufacturing false positives from category-specific names.**

---

# Reconciling this with the Promoted Listings finding (2026-09-15)

A parallel session pulled the first ad performance report this store has ever run and
landed a competing explanation for the same zero-click problem. Both sets of numbers are
real and they operate at different levels. The reconciliation matters, because acting on
the wrong one is expensive.

**What the PL report shows:** over 2026-08-15 to 09-14, 3219 ad impressions and 12 clicks.
The split is the finding: pro-dive took **11 clicks on 576 ad impressions (1.91%)** and the
**other 15 kits took 1 click on 2643 (0.04%)**. A factor of 50, inside one store.

**What this research shows:** the store sits outside the entire observed distribution of 60
surviving competitors on delivery estimate (51 days against a market maximum of 37) and on
feedback percentage (81.8% against a market minimum of 98.1%).

## The test that separates them

**Delivery estimate and feedback percentage are STORE-LEVEL CONSTANTS. pro-dive carries the
same 51 day estimate and the same 81.8% badge as the 15 kits that do not click, and it
clicks 50 times better.** So neither can explain the internal spread. Whatever separates
pro-dive from the rest is a per-listing property, and the parallel session's candidate, the
composed banner at gallery position 0, is exactly that shape.

The inverse also holds. The image hypothesis explains the spread WITHIN the store. It does
not explain why the store as a whole sits outside the market's range, because every one of
the 60 competitors runs its own images and none of them is at 51 days or 81.8%.

## So the two findings are not rivals, they are stacked

1. **Per listing**, the primary image plausibly decides whether an impression becomes a
   click. Testable now, cheaply, and the test is already built and waiting on a permission.
2. **Per store**, delivery time and feedback percentage decide whether the store competes
   at all. pro-dive's 1.91% ad CTR is a respectable number that still produced zero sales
   in this window, which is what a click-then-leave pattern looks like.

Fixing only the images would move the store from "nobody clicks" to "people click and then
see a November delivery date". Fixing only delivery would leave 15 of 16 listings still
unclicked. The image work is cheaper and faster, so doing it first is right; it is not a
substitute for the other.

**One number to stop quoting.** Any traffic conclusion in this repo drawn before 2026-09-15
used `analytics_report.py` alone and therefore saw about a quarter of real exposure. That
includes the impression figures in section 5 of this document, corrected in place, and the
lane baselines in `product data/promoted_bid_ab.json`.
