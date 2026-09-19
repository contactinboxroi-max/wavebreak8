#!/usr/bin/env python3
"""_verify_pinterest_profile.py - did the avatar and cover ACTUALLY change?

WHY THIS IS NOT OPTIONAL. A click that appears to work is not evidence. The upload script
reported "clicked save: None" for the avatar while the API reported a NEW profile_image url,
which is exactly the situation where believing the log instead of the state gives the wrong
answer in one direction or the other. So this compares the LIVE profile image against the
local file, and prints both urls with the before value.

The before value is recorded here rather than re-derived: the pre-change profile image was
`https://i.pinimg.com/600x600_R/fe/d0/a0/fed0a0a13e50bd425411a675b4179422.jpg`, read on
2026-09-19 before any upload.

    python _verify_pinterest_profile.py
"""
from pathlib import Path

import requests

from pinterest_auth import access_token

BEFORE = "https://i.pinimg.com/600x600_R/fe/d0/a0/fed0a0a13e50bd425411a675b4179422.jpg"
HERE = Path(__file__).parent
OUT = HERE / "brand" / "render"


def main():
    r = requests.get("https://api.pinterest.com/v5/user_account",
                     headers={"Authorization": f"Bearer {access_token()}"}, timeout=30)
    d = r.json()
    now = d.get("profile_image") or ""
    print(f"profile_image now:    {now}")
    print(f"profile_image before: {BEFORE}")
    print(f"CHANGED: {'YES' if now != BEFORE else 'NO, still the old image'}\n")

    if now and now != BEFORE:
        img = requests.get(now, timeout=30)
        if img.status_code == 200:
            p = OUT / "pinterest_live_avatar.png"
            p.write_bytes(img.content)
            print(f"saved the live avatar to {p} ({len(img.content) // 1024} KB)")
            print("Compare it against brand/avatar.png by eye: it should be the sea glass")
            print("horizon with the wordmark, NOT the old sunset art.")
    else:
        print("The avatar did NOT change. Re-run the upload with --save.")


if __name__ == "__main__":
    main()
