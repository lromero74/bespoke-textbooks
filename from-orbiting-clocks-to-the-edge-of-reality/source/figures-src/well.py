"""Reproduce images/figures/well.png: gravity-well cross-section (schematic).

The funnel shape is ILLUSTRATIVE (the book gives no well-shape formula);
drawn as a Lorentzian dip, clipped at the canvas bottom like the original.
Labels, arrows and the light-blue fill match the original.
Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/well.png when run from the repo.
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

OUT = Path(__file__).parent.parent / "images" / "figures" / "well.png"

fig, ax = plt.subplots(figsize=(14.20, 5.81), dpi=100)
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis("off")
ax.set_title("A gravity well: mass dips spacetime, and clocks run slower "
             "deeper in", fontsize=figstyle.TITLE * figstyle.scale(1420), pad=10)

x = np.linspace(0, 100, 1200)
y = 100 - 115.0 / (1.0 + ((x - 50.0) / 11.0) ** 2)
# Fill only where the funnel is above the canvas floor; the line itself
# is drawn unclipped so it exits through the bottom edge (a V, no floor).
ax.fill_between(x, 0.0, np.clip(y, 0.0, 100.0), where=(y > 0.0),
                color="#e8f1fc", zorder=1)
ax.plot(x, y, color="#2563eb", linewidth=2.5, zorder=3)

ax.annotate("Far away:\nclocks tick fastest", xy=(66, 63), xytext=(52, 90),
            fontsize=figstyle.NOTE * figstyle.scale(1420), ha="left", va="top",
            arrowprops=dict(color="black", linewidth=1.2, arrowstyle="-|>",
                             mutation_scale=11, shrinkB=4))
ax.annotate("Deep in the well:\nclocks tick slowest", xy=(33, 47),
            xytext=(8, 20), fontsize=figstyle.NOTE * figstyle.scale(1420), ha="left", va="top",
            arrowprops=dict(color="black", linewidth=1.2, arrowstyle="-|>",
                             mutation_scale=11, shrinkB=4))
ax.text(50, 5, "Earth", fontsize=figstyle.NOTE * figstyle.scale(1420), color="#d62728", ha="center",
        va="center", zorder=4)

fig.savefig(OUT, dpi=100)
print("saved", OUT)
