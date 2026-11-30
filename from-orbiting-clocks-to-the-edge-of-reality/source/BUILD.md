# Building the book

**What is checked automatically.** `make check` (source + a recomputation of every worked example),
`make check-pdf` (the built PDF: page numbers, Contents, links, accessibility, layout, fonts) and
`make test-checks` (injects real defects and requires the checks to catch them). Only judgment calls
(does a sentence overstate its source?) are left to review.

From the repository root: `make setup` once, then `make check` and `make pdf` (see the root README).
Without make: `cd source && python3 build.py` (needs the packages in `requirements.txt` and `pdftotext`).

## Layout (edit these, never book.html)

- `text/NNN-slug.html`, one file per part, assembled in filename order: `000` front matter
  (head, cover, Contents, About), `100`-`790` chapters (numbered 1, 2, 3 ... in file order),
  `800`+ appendices (lettered A, B ...), `999` closing tags. Prefixes are spaced by 10, so
  **adding a chapter = adding one file** with a prefix that sorts it into place; nothing else is renamed.
- Nothing that carries a number is typed by hand. The build fills in `{{N}}` (this chapter),
  `{{S}}` (next section number), `{{F}}` (next figure number), `{{ref:slug}}` (a chapter's number,
  for cross-references), `{{A}}` (appendix letter), `{{TOC}}` (the Contents, with real page numbers),
  `{{VERSION}}` (from `../VERSION`) and `{{STYLE}}` (`style.css`). An unknown `{{ref:...}}` stops the build.
- `style.css` stylesheet; `fonts/` bundled DejaVu fonts (loaded by `@font-face`).
- `images/photos/` and `images/figures/` named by subject; `images/PROVENANCE.md` says where each came from.
- `figures-src/*.py` generators for line-art figures (`make figures` rewrites the PNGs).
- `book.html` is generated and git-ignored.

## Contents page numbers

Built once, the page each chapter/appendix starts on is measured in the PDF, then built again
with the real numbers; the build checks they did not move.

## Releases

`make check`, `make pdf`, then `make version` (VERSION, PDF and git tag agree). Release steps
are in the book README.

## Citations and the bibliography

Cite with `{{cite:key}}` (several: `{{cite:a,b}}`) right after the claim. Numbers follow first appearance
and the Bibliography is generated; nothing is typed by hand. Every source lives in `bib/sources.json`
(a DOI, an INSPIRE query or a URL plus strings the page must contain, and the names that must appear near
each citation). `make bib` fetches the real records into `bib/lock.json` (authors, title, journal, year,
pages come from Crossref/INSPIRE, never from memory); the build and checks read only the lock, so builds
are offline. **Primary sources only** (the original paper or an official record). A review article is
allowed only where no primary exists; it must carry a `seek_primary` block, and every build runs
`bib/seek.py` to look for a primary source that has turned up. To dismiss a candidate after reading it:
`python3 source/bib/seek.py --dismiss KEY "reason"`.
