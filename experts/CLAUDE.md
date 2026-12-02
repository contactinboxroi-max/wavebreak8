# experts: four ways of knowing, applied to any brand

This folder makes one decision well: **what short film to make next, and why it should travel.**
It holds method, not facts. Facts about a brand live in `brands/<brand>/`; facts about a product live in
its product record. The method never names a brand, a product or a platform's current numbers.

## Where things live
| Layer | Path | Changes |
|---|---|---|
| The bets every craft is checked against (copy, marketing, brand, product, content, social, production) | `00_bets/METHOD.md`; evidence `../docs/best-bets-research-2026-11-21.md` | when a bet is won or lost |
| The flow: a piece's six stages, and how the four lenses combine in stage 1 | `CONTEXT.md` | rarely |
| Method: who it is for | `01_audience/METHOD.md` | rarely |
| Method: what is true | `02_product/METHOD.md` | rarely |
| Method: why it spreads | `03_virality/METHOD.md` | rarely |
| Method: where it runs | `04_platforms/METHOD.md` | rarely |
| A brand's knowledge | `brands/<brand>/` (copy `_templates/brand/`); its standing on each bet: `brands/<brand>/bets.md` | every week |
| A batch of ideas awaiting a yes | `brands/<brand>/briefs/` | every batch |
| One piece (film or still), its six stage files | `brands/<brand>/pieces/<piece>/` (copy `_templates/piece/` with `python ../pieces.py new`) | every piece |

## Where to go
| Task | Read |
|---|---|
| Make or judge a film or still | `CONTEXT.md` (its six stages), then the brand folder |
| Learn or refresh a brand's audience, product, evidence | that layer's `METHOD.md`, then write into the brand folder |
| Start a new brand | first what other brands validated, in `brands/<brand>/carried-over.md` (root `CLAUDE.md`: never learn the same thing twice); then copy `_templates/brand/` to `brands/<brand>/` and fill it by the four methods |

## Laws
- Method is abstract; a brand file that states a fact names its source and date.
- One home per fact: brand files point to records that already exist rather than copying them.
- No film is made before its brief has the owner's yes.
- Nothing here predicts views. Posted numbers judge; the method only stops weak ideas early.
