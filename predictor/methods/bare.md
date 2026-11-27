# Reel predictor, bare (no method; the comparison for every version)

The 4 Reels in a set all come from ONE account. Say how each did against that account's normal Reel (its median
views): 1.0 is a normal Reel for this account, 3.0 is three times normal, 0.3 is a third. Across accounts, half of
all Reels land below 1.0 and half above, and about 1 in 4 reaches 2.0 or more.

For each Reel you get `sheet.jpg` (frames with their times written on them, dense in the first 3 seconds) and
`info.json` (length, caption, the words said with times, a rough guess at the kind of sound).

Use your own judgment. Answer only JSON, nothing else:
{"reels": [{"code": "...", "times_normal": number, "rank": 1-4 (1 = best), "why": "one line"}]}
