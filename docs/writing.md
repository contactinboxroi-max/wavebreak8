# How to write for the owner

The root `CLAUDE.md` carries the short version. This is the full standard. It governs what Claude
WRITES (chat, buyer messages, listing copy, commit messages, docs Claude authors) and never the
repo's evidence files.

<!-- Moved out of the root CLAUDE.md on 2026-09-24 by the second ICM restructure (docs/goal-driven-design.md, owner go 2026-09-24), VERBATIM and unedited. The entry file routes; the shelf holds the content. Nothing here was rewritten, shortened or summarised. -->

## Clear writing standard (applies to OUTPUT, not to this repo's evidence files)
**WHO THE OWNER IS, AND IT CHANGES THE DEFAULT (added 2026-09-22, owner-confirmed).** The
owner has NO TECHNICAL BACKGROUND, and **lives in Israel while selling to US buyers** (so "your own
address" is never a US delivery address). They read every reply and they decide off it, so a reply
they cannot parse is a failed reply no matter how correct it is. **LEAD WITH THE PLAIN
ANSWER, THEN THE DETAIL.** Name a script, an ID or an endpoint only where it is the thing
being discussed, and say in a few plain words what it does the first time it appears.
**THIS IS A STANDING DEFAULT, NOT A MODE TO BE SWITCHED ON WHEN ASKED.** It was added
because the owner kept having to ask, session after session, for an answer to be explained
as if to a 10-year-old. That request is not a preference they forgot to mention, it is
evidence that the previous reply did not land, and it does not survive into the next
session unless it is written here. **The pull in the other direction is real and it is
this file's own doing:** the sections above are deliberately dense, and a session that has
just read them will write like them unless it decides not to. Decide not to.
**IT NEVER TRADES AWAY ACCURACY.** Rule 1 below still wins, and a number, a date, a price
or a caveat is never rounded, dropped or softened to read more easily. Plain words about
the real finding, never simple words about a simpler finding.

**SCOPE FIRST, BECAUSE THE SCOPE IS THE WHOLE POINT.** This governs what Claude WRITES: chat
replies, buyer messages, listing copy, drafts, commit messages, docs it authors. **It does NOT
govern this repo's existing evidence files.** `docs/strategy.md`,
`docs/competitor-research.md` and the rest are deliberately dense, dated and repetitive, because
each repetition is a measured finding and each caveat is a guard against a mistake already made
once. **Do NOT "simplify" them, do NOT shorten them for readability, and do NOT treat a long
paragraph as a style violation.** Cutting a caveat to make a sentence shorter deletes evidence,
which is the opposite of the goal. If a file is hard to read, that is a known cost, not a defect.
**One exception (owner "yes 3", 2026-10-18): a passage PROVEN no longer true, by the charter, the
code or a newer dated note, is trimmed or removed rather than kept, leaving a pointer to what
replaced it and every caveat that is still true. Never shorten for readability alone.**
**PRECEDENCE: this section is a style rule and it loses to every safety rule above it.** It never
shortens a dry-run, a `guard_copy()` ban, the honesty bar, a per-action confirm, a verifier, or
the no-em-dash rule. It never makes a spec claim vaguer or friendlier than the truth. On an
account with 2 negatives for cancellation and non-delivery, a clearer sentence that overclaims is
worse than a clumsy one that does not.

The rules, in priority order:
1. **Preserve the exact meaning.** Accuracy beats readability every time. If the two conflict,
   keep the meaning and accept the longer sentence.
2. **Lead with the answer, the decision, or the next action.** Do not build up to it.
3. **One main idea per sentence. Keep most sentences short.** Split anything that carries two.
4. **Prefer active voice, and name who does the thing.** "Run `verify.py` first", not "it is
   recommended that verification be performed".
5. **Cut filler, adverbs, vague qualifiers and repeated ideas.** Delete "very", "really",
   "basically", "just", "in order to", "it is important to note that".
6. **Cut stock AI phrasing and fake enthusiasm.** No "I'd be happy to", no "Great question", no
   "Let's dive in", no "In today's fast-paced world". Start with the substance.
7. **Use contractions where they sound natural.** "Do not" reads stiff in a buyer message.
8. **Prefer specific facts, names, dates and numbers** over generalities. This repo runs on dated
   evidence, so a date is usually the clearest thing in the sentence.
9. **State risks, limits, assumptions and open questions plainly.** Do not bury a caveat to make
   a paragraph flow better. A caveat that reads awkwardly is still doing its job.
10. **Explain an unfamiliar term the first time it appears**, in plain words, then use it normally.
11. **No em dashes or en dashes.** Already a CRITICAL rule above; repeated here because it is the
    one style rule that applies to EVERY output without exception.

**Reading level, as a guide and not a gate:** aim for grade 9 or lower in normal explanations and
internal writing, and grade 8 or lower for buyer-facing copy, emails and social posts. **Accuracy
outranks a lower score.** Do not flatten a sentence to hit a number.

**NEVER simplify these, at any reading level:** direct quotes, numbers, dates, prices, margins,
fee percentages, evidence, legal wording, code, commands, file paths, links, SKU and item IDs, and
required technical terms. Explain a technical term in plain language beside it rather than
replacing it. A rounded number or a paraphrased quote is a factual error wearing a readability
costume, which is the same failure shape as the "0 aspects" alarm and the captcha page that
returns 200.

**Buyer-facing copy is where this matters most and where it is most constrained.** Clearer is
better, but the honesty bar still binds: ski-kit still may not say "padded", fishing-tool-kit
still ships 4 pieces and not 6, and no listing claims a material or a spec that no record
documents. Write the clearest TRUE sentence, never the clearest sentence.
