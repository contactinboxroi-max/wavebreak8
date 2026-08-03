# Deploy the wavebreak8 dashboard to Firebase

Live, **event-driven** dashboard:

```
eBay sale/edit/end  --push-->  ebay_notify (webhook, Python fn)
                                   |  writes
                                   v
                               Firestore store/current
                                   |  realtime push
                                   v
                               your browser repaints instantly
```

Pieces: Firebase **Hosting** (UI + Google sign-in) + two **Cloud Functions**
(`store` for signed-in load/manual Sync, `ebay_notify` for eBay's push) +
**Firestore** (live doc the browser subscribes to). Your eBay refresh token lives
in **Secret Manager**, never in the browser. No polling. The page only changes
when eBay actually reports a change.

You run every step below (they need your Google login and billing, which I do not have).

---

## 0. Prereqs
- Firebase CLI installed (`firebase --version` works).
- A Firebase project. Create one at https://console.firebase.google.com
- **Blaze (pay-as-you-go) billing** enabled on that project. Python Cloud
  Functions (2nd gen) require it. Costs ~$0 at this traffic; it's just required.

## 1. Point this folder at your project
```
cd firebase
firebase login
firebase use --add        # pick your project; alias it "default"
```
(That rewrites `.firebaserc`; the placeholder there is fine to leave.)

## 2. Turn on Google sign-in + Firestore
- **Authentication:** console → Build → Authentication → Get started →
  Sign-in method → **Google → Enable → Save.** Hosting domain auto-authorized.
- **Firestore:** console → Build → Firestore Database → **Create database →
  Production mode.** (The `firestore.rules` in this folder locks it to your
  email; only the functions write to it.)

## 3. Store the eBay secrets (production values from your .env)
Run each; paste the value when prompted (input is hidden):
```
firebase functions:secrets:set EBAY_REFRESH_TOKEN   # = EBAY_PRODUCTION_REFRESH_TOKEN
firebase functions:secrets:set EBAY_APP_ID          # = EBAY_PRODUCTION_APP_ID
firebase functions:secrets:set EBAY_CERT_ID         # = EBAY_PRODUCTION_CERT_ID
firebase functions:secrets:set EBAY_DEV_ID          # = EBAY_PRODUCTION_DEV_ID  (verifies eBay's webhook signature)
```
Only your email may read data. To change/allow more, set (comma-separated):
```
firebase functions:secrets:set ALLOWED_EMAILS       # e.g. hugi.liron@gmail.com
```
…then add `"ALLOWED_EMAILS"` to the `secrets=[...]` list in `functions/main.py`.
(Default allowlist is baked in as hugi.liron@gmail.com, so you can skip this.)

## 4. Paste your Firebase web config into the page
```
firebase apps:sdkconfig web
```
Copy `apiKey`, `authDomain`, `projectId`, `appId` into the `firebaseConfig`
object near the top of `public/index.html` (these values are public, not secret).

## 5. Deploy
```
firebase deploy
```
CLI prints your live URL, e.g. `https://YOUR-PROJECT.web.app`.

## 6. Subscribe eBay to push events (one time, AFTER deploy)
The webhook must exist before eBay will accept it, so do this last. From the
project root (where `notifications_setup.py` lives, not this folder):
```
cd ..
python notifications_setup.py https://YOUR-PROJECT.web.app/api/ebay-notify
```
Subscribes to sale / revise / end / list events. Check anytime with:
```
python notifications_setup.py --show
```
Now a sale or edit on eBay pushes to the webhook → Firestore → your open tab
updates on its own, no refresh, no polling.

---

## What runs where
- `public/index.html` - dashboard, served by Hosting. Google sign-in gate; after
  login it subscribes to Firestore `store/current` (**onSnapshot** = live repaint)
  and calls `/api/store` once to seed a fresh pull. The "Sync" button forces a pull.
- `functions/main.py`
  - `store` - verifies ID token + email, pulls a snapshot, writes it to Firestore,
    returns it. Used for the initial load and manual Sync.
  - `ebay_notify` - eBay's webhook. Verifies eBay's notification signature
    (`Base64(MD5(Timestamp+DevID+AppID+CertID))`), then re-pulls a snapshot and
    writes Firestore. This is the "smart" refresh: fires only on real events.
- `firestore.rules` - read only for your email; client writes denied.
- `firebase.json` - rewrites `/api/store`→`store`, `/api/ebay-notify`→`ebay_notify`.

## Notes
- **No polling / no timer.** Refresh is driven by eBay Platform Notifications.
  If you ever want a safety heartbeat (in case a push is missed), add a scheduled
  function calling `write_snapshot("cron")`, left out on purpose per your ask.
- Token scope is inventory + account (no orders). Orders panel would need the
  `sell.fulfillment` scope re-consented.
- Webhook is public but authenticated by eBay's signature (needs `EBAY_DEV_ID`).
  Requests without a valid signature get 401 and never touch eBay.
- Local run of the old single-file version still works: `python dashboard.py`.
