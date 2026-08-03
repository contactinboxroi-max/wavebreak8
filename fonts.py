#!/usr/bin/env python3
"""fonts.py - resolve a font by its Windows filename on any platform.

Every compose_*_images.py script was written on Windows and asks for fonts by
their Windows filename ("arialbd.ttf"). That hardcoded C:/Windows/Fonts, which
made all 20 of them unrunnable anywhere else. This maps the same logical names
onto whatever the current machine actually has.

    from fonts import font
    f = font("arialbd.ttf", 64)

Run it directly to see what resolves on this machine BEFORE composing anything:

    python3 fonts.py

WHY THE SUBSTITUTIONS ARE SAFE HERE, mostly. macOS ships genuine Arial, Arial
Bold, Arial Black and Impact in /System/Library/Fonts/Supplemental, so the Mac
renders with the SAME faces Windows used and the output matches. Linux has no
Arial, so it falls back to Liberation Sans, which is metric-compatible with
Arial (same advance widths, so line breaks and text widths land identically)
though the letterforms differ slightly.

The two fonts with NO free metric-compatible twin are Segoe UI and Calibri, both
Windows-only. They are referenced ONLY by compose_video.py, which already tried
them as second and third choices behind Arial, so in practice nothing depended
on them. They fall back to the Arial line.

Checkmarks are drawn with line primitives, not glyphs (see docs/building-kits.md),
so none of this risks a missing-glyph box.

NEVER silently returns a default bitmap font. A wrong-size bitmap font does not
look like an error, it looks like a ruined image, and it would be discovered
after upload. Unresolvable fonts raise instead.
"""
import os
import sys
from functools import lru_cache
from pathlib import Path

from PIL import ImageFont

# Ordered candidates per logical Windows filename. First hit wins, so genuine
# same-face matches come before metric-compatible substitutes, which come before
# merely-similar ones.
ALIASES = {
    "arial.ttf": ["Arial.ttf", "Arial.ttc", "LiberationSans-Regular.ttf",
                  "DejaVuSans.ttf", "FreeSans.ttf", "Helvetica.ttc"],
    "arialbd.ttf": ["Arial Bold.ttf", "Arial-Bold.ttf", "Arial Bold.ttc",
                    "LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf",
                    "FreeSansBold.ttf", "Helvetica.ttc"],
    "ariblk.ttf": ["Arial Black.ttf", "Arial-Black.ttf", "Arial Black.ttc",
                   "LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf",
                   "FreeSansBold.ttf"],
    "impact.ttf": ["Impact.ttf", "Impact.ttc", "LiberationSans-Bold.ttf",
                   "DejaVuSans-Bold.ttf", "FreeSansBold.ttf"],
    # Windows-only faces. compose_video.py already treated these as fallbacks
    # behind Arial, so mapping them onto the Arial line loses nothing.
    "segoeui.ttf": ["Helvetica.ttc", "Arial.ttf", "LiberationSans-Regular.ttf",
                    "DejaVuSans.ttf"],
    "segoeuib.ttf": ["Arial Bold.ttf", "Helvetica.ttc", "LiberationSans-Bold.ttf",
                     "DejaVuSans-Bold.ttf"],
    "calibrib.ttf": ["Arial Bold.ttf", "Helvetica.ttc", "LiberationSans-Bold.ttf",
                     "DejaVuSans-Bold.ttf"],
}

SEARCH_DIRS = [
    # Explicit override wins, for a machine with fonts somewhere unusual.
    os.environ.get("WAVEBREAK_FONT_DIR", ""),
    # Windows, where all of this came from.
    "C:/Windows/Fonts",
    # macOS. Supplemental is where 10.15+ keeps Arial, Arial Black and Impact.
    "/System/Library/Fonts/Supplemental",
    "/System/Library/Fonts",
    "/Library/Fonts",
    os.path.expanduser("~/Library/Fonts"),
    # Linux.
    "/usr/share/fonts",
    "/usr/local/share/fonts",
    os.path.expanduser("~/.fonts"),
    os.path.expanduser("~/.local/share/fonts"),
]


@lru_cache(maxsize=1)
def _index():
    """Map lowercase filename -> full path, for every font dir that exists.

    Built once. Directories are searched in SEARCH_DIRS order and the first
    occurrence of a filename wins, so an override dir beats a system one.
    """
    found = {}
    for d in SEARCH_DIRS:
        if not d:
            continue
        base = Path(d)
        if not base.is_dir():
            continue
        for ext in ("*.ttf", "*.ttc", "*.otf", "*.TTF", "*.TTC", "*.OTF"):
            for p in base.rglob(ext):
                found.setdefault(p.name.lower(), str(p))
    return found


@lru_cache(maxsize=256)
def resolve(name):
    """Return a usable font file path for a Windows font filename.

    Tries the exact name first, so Windows keeps hitting its own file, then the
    alias chain. Raises with a readable explanation rather than falling back to
    a default bitmap font.
    """
    idx = _index()
    for cand in [name] + ALIASES.get(name.lower(), []):
        hit = idx.get(cand.lower())
        if hit:
            return hit
    searched = [d for d in SEARCH_DIRS if d and Path(d).is_dir()]
    raise OSError(
        f"No font found for {name!r}.\n"
        f"Tried: {', '.join([name] + ALIASES.get(name.lower(), []))}\n"
        f"Searched: {', '.join(searched) or '(no font directories exist)'}\n"
        f"Fix: install the font, or point WAVEBREAK_FONT_DIR at a directory "
        f"containing it."
    )


def font(name, size):
    """Drop-in replacement for the old per-script helper."""
    return ImageFont.truetype(resolve(name), size)


def main():
    idx = _index()
    dirs = [d for d in SEARCH_DIRS if d and Path(d).is_dir()]
    print(f"platform: {sys.platform}")
    print(f"font dirs found ({len(dirs)}): {', '.join(dirs) or 'NONE'}")
    print(f"font files indexed: {len(idx)}\n")

    bad = 0
    for name in sorted(ALIASES):
        try:
            path = resolve(name)
            exact = Path(path).name.lower() == name.lower()
            print(f"  {'ok  ' if exact else 'sub '} {name:14} -> {path}")
        except OSError as e:
            bad += 1
            print(f"  FAIL {name:14} -> {str(e).splitlines()[0]}")
    print()
    if bad:
        print(f"{bad} font(s) unresolvable. compose scripts will fail on those.")
        sys.exit(1)
    print("All fonts resolve. 'sub' means a substitute face, not the original.")
    sys.exit(0)


if __name__ == "__main__":
    main()
