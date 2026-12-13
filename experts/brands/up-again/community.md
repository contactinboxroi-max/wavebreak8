# Up Again Dog Club: how we talk with the people on the page

Plan: `docs/instagram-community-source-plan-2026-12-13.md` (task T2.1, written 2026-12-13). Account: @upagaindogs. Goal in the owner's
words, 2026-12-13: "I want to build loyal audience with a strong sense of community on my Instagram page". Plain meaning of this file:
it is the rulebook for how we answer people, how an old dog gets shown on the page, and what we never do. Nothing in it posts anything.
Every live post, reply and message still follows `docs/rules/every-write.md` and its dial, one action exactly as shown.

`S1` to `S16` below are the source codes of `audience.md` (the real buyer words, each with its page in `sources.md`).

**Owner's yes:** 2026-12-13, "Yes, approved as written (Recommended)" to the whole file. Also on 2026-12-13: one yes covers all 14 Story question cards as written above ("One yes covers all 14 as written"); photos and words kept while in use and 12 months after the last use ("12 months after last use (Recommended)"); on the reply tool's banned words the owner chose "Change the tool's word list", which is not made until the exact change is shown and he says yes.

## Club line

**"Up Again Dog Club - UADC for short"** (owner, 2026-12-13, decision D1).

What it is: a name for the people who own an old dog and gather around this page. It is for every old dog owner, buyer or not
(brief `briefs/2026-12-14-source-by-stage.md`, piece P9). It appears on the last card of a carousel and on the welcome Story. Nowhere else
unless the owner says.

What it promises, and only this:
- A real person answers what you write, in plain words, using your dog's name.
- A tip comes with its source, or we say "we do not know yet".
- Anything about your dog's health gets "ask your vet", never advice from us.
- We ask before we share anything of yours (see `## Photo permission`).

What it does not promise:
- No sign-up, no list, no card, no fee. There is nothing to join and nothing to buy.
- No prize, no discount, no early access, no giveaway, no perk for buyers.
- No guarantee that a dog will be featured. We choose; featuring never depends on buying.
- No reply time said in public, and no member count ever (the page has 6 followers on 2026-12-13: we never imply a crowd).
- No claim that the steps treat or prevent arthritis, back injury or hip problems (`product.md` lines 39 to 40).

## Weekly dog

The ritual is called **"Old dog of the week"**. One living old dog, one week, shown by the owner's own photo.

How a dog gets in:
- A follower sends a photo, the dog's age and one stubborn habit, by message (DM) or as a reply to a Story (cards: `## Story questions`
  below, and Story piece P10 of the brief).
- Sending is not a yes. We ask first, in a message, and use the dog only after a written yes (`## Photo permission`).
- The photo must be the sender's own. If it shows a person's face, above all a child, we crop to the dog or do not use it.

What gets posted:
- One Story card, posted with `python brand_post.py story <card.jpg> --brand=up-again --commit` (the one path that works today for a
  Story; a feed picture has no Up Again path yet, `docs/up-again-posting-paths-2026-12-13.md`).
- The card says: "Old dog of the week", the dog's name and age, the stubborn habit in the sender's own words (trimmed only for room,
  the final wording shown to the sender in the permission message), and "Sent by" plus the first name. Last line: "Send yours by
  message. We ask first." Words inside `studio.SAFE`, no dash.
- No steps, no product card, no link, no price, no review asked, no tag asked (stage 5 product rule of the brief).
- The card file name is new every time (the Story record skips a name it has seen: `product data/brand_stories.json`), for example
  `old-dog-of-the-week-2026-12-27.jpg`.
- It is a Story, so it is gone from the page after 24 hours. It goes into a Highlight only if the written yes says so.
- Each card is a piece and needs the owner's own yes on the finished card (plan AC4, `6-yes.md`). The owner decides whether one yes
  can cover the whole run; it is not assumed here.

**With zero submissions the ritual posts nothing.** No "no dog this week" card, no stand-in, no old dog shown again as new. The lead
writes "none this week" in the log and moves on. An AI dog, a stock dog or a drawn dog is never shown as "a follower's dog",
in any wording, ever.

