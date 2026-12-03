#!/usr/bin/env python3
"""Units check for the book's Going Deeper boxes.   python3 check_units.py   (make check)

check_numbers.py verifies the arithmetic only, not the units. This script is the
machine backstop for the units convention: units ride along through every Work
line, and cancellations are shown.

TIER 1 -- bare-number lint. Every <div class="worked"> line that contains a
number must visibly carry units, unless the line matches the allowlist below of
legitimately pure numbers: dimensionless ratios the text states as pure (the
Bell box's S and E values), counts, exact scalings (gamma from an exact
speed, the 2 in "divide by 2"), and other pure numbers the text states as
dimensionless. A flagged line is an error.

TIER 2 -- dimensional check. One check per Work quantity below, recomputed
with pint from the same inputs the text states, asserting the printed number
(at its printed precision, same tolerance as check_numbers.py) AND the printed
unit. Each check is: label, pint quantity recomputed from the text's inputs,
target unit, regex matching the printed number with its unit.

Boxes that use c = 1 with distances in light-seconds encode the convention
explicitly (distances in light-seconds, c = 1 light-second per second).

TIER 3 -- conversion accounting. Whenever a worked line uses a unit for the
first time in its box, the line (or the one before it) must show the
accounting: an operator (x, /) or a stated identity (since, because, per,
1 eV = ..., pure number, dimensionless, ...). A line that restates a result
in new units with no work shown ("= 11.2 km/s" after a line in m/s) is an
error, even though Tier 1 passes it.
"""

import re
from math import pi, sqrt

import checklib
from checklib import Report, build, plain
from pint import DimensionalityError, UndefinedUnitError, UnitRegistry

R = Report("units")
N = r"(-?[\d,]+(?:\.\d+)?(?:\s*×\s*10\^\(-?\d+\))?)"          # a printed number, maybe in scientific form

ureg = UnitRegistry()


def ensure(name, definition):
    """Define a unit pint lacks; never redefine one it ships."""
    try:
        ureg(name)
    except UndefinedUnitError:
        ureg.define(definition)


ensure("light_second", "light_second = 299792458 * meter")
ensure("light_year", "light_year = 9460730472580800 * meter")
ensure("parsec", "parsec = 3.08567758149137e16 * meter")
ensure("megaparsec", "megaparsec = 1e6 * parsec")
ensure("amu", "amu = 1.66053906660e-27 * kilogram")
ensure("book_year", "book_year = 31557600 * second")
for _n, _d in (("electron_volt", "electron_volt = 1.602176634e-19 * joule"),):
    ensure(_n, _d)

ls = ureg.light_second
ly = ureg.light_year
yr = ureg.book_year
c_light = 1 * ls / ureg.second  # the c = 1 convention: 1 light-second per second


def parse(s):
    s = s.replace(",", "").replace(" ", "")
    m = re.fullmatch(r"(-?\d+(?:\.\d+)?)(?:×10\^\((-?\d+)\))?", s)
    mant, exp = float(m.group(1)), int(m.group(2) or 0)
    decimals = len(m.group(1).split(".")[1]) if "." in m.group(1) else 0
    return mant * 10 ** exp, 10 ** (-decimals) * 10 ** exp


# ---------------------------------------------------------------- Tier 1
# A Work line "carries units" if it matches any of these. Both the <sup> tag
# form (m^(2)) and the entity form (m²) occur in plain text, so both are listed.
UNIT_RES = [re.compile(p) for p in (
    r"m/s", r"m\^\(2\)/s\^\(2\)", r"m\^\(3\)", r"[²³]", r"/s", r"kg", r"J",
    r"eV", r"Hz", r"(?<![\w])W(?![\w])", r"(?<![\w])K(?![\w])", r"km/s",
    r"\bkm\b", r"Mpc", r"light-second", r"light-year", r"per year",
    r"(?<![\w])years?(?![\w])", r"per cubic meter", r"per tonne", r"tonnes?",
    r"\bmm\b", r"µm", r"nanoseconds?", r"(?<![\w])minutes?(?![\w])",
    r"(?<![\w])hours?(?![\w])", r"(?<![\w])seconds?(?![\w])",
    r"arcseconds?", r"arcminutes?",
    r"(?<![\wµ/])s(?![\w/])", r"(?<![\w/])m(?![\w/×])", r"(?<![\w/])cm(?![\w/])",
    r"(?<![\w])pc(?![\w])", r"MeV", r"keV", r"TeV",
    r"(?<![\w])u(?![\w/])", r"farads?", r"coulombs?", r"volts?", r"newtons?", r"amperes?", r"watts?",
    r"F/m", r"N/A",
    r"%", r"pure number", r"dimensionless", r"1/s", r"/s", r"s/m",
    r"\bnm\b", r"[µμ][ms]",  # μ is U+03BC: KaTeX \mu renders it (U+00B5 has no KaTeX metrics)
    r"(?<=\d)c(?![\w])", r"c\^\(", r"c[²³]", r"\bc\b",
)]
# Degree-marked angle lines are NOT auto-passing; the Bell E values are
# explicitly allowlisted below.

