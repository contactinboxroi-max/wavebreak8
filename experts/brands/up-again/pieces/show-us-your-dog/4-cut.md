# 4. Cut: show-us-your-dog

Made 2026-12-13 by `python brand/stories/up-again/show-us-your-dog/make_card.py` (reuses the carousel maker's colours, fonts and word
check, and studio.SAFE, read only): `brand/stories/up-again/show-us-your-dog/show-us-your-dog-2026-12-23.jpg`, 1080 by 1920 (a
Story picture; `brand_post.py story` turns the JPEG into a 5 second film). The file name is new in `product data/brand_stories.json`.

Check, real output of `python brand/stories/up-again/show-us-your-dog/make_card.py --check`:
```
  'Up Again' at x 474, y 112
  'Show us your dog' at x 148, y 360
  'on the steps.' at x 258, y 482
  'Any steps, any bed.' at x 238, y 674
  'Send a photo by message.' at x 235, y 849
  'We ask before we share it.' at x 262, y 934
CHECK: ok
dash chr(8211) in words: False; chr(8212): False
file: 100294 bytes, (1080, 1920)
```
The check covers: words_bad (banned words, dash, health words without "ask your vet"), every word's box inside studio.SAFE
(120, 100, 960, 1320), no link, price, review, rating, tag or prize word, size 1080 by 1920, name unused.

Dry run (no --commit; the code prints and returns before sending anything), real output of
`python brand_post.py story brand/stories/up-again/show-us-your-dog/show-us-your-dog-2026-12-23.jpg --brand=up-again`:
```
WOULD POST the Story card show-us-your-dog-2026-12-23.jpg to @upagaindogs (dry run; --commit posts it)
```
`product data/brand_stories.json` was not changed.

The tool's check passes.
