# 5. Check: welcome-uadc

## Caption
A Story has no caption. Notes line: one card, "Welcome to the Up Again Dog Club", no product, no link, no price; goes out with
`python brand_post.py story <jpg> --brand=up-again --commit` at the 21:00 UTC slot on 2026-12-21 (brief schedule), after the owner's yes.

## Sources of every claim
- "Welcome to the Up Again Dog Club" and "UADC for short": owner D1, 2026-12-13 (`../../community.md` `## Club line`; `../../sources.md` P9.1).
  The brief writes a dash after "Club"; the picture carries none (the rule is no dash anywhere in picture text), so it is set as
  "Up Again Dog Club" with "UADC for short." on its own line. This is the one departure from the brief's wording.
- "For people with an old dog.": the club line (`community.md`: "people who own an old dog"; `sources.md` P9.2). The brief's own wording.
- "Nothing to buy.": `community.md` `## Club line`, "What it does not promise": "There is nothing to join and nothing to buy"; brief P9: the
  card says "No" to buying; `sources.md` P9.4. Promises no more than that: no perk, no prize, no discount, no reply time, no count.
- "Reply with your dog's name and age.": brief P9; `audience.md` line 74 (asking for their own dog, not a tag). That people will
  answer a Story is WE DO NOT KNOW YET (`sources.md` P9.3).
- No health line, no figure, no product fact on the card.

## Checks
- Dash (chr(8212), chr(8211)): none. studio.SAFE: every row inside. Size 1080 x 1920. Banned words: none. Product, link, price: none. Picture clear of every word and above the bottom 250 px (the script checks it).
  Result: PASSED (output in `4-cut.md`).
- Dry run of `brand_post.py story`: ran, printed WOULD POST, posted nothing.

## Seen
`brand/stories/up-again/welcome-uadc/welcome-uadc-2026-12-21.jpg`, looked at whole (a single still), with the ink dog added under the words: reads in the order the chain gives; the dog is the brand's own drawn dog, not shown as anyone's follower.

## Guessed
- How a viewer takes a Story of words plus one drawn dog, and whether anyone replies (WE DO NOT KNOW YET).
- Photo permission: a reply is not a yes to use a dog; `community.md` `## Photo permission` applies.

## Owner's look
Not yet.
