#!/usr/bin/env python3
"""Source checks for the book (no PDF needed).   python3 check_book.py   (or: make check)

Policy: whatever a program can catch, a program catches. Only judgment calls (does a sentence
overstate its source? is a claim well chosen?) are left to review. Every check below exists
because the problem it finds actually happened while writing this book:

  structure   hand-typed chapter/figure/section numbers (must be {{N}} {{S}} {{F}} {{ref:...}}),
              chapters without exactly Q1+Q2, chapters missing from the answer key, unbalanced markup
  images      missing / orphaned / alt-less / tiny images, figure art cut off at the canvas edge,
              chapter or figure numbers drawn into a figure (OCR, if tesseract is installed),
              figures without a generator script, art that fills too little of its canvas,
              lettering too small to print legibly (OCR height)
  index       entries that match nothing, duplicate terms/anchors, glossary terms missing from the index
  citations   unknown keys, sources never cited, a citation whose author/subject is not named near it,
              lock file out of step with sources.json, non-primary sources without a primary-source search
  text        straight double quotes, doubled words, unbalanced brackets or curly quotes, placeholder
              words (TODO...), bare ampersands, prose pointing at figures that do not exist
  front       licenses, AI disclaimer, copyright page, bibliography present
Exit code 1 if any check fails.
"""
import csv
import io
import json
import re
import shutil
import statistics
import subprocess
import sys
from html.parser import HTMLParser

import checklib
from checklib import Report, build, plain

R = Report("book source")
HERE, SRC = checklib.HERE, checklib.SRC
# Figure legibility floors, measured on the 22 accepted figures: art covers >= 41% of the canvas, and OCR'd words are
# 0.85-1.27% of the image width tall (width, because figures print at a fixed page width whatever their height).
MIN_ART_COVERAGE = 0.40
MIN_TEXT_WIDTH_PCT = 0.75
VOID = {"img", "br", "hr", "meta", "link", "input", "wbr"}


