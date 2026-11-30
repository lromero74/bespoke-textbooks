"""Reproduce images/figures/pair.png: pair production / annihilation.

Schematic Feynman-style diagrams (no numbers): straight arrows in and
out of a red vertex dot, with the book's labels. The 1.022 MeV threshold
is the book's value (2 x 511 keV electron rest energy, Ch14). Two
equal-aspect panels so arrow angles are not distorted.
Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/pair.png when run from the repo.
"""
import os
import sys
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figstyle
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

OUT = Path(__file__).parent.parent / "images" / "figures" / "pair.png"

ORANGE, BLUE, GREEN, RED = "#c56a00", "#2563eb", "#1a9850", "#d62728"

fig, (ax, bx) = plt.subplots(1, 2, figsize=(14.20, 5.00), dpi=100)
SC = figstyle.scale(1420)
fig.subplots_adjust(left=0.04, right=0.98, wspace=0.12)
for a in (ax, bx):
    a.set_xlim(-6, 56)
    a.set_ylim(18, 98)
    a.set_aspect("equal")
    a.axis("off")


def arrow(a, p0, p1, color):
    a.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=14,
                                linewidth=2.5, color=color, shrinkA=0,
                                shrinkB=7))


def vertex(a, x, y):
    a.plot([x], [y], marker="o", color=RED, markersize=13, zorder=5)


# ---- left: pair production ----
ax.text(25, 93, "Pair production: light becomes matter", fontsize=figstyle.TITLE * SC,
        ha="center", va="center")
ax.text(25, 86, "two photons, \u2265 1.022 MeV between them", fontsize=figstyle.NOTE * SC,
        color="#4a5a6a", ha="center", va="center")
arrow(ax, (4, 70), (21, 54), ORANGE)
arrow(ax, (4, 32), (21, 48), ORANGE)
vertex(ax, 25, 51)
arrow(ax, (29, 54), (48, 70), BLUE)
arrow(ax, (29, 48), (48, 32), GREEN)
ax.text(-4, 80, "\u03b3  photon", fontsize=figstyle.NOTE * SC, color="#8B4512", ha="left",
        va="center")
ax.text(-4, 24, "\u03b3  photon", fontsize=figstyle.NOTE * SC, color="#8B4512", ha="left",
        va="center")
ax.text(40, 80, "e\u207b  electron", fontsize=figstyle.NOTE * SC, color=BLUE, ha="left",
        va="center")
ax.text(40, 24, "e\u207a  positron", fontsize=figstyle.NOTE * SC, color=GREEN, ha="left",
        va="center")

# ---- right: annihilation (same local geometry) ----
bx.text(25, 93, "Annihilation: matter becomes light", fontsize=figstyle.TITLE * SC,
        ha="center", va="center")
bx.text(25, 86, "the pair meets and vanishes into light", fontsize=figstyle.NOTE * SC,
        color="#4a5a6a", ha="center", va="center")
arrow(bx, (4, 70), (21, 54), BLUE)
arrow(bx, (4, 32), (21, 48), GREEN)
vertex(bx, 25, 51)
arrow(bx, (29, 54), (48, 70), ORANGE)
arrow(bx, (29, 48), (48, 32), ORANGE)
bx.text(-4, 80, "e\u207b  electron", fontsize=figstyle.NOTE * SC, color=BLUE, ha="left",
        va="center")
bx.text(-4, 24, "e\u207a  positron", fontsize=figstyle.NOTE * SC, color=GREEN, ha="left",
        va="center")
bx.text(52, 80, "\u03b3  photon", fontsize=figstyle.NOTE * SC, color="#8B4512", ha="right",
        va="center")
bx.text(52, 24, "\u03b3  photon", fontsize=figstyle.NOTE * SC, color="#8B4512", ha="right",
        va="center")

fig.savefig(OUT, dpi=100)
print("saved", OUT)
