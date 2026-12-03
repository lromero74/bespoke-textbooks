#!/usr/bin/env python3
"""Checks on the BUILT PDF: layout and formatting conventions.   python3 check_pdf.py   (make check-pdf)

Everything here is something that only exists after typesetting, and that went wrong or was
found missing while this book was made. Needs the PDF (make pdf) and pdftotext/pdffonts/pdfimages.

  metadata/accessibility   title, author, subject, keywords, language, tagged PDF
  navigation               bookmarks for every chapter/appendix, clickable Contents/List of Figures/citations,
                           every internal link lands somewhere, the Contents and List of Figures print the REAL
                           page numbers
  page numbering           front matter roman, body arabic from 1 on the first chapter's first page, continuous
  book layout              Letter pages, chapters start on right-hand (odd) pages, running head names the chapter,
                           no heading stranded at the foot of a page, no near-empty pages mid-chapter,
                           no consecutive blank pages
  typography               prose line length, fonts all embedded and only the bundled families, no unresolved
                           placeholders or broken glyphs, every image present
"""
import re
import statistics
import subprocess
import sys

import checklib
from checklib import Report, build, pdf_pages

R = Report("PDF")
HERE = checklib.HERE
PDF = HERE / "From_Orbiting_Clocks_to_the_Edge_of_Reality.pdf"
NEAR_EMPTY_WORDS = 60
LINE_MIN, LINE_MAX = 45, 92


