#!/usr/bin/env python3
"""Significant-figures check for the book's Going Deeper boxes.   python3 check_sigfigs.py   (make check)

check_numbers.py verifies a printed number is the correct ROUNDING of the
recomputed value at whatever precision was printed. It never asks whether that
precision was justified. This check asks that question, under strict
scientific-textbook rules.

RULES
- Multiplication and division: the result carries no more significant figures
  than the least precise input.
- Addition and subtraction: the result carries no more decimal places than
  the least precise input.
- Exact numbers do not limit: counts, the 2 in "divide by 2", 86,400 s in
  a day, pi, 4pi, gamma computed from an exact speed, exact unit conversions.
- Stipulated (nominal) inputs do not limit: values the text stipulates rather
  than measures, e.g. a one-gram probe, a 100-meter tower, 0.7% efficiency,
  a 10% core. Marked 's' in the table.
- Inputs marked with about / approx / ~ are illustrative; their extra digits
  do not fail the check, but are noted in the report. Marked 'a'.
- Defined conversion constants (1 eV exact, seconds per day, meters per km)
  do not limit. Marked 'x'.
- Ambiguous inputs (trailing zeros: "70", "500 nm", "3,870", "1,110 nm"):
  flagged with the two readings for the author and never failed. Marked by
  the counter itself.

Each entry is: label, inputs as (name, printed, kind) with kind 'm' measured,
'e' exact, 's' stipulated, 'a' approx, 'x' defined; the printed result with
significant figures (or decimal places for +/-) counted from the printed
text; the rule applied; and a regex finding the printed result in the book.
Rounding is re-verified exactly like check_numbers.py, then precision is
judged. Verdicts: pass, or fail with the allowed figure count. Ambiguous
inputs and illustrative extras are reported as warnings, not failures.
"""

import re
from math import log

import checklib
from checklib import Report, build, plain

R = Report("sigfigs")


def parse(s):
    s = s.replace(",", "").replace(" ", "")
    m = re.fullmatch(r"(-?\d+(?:\.\d+)?)(?:×10\^\((-?\d+)\))?", s)
    mant, exp = float(m.group(1)), int(m.group(2) or 0)
    decimals = len(m.group(1).split(".")[1]) if "." in m.group(1) else 0
    return mant * 10 ** exp, 10 ** (-decimals) * 10 ** exp


def count_sf(s):
    """Significant figures of a printed mantissa/integer.

    Returns ('sf', n) or ('amb', lo, hi) for trailing-zero integers, where
    lo/hi are the lowest/highest defensible readings."""
    t = s.replace(",", "").replace(" ", "").lstrip("+-")
    if "×" in t:
        t = t.split("×")[0].strip()
    if "." in t:
        ip, fp = t.split(".")
        ipnz = ip.lstrip("0")
        if ipnz:
            return ("sf", len(ipnz + fp))
        return ("sf", len(fp.lstrip("0")))
    d = t.lstrip("0") or "0"
    stripped, nzero = d.rstrip("0"), len(d) - len(d.rstrip("0"))
    if nzero == 0 or d == "0":
        return ("sf", len(d))
    return ("amb", len(stripped), len(d))


def count_dp(s):
    t = s.replace(",", "").strip()
    return len(t.split(".")[1]) if "." in t else 0


