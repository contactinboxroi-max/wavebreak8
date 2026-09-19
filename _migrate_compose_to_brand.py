#!/usr/bin/env python3
"""_migrate_compose_to_brand.py - point the older compose scripts at brand.py.

THE LAZY PATH, AND IT IS ALSO THE SAFE ONE. A full rewrite of 19 compose scripts would risk
the copy, the claims and the layout logic, which are the valuable parts and the parts a
migration must not touch. Instead each script keeps its OWN constant names and its OWN
`font()` helper, and those two things are re-pointed at brand.py:

    TEAL = (14, 165, 233)                 ->  TEAL = B.col("deep")
    def font(name, size):                 ->  def font(name, size):
        return ImageFont.truetype(...)            return B.display(size) if "impact" ...

So every OTHER line of every script still works, unchanged, and the palette becomes a ROLE
LOOKUP rather than a hardcoded tuple. One constant (`brand.ACTIVE`) then re-skins all of them.

THE COLOUR MAPPING IS BY JOB, NOT BY APPEARANCE, and the band mappings are the load-bearing
ones. Every one of these constants is used as a band BEHIND WHITE TEXT somewhere:

    TEAL / DEEP / NAVY  ->  deep   (white on it is 12.01:1; the old teals were 2.49 to 3.79:1)
    RED                 ->  deep   (the old red CTA is not a brand colour, and gold would need
                                    the text flipped to ink, which this cannot do safely)
    YELLOW              ->  gold   (carries INK text in every use, which is 8.26:1)
    GREEN               ->  good   (checkmarks)
    INK / GREY / LINE   ->  ink / ink_soft / surface_alt

RED MAPS TO DEEP RATHER THAN GOLD, DELIBERATELY. Gold is the brand accent and would be the
prettier answer, but the red bands carry WHITE text, and white on gold is 1.9:1, which is worse
than the red it replaces. Mapping it to deep keeps every existing text colour valid. The CTA
bands lose their urgency colour, which is a real cost and is noted in the report rather than
hidden.

IDEMPOTENT: a file that already imports brand is skipped.

    python _migrate_compose_to_brand.py            # dry run, lists what would change
    python _migrate_compose_to_brand.py --commit
"""
import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent

# Old constant name -> brand role. Sourced from a grep of every compose script, so this list
# covers what is actually there rather than what might be.
COLOUR_ROLES = {
    "TEAL": "deep",
    "DEEP": "deep",
    "NAVY": "deep",
    "RED": "deep",
    "YELLOW": "gold",
    "GOLD": "gold",
    "GREEN": "good",
    "INK": "ink",
    "GREY": "ink_soft",
    "LINE": "surface_alt",
    "WHITE": "surface",
}

FONT_HELPER = '''def font(name, size):
    """Brand faces, resolved by the brand loader.

    MIGRATED 2026-09-19. The old version asked for `C:/Windows/Fonts/<name>`, which on Linux
    does not exist, so Pillow silently fell back to a bitmap face and every title rendered at
    roughly a fifth of the intended width with no error. brand.load() fails loud instead, and
    the display face ships in the repo so both machines render the same width.
    """
    low = name.lower()
    if "impact" in low or "ariblk" in low or "black" in low:
        return B.display(size)
    return B.text(size, bold=("bd" in low or "bold" in low))
'''

PALETTE_RE = re.compile(
    r"^(?P<indent>[A-Z][A-Z_0-9]*)\s*=\s*\((?:\s*\d+\s*,){2}\s*\d+\s*\)(?P<comment>\s*#[^\n]*)?$",
    re.MULTILINE,
)
FONT_DEF_RE = re.compile(
    r"def font\(name, size\):\n(?:[ \t]+.*\n|\n)*?(?=\ndef |\nclass |\nif __name__|\Z)",
    re.MULTILINE,
)


def migrate(text, name):
    """(new_text, notes). Returns the text unchanged when nothing applies."""
    notes = []
    if "import brand" in text:
        return text, ["already on brand.py"]

    # 1. the import, placed right after the PIL import so it reads naturally.
    m = re.search(r"^from PIL import[^\n]*\n", text, re.MULTILINE)
    if not m:
        return text, ["NO PIL IMPORT, skipped"]
    inject = ("\nimport brand as B\n\n"
              "# The active palette. ONE constant in brand.py re-skins every script that uses\n"
              "# these roles, which is why they are lookups rather than tuples now.\n"
              "V = B.ACTIVE\n")
    text = text[:m.end()] + inject + text[m.end():]
    notes.append("added the brand import")

    # 2. constants that ARE colour tuples become role lookups. Anything else is left alone.
    def sub(mo):
        key = mo.group("indent")
        role = COLOUR_ROLES.get(key)
        if not role:
            return mo.group(0)
        notes.append(f"{key} -> {role}")
        return f'{key} = B.col("{role}", V)'
    text, n = PALETTE_RE.subn(sub, text)
    if n == 0:
        notes.append("no colour constants matched")

    # 3. the font helper.
    if "def font(name, size):" in text:
        text = FONT_DEF_RE.sub(FONT_HELPER, text, count=1)
        notes.append("font() now uses the brand loader")
    else:
        notes.append("no font() helper found")

    return text, notes


def main():
    ap = argparse.ArgumentParser(description="Point compose scripts at brand.py")
    ap.add_argument("--commit", action="store_true")
    a = ap.parse_args()

    # GLOB WIDENED 2026-09-19. THE FIRST VERSION WAS `compose_*images*.py` AND IT MISSED THREE
    # SCRIPTS, because their names do not contain "images":
    #   compose_dive_light_gallery.py    six of dive-light's eight gallery frames
    #   compose_dive_nav_hero_clean.py   the dive-nav test asset
    #   compose_video.py                 EVERY listing video and its end card
    # So "19 files migrated" was true and the migration was still INCOMPLETE, which is the same
    # shape as a green verify that checks the wrong fields: the number was right about the scope
    # it looked at and silent about the scope it did not. A filename convention is not a
    # guarantee of coverage, so this now matches every compose script and lets the idempotency
    # check skip the ones already done.
    targets = sorted(p for p in HERE.glob("compose_*.py")
                     if "brand" not in p.name and "pin" not in p.name)
    print(f"{len(targets)} compose script(s) to check\n")
    changed = 0
    for p in targets:
        src = p.read_text(encoding="utf-8")
        out, notes = migrate(src, p.name)
        if out == src:
            print(f"  SKIP  {p.name:40} {', '.join(notes)}")
            continue
        changed += 1
        print(f"  {'WROTE' if a.commit else 'WOULD'} {p.name:40} {', '.join(notes)}")
        if a.commit:
            p.write_text(out, encoding="utf-8")

    print(f"\n{changed} file(s) {'migrated' if a.commit else 'would change'}")
    if not a.commit:
        print("Re-run with --commit, then render every script and check the frames.")


if __name__ == "__main__":
    main()
