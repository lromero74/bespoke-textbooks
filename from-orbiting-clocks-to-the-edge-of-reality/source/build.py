#!/usr/bin/env python3
"""Build the book PDF from its parts.

    python3 build.py            # assemble source/text/*.html -> book.html -> PDF
    python3 build.py --html     # only assemble book.html (no PDF)

Source of truth:
  text/*.html   one file per part, assembled in filename order
                (000-front, ch01..chNN, app-*, 999-end)
  style.css     inlined into 000-front.html at the {{STYLE}} placeholder
  Contents page numbers are the {{PG}} placeholders in 000-front.html: this
  script builds once, measures the page each chapter/appendix starts on, and
  builds again with the real numbers. Never type a Contents page number by hand.

Needs: weasyprint (python -m weasyprint) and pdftotext (poppler).
Output: ../From_Orbiting_Clocks_to_the_Edge_of_Reality.pdf (book.html is a
generated intermediate and is git-ignored).
"""
import html
import re
import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent
PDF = SRC.parent / "From_Orbiting_Clocks_to_the_Edge_of_Reality.pdf"
BOOK = SRC / "book.html"
FRONT_END_MARKER = "How to read this book"  # last thing in the front matter


def assemble(pages=None):
    text = "".join(p.read_text(encoding="utf8") for p in sorted((SRC / "text").glob("*.html")))
    text = text.replace("{{STYLE}}", (SRC / "style.css").read_text(encoding="utf8"))
    n = text.count("{{PG}}")
    if pages is None:
        pages = [0] * n
    if len(pages) != n:
        sys.exit(f"build: {n} Contents rows but {len(pages)} page numbers")
    it = iter(pages)
    return re.sub(r"\{\{PG\}\}", lambda m: str(next(it)), text)


def render(text):
    BOOK.write_text(text, encoding="utf8")
    subprocess.run([sys.executable, "-m", "weasyprint", str(BOOK), str(PDF)], check=True, cwd=SRC)


def norm(s):
    """Collapse whitespace and straighten quotes so TOC and heading text compare equal."""
    s = s.replace("\u201c", '"').replace("\u201d", '"').replace("\u2018", "'").replace("\u2019", "'")
    return re.sub(r"\s+", " ", s).strip()


def toc_titles(text):
    rows = re.findall(r'<tr><td>(.*?)</td><td class="pg">', text)
    out = []
    for r in rows:
        plain = html.unescape(re.sub(r"<[^>]+>", "", r))
        out.append(norm(plain.split("\xa0")[-1]))
    return out


def start_pages(titles):
    raw = subprocess.run(["pdftotext", str(PDF), "-"], check=True, capture_output=True, text=True).stdout
    pages = [norm(p) for p in raw.split("\f")]
    start = next(i for i, p in enumerate(pages) if FRONT_END_MARKER in p) + 1
    found = []
    for title in titles:
        hit = next((i for i in range(start, len(pages)) if title in pages[i]), None)
        if hit is None:
            sys.exit(f"build: could not find the start page of {title!r}")
        found.append(hit + 1)  # 1-based page number
        start = hit
    return found


def main():
    if "--html" in sys.argv:
        BOOK.write_text(assemble(), encoding="utf8")
        return
    first = assemble()
    render(first)
    pages = start_pages(toc_titles(first))
    render(assemble(pages))
    again = start_pages(toc_titles(first))
    if again != pages:
        sys.exit(f"build: Contents pages moved after filling them in ({pages} -> {again}); rerun")
    print("Contents pages:", pages)


if __name__ == "__main__":
    main()
