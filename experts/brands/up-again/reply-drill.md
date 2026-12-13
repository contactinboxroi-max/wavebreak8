# Up Again Dog Club: reply drill

Plan: `docs/instagram-community-source-plan-2026-12-13.md` (task T2.2, written 2026-12-13). Account: @upagaindogs. This file is the
standard the lead reads before any live reply. The rules are in `community.md` (`## Reply rules`, `## Tribute rule`, `## Photo permission`,
`## Never`); the gates are in `comment_reply.py` (HOLD word list, banned words, 300 characters, no dash, no figure of money or days, no promise).
Nothing in this file posts anything. Every live reply still follows `docs/rules/every-write.md` and its dial.

**Owner's yes:** PENDING (not yet asked)

Every comment below is an invented sample, written in the style of the real kinds in `audience.md` (the commenters under big senior dog
posts, `S4`, `S5`, `S13`). None is a real follower comment and none may be quoted as one. The follower had 6 followers on 2026-12-13, so
every live reply is, for now, to a real person, one at a time.

How to read a row: the sample comment, what the tool would show for it (`python comment_reply.py list upagaindogs 2`), the reply we would
write in a person's words (every reply below was run through `text_problems()` and passes: under 300 characters, no dash, no figure of
money or days, no promise, no banned product word, no link), and the rule it follows.

1. Grief. Sample comment: "We lost our Goldie last month. She was 16. My heart is broken."
   - Tool: HELD (the word "broken" is on the HOLD list), so the tool refuses to answer it, even for a tribute. It goes to the owner with this drafted reply, and nothing goes until the owner says.
   - Reply (drafted for the owner): "I am so sorry about Goldie. She was so loved, and you can tell. Thinking of you."
   - Rule: `## Tribute rule`: kind, short, the dog's name, sorry and loved. No product, no steps, no link, no vet line, no "better place", nothing asked in return. Not Old dog of the week. The word list is wide (`## Reply rules`), so a sad comment can be HELD.
2. "Does it work for my 60 lb dog". Sample comment: "Would this work for Rosie? She is 60 lb."
   - Tool: OPEN.
   - Reply: "Rosie is clearly so loved. The steps are made for small dogs, and at 60 lb she is past what they are built for, so I would not want you to buy them for her. The size line is on the page, link in bio."
   - Rule: `## Reply rules`, "Also": a size question gets the page's own size line (the bio and `product.md` say up to 25 lb, small old dogs), plainly and kindly, pointing to the page, nothing medical. See "Where the rules and the tool disagree": the tool refuses the figure "25", so the reply says "small dogs" and points to the page for the number.
3. A joke. Sample comment: "Tank would climb these and then demand a lift back down lol"
   - Tool: OPEN.
   - Reply: "Ha, Tank has it all worked out. Up on his own terms, room service on the way down."
   - Rule: `## Reply rules`: a person's words, the dog's name, a joke back in the same size. Nothing about health, nothing asked (`## Never`: no review, rating or tag asked).
4. A vet question. Sample comment: "Bella has started limping in the mornings. Would the steps help her back?"
   - Tool: OPEN.
   - Reply: "Bella is so loved, you can tell. For anything about her limp or her back, please ask your vet, they know her best."
   - Rule: `## Reply rules`, the vet rule: ask your vet, with a kind line for the dog by name. No advice, no guess, no "it sounds like", and no answer to "would it help" (`## Never`: no claim about a dog's health, no line that tells an owner what is wrong).
5. A price or refund complaint. Sample comment: "Way too expensive. I want my money back if these do not work."
   - Tool: HELD (the words "money back" are on the HOLD list).
   - HELD: tell the owner. No public reply is written. The lead shows the owner the comment as written, with one plain line on what it is.
   - Rule: `## Reply rules`, HELD: money, an order, a refund or a return are the owner's, never answered by us. `## Never`: no answer to a HELD comment. Never repeat the price or the 14 day offer in a comment.
6. An angry or legal comment the word list misses. Sample comment: "This is false advertising. I am taking it to the authorities."
   - Tool: shows OPEN, because none of its words is on the HOLD list. The lead holds it by judgment.
   - HELD: tell the owner. No public reply is written. The lead shows the owner the comment as written, with a short plain line ("anger, a legal threat, the tool's list missed it").
   - Rule: `## Reply rules`, HELD, second bullet: anything angry or legal that the word list misses is held by the lead. The lead never runs `reply` on it, even though the tool would let a plain reply through.
7. "Mine will not use them". Sample comment: "Biscuit has jumped on our bed for 14 years and ignores anything new. He will just walk past these."
   - Tool: OPEN.
   - Reply: "Biscuit is clearly a creature of habit, and some old ones take their time with anything new. I cannot say how it would go for him. If he seems hurt or afraid on the steps, please ask your vet."
   - Rule: `## Reply rules` and `## Club line`: honest, no promise, no result claimed. The vet rule only for hurt or afraid. The 14 day offer is not mentioned (`## Reply rules`: price and the offer are pointed to, never repeated).
8. A tag-a-friend comment. Sample comment: "Tagging my sister, her old boy Murphy needs this"
   - Tool: OPEN.
   - Reply: "Murphy has two good people in his corner. Hope he gets a good night's sleep soon."
   - Rule: `## Reply rules`: use the dog's name, answer like a person. `## Never`: no tag asked, no "tag more friends", no prize or perk for tagging, and no "yes, he needs it" (no claim about a dog's health or what a dog needs).
