"""Reproduce images/figures/bits.png: Shannon's binary entropy curve.

H(p) = -p log2 p - (1-p) log2 (1-p) computed in-script; peaks at 1 bit
for a fair coin. Deterministic: no randomness.

Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/bits.png when run from the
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

OUT = Path(__file__).parent.parent / "images" / "figures" / "bits.png"

p = np.linspace(0.001, 0.999, 500)
h = -p * np.log2(p) - (1 - p) * np.log2(1 - p)

DPI = 150
fig, ax = plt.subplots(figsize=(6.0, 4.5), dpi=DPI)
W_PX = int(6.0 * DPI)
sc = figstyle.apply(ax, W_PX, title="Surprise, measured",
                    xlabel="coin bias p (heads)",
                    ylabel="information per flip (bits)")
ax.plot(p, h, linewidth=2.0)
ax.plot(0.5, 1.0, marker="o", markersize=8)
ax.text(0.5, 1.04, "fair coin: 1 bit", ha="center",
        fontsize=figstyle.NOTE * sc)
ax.set_xlim(0, 1)
ax.set_ylim(0, 1.1)
fig.tight_layout()
fig.savefig(OUT)
print(f"wrote {OUT}")
