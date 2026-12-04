#!/usr/bin/env python3
"""Build the book PDF from its parts.

    python3 build.py            # assemble text/*.html -> book.html -> PDF (+ primary-source scan)
    python3 build.py --html     # only assemble book.html
    NO_NETWORK=1 python3 build.py   # skip the (best-effort) primary-source scan

Parts (text/NNN-slug.html, assembled in filename order):
    000          front matter (head, cover, copyright page, Contents, List of Figures, About)
    100-799      chapters, numbered 1, 2, 3 ... in file order
    800-899      appendices, lettered A, B, ... in file order
    900-998      back matter (the bibliography)
    999          closing tags
Prefixes are spaced by 10 so a new part needs no renaming. Everything that carries a number
or a page is filled in here; nothing is renumbered by hand:

    {{N}}            this chapter's number           {{S}}  next section number "N.k"
    {{F}}            next figure number "N.k"        {{A}}  this appendix's letter
    {{F:k}}          k-th figure of THIS chapter, as a link; write "Figure {{F:k}}"
    {{ref:slug}}     chapter number of text/NNN-slug.html, as a link
    {{cite:key,...}} numbered citation(s) [n]; numbers follow first appearance in the book
    {{BIBLIOGRAPHY}} the cited sources, formatted from bib/lock.json only
    {{TOC}} {{LOF}}  Contents and List of Figures (page numbers are resolved by the PDF engine)
    {{STYLE}} {{VERSION}}   {{COUNT:photos}} {{COUNT:figures}} {{COUNT:chapters}} (measured)

Needs: weasyprint and pdftotext (poppler); see ../requirements.txt.
Output: ../From_Orbiting_Clocks_to_the_Edge_of_Reality.pdf (book.html is generated, git-ignored).
"""
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

SRC = Path(__file__).resolve().parent
PDF = SRC.parent / "From_Orbiting_Clocks_to_the_Edge_of_Reality.pdf"
BOOK = SRC / "book.html"
LOCK = SRC / "bib" / "lock.json"
INDEX_TERMS = SRC / "index-terms.json"


def die(msg):
    sys.exit(f"build: {msg}")


def kind_of(path):
    prefix = int(path.name.split("-", 1)[0])
    if prefix == 0:
        return "front"
    if prefix == 999:
        return "end"
    return "chapter" if prefix < 800 else "appendix" if prefix < 900 else "back"


def slug_of(path):
    return path.stem.split("-", 1)[1]


def load_parts():
    files = sorted((SRC / "text").glob("*.html"))
    chapters = [f for f in files if kind_of(f) == "chapter"]
    appendices = [f for f in files if kind_of(f) == "appendix"]
    numbers = {slug_of(f): i + 1 for i, f in enumerate(chapters)}
    letters = {slug_of(f): chr(ord("A") + i) for i, f in enumerate(appendices)}
    return files, numbers, letters


def fig_id(label):
    return "fig-" + label.replace(".", "-")


def resolve_part(path, text, numbers, letters):
    """Fill the per-part counters ({{N}} {{S}} {{F}} {{A}}) and add anchors (ids)."""
    kind, slug = kind_of(path), slug_of(path)
    if kind == "chapter":
        n = numbers[slug]
        text = text.replace("{{N}}", str(n))
        text = text.replace('<div class="chapterhead">', f'<div class="chapterhead" id="ch-{slug}">', 1)
        count = iter(range(1, text.count("{{F}}") + 1))
        text = re.sub(r"<b>Figure \{\{F\}\}:</b>",
                      lambda m: (lambda lab: f'<b id="{fig_id(lab)}">Figure {lab}:</b>')(f"{n}.{next(count)}"), text)

        def figref(m):
            k = int(m.group(1))
            return f'<a class="xref" href="#{fig_id(f"{n}.{k}")}">{n}.{k}</a>'

        text = re.sub(r"\{\{F:(\d+)\}\}", figref, text)
        count = iter(range(1, text.count("{{S}}") + 1))
        text = re.sub(r"\{\{S\}\}", lambda m: f"{n}.{next(count)}", text)
    elif kind == "appendix":
        text = text.replace("{{A}}", letters[slug])
        text = re.sub(r"<h2>", f'<h2 id="app-{slug}">', text, count=1)
    elif kind == "back":
        text = re.sub(r"<h2>", f'<h2 id="back-{slug}">', text, count=1)
    return text


