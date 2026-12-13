# 4. Cut: show-us-your-dog

Made 2026-12-13 by `python brand/stories/up-again/show-us-your-dog/make_card.py` (reuses the carousel maker's colours, fonts and word
check, and studio.SAFE, read only): `brand/stories/up-again/show-us-your-dog/show-us-your-dog-2026-12-23.jpg`, 1080 by 1920 (a
Story picture; `brand_post.py story` turns the JPEG into a 5 second film). The file name is new in `product data/brand_stories.json`.
The card carries the hand drawn ink dog beside the steps (scene `pair_sit`, `art.get()` of `brand/carousels/up-again/art.py`, read only), laid on the paper by multiply under the last row, 1080 px wide, y 1118 to 1503; the script checks it clears the words by 30 px and ends above y 1640. Words and their layout are unchanged.

Check, real output of `python brand/stories/up-again/show-us-your-dog/make_card.py --check`:
```
  'Up Again' at x 474, y 112
  'Show us your dog' at x 148, y 360
  'on the steps.' at x 258, y 482
  'Any steps, any bed.' at x 238, y 674
  'Send a photo by message.' at x 235, y 849
  'We ask before we share it.' at x 262, y 934
picture box (0, 1118, 1080, 1503) words end at y 978
CHECK: ok
dash chr(8211) in words: False; chr(8212): False
file: 141876 bytes, (1080, 1920)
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
