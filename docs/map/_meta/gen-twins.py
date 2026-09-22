#!/usr/bin/env python3
"""Rebuild the byte-identical twins of the map catalog, or check them.

CLAUDE.md is the ONLY hand-edited entry file. AGENTS.md and routing.md exist so tools that
ignore CLAUDE.md still find the catalog. Two hand-maintained entry files always drift, which
is why these are copies and not documents.

    python docs/map/_meta/gen-twins.py           # rebuild
    python docs/map/_meta/gen-twins.py --check   # exit 1 if a twin has drifted

This replaces gen-twins.sh (removed 2026-09-22). The script was 5 lines of bash, but the
desktop has no bash, so the ONE command the catalog named for rebuilding the twins could not
be run where the map is most likely to be edited. Bytes are copied, never re-encoded, because
"byte-identical" is the property the catalog asserts.
"""
import sys
from pathlib import Path

MAP = Path(__file__).resolve().parent.parent
SOURCE = MAP / "CLAUDE.md"
TWINS = [MAP / name for name in ("AGENTS.md", "routing.md")]


def main(argv):
    source = SOURCE.read_bytes()
    drifted = [t.name for t in TWINS if not t.exists() or t.read_bytes() != source]
    if "--check" in argv:
        if drifted:
            print(f"DRIFTED: {', '.join(drifted)}. "
                  f"Rebuild: python docs/map/_meta/gen-twins.py")
            return 1
        print(f"twins in sync with CLAUDE.md: {', '.join(t.name for t in TWINS)}")
        return 0
    for twin in TWINS:
        twin.write_bytes(source)
    print(f"twins rebuilt from CLAUDE.md: {', '.join(t.name for t in TWINS)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
