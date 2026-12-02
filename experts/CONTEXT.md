# The flow: one piece, from idea to post, in six stages

A piece is one film or one still for a brand account (steps 3a and 3b of the account loop, `../social/CLAUDE.md`).
It lives in its own folder, `brands/<b>/pieces/<piece>/`, and moves through six stages, one numbered file each. Each
stage reads the file before it and leaves its own; nothing moves on until its file is done. The filesystem is the
status: `python ../pieces.py` shows where every piece stands; `python ../pieces.py new <brand> <piece>` copies the
blank files from `_templates/piece/`. Built 2026-11-22 (owner "Yes") where Jake Van Clief's method (each stage's
output is the next one's input) and Kem's (a check decides, in code) meet.

## How abstract this stays
- The stages name no brand, product, tool, format or platform number: a film and a still pass the same six.
- What passes a stage is the brand's own facts: its audience, evidence, lost shapes and the owner's words. A stage
  file points to them and never copies them.
- Code checks form, never taste: the file is there and filled, and a cut uses only the shots stage 3 passed. Taste
  is the owner's eye and the posted numbers.
- A specific rule (a shot that failed, a shape that won) is written only after it failed or won with the owner, and
  in the brand's folder (`brands/<b>/evidence.md`, "Shapes lost"), not here.

## The stages
| # | File | The question it answers | Reads | Done when (checked by `pieces.py`) | Human check |
|---|---|---|---|---|---|
| 1 | `1-idea.md` | Why should this travel, and to whom? | the four lenses below; the batch's brief; `brands/<b>/carried-over.md`; `python ../research.py for films` and `for audience` | the candidate, a proven reference with its numbers (or "New idea" and why), research lines with sources (from 2026-11-23 naming a `research/findings/` file), the owner's go quoted and dated | the owner's go, before credits are spent |
| 2 | `2-chain.md` | What does the viewer ask at each beat? | `1-idea.md`; `03_virality/METHOD.md` | three beats or more, each with what is shown, what it answers, what it leaves open; joke, hook, payoff and the moved reference read off it | read aloud: no beat without an open question, one question grows before it is answered, the last beat lands on the product |
| 3 | `3-shots.md` | Is every picture true to the product and to the brand's lessons? | `2-chain.md`; the product record; `brands/<b>/evidence.md` | every shot with its file, what it was set beside, what was seen; the tools refuse a cut using a file not listed | each picture beside the real product photo, read frame by frame |
| 4 | `4-cut.md` | Does the made piece pass the tool's check? | `3-shots.md` | written by the tool (`../brand/reels/machine.py`, `../brand/reels/stills.py`) when the cut passes its check; removed when it fails | none: the code decides |
| 5 | `5-check.md` | What was seen, and what is only guessed? | the cut and its frame sheets | a frame sheet named under "Seen"; "Guessed" filled | the owner watches the cut |
| 6 | `6-yes.md` | May this exact piece go out? | `5-check.md` | the owner's words, quoted and dated | it is the human check |

Posting (`../brand_post.py`) refuses a queued piece that has not passed all six. In a cloud run only the words are
checked, since footage is kept out of git. Pieces made before 2026-11-22 are listed in
`brands/<b>/pieces/before-stages.txt` and post as they are.

## Stage 1's four lenses, after `00_bets/METHOD.md` (in this order; an idea that fails one stops there)
| Order | Lens | The question | Reads |
|---|---|---|---|
| 1 | Audience | Who will feel "that's me" or "that's him", and whom will they send it to? | `01_audience/METHOD.md`, `brands/<b>/audience.md` |
| 2 | Product | What true thing about the product is the payoff? | `02_product/METHOD.md`, `brands/<b>/product.md` |
| 3 | Virality | Which proven shape carries it, and does it stop, hold, and get sent? | `03_virality/METHOD.md`, `brands/<b>/evidence.md` |
| 4 | Platform | Does it fit where it will run? | `04_platforms/METHOD.md`, `brands/<b>/results.md` |

A brief (`_templates/brief.md`, in `brands/<b>/briefs/`) holds one batch's reasoning and the owner's go to try it.
Each idea of the batch is its own piece folder, and its `1-idea.md` names the brief.

## After it posts
Its numbers go into `brands/<b>/results.md`. A shape that wins earns versions (new pieces); a shape that loses is
named in `brands/<b>/evidence.md`, "Shapes lost", with the owner's words if they gave them.

## Do not load
Other brands' folders (their lessons reach a piece through the brand's own `carried-over.md`, which IS read); other
pieces, unless the task is comparing them; the tools' code (the stage files name what the tools need).
