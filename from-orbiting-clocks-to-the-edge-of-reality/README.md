# From Orbiting Clocks to the Edge of Reality

A bespoke relativity textbook, written for one reader.

- Version 12.0.0 (git tag `v12.0.0`); 16 chapters, 117 pages
- 76 photographs, 16 line diagrams (including a drawn spacetime diagram)
- 16 "Going Deeper" boxes, each with two worked examples in textbook format: story, setup, step-by-step work
- Glossary and Try-it answer key in the appendices

The finished book is [From_Orbiting_Clocks_to_the_Edge_of_Reality.pdf](From_Orbiting_Clocks_to_the_Edge_of_Reality.pdf). The `source/` folder holds everything it was built from; see `source/BUILD.md` to rebuild it.

## Versioning

The version lives in `VERSION`; the build prints it on the cover, in the title and on the "About this book" page. The git tag is always `v` + that version (semver, e.g. `v12.0.0`). Release: bump `VERSION`, add a CHANGELOG entry, run `make check pdf`, commit, tag `v<VERSION>`, run `make version` (fails unless VERSION, the built PDF and the tag at HEAD agree), then push.

## Disclaimer

This book is AI-generated. Multiple models (Muse, Claude, Gemini) wrote it and adversarially reviewed and corrected each other, but errors may persist.

## Rebuilding

From the repository root: `make setup`, `make check`, `make pdf` (see the root README and `source/BUILD.md`).
