"""Shared helpers for the check scripts (check_book.py, check_numbers.py, check_pdf.py)."""
import html
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "source"
sys.path.insert(0, str(SRC))
import build  # noqa: E402


class Report:
    def __init__(self, name):
        self.name, self.errors, self.warnings = name, [], []

    def err(self, msg):
        self.errors.append(msg)

    def warn(self, msg):
        self.warnings.append(msg)

    def finish(self, ok_summary):
        for w in self.warnings:
            print("warning:", w)
        if self.errors:
            print(f"\n{self.name}: {len(self.errors)} problem(s):")
            for e in self.errors:
                print(" -", e)
            sys.exit(1)
        print(f"{self.name} OK: {ok_summary}" + (f" ({len(self.warnings)} warning(s))" if self.warnings else ""))


def body_of(book_html):
    """The <body> of the assembled book, without the stylesheet."""
    return book_html.split("<body>", 1)[1]


_TAG_RE = re.compile(r"<(/?)([A-Za-z][A-Za-z0-9]*)\b[^>]*?(/?)>", re.S)


def _drop_spans(fragment, cls):
    """Remove every <span ... class="... cls ...">...</span>, nesting-aware."""
    open_re = re.compile(r"<span\b[^>]*\b" + cls + r"\b[^>]*>", re.S)
    out, pos = [], 0
    while True:
        m = open_re.search(fragment, pos)
        if not m:
            out.append(fragment[pos:])
            break
        out.append(fragment[pos:m.start()])
        depth, i = 1, m.end()
        while depth:
            n = _TAG_RE.search(fragment, i)
            if not n:
                raise ValueError(f"unclosed <span> for class {cls}")
            if n.group(2).lower() == "span":
                if n.group(1):
                    depth -= 1
                elif not n.group(3):
                    depth += 1
            i = n.end()
        pos = i
    return "".join(out)


def _balanced_inner(s, i):
    """Inner HTML and end index of the element whose open tag starts at i."""
    m = _TAG_RE.match(s, i)
    if not m or m.group(1) or m.group(3):
        raise ValueError("not an open tag")
    tag, depth, j, start = m.group(2).lower(), 1, m.end(), m.end()
    while depth:
        n = _TAG_RE.search(s, j)
        if not n:
            raise ValueError(f"unclosed <{tag}>")
        if n.group(2).lower() == tag:
            if n.group(1):
                depth -= 1
            elif not n.group(3):
                depth += 1
        j = n.end()
    return s[start:n.start()], j


_MATHML_OPEN = re.compile(r"<(msup|msub|msqrt|mfrac|annotation)\b[^>]*>", re.S)
_SUP1 = str.maketrans("0123456789-+", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺")


def _sup_mark(exp):
    """Superscript exponent in plain text: always the ^(x) form, mirroring
    the <sup> rule exactly.

    KaTeX output must read back exactly like the <sup> entity soup it
    replaces, so converted lines keep matching the existing check patterns
    with no edits: TeX 10^8 surfaces as 10^(8), just as 10<sup>8</sup> did.
    (Literal &sup2;/&sup3; entities in unconverted prose still decode to
    \u00b2/\u00b3 via html.unescape on a separate path; that surface is
    unchanged.)"""
    return "^(" + exp.strip() + ")"


def _mathml_to_text(s):
    """KaTeX MathML copy -> the plain-text surface the checks regex.

    Only the semantic (MathML) copy is converted; the presentational
    katex-html copy is aria-hidden duplication and is dropped by the caller.
    msup/msub mirror the <sup>/<sub> rules, mfrac reads as a spaced slash,
    msqrt as √(...), and <annotation> (raw TeX source) is dropped so
    backslash commands never leak into check text."""
    out, pos = [], 0
    while True:
        m = _MATHML_OPEN.search(s, pos)
        if not m:
            out.append(s[pos:])
            break
        out.append(s[pos:m.start()])
        kind = m.group(1)
        inner, pos = _balanced_inner(s, m.start())
        if kind == "annotation":
            continue
        if kind == "msqrt":
            out.append("√(" + _mathml_to_text(inner) + ")")
            continue
        # msup / msub / mfrac hold exactly two child elements (KaTeX emits no
        # whitespace between them): convert each child, then join.
        kids = []
        j = 0
        while True:
            t = _TAG_RE.search(inner, j)
            if not t:
                break
            if t.group(1) or t.group(3):
                j = t.end()
                continue
            kid, j = _balanced_inner(inner, t.start())
            kids.append(_mathml_to_text(kid))
        kids = [k for k in kids if k.strip()]
        if kind == "msup" and len(kids) == 2:
            out.append(kids[0] + _sup_mark(kids[1]))
        elif kind == "msub" and len(kids) == 2:
            out.append(kids[0] + "_(" + kids[1] + ")")
        elif kind == "mfrac" and len(kids) == 2:
            out.append(kids[0] + " / " + kids[1])
        else:
            out.append(_mathml_to_text(inner))
    return "".join(out)


def plain(fragment):
    """Readable text of an HTML fragment: <sup>8</sup> -> ^(8), minus sign normalised, entities decoded.

    KaTeX output maps back onto the same surface: the aria-hidden katex-html
    copy is dropped (it duplicates the semantic copy), the MathML copy reads
    msup/single-digit -> ²/³ (as &sup2;/&sup3; decode), msup/longer -> ^(x),
    msub -> _(x), mfrac -> spaced slash, msqrt -> √(...), and × is spaced as
    in the authored entity text. The checks' regexes then read converted
    lines exactly as they read the old <sup>/entity soup."""
    s = _drop_spans(fragment, "katex-html")
    s = _mathml_to_text(s)
    s = re.sub(r"<sup>(.*?)</sup>", r"^(\1)", s)
    s = re.sub(r"<sub>(.*?)</sub>", r"_(\1)", s)
    s = re.sub(r"<br\s*/?>|</p>|</div>|</li>|</tr>|</h\d>|</table>", "\n", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s)
    s = s.replace("\u2212", "-")
    s = s.replace("\u22c5", "\u00b7")  # KaTeX \cdot reads as the book's middot
    for _thin in ("\u00a0", "\u2009", "\u200a", "\u202f"):
        s = s.replace(_thin, " ")
    s = re.sub(r"\s*\u00d7\s*", " \u00d7 ", s)
    return s


def pdf_pages(pdf, layout=False):
    cmd = ["pdftotext"] + (["-layout"] if layout else []) + [str(pdf), "-"]
    return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout.split("\f")
