# research: the non-stop research machine

One job: keep asking the questions the business is weakest on, answer them from sources, and make
every answer change the file where that work is decided. Built 2026-11-22 (owner: "research like
there's no tomorrow. I want a non stop machine. integrate all the research into all other areas of
the business", then "I want to post the best possible content and Mark said it stems from the
research. I want to take as many shots at going viral"). The tool is `../research.py`.

## The loop (one run)
1. `python research.py next 3`: the most urgent open questions, spread so no area starves.
2. Answer one fully before the next: read the sources themselves (pages, posts with their numbers,
   official docs), not summaries of them. A film reference is a post with its views read off its
   own page, watched frame by frame where it matters (memory: study ads properly).
3. Write `findings/<date>-<question id>.md` from the template below.
4. Land it: for every area it touches, change that area's home file (`python research.py areas`)
   with a dated line that names the finding file, or propose the store action through
   `../tickets.py` (card), or put the decision to the owner (owner), or say why nothing (none).
5. Ask the next questions the answer opened (`python research.py ask ...`), at most three a run.
6. `python research.py check` must pass, then commit to master.

## What it may and may not do
- Reads anything public. Writes only records and method files, its own folder, and cards.
- Never learns the same thing twice (root `CLAUDE.md`): a question already answered and validated is not asked again.
- Never touches the live store, posts, pays, emails, or changes the charter. A finding that wants
  any of those becomes a card or an owner line, and the owner's yes decides it.
- Never rounds a number, drops a caveat or claims more than the source shows. Seen and guessed are
  kept apart in "Trust". Views predict nothing: a reference proves a shape travelled once.
- One home per fact: the finding holds the evidence; the area file gets the plain fact and a
  pointer, never a copy of the whole finding.
- No em or en dashes anywhere (`check` fails on them).

## How other work reads it
Every area's work starts with `python research.py for <area>` (its latest answers):
stage 1 of a film or still (`../experts/CONTEXT.md`), a batch brief, the account loop's learn step
(`../social/CLAUDE.md`), the eBay search work on the masks, the new-product batch. The daily
message (`../inbox.py`) carries the one-line summary and the decisions waiting on the owner.

## Finding template
```
# <the question, as asked>
Question: q-0000
Areas: films, audience
Date: YYYY-MM-DD

## Answer
The plain answer first, in a few lines, with the numbers.

## Sources
- https://... (read YYYY-MM-DD): what it showed, with its numbers

## Trust
Seen: what was read or watched directly. Guessed: what is inferred. Count: how many cases.

## Lands in
- films: changed experts/brands/old-man-winter/evidence.md (rows added for 5 references)
- audience: none (nothing new beyond audience.md of 2026-11-22)
- ebay-search: card 1a2b3c4d (title change, waits for the owner's yes)
- profit: owner decide whether to price the single mask at $12.99
```
When the owner answers an owner line, change `owner` to `decided` and quote them with the date.

## Files
| File | What |
|---|---|
| `queue.json` | the questions; written by `research.py ask`, state worked out from findings |
| `findings/` | one file per answered question |