def link(href, inner):
    return f'<a href="#{href}">{inner}</a>'


# ----------------------------------------------------------------------- KaTeX
# Authoring convention: math lives in <script type="tex" data-id="..."> blocks
# (data-display="true" for display math, inline otherwise) and is pre-rendered
# to static KaTeX HTML at build time. No <script> tag may reach book.html.
KATEX_DIR = SRC / "katex"
KATEX_RENDER = KATEX_DIR / "render.js"
KATEX_CSS = KATEX_DIR / "katex.min.css"
KATEX_CACHE = SRC / ".katex-cache.json"   # generated; git-ignored
TEX_RE = re.compile(
    r'<script\s+type="tex"\s+data-id="([^"]+)"'
    r'(?:\s+data-display="(true|false)")?[^>]*>(.*?)</script\s*>', re.S)


def find_node():
    """A node binary, or die loudly: without it no TeX can be rendered."""
    found = shutil.which("node") or shutil.which("nodejs")
    if not found:
        fallback = Path.home() / ".local" / "bin" / "node"
        if fallback.exists():
            found = str(fallback)
    if not found:
        die("node is required to pre-render TeX (source/katex/); install node >= 18")
    return found


def collect_katex(text):
    """All TeX blocks in the assembled text, as [{id, tex, display}]."""
    blocks, seen = [], set()
    for m in TEX_RE.finditer(text):
        bid, display, tex = m.group(1), m.group(2) == "true", m.group(3).strip()
        if bid in seen:
            die(f"duplicate TeX block id {bid!r}")
        seen.add(bid)
        if not tex:
            die(f"TeX block {bid!r} is empty")
        blocks.append({"id": bid, "tex": tex, "display": display})
    return blocks


def render_katex(blocks):
    """Pre-render TeX blocks via source/katex/render.js (cached by content hash).

    Fails loudly when node/katex is missing or any block does not render."""
    if not blocks:
        return {}
    if not (KATEX_DIR / "node_modules" / "katex" / "package.json").exists():
        die("KaTeX is not installed (source/katex/node_modules is missing); run "
            "`npm install` in source/katex to vend it, then rebuild")
    with tempfile.TemporaryDirectory(prefix="katex-") as tmp:
        bp, op = Path(tmp) / "blocks.json", Path(tmp) / "out.json"
        bp.write_text(json.dumps(blocks), encoding="utf8")
        try:
            proc = subprocess.run([find_node(), str(KATEX_RENDER), str(bp), str(op), str(KATEX_CACHE)],
                                  capture_output=True, text=True)
        except OSError as e:
            die(f"could not run node to pre-render TeX: {e}")
        if proc.returncode != 0:
            die(f"TeX pre-render failed:\n{proc.stderr.strip() or proc.stdout.strip() or proc}")
        try:
            return json.loads(op.read_text(encoding="utf8"))
        except (OSError, ValueError) as e:
            die(f"TeX pre-render produced no usable output: {e}")


def substitute_katex(text, rendered):
    """Replace every <script type="tex"> block with its rendered KaTeX HTML."""
    def swap(m):
        bid = m.group(1)
        if bid not in rendered:
            die(f"TeX block {bid!r} was not rendered")
        return rendered[bid]

    text = TEX_RE.sub(swap, text)
    if re.search(r"<script\b", text, flags=re.I):
        die("a <script> tag survived TeX substitution; no scripts may reach book.html")
    return text


def katex_css():
    """Vendored katex.min.css (font URLs rewritten to fonts/katex/) plus the
    strike-through rule for cancelled units, plus hiding the semantic MathML
    copy from the print pipeline.

    KaTeX ships two copies: the visual HTML one and a semantic MathML one
    (with the raw TeX in <annotation>) that browsers hide with clip rules
    WeasyPrint does not support. Un-hidden, the print renderer dumps all
    three copies as overlapping text, so book.html hides the MathML copy:
    the visual copy is what prints, and the MathML copy is what the checks
    read back in checklib.plain()."""
    css = KATEX_CSS.read_text(encoding="utf8")
    return (css + "\n.kcancel{text-decoration:line-through;text-decoration-color:#c02727}\n"
            + ".katex .katex-mathml{display:none;}\n")


