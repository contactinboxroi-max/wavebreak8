# Up Again: the first three Meta ads (2026-12-01)

The owner: "Yes, traffic", then chose Meta still ads, Google free listings and organic Reels. These are the Meta
stills, built by the rules in `docs/marketing/meta.md` "Before a paid ad": stills before film, one idea per ad, each in
its own ad set, each naming the belief it speaks to (`docs/upagain-necessary-beliefs-2026-12-01.md`), each line given
its small ask. Why these lines: research/findings/2026-12-01-q-0173.md (the running ads for dog stairs).

Pictures: `brand/upagain/ads/` (1080 x 1350). Link: https://upagaindogs.pages.dev/?src=meta-<ad> (from 2026-12-02; the old upagain-al6.pages.dev was deleted on 2026-12-03).

| Ad | Picture | Belief | Primary text | Headline |
|---|---|---|---|---|
| 1 lifting | the bedtime photo (AI made, from Petfairs' photo), "Still lifting your old dog onto the bed?" | 8: steps beat lifting | "Still lifting your old dog onto the bed every night? Soft foam steps let a small older dog walk up on its own. 4 steps, 18 in to the top, for dogs up to 25 lb. Your dog uses them within 14 days, or your money back. Keep the steps." | Back on the bed. On its own. |
| 2 promise | the grey steps, "Your dog uses them within 14 days. Or your money back. Keep the steps." | 1: my dog will use them | "Worried your dog won't use steps? Most walk straight up; some need a few days and a few treats. We send a simple three day plan with every order. If your dog isn't going up on its own within 14 days, you get your money back, and you keep the steps." | Uses them, or your money back |
| 3 height | the grey steps with the 18 in mark, "Measure your bed, floor to mattress top." | 3: they reach my bed | "Before you buy steps, measure your bed: floor to the top of the mattress. These are 18 in to the top step, so beds up to about 23 in suit them. Soft foam, a cover that zips off for the wash, for small dogs up to 25 lb. Free shipping from the USA." | Check your bed in ten seconds |

**Small asks (top to bottom):** ad 1: picture a nightly lift (the question), see the dog do it alone, check the size,
take the promise, tap. Ad 2: name your own worry, picture day one with treats, take the promise, tap. Ad 3: go measure
(a real action), compare with 18 and 23 in, check your dog's weight, tap.

**Every claim is on the product's record:** 4 steps, 18 in top, beds up to about 23 in, small dogs up to 25 lb
(`docs/older-dog-offer-2026-12-01.md`, q-0171), washable zip cover, free US shipping, the 14 day promise
(`cloudflare/upagain/public/policies.html`), the three day plan (`thanks.html`). "Most walk straight up" rests on
owners' reviews (q-0165, q-0170), not a count; say "many" if the owner prefers.

**The test (proposed, the owner's yes):** each ad in its own ad set, $5 a day for 7 days, US, people 35 and over,
no other targeting. Stop an ad at $40 spent with no sale (one sale nets $42.52 before PayPal's fee). Sales are read
from PayPal, since the site has no tracking (since 2026-12-03 the page also counts visits, orders opened and paid, as
plain totals: `python gift_counts.py --up-again`; an ad's ?src= tag is kept only once it is added to the counter's list in
`cloudflare/upagain/functions/count.js`). Built PAUSED with `meta_ad.py`; only the owner switches them on.

**Page:** made 2026-12-01 in the owner's Chrome (owner: "ok new accounts"): Up Again, Pet Supplies, id 61596717167592,
https://www.facebook.com/profile.php?id=61596717167592, with the wordmark (`brand/upagain/profile.png`) and the bedtime
cover (`brand/upagain/cover.jpg`). No Instagram yet (making one needs the owner's sign up and code).

**Blocked by the charter:** dial META_AD reads never (owner, 2026-11-16: "no more paid ads", "Paid ads can resume
once I'm getting consistent sales"). The last ad, for the mask page: 369 visits, 1 buy tap, 0 payments. Nothing is
built until the owner says yes to an exception for these three ads. Owner, 2026-12-01: "no ads yet. we start
organically. ads later." Held for later.

**Open question for the owner:** ad 1's photo is AI made. The page shows it without a label (owner: "Keep it");
Meta may add its own "AI info" label.
