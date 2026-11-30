#!/usr/bin/env python3
"""Build the book PDF from its parts.

    python3 build.py            # assemble text/*.html -> book.html -> PDF
    python3 build.py --html     # only assemble book.html (no PDF)

Parts (text/NNN-slug.html, assembled in filename order):
    000          front matter (head, cover, Contents, About)
    100-799      chapters, numbered 1, 2, 3 ... in file order
    800-998      appendices, lettered A, B, ... in file order
    999          closing tags
To insert a chapter, add a file whose prefix sorts it into place (prefixes are
spaced by 10 so nothing needs renaming). Everything that carries a number is
filled in here, so nothing is ever renumbered by hand:

    {{N}}         this chapter's number            (chapter kickers, Quick Check)
    {{S}}         next section number "N.k"        (<h3>{{S}} Title</h3>)
    {{F}}         next figure number "N.k"         (<b>Figure {{F}}:</b>)
    {{ref:slug}}  chapter number of text/NNN-slug.html  (cross-references)
    {{A}}         this appendix's letter
    {{TOC}}       the Contents rows, built from the chapter/appendix titles
    {{STYLE}}     style.css            {{VERSION}}   the VERSION file

Contents page numbers: built once, the page each chapter/appendix starts on is
measured in the PDF, then built again with the real numbers.

Needs: weasyprint and pdftotext (poppler); see ../requirements.txt.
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


def die(msg):
    sys.exit(f"build: {msg}")


def kind_of(path):
    prefix = int(path.name.split("-", 1)[0])
    if prefix == 0:
        return "front"
    if prefix == 999:
        return "end"
    return "chapter" if prefix < 800 else "appendix"


def slug_of(path):
    return path.stem.split("-", 1)[1]


def load_parts():
    files = sorted((SRC / "text").glob("*.html"))
    chapters = [f for f in files if kind_of(f) == "chapter"]
    appendices = [f for f in files if kind_of(f) == "appendix"]
    numbers = {slug_of(f): i + 1 for i, f in enumerate(chapters)}
    letters = {slug_of(f): chr(ord("A") + i) for i, f in enumerate(appendices)}
    return files, numbers, letters


def resolve_part(path, text, numbers, letters):
    """Fill the per-part counters ({{N}} {{S}} {{F}} {{A}}) of one part."""
    kind, slug = kind_of(path), slug_of(path)
    if kind == "chapter":
        n = numbers[slug]
        text = text.replace("{{N}}", str(n))
        for key in ("S", "F"):
            counter = iter(range(1, text.count("{{%s}}" % key) + 1))
            text = re.sub(r"\{\{%s\}\}" % key, lambda m: f"{n}.{next(counter)}", text)
    elif kind == "appendix":
        text = text.replace("{{A}}", letters[slug])
    return text


def toc_rows(files, numbers, letters, parts, pages):
    rows = []
    it = iter(pages)
    for f in files:
        kind, slug = kind_of(f), slug_of(f)
        if kind == "chapter":
            title = re.search(r'<h2 class="chapter">(.*?)</h2>', parts[f]).group(1)
            label = f"<b>{numbers[slug]}</b> &nbsp; {title}"
        elif kind == "appendix":
            m = re.search(r"<h2>Appendix (\S+) &mdash; (.*?)</h2>", parts[f])
            label = f"Appendix {m.group(1)} &nbsp; {m.group(2)}"
        else:
            continue
        rows.append(f'<tr><td>{label}</td><td class="pg">{next(it)}</td></tr>')
    return "\n".join(rows)


def assemble(pages=None):
    files, numbers, letters = load_parts()
    parts = {}
    for f in files:
        parts[f] = resolve_part(f, f.read_text(encoding="utf8"), numbers, letters)
    n_rows = sum(1 for f in files if kind_of(f) in ("chapter", "appendix"))
    if pages is None:
        pages = [0] * n_rows
    if len(pages) != n_rows:
        die(f"{n_rows} Contents rows but {len(pages)} page numbers")
    text = "".join(parts[f] for f in files)
    text = text.replace("{{TOC}}", toc_rows(files, numbers, letters, parts, pages))
    text = text.replace("{{STYLE}}", (SRC / "style.css").read_text(encoding="utf8"))
    text = text.replace("{{VERSION}}", (SRC.parent / "VERSION").read_text().strip())

    def ref(m):
        if m.group(1) not in numbers:
            die(f"unknown chapter reference {{{{ref:{m.group(1)}}}}}")
        return str(numbers[m.group(1)])

    text = re.sub(r"\{\{ref:([a-z0-9-]+)\}\}", ref, text)
    left = re.findall(r"\{\{[^}]*\}\}", text)
    if left:
        die(f"unresolved placeholders: {sorted(set(left))}")
    return text


def render(text):
    BOOK.write_text(text, encoding="utf8")
    subprocess.run([sys.executable, "-m", "weasyprint", str(BOOK), str(PDF)], check=True, cwd=SRC)


def norm(s):
    """Collapse whitespace and straighten quotes so TOC and heading text compare equal."""
    s = s.replace("“", '"').replace("”", '"').replace("‘", "'").replace("’", "'")
    return re.sub(r"\s+", " ", s).strip()


def toc_titles(text):
    out = []
    for r in re.findall(r'<tr><td>(.*?)</td><td class="pg">', text):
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
            die(f"could not find the start page of {title!r}")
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
        die(f"Contents pages moved after filling them in ({pages} -> {again}); rerun")
    print("Contents pages:", pages)


if __name__ == "__main__":
    main()
