"""Reproduce images/figures/chirp.png: a gravitational-wave chirp.

Frequency and amplitude both rise toward merger; computed in-script as a
sine with cubic phase and growing envelope (illustrative shape, not a
template). Deterministic: no randomness.

Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/chirp.png when run from the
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

OUT = Path(__file__).parent.parent / "images" / "figures" / "chirp.png"

t = np.linspace(0.0, 1.0, 2000)
phase = 2 * np.pi * (6 * t + 22 * t ** 3)
y = (0.25 + 0.75 * t) * np.sin(phase)

DPI = 150
fig, ax = plt.subplots(figsize=(7.0, 4.2), dpi=DPI)
W_PX = int(7.0 * DPI)
sc = figstyle.apply(ax, W_PX, title="A chirp: rising frequency, rising amplitude",
                    xlabel="time toward merger", ylabel="strain")
ax.plot(t, y, linewidth=1.4)
ax.set_xlim(0, 1)
ax.text(0.97, 0.75, "merger", ha="right", fontsize=figstyle.NOTE * sc)
ax.set_yticks([])
fig.tight_layout()
fig.savefig(OUT)
print(f"wrote {OUT}")