# Lines with numbers but no units that are legitimate because the quantities
# are pure numbers the text states as dimensionless (comment says why).
ALLOW = [(re.compile(p), why) for p, why in (
    (r"c = 1 / √\(ε", "symbolic definition of c, no numbers computed"),
    (r"\(Δs\)\^\(2\)=\(cΔt\)", "symbolic interval definition, no numbers computed"),
    (r"1 / √\(1-0\.36\)", "v²/c² of an exact stipulated speed, dimensionless (KaTeX: no spaces inside TeX)"),
    (r"= 1/0\.8", "exact arithmetic on a dimensionless ratio (KaTeX: no spaces inside TeX)"),
    (r"= 1\.25", "gamma of 0.6c, a pure number per the box note"),
    (r"= 1/√\(0\.96\)$", "exact arithmetic on a dimensionless ratio (KaTeX: no spaces inside TeX, sqrt takes parens)"),
    (r"= 1\.02062", "gamma of 0.2c, a pure number per the Work line"),
    (r"γ=1/√\(1-0\.2", "gamma of an exact stipulated speed, dimensionless (KaTeX: no spaces inside TeX)"),
    (r"H\^\(2\)=\(8πG/3\) × 2ρ", "symbolic Friedmann terms, factor 2 exact (KaTeX: no spaces inside TeX)"),
    (r"= 2 × \(8πG/3\)ρ", "symbolic Friedmann terms, factor 2 exact"),
    (r"= 2H", "symbolic Friedmann doubling, factor 2 exact"),
    (r"Y = 2 × \(1/7\) / \(1 \+ 1/7\)", "neutron/proton count ratio, dimensionless"),
    (r"\(2/7\) / \(8/7\)", "count ratio, dimensionless"),
    (r"T = 6\.16 × 10\^\(-8\) ×", "mass-ratio scaling of the 6.16e-8 K result, per box note"),
    (r"= 6\.16 × 10\^\(-8\) × 1\.99", "mass-ratio scaling of the 6.16e-8 K result, per box note"),
    (r"ΔU=GM\(1/R", "symbolic definition, no numbers computed (KaTeX: no spaces inside TeX)"),
    (r"v=√\(2GM/r\)", "symbolic definition, no numbers computed (KaTeX: no spaces inside TeX)"),
    (r"tidal pull = 2GMd/R\^\(3\)", "symbolic definition, no numbers computed"),
    (r"M=v\^\(2\)r/G", "symbolic definition, no numbers computed (KaTeX: no spaces inside TeX; old soup ² carried no ASCII digit)"),
    (r"\(3\.91 × 10\^\(2\)\)\^\(3\)", "distance-ratio cube of two pure ratios, a pure number per the Work line above"),
    (r"Δp ≥ ℏ/\(2Δx\)", "symbolic definition, no numbers computed"),
    (r"≈ 1\.1 × 10", "rounded restatement of the dimensionless result above"),
    (r"= 2 / 8", "count ratio, dimensionless"),
    (r"= 878 × 0\.1542", "τ = 878 s per Setup times the pure decay factor"),
    (r"P\(50 heads\) = 1\.01", "microstate count ratio, dimensionless"),
    (r"= 0\.0796", "probability, a pure number"),
    (r"P\(all heads\)", "microstate count ratio, dimensionless"),
    (r"= 7\.9 × 10", "probability, a pure number"),
    (r"S = AB - AB′", "pre-set-instruction product, ±1 values"),
    (r"A\(B - B′\)", "pre-set-instruction algebra, ±2 bounds"),
    (r"If B = B′", "case split on ±1 values, pure numbers"),
    (r"If B = -B′", "case split on ±1 values, pure numbers"),
    (r"So \|S\| = 2 for all", "Bell limit over 16 pure ±1 assignments"),
    (r"E\(a,b\) = -cos 45° = -0\.7071", "quantum correlation, pure number"),
    (r"E\(a,b′\) = -cos 135° = \+0\.7071", "quantum correlation, pure number"),
    (r"E\(a′,b\) = -cos 45° = -0\.7071", "quantum correlation, pure number"),
    (r"E\(a′,b′\) = -cos 45° = -0\.7071", "quantum correlation, pure number"),
    (r"S = \(-0\.7071\)", "CHSH sum of pure correlations"),
    (r"= -2\.828", "CHSH value, a pure number"),
    (r"\|S\| = 2\.83$", "CHSH magnitude, a pure number"),
    (r"= 0\.00712", "u/u mass ratio, units cancel per the Work line"),
)]


def deeper_block_htmls(html):
    """The raw HTML of each <div class="deeper"> block, nesting-aware."""
    out = []
    for m in re.finditer(r'<div class="deeper">', html):
        depth, i = 0, m.start()
        for tm in re.finditer(r"</?div\b[^>]*>", html[m.start():]):
            depth += -1 if tm.group(0).startswith("</") else 1
            if depth == 0:
                out.append(html[m.start():m.start() + tm.end()])
                break
    return out


def deeper_blocks(path):
    """Yield the raw HTML of each <div class="deeper"> block, nesting-aware."""
    return deeper_block_htmls(path.read_text(encoding="utf8"))


def rendered_sources(files):
    """{path: source HTML with every TeX block pre-rendered}, one node call.

    The Tier-1/3 lints read the math the reader sees, not the TeX source:
    a converted line's numbers and units must satisfy the same rules as the
    entity soup it replaced."""
    raws = {f: f.read_text(encoding="utf8") for f in files}
    blocks = []
    for html in raws.values():
        blocks.extend(build.collect_katex(html))
    rendered = build.render_katex(blocks)
    return {f: build.substitute_katex(html, rendered) for f, html in raws.items()}


def lint_html(fragment, label):
    """Return error strings for Work lines with numbers but no units."""
    errors = []
    for wm in re.finditer(r'<div class="worked">(.*?)</div>', fragment, re.S):
        for raw in wm.group(1).split("<br>"):
            line = re.sub(r"\s+", " ", plain(raw)).strip()
            if not re.search(r"\d", line):
                continue
            if any(u.search(line) for u in UNIT_RES):
                continue
            if any(a.search(line) for a, _ in ALLOW):
                continue
            errors.append(f"{label}: bare number with no unit: {line[:150]}")
    return errors


