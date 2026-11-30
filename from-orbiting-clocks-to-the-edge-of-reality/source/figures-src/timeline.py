"""Reproduce images/figures/timeline.png: Newton-to-black-hole-photo timeline.

The spacing is explicitly NOT to scale (says so in the title): eight
evenly spaced events with the book's years and labels (named constants).
Tick heights alternate tall/short as in the original.
Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/timeline.png when run from the repo.
"""
import os
import sys
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figstyle
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).parent.parent / "images" / "figures" / "timeline.png"

# (year, label) from the book's Ch1 storyline, left to right.
EVENTS = [
    (1687, "Newton:\nabsolute\nspace & time"),
    (1865, "Maxwell:\nlight is an\nEM wave"),
    (1887, "Michelson-\nMorley:\nno aether"),
    (1905, "Einstein:\nspecial\nrelativity"),
    (1915, "General\nrelativity"),
    (1919, "Eclipse:\nstarlight\nbends"),
    (2015, "LIGO:\ngravitational\nwaves"),
    (2019, "M87*:\nfirst black\nhole photo"),
]
TALL = [False, True, False, True, False, True, False, True]

fig, ax = plt.subplots(figsize=(14.20, 5.00), dpi=100)
SC = figstyle.scale(1420)
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis("off")
ax.set_title("How we got here: three centuries from Newton to a photograph "
             "of a black hole (not to scale)", fontsize=figstyle.TITLE * SC,
             pad=12)

xs = [4 + i * (92 / (len(EVENTS) - 1)) for i in range(len(EVENTS))]
ax.plot([xs[0], xs[-1]], [30, 30], color="#2563eb", linewidth=3, zorder=2)
for (year, label), x, tall in zip(EVENTS, xs, TALL):
    top = 78 if tall else 58
    ax.plot([x, x], [30, top], color="#9aa5b1", linewidth=2)
    ax.plot([x], [30], marker="o", color="#d62728", markersize=11, zorder=5)
    ax.text(x, top + 3, label, fontsize=figstyle.NOTE * SC, ha="center", va="bottom")
    ax.text(x, 16, str(year), fontsize=figstyle.LABEL * SC, fontweight="bold", ha="center",
            va="center")

fig.savefig(OUT, dpi=100)
print("saved", OUT)
