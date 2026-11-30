# Build the book(s). Run `make` for the list.  Needs the packages in requirements.txt + pdftotext.
BOOK   := from-orbiting-clocks-to-the-edge-of-reality
VENV   := .venv
# use the virtualenv made by `make setup` if it exists, else whatever python3 is on PATH
PYTHON ?= $(if $(wildcard $(VENV)/bin/python),$(abspath $(VENV)/bin/python),python3)
FIGS   := $(wildcard $(BOOK)/source/figures-src/*.py)

.PHONY: help setup pdf html figures figures-check check version release-check clean
help:
	@echo "make setup    create .venv and install the pinned Python dependencies (needs pdftotext + pango; see requirements.txt)"
	@echo "make pdf      build $(BOOK)/From_Orbiting_Clocks_to_the_Edge_of_Reality.pdf (fills the Contents page numbers)"
	@echo "make html     assemble source/book.html only"
	@echo "make figures  regenerate the line-art figures that have a generator script"
	@echo "make figures-check  regenerate the figures and compare them with the committed ones (pixel tolerance)"
	@echo "make check    source checks (cross-references, images, alt text, Quick Checks, ...)"
	@echo "make version  release check: VERSION, built PDF and git tag agree (run after make pdf)"
	@echo "make release-check  as version, but fails unless the tag v<VERSION> is at HEAD (CI runs this on tags)"
	@echo "make clean    remove generated book.html"

setup:
	python3 -m venv $(VENV)
	$(VENV)/bin/pip install --upgrade pip
	$(VENV)/bin/pip install -r requirements.txt
	@command -v pdftotext >/dev/null || echo "WARNING: pdftotext not found (install poppler)"

pdf:
	cd $(BOOK)/source && $(PYTHON) build.py

html:
	cd $(BOOK)/source && $(PYTHON) build.py --html

figures:
	@for f in $(FIGS); do echo "== $$f"; $(PYTHON) $$f || exit 1; done

figures-check:
	rm -rf .figs-orig && mkdir .figs-orig && cp $(BOOK)/source/images/figures/*.png .figs-orig/
	$(MAKE) figures
	$(PYTHON) $(BOOK)/check_figures.py .figs-orig

check:
	$(PYTHON) $(BOOK)/check_book.py

version:
	./$(BOOK)/check_version.sh

release-check:
	./$(BOOK)/check_version.sh --release

clean:
	rm -f $(BOOK)/source/book.html
