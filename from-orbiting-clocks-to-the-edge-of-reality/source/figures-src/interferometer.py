"""Reproduce images/figures/interferometer.png: Michelson interferometer, top view.

Layout (checked against the textbook description: split into two beams at
right angles, reflected back, recombined):
  source (left) -> 45-degree half-silvered beam splitter (center "/")
  transmitted arm -> right to mirror M1 (vertical), back again
  reflected arm -> up to mirror M2 (horizontal), back again
  recombined output -> down to the detector, where fringes are watched
Both arms have the same length L. A difference in travel time (e.g. an
aether wind) would shift the fringes; none was ever seen.

Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/interferometer.png when run from the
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

OUT = Path(__file__).parent.parent / "images" / "figures" / "interferometer.png"

DPI = 150
fig, ax = plt.subplots(figsize=(7.5, 6.5), dpi=DPI)
ax.set_aspect("equal")
ax.axis("off")
ax.set_xlim(-5.2, 5.2)
ax.set_ylim(-4.6, 5.4)

W_PX = int(7.5 * DPI)
sc = figstyle.scale(W_PX)
ax.set_title("Michelson interferometer (top view)", fontsize=figstyle.TITLE * sc)

BEAM = "#1a5fb4"
INK = "black"

# Source (left)
ax.add_patch(Rectangle((-4.9, -0.4), 1.2, 0.8, fill=True, facecolor="#dfe8f3",
                       edgecolor=INK, linewidth=1.4))
ax.text(-4.3, 0, "Source", ha="center", va="center", fontsize=figstyle.NOTE * sc)

# Beam splitter: "/" diagonal (reflects a rightward ray upward)
ax.plot([-0.7, 0.7], [-0.7, 0.7], color=INK, linewidth=2.5)
ax.text(0.9, -0.9, "Beam splitter\n(half-silvered, 45°)", ha="left", va="top",
        fontsize=figstyle.NOTE * sc)

# Mirrors: M1 vertical (right arm), M2 horizontal (up arm)
ax.plot([4, 4], [-0.5, 0.5], color=INK, linewidth=2.5)
ax.text(4, 0.75, "Mirror M1", ha="center", va="bottom", fontsize=figstyle.NOTE * sc)
ax.plot([-0.5, 0.5], [4, 4], color=INK, linewidth=2.5)
ax.text(0.65, 4, "Mirror M2", ha="left", va="center", fontsize=figstyle.NOTE * sc)


def beam(x0, y0, x1, y1, dx=0.0, dy=0.0, style="-|>", mw=1.6):
    ax.add_patch(FancyArrowPatch((x0 + dx, y0 + dy), (x1 + dx, y1 + dy),
                                 arrowstyle=style, mutation_scale=12,
                                 color=BEAM, linewidth=mw, shrinkA=0, shrinkB=3))


# Source -> splitter
beam(-3.7, 0, -0.75, 0)
# Right arm: out and back (offset to show both directions)
beam(0.0, 0, 3.95, 0, dy=0.09)
beam(3.95, 0, 0.0, 0, dy=-0.09)
# Up arm: out and back
beam(0, 0.0, 0, 3.95, dx=0.09)
beam(0, 3.95, 0, 0.0, dx=-0.09)
# Recombined output -> detector (single direction)
beam(0, -0.75, 0, -2.9)

# Equal-arm brackets (both clear of the beams they measure)
ax.annotate("", xy=(0.4, 1.5), xytext=(3.8, 1.5),
            arrowprops=dict(arrowstyle="<|-|>", color=INK, linewidth=1.2))
ax.text(2.1, 1.7, "length L", ha="center", va="bottom", fontsize=figstyle.NOTE * sc)
ax.annotate("", xy=(-1.3, 0.4), xytext=(-1.3, 3.6),
            arrowprops=dict(arrowstyle="<|-|>", color=INK, linewidth=1.2))
ax.text(-1.55, 2.0, "length L", ha="right", va="center", fontsize=figstyle.NOTE * sc)

# Detector with fringe arcs
ax.add_patch(Rectangle((-1.1, -3.9), 2.2, 1.0, fill=True, facecolor="#e6f2e6",
                       edgecolor="#1e7b34", linewidth=1.4))
for r in (0.25, 0.45, 0.65):
    ax.add_patch(plt.Circle((0, -3.4), r, fill=False, color=INK, linewidth=1.0))
ax.text(0, -4.15, "Detector: interference fringes", ha="center", va="top",
        fontsize=figstyle.NOTE * sc)

ax.text(0, -4.9, "Equal arms mean equal travel times; an aether wind would shift the fringes.",
        ha="center", va="top", fontsize=figstyle.LEGEND * sc)

fig.tight_layout()
fig.savefig(OUT)
print(f"wrote {OUT}")
