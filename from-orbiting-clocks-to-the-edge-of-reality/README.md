# From Orbiting Clocks to the Edge of Reality

A bespoke relativity textbook, written for one reader.

- Version 14.0.0 (git tag `v14.0.0`); 30 chapters, 227 pages, bibliography of 118 cited sources (primary wherever one exists)
- 81 photographs, 33 line diagrams (including a drawn spacetime diagram)
- 38 "Going Deeper" boxes, each with two worked examples in textbook format: story, setup, step-by-step work
- Glossary and Try-it answer key in the appendices

The finished book is attached to each [GitHub Release](https://github.com/lromero74/bespoke-textbooks/releases) (build it yourself with `make pdf`). The `source/` folder holds everything it was built from; see `source/BUILD.md` to rebuild it.

## Versioning

The version lives in `VERSION`; the build prints it on the cover, in the title and on the "About this book" page. The git tag is always `v` + that version.

**Bump policy** (MAJOR.MINOR.PATCH): not every change warrants a major bump.

| Bump | When | Examples |
|---|---|---|
| **PATCH** | The book's content is unchanged or only corrected: typos, factual or arithmetic fixes, caption/wording fixes, formatting and layout, typeface, page numbering, metadata and accessibility, redrawn figures showing the same thing, build or tooling changes | fixing a wrong number; adding PDF links; switching fonts |
| **MINOR** | Content is added without breaking anything that points at the existing book | a new section or box, a new figure, a bibliography, a copyright page, an index, a new appendix, a new chapter added at the END |
| **MAJOR** | A restructure that changes what existing references mean, or a change of scope | inserting or removing chapters mid-book so chapter numbers shift, a different intended audience, splitting or merging the book |

Release: bump `VERSION`, add a CHANGELOG entry, run `make check pdf`, commit, tag `v<VERSION>`, run `make release-check`, push the branch and the tag (CI then attaches the PDF to the GitHub Release). `v11.0.0` is the baseline of this scheme. `v12.0.0` (new chapter 13 renumbered the later chapters, so it counted as major) is the one release made before this table was written down; it is left as published.

## Disclaimer

This book is AI-generated. Multiple models (Muse, Claude, Gemini) wrote it and adversarially reviewed and corrected each other, but errors may persist.

## Rebuilding

From the repository root: `make setup`, `make check`, `make pdf` (see the root README and `source/BUILD.md`).