def tier1():
    files = sorted((checklib.SRC / "text").glob("*.html"))
    n = 0
    for f, html in rendered_sources(files).items():
        for block in deeper_block_htmls(html):
            for e in lint_html(block, f"{f.name}"):
                R.err(e)
                n += 1
    return n


# ---------------------------------------------------------------- Tier 3
# Canonical unit-words (lowercase). Deliberately no single letters except
# m/s/c and the SI set below: bare t/g/h are somebody's variable.
_T3_KNOWN = {
    # Spelled-out units plus m. Single letters are somebody's variable
    # (t, g, h, c, f, v, k, u, N, S, s): "S = ±2" is Bell's S, not seconds.
    # The seconds-scale conversions this book actually restates (us/ns/min)
    # are tracked under their own names; bare s always rides in with Setup.
    "m", "km", "mm", "cm", "um", "\u00b5m", "nm", "lightsecond", "lightyear",
    "au", "pc", "kpc", "mpc", "arcsecond", "ms", "us", "\u00b5s", "ns",
    "minute", "hour", "day", "year", "yr", "hz", "khz", "mhz", "ghz",
    "j", "kj", "ev", "kev", "mev", "gev", "tev", "kwh", "cal", "kcal",
    "electronvolt", "kg", "gram", "tonne", "mol", "n", "w",
    "a", "j", "percent", "%",
    "farad", "coulomb", "volt", "newton", "ampere", "watt",
}
_T3_ALIAS = {
    "metre": "m", "meter": "m", "metres": "m", "meters": "m",
    "kilometre": "km", "kilometer": "km", "kilometres": "km",
    "kilometers": "km", "second": "s", "seconds": "s",
    "microsecond": "us", "microseconds": "us", "nanosecond": "ns",
    "nanoseconds": "ns", "millisecond": "ms", "milliseconds": "ms",
    "parsec": "pc",
}
_T3_WORD_RE = re.compile(
    r"(?<!\w)(since|because|noting|with|using|where|per|"
    r"divided|times|over|pure number|dimensionless)(?!\w)")
# NOTE: "cancel(s)" is deliberately NOT a marker. Saying units cancel
# explains what vanished, not what a new unit means: "metres cancel"
# does not say why 1/s is called Hz. Name the new unit or show the work.


def _t3_words(line):
    """Canonical unit-words mentioned in a (plain-text) line."""
    s = line.lower()
    for a, b in (("light-seconds", "lightsecond"),
                 ("light-second", "lightsecond"),
                 ("light-years", "lightyear"),
                 ("light-year", "lightyear"),
                 ("per cubic meter", "m3"),
                 ("per cubic metre", "m3")):
        s = s.replace(a, b)
    out = set()
    for m in re.finditer(r"[a-z\u00b5\u03bc%]+", s):
        w = m.group(0)
        if len(w) == 1 and m.start() > 0 and s[m.start() - 1] in "\u0394\u03b4":
            continue  # Δv, Δp: deltas, not units
        c = w
        if c not in _T3_KNOWN and c.endswith("s"):
            c = c[:-1]
        c = _T3_ALIAS.get(c, c)
        if c in _T3_KNOWN:
            out.add(c)
    return out


def _t3_accounted(line, prev):
    """True if the line (or the one before it) shows conversion work."""
    for cand in (line, prev):
        if not cand:
            continue
        if _T3_WORD_RE.search(cand):
            return True
        if re.search(r"\u00d7(?!\s*10\^)", cand):      # × that is not ×10^
            return True
        if re.search(r"(?<=[\d)\]])\s*/\s*(?=[\d(])", cand):  # a / operator
            return True
        if "\u2192" in cand or "->" in cand:
            return True
        if re.search(r"(^|[^\d])1[ /]", cand):          # "1 km", "1/s", "1 eV"
            return True
    return False


_T3_FLIP_RE = re.compile(
    r"(?<!\w)(flip|flips|flipped|flipping|reciprocal)(?!\w)")

_T3_SINCE_RE = re.compile(r"(?<!\w)(since|because)(?!\w)")
_T3_PAIR_OP_RE = re.compile(r"×(?!\s*10\^)|/")


def _t3_computation(line):
    """The line minus a trailing since/because justification.

    A justification restates units to explain; it does not spend them.
    Tier 3 already accepts "since 1 km = 1000 m" as accounting, so this
    gate must not punish the same words by counting them as spends."""
    m = _T3_SINCE_RE.search(line)
    return line[:m.start()] if m else line


def _t3_paired(line):
    """Units the reader can SEE cancel: named on both sides of a written
    division or multiplication ("(m/s)^2 / (m/s)^2", "G(kg^-1) x M(kg)").

    A fully written-out A/B shows the combination the way Tier 3's "/", "x"
    and "1 X" accounting shows the work; only a unit that vanishes with no
    visible counterpart is a silent cancellation."""
    paired = set()
    for m in _T3_PAIR_OP_RE.finditer(line):
        paired |= _t3_words(line[:m.start()]) & _t3_words(line[m.end():])
    return paired


def _t3_divisor_quotients(line):
    """Inner texts of parenthesized divisors of depth-0 divisions.

    Only a "/" at paren-depth 0 that is immediately followed by "(" counts:
    slashes inside groups (m/s), roots (1 / sqrt(...)), or bare symbols
    (t = d/c) are not divisions by a displayed quotient.
    """
    out, n = [], len(line)
    depth, i = 0, 0
    while i < n:
        c = line[i]
        if c == "(":
            depth += 1
        elif c == ")":
            depth = max(0, depth - 1)
        elif c == "/" and depth == 0:
            j = i + 1
            while j < n and line[j] == " ":
                j += 1
            if j < n and line[j] == "(":
                d, k = 0, j
                while k < n:
                    if line[k] == "(":
                        d += 1
                    elif line[k] == ")":
                        d -= 1
                        if d == 0:
                            break
                    k += 1
                out.append(line[j + 1:k])
                i = k
        i += 1
    return out


