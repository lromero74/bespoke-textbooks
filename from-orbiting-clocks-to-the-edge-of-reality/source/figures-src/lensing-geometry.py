"""Fig 6-7: gravitational lensing geometry (line-art diagram).

House style: matplotlib, light background, readable at 6in wide.
Conceptual only: NO numbers, NO formulas. Bending is visibly exaggerated
(the figure says so). Thin-lens depiction: rays kink at the lens plane.
Dotted lines are the observer's backward projections (apparent positions).
Output: images/figures/lensing-geometry.png (path below) (1500 px wide).
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle
OUT = Path(__file__).resolve().parent.parent / "images" / "figures" / "lensing-geometry.png"

W, H, DPI = 1500, 700, 100

BG = "#ffffff"
RAY = "#2b5d8a"
LENS_FACE = "#d9d9d9"
LENS_EDGE = "#555555"
DOTTED = "#999999"
LABEL_BOX = "#eef4fb"
LABEL_EDGE = "#2b5d8a"

fig, ax = plt.subplots(figsize=(W / DPI, H / DPI), dpi=DPI)
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)

ax.text(W / 2, 648, "A gravitational lens", ha="center", va="center",
        fontsize=30, fontweight="bold")

SRC = (150, 350)        # true source position
LENS = (750, 350)       # lens centre
OBS = (1350, 350)       # observer
UP_BEND = (750, 425)    # where the upper ray kinks (thin-lens plane)
LO_BEND = (750, 275)    # where the lower ray kinks
UP_APP = (150, 510)     # upper apparent position
LO_APP = (150, 190)     # lower apparent position


def kink_ray(p0, pk, p1):
    ax.add_patch(FancyArrowPatch(p0, pk, arrowstyle="-", linewidth=2.5,
                                 color=RAY, shrinkA=14, shrinkB=0))
    ax.add_patch(FancyArrowPatch(pk, p1, arrowstyle="-|>", linewidth=2.5,
                                 color=RAY, mutation_scale=22,
                                 shrinkA=0, shrinkB=14))


def dotted(p0, p1):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-", linewidth=1.8,
                                 color=DOTTED, linestyle=(0, (5, 5)),
                                 shrinkA=14, shrinkB=14))


# The two bent light paths (solid) and the backward projections (dotted).
kink_ray(SRC, UP_BEND, OBS)
kink_ray(SRC, LO_BEND, OBS)
dotted(OBS, UP_APP)
dotted(OBS, LO_APP)

# Lens mass.
ax.add_patch(Circle(LENS, 55, facecolor=LENS_FACE, edgecolor=LENS_EDGE,
                    linewidth=2.5))
ax.text(750, 350, "lens", ha="center", va="center", fontsize=14,
        fontweight="bold")
ax.text(750, 218, "massive lens (a galaxy)", ha="center", va="center",
        fontsize=12, style="italic")

# Source (solid dot) and observer.
ax.plot(*SRC, marker="o", color="#cc9900", markersize=12, zorder=5)
ax.text(150, 308, "true position", ha="center", va="center", fontsize=13)
ax.add_patch(FancyBboxPatch((1300, 318), 100, 64, boxstyle="round,pad=8",
                            facecolor=LABEL_BOX, edgecolor=LABEL_EDGE,
                            linewidth=2))
ax.text(1350, 350, "you", ha="center", va="center", fontsize=14,
        fontweight="bold")

# Apparent positions (open dots where the dotted lines point).
for (x, y) in (UP_APP, LO_APP):
    ax.plot(x, y, marker="o", markerfacecolor="white", markeredgecolor=RAY,
            markersize=11, markeredgewidth=2, zorder=5)
ax.text(150, 552, "apparent position", ha="center", va="center", fontsize=13)
ax.text(150, 148, "apparent position", ha="center", va="center", fontsize=13)

ax.text(750, 60, "angles exaggerated: the real bending is far too small to see",
        ha="center", va="center", fontsize=13, style="italic")

fig.savefig(OUT, dpi=DPI, facecolor=BG)
print("saved", OUT)
