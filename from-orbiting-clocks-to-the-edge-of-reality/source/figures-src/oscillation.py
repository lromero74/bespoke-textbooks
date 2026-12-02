"""Reproduce images/figures/oscillation.png: neutrino flavour swing.

Survival probability P = 1 - 0.86 sin^2(x) with x growing with distance
over energy (illustrative mixing; the swing is the point). Deterministic.

Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/oscillation.png when run from the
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

OUT = Path(__file__).parent.parent / "images" / "figures" / "oscillation.png"

x = np.linspace(0.0, 3 * np.pi, 600)
p = 1.0 - 0.86 * np.sin(x) ** 2

DPI = 150
fig, ax = plt.subplots(figsize=(7.0, 4.2), dpi=DPI)
W_PX = int(7.0 * DPI)
sc = figstyle.apply(ax, W_PX, title="The flavour swing",
                    xlabel="distance travelled / energy",
                    ylabel="electron-neutrino survival")
ax.plot(x, p, linewidth=2.0)
ax.set_xlim(0, 3 * np.pi)
ax.set_ylim(0, 1.05)
fig.tight_layout()
fig.savefig(OUT)
print(f"wrote {OUT}")