def _t3_top_level(text, chars):
    """True if any char in chars occurs at paren-depth 0 of text."""
    depth = 0
    for c in text:
        if c == "(":
            depth += 1
        elif c == ")":
            depth = max(0, depth - 1)
        elif depth == 0 and c in chars:
            return True
    return False


def tier3b_block(html, label):
    """Flag divide-by-a-quotient steps with no flip shown.

    Dividing by (Y/Z) must SHOW the flip: either say flip/reciprocal, or
    put the flipped multiplication on its own following step
    ("= (m/s)/(1/s)" then "= (m/s) x (s/1)"). The shown step is preferred;
    words alone are grandfathered, not the convention. Sums and
    differences in the divisor evaluate first, so a top-level + or - in
    the divisor exempts the line; so does a real multiplication (x
    outside scientific notation), which makes the divisor a compound,
    not a quotient.
    """
    errors = []
    for wm in re.finditer(r'<div class="worked">(.*?)</div>', html, re.S):
        raws = wm.group(1).split("<br>")
        lines = [re.sub(r"\s+", " ", plain(raw)).strip() for raw in raws]
        for idx, line in enumerate(lines):
            if re.search(r"\d", line):
                for inner in _t3_divisor_quotients(line):
                    bare = re.sub(r"×\s*10\^\(-?\d+\)", "", inner)
                    if (_t3_top_level(bare, "/")
                            and not _t3_top_level(bare, "+-\u2212")
                            and "×" not in bare
                            and not _t3_accounted_flip(line, lines[idx - 1] if idx else "", lines[idx + 1:idx + 3])):
                        errors.append(
                            f"{label}: worked line divides by a quotient "
                            f"({inner[:60]}...) with no flip shown (show the x-reciprocal step): "
                            f"{line[:150]}")
    return errors


def _t3_accounted_flip(line, prev, following=()):
    """True if the flip is shown: flip/reciprocal said on the line or the
    one before it, or a flipped-multiplication step (x that is not x10^,
    against a fraction) on one of the next two lines."""
    for cand in (line, prev):
        if cand and _T3_FLIP_RE.search(cand):
            return True
    for cand in following:
        if cand and re.search(r"×(?!\s*10\^)", cand) and "/" in cand:
            return True
    return False


_T3_NAMED_RE = re.compile(
    r"(?<!\w)(cancel|cancels|cancelled|cancelling|flip|flips|flipped|"
    r"flipping|reciprocal|struck|strikes|striking|strike|pure number|"
    r"dimensionless|cross out|crosses out|crossed out)(?!\w)")

_SUP = str.maketrans("²³⁴⁵⁶⁷⁸⁹⁰", "234567890")


def _t3_read_exp(s, i):
    """Read an exponent at index i; return (value, end_index)."""
    n = len(s)
    while i < n and s[i] == " ":
        i += 1
    if i < n and s[i] == "^":
        i += 1
        while i < n and s[i] == " ":
            i += 1
        if i < n and s[i] == "(":
            d, j = 0, i
            while j < n:
                if s[j] == "(":
                    d += 1
                elif s[j] == ")":
                    d -= 1
                    if d == 0:
                        break
                j += 1
            try:
                return int(s[i + 1:j].translate(_SUP)), j + 1
            except ValueError:
                return 1, j + 1
        if i < n and (s[i].isdigit() or s[i] in "²³⁴⁵⁶⁷⁸⁹⁰"):
            return int(s[i].translate(_SUP)), i + 1
        return 1, i
    if i < n and s[i] in "²³⁴⁵⁶⁷⁸⁹⁰":
        return int(s[i].translate(_SUP)), i + 1
    return 1, i


def _t3_net(line):
    """Map unit to signed net exponent for one worked line.

    Multiplication (juxtaposition or ×) keeps the sign; "/" negates
    until the next ×; "+", "-", "=", ",", ";", ":" start a fresh
    positive term; parens are transparent but their contents keep the
    sign they inherit, and a ^N after a group scales the whole group.
    Only _T3_KNOWN words count (bare "a" excluded: English article).
    """
    s = line.lower()
    for a, b in (("light-seconds", "lightsecond"),
                 ("light-second", "lightsecond"),
                 ("light-years", "lightyear"),
                 ("light-year", "lightyear"),
                 ("cubic metres", "m^3"), ("cubic meters", "m^3"),
                 ("cubic metre", "m^3"), ("cubic meter", "m^3")):
        s = s.replace(a, b)
    s = re.sub(r"\bper\b", "/", s)

    def words(text, i, base):
        t = {}
        pending = +1
        n = len(text)
        while i < n:
            c = text[i]
            if c == "(":
                sub, i = words(text, i + 1, base * pending)
                exp, i = _t3_read_exp(text, i)
                for k, v in sub.items():
                    if v:
                        t[k] = t.get(k, 0) + v * exp
                pending = +1
                continue
            if c == ")":
                return t, i + 1
            if c == "/":
                pending = -1
                i += 1
                continue
            if c in "×*":
                pending = +1
                i += 1
                continue
            if c in "+−-=,;:":
                pending = +1
                i += 1
                continue
            m = re.match(r"[a-zµμ%]+", text[i:])
            if m:
                w = m.group(0)
                i += len(w)
                cu = w
                if cu not in _T3_KNOWN and cu.endswith("s"):
                    cu = cu[:-1]
                cu = _T3_ALIAS.get(cu, cu)
                if cu in _T3_KNOWN and cu != "a":
                    exp, i = _t3_read_exp(text, i)
                    t[cu] = t.get(cu, 0) + base * pending * exp
                continue
            if c.isdigit() or c in ".,":
                while i < n and (text[i].isdigit() or text[i] in ".,"):
                    i += 1
                if i < n and text[i] == "^":
                    _, i = _t3_read_exp(text, i)
                continue
            i += 1
        return t, i

    out, _ = words(s, 0, +1)
    return out


