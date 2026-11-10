# The daily gift writer email routine

**STOPPED 2026-11-10 (owner "Yes, stop all four", 2026-11-10; `docs/owner-decisions.md`).** The `OUTREACH_EMAIL` dial reads `never`: no email, no reminder,
and the owner does not create the routine. 9 were sent on 2026-11-04 (1 bounced, 0 replies on file). Nobody in
`product data/outreach.json` is emailed again. Everything below is the record of how it ran.

What the routine does, step by step. The owner approved it on 2026-11-04 ("Yes automatic"): charter dial
`OUTREACH_EMAIL`, auto, at most 10 new emails a day, sent from the owner's Gmail without asking. The plan
and its reasons are `docs/shop.md` section 4, "Cold email plan"; the list of everyone contacted is
`product data/outreach.json`. A routine made from a chat session cannot carry the Gmail connector
(2026-11-04: `create_trigger` refused `connectors` for this organization), so the owner creates it on
claude.ai with Gmail switched on, and its prompt only points here.

The routine's prompt, as the owner pastes it:

> Attach the repository contactinboxroi-max/wavebreak8 with the add_repo tool if it is not in this
> session, clone it, check out master, then follow docs/marketing/outreach-routine.md exactly.

## Steps

0. `git fetch origin master && git checkout master && git reset --hard origin/master`. Read `CLAUDE.md`,
   this file, `docs/shop.md` section 4 "Cold email plan" and `product data/outreach.json`. Check the date:
   `curl -sSI https://api.ebay.com | grep -i ^date`. If no Gmail tools are in this session, send nothing and
   tell the owner in one line: "The email routine cannot reach Gmail: switch Gmail on for it on claude.ai."
1. `python -c "import charter; print(charter.dial('OUTREACH_EMAIL')[0])"`. Anything but `auto`: send nothing,
   say so in one line.
2. **Replies.** Search Gmail for messages from every address in `outreach.json`. Record each reply in its row
   (date and one line of what they said). Anyone who says no, unsubscribe or not interested: set `reply` to
   `"no"`, never email them again. Never reply for the owner: name who answered so the owner can decide.
   A bounce (Gmail's Mail Delivery Subsystem, "address not found") sets `bounced` and `followUp` to "none: the
   address bounced", so no reminder goes to it (first seen 2026-11-08: press@kendieveryday.com).
3. **Reminders.** For each row sent 7 or more days ago with no reply and no `followUp`: ONE reminder in the same
   thread (`send_message` with `replyThreadId` = its `threadId`), 2 or 3 sentences, with the same "I won't
   write again" line. Record `followUp`. Never a second reminder. Reminders do not count toward the 10.
4. **Stop rule.** 60 or more sent in total and not one reply of any kind: send nothing new, tell the owner the
   plan has stopped and why.
5. **Today's count.** New emails allowed today = 10 minus the rows whose `sent` is today's date. 0 or less:
   send no new ones. A row left as a draft (its `note` says a send was refused) is tried first, once.
6. **Find writers,** in this order until today's allowance is used: (a) a 2025 or 2026 gift guide that fits one
   of the five gifts exactly; (b) a recent general gift guide for her, mom, grandma or wife; (c) Instagram or
   TikTok gift creators with an email in their bio; (d) gift or deal newsletter writers. Start from
   `outreach.json` `sources` and `skipped` notes. The writer must publish the address themselves, on their
   own site or bio; Cloudflare-protected addresses may be decoded (the hex after `data-cfemail`, each byte
   XOR the first). Never guess an address, never buy or scrape a list, never email a shopper or an eBay
   buyer, never an address already in `outreach.json`. Read the actual guide before writing. Too high end
   for gifts of $13.90 to $39.49 (most picks over $75): skip and note it.
7. **Each email: about 60 words, no more than 70** (owner "The email is too long", 2026-11-04, after the
   first 9 went out at about 150). The shape, exactly:

   > Hi NAME,
   >
   > I loved "A PHRASE THEY WROTE" in your GUIDE. I run Wavebreak8, a small eBay shop, and our GIFT might
   > fit: $PRICE, free US shipping, 30 day full refund. ONE HONEST LIMIT. It ships from China, so order by
   > DATE for Christmas.
   >
   > wavebreak8.pages.dev/gifts
   >
   > Not a fit? Just say so and I won't write again.
   >
   > Liron, Wavebreak8

   - the opening line is true: a phrase they wrote, or a pick they made, from the guide you read;
   - ONE gift matched to that guide ("five gifts for her, $13.90 to $39.49" for a general guide);
   - the price is live (`python verify.py` or `listings.json`, never prose);
   - ONE HONEST LIMIT is the gift's main one: rose "Batteries (3 AAA) not included."; oval watch "Splash
     resistant only, not for swimming."; Roman watch "Keep it dry."; necklace and bracelet: none needed;
   - the order-by date is read today, `python -c "import shipping_policy_apply as S; print(S.rendered('ITEMID'))"`:
     the last order day whose latest delivery still lands by December 24 (Valentine's: February 14);
   - only claims the product file allows (`python products.py show KEY`, its `honesty` block): no banned word;
   - no em or en dashes; no free samples or offers of products;
   - the link is an HTML anchor to `https://wavebreak8.pages.dev/gifts/#ANCHOR` with the visible text
     `wavebreak8.pages.dev/gifts` (the Gmail connector wraps every link in a google.com redirect; this is the
     best it allows).
   - Reminders (step 3) are 2 sentences: "Just checking you saw this, in case GIFT fits a December update.
     Not a fit? Just say so and I won't write again."

   | Gift | Item | Anchor | Product file key |
   |---|---|---|---|
   | To My Daughter necklace | 960118141830 | necklace | daughter-love-knot-necklace-card |
   | LED rose dome | 960118070398 | rose | led-rose-couple-dome |
   | Vintage oval watch | 960087098697 | oval-watch | vintage-oval-watch-gold |
   | Gold oval Roman watch | 960125990065 | roman-watch | gold-oval-dainty-watch-roman |
   | Red heart bracelet | 960011480439 | heart-bracelet | heart-bracelet-braided-red |

   A gift out of stock, or past its order-by date, is not pitched.
8. **Season.** Through 2026-12-07: Christmas. 2026-12-08 to 2026-12-19: no new pitches (too late for
   Christmas, too early for Valentine's); replies and reminders still run. From 2026-12-20: Valentine's Day
   guides.
9. **Send** each with Gmail `send_message` (`htmlBody`), one at a time. Add each to `outreach.json`: name, site,
   email, guide URL, gift key, `sent` date, `threadId`. A refused send stays a draft, with a `note`. Commit and
   push `product data/outreach.json` to master.
10. **The message to the owner,** plain words, short: how many new emails went out and to whom, any reminders,
    any replies (who, and what they said), and if fewer than today's allowance, how many short and why. Never
    round a number or report a reply that is not there.
