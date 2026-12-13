# 4. Cut: welcome-uadc

Made by `python brand/stories/up-again/welcome-uadc/make_card.py` on 2026-12-13 (reuses the colours, fonts and `words_bad` of
`brand/carousels/up-again/make_cards.py` and `studio.SAFE`, read only). Output:
`brand/stories/up-again/welcome-uadc/welcome-uadc-2026-12-21.jpg`, 1080 x 1920 (the Story size, same as the existing cards in
`brand/drafts/old-man-winter/instagram/`), 116,239 bytes.

The brief writes a dash after "Club". The picture carries none: it reads "Up Again Dog Club" and, on its own line, "UADC for short."

The card now also carries the hand drawn ink dog (scene `sit_front_smile`, `art.get()` of `brand/carousels/up-again/art.py`, read only), laid on the paper by multiply under the last row, 750 px wide at x 165 to 915, y 1148 to 1632; the script checks it clears the words by 30 px and ends above y 1640. Words unchanged; two gaps between rows were tightened (120 to 80, 150 to 80) to leave room for it. The tool's check passes. Check run (the script's own, exits 1 on any problem):
```
size (1080, 1920) safe (120, 100, 960, 1320) last row ends at y 1093
words: Up Again Welcome to the Up Again Dog Club UADC for short. For people with an old dog. Nothing to buy. Reply with your dog's name and age.
picture box (165, 1148, 915, 1632) words end at y 1098
dash: False
PROBLEMS: none
```
The check covers: size 1080 x 1920; every drawn row's bounding box inside studio.SAFE (120, 100, 960, 1320); no em or en dash
(chr(8212), chr(8211)); no banned word (cure, treat, prevent, heal, medicine, arthritis, spine, hip, back injury); no health word
without "ask your vet" (none present); none of steps, link, bio, price, shop, buy now, $, ebay, sale; no digit.

File name `welcome-uadc-2026-12-21.jpg` is not in `product data/brand_stories.json` (checked: no entry with that name).

Dry run (the default; `--commit` was NOT used):
```
$ python brand_post.py story brand/stories/up-again/welcome-uadc/welcome-uadc-2026-12-21.jpg --brand=up-again
WOULD POST the Story card welcome-uadc-2026-12-21.jpg to @upagaindogs (dry run; --commit posts it)
```
`brand_post.py story` returns before any network call when `--commit` is absent (code read: `story()` in `brand_post.py`); the record
file `product data/brand_stories.json` is unchanged. When posted, it goes out as a 5 second still film with silent audio (`still_film`).
