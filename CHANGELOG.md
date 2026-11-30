# Changelog

Versions follow MAJOR.MINOR.PATCH; the git tag is `v` + the version and matches the number
printed in the book. Not every change is a major one: see the bump policy in each book's README.

## [Unreleased]
No content changes so far, only build, typeface and structure: a PATCH release (12.0.1) unless content is added first (then MINOR).
- The built PDF is no longer tracked in git; CI builds it and attaches it to the GitHub Release for each version tag (earlier PDFs remain in git history).
- Build and repository structure: chapters, sections, figures and cross-references are numbered
  by the build (no hand renumbering); the Contents is generated; images live in one
  `images/{photos,figures}` tree named by topic; fonts are bundled; dependencies are pinned;
  `make setup / check / pdf / figures`; `check_book.py` source checks; provenance record.
- License: CC BY-NC-SA 4.0 for the books, MIT for the build code.
- Still to do: generator scripts for the 13 line-art figures that have none (see
  `source/images/PROVENANCE.md`); arrow-of-time chapter, appendices generated from
  the text, misconception boxes.

## [12.0.0] - 2026-11-30  (From Orbiting Clocks to the Edge of Reality)
- New: "What Is an Atomic Clock?" box (Ch 4) and "Why atoms are clocks" (Ch 12).
- New chapter 13, Entanglement and the Measurement Problem; former chapters 13-15 are now 14-16.
- New: tests of general relativity incl. lensing (Ch 6); the distance ladder, a three-number
  Hubble tension and the evidence for dark matter (Ch 11).
- Fix: Figure 8.2 caption (GPS flies rubidium as well as caesium clocks).
- Source split into per-part files with an assembling build.

## [11.0.0] - 2026-11-29
- Corrected errors found in a review of Edition 10: a mislabeled answer-key entry, a wrong
  cross-reference, decimal-place and orbit-clock claims, and several smaller wording and rounding fixes.
- Added the AI-generation disclaimer (Muse, Claude, Gemini; errors may persist) and the version number.

## Edition 10
- First tracked version of the book (107 pages).
