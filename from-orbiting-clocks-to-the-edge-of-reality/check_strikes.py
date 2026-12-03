#!/usr/bin/env python3
"""Strike-through completeness gate for the KaTeX era.   python3 check_strikes.py   (also runs inside `make check`)

Authoring convention (see source/katex/render.js and the pilot box in
source/text/160-black-holes.html): units ride along inside the TeX as
\\mathrm{...}; every unit token wears \\mathrm, bare letters are variables
and are never counted. Exponents go OUTSIDE the cancel
(\\cancel{\\mathrm{s}}^2, never \\cancel{\\mathrm{s}^2}), and partial
cancellations expand powers (s^2 . s/s^2 with only the pair struck).

For a worked step of the form \\frac{NUM}{DEN}, every unit symbol that
appears in BOTH numerator and denominator must be struck through
(\\cancel{...}) on BOTH sides, exactly the cancelled amount
min(top, bottom). A \\cancel on only one side, or a shared unit with no
\\cancel at all, is reported as a miss.

Step separation first: a fraction with NO strikes is a substitution/carrier
step -- units ride along, no claim is made, and it passes untouched. Never
mix substitution with cancellation in one fraction.

HOOKUP (Tier-3 fail-the-build path): check_units.tier3() calls
tier_strikes() below, which reads the TeX straight out of the book's Work
source lines (the <script type="tex"> blocks inside each div.worked,
split on literal <br> exactly like Tier 1). A miss is an R.err, so the
build fails the same way Tier-3 accounting failures fail it.
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "source"
sys.path.insert(0, str(SRC))
import build  # noqa: E402


def split_frac(tex):
    """Find \\frac{A}{B} groups; return list of (num, den) with brace matching.

    \\dfrac and \\tfrac share the same {num}{den} shape and the same strike
    rule, so they ride the same path (matched longest-first so \\dfrac is
    not misread as \\frac)."""
    out, i, n = [], 0, len(tex)
    while True:
        hits = [(tex.find(cmd, i), cmd) for cmd in ("\\dfrac", "\\tfrac", "\\frac")]
        hits = [(p, c) for p, c in hits if p >= 0]
        if not hits:
            return out
        i, cmd = min(hits)
        j = i + len(cmd)
        while j < n and tex[j] in " \t":
            j += 1
        groups = []
        for _ in range(2):
            if j >= n or tex[j] != "{":
                break
            d, k = 0, j
            while k < n:
                if tex[k] == "{":
                    d += 1
                elif tex[k] == "}":
                    d -= 1
                    if d == 0:
                        break
                k += 1
            groups.append(tex[j + 1:k])
            j = k + 1
        if len(groups) == 2:
            out.append(tuple(groups))
        i = j


_SUPER = str.maketrans("²³⁴⁵⁶⁷⁸⁹⁰", "234567890")


def _read_braced(s, i):
    """s[i] is '{'; return (inner, index_after_closing)."""
    assert s[i] == "{"
    d, j, n = 0, i, len(s)
    while j < n:
        if s[j] == "{":
            d += 1
        elif s[j] == "}":
            d -= 1
            if d == 0:
                return s[i + 1:j], j + 1
        j += 1
    return s[i + 1:], n


def _read_exp_at(s, i):
    """Read an exponent at index i; return (value, end_index)."""
    n = len(s)
    while i < n and s[i] == " ":
        i += 1
    if i < n and s[i] == "^":
        i += 1
        while i < n and s[i] == " ":
            i += 1
        if i < n and s[i] == "{":
            inner, j = _read_braced(s, i)
            try:
                return int(inner.translate(_SUPER)), j
            except ValueError:
                return 1, j
        if i < n and (s[i].isdigit() or s[i] in "²³⁴⁵⁶⁷⁸⁹⁰"):
            return int(s[i].translate(_SUPER)), i + 1
        return 1, i
    if i < n and s[i] in "²³⁴⁵⁶⁷⁸⁹⁰":
        return int(s[i].translate(_SUPER)), i + 1
    return 1, i


def _has_cancel(s):
    return "\\cancel" in s


def _unit_exponents(group):
    """Map each unit letter (inside \\mathrm only) to (struck_exp, plain_exp)."""
    struck, plain = {}, {}

    def harvest(text, base_exp, store):
        i = 0
        n = len(text)
        while i < n:
            m = re.match(r"\\mathrm\{([^{}]*)\}", text[i:])
            if m:
                inner = m.group(1)
                j = i + len(m.group(0))
                exp, j = _read_exp_at(text, j)
                for ch in inner:
                    if ch.isalpha():
                        store[ch] = store.get(ch, 0) + base_exp * exp
                i = j
                continue
            m = re.match(r"\\[a-zA-Z]+", text[i:])
            if m:
                i += len(m.group(0))
                continue
            i += 1

    # struck: inside \cancel{...} at depth 0 of the group
    for m in re.finditer(r"\\cancel\{", group):
        g, end = _read_braced(group, m.end() - 1)
        exp, _ = _read_exp_at(group, end)
        harvest(g, exp, struck)
    # plain: mask out \cancel{...} spans, then harvest \mathrm
    masked, spans = group, []
    for m in re.finditer(r"\\cancel\{", group):
        _, end = _read_braced(group, m.end() - 1)
        spans.append((m.start(), end))
    for a, b in sorted(spans, reverse=True):
        masked = masked[:a] + " " * (b - a) + masked[b:]
    harvest(masked, 1, plain)
    return struck, plain


def check(tex):
    """Return list of miss descriptions (empty = clean).

    Step separation first: a fraction with NO strikes is a
    substitution/carrier step -- units ride along, no claim is made,
    and it passes untouched. Never mix substitution with cancellation
    in one fraction.

    Strike completeness second: once a fraction strikes anything, EVERY
    unit shared with the other side must be struck, exactly the cancelled
    amount min(top, bottom). So s^4/s^2 must be written s^2.s^2/s^2 with
    only the pair struck; striking the whole s^4 fails, and striking
    m while leaving a shared s unstruck fails.
    """
    misses = []
    for num, den in split_frac(tex):
        if not _has_cancel(num) and not _has_cancel(den):
            continue  # pure substitution/carrier: units ride, no claim made
        cn, cp = _unit_exponents(num)
        dn, dp = _unit_exponents(den)
        top = {u: cn.get(u, 0) + cp.get(u, 0) for u in set(cn) | set(cp)}
        bot = {u: dn.get(u, 0) + dp.get(u, 0) for u in set(dn) | set(dp)}
        for u in sorted(set(top) & set(bot)):
            t, b = top[u], bot[u]
            cancel = min(t, b)
            if cancel == 0:
                continue
            st, sb = cn.get(u, 0), dn.get(u, 0)
            if st != cancel or sb != cancel:
                misses.append(
                    f"{u!r}: {t} over {b} cancels {cancel}, but struck "
                    f"{st} top / {sb} bottom -- expand powers and strike "
                    f"only the cancelled pair"
                )
                continue
    return misses


def iter_work_tex(path):
    """(label, tex) for every TeX block on a Work source line of a file.

    Reads the raw source HTML: each <div class="worked"> split on literal
    <br>, exactly like the Tier-1 lint, so the gate sees what the author
    wrote, not the rendered output."""
    html = path.read_text(encoding="utf8")
    for wm in re.finditer(r'<div class="worked">(.*?)</div>', html, re.S):
        for raw in wm.group(1).split("<br>"):
            for m in build.TEX_RE.finditer(raw):
                yield path.name, m.group(3).strip()


def tier_strikes(report):
    """Fail-the-build gate: every Work TeX block must strike cleanly."""
    n = 0
    for f in sorted((SRC / "text").glob("*.html")):
        for label, tex in iter_work_tex(f):
            for miss in check(tex):
                report.err(f"{label}: strike miss ({miss}) in Work TeX: {tex[:120]!r}")
                n += 1
    return n


def main():
    from checklib import Report
    r = Report("strikes")
    tier_strikes(r)
    files = sum(1 for _ in sorted((SRC / "text").glob("*.html")))
    blocks = sum(1 for f in sorted((SRC / "text").glob("*.html")) for _ in iter_work_tex(f))
    r.finish(f"{blocks} Work TeX block(s) across {files} file(s) strike clean")


if __name__ == "__main__":
    main()