Other rules of the ritual:
- One dog a week at most. Featuring never depends on buying: any dog, any bed, any steps or none.
- A dog whose owner writes that it has died is not Old dog of the week: that is the tribute rule below.
- No review, rating or tag is asked in the same message, card or caption as a feature.

## Story questions

A Story question sticker is not available through the API, so each question is a plain card posted by
`python brand_post.py story <card.jpg> --brand=up-again --commit` (one JPEG, 5 seconds, posts at once, file name unique across all
pieces). Answers arrive as ordinary Story replies in the Instagram message inbox. No tool reads them: they are read by hand.

How answers are read and logged by hand:
- Once a day (calendar item `community-replies-daily` of the plan) the owner or the lead, with the owner signed in to the Instagram
  app or the built-in browser (the lead never types a password), opens the message inbox and the message requests folder and reads
  every reply to the day's card.
- Each reply that holds a dog (a photo, a name, an age) goes on one row of `experts/brands/up-again/dog-permissions.md` (proposed name,
  see `## Photo permission`). The day's count of replies goes in the same file, so the secondary numbers of the brief (Story replies,
  club submissions) are real counts and never judge a piece.
- A reply gets a person's answer within a day, by hand. A free-text message is drafted by the lead and approved by the owner exactly as
  shown (see `## Reply rules`).
- The card carries the question and "Reply to this Story." Nothing else: no product, no link, no price, no club promise, no tag, no
  review, no purchase asked.
- Pace: one card a day for two weeks, at an hour that is not 16:00 UTC (the daily re-share Story already posts then, through 2026-12-24)
  and at least 50 minutes from any other post (charter `up_again_posts_per_day` 4). Whether the 16:00 re-share counts inside the 4 is
  still undecided (plan, Progress CP1). Stay clear of the six who-test film times by 2 hours and never move one.
- No question can be answered naturally with the single word "dog": the DOG message can fire on a message that is only that word
  (`comment_reply.py` `UA_WORDS`).

Fourteen questions, one a day, each drawn from `audience.md` words (the code after each is its source):

1. Where does your old dog sleep now? (S4 "the foot of my bed"; the film `night-pain-3-floor`)
2. How does your old dog tell you it is bedtime? (S4 "how my senior dog lets me know")
3. What is your old dog's stubborn habit, the one that never changes? (S16 "GOD FORBID I help him")
4. How old is your dog, and what name do you really call them? (S4 "Princess", S9 "princess bulldog")
5. Who lifts your old dog into bed for snuggles? (S11 "lift her in to our bed for snuggles")
6. What is your old dog's favourite spot at home now? (S8 "this is his new favorite spot")
7. What is the nickname only your family uses for your dog? (S15 "Polar Bear Princess")
8. How many years has your dog slept in the same spot? (S8 "as they had for 14 years")
9. What would your old dog say at 2 a.m., if they could talk? (S5 "wakes me up in the middle of the night"; a joke, see the gap in `audience.md`)
10. What have you changed at home for your old dog, a bed, a blanket, a new spot? (S7 "my bed is now on the floor")
11. What small thing do you do for your old dog every day that nobody sees? (S1 "the least we could do for her")
12. What is the newest thing your old dog learned, at any age? (S1 "teaching her to use these new stairs")
13. What does your old dog love most about bedtime? (S8 "couldn't sleep without them right beside me")
14. Who is your dog's person in your house? (S9 "my boys")

Checked: none asks about a sick dog, a pain, a vet visit or a medicine; none asks for a review, a tag or a purchase; none can be answered
by a link. Each card is a piece and follows the owner's-yes rule of the plan (AC4) unless the owner says one yes covers the set.

## Reply rules

Every comment from a person is answered in a person's words within a day, using the dog's name. The lead writes each reply fresh in a
session (never pasted from a template, never from a model call: `comment_reply.py` says copy is never routed). If the comment does not
name the dog, the reply asks for the name instead of guessing a name or a sex.

