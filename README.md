# bespoke-textbooks

Bespoke textbooks, each written for one reader, built from source into a PDF.

| Book | Version | |
|---|---|---|
| [From Orbiting Clocks to the Edge of Reality](from-orbiting-clocks-to-the-edge-of-reality/) | 13.1.2 | relativity, from GPS clocks to the edge of the observable universe: 22 chapters, 172 pages, 83 photographs, 22 line diagrams, 101 cited sources, 16 worked "Going Deeper" boxes |

Each book lives in its own folder with everything it is built from. **The finished PDFs are attached to each [GitHub Release](https://github.com/lromero74/bespoke-textbooks/releases)** (built by CI when a version tag is pushed); they are not stored in the repository.

## Build a book yourself

```sh
git clone https://github.com/lromero74/bespoke-textbooks && cd bespoke-textbooks
make setup      # creates .venv and installs the pinned dependencies (needs pdftotext/poppler and pango)
make check      # source checks: cross-references, images, alt text, Quick Checks, ...
make pdf        # builds from-orbiting-clocks-to-the-edge-of-reality/From_Orbiting_Clocks_to_the_Edge_of_Reality.pdf
make figures    # (optional) regenerate the line-art figures that have a generator script
```

`make help` lists every target. System packages: macOS `brew install poppler pango`;
Debian/Ubuntu `apt install poppler-utils libpango-1.0-0 libpangoft2-1.0-0`.
Fonts are bundled, so the layout does not depend on what is installed on your machine.

## Layout

See [`from-orbiting-clocks-to-the-edge-of-reality/source/BUILD.md`](from-orbiting-clocks-to-the-edge-of-reality/source/BUILD.md)
for how a book's source is organised (one file per chapter, numbering done by the build) and
[`CHANGELOG.md`](CHANGELOG.md) for what changed in each version.

## License

- **The books** (chapter text, glossary, answer keys, photographs, line-art figures and the
  built PDFs) are licensed [CC BY-NC-SA 4.0](LICENSE-CONTENT.txt): share and adapt with
  credit, non-commercially, under the same license.
- **The build code** (`build.py`, `check_book.py`, `check_version.sh`, `figures-src/*.py`,
  the `Makefile` and the CI workflow) is licensed [MIT](LICENSE).
- The bundled DejaVu fonts keep their own free license (`source/fonts/LICENSE-DejaVu.txt`).
- Much of the content is AI-generated (below). Where AI output carries no copyright in your
  jurisdiction there is nothing to license; the licenses apply to the extent rights exist.

## About this content

The books are AI-generated: several models (Muse, Claude, Gemini) wrote them and reviewed and
corrected each other, but errors may persist. Image provenance is recorded in each book's
`source/images/PROVENANCE.md`.