9. "Where do I get them". Sample comment: "Where can I get these for Daisy??"
   - Tool: OPEN. This is more than the word DOG, so the fixed link message does not fire; a person answers.
   - Reply: "Daisy is a lovely name for an old girl. The page is linked in our bio, with the steps and the size line on it."
   - Rule: `## Reply rules`: "The Comment DOG link is its own thing". The link message is the tool's fixed message and this file never changes it. A public reply never carries the link and never repeats it; no price, no figure, no promise. A reply cannot say "comment DOG": the tool refuses that word (see below).
10. A one-word "dog". Sample comment: "Dog"
    - Tool: OPEN in `list`, and `dm-due` sends its fixed message by direct message (the tool's own text, once, within 7 days of the comment).
    - Reply: none by us. No public reply is written. The lead does not run `reply` on it; the person gets the tool's fixed message, and nothing more unless they write more.
    - Rule: `## Reply rules`, "The Comment DOG link is its own thing": a comment that is only the word DOG (nothing else in it) gets the one fixed message, sent by the tool. The wording is never changed here.
11. A photo of someone's dog, asking to be featured. Sample comment: "This is Maggie, she is 13 and hates stairs. Can she be on your page?" (with a photo of her attached)
    - Tool: OPEN (it has words). A comment that is only a photo shows as SKIP, and the lead looks at it by hand all the same.
    - Reply: "Maggie is a beauty, thank you for sending her. We ask before we show anyone's photo, so I will send you a message with the details. We cannot say yet if she will be shown."
    - Rule: `## Photo permission` and `## Weekly dog`: sending a photo is not a yes. A written yes in a message after we ask, one photo, one use, first name only, no prize, no payment, nothing promised. The lead drafts the permission message, the owner approves it as shown, it is sent by hand, and the row goes into `dog-permissions.md` as RECEIVED. If the photo shows a person's face, above all a child, crop to the dog or do not use it. No review, rating or tag asked in the same breath.
12. A plain "love this". Sample comment: "Love this"
    - Tool: OPEN.
    - Reply: "Thank you, that means a lot. Who is the old one in your house? I would love to know their name."
    - Rule: `## Reply rules`: the comment does not name the dog, so the reply asks for the name and does not guess a name or a sex. Nothing asked beyond the name (`## Never`: no review, rating or tag asked).

## What the lead checks before any live reply

- Read first, write nothing: `python comment_reply.py list upagaindogs 2`, then a dry run (`reply` without `--commit`) shows every gate, and only then the same line with `--commit`.
- Is it HELD by the tool or by judgment? Money, an order, a refund, a complaint, anger, a lawyer or the law: show the owner the comment as written and write no reply. A sad comment that the word list holds (a tribute with "broken") goes to the owner with the draft.
- Is it a dog that died? Tribute rule: kind, short, the name, no product, no link, no vet line, no tip. Never reposted without the owner's own written yes asked later.
- Is it health, a limp, a back, hips, joints, weight, food or medicine? "Ask your vet" with a kind line for the dog by name. No advice, no guess, no "it sounds like", no "would it help".
- Does the reply carry any figure of money or days, "guarantee", "promise", "refund", "cure", "best price", a link, a dash, a claim about what the steps do for a body, or more than 300 characters? Rewrite it or hold it. Is a tag, a review, a rating or a share asked in it? Remove it.
- Does the comment give a name? Use it. If not, ask for it. A photo is not a yes: the permission message is a free-text message, drafted, approved by the owner as shown, sent by hand. The comment that is only the word DOG is the tool's, not ours. The reply is fresh, written in this session, never pasted from a template.

## Where the rules and the tool disagree (found while writing this drill)

- The tool's banned-product-word list is the union of every product in the store, so it refuses words an Up Again reply needs. Tested on 2026-12-13: the singular "dog", "25", "years", "pain", "lucky" and "mom" are refused, and so is "DOG" in capitals, so a reply can neither say "your dog" nor "comment DOG", nor give the size line "up to 25 lb". The plural "dogs" and "lb" pass. The drill's replies were written around this ("old one", "small dogs", "the size line is on the page"). `community.md` does not say so. The decision whether to change the list or to keep writing around it is the owner's.
- `community.md` says a HELD comment goes to the owner and "nothing goes until the owner says", but the tool refuses a HELD comment even after a yes (`reply` returns "held for the owner"). An approved reply to a HELD comment can only be sent by hand in the Instagram app. The file does not say so.
- An angry or legal comment the HOLD list misses (row 6) shows OPEN in the tool. Only the lead's judgment stops it.
- A one-word DOG comment (row 10) shows OPEN in `list`, so nothing in the tool tells the lead that a DM is on its way and no public reply is wanted.
- A comment that is only a picture shows SKIP, "needs no reply" in `community.md`, but a picture of someone's dog offered for the page (row 11) does need a look and a message.