def toc_rows(files, numbers, letters, parts):
    rows = []
    for f in files:
        kind, slug = kind_of(f), slug_of(f)
        if kind == "chapter":
            title = re.search(r'<h2 class="chapter">(.*?)</h2>', parts[f]).group(1)
            label, target = f"<b>{numbers[slug]}</b> &nbsp; {title}", f"ch-{slug}"
        elif kind == "appendix":
            m = re.search(r"<h2[^>]*>Appendix (\S+) &mdash; (.*?)</h2>", parts[f])
            label, target = f"Appendix {m.group(1)} &nbsp; {m.group(2)}", f"app-{slug}"
        elif kind == "back":
            label, target = re.search(r"<h2[^>]*>(.*?)</h2>", parts[f]).group(1), f"back-{slug}"
        else:
            continue
        rows.append(f'<tr><td>{link(target, label)}</td><td class="pg"><a href="#{target}" class="pgref"></a></td></tr>')
    return "\n".join(rows)


def lof_rows(parts):
    rows = []
    for part in parts.values():
        for m in re.finditer(r'<b id="(fig-[\d-]+)">Figure ([\d.]+):</b> (.*?)</div>', part, flags=re.S):
            plain = html.unescape(re.sub(r"<[^>]+>", "", m.group(3))).strip()
            first = re.split(r"(?<=[.!?])\s", plain, maxsplit=1)[0]
            if len(first) > 105:
                first = first[:105].rsplit(" ", 1)[0] + " ..."
            rows.append(f'<tr><td>{link(m.group(1), f"<b>Figure {m.group(2)}</b> &nbsp; {html.escape(first)}")}</td>'
                        f'<td class="pg"><a href="#{m.group(1)}" class="pgref"></a></td></tr>')
    return "\n".join(rows)


# ---------------------------------------------------------------- citations and bibliography
def initials(given):
    return " ".join(p[0].upper() + "." for p in re.split(r"[\s-]+", given.replace(".", " ")) if p)


def format_authors(authors):
    if not authors:
        return ""
    first = authors[0]
    if first.get("collective") or "Collaboration" in first["family"]:
        return html.escape(first["family"])
    names = [f'{initials(a["given"])} {a["family"]}'.strip() for a in authors]
    if len(names) > 3:
        return html.escape(names[0]) + " et al."
    if len(names) == 1:
        return html.escape(names[0])
    return html.escape(", ".join(names[:-1]) + (", and " if len(names) > 2 else " and ") + names[-1])


def format_ref(e):
    esc = html.escape
    if e["kind"] == "web":
        return (f'{esc(e["publisher"])}, &ldquo;{esc(e["title"])}.&rdquo; '
                f'<a href="{esc(e["url"])}">{esc(e["url"])}</a> (retrieved {e["fetched"]}).')
    vol = e.get("volume") or ""
    series = re.fullmatch(r"s(\d)-(\d+)", vol)
    vol_html = (f' ({series.group(1)}rd ser.) <b>{series.group(2)}</b>' if series else f' <b>{esc(vol)}</b>' if vol else "")
    pages = re.sub(r"(?<=\d)-(?=\d)", "&ndash;", esc(e.get("pages") or ""))
    title = esc(re.sub(r'"([^"]*)"', "\u2018\\1\u2019", e["title"]))   # inner quotes inside the outer curly pair
    title = title if title[-1] in "?!" else title + ","
    parts = [format_authors(e["authors"]) + ",", f"&ldquo;{title}&rdquo;"]
    venue = f'<i>{esc(e["container"])}</i>{vol_html}' + (f", {pages}" if pages else "") + f' ({e["year"]}).'
    doi = f' <a href="https://doi.org/{e["doi"]}" class="doi">doi:{e["doi"].replace("/", "/<wbr>")}</a>' if e.get("doi") else ""
    return " ".join(parts) + " " + venue + doi


