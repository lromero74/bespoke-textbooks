"""Reproduce images/figures/light-clock.png: light-clock at rest vs moving.

Schematic (no numbers): two black mirrors, blue light path with endpoint
dots, blue side labels, black bottom captions. Geometry chosen to match the
original's proportions; the zigzag is longer than the straight path by
construction (the point of the figure).
Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/light-clock.png when run from the repo.
"""
import os
import sys
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figstyle
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).parent.parent / "images" / "figures" / "light-clock.png"

fig, (ax, bx) = plt.subplots(1, 2, figsize=(12.27, 5.39), dpi=100)
SC = figstyle.scale(1227)

fig.subplots_adjust(left=0.03, right=0.97, wspace=0.10)
for a in (ax, bx):
    a.set_xlim(0, 100)
    a.set_ylim(2, 100)
    a.set_aspect("equal")
    a.axis("off")


def clock(a, path_x, title, side_text, caption):
    a.plot([8, 92], [78, 78], color="black", linewidth=3)
    a.plot([8, 92], [22, 22], color="black", linewidth=3)
    a.plot(path_x, [22, 78, 22][:len(path_x)], color="#2563eb", linewidth=3)
    for x, y in zip(path_x, [22, 78, 22]):
        a.plot([x], [y], marker="o", color="#2563eb", markersize=9, zorder=5)
    a.text(50, 95, title, fontsize=figstyle.TITLE * SC, ha="center",
           va="center")
    a.text(84, 50, side_text, fontsize=figstyle.NOTE * SC, color="#2563eb",
           ha="left", va="center")
    a.text(50, 8, caption, fontsize=figstyle.LABEL * SC, ha="center",
           va="center")


clock(ax, [50, 50, 50], "Clock at rest", "light goes\nstraight up\nand down",
      "One tick: short path")
clock(bx, [15, 50, 85], "Clock moving \u2192", "light takes a\nlonger zigzag",
      "One tick: longer path = slower tick")

fig.savefig(OUT, dpi=100)
print("saved", OUT)
