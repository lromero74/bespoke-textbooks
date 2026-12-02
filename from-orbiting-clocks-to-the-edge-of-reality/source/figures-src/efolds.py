"""Reproduce images/figures/efolds.png: growth factor vs e-folds.

factor = e^N computed in-script; marker at N = 60. Deterministic.

Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/efolds.png when run from the
repo (figures-src/ layout); locally it renders into images/figures/ for review.
"""
import os
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figstyle

OUT = Path(__file__).parent.parent / "images" / "figures" / "efolds.png"

N = np.linspace(0, 65, 400)
factor = np.exp(N)

DPI = 150
fig, ax = plt.subplots(figsize=(7.0, 4.5), dpi=DPI)
W_PX = int(7.0 * DPI)
sc = figstyle.apply(ax, W_PX, title="Sixty doublings reach past 10^26",
                    xlabel="e-folds N", ylabel="growth factor e^N")
ax.semilogy(N, factor, linewidth=2.0)
ax.plot(60, np.exp(60), marker="o", markersize=8)
ax.text(60, np.exp(60) * 8, "N = 60\n~10^26", ha="center",
        fontsize=figstyle.NOTE * sc)
fig.tight_layout()
fig.savefig(OUT)
print(f"wrote {OUT}")