def _t3_read_exp(s, i):
    """Read an exponent at index i; return (value, end_index)."""
    n = len(s)
    while i < n and s[i] == " ":
        i += 1
    if i < n and s[i] == "^":
        i += 1
        while i < n and s[i] == " ":
            i += 1
        if i < n and s[i] == "(":
            d, j = 0, i
            while j < n:
                if s[j] == "(":
                    d += 1
                elif s[j] == ")":
                    d -= 1
                    if d == 0:
                        break
                j += 1
            try:
                return int(s[i + 1:j].translate(str.maketrans("²³⁴⁵⁶⁷⁸⁹⁰", "234567890"))), j + 1
            except ValueError:
                return 1, j + 1
        if i < n and (s[i].isdigit() or s[i] in "²³⁴⁵⁶⁷⁸⁹⁰"):
            return int(s[i].translate(str.maketrans("²³⁴⁵⁶⁷⁸⁹⁰", "234567890"))), i + 1
        return 1, i
    if i < n and s[i] in "²³⁴⁵⁶⁷⁸⁹⁰":
        return int(s[i].translate(str.maketrans("²³⁴⁵⁶⁷⁸⁹⁰", "234567890"))), i + 1
    return 1, i




def tier3c_block(html, label):
    """Flag net-zero units with no shown cancellation in a worked line.

    A unit whose signed exponents sum to zero within one worked line
    was cancelled on that line (multiplied and divided): the line must
    say so (cancel/flip/strike wording, "pure number"/"dimensionless").
    A unit that merely passes through (nonzero net) needs nothing.
    Two things are not cancellations: units restated in a since/because
    justification (they explain, they do not spend), and units visibly
    paired across a written division or multiplication (the reader can see
    kg over kg; only a vanishing with no visible counterpart is silent).
    """
    errors = []
    for wm in re.finditer(r'<div class="worked">(.*?)</div>', html, re.S):
        for raw in wm.group(1).split("<br>"):
            line = re.sub(r"\s+", " ", plain(raw)).strip()
            if not re.search(r"\d", line):
                continue
            net = _t3_net(_t3_computation(line))
            cancelled = sorted(u for u, v in net.items() if v == 0)
            cancelled = [u for u in cancelled if u not in _t3_paired(line)]
            if cancelled and not _T3_NAMED_RE.search(line):
                errors.append(
                    f"{label}: cancelled unit(s) {cancelled} with no "
                    f"shown cancellation (say cancels/flips/strikes): {line[:150]}")
    return errors


def tier3_block(html, label):
    """Flag worked lines that spend new units with no accounting.

    The seen-set is unit-words from the box's Setup segments plus earlier
    worked lines. Prose mentions do not count: name-dropping "hertz" in
    the story is not showing the 1/s = Hz step.
    """
    errors = []
    declared = set()
    for sm in re.finditer(r"<b[^>]*>Setup:</b>(.*?)<b[^>]*>Work:</b>", html, re.S):
        declared |= _t3_words(plain(sm.group(1)))
    for wm in re.finditer(r'<div class="worked">(.*?)</div>', html, re.S):
        prev = ""
        for raw in wm.group(1).split("<br>"):
            line = re.sub(r"\s+", " ", plain(raw)).strip()
            if not re.search(r"\d", line):
                prev = line
                continue  # symbolic definition lines convert nothing
            novel = _t3_words(line) - declared
            if novel and not _t3_accounted(line, prev):
                errors.append(
                    f"{label}: worked line spends new unit(s) "
                    f"{sorted(novel)} with no accounting: {line[:150]}")
            prev = line
            declared |= _t3_words(line)
    return errors
    return errors


def tier3():
    n = 0
    for f, html in rendered_sources(sorted((checklib.SRC / "text").glob("*.html"))).items():
        for block in deeper_block_htmls(html):
            for e in tier3_block(block, f"{f.name}"):
                R.err(e)
                n += 1
            for e in tier3b_block(block, f"{f.name}"):
                R.err(e)
                n += 1
            for e in tier3c_block(block, f"{f.name}"):
                R.err(e)
                n += 1
    # Strike-through completeness (check_strikes.py) rides the same
    # fail-the-build path: the TeX in each Work source line must strike
    # every shared unit on both sides of its fractions. It lives here,
    # with the other conversion-accounting gates, because a cancelled unit
    # with no shown strike is Tier 3's blind spot: the words ("cancels")
    # say something vanished, but only the strikes show what went where.
    import check_strikes
    return n + check_strikes.tier_strikes(R)


