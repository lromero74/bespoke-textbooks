#!/usr/bin/env python3
"""Print the GitHub Release notes for a version, taken from CHANGELOG.md.   release_notes.py 12.1.0

The CHANGELOG is the single record of what changed; a release must say what changed, not just list its
assets. Fails (exit 1) if the version has no non-empty CHANGELOG section, so a release cannot go out silently.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def section(version):
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    m = re.search(rf"^## \[{re.escape(version)}\][^\n]*\n(.*?)(?=^## \[|\Z)", text, flags=re.M | re.S)
    body = m.group(1).strip() if m else ""
    return m.group(0).split("\n", 1)[0].lstrip("# ").strip() if m else "", body


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    version = sys.argv[1].lstrip("v")
    heading, body = section(version)
    if not body:
        sys.exit(f"release_notes: CHANGELOG.md has no entry for {version}; write what changed before releasing")
    print(f"# From Orbiting Clocks to the Edge of Reality, version {version}\n")
    print(body)
    print("\n---\nThe PDF is attached below. This book is AI-generated (Muse, Claude, Gemini cross-reviewed), so errors may persist. "
          "Books are licensed CC BY-NC-SA 4.0; build code MIT. Full history: [CHANGELOG](https://github.com/lromero74/bespoke-textbooks/blob/main/CHANGELOG.md).")


if __name__ == "__main__":
    main()