How a day runs:
- Read first, write nothing: `python comment_reply.py list upagaindogs 2`. It shows each comment as OPEN, HELD, answered or SKIP.
- Answer an OPEN comment with `python comment_reply.py reply upagaindogs <comment id> "<text>"` (dry run: every gate, nothing sent),
  then the same line with `--commit` to send it. The dial COMMENT_REPLY is auto, so a plain reply goes without a yes.
- Public replies stay inside the tool's own limits: at most 300 characters, no dash, no money figure, no day, week or percent figure, no
  "guarantee", "promise", "refund", "cure" or "best price", and none of the product's banned words. Anything the page says about
  price or the 14 day offer is pointed to ("it is all on the page, link in bio"), never repeated or promised in a comment.
- The tool's daily backstop is 20 replies; it is not a pace.

**The "Comment DOG" link is its own thing and stays as it is.** A post's last caption line reads: "Comment DOG and we will message you
the link." (`reel_schedule.py` `DOG_ASK`). A comment that is only the word DOG (nothing else in it) gets one message, once, within 7
days of the comment, sent by the tool: "Up Again here. The steps: https://upagaindogs.com/dog-stairs-for-older-dogs?src=dm"
(`comment_reply.py` `UA_TEXT`, switch `DM_LIVE_UPAGAIN` on since 2026-12-08). This file does not change that wording. A public reply never
carries the link and never repeats it; a person who wrote more than DOG gets a normal human reply.

HELD, goes to the owner and is never answered by us:
- Anything about money, an order, a refund or a return, a payment, tracking, a missing parcel, a complaint, a scam or fake claim, damage,
  a cancel, a report, a lawyer or the law. The tool marks these HELD from its word list (`comment_reply.py` `HOLD`) and refuses to answer them.
- Anything angry or legal that the word list misses: the tool shows it as OPEN, so only the lead's reading stops it. The lead holds it
  by judgment: it is not answered, and the owner is shown the comment as written with a short plain line on what it is.
- The tool's list is wide (a word such as "broken", "return" or "report" in a sad comment also marks it HELD). When that happens the
  lead shows the owner the comment and a drafted reply. **The tool cannot send an answer to a HELD comment, even after the owner's
  yes.** An approved reply to a HELD comment is therefore sent by hand in the Instagram app, exactly as shown, and the lead writes
  "sent by hand" and the date beside that comment in the log.

The vet rule: any question about a dog's health, pain, a limp, a back, hips, joints, weight, food or medicine gets "ask your vet", with
a kind line for the dog by name. No advice, no guess, no "it sounds like". Example of the shape, not a template: "Bella sounds so loved.
For anything about her health, please ask your vet, they know her best."

Free-text messages to a follower (DMs):
- `comment_reply.py` sends only the fixed DOG message. Any other message to a follower is drafted by the lead, shown to the owner
  exactly as it will be sent, approved, then sent by hand in the Instagram app. Several drafts may be shown together in one list; each
  is approved as shown.
- The permission request of `## Photo permission` is such a message.

Also:
- A question about the steps is answered from the live page's own words, pointing to the page; never a promise, never a size or health
  claim beyond the page (`product.md` lines 37 to 44). A question about a big dog gets the page's own size line, kindly, with no "not for you".
- We never claim a dog, a story or a result we do not have.
- A comment with no words (a sticker or a picture) shows as SKIP. The lead still looks at it once. If it is a photo of a dog offered
  to us, it is treated as a submission: no public reply, one drafted message asking first (`## Photo permission`), approved by the
  owner, sent by hand. Anything else with no words needs no reply.
- **Words the tool will not let a public reply carry.** `comment_reply.py` refuses a reply holding a word from any product's banned
  list. For Up Again that blocks the singular "dog" and "DOG" in capitals, "25", "years", "pain" and "lucky" (plurals such as "dogs" and
  "lb" pass). So a public reply cannot say "comment DOG" and cannot say "up to 25 lb". Replies are written around these words, using the
  dog's name (the dry run of every reply shows any refusal before anything is sent). The owner chose to change the tool's word list (2026-12-13); it is a code change, made only after he sees the exact
  change and says yes. Until then replies are written around the words.

## Tribute rule

