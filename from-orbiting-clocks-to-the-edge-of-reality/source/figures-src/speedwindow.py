"""Reproduce images/figures/speedwindow.png: safe orbital speed window.

All curves COMPUTED (book Ch9 formulas):
  v_circ(r)  = sqrt(G*M/r)              circular orbital speed
  v_esc(r)   = sqrt(2)*v_circ(r)        local escape velocity
  v_equal(r) = sqrt(2*G*M*(1/R - 1/r))  equal-time speed with Earth surface
Crossover v_circ == v_equal at r = 1.5*R exactly (algebra), where both
equal sqrt(G*M/(1.5*R)) ~= 6.46 km/s (computed in-script).
Green = safe bound zone (v_circ <= v < v_esc); pink = escape zone (v >= v_esc).
Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/speedwindow.png when run from the repo.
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

OUT = Path(__file__).parent.parent / "images" / "figures" / "speedwindow.png"

G = 6.67e-11  # as stated in the book
M = 5.97e24  # kg, Earth, as stated in the book
R = 6.37e6  # m, Earth radius, as stated in the book

alt = np.linspace(0.0, 40000.0, 1500)
r = R + alt * 1000.0
v_circ = np.sqrt(G * M / r) / 1000.0
v_esc = np.sqrt(2.0) * v_circ
v_equal = np.sqrt(2.0 * G * M * (1.0 / R - 1.0 / r)) / 1000.0

R_X = 1.5 * R  # crossover radius, exact
V_X = np.sqrt(G * M / R_X) / 1000.0
ALT_X = (R_X - R) / 1000.0
print(f"crossover alt={ALT_X:.1f} km v={V_X:.3f} km/s")

fig, ax = plt.subplots(figsize=(14.19, 6.61), dpi=100)
ax.fill_between(alt, v_circ, v_esc, color="#2ca02c", alpha=0.13)
ax.fill_between(alt, v_esc, 14.0, color="#d62728", alpha=0.08)
ax.plot(alt, v_circ, color="#1f7a4d", linewidth=2.5,
        label=r"Circular orbital speed ($v_{circ}$)")
ax.plot(alt, v_esc, color="#d62728", linewidth=2.5,
        label=r"Local escape velocity ($v_{esc} = \sqrt{2} \cdot v_{circ}$)")
ax.plot(alt, v_equal, color="#1f77b4", linewidth=2.5, linestyle="--",
        label="Equal-time speed with Earth surface")
ax.plot([ALT_X], [V_X], marker="o", color="#1f77b4", markersize=9, zorder=5)
ax.set_xlim(0, 40500)
ax.set_ylim(1.4, 14.0)
sc = figstyle.apply(
    ax, 1419,
    title="Safe orbital speed window vs. escape velocity & equal-time speed",
    xlabel="Altitude above Earth surface (km)",
    ylabel="Speed relative to Earth (km/s)")
ax.grid(True, color="#e5e5e5", linewidth=0.8)
ax.set_axisbelow(True)

from matplotlib.patches import Patch
ax.legend(handles=[
    Patch(facecolor="#2ca02c", alpha=0.25, edgecolor="none",
          label=r"Safe bound elliptical orbit zone "
                r"($v_{circ} \leq v < v_{esc}$)"),
    Patch(facecolor="#d62728", alpha=0.18, edgecolor="none",
          label=r"Escape zone ($v \geq v_{esc}$ — leaves forever)"),
    plt.Line2D([], [], color="#1f7a4d", linewidth=2.5,
               label=r"Circular orbital speed ($v_{circ}$)"),
    plt.Line2D([], [], color="#d62728", linewidth=2.5,
               label=r"Local escape velocity "
                     r"($v_{esc} = \sqrt{2} \cdot v_{circ}$)"),
    plt.Line2D([], [], color="#1f77b4", linewidth=2.5, linestyle="--",
               label="Equal-time speed with Earth surface"),
], loc="upper right", fontsize=figstyle.LEGEND * sc)

ax.annotate(f"1.5 \u00d7 R\u2295 crossover\n(v_circ = v_equal = "
              f"{V_X:.2f} km/s)", xy=(ALT_X, V_X), xytext=(4200, 11.5),
              ha="left", va="bottom", fontsize=figstyle.NOTE * sc,
              bbox=dict(facecolor="white", edgecolor="#888888",
                        boxstyle="round,pad=0.5"),
              arrowprops=dict(arrowstyle="-|>", mutation_scale=12,
                              linewidth=1.2, color="black", shrinkB=6))

fig.tight_layout()
fig.savefig(OUT, dpi=100)
print("saved", OUT)
