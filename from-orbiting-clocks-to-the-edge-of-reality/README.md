# From Orbiting Clocks to the Edge of Reality

A bespoke relativity textbook, written for one reader.

- Version 12.0.0 (git tag `v12.0.0`); 16 chapters, 117 pages
- 76 photographs, 16 line diagrams (including a drawn spacetime diagram)
- 16 "Going Deeper" boxes, each with two worked examples in textbook format: story, setup, step-by-step work
- Glossary and Try-it answer key in the appendices

The finished book is [From_Orbiting_Clocks_to_the_Edge_of_Reality.pdf](From_Orbiting_Clocks_to_the_Edge_of_Reality.pdf). The `source/` folder holds everything it was built from; see `source/BUILD.md` to rebuild it.

## Versioning

The book's version lives in `VERSION` and is printed on the cover, in the PDF title block and on the "About this book" page. The git tag is always `v` + that version (semver, e.g. `v11.0.0`). Run `./check_version.sh` before tagging: it fails unless `VERSION`, the HTML source, the built PDF and the tag all agree. Release steps: bump `VERSION` and the three `Version X.Y.Z` spots in `source/text/000-front.html`, run `python3 source/build.py` (it fills in the Contents page numbers), run the check, commit, tag, push.

## Disclaimer

This book is AI-generated. Multiple models (Muse, Claude, Gemini) wrote it and adversarially reviewed and corrected each other, but errors may persist.
