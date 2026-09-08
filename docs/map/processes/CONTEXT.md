# processes: the movements

Eight verbs. Only movements that actually run. This shelf is deliberately short: the repo has 106
scripts and eight things it does.

| Verb | Card | Universe |
|---|---|---|
| authenticate | [auth.md](auth.md) | live |
| publish a kit | [publish-kit.md](publish-kit.md) | live |
| verify drift | [verify-drift.md](verify-drift.md) | live |
| enrol in promo | [enroll-promo.md](enroll-promo.md) | live |
| attach video | [attach-video.md](attach-video.md) | live |
| fulfil an order | [fulfil-order.md](fulfil-order.md) | live |
| growth send | [growth-send.md](growth-send.md) | part live, part ghost |
| inject cross-links | [crosslink.md](crosslink.md) | live |

Eight rather than the usual five or six, and the eighth is honest rather than tidy: `growth-send`
is half ghost and the card says which half. The cross-link routine earned its verb because it runs
every day on a schedule, not because it is complex.

## The ghost branch

A whole working, tested branch of this repo cannot run for this owner. It is not broken. The root
`CLAUDE.md` established on 2026-08-16 that the owner works from an iPad and a phone, and that the
"Windows box" the prose assumes throughout is not in use.

| Ghost | Why |
|---|---|
| `dashboard.py`, `Start Dashboard.bat` | binds `127.0.0.1:8000` (`dashboard.py:318`) and the `.bat` is Windows-only |
| `firebase/`, `notifications_setup.py` | the push-webhook dashboard behind it |
| `scrape.py`, `pipeline.py` | Playwright (`scrape.py:49`); chromium networking is broken in a cloud session and iOS cannot run it at all |
| `supplier_check.py --backend local` | imports `scrape.py`, so same blocker |
| `supplier_check.py --backend browserless` | works, but considered and DECLINED by the owner on 2026-08-16 |
| `inventory.json` | one vestigial reader, see its card |

**Do not propose any of these to the owner.** Before recommending an action, ask whether it needs a
desktop. The repo's prose will happily send you the wrong way.

What survives: `supplier_check.py --checklist` prints a manual sheet that works from a phone, and
blast-radius ordering means four taps cover 10 of the 16 kits.

## Leftover, not ghost

The `*_kit_apply.py`, `compose_*_images.py`, `*_images_apply.py` and `*_guarantee_apply.py` families
are one-shots that already ran. They are the only record of how a live listing was built. Superseded
versions (`beach_dry_kit_apply.py`, `_v2`, `_v3`, `family_bundle_apply.py`) correspond to ENDED
listings. Keep them; do not run them.

**The literal `*_kit_apply.py` glob misses some builders by name.**
`beach_dry_kit_v2_apply.py`, `beach_dry_kit_v3_apply.py`, `beach_dry_kit_v4_apply.py`,
`family_bundle_v2_apply.py` and `kids_snorkel_apply.py` do not end in `_kit_apply.py`, but they
are the same family: one-shot build records, read by nothing once the listing is live. v2/v3 and
`family_bundle_apply.py` correspond to ENDED listings; `beach_dry_kit_v4_apply.py` and
`kids_snorkel_apply.py` built LIVE listings. Either way, keep them, do not run them, and never
copy one as the starting point for a new kit (that is what `_templates/` is for).

**Other ran-once and parked root scripts, named so they are not mistaken for live tools.** Several
are one-shot helpers that already did their job; a few are parked because the owner never took the
follow-on step they were built for.

| Script | What it is | State |
|---|---|---|
| `migrate_all.py`, `apply_policies.py`, `policies.py` | migrated pre-rehab listings into the Inventory API and stamped policies. Path-1 era. | ran, do not re-run |
| `bundle.py` | merged scraped products into a kit spec. Superseded by `_templates/kit.json` + the per-kit builders. | ran, do not re-run |
| `seo_enrich_aspects.py` | backfilled missing item specifics. Superseded by `audit_specifics.py` + `aspects_apply.py`. | ran, do not re-run |
| `beach4_gallery_revise.py`, `pro_complete_repricesharpen.py` | one-off live revises (beach v4 gallery badge; pro-dive complete reprice + group copy). The only record of those changes. | ran, keep as record |
| `restock_sunglasses.py` | restocked two sunglasses variants. Sunglasses is untracked; re-run only if a variant stocks out and the supplier still carries it. | ran, re-run conditionally |
| `inspect_hero.py` | read-only dump of the hero listing structure, used to plan the Pro Dive upgrade. | ran, reusable read |
| `handling_time_apply.py` | set dispatch time on the shared fulfillment policy. | ran, re-run if policy changes |
| `analytics_scope_grant.py`, `marketing_scope_grant.py` | owner-run OAuth re-consent helpers that added a scope to the token. | ran, re-run only after a token re-mint |
| `best_offer_apply.py` | enables Best Offer on single-SKU listings. | parked (never documented as applied) |
| `marketing_pins.py`, `marketing_pins_post.py` | off-eBay Pinterest pin specs + API push. The prep ran (docs/marketing/pinterest_pins.md); the push needs an owner-connected account. | prep ran, push parked |
| `_compedge.py` | throwaway Browse-API competitive price scan, quietly used for lane scouting (see the Browse note in the root `CLAUDE.md`). | live read, no card |

The distinction matters the same way the universe field does: a ran-once script and a live tool can
sit side by side and look identical. The table above is the reason each of these is not in a card.