def process_citations(text, lock):
    order = []

    def number(key):
        if key not in lock:
            die(f"citation of unknown source {key!r} (add it to bib/sources.json and run `make bib`)")
        if key not in order:
            order.append(key)
        return order.index(key) + 1

    def cite(m):
        keys = [k.strip() for k in m.group(1).split(",")]
        inner = ", ".join(f'<a href="#ref-{k}">{number(k)}</a>' for k in keys)
        return f'<span class="cite">[{inner}]</span>'

    text = re.sub(r"\{\{cite:([a-z0-9,\s-]+)\}\}", cite, text)
    if "{{BIBLIOGRAPHY}}" in text:
        items = "\n".join(f'<p class="ref" id="ref-{k}"><span class="refnum">[{i + 1}]</span> {format_ref(lock[k])}</p>'
                          for i, k in enumerate(order))
        text = text.replace("{{BIBLIOGRAPHY}}", items)
        notes = []
        for i, k in enumerate(order):
            e = lock[k]
            if e.get("tier") == "review":
                notes.append(f"[{i + 1}] is a review article. It is cited because no primary source for these results could be found; "
                             "every build searches again for one.")
            if e.get("override_reason"):
                notes.append(f"[{i + 1}] The online record was corrected by hand: {html.escape(e['override_reason'])}.")
        text = text.replace("{{BIBNOTES}}", "".join(f'<p class="small">{n}</p>\n' for n in notes))
    return text, order


# ---------------------------------------------------------------------------------------- index
def load_index_terms():
    """The curated index entries (source/index-terms.json), sorted as printed."""
    terms = json.loads(INDEX_TERMS.read_text(encoding="utf8"))["terms"]
    return sorted(terms, key=lambda e: index_sort_key(e["term"]))


def index_sort_key(term):
    t = unicodedata.normalize("NFKD", term).encode("ascii", "ignore").decode().lower()
    t = re.sub(r"^(the|a|an) ", "", t)
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def index_pattern(entry):
    """Compiled, whole-word pattern for an entry (the term itself unless it gives its own regex)."""
    rx = entry.get("match") or re.escape(entry["term"]).replace("\\ ", " ") + "(?:e?s)?"     # plural allowed by default
    rx = rx.replace(" ?", r"\s*").replace(" ", r"\s+")        # a space in a pattern matches any run of whitespace
    return re.compile(r"(?<![A-Za-z0-9_])(?:" + rx + r")(?![A-Za-z0-9_])", 0 if entry.get("case") else re.I)


def _fold(token):
    """Visible text of one text token with HTML entities decoded, plus a map from folded offsets to raw offsets."""
    folded, offsets, pos = [], [], 0
    for piece in re.split(r"(&#?\w+;)", token):
        if re.fullmatch(r"&#?\w+;", piece):
            ch = html.unescape(piece)
            folded.append(ch)
            offsets.extend([pos] * len(ch))
        else:
            folded.append(piece)
            offsets.extend(range(pos, pos + len(piece)))
        pos += len(piece)
    return "".join(folded), offsets


def index_matches(text, pattern):
    """Matches of pattern in the visible text of one part, as (token index, raw offset in that token)."""
    out, skip = [], 0
    for i, tok in enumerate(re.split(r"(<[^>]+>|\{\{[^}]*\}\})", text)):
        if tok.startswith("<"):
            # TeX source blocks are never indexed: they are substituted away
            # after the index plan is made, so only the rendered math (and
            # never the raw \commands) could ever be visible here.
            if re.match(r"<script\b[^>]*\btype=\"tex\"", tok, flags=re.I):
                skip += 1
            elif re.match(r"</script\b", tok, flags=re.I):
                skip = max(0, skip - 1)
            elif re.match(r"<(script|style)\b", tok, flags=re.I):
                skip += 1
            elif re.match(r"</(script|style)\b", tok, flags=re.I):
                skip = max(0, skip - 1)
            continue
        if skip or tok.startswith("{{"):
            continue
        folded, offsets = _fold(tok)
        out.extend((i, offsets[m.start()]) for m in pattern.finditer(folded))
    return out


def index_plan(chapter_text):
    """For every entry, the chapters it is referenced in, as {term: [(chapter slug, matches in it), ...]} in book order.
    chapter_text maps chapter slug -> that chapter's source text. A chapter is referenced when it has at least
    `min` matches (default 2); at most `max` chapters (default 6, the ones with the most matches); an entry with
    no such chapter falls back to the chapter where it occurs most. `in` forces the chapters."""
    plan = {}
    for e in load_index_terms():
        if "see" in e:
            continue
        pat = index_pattern(e)
        counts = [(slug, len(index_matches(t, pat))) for slug, t in chapter_text.items()]
        counts = [(s, n) for s, n in counts if n]
        if "in" in e:
            chosen = [(s, n) for s, n in counts if s in e["in"]]
        else:
            chosen = [(s, n) for s, n in counts if n >= e.get("min", 2)]
            if not chosen and counts:
                chosen = [max(counts, key=lambda sn: sn[1])]
            keep = sorted(chosen, key=lambda sn: -sn[1])[: e.get("max", 6)]
            chosen = [sn for sn in chosen if sn in keep]
        plan[e["term"]] = chosen
    return plan


