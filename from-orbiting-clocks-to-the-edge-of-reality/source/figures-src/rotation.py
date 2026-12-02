"""Reproduce images/figures/rotation.png: galaxy rotation curves.

Flat observed speed vs the Keplerian decline expected from shining matter
alone (computed in-script; illustrative shapes). Deterministic.

Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/rotation.png when run from the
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

OUT = Path(__file__).parent.parent / "images" / "figures" / "rotation.png"

r = np.linspace(0.5, 24.0, 400)  # kpc
v_flat = np.where(r < 8.0, 220.0 * r / 8.0, 220.0)
v_kep = np.where(r < 8.0, 220.0 * r / 8.0, 220.0 * np.sqrt(8.0 / r))

DPI = 150
fig, ax = plt.subplots(figsize=(7.0, 4.5), dpi=DPI)
W_PX = int(7.0 * DPI)
sc = figstyle.apply(ax, W_PX, title="The spin that will not slow",
                    xlabel="distance from centre (kpc)",
                    ylabel="orbital speed (km/s)")
ax.plot(r, v_flat, linewidth=2.0, label="observed (flat)")
ax.plot(r, v_kep, linewidth=2.0, linestyle="--", label="shining matter only")
ax.legend(fontsize=figstyle.LEGEND * sc, loc="lower right")
fig.tight_layout()
fig.savefig(OUT)
print(f"wrote {OUT}")