def roman(n):
    out = ""
    for v, s in ((10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")):
        while n >= v:
            out, n = out + s, n - v
    return out


def norm(s):
    return build.norm(s)


def lines_of(page_layout):
    return [l.strip() for l in page_layout.splitlines() if l.strip()]


def main():
    if not PDF.exists():
        sys.exit("check_pdf: build the PDF first (make pdf)")
    from pypdf import PdfReader
    reader = PdfReader(str(PDF))
    files, numbers, letters = build.load_parts()
    book = build.assemble()
    version = (HERE / "VERSION").read_text().strip()
    flat = pdf_pages(PDF)
    layout = pdf_pages(PDF, layout=True)
    n = len(reader.pages)

    # ----------------------------------------------------------- metadata and accessibility
    meta = reader.metadata or {}
    for field, key in (("Title", "/Title"), ("Author", "/Author"), ("Subject", "/Subject"), ("Keywords", "/Keywords")):
        if not str(meta.get(key, "")).strip():
            R.err(f"PDF metadata: {field} is empty")
    if version not in str(meta.get("/Title", "")):
        R.err(f"PDF title does not carry the version {version}: {meta.get('/Title')!r}")
    root = reader.trailer["/Root"]
    if not root.get("/Lang"):
        R.err("PDF has no document language (/Lang); screen readers need it")
    if "/StructTreeRoot" not in root or not root.get("/MarkInfo", {}).get("/Marked"):
        R.err("PDF is not tagged (accessibility): build with --pdf-variant pdf/ua-1")
    sizes = {(round(float(p.mediabox.width)), round(float(p.mediabox.height))) for p in reader.pages}
    if sizes != {(612, 792)}:
        R.err(f"page size is not US Letter everywhere: {sizes}")

    # ------------------------------------------------------------------------------ fonts
    fonts = subprocess.run(["pdffonts", str(PDF)], capture_output=True, text=True).stdout.splitlines()[2:]
    for ln in fonts:
        cols = ln.split()
        name, emb = cols[0], cols[-5] if len(cols) >= 5 else "?"
        if "yes" not in ln.split()[-6:-3] and emb != "yes":
            R.err(f"font not embedded: {name}")
        if "DejaVu" not in name and "KaTeX" not in name:
            R.err(f"unexpected font {name}: only the bundled DejaVu and vendored KaTeX fonts may be used (layout must not depend on the machine)")

    # ------------------------------------------------------------- parts and page positions
    heads = {}      # key -> (title, physical page)
    parts = [f for f in files if build.kind_of(f) in ("chapter", "appendix", "back")]
    after_front = next((i for i, p in enumerate(flat) if "How to read this book" in p), 0) + 1
    cursor = after_front
    for f in parts:
        h2 = re.search(r'<h2[^>]*>(.*?)</h2>', f.read_text(encoding="utf8"), flags=re.S).group(1)
        title = norm(re.sub(r"<[^>]+>", "", re.sub(r"&mdash;", "-", h2)).replace("{{A}}", ""))
        title = re.sub(r"^Appendix\s*-?\s*", "", title)
        title = norm(__import__("html").unescape(title)).lstrip("- ").strip()
        # the heading must START a line: the title also appears inside ordinary sentences ("see the Bibliography")
        hit = next((i for i in range(cursor, n) if any(norm(l).startswith(title[:25]) or re.match(r"Appendix [A-Z] \S " + re.escape(title[:20]), norm(l)) for l in flat[i].splitlines())), None)
        if hit is None:
            R.err(f"{f.name}: could not find '{title}' in the PDF")
            continue
        heads[f] = (title, hit + 1)
        cursor = hit
    if not heads:
        R.finish("nothing to check")
    first = heads[parts[0]][1]

    # ------------------------------------------------------------------- page numbering
    blank = []
    for p in range(1, n + 1):
        ls = lines_of(layout[p - 1])
        if not ls:
            blank.append(p)
            continue
        if p == 1:
            continue
        tokens = [ls[0].split()[0], ls[0].split()[-1], ls[-1].split()[0], ls[-1].split()[-1]]
        if p < first:
            want = roman(p)
            if want not in tokens:
                R.err(f"page {p} (front matter) should be numbered {want}; found {tokens}")
        else:
            want = str(p - first + 1)
            if want not in tokens[:2]:
                R.err(f"page {p} should carry folio {want} at the top; found {tokens[:2]}")
    if "1" not in [lines_of(layout[first - 1])[0].split()[-1], lines_of(layout[first - 1])[0].split()[0]]:
        R.err("the first chapter's opening page is not numbered 1")
    for a, b in zip(blank, blank[1:]):
        if b == a + 1:
            R.err(f"two consecutive blank pages: {a} and {b}")

    # --------------------------------------------------- chapters on right-hand pages, heads
    cur_title = None
    for f, (title, p) in heads.items():
        if p % 2 == 0:
            R.err(f"{f.name}: '{title[:40]}' starts on an even (left-hand) page {p}; chapters must open on a right-hand page")
    starts = sorted(p for _, p in heads.values())
    for p in range(first, n + 1):
        ls = lines_of(layout[p - 1])
        if not ls:
            continue
        cur_title = next((t for t, q in heads.values() if q == max(s for s in starts if s <= p)), None)
        if p % 2 == 1 and cur_title and norm(cur_title)[:30] not in norm(ls[0]):
            R.err(f"page {p}: running head is {ls[0]!r}, expected it to name '{cur_title[:40]}'")
        # a heading stranded alone at the foot of a page
        body = [l for l in ls[1:] if not re.fullmatch(r"\d+", l)]
        if body and re.match(r"^\d+\.\d+ [A-Z]", body[-1]) and len(body[-1]) < 90 and p + 1 <= n and p not in starts:
            R.err(f"page {p}: section heading '{body[-1][:50]}' is stranded at the foot of the page")

    # ---------------------------------------------- near-empty pages inside a part
    def last_content_page(before):      # the last non-blank page before a part starts (a blank verso may sit in between)
        q = before - 1
        while q in blank:
            q -= 1
        return q

    last_pages = {last_content_page(s) for s in starts[1:]} | {n}
    short = []
    for p in range(first, n + 1):
        words = len(flat[p - 1].split())
        if 0 < words < NEAR_EMPTY_WORDS and p not in last_pages and p not in blank and "Figure" not in flat[p - 1][:400]:
            short.append((p, words))
    for p, w in short:
        R.err(f"page {p} has only {w} words in the middle of a chapter (large gap: a box or figure refuses to split?)")

    # --------------------------------------------------------------------- line length
    lens = []
    for p in range(first + 2, min(n, first + 60)):
        for ln in layout[p - 1].splitlines():
            s = ln.strip()
            if 55 <= len(s) <= 130 and not s.startswith(("Figure", "Setup", "Work", "Example")) and not re.search(r"\s{3,}", s):
                lens.append(len(s))
    if lens:
        median = statistics.median(lens)
        top = statistics.quantiles(lens, n=10)[-1]
        if not (LINE_MIN <= top <= LINE_MAX):
            R.err(f"prose lines run up to ~{top:.0f} characters (90th percentile); readable measure is {LINE_MIN}-{LINE_MAX}")
        if median > 85:
            R.warn(f"median prose line is {median:.0f} characters (comfortable is 45-75)")

    # ------------------------------------------------------------------------------ links
    names = set(reader.named_destinations.keys())
    ext = internal = 0
    broken = []
    for p in reader.pages:
        for a in p.get("/Annots") or []:
            a = a.get_object()
            if a.get("/Subtype") != "/Link":
                continue
            act = a.get("/A")
            if act is not None and act.get("/S") == "/URI":
                ext += 1
            else:
                internal += 1
                dest = (act or {}).get("/D", a.get("/Dest"))
                if isinstance(dest, str) and dest not in names:
                    broken.append(dest)
    want_links = len(re.findall(r'class="pgref"', book)) + len(re.findall(r'class="cite"', book))
    if internal < want_links:
        R.err(f"only {internal} internal links in the PDF but the book has {want_links} Contents/List-of-Figures/citation links")
    for d in sorted(set(broken))[:5]:
        R.err(f"internal link to {d!r} goes nowhere")
    outline_titles = []

    def walk(items):
        for it in items:
            if isinstance(it, list):
                walk(it)
            else:
                outline_titles.append(norm(it.title))

    walk(reader.outline)
    for f, (title, _) in heads.items():
        if not any(title[:25] in t for t in outline_titles):
            R.err(f"{f.name}: no bookmark for '{title[:40]}'")

    # -------------------------------------- printed Contents / List of Figures vs reality
    front_text = "\n".join(layout[2:first - 1])
    for f, (title, p) in heads.items():
        real = p - first + 1
        m = re.search(re.escape(title[:30]) + r"[^\n]*?\s(\d+)\s*\n", norm_lines(front_text, title).replace("“", '"').replace("”", '"').replace("’", "'"))
        if m is None:
            R.err(f"Contents has no printed page number for '{title[:40]}'")
        elif int(m.group(1)) != real:
            R.err(f"Contents prints page {m.group(1)} for '{title[:40]}' but it is on page {real}")
    figs = {}
    for p in range(first, n + 1):
        for m in re.finditer(r"Figure (\d+\.\d+):", flat[p - 1]):
            figs.setdefault(m.group(1), p - first + 1)
    for m in re.finditer(r"Figure (\d+\.\d+)\s.*?(\d+)\s*$", front_text, flags=re.M):
        label, printed = m.group(1), int(m.group(2))
        if label in figs and figs[label] != printed:
            R.err(f"List of Figures prints page {printed} for Figure {label} but it is on page {figs[label]}")
    n_lof = len(re.findall(r'<td class="pg"><a href="#[^"]+" class="pgref"', book)) - len(parts)   # Contents + List of Figures rows only
    if len(figs) < n_lof - 2:
        R.err(f"only {len(figs)} of {n_lof} figure captions were found in the PDF text")

    # ------------------------------------------------------------ text hygiene, images
    alltext = "".join(flat)
    for pat, what in ((r"\{\{|\}\}", "unresolved {{placeholder}}"), (r"�", "broken glyph (U+FFFD)"), (r"\(cid:\d+\)", "unmapped glyph (cid)"),
                      (r"(?m)^None$|\bundefined\b|\bNaN\b|Traceback", "leaked programming value")):
        for m in re.finditer(pat, alltext):
            R.err(f"{what} in the PDF text: ...{alltext[max(0, m.start() - 30):m.end() + 30]!r}")
            break
    imgs = subprocess.run(["pdfimages", "-list", str(PDF)], capture_output=True, text=True).stdout.splitlines()[2:]
    want_imgs = len(re.findall(r"<img ", book))
    if len(imgs) < want_imgs:
        R.err(f"only {len(imgs)} images in the PDF but the book has {want_imgs}")
    bib_part = next(f for f in parts if f.stem.endswith("bibliography"))
    after_bib = [p for k, (_, p) in heads.items() if p > heads[bib_part][1]]
    bib_end = min(after_bib) - 1 if after_bib else n          # the Index (or whatever follows) is not part of the bibliography
    bib = [x for x in re.findall(r"^\s*\[(\d+)\]\s(?!is a review|The online record)", "\n".join(layout[heads[bib_part][1] - 1:bib_end]), flags=re.M)]
    if bib and [int(x) for x in bib] != list(range(1, len(bib) + 1)):
        R.err("bibliography numbering is not 1..N in order")


    # ------------------------------------------------------------------------------ index
    idx_part = next((f for f in parts if f.stem.endswith("index")), None)
    if idx_part is not None:
        resolved = {build.slug_of(f): build.resolve_part(f, f.read_text(encoding="utf8"), numbers, letters)
                    for f in files if build.kind_of(f) == "chapter"}
        plan = build.index_plan(resolved)
        words = {slug: build.index_anchor_words(slug, t, plan) for slug, t in resolved.items()}
        start = heads[idx_part][1]
        index_pages = flat[start - 1:]                  # an entry never runs over a page (break-inside: avoid)
        for term, where in plan.items():
            m = next((m for m in (re.search(r"(?m)^" + re.escape(term) + r", (\d+(?:,\s*\d+)*)", pg) for pg in index_pages) if m), None)
            if not m:
                R.err(f"index: '{term}' is not printed in the Index")
                continue
            folios = [int(x) for x in re.findall(r"\d+", m.group(1))]
            if len(folios) != len(where):
                R.err(f"index: '{term}' lists {len(folios)} pages but is referenced in {len(where)} chapters")
            for (slug, _), fol in zip(where, folios):
                phys = first + fol - 1
                if not 1 <= phys <= n:
                    R.err(f"index: '{term}' lists page {fol}, which does not exist")
                    continue
                word = words[slug][term]              # the word the anchor wraps; table cells can scramble longer phrases
                if not re.search(r"(?<![A-Za-z0-9])" + re.escape(word) + r"(?![A-Za-z0-9])", re.sub(r"-\n", "-", flat[phys - 1])):
                    R.err(f"index: '{term}' is listed on page {fol}, but its word '{word}' does not occur there")

    # ------------------------------------------------- no orphaned box headings
    # A box sub-heading (Example / Try it / Setup / Work) may never be the
    # last line on a page: the CSS keep rules (style.css, b.hd / b.hd-ex)
    # should have moved it, so a hit here means the engine could not comply
    # and a human must reword or split the box. Never fix by hand-breaking
    # the content; fix the keep rules or the prose.
    for i, pg in enumerate(layout):
        lines = [ln.strip() for ln in pg.splitlines() if ln.strip()]
        # skip running heads: folio + title line sit above the body text
        body = [ln for ln in lines if not re.fullmatch(r"\d+|From Orbiting Clocks to the Edge of Reality", ln)]
        # An Example heading owns its whole line, so as the last line it
        # always strands its content; Setup/Work/Try-it share their line
        # with content, so only the bare heading (nothing after the colon)
        # counts as orphaned.
        if body and re.match(r"Example \d+:|(?:Try it:|Setup:|Work:)\s*$", body[-1]):
            R.err(f"page {i + 1}: box heading orphaned at the bottom: {body[-1][:80]!r}")

    for readme in (HERE / "README.md", HERE.parent / "README.md"):
        for m in re.finditer(r"(\d+) pages", readme.read_text(encoding="utf8")):
            if int(m.group(1)) != n:
                R.err(f"{readme.relative_to(HERE.parent)} says {m.group(0)!r} but the PDF has {n} pages")
    R.finish(f"{n} pages, {len(parts)} parts, {internal} internal + {ext} external links, {len(figs)} figures located")


def norm_lines(text, _title):
    """Join wrapped Contents lines so a long title and its page number are on one line."""
    return re.sub(r"\n(?=[a-z(])", " ", text)


if __name__ == "__main__":
    main()