def anchor_id(term, slug):
    return "ix-" + re.sub(r"[^a-z0-9]+", "-", index_sort_key(term)) + "-" + slug


def insert_index_anchors(slug, text, plan):
    """Anchor every entry that is referenced in this chapter at the first word of its first match. The word itself is
    wrapped (an empty span before it can end up on the previous page when the word wraps), so the anchor always
    sits on the same page as the text."""
    wanted = [(e, index_pattern(e)) for e in load_index_terms() if "see" not in e and any(s == slug for s, _ in plan.get(e["term"], []))]
    tokens = re.split(r"(<[^>]+>|\{\{[^}]*\}\})", text)
    words = {}                                          # (token index, word start, word end) -> [anchor ids]
    for e, pat in wanted:
        hits = index_matches(text, pat)
        if hits:
            i, off = hits[0]
            tok = tokens[i]
            start = max((m.end() for m in re.finditer(r"\s", tok[:off])), default=0)
            m = re.search(r"\s", tok[off:])
            end = off + m.start() if m else len(tok)
            words.setdefault((i, start, end), []).append(anchor_id(e["term"], slug))
    for (i, start, end), ids in sorted(words.items(), key=lambda kv: (kv[0][0], -kv[0][1])):
        tok = tokens[i]
        tokens[i] = tok[:start] + "".join(f'<span id="{a}">' for a in ids) + tok[start:end] + "</span>" * len(ids) + tok[end:]
    return "".join(tokens)


def index_anchor_words(slug, text, plan):
    """{term: the word its anchor wraps} for one chapter: the first word of the entry's first match."""
    out = {}
    tokens = re.split(r"(<[^>]+>|\{\{[^}]*\}\})", text)
    for e in load_index_terms():
        if "see" in e or not any(s == slug for s, _ in plan.get(e["term"], [])):
            continue
        hits = index_matches(text, index_pattern(e))
        if hits:
            i, off = hits[0]
            word = html.unescape(re.split(r"\s", tokens[i][off:], maxsplit=1)[0])
            out[e["term"]] = re.match(r"[^\W_]+", word).group(0) if re.match(r"[^\W_]+", word) else word
    return out


def index_html(plan):
    rows, letter = [], None
    by_term = {e["term"]: e for e in load_index_terms()}
    for term in sorted(by_term, key=lambda t: index_sort_key(t)):
        e = by_term[term]
        first = index_sort_key(term)[:1].upper()
        first = first if first.isalpha() else "0\u20139"
        if first != letter:
            rows.append(f'<p class="ixletter">{first}</p>')
            letter = first
        if "see" in e:
            rows.append(f'<p class="ix"><span class="ixterm">{html.escape(term)}</span>, <i>see</i> {html.escape(e["see"])}</p>')
            continue
        refs = "".join(f'<a class="pgref" href="#{anchor_id(term, s)}"></a>' for s, _ in plan[term])
        rows.append(f'<p class="ix"><span class="ixterm">{html.escape(term)}</span>, {refs}</p>')
    return "\n".join(rows)


