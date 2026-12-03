# Build the book(s). Run `make` for the list.  Needs the packages in requirements.txt + pdftotext.
BOOK   := from-orbiting-clocks-to-the-edge-of-reality
VENV   := .venv
# use the virtualenv made by `make setup` if it exists, else whatever python3 is on PATH
PYTHON ?= $(if $(wildcard $(VENV)/bin/python),$(abspath $(VENV)/bin/python),python3)
# figstyle.py is the shared type-size helper imported by the generators, not a generator itself.
FIGS   := $(filter-out %/figstyle.py,$(wildcard $(BOOK)/source/figures-src/*.py))

.PHONY: help setup pdf html htmldist figures figures-check check check-pdf test-checks bib seek version release-check clean
help:
	@echo "make setup    create .venv and install the pinned Python dependencies (needs pdftotext + pango; see requirements.txt)"
	@echo "make pdf      build $(BOOK)/From_Orbiting_Clocks_to_the_Edge_of_Reality.pdf (fills the Contents page numbers)"
	@echo "make html     assemble source/book.html only"
	@echo "make htmldist  offline HTML edition zip next to the PDF (book.html + vendored fonts + images)"
	@echo "make figures  regenerate the line-art figures that have a generator script"
	@echo "make figures-check  regenerate the figures and compare them with the committed ones (pixel tolerance)"
	@echo "make check    source checks + numbers audit (citations, numbering, images, text hygiene, every worked example)"
	@echo "make check-pdf  build, then check the rendered PDF (folios, Contents pages, links, tagging, layout, fonts)"
	@echo "make test-checks  prove the checks catch real defects (injects them; ~2 min; SKIP_SLOW=1 for the fast half)"
	@echo "make bib      refresh bibliography records from Crossref/INSPIRE (network) -> source/bib/lock.json"
	@echo "make seek     look for a primary source to replace any secondary one (network, report only)"
	@echo "make version  release check: VERSION, built PDF and git tag agree (run after make pdf)"
	@echo "make release-check  as version, but fails unless the tag v<VERSION> is at HEAD (CI runs this on tags)"
	@echo "make clean    remove generated book.html"

setup:
	python3 -m venv $(VENV)
	$(VENV)/bin/pip install --upgrade pip
	$(VENV)/bin/pip install -r requirements.txt
	npm ci --prefix $(BOOK)/source/katex
	@command -v pdftotext >/dev/null || echo "WARNING: pdftotext not found (install poppler)"

pdf:
	cd $(BOOK)/source && $(PYTHON) build.py

html:
	cd $(BOOK)/source && $(PYTHON) build.py --html

HTMLZIP := $(BOOK)/From_Orbiting_Clocks_to_the_Edge_of_Reality_HTML.zip
htmldist: html
	rm -rf $(BOOK)/html-dist
	mkdir -p $(BOOK)/html-dist
	cp $(BOOK)/source/book.html $(BOOK)/html-dist/index.html
	cp -R $(BOOK)/source/fonts $(BOOK)/html-dist/fonts
	cp -R $(BOOK)/source/images $(BOOK)/html-dist/images
	cd $(BOOK)/html-dist && zip -qr ../From_Orbiting_Clocks_to_the_Edge_of_Reality_HTML.zip index.html fonts images
	@unzip -l $(HTMLZIP) | tail -2

figures:
	@for f in $(FIGS); do echo "== $$f"; $(PYTHON) $$f || exit 1; done

figures-check:
	rm -rf .figs-orig && mkdir .figs-orig && cp $(BOOK)/source/images/figures/*.png .figs-orig/
	$(MAKE) figures
	$(PYTHON) $(BOOK)/check_figures.py .figs-orig

check:
	$(PYTHON) $(BOOK)/check_book.py
	$(PYTHON) $(BOOK)/check_numbers.py
	$(PYTHON) $(BOOK)/check_units.py
	$(PYTHON) $(BOOK)/check_sigfigs.py

check-pdf: pdf
	$(PYTHON) $(BOOK)/check_pdf.py

test-checks:
	$(PYTHON) -m unittest discover -s $(BOOK)/tests -v

bib:
	$(PYTHON) $(BOOK)/source/bib/fetch.py

seek:
	$(PYTHON) $(BOOK)/source/bib/seek.py

version:
	./$(BOOK)/check_version.sh

release-check:
	./$(BOOK)/check_version.sh --release

clean:
	rm -f $(BOOK)/source/book.html
