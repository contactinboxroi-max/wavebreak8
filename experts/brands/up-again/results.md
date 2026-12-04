# Up Again: results

Method: `../../04_platforms/METHOD.md`.

## Where the numbers come from
- Instagram Reels: `python brand_post.py status --brand=up-again` once films are posted through the tool; the first two
  were posted by hand, so their numbers are read straight from Meta (`{media}/insights`).
- Followers and posts: the morning message, goal 0 (`python inbox.py`, gauge `brand_account`).

## What they say so far
- 2026-12-02 (first entry, read from Meta about 08:00 UTC): the account has 0 followers and 2 posts, both AI-made
  Reels posted by hand on 2026-12-01 at 19:27 and 19:28 UTC, outside this repo.
  - "Where does your old dog sleep now?": 132 views, 105 reached, skip rate 62.9%, average watch 5.6 s, 0 likes,
    0 shares, 0 saves, 0 comments.
  - "Who lifts their old dog onto the bed every night?": 13 views, 12 reached, skip rate 75%, average watch 4.5 s,
    0 likes, 0 shares, 0 saves, 0 comments.
  Two films, 145 views in all, nothing sent or kept: a starting count, not a finding. Both open on a question to the
  owner of an old dog. **What the next briefs change:** test more than one reason to follow at once
  (`promise.md`), and read skip rate first, then shares and saves for each 100 reached (`../../../social/CLAUDE.md`).
- 2026-12-02 (merge note): two more Reels were posted by hand through Meta's API on 2026-12-02 around 08:20 UTC, both
  AI-made and labelled: "Who lifts their old dog onto the bed every night?" (film A, reel DgcHIduC9HP) and "Does your
  old dog wake you at 2 a.m. to get on the bed?" (film B, reel DgcHNeRCdSq). Four Reels in all. Their numbers are not
  read yet; read them about a day after posting. Records of each film: `pieces/night-pain/`.
- 2026-12-02 evening read (python brand_post.py status --brand=up-again), skip rate first (`carried-over.md`):
  - B "Does your old dog wake you at 2 a.m. to get on the bed?": 177 views, 118 reached, skip 36.4%, average watch 5.2 s, 0 shares, 0 saves.
  - A "Who lifts their old dog onto the bed every night?": 137 views, 108 reached, skip 59.4%, average watch 4.7 s, 0 shares, 0 saves.
  - Film 3 "Where does your old dog sleep now?": 132 views, skip 62.9%. Film 1 (same caption as A): 27 views, skip 59.1%.
  - Lean, not a finding: B holds viewers best (skip 36.4% against 59 to 63%) and reached most; it is the pain at night shape. Nothing was sent or kept by anyone yet. Read again after 24 hours from posting (2026-12-03).
- 2026-12-03 read at 24 hours and more (python brand_post.py status --brand=up-again, 21:45 UTC), skip rate first:
  - B "2 a.m.": 194 views, 129 reached, skip 38.3%, average watch 5.2 s, 0 shares, 0 saves. Still the lowest skip.
  - climb-again (posted 2026-12-02 21:03 UTC): 134 views, 107 reached, skip 42.1%, average watch 7.9 s (the longest
    watch of the seven), 0 shares, 0 saves.
  - A "every night": 142 views, 109 reached, skip 58.9%, 4.9 s. Film 3 "floor": 136 views, skip 62.3%, 5.5 s.
    Film 1 "back": 41 views, skip 58.6%, 6.8 s.
  - c-her-hand (18:17 UTC) and e-he-waits (18:46 UTC, 2026-12-02): 3 views each, reach 2 and 3. Both went out by a
    one-off call 30 minutes apart; e-he-waits was meant for 2026-12-03 01:00 UTC. Why they were barely shown is not
    known; a guess, not a finding: two posts 30 minutes apart, or Instagram held them back.
  - Which shape led: B, the pain at night (skip 38.3%), then climb-again, the problem to a fix (42.1%, longest watch).
    Seven films, 653 views, nobody has sent or saved one yet.
- 2026-12-04 (the owner's screenshots of the Instagram app, B "2 a.m." Reel insights, Audience tab, about 10:28 UTC):
  100% non-followers. Country: Iran 67%, United States 4.4%, Turkey 3.8%, India 3.3%, United Kingdom 2.7%. Gender:
  women 73.2%, men 26.8%. Age: 13 to 17 2.2%, 18 to 24 19.2%, 25 to 34 30.8%, 35 to 44 22%, 45 to 54 11%, 55 to 64
  6%, 65 and over 8.8%. 1 like, 0 comments, 0 reposts, 0 sends, 0 saves. The API returns no country for this account
  (asked the same day). Reading: about 6 of B's 129 people reached were in the US, where the steps ship; its skip rate
  was measured mostly on people who cannot buy. One film; what it means for the funnel: `funnel.md`, layer 1, leak 3.
- 2026-12-04 (the owner's screenshots, climb-again Reel insights, Audience tab, about 10:30 UTC): 100% non-followers.
  Country: Germany 15.2%, United Kingdom 12.9%, Netherlands 8.3%, United States 6.8%, Turkey 6.1%. Gender: women 87.5%,
  men 12.5%. Age: 13 to 17 6.8%, 18 to 24 13.6%, 25 to 34 10.6%, 35 to 44 8.3%, 45 to 54 25%, 55 to 64 25.8%, 65 and
  over 9.8%. 3 likes, 0 comments, 0 reposts, 0 sends, 0 saves. Reading: about 7 of its 107 people reached were in the
  US. Two films read, both about 5% to 7% US: posted at 3:20 a.m. US Eastern (B) the viewers were mostly in Iran;
  posted at 4:03 p.m. US Eastern (climb-again) mostly in Europe, and older (45 to 64: 50.8%) and more often women.
- 2026-12-04 (the owner's screenshots, will-she-use Reel insights, Audience tab, about 10:37 UTC): 100% non-followers.
  Country: United States 43.3%, India 22%, Australia 10.2%, Canada 6.3%, Philippines 4.7%. Gender: women 82.8%, men
  17.2%. Age: 13 to 17 52.8%, 18 to 24 24.4%, 25 to 34 15%, 35 to 44 4.7%, 45 to 54 1.6%, 55 to 64 1.6% (65 and over
  below the screen; the six shown add to 100.1%). 1 like, 0 comments, 0 reposts, 0 sends, 0 saves. Reading: about 46 of
  its 106 people reached were in the US, but 77.2% of all its viewers were under 25. Three films read, three different
  crowds: B (3:20 a.m. US Eastern, AI scene) Iran and ages 25 to 44; climb-again (4:03 p.m., AI scene) Europe and ages 45
  to 64; will-she-use (8:07 p.m., product photo and text cards, no AI) the US and teenagers. Why is not known.