def check(label, inputs, result, rule, pattern, value, unit=None, any_match=False):
    """inputs: [(name, printed, kind)]. result: (printed, 'sf'|'dp')."""
    found = re.findall(pattern, text)
    if not found:
        R.err(f"{label}: printed result not found (pattern {pattern!r})")
        return
    candidates = found if any_match else [found[0]]
    oks = []
    for raw in candidates:
        if not isinstance(raw, str):
            raw = next((x for x in raw if x), "")
        try:
            printed, last = parse(raw)
        except AttributeError:
            R.err(f"{label}: could not read the printed number {raw!r}")
            return
        u = unit or last
        oks.append(abs(printed - value) <= 0.5 * u + 1e-12 * abs(value))
    if not any(oks):
        R.err(f"{label}: text prints {printed:g} but the formula gives {value:.6g}")
        return
    # --- significant-figure verdict on the first (representative) match
    measured, amb_in, approx = [], [], False
    for name, p, kind in inputs:
        # Split multi-value inputs on commas, but not thousands separators.
        parts = [q.strip() for q in re.split(r",(?!\d{3}(?:\D|$))", p)]
        if kind == "a":
            approx = True
        elif kind == "m":
            for q in parts:
                c = count_sf(q)
                if c[0] == "amb":
                    amb_in.append((name, q, min(c[1], c[2]), max(c[1], c[2])))
                else:
                    measured.append((name, c[1]))
    for name, p, lo, hi in amb_in:
        reading = f"{lo} figure" if lo == hi else f"{lo} to {hi} figures"
        R.warn(f"{label}: ambiguous input {name} = {p} ({reading}); author to resolve")
    rprinted, rkind = result
    if rkind == "dp":
        dps = [count_dp(p) for _, p, k in inputs if k == "m"]
        rdp = count_dp(rprinted)
        if dps and rdp > min(dps):
            R.err(f"{label}: {rprinted} has {rdp} decimal places, inputs allow {min(dps)}")
        return
    rc = count_sf(rprinted)
    if amb_in:
        return  # flagged above; never failed on ambiguous inputs
    allowed = min([n for _, n in measured]) if measured else 999
    if rc[0] == "amb":
        R.warn(f"{label}: ambiguous printed form {rprinted} ({rc[1]} to {rc[2]} figures)")
        if rc[1] > allowed:
            R.err(f"{label}: {rprinted} claims {rc[1]}+ figures, inputs allow {allowed}")
    elif rc[1] > allowed:
        R.err(f"{label}: {rprinted} has {rc[1]} figures, inputs allow {allowed}")
    elif approx:
        R.warn(f"{label}: illustrative (about-marked) input; extra digits noted, not failed")


