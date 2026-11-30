# Changelog

Versions follow MAJOR.MINOR.PATCH; the git tag is `v` + the version and matches the number
printed in the book. Not every change is a major one: see the bump policy in each book's README.

## [Unreleased]
- Adopt the remaining 11 regenerated line-art figures after review (generators exist; see `source/images/PROVENANCE.md`).
- Still to do: arrow-of-time chapter, an index, misconception boxes.

## [12.1.0] - 2026-11-30  (From Orbiting Clocks to the Edge of Reality; MINOR: content added, nothing renumbered)
- New: numbered citations in the text and a generated **Bibliography** (53 sources). Every entry is fetched from
  Crossref, INSPIRE-HEP or the publisher's page, never typed from memory; primary sources are preferred and every
  build searches for a primary source to replace any secondary one (one review article, for the GPS numbers).
- New front matter: copyright page (license, AI disclosure, provenance), List of Figures; Contents now clickable.
- Book conventions: roman front-matter numbering and arabic body numbering from 1, running heads, chapters open on
  right-hand pages, mirrored margins, serif body type at a readable line length, bundled fonts, tagged (accessible)
  PDF with full metadata, clickable cross-references.
- Fixes found by the new checks: speed-of-light example carried too few digits; solar-mass Hawking temperature
  6.17 -> 6.16 K x 10^-8 (from its own inputs); Moon escape speed 2.38 -> 2.37 km/s; muon rest-energy input given
  to enough digits; 20 straight quotation marks made curly; Chapter 3 title quotes.
- Fixes found by regenerating figures: Parker Solar Probe gamma in the gamma figure was ~100x too small;
  Pioneer 10 speed in the gravity-assist figure (11.9 -> 11.8 km/s, per the table).
- Build: Contents/figure lists use native page references; numbering, references and citations are generated;
  `make check` (source + a recomputation of every worked example), `make check-pdf` (the rendered book),
  `make test-checks` (injects real defects and requires the checks to catch them); CI runs them all and
  attaches the PDF to the GitHub Release on a version tag.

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
