# processes: the movements

Seven verbs. Only movements that actually run. This shelf is deliberately short: the repo has 106
scripts and seven things it does.

| Verb | Card | Universe |
|---|---|---|
| authenticate | [auth.md](auth.md) | live |
| publish a kit | [publish-kit.md](publish-kit.md) | live |
| verify drift | [verify-drift.md](verify-drift.md) | live |
| enrol in promo | [enroll-promo.md](enroll-promo.md) | live |
| attach video | [attach-video.md](attach-video.md) | live |
| fulfil an order | [fulfil-order.md](fulfil-order.md) | live |
| growth send | [growth-send.md](growth-send.md) | part live, part ghost |

Seven rather than the usual five or six, and the seventh is honest rather than tidy: `growth-send`
is half ghost and the card says which half.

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