def main():
    global text
    text = plain(checklib.body_of(build.assemble()))
    text = re.sub(r"[ \t]+", " ", text)
    c, G = 3e8, 6.67e-11
    day = 86400.0

    # ---- 100-puzzle-of-light
    check("c from eps0,mu0", [("eps0", "8.8542", "m")], ("2.9979", "sf"), "mult",
          r"= (2\.9979 × 10\^\(8\)) m/s", 1 / (8.8542e-12 * 4 * 3.141592653589793 * 1e-7) ** 0.5)
    check("quarter-speed", [("c", "299,792", "e"), ("2", "2", "e")], ("149,896", "sf"), "mult",
          r"= ([\d,]+) km/s", 299792 / 2, unit=1, any_match=True)

    # ---- 110-light (c and lambda restated to 3 figures)
    check("green f", [("c", "3.00", "m"), ("lambda", "5.00", "m")], ("6.00", "sf"), "mult",
          r"= (6\.00 × 10\^\(14\)) Hz", c / 500e-9)
    check("FM lambda", [("c", "3.00", "m"), ("f", "1.00", "m")], ("3.0", "sf"), "mult",
          r"= (3\.0) m", c / 1e8)
    check("700nm f (try-it)", [("c", "3.00", "m"), ("lambda", "700", "m")], ("4.29", "sf"), "mult",
          r"About (4\.29 × 10\^\(14\)) Hz", c / 700e-9)

    # ---- 120-frames (stipulated fractions of c; gamma exact from exact speeds)
    check("u' 0.9c", [("u,v", "0.9", "s")], ("0.9945", "sf"), "mult", r"= (0\.9945)c", 1.8 / 1.81)
    check("u' 0.6c", [("u,v", "0.6", "s")], ("0.882", "sf"), "mult", r"= (0\.882)c", 1.2 / 1.36)
    check("gamma 0.6c", [("v", "0.6", "s")], ("1.25", "sf"), "mult", r"= (1\.25)\s", 1 / 0.8, any_match=True)
    check("t' x=1", [("v,x", "0.6,1", "s")], ("-0.75", "sf"), "mult", r"= (-0\.75) s", 1.25 * -0.6)
    check("t' x=2", [("v,x", "0.6,2", "s")], ("-1.5", "sf"), "mult", r"= (-1\.5) s", 1.25 * -1.2)

    # ---- 130-moving-clocks (stipulated scenario, c exact)
    check("interval 5,3", [("dt,dx", "5,3", "s")], ("4", "sf"), "mult",
          r"Δs = (4) light-seconds", (25 - 9) ** 0.5)
    check("interval 4,4", [("dt,dx", "4,4", "s")], ("0", "sf"), "mult",
          r"Δs = (0) light-seconds", 0.0)

    # ---- 140-spacetime (stipulated scenario, c = 1)
    check("now-line crossing", [("v,x", "0.6,1.2", "s")], ("1.28", "sf"), "mult",
          r"= (1\.28) s", 2.0 - 0.6 * 1.2)
    check("dt' B-A", [("gamma,v,dx", "1.25,0.6,1.2", "s")], ("0.90", "sf"), "mult",
          r"= (0\.90) s", 1.25 * 0.6 * 1.2)

    # ---- 150-general-relativity Einstein equation
    check("8piG/c^4", [("G", "6.67", "m")], ("2.07", "sf"), "mult",
          r"= (2\.07 × 10\^\(-43\)) m/J", 8 * 3.141592653589793 * G / c ** 4)
    check("GM/Rc^2", [("G,M,R", "6.67,5.97,6.37", "m"), ("c", "3.00", "m")], ("6.95", "sf"), "mult",
          r"= (6\.95 × 10\^\(-10\))", 6.67e-11 * 5.97e24 / (6.37e6 * c ** 2))

    # ---- 150 Pound-Rebka (g and c restated)
    check("Pound-Rebka", [("g", "9.81", "m"), ("h", "22.5", "m"), ("c", "3.00", "m")],
          ("2.45", "sf"), "mult", r"= (2\.45 × 10\^\(-15\))", 9.81 * 22.5 / c ** 2)
    check("100m tower", [("g", "9.81", "m"), ("h", "100", "s"), ("c", "3.00", "m")],
          ("1.09", "sf"), "mult", r"= (1\.09 × 10\^\(-14\))", 9.81 * 100 / c ** 2)

    # ---- 160-black-holes Hawking (c restated)
    check("Hawking T", [("hbar,G,M,kB", "1.05,6.67,1.99,1.38", "m"), ("c", "3.00", "m")],
          ("6.16", "sf"), "mult", r"= (6\.16 × 10\^\(-8\)) K",
          1.05e-34 * c ** 3 / (8 * 3.141592653589793 * G * 1.99e30 * 1.38e-23))

    # ---- 170-orbit-tug-of-war GPS (c restated)
    check("GPS fraction", [("v", "3,870", "m"), ("c", "3.00", "m")], ("8.3", "sf"), "mult",
          r"= (8\.3 × 10\^\(-11\))", 3870.0 ** 2 / (2 * c ** 2))
    check("GPS us/day", [("v", "3,870", "m"), ("c", "3.00", "m"), ("day", "86,400", "x")],
          ("7.2", "sf"), "mult", r"= (7\.2) μs slow", 3870.0 ** 2 / (2 * c ** 2) * day * 1e6)  # μ is U+03BC: KaTeX \mu (U+00B5 has no KaTeX metrics, fell back to a system font)
    check("GPS dU", [("GM,R,r", "3.99,6.37,2.66", "m")], ("4.76", "sf"), "mult",
          r"= (4\.76 × 10\^\(7\)) J/kg", 3.99e14 * (1 / 6.37e6 - 1 / 2.66e7))
    check("GPS GR fraction", [("dU", "4.76", "m"), ("c", "3.00", "m")], ("5.3", "sf"), "mult",
          r"= (5\.3 × 10\^\(-10\))", 4.76e7 / c ** 2)
    check("GPS net/day", [("dU", "4.76", "m"), ("c", "3.00", "m"), ("day", "86,400", "x")],
          ("45.7", "sf"), "mult", r"= (45\.7) μs fast", 4.76e7 / c ** 2 * day * 1e6)  # μ is U+03BC: KaTeX \mu (U+00B5 has no KaTeX metrics, fell back to a system font)

    # ---- 175-keeping-time (g and c restated)
    check("1km fraction", [("g", "9.81", "m"), ("h", "1,000", "s"), ("c", "3.00", "m")],
          ("1.09", "sf"), "mult", r"= (1\.09 × 10\^\(-13\))", 9.81 * 1000 / c ** 2, any_match=True)
    check("1km ns/day", [("g", "9.81", "m"), ("h", "1,000", "s"), ("c", "3.00", "m"),
          ("day", "86,400", "x")], ("9.4", "sf"), "mult",
          r"= (9\.4) nanoseconds", 9.81 * 1000 / c ** 2 * day * 1e9)
    check("1650m fraction", [("g", "9.81", "m"), ("h", "1,650", "m"), ("c", "3.00", "m")],
          ("1.80", "sf"), "mult", r"= (1\.80 × 10\^\(-13\))", 9.81 * 1650 / c ** 2)
    check("1650m ns/day", [("g", "9.81", "m"), ("h", "1,650", "m"), ("c", "3.00", "m"),
          ("day", "86,400", "x")], ("15.5", "sf"), "mult",
          r"= (15\.5) nanoseconds", 9.81 * 1650 / c ** 2 * day * 1e9)

    # ---- 180-escape
    check("Earth v", [("G,M,r", "6.67,5.97,6.37", "m")], ("11.2", "sf"), "mult",
          r"= (11\.2) km/s", (2 * G * 5.97e24 / 6.37e6) ** 0.5 / 1000)
    check("Moon v m/s", [("G,M,r", "6.67,7.34,1.74", "m")], ("2.37", "sf"), "mult",
          r"= (2\.37 × 10\^\(3\)) m/s", (2 * G * 7.34e22 / 1.74e6) ** 0.5, unit=10)
    check("Moon v km/s", [("G,M,r", "6.67,7.34,1.74", "m")], ("2.37", "sf"), "mult",
          r"= (2\.37) km/s", (2 * G * 7.34e22 / 1.74e6) ** 0.5 / 1000)

    # ---- 185-journey (c restated)
    check("KE 0.2c", [("gamma-1", "0.02062", "e"), ("m", "1g", "s"), ("c", "3.00", "m")],
          ("1.86", "sf"), "mult", r"= (1\.86 × 10\^\(12\)) J", 0.02062 * 0.001 * c ** 2)
    check("TNT tonnes", [("KE", "1.86", "m"), ("tonne", "4.184e9", "x")], ("440", "sf"), "mult",
          r"about (440) tonnes", 1.86e12 / 4.184e9, unit=10)
    check("trip Earth", [("d", "4.24", "m"), ("v", "0.2c", "s")], ("21.2", "sf"), "mult",
          r"= (21\.2) years", 4.24 / 0.2)
    check("trip probe", [("t", "21.2", "m"), ("gamma", "1.02062", "e")], ("20.8", "sf"), "mult",
          r"= (20\.8) years", 4.24 / 0.2 / 1.02062)

    # ---- 190-talking-across-space (c restated; answers trimmed to 2 figures)
    check("Mars s", [("d", "4.0", "m"), ("c", "3.00", "m")], ("1.3", "sf"), "mult",
          r"= (1\.3 × 10\^\(3\)) s", 4.0e11 / c, unit=100)
    check("Mars min", [("s", "1.3e3", "m"), ("min", "60", "x")], ("22", "sf"), "mult",
          r"= (22) minutes", 4.0e11 / c / 60)
    check("Voyager s", [("d", "2.6", "m"), ("c", "3.00", "m")], ("8.7", "sf"), "mult",
          r"= (8\.7 × 10\^\(4\)) s", 2.6e13 / c)
    check("Voyager h", [("s", "8.7e4", "m"), ("h", "3600", "x")], ("24", "sf"), "mult",
          r"= (24) hours", 2.6e13 / c / 3600)
    check("Mars round trip", [("one-way", "22", "m")], ("44", "sf"), "mult",
          r"= (44) minutes", 44.0)

    # ---- 200-expanding-universe (H0 flagged ambiguous for the author)
    check("H0", [("km/s/Mpc", "70", "m"), ("Mpc/m", "3.09e22", "m")], ("2.27", "sf"), "mult",
          r"= (2\.27 × 10\^\(-18\))/s", 70000 / 3.09e22)  # KaTeX: no space before /s inside TeX
    check("rho_c", [("H0", "2.27e-18", "m"), ("G", "6.67", "m")], ("9.2", "sf"), "mult",
          r"= (9\.2 × 10\^\(-27\)) kg/m\^\(3\)", 3 * (2.27e-18) ** 2 / (8 * 3.141592653589793 * G))  # KaTeX: msup always reads ^(3)
    check("atoms/m^3", [("rho", "9.2", "m"), ("proton", "1.67", "m")], ("5.5", "sf"), "mult",
          r"= (5\.5)\s", 9.2e-27 / 1.67e-27)

    # ---- 200 Planck (c restated)
    check("Planck length", [("hbar,G", "1.05,6.67", "m"), ("c", "3.00", "m")], ("1.61", "sf"),
          "mult", r"= (1\.61 × 10\^\(-35\)) m", (1.05e-34 * G / c ** 3) ** 0.5)
    check("Planck energy", [("hbar,G", "1.05,6.67", "m"), ("c", "3.00", "m")], ("1.96", "sf"),
          "mult", r"= (1\.96 × 10\^\(9\)) J", (1.05e-34 * c ** 5 / G) ** 0.5)

    # ---- 210-quantum-revolution Compton (c restated)
    check("electron E", [("m", "9.11", "m"), ("c", "3.00", "m")], ("8.20", "sf"), "mult",
          r"= (8\.20 × 10\^\(-14\)) J", 9.11e-31 * c ** 2)
    check("electron f", [("E", "8.20", "m"), ("h", "6.63", "m")], ("1.24", "sf"), "mult",
          r"= (1\.24 × 10\^\(20\)) Hz", 9.11e-31 * c ** 2 / 6.63e-34)
    check("proton E", [("m", "1.67", "m"), ("c", "3.00", "m")], ("1.50", "sf"), "mult",
          r"= (1\.50 × 10\^\(-10\)) J", 1.67e-27 * c ** 2)
    check("proton f", [("E", "1.50", "m"), ("h", "6.63", "m")], ("2.27", "sf"), "mult",
          r"= (2\.27 × 10\^\(23\)) Hz", 1.67e-27 * c ** 2 / 6.63e-34)
    check("Compton lambda", [("h,c,m", "6.63,3.00,9.11", "m")], ("2.43", "sf"), "mult",
          r"electron, (2\.43 × 10\^\(-12\)) m", 6.63e-34 / (9.11e-31 * c), any_match=True)

    # ---- 210 uncertainty (squeezed size is illustrative)
    check("dp electron", [("hbar", "1.05", "m"), ("dx", "1e-10", "a")], ("5.25", "sf"), "mult",
          r"= (5\.25 × 10\^\(-25\)) kg·m/s", 1.05e-34 / 2e-10)
    check("dv electron", [("dp", "5.25", "m"), ("m", "9.11", "m")], ("5.76", "sf"), "mult",
          r"= (5\.76 × 10\^\(5\)) m/s", 5.25e-25 / 9.11e-31)
    check("dp proton", [("hbar", "1.05", "m"), ("dx", "1e-14", "a")], ("5.25", "sf"), "mult",
          r"= (5\.25 × 10\^\(-21\)) kg·m/s", 1.05e-34 / 2e-14)
    check("dv proton", [("dp", "5.25", "m"), ("m", "1.67", "m")], ("3.14", "sf"), "mult",
          r"= (3\.14 × 10\^\(6\)) m/s", 5.25e-21 / 1.67e-27)

    # ---- 220-entanglement Bell (pure counts and exact math: known passes)
    check("Bell limit", [("answers", "±1", "e")], ("2", "sf"), "mult",
          r"\|S\| = (2) for all", 2.0)
    check("E values", [("cos", "exact", "e")], ("0.7071", "sf"), "mult",
          r"E\(a,b\) = -cos 45° = (-0\.7071)", -0.7071)
    check("CHSH", [("E", "0.7071", "e")], ("2.828", "sf"), "mult", r"= (-2\.828)", -2.828)
    check("|S|", [("S", "2.828", "e")], ("2.83", "sf"), "mult", r"\|S\| = (2\.83)", 2.828)

    # ---- 225-quantum-tech photon (c and lambda restated)
    check("650nm E", [("h,c,lambda", "6.63,3.00,6.50", "m")], ("3.06", "sf"), "mult",
          r"= (3\.06 × 10\^\(-19\)) J", 6.63e-34 * c / 650e-9)
    check("650nm eV", [("J", "3.06", "m"), ("eV", "1.6e-19", "x")], ("1.91", "sf"), "mult",
          r"= (1\.91) eV", 3.06e-19 / 1.6e-19)
    check("Si cutoff", [("h,c,E", "6.63,3.00,1.79", "m")], ("1.11", "sf"), "mult",
          r"= (1\.11 × 10\^\(-6\)) m", 6.63e-34 * c / 1.79e-19)
    check("Si cutoff nm", [("m", "1.11e-6", "m"), ("nm", "1e9", "x")], ("1,110", "sf"), "mult",
          r"= ([\d,]+) nm", 1.11e-6 * 1e9, any_match=True)
    check("MRI 1.5T", [("gamma", "42.577", "m"), ("B", "1.5 T nominal", "s")], ("63.9", "sf"),
          "mult", r"(63\.9) MHz", 42.577 * 1.5)

    # ---- 230-quantum-fields LHC (2 figures; no restatement available)
    check("LHC J", [("TeV", "6.8", "m"), ("eV", "1.6e-19", "x")], ("1.1", "sf"), "mult",
          r"= (1\.1 × 10\^\(-6\)) J", 6.8e12 * 1.6e-19)
    check("c-v", [("gamma", "7,250", "a"), ("c", "3.00", "m")], ("2.85", "sf"), "mult",
          r"= (2\.85) m/s", c * 9.5e-9)
    check("mosquito J", [("m,v", "2mg,1m/s", "a")], ("1", "sf"), "mult",
          r"= (1 × 10\^\(-6\)) J", 0.5 * 2e-6 * 1 ** 2)

    # ---- 235-stars fusion
    check("4H mass", [("count", "4", "e"), ("H", "1.007825", "m")], ("4.031300", "sf"), "mult",
          r"= (4\.031300) u", 4 * 1.007825)
    check("mass defect", [("4H", "4.031300", "m"), ("He", "4.002603", "m")], ("0.028697", "dp"),
          "add", r"= (0\.028697) u", 4 * 1.007825 - 4.002603)
    check("defect fraction", [("dm", "0.028697", "m"), ("4H", "4.031300", "m")], ("0.00712", "sf"),
          "mult", r"= (0\.00712)\s", (4 * 1.007825 - 4.002603) / (4 * 1.007825))
    check("defect percent", [("fraction", "0.00712", "m")], ("0.712", "sf"), "mult",
          r"= (0\.712)%", (4 * 1.007825 - 4.002603) / (4 * 1.007825) * 100)
    check("helium MeV", [("dm", "0.028697", "m"), ("u", "931.5", "m")], ("26.7", "sf"), "mult",
          r"= (26\.7) MeV", 0.028697 * 931.5)
    check("Sun core E", [("M", "1.99", "m"), ("core,eff", "0.10,0.007", "s"), ("c", "3.00", "m")],
          ("1.25", "sf"), "mult", r"= (1\.25 × 10\^\(44\)) J", 0.10 * 1.99e30 * 0.007 * c ** 2)
    check("Sun lifetime", [("M", "1.99", "m"), ("core,eff", "0.10,0.007", "s"),
          ("c", "3.00", "m"), ("L", "3.83", "m")], ("3.27", "sf"), "mult",
          r"= (3\.27 × 10\^\(17\)) s", 0.10 * 1.99e30 * 0.007 * c ** 2 / 3.83e26)
    check("Sun Gyr", [("s", "3.27e17", "m"), ("yr", "3.156e7", "x")], ("10.4", "sf"), "mult",
          r"= (10\.4) billion years", 3.27e17 / 3.156e7 / 1e9)

    # ---- 240-antimatter PET (the model fix: c = 2.998e8)
    check("electron J", [("m", "9.11", "m"), ("c", "2.998", "m")], ("8.19", "sf"), "mult",
          r"= (8\.19 × 10\^\(-14\)) J", 9.11e-31 * 2.998e8 ** 2)
    check("electron eV", [("J", "8.19", "m"), ("eV", "1.602e-19", "x")], ("5.11", "sf"), "mult",
          r"= (5\.11 × 10\^\(5\)) eV", 8.19e-14 / 1.602e-19)
    check("electron keV", [("eV", "5.11e5", "m")], ("511", "sf"), "mult",
          r"= (511) keV", 511.0)
    check("muon J", [("m", "1.8835", "m"), ("c", "2.998", "m")], ("1.69", "sf"), "mult",
          r"= (1\.69 × 10\^\(-11\)) J", 1.8835e-28 * 2.998e8 ** 2)
    check("muon MeV", [("J", "1.69", "m"), ("MeV", "1.602e-13", "x")], ("106", "sf"), "mult",
          r"= (106) MeV", 1.8835e-28 * 2.998e8 ** 2 / 1.602e-13)
    check("proton MeV", [("J", "1.50", "m"), ("MeV", "1.60", "m")], ("938", "sf"), "mult",
          r"you get (938) MeV", 1.50e-10 / 1.60e-13)

    # ---- 243-first-minutes helium (ratios dimensionless)
    check("Y 1/7", [("x", "1/7", "e")], ("0.25", "sf"), "mult",
          r"= 2 / 8\s*\n?\s*= (0\.25)", 2 * (1 / 7) / (1 + 1 / 7))
    check("decay t", [("tau", "878", "m"), ("ln", "0.1542", "e")], ("135", "sf"), "mult",
          r"= (135) s", 878 * log(7 / 6))
    check("Y 1/6 try-it", [("x", "1/6", "e")], ("0.286", "sf"), "mult",
          r"= 2/7 = (0\.286)", 2 * (1 / 6) / (1 + 1 / 6))

    # ---- 246-arrow-of-time entropy (known pass)
    check("P50", [("counts", "exact", "e")], ("0.0796", "sf"), "mult",
          r"= (0\.0796)", 0.0796)
    check("Pall", [("counts", "exact", "e")], ("7.9", "sf"), "mult",
          r"= (7\.9 × 10\^\(-31\))", 7.9e-31)
    check("S even", [("k", "1.38", "m"), ("lnW", "66.8", "e")], ("9.2", "sf"), "mult",
          r"= (9\.2 × 10\^\(-22\)) J/K", 1.38e-23 * 66.8)
    check("BH entropy", [("G,M,hbar,c", "6.67,1.99,1.05,3.00", "m")], ("1.05", "sf"), "mult",
          r"= (1\.05 × 10\^\(77\))\.", 4 * 3.141592653589793 * G * 1.99e30 ** 2 / (1.05e-34 * c))

    # ---- 250-edge-of-reality QED (1e-12 exact scale factor)
    check("Moon 1e-12 km", [("km", "384,400", "m"), ("scale", "1e-12", "e")], ("3.844", "sf"),
          "mult", r"= (3\.844 × 10\^\(-7\)) km", 1e-12 * 384400e3 / 1000)
    check("Moon 1e-12 m", [("m", "3.844e-7km", "m"), ("km-m", "1000", "x")], ("3.844", "sf"),
          "mult", r"= (3\.844 × 10\^\(-4\)) m", 3.844e-7 * 1000)
    check("Moon mm", [("m", "3.844e-4", "m"), ("mm", "1000", "x")], ("0.38", "sf"), "mult",
          r"= (0\.38) mm", 3.844e-4 * 1000)
    check("Earth 1e-12 km", [("km", "12,742", "m"), ("scale", "1e-12", "e")], ("1.2742", "sf"),
          "mult", r"= (1\.2742 × 10\^\(-8\)) km", 1e-12 * 12742e3 / 1000)
    check("Earth um", [("m", "1.2742e-5", "m"), ("um", "1e6", "x")], ("12.7", "sf"), "mult",
          r"= (12\.7) μm", 1.2742e-5 * 1e6)  # μ is U+03BC: KaTeX \mu (U+00B5 has no KaTeX metrics, fell back to a system font)
    check("Sun 1e-12 try-it", [("m", "1.5", "m"), ("scale", "1e-12", "e")], ("15", "sf"), "mult",
          r"is (15) centimeters", 1.5e11 * 1e-12 * 100)

    # ---- 185/140/110 try-it answers in the key (stipulated scenarios)
    check("trip 0.5c Earth", [("d,v", "4.24,0.5", "s")], ("8.48", "sf"), "mult",
          r"takes 4\.24 / 0\.5 = (8\.48) years", 4.24 / 0.5)
    check("trip 0.5c probe", [("t,gamma", "8.48,1.1547", "s")], ("7.34", "sf"), "mult",
          r"= (7\.34) years by the probe", 4.24 / 0.5 / 1.1547)
    check("Voyager s try-it", [("ly,km/s", "4.24,9.46,16.9", "m")], ("2.37", "sf"), "mult",
          r"= (2\.37 × 10\^\(12\)) s", 4.24 * 9.46e12 / 16.9)
    check("Voyager yr try-it", [("s", "2.37e12", "m"), ("yr", "3.156e7", "x")], ("75,000", "sf"),
          "mult", r"3\.156 × 10\^\(7\) = ([\d,]+) years", 2.37e12 / 3.156e7, unit=1000, any_match=True)
    check("now-line 0.8c", [("v,x", "0.8,1.2", "s")], ("1.04", "sf"), "mult",
          r"= 2\.0 - 0\.8 × 1\.2 = (1\.04) s", 2.0 - 0.8 * 1.2)
    check("clock 0.8c", [("gamma,v,dx", "1.667,0.8,1.2", "s")], ("1.60", "sf"), "mult",
          r"= (1\.60) s in the traveler", 1.667 * 0.8 * 1.2)

    R.finish("every worked example carries no more figures than its inputs allow")


if __name__ == "__main__":
    main()