When an owner tells us about a dog who has died, in a comment or a message (S4: "We recently lost our beautiful Goldie of 16 years.",
this is the commonest comment under big senior dog posts):
- The reply is kind, short and in a person's words, with the dog's name. It says we are sorry and that the dog was loved. At most 300
  characters in public, no dash.
- No product, no steps, no link, no DOG offer, no tip, no vet line, no "better place", no reason given for the loss, nothing asked in return.
- A longer or private answer is a free-text message: drafted by the lead, approved by the owner as shown, sent by hand.
- If the comment trips the tool's HELD list (for example the word "broken"), it goes to the owner first, and an approved reply is sent
  by hand in the app, because the tool cannot send to a HELD comment (`## Reply rules`).
- The dog and the words are never reposted, shown, quoted or made into a card without the owner's own written yes, asked later, in a
  separate gentle message, and only if they offered a photo or a story. That yes follows `## Photo permission`. A tribute is never Old
  dog of the week.
- A tribute never turns into a sale and never sits near one: no product card or link in the same reply or message.

## Photo permission

Owner's rule, D4, 2026-12-13, "Acceptable": a follower's dog photo is used only with a written yes in a message, with the first name
unless they allow more, and never with any prize or payment.

- The yes is written by the sender in a message (DM or the Story reply thread), after we asked. The sender sending a photo is not a yes.
  A yes in a public comment is not enough.
- The permission message (drafted by the lead, approved by the owner as shown, sent by hand) says in plain words: which photo, what
  exactly will be shown (the card wording, with the dog's name, age and habit), that it is one Story for 24 hours, that the credit is the
  first name unless they say more, that nothing is needed from them and nothing is paid, that no is fine, that the photo is their own,
  and that they can ask us to take it down.
- The yes covers that photo and that one use. A second use (a feed post, a Highlight, a YouTube Short, anything else) needs a new yes.
  Never in an ad, a listing or the shop page, never as a review of the steps.
- Credit: first name only. No surname, no city, no handle, unless the sender wrote that they want it, and then only what they wrote.
- No prize, no payment, no discount, no gift, ever, for sending or for being shown. The permission message does not hint at one.
- If the sender asks us to remove it, we remove it the same day, say so, and mark the row WITHDRAWN.

Where the yes is kept: proposed file `experts/brands/up-again/dog-permissions.md` (not created yet; the lead creates it when the
owner says yes to this file). One row per dog sent: date received, where it came from (DM or Story reply), the sender's first name and handle,
the dog's name, age and habit as sent, the exact words of the written yes copied in (or "none yet"), the date of the yes, the credit
allowed, the card wording agreed, the date used, the file name of the card, and the status (RECEIVED, ASKED, YES, USED, NO, WITHDRAWN). The
photo itself is saved only for a dog that got a yes, in one folder named on the first row, nowhere else.

How long it is kept (proposed, the owner may change it): while the photo is in use, and 12 months after its last use; then the row's
words and the saved photo are deleted. A WITHDRAWN row keeps only its date and status, and the photo is deleted within a day.

## Never

- No giveaway. No prize or discount for comments, follows, tags, shares or reviews.
- Never buy or incentivise feedback, a review, a rating or a tag, in any wording.
- No review, rating or tag asked in the same breath as a feature (same card, message, caption or reply).
- Featuring never depends on buying. A dog is shown, or not shown, whether or not its owner ever bought anything.
- No claim about a dog's health: no "treats", "prevents", "relieves", "protects the back", "heals". Every health line is "ask your vet".
- No line that tells an owner what is wrong with their dog.
- Never a fake follower dog: an AI, stock or drawn dog is never shown, captioned or described as "a follower's dog" or as "sent by" anyone.
- With zero submissions, nothing is posted in the ritual's name.
- No follower's photo, name or words without the written yes of `## Photo permission`; no use of them as a testimonial of the steps.
- No answer to a HELD comment: money, orders, refunds, complaints, anger and anything legal go to the owner.
- No link, product or price in a tribute reply.
- No change to the DOG message or the 300 character, no figure and no promise limits of `comment_reply.py`.
