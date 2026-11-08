# Rules: offers to watchers and feedback requests

Read `every-write.md` first. The margin floor's live value is in the charter (`offer_min_margin`).

<!-- Split out of docs/rules.md on 2026-09-24 (efficiency item 1, owner go), VERBATIM. Lines keep their original indentation: a line that starts inside a list belonged to the rule named in the note above it. docs/rules.md was itself moved verbatim out of the root CLAUDE.md the same day. -->

<!-- docs/rules.md lines 158-187 -->
- **EXCEPTION, added 2026-07-28 (owner-authorized): Claude MAY drive two growth sends** -
  send-offer-to-watchers (`watchers_prep.py`) and feedback requests (`feedback_prep.py`). These
  guardrails are ADDITIONAL to (not replaced by) the expansion above, and still govern only these
  two actions specifically. Guardrails, ALL required:
  1. **6% net-margin hard floor** (the charter's `offer_min_margin`; was 8%, lowered 2026-07-28 so
     pro-dive could take an 8% offer; 6% still blocks the depths that actually destroy a listing -
     see the pro-dive table in docs/marketing/growth_sop.md). Before any offer, compute
     post-discount net per variation tier with `watchers_prep.py`, which takes the fees from
     listings.json (`list.net_at_tax`) for a buyer at the charter's highest US tax. If ANY tier
     lands under the floor, DO NOT SEND. Say so and propose a shallower depth. eBay's own suggested
     discount is NOT trustworthy here: on 2026-07-28 the detector's "max 15%" on pro-dive computed
     to $0.67 net (1.4%) on the complete tier. Multi-variation listings discount EVERY tier, so
     check them all.
  2. **Per-action chat confirm.** Show item, depth, resulting buyer price per tier, and net+margin
     per tier. Wait for an explicit go. This is Claude's own baseline and does NOT generalize: one
     approval covers ONE send, never a standing pre-authorization for later ones.
  3. **Cadence.** Max 2-3 listings per day, never all at once. See the corrected reasoning in the
     CRITICAL rules above: this is a deliberate margin of caution on a SMALL account, not a cliff
     the account has been observed to punish. **For MEDIA specifically the ceiling is now 18/day
     (the catalogue size) because per-listing idempotency bounds the work; this 2-3 figure still
     governs anything that changes what a buyer PAYS or what the listing SAYS.**
  4. **Detector-sourced only.** Only listings the detector flagged as ripe. No freelancing a send
     because a listing "feels" slow.
  5. **ELIGIBILITY FIRST.** eBay Offers to Buyers does NOT support multi-variation listings
     (confirmed live 2026-07-28: pro-dive 8-var -> "Listings not eligible for offers";
     snorkel-care single-SKU -> "Eligible (1)"). Check eligibility BEFORE proposing a send or
     asking for any policy or permission change. On 2026-07-28 that check was skipped and a whole
     approval chain (CLAUDE.md amendment, margin-floor change, browser permission grant) got spent
     on a send eBay was never going to accept. watchers_prep.py now prints variation listings as
     BLOCKED. Also UNCHECK "Send automated offer" in the modal (ON by default, 7 days): it turns
     one approved send into a standing auto-offer rule, which a per-send confirm does NOT cover.
  If any guardrail cannot be evaluated (missing landed cost, unclear tier pricing), STOP and hand off.

**Superseded 2026-11-08 for the dial and the depth:** the GROWTH dial is auto, up to 5 a day, and the ceiling is the charter limit offer_max_pct (10%), owner chat 2026-11-08 (docs/owner-decisions.md). The 6% margin floor and the one-call-one-offer rule here still hold.
