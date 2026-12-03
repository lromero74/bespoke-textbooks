#!/usr/bin/env python3
"""Recompute the book's worked examples and headline numbers.   python3 check_numbers.py  (make check)

Every check recomputes a result from the same inputs the text states and requires the PRINTED
value to be the correct rounding of it (within half a unit of the last printed digit). This is
how arithmetic slips are found by a program instead of by someone re-doing sums: e.g. a Moon
escape speed of 2.373 km/s printed as 2.38, or 28 - 4 shown where the true figures give 24.6.

Each line below is: label, value computed with math, regex that finds the printed result in the
book's text (<sup>8</sup> reads "^(8)"), and optionally `unit` when the printed number is rounded
to something other than its last digit (e.g. 212,000 is rounded to thousands).
A result that is not found, or is not the correct rounding, is an error.
"""
import re
from math import acosh, log, pi, sinh, sqrt

import checklib
from checklib import Report, build, plain

R = Report("numbers")
N = r"(-?[\d,]+(?:\.\d+)?(?:\s*×\s*10\^\(-?\d+\))?)"          # a printed number, maybe in scientific form


def parse(s):
    s = s.replace(",", "").replace(" ", "")
    m = re.fullmatch(r"(-?\d+(?:\.\d+)?)(?:×10\^\((-?\d+)\))?", s)
    mant, exp = float(m.group(1)), int(m.group(2) or 0)
    decimals = len(m.group(1).split(".")[1]) if "." in m.group(1) else 0
    return mant * 10 ** exp, 10 ** (-decimals) * 10 ** exp


