# Posting an Up Again carousel by hand in the Instagram app, then recording it

Why by hand: the owner refused putting the carousel pictures on the website, so `carousel_post.py post` (which needs
public picture addresses) cannot post, and the Instagram app in BlueStacks has no Schedule option. Each approved
carousel is posted by hand in the app on its day, then recorded with `carousel_post.py record` so the plan's checks,
the charter limit counting and the day 30 read can see it. The plan this serves is
`docs/instagram-community-source-plan-2026-12-13.md` (section 8, Progress).

## The four carousels

| Piece | Slot (UTC) | Slot (Israel) | Music (owner 2026-12-13: "Mix it up. Choose whatever you find fits each carousel best") |
|---|---|---|---|
| lift-ramp-or-steps | 2026-12-21 18:00 | 20:00 | "Sunshine Of Life" (Global Genius) |
| will-he-use-them | 2026-12-22 18:00 | 20:00 | "Hush Little Baby (Instrumental)" (Ella Joy Meir) |
| measure-before-you-pick | 2026-12-22 21:00 | 23:00 | "Space (Instrumental)" (Global Genius) |
| slide-wobble-price | 2026-12-23 18:00 | 20:00 | "Constantly (Instrumental)" |

Cards: `brand/carousels/up-again/<piece>/card-N.jpg`. Caption: the `## Caption` section of
`experts/brands/up-again/pieces/<piece>/5-check.md`. The app's music list changes. If a track is missing on the day,
take another calm instrumental from For you and record which one in the plan's Progress. Nothing with words (lyrics)
is ever chosen.

## 1. Before posting (nothing is touched yet)

1. Check the date: `curl -sSI https://api.ebay.com | grep -i ^date`. Post in the slot above, not earlier.
2. `python carousel_post.py post <piece>` (a dry run, sends nothing). Every line must say ok. It checks the six
   stages, the yes in `6-yes.md`, the dial, the cards, the caption words, the daily limit and gap, and "not posted
   before". Its "addresses" line is not checked in a dry run; ignore that one, nothing is deployed.
3. slide-wobble-price only: card 3 shows a price. It must still equal the live page and `pay.js` (one set $69, two sets
   $119: `cloudflare/upagain/functions/pay.js`, `cloudflare/upagain/public/dog-stairs-for-older-dogs.html`). If it
   differs, stop and tell the owner; do not post.
4. Charter: at most 4 posts a day on @upagaindogs (US Eastern day), at least 50 minutes apart
   (`up_again_posts_per_day`, `social_post_min_gap_minutes`; `python charter.py`). Read what is scheduled with
   `python reel_schedule.py list` and what has posted in `product data/brand_posts.json` (and Stories in
   `product data/brand_stories.json`), and keep the gap to the nearest of them.
5. No Up Again film within 2 hours either side of a who-test film
   (`experts/brands/up-again/who-film-test.md`, line 67: "No other Up Again film is posted within 2 hours either side
   of a test film"; line 3 lists the six test slots). Read the who-test rows in `python reel_schedule.py list`. If one is within 2 hours,
   move the carousel and tell the owner.

## 2. BlueStacks

- The app is already signed in as @upagaindogs. Never type a password. If a "Save your login info" sheet sits over
  Settings, never tap Save or Not now on it, and tell the owner.
- BlueStacks 5 may open on the second monitor: use `switch_display`. Computer use access must be requested for
  BlueStacks 5 first.
- ADB: `C:\Program Files\BlueStacks_nxt\HD-Adb.exe connect 127.0.0.1:55736`. The port is
  `bst.instance.Rvc64.status.adb_port` in `C:\ProgramData\BlueStacks_nxt\bluestacks.conf`; it changes after a restart,
  so read it again each time.
- Push the cards in REVERSE order (card-N first, card-1 last) so card 1 is the first tile after the camera tile. Use
  `MSYS_NO_PATHCONV=1` in Git Bash:
  `adb push brand/carousels/up-again/<piece>/card-N.jpg /sdcard/Pictures/ua-<piece>-card-N.jpg`
- After each push: `adb shell am broadcast -a android.intent.action.MEDIA_SCANNER_SCAN_FILE -d file:///sdcard/Pictures/ua-<piece>-card-N.jpg`
- In the app: tap + (left nav), tap Select. Tap card 1 TWICE (the first tap after Select only previews it), then each
  next card once. Zoom in and check the numbered badges read 1 to N in order. The grid scrolls: check again after any
  scroll (scroll with `left_click_drag`).
- Next. The editor shows a Suggested audio chip at the top: it is NOT attached unless + is tapped. Open the Audio tool
  (bottom toolbar) and choose the music from the list. Next.
- A "Sharing posts" notice may appear. It is information only: tap OK.
- Caption box: paste the caption text exactly as it is in `5-check.md` under `## Caption`. Leave Add AI label off (the
  cards are drawn, not AI). No tags, no location. Audience: Everyone. More options: no Facebook sharing, no Story
  sharing, Boost off.
- There is no Schedule option: Share posts at once, so do this at the slot time.

## 3. After Share

1. Wait for the upload to finish. Open the post. Count the slides (must equal the cards), check the caption and that
   the music plays.
2. Copy the post's address (Share, Copy link), or read its code from the address.
3. Record it. Dry run first, read every line, then commit:
   `python carousel_post.py record <piece> <permalink-or-code>`
   `python carousel_post.py record <piece> <permalink-or-code> --commit`
   It looks the post up in the account's last 50 posts (a read only Graph API call, no new credentials), refuses a
   media that is not a CAROUSEL_ALBUM or has a different number of children than the piece has cards, reports (does
   not refuse) a caption that differs, and writes the row to `product data/brand_posts.json` with `kind` "carousel" and
   `by_hand` true. The row's time is Instagram's own time for the post. It posts nothing.
4. Write the post into the plan's Progress (`docs/instagram-community-source-plan-2026-12-13.md`, section 8): the
   piece, the time, the address, the music chosen (say if it was not the planned one), and any caption difference.
5. Nothing is committed to git by the recording command; commit the record and the plan as the plan says.

## If something goes wrong

- Wrong card order or a slide missing: delete the post by hand in the app at once (there is no delete through the API), and post again only after telling
  the owner.
- The record command cannot find the post: the address was copied from another account or the post is older than 50
  posts. Check the code, or ask for the permalink again.
- Never type a password, key or token anywhere in this recipe.
