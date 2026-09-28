# processes: the movements

Eight verbs. Only movements that actually run. This shelf is deliberately short: the repo has 173
tracked root scripts (re-counted 2026-09-22) and eight things it does.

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

## The ghost branch, and the half of it that was retracted

Built 2026-08-16, when the root `CLAUDE.md` said the owner worked from an iPad and a phone and the
"Windows box" the prose assumes throughout was not in use. That ghosted a working, tested,
desktop-only branch of this repo. **RETRACTED IN PART ON 2026-09-17: the owner has a computer with
supplier access and works from a desktop.** Read `ghost` as "unproven for this owner", not
"impossible", and check the root `CLAUDE.md` environment section before refusing anything.

| Was ghost | Status on 2026-09-22 |
|---|---|
| `supplier_check.py --backend local` | **LIVE PATH, PROVEN.** A 38-product audit ran from the desktop, signed in, on 2026-09-21, and `--selftest` exits 0 on this backend and on the stub. It imports `scrape.py`, which is why it needs the desktop. |
| `suppliers.py` / `--live` | **LIVE PATH FROM ANY SESSION, added 2026-09-23.** Product-level dead/alive through the AliExpress API, calibrated against the three parts the rendered audit had already found dead. Offline mode reads the last recorded run; `store_status.py` prints its one line. Cannot see the option we buy, a redirect, or price. |
| `scrape.py`, `pipeline.py` | Run from the desktop (Playwright, `scrape.py:49`). From a CLOUD session the wall is a CAPTCHA on a datacenter IP, not a broken connection; `scrape.has_captcha` detects it, so a check reports UNREADABLE rather than a verdict. |
| `supplier_check.py --backend browserless` | Still DECLINED by the owner on 2026-08-16, and NOT reopened: a hosted browser has the same datacenter-IP problem. Do not propose it. |
| `dashboard.py`, `Start Dashboard.bat`, `firebase/`, `notifications_setup.py` | Still unproven. Binds `127.0.0.1:8000` (`dashboard.py:318`) and nothing here has ever asked for it. |
| `inventory.json` | Still vestigial: one reader, see its card. |

**Before recommending an action, ask which machine it needs.** eBay-API and repo work runs from a
cloud session; a rendered supplier page, a cart, Terapeak and the seller-standards dashboard need
the desktop. The repo's prose will happily send you the wrong way, and it has done so in both
directions.

What also survives: `supplier_check.py --checklist` prints a manual sheet that works from a phone,
and blast-radius ordering means the top four taps cover most of the kits.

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

**The 12 single-product builders were DELETED 2026-09-28 (owner "yes"); they are in git history.**
`remote_organizer_apply.py`, `mop_holder_apply.py`, `curtain_lights_apply.py`,
`fuse_kit_300_apply.py`, `car_seat_gap_filler_apply.py`, `door_draft_stopper_apply.py`,
`manicure_set_apply.py`, `knife_sharpener_apply.py`, `tool_roll_apply.py`,
`windshield_wand_apply.py`, `bike_mirror_apply.py` and `nail_liner_apply.py` each built a live
single product whose file is now `product data/products/<key>.json`. Never restore one to run it:
7 of the 12 were behind their live listing (item details and photos added later by other tools),
so a `--stage` or `--commit` would put the first-publish copy back and delete those.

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
