#!/usr/bin/env python3
"""Source checks for the book (no PDF needed).  python3 check_book.py   (or: make check)

Catches the mistakes we actually made while editing: dangling cross-references after a
renumbering, missing or orphaned images, missing alt text, chapters without exactly two
Quick Check questions or without an answer-key entry, a figure with no generator and no
provenance note, and a missing AI-generation disclaimer. Exit code 1 if any check fails.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "source"
sys.path.insert(0, str(SRC))
import build  # noqa: E402  (the assembler: also validates every {{placeholder}} / {{ref:slug}})

errors, warnings = [], []


def err(msg):
    errors.append(msg)


files, numbers, letters = build.load_parts()
text = build.assemble()  # dies with a message on an unknown chapter reference

# --- images: every <img> exists, has alt text; no orphan files under images/
srcs = re.findall(r'<img src="([^"]+)"(?: alt="([^"]*)")?', text)
for src, alt in srcs:
    if not (SRC / src).is_file():
        err(f"missing image: {src}")
    if not alt.strip():
        err(f"image has no alt text: {src}")
used = {s for s, _ in srcs}
on_disk = {str(p.relative_to(SRC)) for p in (SRC / "images").rglob("*") if p.suffix in (".jpg", ".png")}
for orphan in sorted(on_disk - used):
    err(f"orphan image (not used by any part): {orphan}")

# --- figures: generator script, or an honest note in PROVENANCE.md
prov = (SRC / "images" / "PROVENANCE.md").read_text(encoding="utf8") if (SRC / "images" / "PROVENANCE.md").exists() else ""
for p in sorted((SRC / "images" / "figures").glob("*.png")):
    if not (SRC / "figures-src" / f"{p.stem}.py").exists():
        if p.name not in prov:
            err(f"figure {p.name} has no figures-src/{p.stem}.py and is not listed in images/PROVENANCE.md")
        else:
            warnings.append(f"figure {p.name}: no generator script (documented in PROVENANCE.md)")

# --- per-chapter structure
for f in files:
    if build.kind_of(f) != "chapter":
        continue
    n, part = numbers[build.slug_of(f)], build.resolve_part(f, f.read_text(encoding="utf8"), numbers, letters)
    quick = re.search(r'class="quick">(.*?)</div>', part, flags=re.S)
    qs = re.findall(r"<b>Q(\d+):</b>", quick.group(1)) if quick else []
    if qs != ["1", "2"]:
        err(f"chapter {n} ({f.name}): Quick Check must have exactly Q1 and Q2, found {qs}")
    if not re.search(r"<b>Ch %d:</b>" % n, text):
        err(f"chapter {n} ({f.name}): no '<b>Ch {n}:</b>' entry in the answer key")

# --- licenses present
for lic in ("LICENSE", "LICENSE-CONTENT.txt"):
    if not (HERE.parent / lic).is_file():
        err(f"missing {lic} at the repository root")

# --- required front-matter content
if "AI-generated content" not in text:
    err("the AI-generation disclaimer is missing from the front matter")
if len(re.findall(r'<tr><td>.*?</td><td class="pg">', text)) != len(numbers) + len(letters):
    err("Contents row count != chapters + appendices")

for w in warnings:
    print("warning:", w)
if errors:
    print(f"\n{len(errors)} problem(s):")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print(f"book source OK: {len(numbers)} chapters, {len(letters)} appendices, {len(srcs)} images, {len(warnings)} warning(s)")
