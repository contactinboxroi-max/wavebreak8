# Evidence: which writes work from a cloud session

Read only when a `--commit` is denied, or a write uses an endpoint not yet proven from a cloud session.

<!-- Split out of docs/rules.md on 2026-09-24 (efficiency item 1, owner go), VERBATIM. Lines keep their original indentation: a line that starts inside a list belonged to the rule named in the note above it. docs/rules.md was itself moved verbatim out of the root CLAUDE.md the same day. -->

<!-- docs/rules.md lines 82-150 -->
Part of the EXPANDED AUTONOMY rule in `every-write.md`:
  **CONDITIONAL ON THE DEVICE ACTUALLY HAVING THE MEANS TO EXECUTE, AND THE BLOCKER NOW DIFFERS
  PER ACTION (updated 2026-08-05, the old blanket "no credentials, no browser" is out of date).**
  - **CREDENTIALS WORK IN A CLOUD SESSION NOW.** The 2026-08-04 note said this session had none.
    It has them via `EBAY_..._B64` (see the cloud-session section). `store_status.py` runs green
    against live production from here.
  - **A LIVE `--commit` NOW RUNS FROM A CLOUD SESSION. Re-tested and PASSED 2026-08-12, after the
    settings change; this REVERSES the "SETTLED 2026-08-05, the answer is no" note above it.**
    That earlier note was correct when written and is now obsolete: it predated commit
    **045591b**, which added `permissions.allow = ["Bash"]` plus an `autoMode.allow` prose entry
    naming this repo's `--commit` scripts as owner-authorized. The note itself said the fix was the
    owner's and was "add a Bash permission rule in settings". The owner did exactly that, so the
    retest was warranted rather than a re-litigation.
    THE TEST, deliberately the smallest real write available: adventure-drybag-kit 158121294734
    promoted bid **12% -> 13% -> 12%**, a listing excluded from BOTH A/B arms so it cannot pollute
    the ~2026-09-02 readout, on the targeted `bulk_update_ads_bid_by_listing_id` endpoint so there
    was no full-replace risk to aspects or videoIds.
    RESULT: `apply_bids(token, listings, 13.0, commit=True, keys=["adventure-drybag-kit"])` POSTed
    **200**, per-listing statusCode 200, GET-VERIFY read **13.0 match=True**, and `sync_registry`
    wrote promotedPct 0.12 -> 0.13. **No classifier denial at any point.** Reverted in the same
    session via the documented `python promoted_bid_ab.py --pull --commit`: POST 200, GET-VERIFY
    **12.0 match=True**, registry back to 0.12. Confirmed clean four ways afterwards: an
    INDEPENDENT ad GET (bid 12.0, adId 4301761503014 unchanged, campaign still 17 ads),
    `check_pulled()` printing **OK** rather than STRANDED, `verify.py` **IN SYNC**, and
    `listings.json` round-tripping to a byte-identical file (`git diff` empty). The only residue is
    `product data/promoted_bid_ab.json`'s `lastAction`, which nothing reads.
    **WHAT THIS DOES NOT ESTABLISH, AND BE STRICT ABOUT IT.** (1) The two settings pieces landed in
    ONE commit and only one write was attempted, so which of them unblocked it is UNKNOWN. Do not
    claim either alone is sufficient. (2) One 200 on a single-field bid endpoint is not evidence
    about a full-replace PUT to an inventory item or group, nor about publish/republish. Expect to
    find out per endpoint, and keep every dry-run-first habit. (3) The permission changed; **the
    guardrails did not.** Per-action confirm, the rehab velocity cap, and the margin floors all
    still bind exactly as written above. A capability is not an authorization.
    **THE DOCUMENTED AD-GET LAG DID NOT APPEAR HERE, AND THAT IS NOT EVIDENCE IT IS GONE.** Both
    reads agreed with the write immediately. The 2026-08-03 lag was observed on a 5-listing write;
    this was one listing. Leave the FLAKY re-query handling in `verify.py` and
    `promoted_bid_ab.py` alone.
  - **THE NETWORK AND TOKEN WERE NEVER THE BLOCKER, WHICH IS WHY A SETTINGS CHANGE COULD FIX IT.**
    Write VERBS always reached eBay from here. Two probes, both deliberately invalid so neither
    could change anything: `PUT /sell/inventory/v1/offer/999999999999` -> **404 errorId 25710
    API_INVENTORY**, and `POST /sell/negotiation/v1/send_offer_to_interested_buyers` with a fake
    listingId -> **400 errorId 150009 "Invalid value for listingId"**. That second one is the
    load-bearing result: a FIELD-LEVEL validation error only comes back AFTER authorization (same
    reasoning this file already used to prove the Negotiation send was authorized). So the token
    mints, PUT and POST traverse the proxy, and eBay's application layer answers. The blocker was
    LOCAL HARNESS POLICY, and it was removed by editing local harness policy.
    **KEEP THE METHODOLOGICAL LESSON, IT SURVIVED THE REVERSAL INTACT: a passing probe does NOT
    predict a real write.** Probes stayed green through the entire period the real write was
    denied, because what the classifier gated was an EFFECTIVE change, not an HTTP method. The only
    proof a write lands is a real write landing.
  - **CONSEQUENCE: a cloud session can now run the whole loop, read through commit.** Scout the
    active side, resolve a category, compose gallery and video, build the copy and the registry
    entries, dry-run every apply script, AND run the `--commit`. The work no longer has to be
    handed to the Windows box at the write boundary. **What did NOT change is that every commit
    still needs its per-action confirm and still obeys the velocity limits** (one listing at a time;
    new listings at most the charter's `new_listings_per_day`, 5, published one at a time; the
    per-class daily caps and the store-wide cap of 18 in `autonomy.py`). Show the specifics,
    wait for the go, then run it. If a `--commit` IS ever denied again, report the exact denial
    text and stop; do not look for another route.
  - **eBay-API actions are therefore reachable from here END TO END** (publish/republish, promoted
    and volume-pricing changes, titles, aspects, video attach, buyer message replies via
    `AddMemberMessageRTQ`), subject to the per-endpoint caveat above.
    **TWO endpoints are now proven from a cloud session, not one.** (1) the promoted bid endpoint
    `bulk_update_ads_bid_by_listing_id`, and (2) a **FULL-REPLACE PUT to an inventory item**, via
    `title_apply.py scuba --commit` on 2026-08-16 (PUT 200, Trading GetItem confirmed the new
    title on the LISTING, ad 4303306508014 unchanged at 25%, campaign still 17, video_audit still
    15/16, verify.py IN SYNC). That second one matters more than the first: it is a full replace,
    the shape that can silently drop fields. **The `video_guard` FIRED on it and injected
    a7d5864a19f0a62aae31608fffffd82f**, and the video survived. Since proven from a cloud session as
    well: a PUT to an inventory item GROUP and publish (mop-holder-6-colors went live as group
    158370028128 on 2026-09-30, and `products.py build --commit` has published from cloud sessions
    since). Republish is still unproven from here. Treat the first commit on it, and on any other
    endpoint not yet exercised, as unproven and dry-run it.

<!-- docs/rules.md lines 156-157 -->
  Claude states the blocker per action rather than silently falling back to the old owner-runs-it
  pattern.
