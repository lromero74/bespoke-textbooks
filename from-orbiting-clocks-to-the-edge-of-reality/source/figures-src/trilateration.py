"""Reproduce images/figures/trilateration.png: GPS trilateration diagram.

Three satellites at fixed positions, each with a range circle; the
receiver sits where the circles meet. Deterministic: fixed geometry,
no randomness.

Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/trilateration.png when run from the
repo (figures-src/ layout); locally it renders into images/figures/ for review.
"""
import os
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figstyle

OUT = Path(__file__).parent.parent / "images" / "figures" / "trilateration.png"

# Fixed geometry: receiver at origin, three satellites in range (km).
RECEIVER = (0.0, 0.0)
SATS = [(-14.0, 16.0), (16.0, 13.0), (1.0, -18.0)]

DPI = 150
fig, ax = plt.subplots(figsize=(7.0, 5.5), dpi=DPI)
ax.set_aspect("equal")
ax.set_xlim(-22, 22)
ax.set_ylim(-24, 22)

W_PX = int(7.0 * DPI)
sc = figstyle.apply(ax, W_PX, title="Three range circles meet at the receiver",
                    xlabel="kilometres", ylabel="kilometres")

for i, (sx, sy) in enumerate(SATS, start=1):
    rng = ((sx - RECEIVER[0]) ** 2 + (sy - RECEIVER[1]) ** 2) ** 0.5
    ax.add_patch(Circle((sx, sy), rng, fill=False, linewidth=1.6))
    ax.plot(sx, sy, marker="^", markersize=12)
    ax.text(sx + 0.6, sy + 0.6, f"satellite {i}",
            fontsize=figstyle.NOTE * sc)

ax.plot(*RECEIVER, marker="o", markersize=10)
ax.text(RECEIVER[0] + 0.6, RECEIVER[1] - 1.8, "you are here",
        fontsize=figstyle.NOTE * sc)
fig.tight_layout()
fig.savefig(OUT)
print(f"wrote {OUT}")
