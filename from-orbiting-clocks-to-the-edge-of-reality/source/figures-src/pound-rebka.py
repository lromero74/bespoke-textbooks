"""Reproduce images/figures/pound-rebka.png: the Pound-Rebka tower, cross-section.

Function (checked against the chapter text): a gamma-ray source sits in the
basement; the detector sits 22.5 m above it. Gamma rays climb UP the tower
against gravity, losing energy (gravitational redshift); the detector can
only absorb them because it is moved to compensate. The arrow must point
up, from source (bottom) to detector (top).

Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/pound-rebka.png when run from the
repo (figures-src/ layout); locally it renders into images/figures/ for review.
"""
import os
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figstyle

OUT = Path(__file__).parent.parent / "images" / "figures" / "pound-rebka.png"

DPI = 150
fig, ax = plt.subplots(figsize=(6.0, 8.0), dpi=DPI)
ax.set_aspect("equal")
ax.axis("off")
ax.set_xlim(-3.4, 3.4)
ax.set_ylim(-0.8, 7.6)

W_PX = int(5.0 * DPI)
sc = figstyle.scale(W_PX)
ax.set_title("Pound and Rebka's tower", fontsize=figstyle.TITLE * sc)

INK = "black"
BEAM = "#1a5fb4"

# Tower walls and floors
ax.plot([-1.5, -1.5], [0, 6.6], color=INK, linewidth=2.0)
ax.plot([1.5, 1.5], [0, 6.6], color=INK, linewidth=2.0)
ax.plot([-1.9, 1.9], [0, 0], color=INK, linewidth=2.0)
ax.plot([-1.9, 1.9], [6.6, 6.6], color=INK, linewidth=2.0)
ax.text(-1.85, 3.3, "tower\nwalls", ha="center", va="center",
        fontsize=figstyle.NOTE * sc)

# Source (basement) and detector (top)
ax.add_patch(Rectangle((-1.0, 0.35), 2.0, 0.9, fill=True, facecolor="#dfe8f3",
                       edgecolor=INK, linewidth=1.4))
ax.text(0, 0.8, "Gamma source\n(basement)", ha="center", va="center",
        fontsize=figstyle.NOTE * sc)
ax.add_patch(Rectangle((-1.0, 5.35), 2.0, 0.9, fill=True, facecolor="#e6f2e6",
                       edgecolor="#1e7b34", linewidth=1.4))
ax.text(0, 5.8, "Detector\n(top)", ha="center", va="center",
        fontsize=figstyle.NOTE * sc)

# Climbing gamma rays (UPWARD arrow — the whole point of the experiment)
ax.add_patch(FancyArrowPatch((0, 1.35), (0, 5.25), arrowstyle="-|>",
                             mutation_scale=16, color=BEAM, linewidth=2.0,
                             shrinkA=0, shrinkB=0))
ax.text(0.35, 3.3, "gamma rays\nclimb up", ha="left", va="center", color=BEAM,
        fontsize=figstyle.NOTE * sc)

# Height bracket
ax.annotate("", xy=(2.3, 0.8), xytext=(2.3, 5.8),
            arrowprops=dict(arrowstyle="<|-|>", color=INK, linewidth=1.2))
ax.text(2.55, 3.3, "22.5 m", ha="left", va="center", fontsize=figstyle.NOTE * sc)

ax.text(0, -0.35, "Climbing against gravity, the gamma rays lose energy (redshift).",
        ha="center", va="top", fontsize=figstyle.LEGEND * sc)

fig.tight_layout()
fig.savefig(OUT)
print(f"wrote {OUT}")
