# Pinterest Standard access: the third demo video (written 2026-10-05)

## Why a third one
Pinterest turned the request down on 2026-10-05 (email from pinbot, and a support reply from
Omaira on ticket "Standard access request for app 1594926, resubmitted September 26"). Their
reason: the video showed the sign-in and permissions, but not the app actually using Pinterest.
They asked for ONE continuous video that shows both:
1. The complete sign-in: Pinterest login, the permissions screen, granting access, and returning
   to the app.
2. The app making real Pinterest calls and showing the result, "for example, retrieving boards or
   creating a Pin and then verifying the result on Pinterest".

The 2026-09-26 video showed a boards list printed in a terminal. This one also creates a pin and
then shows that pin on pinterest.com. Today's trial access can only create a pin in Pinterest's
test area (the sandbox). A sandbox pin is visible to you, the account that made it, when you are
signed in, and to nobody else (`growth_sop.md`, the correction of 2026-09-26). That has been read
through the API but not yet seen on the website itself, so step 8 is the first time.

## Where it runs
On your desktop, in the wavebreak8 folder, because the sign-in comes back to
`http://localhost:8080/callback` on the same computer. The `.env` there already holds the
Pinterest app id, secret and redirect address (the 2026-09-26 demo used them).

## Before you record (nothing here is in the video)
1. Get the latest copy: in the wavebreak8 folder, run `git pull`.
2. In your browser, sign out of Pinterest, so the login screen appears in the video.
3. Open a terminal in the wavebreak8 folder, and make the text large enough to read.
4. Get a screen recorder ready for the WHOLE screen (on Windows: Snipping Tool, Record,
   then draw the box over the whole screen). One take, no cuts, no edits.

## Record, in one take
5. Run:
   `python pinterest_scope_grant.py url --serve --sandbox`
   The browser opens Pinterest's sign-in. Sign in as the wavebreak8 account. The permissions
   screen appears: click **Give access**. The browser comes back to the app's page on
   localhost, and the terminal prints GRANTED SCOPES. Let both stay on screen for 2 seconds.
6. Run:
   `python marketing_pins_post.py --sandbox --list-boards`
   It prints the boards the app can see, including "Wavebreak8 Sandbox Test".
7. Run:
   `python marketing_pins_post.py --designs --sandbox --commit --max 1 --board-id 1124774144377498501`
   It creates one pin and reads it back: you will see the answer 201, then the read-back of its
   board and link, and the new pin's id.
8. Switch to the browser, go to pinterest.com, open your profile, then the board
   "Wavebreak8 Sandbox Test". Open the newest pin and let its picture and title stay on screen.
   It is the same pin the terminal just printed.
9. Stop the recording.

If step 8 does not show the pin, stop there and tell Claude: do not submit a video where the
last step fails.

## Submit
10. In the Pinterest developer portal: My apps, app 1594926, **Upgrade**, and attach the new
    video. Keep the same privacy policy link as before.
11. Reply to Omaira's support email in one or two lines: a new continuous video is attached to
    the upgrade request, showing the full sign-in and the app creating a pin and verifying it
    on Pinterest.

## Afterwards
- The test pin stays on the "Wavebreak8 Sandbox Test" board, seen only by you. Deleting it is
  yours, whenever you like.
- When Pinterest answers, tell Claude. With Standard access, `marketing_pins_post.py` posts
  live pins and the 2-a-day pin target starts counting.
