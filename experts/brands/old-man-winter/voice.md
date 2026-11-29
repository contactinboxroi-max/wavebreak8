# Old Man Winter Co.: voice (2026-11-25)

Owner, 2026-11-25: the copy "feels like an ad. It feels AI ... too generic. It's not making me feel something. And
most of it is not relatable." He picked 9 of 32 real lines (`real-lines-2026-11-25.md`), the rule below was drawn
from what they share, checked against our copy files, and he said "Yes, set it up". The person it is for:
`promise.md`, narrowed 2026-11-25.

## The rule
Every line is something a real guy would say about himself to his buddies:
1. **"I".** First person: I, me, my, our. The "I" is Old Man Winter, the brand's open character: the guy who becomes
   him when he pulls the mask on.
2. **One ordinary moment you can picture.** The annual guys trip, getting smoked by 3rd graders, the wife's look.
3. **A small admission against himself.** He is slow, he feels his age, his wife got scared. Not a boast, not a sale.
4. **Someone else in it.** His crew, his wife, his kids, his mate: the one he would send it to. Never asks for the tag.
5. **Said the way he would text it.**
6. **No punchline in the words: the old face is the punchline.** One loose sentence, a complaint or an admission,
   with an exact detail that is not a joke (a time, a number, a brand). Never a neat two-beat setup and payoff
   ("Knees said done. Group chat said one more."): the owner's blind test of 2026-11-25 spotted 5 of 6 lines written
   that way, and the one that passed was a plain complaint (`real-lines-2026-11-25.md`, blind test 1).

The mask is never described. The old face pays the line off.

## Three limits, from our copy files
1. **Never a buyer.** "never people presented as real buyers, reviews or reactions" (`docs/owner-decisions.md`), and
   the US FTC rule on fake reviews (`evidence.md`). So no first person line says how the mask arrived, fits or looks.
   A real buyer's words appear only as a quote that says it is a review.
2. **A first frame opens a question** the picture answers (bet 3; Mark's contrast and open loops,
   `../../../docs/best-bets-research-2026-11-21.md` section 2). "My wife: 'just get a normal ski mask'" does;
   a plain admission alone does not.
3. **Only we can say it** (Harry Dry's third question, `../../../docs/marketing/harry-dry-copywriting.md`). A crew or
   wife line could be any ski brand's; the old face makes it ours. The age moments do it best.

## One series outside the rule (owner "2. Yes", 2026-11-29)
The show-the-work films (`briefs/2026-11-29-show-the-work.md`): the "I" is Old Man Winter selling his own face, with
true numbers from the hand selling. Only that series. Limit 1 (never a buyer) and every other part stand.

## Where it applies
Old Man Winter on Instagram, Facebook and TikTok: the words on a film's first frame, a caption's own line, the Story
headline, the bio's first line, public replies to comments. Not: the price, free US shipping and the refund (plain
facts, under the line), eBay listings (search words and the product record), messages about an order or a problem
(the owner's), other brands (the method carries, the person does not).

## Examples
- The owner's picks, as real people wrote them: "Ordered these for our annual Guys Ski Trip." / "Seriously looks real
  made my wife do a triple take lol !" / "Bought these for myself and co workers. We love them and have some good
  laughs with them!" / "my wife got scared and threw it away" / "Bought this for my mate" / "we need to do this" /
  "as I get smoked by 3rd graders, at least I'll look good and not be wet while I'm on my arse all day." / "Not gonna
  lie, there's no sport like snowboarding to make you feel your age" / "I'll be flexing on those 6 year olds".
  Several are buyers' words: usable only as labeled quotes (limit 1), or as the moment a new line is built on.
- Our own first frames that pass: "I'm 34." (2,096 views), "Me after 'just one more run'", "My kids: 'Dad, you're
  not old.' Me:", "My wife: 'just get a normal ski mask'", "Group chat: 'nobody buy matching gear.' Me:".
- What the owner skipped: wordplay jokes and gear talk. Real beats clever.

## How it is checked
- **The tool:** `python brand_post.py voice` reads each queued caption's own line for the parts words show (first
  person or a labeled review quote; nothing about fit, look or arrival; no "tag"). It reports and never stops a post.
  On 2026-11-25 all 50 queued captions broke it (written before it); the same day, on the owner's "Do both, you
  have my yes", each got a line by the rule in `brand_post.VOICE_LINES`, which opens the caption above the ask
  at posting time (0 of 50 break it). Not checked: contractions; our numbers
  do not back that habit ("Do not send this to your ski crew", 1,317 views).
- **The owner's blind test:** lines written by the rule mixed with real people's lines he has not seen. If he cannot
  tell them apart, the voice works; the ones he spots tell us what to fix.
- **Blind tests so far:** round 1 (before part 6) the owner spotted 5 of 6 of Claude's lines; round 2 (with part 6)
  3 of 5 passed as real and he took 3 of 4 real lines for Claude's: he could not tell them apart
  (`real-lines-2026-11-25.md`). One judge and few lines: a pass, not proof.
- **Whether it brings more:** the test `voice-rule-2026-11` in `product data/brand_ab.json`.

## The loop
Collect real lines from people like him, the owner picks, the pattern here is updated. His taste keeps it honest.
