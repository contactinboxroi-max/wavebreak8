# The two lane spec sets disagree. Measured 2026-09-22, and the size of it is the finding.

`ctr_scout.py` and `competitor_scout.py` each carry a dict of the SAME 16 lanes under the
SAME keys, and both are read as "our lane". They are not the same lanes. `competitor_scout`
says its specs were "carried over verbatim from ctr_scout.py"; that comment was false when
measured and has been corrected.

Run it yourself: `python lane_spec_diff.py <out.json>`. Read-only, both sets through one
code path, about 3 minutes.

## What was measured

Every shared lane searched under BOTH specs, identical fetch and identical title filter.
Overlap is the share of kept itemIds the two sets have in common (intersection over union).

**MEDIAN OVERLAP IS 22.5%.** Four lanes agree, four disagree almost totally, nine sit between.

| lane | competitor_scout | ctr_scout | overlap |
|---|---|---|---|
| dive-nav-kit | 14 / med $48.72 | 14 / med $48.72 | 100% |
| scuba-mesh-gear-bag-kit | 289 / $40.62 | 289 / $40.62 | 100% |
| dive-light-kit | 460 / $27.12 | 459 / $28.97 | 94.2% |
| fishing-pliers | 1181 / $19.16 | 1177 / $19.16 | 92.2% |
| ski-snowboard-travel-kit | 271 / $55.90 | 347 / $51.29 | 54.5% |
| kids-snorkel-set | 11 / $42.48 | 22 / $39.08 | 50.0% |
| pro-dive-kit | 365 / $42.54 | 205 / $42.52 | 27.8% |
| fishing-tool-kit | 124 / $35.00 | 378 / $34.99 | 26.2% |
| kayak-deck-bag-kit | 36 / $28.27 | 14 / $28.82 | 22.5% |
| family-bundle | 277 / $24.95 | 13 / $20.69 | 22.2% |
| swim-buoy-kit | 70 / $38.70 | 25 / $27.49 | 17.9% |
| adventure-drybag-kit | 925 / $26.71 | 955 / $19.37 | 15.1% |
| pool-swim-kit | 112 / $24.56 | 72 / $24.56 | 10.7% |
| beach-dry-set-v4 | 89 / $24.98 | 119 / $22.59 | 8.4% |
| surf-changing-mat-kit | 5 / $22.45 | 57 / $35.34 | 6.9% |
| snorkel-care-kit | 122 / $39.99 | 104 / $20.99 | 1.3% |
| cruise-kit | 84 / $28.32 | 9 / $29.99 | **0.0%** |

## Why this matters more than a tidy-up

**cruise-kit shares ZERO listings between the two reads.** Not a few. None. One tool sees 84
competitors, the other sees 9, and they have no listing in common. Any statement about that
lane is a statement about which file you happened to open.

**The median moves enough to flip a pricing conclusion.** snorkel-care reads $39.99 or $20.99
depending on the file, nearly 2x. We ask $23.95. So the same listing is either comfortably
under the lane or well over it. adventure-drybag is $26.71 or $19.37, same problem.

**It silently corrupted a report on 2026-09-22.** `ctr_scout --all` was run and cruise-kit was
reported to the owner as "lane size 9, we are not shown in it", read as a near-empty lane.
The wider spec says 84. The report was not wrong about what it measured; it was wrong about
what it was measuring.

## The mechanism, and it is not symmetrical

The `cat` filter is the main cause and **it is wrong in both directions**, so neither file is
uniformly the better one:

- **cruise-kit**: ctr_scout pins `cat=93839` and gets 9. competitor_scout uses no category and
  finds 84 listings genuinely titled "Cruise Essentials Kit". Real competitors file under
  other leaves, so the category filter DISCARDS the lane. competitor_scout is right here.
- **surf-changing-mat-kit**: the reverse. competitor_scout pins `cat=87089` and gets 5,
  ctr_scout uses no category and gets 57. ctr_scout is right here.

Query wording and `must_not` cause the rest. competitor_scout's snorkel-care `must` accepts
"cleaner" and "care", which admits a different product set than ctr_scout's anti-fog terms.

## What has NOT been decided

**Which set to keep.** The answer is per-lane, not per-file, so it cannot be settled by
picking a winner. The shape of a fix: ONE spec set, each lane's `cat` justified by a measured
read rather than inherited, and a check that fails when two files define the same lane key
differently. Until then, no lane number should be quoted without naming which script produced
it.

**Nothing has been merged.** `product data/lane_screen.json` was measured against the
competitor_scout specs, so swapping them silently would invalidate that record.
