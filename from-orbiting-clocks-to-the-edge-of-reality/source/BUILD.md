# Building the book

Requires Python 3, `weasyprint` (`pip install weasyprint`) and `pdftotext` (poppler).

    python3 build.py          # parts -> book.html -> ../From_Orbiting_Clocks_to_the_Edge_of_Reality.pdf
    python3 build.py --html   # only assemble book.html

## Layout (edit these, never book.html)

- `text/` one file per part, assembled in filename order:
  `000-front.html` (head, cover, Contents, About), `101-ch01.html` ... `1NN-chNN.html`
  (one file per chapter), `201-app-a-glossary.html`, `202-app-b-answers.html`, `999-end.html`.
  To add a chapter, add a file with a number that sorts it into place (e.g. `113-ch13.html`
  pushes the rest to the right: renumber the later files, their `Chapter N` text, figure
  numbers `Figure N.x`, section numbers `N.x`, the Contents row, glossary and answer key).
- `style.css` the stylesheet, inlined at the `{{STYLE}}` placeholder in `000-front.html`.
- `v7figs/ v8figs/ v12figs/` line-art diagrams, `v8..v12photos_small/` photographs.
- `book.html` is generated and git-ignored.

## Contents page numbers

They are the `{{PG}}` placeholders in `000-front.html`. `build.py` builds once, finds the page
each chapter and appendix starts on, then builds again with the real numbers and checks they
did not move. Never type a Contents page number by hand.

## Releases

After a rebuild run `../check_version.sh`; see the book README for the version/tag rule.
`build_deeper3.py` is the old one-off script that rewrote the Going Deeper boxes (kept for
provenance; it targeted the former single-file `v10small.html` and is not part of the build).
