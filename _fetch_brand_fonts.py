#!/usr/bin/env python3
"""_fetch_brand_fonts.py - download the OFL display-font candidates into brand/fonts/.

WHY FONTS LIVE IN THE REPO AT ALL. Every compose script today asks Pillow for a
WINDOWS font by name (impact.ttf, ariblk.ttf). On Linux those names do not exist,
so .claude/hooks/session-start.sh symlinks them onto Liberation Sans, which means
"Impact" renders as a NON-CONDENSED face and every title is a different width on
the two machines. That is silent drift in a brand asset. A font that ships in the
repo and is loaded by PATH renders identically everywhere.

Candidates are all SIL Open Font License 1.1, so they are redistributable and the
license travels with them. Three, because the owner picks at the render-off.

    python _fetch_brand_fonts.py
"""
from pathlib import Path

import requests

FONT_DIR = Path(__file__).parent / "brand" / "fonts"
FONT_DIR.mkdir(parents=True, exist_ok=True)

RAW = "https://raw.githubusercontent.com/google/fonts/main/ofl"

# short name -> (repo path, filename)
CANDIDATES = {
    "archivo-black":   ("archivoblack/ArchivoBlack-Regular.ttf",
                        "ArchivoBlack-Regular.ttf"),
    "anton":           ("anton/Anton-Regular.ttf",
                        "Anton-Regular.ttf"),
    "barlow-condensed": ("barlowcondensed/BarlowCondensed-ExtraBold.ttf",
                         "BarlowCondensed-ExtraBold.ttf"),
}


def get(url):
    r = requests.get(url, timeout=60, headers={"User-Agent": "Mozilla/5.0"})
    r.raise_for_status()
    return r.content


def main():
    for short, (path, fname) in CANDIDATES.items():
        dest = FONT_DIR / fname
        if dest.exists() and dest.stat().st_size > 10_000:
            print(f"  have  {fname}")
            continue
        try:
            dest.write_bytes(get(f"{RAW}/{path}"))
        except Exception as e:
            print(f"  FAIL  {fname}: {e}")
            continue
        print(f"  got   {fname}  {dest.stat().st_size // 1024} KB")

    lic = FONT_DIR / "OFL.txt"
    if not lic.exists():
        lic.write_bytes(get(f"{RAW}/archivoblack/OFL.txt"))
        print("  got   OFL.txt")


if __name__ == "__main__":
    main()
    print(f"\nfonts in {FONT_DIR}")
