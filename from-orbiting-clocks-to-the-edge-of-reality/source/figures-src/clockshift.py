"""Reproduce images/figures/clockshift.png: GPS/ISS clock-shift curves.

All curves COMPUTED from the book's formulas (Ch6/Ch8):
  gravitational gain  = +G*M*(1/R - 1/r)/c^2          (fraction, vs ground)
  orbital slowdown    = -(G*M/(2*r))/c^2              (fraction; v^2 = G*M/r)
  net = sum; converted to microseconds per day (x86400e6).
Annotated points (computed in-script, labels use the rounded values):
  ISS (alt 408 km)    -> net ~= -25 us/day
  GPS (alt 20200 km)  -> net ~= +38 us/day
  crossover r = 1.5*R -> net exactly 0 (algebra: gain == loss there)
Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/clockshift.png when run from the repo.
"""
import os
import sys
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figstyle
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

OUT = Path(__file__).parent.parent / "images" / "figures" / "clockshift.png"

G = 6.67e-11  # m^3/kg/s^2, as stated in the book's Going Deeper boxes
M = 5.97e24  # kg, Earth, as stated in the book
C = 3.0e8  # m/s, as used in the book's worked examples
R = 6.37e6  # m, Earth radius, as stated in the book
DAY = 86400.0
U = DAY * 1e6  # fraction -> microseconds per day

ALT_ISS = 408.0  # km (book Ch8)
ALT_GPS = 20200.0  # km (book Ch8)


def shifts(alt_km):
    r = R + alt_km * 1000.0
    grav = G * M * (1.0 / R - 1.0 / r) / C ** 2
    velo = -(G * M / (2.0 * r)) / C ** 2
    return grav * U, velo * U, (grav + velo) * U


alt = np.linspace(0.0, 36000.0, 1500)
g, v, n = shifts(alt)

g_iss, v_iss, n_iss = shifts(ALT_ISS)
g_gps, v_gps, n_gps = shifts(ALT_GPS)
ALT_X = 0.5 * R / 1000.0  # r = 1.5 R exactly -> net 0
_, _, n_x = shifts(ALT_X)
print(f"ISS net={n_iss:.1f} GPS net={n_gps:.1f} crossover alt={ALT_X:.1f} "
      f"net={n_x:.3f}")

fig, ax = plt.subplots(figsize=(14.15, 6.61), dpi=100)
ax.plot(alt, g, color="#2ca02c", linewidth=2.5,
        label="Reduced gravitational slowdown (+)")
ax.plot(alt, v, color="#d62728", linewidth=2.5,
        label="Orbital velocity slowdown (\u2212)")
ax.plot(alt, n, color="#1f77b4", linewidth=3.0,
        label="Net clock shift vs. Earth ground")
ax.axhline(0.0, color="black", linewidth=1.0, linestyle="--")
ax.set_xlim(0, 36000)
ax.set_ylim(-35, 53)
sc = figstyle.apply(
    ax, 1415,
    title="How altitude & orbital speed shift clock rates relative to Earth",
    xlabel="Altitude above Earth surface (km)",
    ylabel="Clock shift (microseconds / day)")
ax.grid(True, color="#e5e5e5", linewidth=0.8)
ax.set_axisbelow(True)
ax.legend(loc="upper left", fontsize=figstyle.LEGEND * sc)


def note(x, y, tx, ty, text):
    # annotate() draws the box AND the leader arrow itself, so there is
    # no hand-computed box corner to get wrong.
    ax.plot([x], [y], marker="o", color="black", markersize=8, zorder=5)
    ax.annotate(text, xy=(x, y), xytext=(tx, ty), ha="left", va="bottom",
                fontsize=figstyle.NOTE * sc,
                bbox=dict(facecolor="white", edgecolor="#888888",
                          boxstyle="round,pad=0.5"),
                arrowprops=dict(arrowstyle="-|>", mutation_scale=12,
                                linewidth=1.2, color="black", shrinkB=6))


fig.tight_layout()
note(ALT_ISS, n_iss, 2500, -14, f"ISS (~{ALT_ISS:.0f} km)\nNet: {n_iss:.0f} "
     "\u03bcs/day")
note(ALT_X, n_x, 5500, 14, "Crossover (1.5\u00d7 R\u2295)\nNet: 0 \u03bcs/day")
note(ALT_GPS, n_gps, 23000, 30, f"GPS (~{ALT_GPS:,.0f} km)\n"
     f"Net: +{n_gps:.0f} \u03bcs/day")

fig.savefig(OUT, dpi=100)
print("saved", OUT)