def main():
    text = plain(checklib.body_of(build.assemble()))
    text = re.sub(r"[ \t]+", " ", text)

    def check(label, value, pattern, unit=None, nth=0, any_match=False):
        found = re.findall(pattern.replace("{N}", N), text)
        if not found:
            R.err(f"{label}: printed result not found (pattern {pattern!r}); did the text change?")
            return
        candidates = [found[nth]] if not any_match else found
        results = []
        for raw in candidates:
            if not isinstance(raw, str):                       # alternation patterns return tuples
                raw = next((x for x in raw if x), "")
            try:
                printed, last = parse(raw)
            except AttributeError:
                R.err(f"{label}: could not read the printed number {raw!r}")
                return
            u = unit or last
            results.append((abs(printed - value) <= 0.5 * u + 1e-12 * abs(value), printed))
        if not any(ok for ok, _ in results):
            R.err(f"{label}: the text prints {results[0][1]:g} but the formula gives {value:.6g} "
                  f"(correct rounding at that precision would be {round(value / (unit or last)) * (unit or last):.6g})")

    c, G, hbar, kB, h, eV = 3e8, 6.67e-11, 1.05e-34, 1.38e-23, 6.63e-34, 1.6e-19
    day = 86400.0
    # ---- Chapter 1-3: light, frames
    eps0, mu0 = 8.8542e-12, 4 * pi * 1e-7
    cc = 1 / sqrt(eps0 * mu0)
    check("c from eps0, mu0 (m/s)", cc, r"= (2\.9979 × 10\^\(8\)) m/s")
    check("c in km/s (rounded to tens)", cc / 1000, r"≈ ([\d,]+) km/s \(the measured", unit=10)
    check("quarter-speed example", 299792 / 2, r"= ([\d,]+) km/s\s*\n", unit=1, any_match=True)
    check("eps0 doubled", 299792 / sqrt(2), r"to about ([\d,]+) km/s", unit=1000)
    check("light in mph (millions)", 299792.458 * 2236.936 / 1e6, r"about ([\d.]+) million mph", unit=0.1)
    check("light trips around Earth per second", 299792.458 / 40075, r"about ([\d.]+) trips around Earth", unit=0.1)
    check("velocity addition 0.9c,0.9c", 1.8 / 1.81, r"1\.8c / 1\.81 = " + "?" if False else r"= (0\.\d+)c\s", any_match=True)
    check("velocity addition 0.6c,0.6c", 1.2 / 1.36, r"1\.2c / 1\.36\s*\n?\s*= (0\.\d+)c", any_match=True)
    check("gamma at 0.6c", 1 / 0.8, r"= (1\.25)\s", any_match=True)
    check("relativity of simultaneity, x=1", 1.25 * -0.6, r"= (-0\.75) s")
    check("relativity of simultaneity, x=2", 1.25 * -1.2, r"= (-1\.5) s")
    # ---- Chapter 4: special relativity
    g998 = 1 / sqrt(1 - 0.998 ** 2)
    check("muon gamma", g998, r"where γ ≈ (\d+),")
    check("muon lifetime in the lab (us)", 2.2 * g998, r"live about (\d+) microseconds")
    check("muon range without dilation (m)", 2.2e-6 * c, r"(?:about|travel only about) (\d+) m\)")
    check("interval 5,3", sqrt(25 - 9), r"Δs = (\d+) light-seconds")
    # ---- Chapter 6: general relativity
    check("8piG/c^4", 8 * pi * G / c ** 4, r"= (2\.07 × 10\^\(-43\))")
    GM_e = 6.67e-11 * 5.97e24
    check("GM/(R c^2) for Earth", GM_e / (6.37e6 * c ** 2), r"= (6\.95 × 10\^\(-10\))")
    check("Pound-Rebka 22.5 m", 9.81 * 22.5 / c ** 2, r"= (2\.45 × 10\^\(-15\))")
    check("100 m tower", 9.81 * 100 / c ** 2, r"= (1\.09 × 10\^\(-14\))")
    # ---- Chapter 7: black holes
    Msun = 1.99e30
    T = hbar * c ** 3 / (8 * pi * G * Msun * kB)
    check("Hawking temperature, 1 solar mass", T, r"= (6\.16 × 10\^\(-8\)) K")
    check("Hawking temperature, 1e12 kg", T * Msun / 1e12, r"= (1\.23 × 10\^\(11\)) K")
    check("Schwarzschild radius of Earth (mm)", 2 * G * 5.97e24 / c ** 2 * 1000, r"about (\d+) millimeters", unit=1)
    check("Schwarzschild radius of Sun (km)", 2 * G * Msun / c ** 2 / 1000, r"the Sun, about (\d+) kilometers", unit=1)
    # ---- Chapter 8: GPS
    v = 3870.0
    check("GPS special-relativity fraction", v ** 2 / (2 * c ** 2), r"= (8\.3 × 10\^\(-11\))")
    check("GPS special-relativity us/day", v ** 2 / (2 * c ** 2) * day * 1e6, r"= (7\.2) μs slow")  # μ is U+03BC: KaTeX \mu (U+00B5 has no KaTeX metrics, fell back to a system font)
    dU = 3.99e14 * (1 / 6.37e6 - 1 / 2.66e7)
    check("GPS potential difference", dU, r"= (4\.76 × 10\^\(7\)) J/kg")
    check("GPS general-relativity fraction", dU / c ** 2, r"= (5\.3 × 10\^\(-10\))")
    check("GPS general-relativity us/day (from the unrounded potential)", dU / c ** 2 * day * 1e6, r"= (45\.7) μs fast")  # μ is U+03BC: KaTeX \mu (U+00B5 has no KaTeX metrics, fell back to a system font)
    check("GPS net us/day", 45.7 - 7.2, r"= \+(38\.5) microseconds")
    check("ISS speed slowdown us/day", 7660 ** 2 / (2 * c ** 2) * day * 1e6, r"or (28\.2) μs")  # μ is U+03BC: answer-key KaTeX pass renders \mu (same digits, same value)
    check("drift in km per day", 38e-6 * 299792.458, r"roughly (\d+) km", unit=1)
    # ---- Chapter 9: escape speeds
    check("Earth escape speed (km/s)", sqrt(2 * G * 5.97e24 / 6.37e6) / 1000, r"= (11\.2) km/s")
    check("Moon escape speed (km/s)", sqrt(2 * G * 7.34e22 / 1.74e6) / 1000, r"= (2\.37) km/s")
    check("Moon escape speed (m/s)", sqrt(2 * G * 7.34e22 / 1.74e6), r"= (2\.37 × 10\^\(3\)) m/s", unit=10)
    check("Jupiter escape speed", sqrt(2 * G * 1.90e27 / 7.15e7) / 1000, r"about (59\.5) km/s")
    check("equal-time speed at 1.5 Earth radii", sqrt(2 * 3.986e14 * (1 / 6.371e6 - 1 / 9.5565e6)) / 1000, r"≈(6\.46) km/s", any_match=True)
    check("solar+orbit+Earth escape", sqrt(42.1 ** 2 + 30 ** 2 + 11.2 ** 2), r"≈ (\d+) km/s\.", unit=1, any_match=True)
    # ---- Chapter 10: light travel times and units
    check("light time to the Moon (s)", 384400 / 299792.458, r"(1\.3) seconds", unit=0.1, any_match=True)
    check("light time from the Sun (min)", 1.496e8 / 299792.458 / 60, r"≈(8) minutes", unit=1)
    check("one light-day in AU", 299792.458 * day / 1.496e8, r"(173) times the Earth–Sun distance", unit=1)
    check("one light-day in billion miles", 299792.458 * day / 1.609344 / 1e9, r"≈(16\.1) billion miles", unit=0.1)
    check("light-year in trillion km", 299792.458 * 365.25 * day / 1e12, r"≈(9\.46) trillion km", any_match=True)
    check("light-year in trillion miles", 299792.458 * 365.25 * day / 1.609344 / 1e12, r"or (5\.88) trillion miles", unit=0.01)
    # ---- Chapter 11: cosmology, Planck units
    H0 = 70000 / 3.09e22
    check("Hubble constant in 1/s", H0, r"= (2\.27 × 10\^\(-18\))/s")  # KaTeX: no space before /s inside TeX (same digits, same value)
    rho = 3 * (2.27e-18) ** 2 / (8 * pi * G)
    check("critical density", rho, r"= (9\.2 × 10\^\(-27\)) kg/m\^\(3\)")  # KaTeX: msup always reads ^(3) (same digits, same value)
    check("hydrogen atoms per m^3", 9.2e-27 / 1.67e-27, r"= (5\.5)\s")
    check("twice the density", sqrt(2) * 70, r"= (99) km/s per Mpc", unit=1)
    check("41% faster", (sqrt(2) - 1) * 100, r"about (41)% faster", unit=1)
    lP = sqrt(hbar * G / c ** 3)
    check("Planck length", lP, r"= (1\.61 × 10\^\(-35\)) m")
    check("Planck energy", sqrt(hbar * c ** 5 / G), r"= (1\.96 × 10\^\(9\)) J")
    check("Planck time", lP / c, r"about (5\.4 × 10\^\(-44\)) seconds", unit=0.1e-44 * 2)
    # ---- Chapter 12: quantum
    me, mp = 9.11e-31, 1.67e-27
    check("electron Compton frequency", me * c ** 2 / h, r"= (1\.24 × 10\^\(20\)) Hz")
    check("proton Compton frequency", mp * c ** 2 / h, r"= (2\.27 × 10\^\(23\)) Hz", nth=0)
    check("electron Compton wavelength", h / (me * c), r"is (2\.43 × 10\^\(-12\)) m|electron, (2\.43 × 10\^\(-12\)) m", any_match=True)
    check("1 kg Compton frequency", 1 * c ** 2 / h, r"(1\.36 × 10\^\(50\)) Hz")
    check("electron momentum uncertainty", hbar / (2e-10), r"= (5\.25 × 10\^\(-25\)) kg·m/s")
    check("electron velocity uncertainty", hbar / (2e-10) / me, r"= (5\.76 × 10\^\(5\)) m/s")
    check("proton momentum uncertainty", hbar / (2e-14), r"= (5\.25 × 10\^\(-21\)) kg·m/s")
    check("proton velocity uncertainty", hbar / (2e-14) / mp, r"= (3\.14 × 10\^\(6\)) m/s")
    # ---- Chapter 14: LHC
    gam = 6.8e12 / 0.938e9
    check("LHC proton gamma", gam, r"about (7,250) times", unit=10)  # stated as "about"
    check("speed shortfall (m/s)", c / (2 * 7250 ** 2), r"= (2\.85) m/s")
    check("LHC beam energy in joules", 6.8e12 * eV, r"= (1\.1 × 10\^\(-6\)) J")
    check("1 TeV proton gamma (try-it)", 1000 / 0.938, r"γ ≈ ([\d,]+)\.", unit=1)
    # ---- Chapter 15: antimatter
    c2 = 2.998e8
    check("electron rest energy (J)", 9.11e-31 * c2 ** 2, r"= (8\.19 × 10\^\(-14\)) J")
    check("electron rest energy (keV)", 9.11e-31 * c2 ** 2 / 1.602e-19 / 1e3, r"= (511) keV", unit=1)
    check("muon rest energy (J)", 1.8835e-28 * c2 ** 2, r"= (1\.69 × 10\^\(-11\)) J")
    check("muon rest energy (MeV)", 1.8835e-28 * c2 ** 2 / 1.602e-13, r"= (106) MeV")
    check("proton rest energy (MeV), from the printed 1.50e-10 J", 1.50e-10 / 1.60e-13, r"you get (938) MeV", unit=1)
    # ---- Chapter 16: precision
    check("one part in 1e12 of the Earth-Moon distance (mm)", 1e-12 * 384400e6, r"= (0\.38) mm")
    check("one part in 1e12 of Earth's diameter (um)", 1e-12 * 12742e9, r"= (12\.7) μm")  # μ is U+03BC: KaTeX \mu (U+00B5 has no KaTeX metrics, fell back to a system font)
    check("one part in 1e12 of 1.5e11 m (cm)", 1.5e11 * 1e-12 * 100, r"is (15) centimeters", unit=1)
    # ---- Keeping Time (height corrections)
    g, day_s = 9.81, 86400.0
    check("1 km height correction", g * 1000 / c ** 2, r"= (1\.09 × 10\^\(-13\))", any_match=True)
    check("1 km height correction per day (s)", g * 1000 / c ** 2 * day_s, r"= (9\.4 × 10\^\(-9\)) s")
    check("1 km height correction per day (ns)", g * 1000 / c ** 2 * day_s * 1e9, r"= (9\.4) nanoseconds")
    check("1,650 m height correction", g * 1650 / c ** 2, r"= (1\.80 × 10\^\(-13\))")
    check("1,650 m correction per day (s)", g * 1650 / c ** 2 * day_s, r"= (1\.55 × 10\^\(-8\)) s")
    check("1,650 m correction per day (ns)", g * 1650 / c ** 2 * day_s * 1e9, r"= (15\.5) nanoseconds")
    check("height that gains 1 ns per day (try-it answer)", 1e-9 / day_s * c ** 2 / g, r"About (\d+) meters", unit=1)
    # ---- Journeying to the Stars
    ly_km, c_true, yr = 9.4607304725808e12, 299792458.0, 365.25 * 86400
    check("Proxima at Voyager 1's speed (years)", 4.24 * ly_km / 16.9 / yr, r"would take about ([\d,]+) years", unit=1000)
    check("digits in the chemical-rocket mass ratio", (0.1 * c / 4.5e3) / 2.302585093, r"about ([\d,]+) digits", unit=100)
    gam2 = 1 / sqrt(1 - 0.2 ** 2)
    check("gamma at 0.2c", gam2, r"= (1\.02062)\s")
    check("kinetic energy of a 1 g probe at 0.2c", (gam2 - 1) * 0.001 * c ** 2, r"= (1\.86 × 10\^\(12\)) J")
    check("that energy in tonnes of TNT", (gam2 - 1) * 0.001 * c ** 2 / 4.184e9, r"about (\d+) tonnes of TNT", unit=10)
    check("trip time by Earth's clock at 0.2c", 4.24 / 0.2, r"= (21\.2) years")
    check("trip time by the probe's clock at 0.2c", 4.24 / 0.2 / gam2, r"= (20\.8) years")
    a_g, d = 9.80665, 4.24 * ly_km * 1000
    ship = 2 * c_true / a_g * acosh(1 + a_g * d / (2 * c_true ** 2)) / yr
    earth = 2 * c_true / a_g * sinh(acosh(1 + a_g * d / (2 * c_true ** 2))) / yr
    check("one-g trip, traveler's years", ship, r"arrive in about ([\d.]+) years of their own time", unit=0.1)
    check("one-g trip, Earth years", earth, r"while about ([\d.]+) years pass", unit=0.1)
    check("kinetic energy of a microgram dust grain (kg of TNT)", (gam2 - 1) * 1e-9 * c ** 2 / 4.184e6, r"as much energy as ([\d.]+) kilogram of TNT", unit=0.1)
    check("signal travel time", 4.24, r"need ([\d.]+) years to come home", unit=0.1)
    check("question and answer", 2 * 4.24, r"would take ([\d.]+) years", unit=0.1)
    g5 = 1 / sqrt(1 - 0.25)
    check("gamma at 0.5c", g5, r"&gamma; = ([\d.]+)\.".replace("&gamma;", "γ") if False else r"γ = (1\.1547)\.")
    check("trip at 0.5c by Earth's clock (try-it answer)", 4.24 / 0.5, r"takes 4\.24 / 0\.5 = (8\.48) years")
    check("Voyager trip, seconds (try-it answer)", 4.24 * 9.46e12 / 16.9, r"= (2\.37 × 10\^\(12\)) s, and")
    check("Voyager trip, years (try-it answer)", 4.24 * 9.46e12 / 16.9 / 3.156e7, r"3\.156 × 10\^\(7\) = ([\d,]+) years", unit=1000)
    check("trip at 0.5c by the probe's clock (try-it answer)", 4.24 / 0.5 / g5, r"= (7\.34) years by the probe")
    # ---- Quantum Mechanics in Your Pocket
    E650 = 6.63e-34 * 3e8 / 650e-9
    check("650 nm photon energy (J)", E650, r"= (3\.06 × 10\^\(-19\)) J\s")
    check("650 nm photon energy (eV)", E650 / 1.6e-19, r"= (1\.91) eV")
    lam = 6.63e-34 * 3e8 / (1.12 * 1.6e-19)
    check("silicon cutoff wavelength (m)", lam, r"= (1\.11 × 10\^\(-6\)) m")
    check("silicon cutoff wavelength (nm)", lam * 1e9, r"= 1\.11 × 10\^\(-6\) m\s*\n?\s*= ([\d,]+) nm", unit=10)
    check("MRI frequency at 1.5 tesla (try-it answer)", 42.577 * 1.5, r"(63\.9) MHz")
    # ---- How Stars Shine and Die
    mH, mHe = 1.007825, 4.002603
    check("four hydrogen atoms (u)", 4 * mH, r"= (4\.031300) u")
    check("mass defect (u)", 4 * mH - mHe, r"= (0\.028697) u")
    check("mass defect fraction", (4 * mH - mHe) / (4 * mH), r"= (0\.00712)\s")
    check("mass defect percent", (4 * mH - mHe) / (4 * mH) * 100, r"= (0\.712)% of the mass")
    check("energy per helium nucleus (MeV)", (4 * mH - mHe) * 931.5, r"= (26\.7) MeV")
    Es = 0.10 * 1.99e30 * 0.007 * c ** 2
    check("energy available to the Sun's core", Es, r"= (1\.25 × 10\^\(44\)) J")
    check("Sun's burning time (s)", Es / 3.83e26, r"= (3\.27 × 10\^\(17\)) s")
    check("Sun's burning time (billion years)", Es / 3.83e26 / 3.156e7 / 1e9, r"= (10\.4) billion years")
    Mns = 1.4 * 1.99e30
    Vns = 4 / 3 * pi * 12000 ** 3
    check("neutron-star mass (kg)", Mns, r"= (2\.79 × 10\^\(30\)) kg")
    check("neutron-star volume (m^3)", Vns, r"= (7\.24 × 10\^\(12\)) m³")
    check("neutron-star density (try-it answer)", Mns / Vns, r"About (3\.85 × 10\^\(17\)) kg/m³")
    # ---- The First Minutes
    check("helium mass fraction, n/p = 1/7", 2 * (1 / 7) / (1 + 1 / 7), r"= 2 / 8\s*\n?\s*= (0\.25)")
    check("neutron decay from 1/6 to 1/7 (s)", 878 * log(7 / 6), r"= (135) s")
    check("ln(7/6)", log(7 / 6), r"878 × (0\.1542)")
    check("helium mass fraction, n/p = 1/6 (try-it answer)", 2 * (1 / 6) / (1 + 1 / 6), r"= 2/7 = (0\.286)")
    # ---- The Arrow of Time
    from math import comb
    check("ways to get 50 heads in 100 coins", comb(100, 50), r"=100!/\(50!50!\)=(1\.01 × 10\^\(29\))")  # KaTeX: no spaces around = and / inside TeX (same digits, same value)
    check("outcomes of 100 coins", 2 ** 100, r"2\^\(100\)=(1\.27 × 10\^\(30\))")  # KaTeX: no spaces around = inside TeX (same digits, same value)
    check("probability of exactly 50 heads", comb(100, 50) / 2 ** 100, r"= (0\.0796)", any_match=True)
    check("probability of all heads", 1 / 2 ** 100, r"= (7\.9 × 10\^\(-31\))")
    check("ln of the 50-heads microstates", log(comb(100, 50)), r"× (66\.8)")
    check("entropy of the even split (J/K)", 1.38e-23 * log(comb(100, 50)), r"= (9\.2 × 10\^\(-22\)) J/K")
    check("black-hole entropy over k (try-it answer)", 4 * pi * G * 1.99e30 ** 2 / (hbar * c), r"= (1\.05 × 10\^\(77\))\.")

    # ---- Going Deeper boxes added to Light, Spacetime, Talking Across Space
    check("green light frequency", c / 500e-9, r"= (6\.00 × 10\^\(14\)) Hz")
    check("100 MHz wavelength", c / 1e8, r"= (3\.0) m")
    check("700 nm frequency (try-it answer)", c / 700e-9, r"About (4\.29 × 10\^\(14\)) Hz")
    check("now-line crossing of the worldline", 2.0 - 0.6 * 1.2, r"= (1\.28) s")
    check("traveler's clock difference between B and A", 1.25 * 0.6 * 1.2, r"= (0\.90) s")
    check("now-line crossing at 0.8c (try-it answer)", 2.0 - 0.8 * 1.2, r"= 2\.0 - 0\.8 × 1\.2 = (1\.04) s")
    check("clock difference at 0.8c (try-it answer)", (1 / sqrt(1 - 0.64)) * 0.8 * 1.2, r"= (1\.60) s in the traveler")
    check("Mars light time (s)", 4.0e11 / c, r"= (1\.3 × 10\^\(3\)) s", unit=100)
    check("Mars light time (min)", 4.0e11 / c / 60, r"= (22) minutes")
    check("Voyager 1 light time (s), from the displayed d = 2.6e13 m", 2.6e13 / c, r"= (8\.7 × 10\^\(4\)) s")
    check("Voyager 1 light time (hours)", 2.6e13 / c / 3600, r"= (24) hours")
    check("Mars round trip (try-it answer)", 2 * 4.0e11 / c / 60, r"= (44) minutes")

    # ---- Entanglement box (CHSH)
    from math import cos, radians
    check("E(a,b)", -cos(radians(45)), r"E\(a,b\) = -cos 45° = (-0\.7071)")
    check("E(a,b') (printed with a plus sign)", -cos(radians(135)), r"E\(a,b′\) = -cos 135° = \+(0\.7071)")
    S4 = -cos(radians(45)) - (-cos(radians(135))) + (-cos(radians(45))) + (-cos(radians(45)))
    check("CHSH value for the entangled pair", S4, r"= (-2\.828)\s")
    check("|S|", abs(S4), r"\|S\| = (2\.83)")
    check("standard errors above the classical limit (try-it answer)", (2.42 - 2) / 0.20, r"= (2\.1) standard errors")

    # ---- generic: every "X km/s (≈Y mph)" pair in the book
    for m in re.finditer(r"(\d+(?:\.\d+)?) km/s \(≈?([\d,]+) mph\)", text):
        kms, mph = float(m.group(1)), float(m.group(2).replace(",", ""))
        dec = len(m.group(1).split(".")[1]) if "." in m.group(1) else 0
        lo, hi = (kms - 0.5 * 10 ** -dec) * 2236.936, (kms + 0.5 * 10 ** -dec) * 2236.936
        slack = 0.5 * 10 ** (len(m.group(2).replace(",", "")) - 3 + 0)       # mph is rounded to ~3 significant digits
        if not (lo - slack <= mph <= hi + slack):
            R.err(f"{m.group(1)} km/s is {kms * 2236.936:,.0f} mph but the text prints {m.group(2)} mph")
    R.finish("every checked worked example and headline number matches its own formula")


if __name__ == "__main__":
    main()