# ------------------------------------------------------------------------------- structure
class Balance(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack, self.problems = [], []

    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.problems.append(f"</{tag}> closes {self.stack[-1] if self.stack else 'nothing'}")
            if tag in self.stack:
                while self.stack and self.stack.pop() != tag:
                    pass
        else:
            self.stack.pop()


def check_structure(files, numbers, letters, raw):
    for f, text in raw.items():
        name = f.name
        kind = build.kind_of(f)
        if kind in ("front", "end"):
            continue
        for m in re.finditer(r"Chapters? (\d+)", text):
            R.err(f"{name}: hand-typed chapter number '{m.group(0)}' (use Chapter {{{{ref:slug}}}})")
        for m in re.finditer(r"<b>Figure \d+\.\d+:", text):
            R.err(f"{name}: hand-typed figure number '{m.group(0)}' (use <b>Figure {{{{F}}}}:</b>)")
        for m in re.finditer(r"<h3[^>]*>\d+\.\d+ ", text):
            R.err(f"{name}: hand-typed section number in '{m.group(0)}' (use {{{{S}}}})")
        for m in re.finditer(r"<b>Ch \d+", text):
            R.err(f"{name}: hand-typed answer-key label '{m.group(0)}' (use Ch {{{{ref:slug}}}})")
        for m in re.finditer(r"Appendix [A-Z]\b(?! &mdash;)", text):
            if "<h2" not in text[max(0, m.start() - 20):m.start()]:
                R.err(f"{name}: hand-typed appendix letter '{m.group(0)}' (use {{{{aref:slug}}}})")
        last = max(numbers.values())
        for m in re.finditer(r"\b(next chapter|previous chapter|preceding chapter|following chapter|last chapter|earlier chapter|later chapter|"
                             r"first half|second half|opening chapter)\b", text, flags=re.I):
            R.err(f"{name}: relative position '{m.group(0)}' goes stale when chapters are added (name the chapter: Chapter {{{{ref:slug}}}})")
        if re.search(r"\b(final|closing) chapter\b", text, flags=re.I) and numbers.get(build.slug_of(f)) != last:
            R.err(f"{name}: says 'final/closing chapter' but it is not the last chapter")
        bal = Balance()
        bal.feed(re.sub(r"<!DOCTYPE[^>]*>", "", text))
        for p in bal.problems[:3]:
            R.err(f"{name}: unbalanced markup: {p}")
        if bal.stack and kind != "front":
            R.err(f"{name}: unclosed tag(s): {bal.stack[:4]}")
    full = build.assemble()
    for f in files:
        if build.kind_of(f) != "chapter":
            continue
        n, slug = numbers[build.slug_of(f)], build.slug_of(f)
        part = build.resolve_part(f, raw[f], numbers, letters)
        quick = re.search(r'class="quick">(.*?)</div>', part, flags=re.S)
        qs = re.findall(r"<b>Q(\d+):</b>", quick.group(1)) if quick else []
        if qs != ["1", "2"]:
            R.err(f"chapter {n} ({f.name}): Quick Check must have exactly Q1 and Q2, found {qs}")
        if not re.search(r"<b>Ch %d:</b>" % n, full):
            R.err(f"chapter {n} ({f.name}): no '<b>Ch {n}:</b>' entry in the answer key")
        exempt = json.loads((SRC / "no-going-deeper.json").read_text(encoding="utf8"))
        boxes = part.count('class="deeper"')
        slug_ = build.slug_of(f)
        if boxes == 0 and slug_ not in exempt:
            R.err(f"chapter {n} ({f.name}): no 'Going Deeper' box, and it is not listed with a reason in source/no-going-deeper.json")
        if boxes > 0 and slug_ in exempt:
            R.err(f"chapter {n} ({f.name}) now has a Going Deeper box: remove it from source/no-going-deeper.json")
        secs = re.findall(r"<h3>(\d+\.\d+) ", part)
        if not secs:
            R.err(f"chapter {n} ({f.name}): no numbered sections")
    if len(re.findall(r'<tr><td><a href="#(?:ch|app|back)-', full)) != len(numbers) + len(letters) + sum(
            1 for f in files if build.kind_of(f) == "back"):
        R.err("Contents row count != chapters + appendices + back matter")
    return full


# --------------------------------------------------------------------------------- images
def check_images(full):
    import numpy as np
    from PIL import Image
    srcs = re.findall(r'<img src="([^"]+)"(?: alt="([^"]*)")?', full)
    for src, alt in srcs:
        if not (SRC / src).is_file():
            R.err(f"missing image: {src}")
        if len(alt.strip()) < 15:
            R.err(f"image {src}: alt text missing or too short ({alt!r})")
    used = {s for s, _ in srcs}
    on_disk = {str(p.relative_to(SRC)) for p in (SRC / "images").rglob("*") if p.suffix in (".jpg", ".png")}
    for orphan in sorted(on_disk - used):
        R.err(f"orphan image (not used by any part): {orphan}")
    prov = (SRC / "images" / "PROVENANCE.md").read_text(encoding="utf8") if (SRC / "images" / "PROVENANCE.md").exists() else ""
    for p in sorted((SRC / "images" / "figures").glob("*.png")):
        if not (SRC / "figures-src" / f"{p.stem}.py").exists():
            R.err(f"figure {p.name} has no generator script figures-src/{p.stem}.py (every line-art figure must be reproducible; see images/PROVENANCE.md)")
        im = Image.open(p).convert("RGB")
        a = np.asarray(im, dtype=int)
        if im.width < 800:
            R.err(f"figure {p.name} is only {im.width}px wide (needs >= 800 to print sharply)")
        edge = np.concatenate([a[:3].reshape(-1, 3), a[-3:].reshape(-1, 3), a[:, :3].reshape(-1, 3), a[:, -3:].reshape(-1, 3)])
        bg = np.median(edge, axis=0)
        off = (np.abs(edge - bg).max(axis=1) > 24).mean()
        if off > 0.002:
            R.err(f"figure {p.name}: art touches the image edge ({off:.1%} of the border differs from the background): cut off?")
        if a.std() < 5:
            R.err(f"figure {p.name} looks blank")
        ys, xs = np.where(np.abs(a - bg).max(axis=2) > 24)
        if len(ys):
            cover = ((ys.max() - ys.min()) * (xs.max() - xs.min())) / (a.shape[0] * a.shape[1])
            if cover < MIN_ART_COVERAGE:
                R.err(f"figure {p.name}: the art fills only {cover:.0%} of its canvas (needs >= {MIN_ART_COVERAGE:.0%}); crop the canvas or enlarge the art")
    for p in sorted((SRC / "images" / "photos").glob("*.jpg")):
        with Image.open(p) as im:
            if im.width < 600:
                R.err(f"photo {p.name} is only {im.width}px wide")
    ids = set(re.findall(r'<b id="(fig-[\d-]+)">', full))
    for m in re.finditer(r'href="#(fig-[\d-]+)"', full):
        if m.group(1) not in ids:
            R.err(f"figure link #{m.group(1)} goes nowhere (no such figure: the click would not reach an image)")
    if shutil.which("tesseract"):
        for p in sorted((SRC / "images" / "figures").glob("*.png")):
            tsv = subprocess.run(["tesseract", str(p), "-", "--psm", "11", "tsv"], capture_output=True, text=True).stdout
            rows = list(csv.DictReader(io.StringIO(tsv), delimiter="\t", quoting=csv.QUOTE_NONE))
            out = " ".join(r["text"] for r in rows if (r.get("text") or "").strip())
            for m in re.finditer(r"\b(?:Chapter|Ch\.?|Figure|Fig\.?)\s*\d+", out):
                R.err(f"figure {p.name} has a chapter/figure number drawn into it: '{m.group(0)}' (numbers must not be baked into art)")
            with Image.open(p) as _im:
                width = _im.width
            hs = [int(r["height"]) / width * 100 for r in rows
                  if (r.get("text") or "").strip() and float(r["conf"]) > 60 and len(r["text"].strip()) >= 3]
            if len(hs) >= 5 and statistics.median(hs) < MIN_TEXT_WIDTH_PCT:
                R.err(f"figure {p.name}: lettering is too small to print legibly (median text height {statistics.median(hs):.2f}% of the image width, needs >= {MIN_TEXT_WIDTH_PCT}%)")
    else:
        R.warn("tesseract not installed: skipped the check for chapter numbers drawn into figures")


def check_figure_refs(files, numbers, raw):
    """Every figure must be referenced from its own chapter's prose ({{F:k}}),
    so each figure is associated with the chapter that carries it."""
    for f in files:
        if build.kind_of(f) != "chapter":
            continue
        n, src = numbers[build.slug_of(f)], raw[f]
        defined = src.count("<b>Figure {{F}}:</b>")
        refs = sorted({int(k) for k in re.findall(r"\{\{F:(\d+)\}\}", src)})
        for k in refs:
            if not 1 <= k <= defined:
                R.err(f"chapter {n} ({f.name}): refers to Figure {n}.{k}, which does not exist (it has {defined} figures)")
        for k in range(1, defined + 1):
            if k not in refs:
                R.err(f"chapter {n} ({f.name}): Figure {n}.{k} has no in-chapter reference (cite it in the prose with {{{{F:{k}}}}})")
        for m in re.finditer(r'<div class="cap">(.*?)</div>', src, flags=re.S):
            for r in re.finditer(r"\{\{F:(\d+)\}\}", m.group(1)):
                R.err(f"chapter {n} ({f.name}): Figure {{{{F:{r.group(1)}}}}} sits inside a figure caption, quoting Figure {n}.{r.group(1)} to itself (move it into the prose)")


# ----------------------------------------------------------------------------------------- index
def check_index(files, numbers, letters, raw, full):
    """The back-of-book index is generated from source/index-terms.json; every entry must lead somewhere and the
    glossary's terms must all be indexed. (check_pdf.py verifies the printed page numbers.)"""
    import collections
    import html as _html
    ids = collections.Counter(re.findall(r'\bid="([^"]+)"', full))
    for i, n in sorted(ids.items()):
        if n > 1:
            R.err(f"the assembled book defines the id {i!r} {n} times (duplicate anchors break links)")
    if not build.INDEX_TERMS.is_file():
        R.err("source/index-terms.json is missing (the back-of-book index)")
        return
    try:
        terms = build.load_index_terms()
    except (ValueError, KeyError) as e:
        R.err(f"source/index-terms.json is not valid: {e}")
        return
    seen = {}
    for e in terms:
        key = build.index_sort_key(e["term"])
        if key in seen:
            R.err(f"index: the term {e['term']!r} is listed twice (also as {seen[key]!r})")
        seen[key] = e["term"]
    names = {e["term"].lower() for e in terms}
    chapters = {build.slug_of(f): build.resolve_part(f, raw[f], numbers, letters) for f in files if build.kind_of(f) == "chapter"}
    for e in terms:
        try:
            build.index_pattern(e)
        except re.error as err:
            R.err(f"index: the pattern for {e['term']!r} is not a valid regex: {err}")
            return
        for slug in e.get("in", []):
            if slug not in chapters:
                R.err(f"index: {e['term']!r} forces the unknown chapter {slug!r}")
        if "see" in e:
            if e["see"].lower() not in names:
                R.err(f"index: {e['term']!r} says see {e['see']!r}, which is not an index entry")
            elif any("see" in x for x in terms if x["term"].lower() == e["see"].lower()):
                R.err(f"index: {e['term']!r} sends the reader to {e['see']!r}, which is itself only a see-reference")
    plan = build.index_plan(chapters)
    for term, where in plan.items():
        if not where:
            R.err(f"index: {term!r} matches nothing in any chapter (remove it, or fix its pattern in source/index-terms.json)")
    anchors = len(re.findall(r'<span id="ix-', full))
    if anchors != sum(len(w) for w in plan.values()):
        R.err(f"index: {anchors} anchors in the book but {sum(len(w) for w in plan.values())} page references planned")
    if len(terms) < 100:
        R.err(f"index: only {len(terms)} entries (a book this size needs at least 100)")

    def norm(s):
        return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip().rstrip("s")

    have = {norm(e["term"]) for e in terms}
    prose = " \n ".join(re.sub(r"\{\{[^}]*\}\}", "", _html.unescape(re.sub(r"<[^>]+>", " ", t))) for t in chapters.values())
    gloss = next((f for f in files if f.stem.endswith("glossary")), None)
    if gloss is not None:
        for g in re.findall(r"<tr><td>(.*?)</td><td>", raw[gloss]):
            g = _html.unescape(re.sub(r"<[^>]+>", "", g))
            alts = [norm(re.sub(r"\(.*?\)", "", a)) for a in g.split("/")]
            if not any(a in have for a in alts):
                R.err(f"index: the glossary term {g!r} is not in the index")
            # a concept known by a standard name must be called that in the text where it is explained
            names = [re.sub(r"\(.*?\)", "", a).strip() for a in g.split("/")]
            used = any(re.search(r"(?<![A-Za-z0-9])" + re.escape(a).replace(r"\ ", r"[\s-]").replace(r"\-", r"[\s-]") + r"(?:e?s)?(?![A-Za-z0-9])",
                                 prose, re.I) for a in names)
            if not used:
                R.err(f"the glossary term {g!r} is never used by name in the chapters: where the concept is explained, "
                      "the text must call it by its standard name")


# ------------------------------------------------------------------------------ citations
def check_citations(files, numbers, letters, raw):
    sources = {k: v for k, v in json.loads((SRC / "bib" / "sources.json").read_text(encoding="utf8")).items() if not k.startswith("_")}
    lock = json.loads((SRC / "bib" / "lock.json").read_text(encoding="utf8"))
    for k in sorted(set(sources) ^ set(lock)):
        R.err(f"bib: {k} is in {'sources.json' if k in sources else 'lock.json'} only (run `make bib`)")
    dois = {}
    for k, e in lock.items():
        spec = sources.get(k, {})
        if not e.get("fetched"):
            R.err(f"bib: {k} was never fetched")
        if e["kind"] == "article":
            if e.get("doi"):          # records from INSPIRE or a web page have no DOI: not duplicates of each other
                if e["doi"] in dois:
                    R.err(f"bib: {k} and {dois[e['doi']]} are the same DOI")
                dois[e["doi"]] = k
            for field in ("title", "container", "year"):
                if not e.get(field):
                    R.err(f"bib: {k} has no {field}")
            if not e["authors"]:
                R.err(f"bib: {k} has no authors")
            for field in ("title", "container"):
                if re.search(r"[�]|&amp;|<[a-z]", e.get(field) or ""):
                    R.err(f"bib: {k} {field} is corrupted: {e[field]!r}")
        else:
            if not e.get("verified_strings"):
                R.err(f"bib: web source {k} has no verified strings")
        if spec.get("tier", "primary") not in ("primary", "official", "review"):
            R.err(f"bib: {k} has unknown tier {spec.get('tier')!r}")
        if spec.get("tier") == "review":
            seek = spec.get("seek_primary") or {}
            if not seek.get("queries") or not seek.get("note"):
                R.err(f"bib: {k} is a review source but has no seek_primary queries and note (policy: primary sources preferred, "
                      "and every build searches for one)")
            for rj in seek.get("rejected", []):
                if not rj.get("reason"):
                    R.err(f"bib: {k} rejected candidate {rj} without a reason")
        if e.get("override_reason"):
            R.warn(f"bib: {k} record corrected by hand: {e['override_reason']}")
    # markers: known keys, anchors near them, every source cited
    cited = set()
    for f, text in raw.items():
        if build.kind_of(f) not in ("chapter", "appendix"):
            continue
        resolved = build.resolve_part(f, text, numbers, letters)
        for m in re.finditer(r"\{\{cite:([a-z0-9,\s-]+)\}\}", resolved):
            before = plain(re.sub(r"\{\{cite:[^}]*\}\}", "", resolved[max(0, m.start() - 1500):m.start()]))[-400:].lower()
            for key in (k.strip() for k in m.group(1).split(",")):
                cited.add(key)
                if key not in lock:
                    R.err(f"{f.name}: citation of unknown source {key!r}")
                    continue
                if not any(a.lower() in before for a in lock[key]["anchors"]):
                    R.err(f"{f.name}: citation {key!r} is not near any of {lock[key]['anchors']} (misplaced citation?): ...{before[-90:]!r}")
    for k in sorted(set(lock) - cited):
        R.err(f"bib: source {k} is in the bibliography data but never cited")


# ------------------------------------------------------------------------------------ text
def check_deeper_layout(raw):
    """Example and Try-it headings in Going Deeper boxes must start their own line.

    A heading that shares its line with the preceding sentence (...frequency.
    Example 1: ...) is an error; write ...frequency.<br>Example 1: ... so the
    reader can scan the examples. Operates on raw source (headings are literal
    HTML outside any TeX block), split the way a reader sees it: one line per
    <br>. Also guards Example numbering: 1, 2, ... in order, no gaps or
    repeats. Mirrors check_units.deeper_block_htmls; kept local so this module
    never imports check_units."""
    for f, text in raw.items():
        for m in re.finditer(r'<div class="deeper">', text):
            depth, start = 0, m.start()
            for tm in re.finditer(r"</?div\b[^>]*>", text[m.start():]):
                depth += -1 if tm.group(0).startswith("</") else 1
                if depth == 0:
                    end = m.start() + tm.end()
                    break
            else:
                continue
            block = plain(text[start:end])
            for line in block.splitlines():
                hm = re.search(r"[.?!] (Example \d+:|Try it:)", line)
                if hm:
                    R.err(f"{f.name}: {hm.group(1)!r} shares its line with prose, start it on a new line: ...{line.strip()[:90]!r}")
            nums = re.findall(r"(?:^|\n)\s*Example (\d+):", block)
            if nums != [str(i) for i in range(1, len(nums) + 1)]:
                R.err(f"{f.name}: Example numbering out of sequence: {nums}")


def prose_nodes(full):
    body = checklib.body_of(full)
    body = re.sub(r'<p class="ref".*?</p>', "", body, flags=re.S)  # bibliography formatting is generated
    return re.findall(r">([^<>]+)<", body)


def check_text(full, raw):
    import html as _html
    for node in prose_nodes(full):
        t = _html.unescape(node)
        if '"' in t:
            R.err(f"straight double quote in prose (use curly quotes): ...{t.strip()[:80]!r}")
        if re.search(r"\b(?:TODO|FIXME|XXX|TBD|lorem ipsum)\b|\?\?\?", t, flags=re.I):
            R.err(f"placeholder text left in the book: {t.strip()[:80]!r}")
    for f, text in raw.items():
        if re.search(r"&(?!(?:[a-zA-Z][a-zA-Z0-9]*|#\d+|#x[0-9a-fA-F]+);)", re.sub(r"\{\{[^}]*\}\}", "", text)):
            bad = re.search(r"&(?!(?:[a-zA-Z][a-zA-Z0-9]*|#\d+|#x[0-9a-fA-F]+);).{0,25}", text).group(0)
            R.err(f"{f.name}: bare '&' (write &amp;): {bad!r}")
    body = checklib.body_of(full)
    blocks = list(re.finditer(r"<(p|li|td|h3)\b[^>]*>(.*?)</\1>", body, flags=re.S))
    blocks += list(re.finditer(r'<div class="(?:cap|intro|equation)">(.*?)</div>', body, flags=re.S))
    for m in blocks:
        t = plain(m.group(m.lastindex)).strip()
        if not t or "doi:" in t:
            continue
        if t.count("(") != t.count(")"):
            R.err(f"unbalanced parentheses: ...{t[:90]!r}")
        if t.count("“") != t.count("”"):
            R.err(f"unbalanced curly double quotes: ...{t[:90]!r}")
    for line in plain(body).splitlines():          # within one block of text, never across a heading and its paragraph
        flat = re.sub(r"\s+", " ", line)
        for m in re.finditer(r"\b([A-Za-z]{2,}) \1\b", flat, flags=re.I):
            if m.group(1).lower() not in ("that", "had"):
                R.err(f"doubled word '{m.group(0)}': ...{flat[max(0, m.start() - 40):m.end() + 40]!r}")
    # prose pointing at figures
    labels = set(re.findall(r'<b id="fig-[\d-]+">Figure ([\d.]+):', full))
    prose = re.sub(r'<b id="fig-[\d-]+">Figure [\d.]+:</b>', "", re.sub(r'<table class="toc.*?</table>', "", body, flags=re.S))
    for m in re.finditer(r"Figure (\d+\.\d+)", plain(prose)):
        if m.group(1) not in labels:
            R.err(f"prose refers to Figure {m.group(1)}, which does not exist")


# ------------------------------------------------------------------------------------ front
def check_counts(full, numbers):
    """The READMEs state counts about the book; they must match what the book really contains."""
    photos = len({s for s in re.findall(r'<img src="([^"]+)"', full) if "/photos/" in s})
    figs = len({s for s in re.findall(r'<img src="([^"]+)"', full) if "/figures/" in s})
    sources = len(set(re.findall(r'id="ref-([^"]+)"', full)))
    boxes = len(re.findall(r'<div class="deeper">', full))
    version = (HERE / "VERSION").read_text().strip()
    for readme in (HERE / "README.md", HERE.parent / "README.md"):
        t = readme.read_text(encoding="utf8")
        for pat, actual, what in ((r"(\d+) chapters", len(numbers), "chapters"), (r"(\d+) photographs", photos, "photographs"),
                                  (r"(\d+) line diagrams", figs, "line diagrams"),
                                  (r"(\d+) cited sources", sources, "cited sources"),
                                  (r"(\d+) worked \"Going Deeper\" boxes", boxes, "worked \"Going Deeper\" boxes"),
                                  (r"(\d+) \"Going Deeper\" boxes", boxes, "\"Going Deeper\" boxes")):
            for m in re.finditer(pat, t):
                if int(m.group(1)) != actual:
                    R.err(f"{readme.relative_to(HERE.parent)} says {m.group(0)!r} but the book has {actual} {what}")
        for m in re.finditer(r"Version (\d+\.\d+\.\d+)", t):
            if m.group(1) != version:
                R.err(f"{readme.relative_to(HERE.parent)} says Version {m.group(1)} but VERSION is {version}")
        if readme == HERE.parent / "README.md":
            for m in re.finditer(r"\| (\d+\.\d+\.\d+) \|", t):
                if m.group(1) != version:
                    R.err(f"{readme.relative_to(HERE.parent)} says Version {m.group(1)} but VERSION is {version}")
        else:
            for m in re.finditer(r"git tag `v(\d+\.\d+\.\d+)`", t):
                if m.group(1) != version:
                    R.err(f"{readme.relative_to(HERE.parent)} says tag v{m.group(1)} but VERSION is {version}")


def check_changelog():
    """Every version needs a CHANGELOG entry: it becomes the release notes, so a release can never omit its changes."""
    version = (HERE / "VERSION").read_text().strip()
    r = subprocess.run([sys.executable, str(HERE.parent / "tools" / "release_notes.py"), version], capture_output=True, text=True)
    if r.returncode != 0:
        R.err(f"CHANGELOG.md has no entry for the current version {version}: {r.stderr.strip()}")


def check_front(full):
    for lic in ("LICENSE", "LICENSE-CONTENT.txt"):
        if not (HERE.parent / lic).is_file():
            R.err(f"missing {lic} at the repository root")
    for needle, what in (("AI-generated content", "the AI-generation disclaimer"),
                         ('class="copyrightpage"', "the copyright page"),
                         ("CC BY-NC-SA 4.0", "the license statement on the copyright page"),
                         ('id="ref-', "a bibliography (no citations found)"),
                         ('class="toc lof"', "the List of Figures")):
        if needle not in full:
            R.err(f"{what} is missing from the book")
    if (HERE / "VERSION").read_text().strip() not in full:
        R.err("the version from VERSION is not printed in the book")


def main():
    files, numbers, letters = build.load_parts()
    raw = {f: f.read_text(encoding="utf8") for f in files}
    full = check_structure(files, numbers, letters, raw)
    check_images(full)
    check_figure_refs(files, numbers, raw)
    check_citations(files, numbers, letters, raw)
    check_text(full, raw)
    check_deeper_layout(raw)
    check_index(files, numbers, letters, raw, full)
    check_counts(full, numbers)
    check_changelog()
    check_front(full)
    R.finish(f"{len(numbers)} chapters, {len(letters)} appendices, {len(re.findall('<img ', full))} images, "
             f"{len(re.findall('class=\"cite\"', full))} citation markers")


if __name__ == "__main__":
    main()
