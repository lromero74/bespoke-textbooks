"""Reproduce images/figures/vanallen.png: orbital zones (schematic).

Orbit radii are COMPUTED from the book's altitudes (Ch8/Ch9) with the
book's Earth radius R = 6.37e6 m:
  ISS r = 1 + 408/6370, crossover r = 1.5 exactly, GPS r = 1 + 20200/6370,
  GEO r = 1 + 35786/6370.
Belt annuli are illustrative (the original is marked not-to-scale).
Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi,
equal aspect so orbits are circles.
OUT resolves to <repo>/images/figures/vanallen.png when run from the repo.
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
from matplotlib.patches import Circle

OUT = Path(__file__).parent.parent / "images" / "figures" / "vanallen.png"

R_E = 6.37e6  # m, book's Earth radius
R_ISS = 1.0 + 408e3 / R_E
R_X = 1.5  # crossover, exact
R_GPS = 1.0 + 20200e3 / R_E
R_GEO = 1.0 + 35786e3 / R_E
print(f"ISS {R_ISS:.4f} X {R_X} GPS {R_GPS:.3f} GEO {R_GEO:.3f}")

fig, ax = plt.subplots(figsize=(12.50, 8.19), dpi=100)
SC = figstyle.scale(1250)
fig.subplots_adjust(left=0.02, right=0.98, top=0.88, bottom=0.02)
ax.set_xlim(-6.95, 6.95)
ax.set_ylim(-6.95, 6.95)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("Orbital zones (schematic, not to scale): the 1.5\u00d7 "
             "Earth-radius crossover is a dead zone", fontsize=figstyle.TITLE * SC, pad=10)

# Layered discs, outside in: cream outer belt, white slot, pink inner
# belt, blue Earth. Belt radii are illustrative (original: not to scale).
th = np.linspace(0, 2 * np.pi, 400)
ax.add_patch(Circle((0, 0), 5.15, facecolor="#f5e3a8", edgecolor="none",
                    alpha=0.8, zorder=1))
ax.add_patch(Circle((0, 0), 3.55, facecolor="white", edgecolor="none",
                    zorder=2))
ax.add_patch(Circle((0, 0), 2.05, facecolor="#f3c1c1", edgecolor="none",
                    alpha=0.6, zorder=2))

ax.add_patch(Circle((0, 0), 1.0, facecolor="#2563eb", edgecolor="none",
                    zorder=5))
ax.text(0, 0, "Earth\n(1.0 R\u2295)", fontsize=figstyle.NOTE * SC, color="white",
        fontweight="bold", ha="center", va="center", zorder=6)


def orbit(r, color, width=2.0):
    ax.plot(r * np.cos(th), r * np.sin(th), color=color, linewidth=width,
            linestyle="--", zorder=4)


orbit(R_ISS, "#1a7a6e")
orbit(R_X, "#d62728")
orbit(R_GPS, "#1a9850")
orbit(R_GEO, "#7b2fbe")


def tag(angle_deg, r, text, color, tpos, bold=False):
    a = np.radians(angle_deg)
    x, y = r * np.cos(a), r * np.sin(a)
    ax.plot([x], [y], marker="o", color=color, markersize=9, zorder=7)
    ax.annotate(text, xy=(x, y), xytext=tpos, fontsize=figstyle.NOTE * SC, color=color,
                fontweight="bold" if bold else "normal", ha="left",
                va="center",
                arrowprops=dict(color=color, linewidth=1.2,
                                 arrowstyle="-|>", mutation_scale=10,
                                 shrinkB=6))


tag(-35, R_ISS, "ISS \u2014 408 km", "#1a7a6e", (3.1, -0.5))
tag(135, R_X, "1.5\u00d7 R\u2295 \u2014 3,185 km\ninside inner belt",
    "#d62728", (-4.35, 4.6), bold=True)
tag(45, R_GPS, "GPS \u2014 20,200 km\nsafe slot", "#1a9850", (3.45, 4.55),
    bold=True)
tag(-20, R_GEO, "GEO \u2014 35,786 km", "#7b2fbe", (6.35, -2.85), bold=True)

ax.text(0, -2.62, "Inner belt", fontsize=figstyle.NOTE * SC, color="#7a4a1e", ha="center",
        va="center")
ax.text(0, -4.45, "Outer belt", fontsize=figstyle.NOTE * SC, color="#7a4a1e", ha="center",
        va="center")

fig.savefig(OUT, dpi=100)
print("saved", OUT)
