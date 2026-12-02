"""Reproduce images/figures/energy-ladder.png: everyday energies, log scale.

Values computed in-script from the chapter's formulas: climber stride
(mgh), paddle wheel (4184 J), car (mv^2/2), a day of food (2500 kcal),
a lightning bolt (stipulated 1e9 J). Deterministic: no randomness.

Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/energy-ladder.png when run from the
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

OUT = Path(__file__).parent.parent / "images" / "figures" / "energy-ladder.png"

items = [
    ("climber's stride", 70.0 * 9.81 * 1.0),
    ("paddle wheel", 4184.0),
    ("car at speed", 0.5 * 1000.0 * 30.0 ** 2),
    ("a day of food", 2500.0 * 4184.0),
    ("lightning bolt", 1e9),
]

DPI = 150
fig, ax = plt.subplots(figsize=(7.0, 4.5), dpi=DPI)
W_PX = int(7.0 * DPI)
sc = figstyle.apply(ax, W_PX, title="Everyday energies (joules, log scale)",
                    xlabel="joules")
y = np.arange(len(items))
ax.barh(y, [e for _, e in items])
ax.set_yticks(y)
ax.set_yticklabels([t for t, _ in items], fontsize=figstyle.NOTE * sc)
ax.set_xscale("log")
for i, (_, e) in enumerate(items):
    ax.text(e * 1.15, i, f"{e:.2g} J", va="center", fontsize=figstyle.NOTE * sc)
fig.tight_layout()
fig.savefig(OUT)
print(f"wrote {OUT}")