# ---------------------------------------------------------------- Tier 2
def check_unit(label, qty, unit, pattern, any_match=False):
    found = re.findall(pattern, text)
    if not found:
        R.err(f"{label}: printed result not found (pattern {pattern!r})")
        return
    # Patterns capture the mantissa; the power of ten rides in the pattern.
    m_exp = re.search(r"10\\\^\\\((-?\d+)\\\)", pattern)
    exp10 = int(m_exp.group(1)) if m_exp else 0
    raws = found if any_match else [found[0]]
    oks, details = [], []
    for raw in raws:
        if not isinstance(raw, str):
            raw = next((x for x in raw if x), "")
        try:
            printed, last = parse(raw)
        except AttributeError:
            R.err(f"{label}: could not read the printed number {raw!r}")
            return
        if "×" not in raw:
            printed, last = printed * 10 ** exp10, last * 10 ** exp10
        if unit is None:
            ok = bool(qty.dimensionless)
            details.append((ok, printed))
        else:
            try:
                q = qty.to(unit)
            except DimensionalityError:
                R.err(f"{label}: quantity is {qty.units}, expected {unit}")
                return
            ok = abs(q.magnitude - printed) <= 0.5 * last + 1e-12 * abs(q.magnitude)
            details.append((ok, printed))
    oks = [ok for ok, _ in details]
    if not any(oks):
        R.err(f"{label}: unit/dimension mismatch (printed {[p for _, p in details][:3]})")


