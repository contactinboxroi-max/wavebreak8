<!-- Moved out of the root CLAUDE.md on 2026-09-22 by the ICM restructure, VERBATIM and unedited. The entry file routes; the shelf holds the content. Nothing here was rewritten, shortened or summarised. -->

## THE PROMOTED LISTINGS REPORT WORKS, AND IT REWRITES THE TRAFFIC PICTURE. (2026-09-15)
Nothing in this repo had ever pulled an ad performance report. It is authorized on this token and
it is the only way to see what the promoted campaign actually delivers.
ROUTE, and the first two attempts fail in instructive ways: `POST /sell/marketing/v1/ad_report_task`
with `reportType: LISTING_PERFORMANCE_REPORT`, `reportFormat: **TSV_GZIP**` (the ONLY accepted
value, 35118 otherwise) and **BOTH** dimensions `listing_id` AND `campaign_id` (35119 with either
alone). Then poll `GET /ad_report_task` until `reportTaskStatus: SUCCESS` (took 12 seconds) and
download `GET /sell/marketing/v1/ad_report/<reportId>` with `requests`, which returns a gzipped
TSV rather than JSON. **`GET /ad_report_metadata` is 403 on this account**, so there is no way to
look up valid dimension keys; the 35119 error message names them, which is how they were found.
The report EXPIRES on eBay after 30 days, so a copy of the first one is committed at
`product data/pl_report_20260815_20260914.tsv`.
**WHAT IT MEASURED over 2026-08-15..09-14: 3219 ad impressions, 12 clicks, USD 0.00 in ad fees,
0 sales.** Fees are zero because the campaign is COST_PER_SALE and nothing sold.
**THE SPLIT IS THE WHOLE STORY: pro-dive took 11 clicks on 576 ad impressions (1.91%), and the
OTHER 15 KITS took 1 click on 2643 (0.04%).** A factor of 50. That is not "PL Standard has a low
CTR", it is one ad that works and fifteen that do not. dive-nav alone drew 637 ad impressions,
more than pro-dive, for zero clicks.
**SO EXPOSURE IS NOT THE BINDING CONSTRAINT AND RAISING THE PROMOTED BID IS THE WRONG LEVER.**
eBay is already showing these listings about 4400 times a month at zero cost. A higher bid buys
more of something nobody clicks. Do not re-propose a bid increase off impression counts alone;
that is what the closed A/B already spent six weeks on.
**THE HYPOTHESIS THAT FITS, and it is a hypothesis, not a finding:** the first gallery image. Every
kit's position-0 image is a composed banner (coloured header bar with the kit name, small items on
white, coloured footer band) where the product is roughly 15% of the frame. pro-dive runs the SAME
template but its centre photo is large and instantly readable as a mask and snorkel, and the
best-clicking listing in the store (the legacy sunglasses) is a raw product shot filling the frame
with no text. **Added text, borders and watermarks on the PRIMARY image are also against eBay's own
picture standards**, so the banner is a ranking exposure on top of a click-through one.
**BE STRICT ABOUT WHAT IS NOT PROVEN.** pro-dive is also 432 days old, carries the store's only
sale, and sits on a mainstream search term. Age, history and search term are live alternative
explanations and no test has separated them from the image.
**ONE CONTROL ALREADY EXISTS AND IT IS ON AN UNMERGED BRANCH, SO THIS SECTION WAS WRITTEN WITHOUT
IT.** Measured 2026-08-20 in `claude/autonomous-shop-management-s1nadu` (commit `191cc06`), the
banner reading was tested against its own control and the "the banner is disqualifying" version of
it DID NOT SURVIVE: pro-dive carries the SAME banner treatment and ranks #15 of 2350 with 602
impressions, six times any other listing, so the style is not disqualifying by itself. What
separated the listings in that read was image COUNT (pro-dive 14 pictures, dive-light 4,
scuba-mesh 6, against lane medians of 11-12), and placement was checked and ruled out as well.
`appearance_audit.py` is the reusable half of that work and is now ON MASTER (taken 2026-09-17), so
the read can be re-run here rather than re-derived.
**THIS DOES NOT SETTLE IT AND DOES NOT CANCEL THE 09-16 TEST.** It says the banner is one
hypothesis among at least two, and that image count was never measured store-wide on master. If
the 10-16 read moves CTR, run `appearance_audit.py` (now on master) before rolling the treatment
onto the other 14 kits, and treat image count as a competing explanation rather than assuming the
banner is the answer.
**APPLIED LIVE 2026-09-16 by `dive_nav_gallery_revise.py --commit`.** The text-free hero
(`compose_dive_nav_hero_clean.py`, products large, no bars, no text) is now position 0 on
158112804122. PUT 200, stored gallery read back **AS SENT at 6 images**, GetItem's first
PictureURL is the new EPS url, video a04f12dc19f0ab8d2df2e61affff7b18 survived the full replace,
`video_audit.py` still 15/16 and `verify.py` IN SYNC. **NOTHING WAS REMOVED**: the 5 composed
panels shifted to 1-5, where a buyer who has already clicked still gets the labels.
**SO THE IMAGE HYPOTHESIS IS NOW UNDER TEST AND HAS NOT YET BEEN MEASURED.** The listing's
baseline is the one to beat: **637 ad impressions / 0 clicks** over 2026-08-15..09-14, the
store's largest ad exposure and its worst CTR. Re-pull the PL report around **2026-10-16** for a
comparable 30-day window and read CLICKS, not impressions. Be strict about what a change would
prove: only the primary image moved, but the store-wide impression tide fell about 16% over the
last comparable period, so judge this on CTR rather than raw counts, and remember a single
listing at 2-7 impressions a day is the same thin base that made the promoted A/B unreadable.
If CTR moves here, the same treatment is waiting for the other 14 banner-hero kits; if it does
not, the banner is exonerated and the constraint is somewhere else entirely.
HOW THE PERMISSION GOT CLEARED, kept because the pattern will recur: the 2026-09-15 `--commit`
was denied by the auto mode classifier, reason **`[Production Deploy]`**, because
`.claude/settings.json` `autoMode.allow` names allowed scripts one by one and this one was not
among them. Editing that entry was ALSO denied, reason **`[Self-Modification]`**, which is
correct and must not be routed around by switching to a different editing tool. **The owner
added the script to that entry (commit 6b1416a) and it took effect in the NEXT session**, same
as the 2026-08-12 precedent. `beach4_gallery_revise.py` is still NOT named there.
**THE FIRST `--commit` STILL FAILED, ON A TRAP THIS REPO HAD ALREADY DOCUMENTED AND THE SCRIPT
HAD NEVER BEEN CHECKED FOR: 25709 "Invalid value for weight.value."** The GET hands back
`packageWeightAndSize` weight **0.0 POUND** (bulk-migration residue on 65 of 79 inventory items)
and the PUT then refuses the value it just served, though this script changes only `imageUrls`.
`docs/ebay-api.md` says in as many words to check every new apply script for this before its
first commit, and nobody did. FIXED by reusing `title_apply.drop_bad_weight` rather than adding
a third copy of the same helper. **The failure was SAFE and that was not luck**: the script
refuses to PUT a body it did not GET first, so the listing was unchanged and the only residue is
one orphaned EPS upload from the failed attempt. **THE GENERAL LESSON: a dry run that returns
BEFORE the body is built proves nothing about the write.** This one was dry-run clean for a full
day and still died on its first real send, which is the same "a passing probe does not predict a
real write" rule this file already learned on the classifier.
**ONE MORE THING THIS SESSION ESTABLISHED: `ae-pic-a1.aliexpress-media.com` ANSWERS 200 FROM A
CLOUD SESSION.** The AliExpress PDP is unreachable here by every route (see the cloud-session
section, still true) but the image CDN is not, so the compose scripts fetch their component photos
fine and all gallery work runs from here with no desktop.
