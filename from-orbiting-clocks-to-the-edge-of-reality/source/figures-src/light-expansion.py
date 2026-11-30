"""Reproduce images/figures/light-expansion.png: log light-travel bars + dots.

LEFT (bars): x = log10(t_minutes), COMPUTED from book-data constants:
  Moon 1.28 s, Sun 8.3 min, Neptune 4.2 h, Voyager 1 24 h (one light-day).
  Values are mission/book data (named constants); only the log10 is computed.
RIGHT (schematic dots): 4x8 blue grid; bottom row has RED dots at columns
  0 and 4 exactly as in the original (reason unknown — flagged for review).
Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/light-expansion.png when run from the repo.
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
from matplotlib.gridspec import GridSpec

OUT = (Path(__file__).parent.parent / "images" / "figures" /
       "light-expansion.png")

# Book/mission data: light-travel times in minutes (Ch9/Ch10).
T_MIN = {
    "Moon": 1.28 / 60.0,  # 384,400 km / c
    "Sun": 8.3,  # 1 AU
    "Neptune": 4.2 * 60.0,  # ~30 AU
    "Voyager 1": 24.0 * 60.0,  # one light-day (book: Nov 2026 milestone)
}
LABELS = {"Moon": "", "Sun": "8.3 min", "Neptune": "4.2 h",
          "Voyager 1": "24 h"}
NAMES = ["Moon", "Sun", "Neptune", "Voyager 1"]

fig = plt.figure(figsize=(14.10, 6.01), dpi=100)
SC = figstyle.scale(1410)
gs = GridSpec(1, 2, width_ratios=[1.15, 1.0], wspace=0.30)

ax = fig.add_subplot(gs[0])
# Top-to-bottom order matches the original (Moon first); the Moon's true
# log value is negative (off-scale), so it gets a sliver-width floor like
# the original shows.
order = NAMES[::-1]
xs = np.array([max(np.log10(T_MIN[n]), 0.03) for n in order])
ys = np.arange(len(order))
ax.barh(ys, xs, height=0.55, color="#2563eb")
for i, n in enumerate(order):
    if LABELS[n]:
        ax.text(0.06, ys[i], LABELS[n], fontsize=figstyle.NOTE * SC, color="white",
                fontweight="bold", va="center", ha="left")
ax.text(0.15, ys[order.index("Moon")], "1.3 s", fontsize=figstyle.NOTE * SC,
        color="black", va="center", ha="left")
ax.set_yticks(ys)
ax.set_yticklabels(order, fontsize=figstyle.TICK * SC)
ax.set_xlim(0, 3.4)
ax.set_xlabel("Light-travel time (log10 of minutes)", fontsize=figstyle.LABEL * SC)
ax.tick_params(axis="x", labelsize=figstyle.TICK * SC)
ax.set_title("How long light takes to reach us", fontsize=figstyle.TITLE * SC, pad=8)
ax.grid(True, axis="x", color="#e5e5e5", linewidth=0.8)
ax.set_axisbelow(True)

bx = fig.add_subplot(gs[1])
bx.set_xlim(0, 10)
bx.set_ylim(0, 10)
bx.axis("off")
bx.set_title("Expansion: new space between galaxies", fontsize=figstyle.TITLE * SC, pad=8)
# Two grids side by side, same 8x4 count and dot size. "Later" is spaced
# 1.6x wider; the same two galaxies (red, columns 0 and 4) sit farther
# apart there, so the growing gap IS the point of the figure.
then_x = 0.4 + np.arange(8) * 0.44
later_x = 4.8 + np.arange(8) * 0.70
rows = np.array([8.2, 6.4, 4.6, 2.8])
RED = "#d62728"
BLUE = "#2563eb"
for x in then_x:
    bx.plot(np.full_like(rows, x), rows, marker="o", color=BLUE,
            markersize=11, linestyle="none")
for x in later_x:
    bx.plot(np.full_like(rows, x), rows, marker="o", color=BLUE,
            markersize=11, linestyle="none")
for x in (then_x[0], then_x[4], later_x[0], later_x[4]):
    bx.plot(x, rows[3], marker="o", color=RED, markersize=11, linestyle="none",
            zorder=4)
bx.text(2.14, 9.35, "Then", fontsize=figstyle.NOTE * SC, ha="center")
bx.text(7.25, 9.35, "Later: more units,\nsame-size dots",
        fontsize=figstyle.NOTE * SC, ha="center", va="top")
bx.text(1.28, 1.2, "two marked galaxies", fontsize=figstyle.NOTE * SC,
        color=RED, ha="center", va="top")
bx.text(6.2, 1.2, "same two galaxies,\nfarther apart", fontsize=figstyle.NOTE * SC,
        color=RED, ha="center", va="top")
bx.text(5.0, 0.1, "Galaxies stay the same size;\nnew space appears between "
        "them", fontsize=figstyle.NOTE * SC, color="#4a5a6a", ha="center",
        va="top")

fig.savefig(OUT, dpi=100)
print("saved", OUT)