def main():
    global text
    tier1()
    tier3()
    text = plain(checklib.body_of(build.assemble()))
    text = re.sub(r"[ \t]+", " ", text)

    Q_ = ureg.Quantity
    c = 3.00e8 * ureg.meter / ureg.second
    G = 6.67e-11 * ureg.meter ** 3 / (ureg.kilogram * ureg.second ** 2)
    hbar = 1.05e-34 * ureg.joule * ureg.second
    h = 6.63e-34 * ureg.joule * ureg.second
    kB = 1.38e-23 * ureg.joule / ureg.kelvin
    eV = ureg.electron_volt

    # 100-puzzle-of-light
    eps0 = 8.8542e-12 * ureg.farad / ureg.meter
    mu0 = 4 * pi * 1e-7 * ureg.newton / ureg.ampere ** 2
    check_unit("eps0*mu0", eps0 * mu0, "second**2/meter**2",
               r"= 1 / √\((1\.1127) × 10\^\(-17\) s\^\(2\)/m\^\(2\)\)")
    check_unit("c from eps0,mu0", 1 / (eps0 * mu0) ** 0.5, "meter/second",
               r"= (2\.9979 × 10\^\(8\)) m/s")

    # 110-light
    check_unit("green light f", c * 1 / (5.00e-7 * ureg.meter), "hertz",
               r"= (6\.00 × 10\^\(14\)) Hz")
    check_unit("FM wavelength", c / (1.00e8 * ureg.hertz), "meter", r"= (3\.0) m")

    # 120-frames velocity addition (fractions of c, dimensionless)
    check_unit("u' 0.9c+0.9c", Q_(1.8 / 1.81, "dimensionless"), None, r"= (0\.9945)c")
    check_unit("u' 0.6c+0.6c", Q_(1.2 / 1.36, "dimensionless"), None, r"= (0\.882)c")

    # 120-frames Lorentz, c = 1 convention
    v1, x1 = 0.6 * c_light, 1 * ls
    check_unit("gamma 0.6c", Q_(1 / sqrt(1 - 0.36), "dimensionless"), None,
               r"= (1\.25)\s", any_match=True)
    check_unit("t' x=1", 1.25 * (0 * ureg.second - v1 * x1 / c_light ** 2), "second",
               r"= (-0\.75) s")
    v2, x2 = 0.6 * c_light, 2 * ls
    check_unit("t' x=2", 1.25 * (0 * ureg.second - v2 * x2 / c_light ** 2), "second",
               r"= (-1\.5) s")

    # 130-moving-clocks interval
    check_unit("(c dt)^2 ex1", (5 * ls) ** 2, "light_second**2",
               r"(25) light-seconds\^\(2\)")
    check_unit("ds ex1", 4 * ls, "light_second", r"Δs = (4) light-seconds")
    check_unit("(c dt)^2 ex2", (4 * ls) ** 2, "light_second**2",
               r"(16) light-seconds\^\(2\)", any_match=True)
    check_unit("ds ex2", 0 * ls, "light_second", r"Δs = (0) light-seconds")

    # 140-spacetime, c = 1 convention
    check_unit("now-line crossing", 2.0 * ureg.second - 0.72 * ureg.second, "second",
               r"= (1\.28) s")
    check_unit("dt' B-A", 1.25 * 0.6 * 1.2 * ls / c_light, "second", r"= (0\.90) s")

    # 150-general-relativity Einstein equation
    check_unit("8piG/c^4", 8 * pi * G / c ** 4, "meter/joule",
               r"= (2\.07 × 10\^\(-43\)) m/J")
    ex2 = G * 5.97e24 * ureg.kilogram / (6.37e6 * ureg.meter * c ** 2)
    check_unit("GM/Rc^2", ex2, None, r"= (6\.95 × 10\^\(-10\)), a pure number")

    # 150 Pound-Rebka
    check_unit("df/f 22.5m", (9.81 * ureg.meter / ureg.second ** 2 * 22.5 * ureg.meter) / c ** 2,
               None, r"= (2\.45 × 10\^\(-15\)), a pure number")
    check_unit("df/f 100m", (9.81 * ureg.meter / ureg.second ** 2 * 100 * ureg.meter) / c ** 2,
               None, r"= (1\.09 × 10\^\(-14\)), a pure number")

    # 160-black-holes Hawking
    Msun = 1.99e30 * ureg.kilogram
    num = hbar * (3.00e8 * ureg.meter / ureg.second) ** 3
    den = 8 * pi * G * Msun * kB
    check_unit("Hawking numerator", num, "joule*meter**3/second**2",
               r"\((2\.84) × 10\^\(-9\) J m\^\(3\)/s\^\(2\)\)")
    check_unit("Hawking denominator", den, "meter**3*joule/(second**2*kelvin)",
               r"\((4\.60) × 10\^\(-2\) m\^\(3\) J/\(s\^\(2\) K\)\)")
    check_unit("Hawking T", num / den, "kelvin", r"= (6\.16 × 10\^\(-8\)) K")

    # 170-orbit-tug-of-war GPS
    v = 3870 * ureg.meter / ureg.second
    check_unit("v^2/2c^2", v ** 2 / (2 * c ** 2), None,
               r"= (8\.3 × 10\^\(-11\)), a pure number")
    dU = 3.99e14 * ureg.meter ** 3 / ureg.second ** 2 * (
        1 / (6.37e6 * ureg.meter) - 1 / (2.66e7 * ureg.meter))
    check_unit("dU", dU, "joule/kilogram", r"= (4\.76 × 10\^\(7\)) J/kg")
    check_unit("dU/c^2", dU / c ** 2, None, r"= (5\.3 × 10\^\(-10\)), a pure number")
    check_unit("SR per day", (v ** 2 / (2 * c ** 2) * 86400 * ureg.second), "second",
               r"= (7\.2 × 10\^\(-6\)) s")
    # The book chains from the printed (rounded) fraction 5.3e-10, giving 4.58e-5 s.
    check_unit("GR per day", (Q_(5.3e-10) * 86400 * ureg.second), "second",
               r"= (4\.58 × 10\^\(-5\)) s")

    # 175-keeping-time
    g = 9.81 * ureg.meter / ureg.second ** 2
    check_unit("gh/c^2 1km", (g * 1000 * ureg.meter) / c ** 2, None,
               r"= (1\.09 × 10\^\(-13\)), a pure number")
    check_unit("1km per day", ((g * 1000 * ureg.meter) / c ** 2 * 86400 * ureg.second),
               "second", r"= (9\.4 × 10\^\(-9\)) s")
    check_unit("gh/c^2 1650m", (g * 1650 * ureg.meter) / c ** 2, None,
               r"= (1\.80 × 10\^\(-13\)), a pure number")
    check_unit("1650m per day", ((g * 1650 * ureg.meter) / c ** 2 * 86400 * ureg.second),
               "second", r"= (1\.55 × 10\^\(-8\)) s")

    # 180-escape
    e1 = 2 * G * 5.97e24 * ureg.kilogram / (6.37e6 * ureg.meter)
    check_unit("2GM/r Earth", e1, "meter**2/second**2", r"√\((1\.25) × 10\^\(8\) m\^\(2\)/s\^\(2\)\)")  # KaTeX uniform ^() surface (same digits, same quantity)
    check_unit("v Earth", e1 ** 0.5, "meter/second", r"= (1\.12 × 10\^\(4\)) m/s")
    e2 = 2 * G * 7.34e22 * ureg.kilogram / (1.74e6 * ureg.meter)
    check_unit("2GM/r Moon", e2, "meter**2/second**2", r"√\((5\.63) × 10\^\(6\) m\^\(2\)/s\^\(2\)\)")  # KaTeX uniform ^() surface (same digits, same quantity)
    check_unit("v Moon", e2 ** 0.5, "meter/second", r"= (2\.37 × 10\^\(3\)) m/s")

    # 185-journey
    ke = 0.02062 * 0.001 * ureg.kilogram * c ** 2
    check_unit("KE 0.2c probe", ke, "joule", r"= (1\.86 × 10\^\(12\)) J")
    check_unit("trip Earth clock", (4.24 * ly) / (0.2 * ly / yr), "book_year",
               r"= (21\.2) years")
    check_unit("trip probe clock", (4.24 * ly) / (0.2 * ly / yr) / 1.02062, "book_year",
               r"= (20\.8) years")

    # 190-talking-across-space
    check_unit("Mars t", (4.0e11 * ureg.meter) / c, "second", r"= (1\.3 × 10\^\(3\)) s")
    check_unit("Voyager t", (2.6e13 * ureg.meter) / c, "second", r"= (8\.7 × 10\^\(4\)) s")

    # 200-expanding-universe critical density
    H0 = 70000 * ureg.meter / ureg.second / (3.09e22 * ureg.meter)
    check_unit("H0", H0, "1/second", r"= (2\.27 × 10\^\(-18\))/s")  # KaTeX: no space before /s inside TeX (same digits, same value)
    rho = 3 * (2.27e-18 / ureg.second) ** 2 / (8 * pi * G)
    check_unit("rho_c", rho, "kilogram/meter**3", r"= (9\.2 × 10\^\(-27\)) kg/m\^\(3\)")  # KaTeX: msup always reads ^(3) (same digits, same value)
    check_unit("atoms/m^3", rho / (1.67e-27 * ureg.kilogram), "1/meter**3",
               r"= (5\.5) per cubic meter")

    # 200-expanding-universe Planck
    lp2 = hbar * G / c ** 3
    check_unit("Planck length", lp2 ** 0.5, "meter", r"= (1\.61 × 10\^\(-35\)) m")
    check_unit("Planck energy", (hbar * c ** 5 / G) ** 0.5, "joule",
               r"= (1\.96 × 10\^\(9\)) J")

    # 210-quantum-revolution Compton
    E1 = 9.11e-31 * ureg.kilogram * c ** 2
    check_unit("electron E", E1, "joule", r"= (8\.20 × 10\^\(-14\)) J")
    check_unit("electron f", E1 / h, "hertz", r"= (1\.24 × 10\^\(20\)) Hz")
    E2 = 1.67e-27 * ureg.kilogram * c ** 2
    check_unit("proton E", E2, "joule", r"= (1\.50 × 10\^\(-10\)) J")
    check_unit("proton f", E2 / h, "hertz", r"= (2\.27 × 10\^\(23\)) Hz")

    # 210-quantum-revolution uncertainty
    dp1 = hbar / (2 * 1e-10 * ureg.meter)
    check_unit("dp electron", dp1, "kilogram*meter/second",
               r"= (5\.25 × 10\^\(-25\)) kg·m/s")
    check_unit("dv electron", dp1 / (9.11e-31 * ureg.kilogram), "meter/second",
               r"= (5\.76 × 10\^\(5\)) m/s")
    dp2 = hbar / (2 * 1e-14 * ureg.meter)
    check_unit("dp proton", dp2, "kilogram*meter/second",
               r"= (5\.25 × 10\^\(-21\)) kg·m/s")
    check_unit("dv proton", dp2 / (1.67e-27 * ureg.kilogram), "meter/second",
               r"= (3\.14 × 10\^\(6\)) m/s")

    # 220-entanglement Bell (pure numbers throughout)
    check_unit("Bell limit", Q_(2, "dimensionless"), None, r"\|S\| = (2) for all")
    check_unit("E(a,b)", Q_(-0.7071, "dimensionless"), None,
               r"E\(a,b\) = -cos 45° = (-0\.7071)")
    check_unit("CHSH entangled", Q_(-2.828, "dimensionless"), None, r"= (-2\.828)")
    check_unit("|S| entangled", Q_(abs(-2.828), "dimensionless"), None, r"\|S\| = (2\.83)")

    # 225-quantum-tech photon
    E650 = h * c / (6.50e-7 * ureg.meter)
    check_unit("650nm E", E650, "joule", r"= (3\.06 × 10\^\(-19\)) J")
    check_unit("Si cutoff", h * c / (1.79e-19 * ureg.joule), "meter",
               r"= (1\.11 × 10\^\(-6\)) m")

    # 230-quantum-fields LHC
    check_unit("c-v proton", c * 9.5e-9, "meter/second", r"= (2\.85) m/s")
    check_unit("LHC E", 6.8e12 * eV, "joule", r"= (1\.1 × 10\^\(-6\)) J")
    check_unit("mosquito KE", 0.5 * 2e-6 * ureg.kilogram * (1 * ureg.meter / ureg.second) ** 2,
               "joule", r"= (1 × 10\^\(-6\)) J")

    # 235-stars fusion
    check_unit("mass defect", Q_(0.028697, "amu"), "amu", r"= (0\.028697) u")
    check_unit("helium E", Q_(0.028697 * 931.5, "megaelectron_volt"), "megaelectron_volt",
               r"= (26\.7) MeV")
    Es = 0.10 * 1.99e30 * ureg.kilogram * 0.007 * c ** 2
    check_unit("Sun core E", Es, "joule", r"= (1\.25 × 10\^\(44\)) J")
    check_unit("Sun lifetime", Es / (3.83e26 * ureg.watt), "second",
               r"= (3\.27 × 10\^\(17\)) s")

    # 240-antimatter PET
    c2 = 2.998e8 * ureg.meter / ureg.second
    Ee = 9.11e-31 * ureg.kilogram * c2 ** 2
    check_unit("electron rest E", Ee, "joule", r"= (8\.19 × 10\^\(-14\)) J")
    check_unit("electron 511keV", Ee, "kiloelectron_volt", r"= (511) keV")
    Em = 1.8835e-28 * ureg.kilogram * c2 ** 2
    check_unit("muon rest E", Em, "joule", r"= (1\.69 × 10\^\(-11\)) J")
    check_unit("muon MeV", Em, "megaelectron_volt", r"= (106) MeV")

    # 243-first-minutes helium (ratios dimensionless)
    check_unit("helium fraction", Q_(2 * (1 / 7) / (1 + 1 / 7), "dimensionless"), None,
               r"= (0\.25), a pure number")
    check_unit("decay time", 135 * ureg.second, "second", r"= (135) s")

    # 246-arrow-of-time entropy
    from math import comb, log as mlog
    check_unit("coin entropy", 1.38e-23 * ureg.joule / ureg.kelvin * mlog(comb(100, 50)),
               "joule/kelvin", r"= (9\.2 × 10\^\(-22\)) J/K")

    # 250-edge-of-reality QED (1e-12 of a distance is the same length unit)
    check_unit("Earth-Moon 1e-12", 1e-12 * 384400e3 * ureg.meter, "kilometer",
               r"= (3\.844 × 10\^\(-7\)) km")
    check_unit("Earth-Moon 1e-12 m", 1e-12 * 384400e3 * ureg.meter, "meter",
               r"= (3\.844 × 10\^\(-4\)) m")
    check_unit("Earth-Moon 1e-12 mm", 1e-12 * 384400e3 * ureg.meter, "millimeter",
               r"= (0\.38) mm")
    check_unit("Earth diameter 1e-12", 1e-12 * 12742e3 * ureg.meter, "kilometer",
               r"= (1\.2742 × 10\^\(-8\)) km")
    check_unit("Earth diameter 1e-12 m", 1e-12 * 12742e3 * ureg.meter, "meter",
               r"= (1\.2742 × 10\^\(-5\)) m")
    check_unit("Earth diameter 1e-12 um", 1e-12 * 12742e3 * ureg.meter, "micrometer",
               r"= (12\.7) μm")  # μ is U+03BC: KaTeX \mu (U+00B5 has no KaTeX metrics, fell back to a system font)

    R.finish("every Work line carries units and every unit checks dimensionally")


if __name__ == "__main__":
    main()