def assemble(body_start=None):
    files, numbers, letters = load_parts()
    parts = {f: resolve_part(f, f.read_text(encoding="utf8"), numbers, letters) for f in files}
    chapter_text = {slug_of(f): parts[f] for f in files if kind_of(f) == "chapter"}
    plan = index_plan(chapter_text)
    # the Contents and List of Figures copy titles and captions from `parts`; only the book text gets index anchors
    anchored = {f: insert_index_anchors(slug_of(f), parts[f], plan) if kind_of(f) == "chapter" else parts[f] for f in files}
    text = "".join(anchored[f] for f in files)
    # wrap the numbered body (chapters, appendices, back matter) so it gets its own page numbering
    first = next(f for f in files if kind_of(f) == "chapter")
    end = next(f for f in files if kind_of(f) == "end")
    text = text.replace(anchored[first], '<div class="mainmatter">\n' + anchored[first], 1)
    text = text.replace(anchored[end], "</div>\n" + anchored[end], 1)
    text = text.replace("{{TOC}}", toc_rows(files, numbers, letters, parts))
    text = text.replace("{{LOF}}", lof_rows(parts))
    text = text.replace("{{INDEX}}", index_html(plan))
    css = (SRC / "style.css").read_text(encoding="utf8") + "\n" + katex_css()
    # the body's page numbers restart at 1 on its first physical page (found by a first pass)
    css = css.replace("/*BODYSTART*/", f"@page :nth({body_start}) {{ counter-reset: page 1; }}" if body_start else "")
    text = text.replace("{{STYLE}}", css)
    text = text.replace("{{VERSION}}", (SRC.parent / "VERSION").read_text().strip())
    # counts the book states about itself are measured, never typed
    srcs = set(re.findall(r'<img src="([^"]+)"', text))
    text = text.replace("{{COUNT:photos}}", str(sum(1 for s in srcs if "/photos/" in s)))
    text = text.replace("{{COUNT:figures}}", str(sum(1 for s in srcs if "/figures/" in s)))
    text = text.replace("{{COUNT:chapters}}", str(len(numbers)))
    text = re.sub(r"\{\{aref:([a-z0-9-]+)\}\}", lambda m: f'<a class="xref" href="#app-{m.group(1)}">{letters[m.group(1)]}</a>', text)
    # answer-key labels stay plain; every other chapter reference becomes a link
    text = re.sub(r"<b>Ch \{\{ref:([a-z0-9-]+)\}\}",
                  lambda m: f"<b>Ch {numbers[m.group(1)]}" if m.group(1) in numbers else m.group(0), text)

    def ref(m):
        if m.group(1) not in numbers:
            die(f"unknown chapter reference {{{{ref:{m.group(1)}}}}}")
        return f'<a class="xref" href="#ch-{m.group(1)}">{numbers[m.group(1)]}</a>'

    text = re.sub(r"\{\{ref:([a-z0-9-]+)\}\}", ref, text)
    lock = json.loads(LOCK.read_text(encoding="utf-8")) if LOCK.exists() else {}
    text, _order = process_citations(text, lock)
    # TeX renders last: index anchors and citations never land inside a
    # TeX source block, and no <script> tag survives into book.html.
    text = substitute_katex(text, render_katex(collect_katex(text)))
    left = re.findall(r"\{\{[^}]*\}\}", text)
    if left:
        die(f"unresolved placeholders: {sorted(set(left))}")
    return text


def norm(s):
    s = s.replace("\u201c", '"').replace("\u201d", '"').replace("\u2018", "'").replace("\u2019", "'")
    return re.sub(r"\s+", " ", s).strip()


def first_body_page():
    """Physical (1-based) page of the first chapter's opener in the PDF just built."""
    files, _, _ = load_parts()
    f = next(f for f in files if kind_of(f) == "chapter")
    title = norm(html.unescape(re.sub(r"<[^>]+>", "", re.search(r'<h2 class="chapter">(.*?)</h2>', f.read_text(encoding="utf8")).group(1))))
    raw = subprocess.run(["pdftotext", str(PDF), "-"], check=True, capture_output=True, text=True).stdout
    pages = [norm(p) for p in raw.split("\f")]
    start = next(i for i, p in enumerate(pages) if "How to read this book" in p)
    hit = next((i for i in range(start + 1, len(pages)) if title in pages[i]), None)
    if hit is None:
        die("could not find the first chapter's opening page")
    return hit + 1


def render(text):
    BOOK.write_text(text, encoding="utf8")
    subprocess.run([sys.executable, "-m", "weasyprint", str(BOOK), str(PDF), "--pdf-variant", "pdf/ua-1"],
                   check=True, cwd=SRC)


def seek_primary_sources():
    """Best-effort: ask the bibliography scanner whether a primary source has turned up for any secondary one."""
    if os.environ.get("NO_NETWORK"):
        return
    try:
        subprocess.run([sys.executable, str(SRC / "bib" / "seek.py")], timeout=90, check=False)
    except subprocess.TimeoutExpired:
        print("seek: skipped (timed out)")


def main():
    if "--html" in sys.argv:
        BOOK.write_text(assemble(), encoding="utf8")
        return
    render(assemble())                      # pass 1: find where the numbered body starts
    start = first_body_page()
    render(assemble(start))                 # pass 2: restart the page numbers there
    if first_body_page() != start:
        die("the body's first page moved after numbering was applied; rerun")
    seek_primary_sources()


if __name__ == "__main__":
    main()
