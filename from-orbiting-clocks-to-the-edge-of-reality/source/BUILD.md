# Building the book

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
