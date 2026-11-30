"""Reproduce images/figures/spacetime.png: two-"nows" spacetime diagram.

All geometry COMPUTED from the book's numbers (Ch5):
  you at rest: worldline x = 0
  traveler at 0.6c: worldline x = 0.6*t
  light cone: x = +/-t  (units: light-seconds vs seconds, slope 1)
  your "now": t = 2.0 through B(0, 2)
  traveler's "now": slope 0.6 through A(1.2, 2.0), i.e. t = 0.6x + 1.28,
    which meets your worldline at C(0, 1.28) — computed, not typed
  shaded wedge: {(x,t): 0 < x < t}, between your worldline and the cone.
A, B, C dots + letters, "now" lines, and caption boxes match the original.
Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/spacetime.png when run from the repo.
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
from matplotlib.patches import Polygon

OUT = Path(__file__).parent.parent / "images" / "figures" / "spacetime.png"

V = 0.6  # traveler speed as a fraction of c (book Ch5)
T_NOW = 2.0  # your "now"
AX = V * T_NOW  # A = (1.2, 2.0) on the traveler's worldline
T_C = T_NOW - V * AX  # traveler's "now" meets x=0 at C: t = 1.28
print(f"A=({AX}, {T_NOW}) C=(0, {T_C})")

XMIN, XMAX, TMIN, TMAX = -0.5, 3.0, -0.2, 3.2

fig, ax = plt.subplots(figsize=(15.0, 11.25), dpi=100)
SC = figstyle.scale(1500)
ax.set_xlim(XMIN, XMAX)
ax.set_ylim(TMIN, TMAX)
ax.set_aspect("equal")
ax.tick_params(labelsize=figstyle.TICK * SC)
ax.set_xlabel("space  \u2192  x (light-seconds)", fontsize=figstyle.LABEL * SC)
ax.set_ylabel("time  \u2191  ct (seconds)", fontsize=figstyle.LABEL * SC)
ax.set_title('A spacetime diagram: two \u201cnows\u201d on one map',
             fontsize=figstyle.TITLE * SC)
ax.grid(True, color="#e5e5e5", linewidth=0.8)
ax.set_axisbelow(True)

BLUE, RED = "#1f77b4", "#d62728"
ax.add_patch(Polygon([[0, 0], [XMAX, XMAX], [XMAX, TMAX], [0, TMAX]],
                     closed=True, facecolor="#fdf0dc", edgecolor="none",
                     zorder=1))

t = np.linspace(TMIN, TMAX, 400)
ax.plot(V * t, t, color=RED, linewidth=2.5, zorder=4)  # traveler
ax.plot(np.zeros_like(t), t, color=BLUE, linewidth=2.5, zorder=4)  # you
xx = np.linspace(XMIN, XMAX, 400)
ax.plot(xx, xx, color="#e69f00", linewidth=2.5, zorder=3)  # cone x=t
ax.plot(xx, -xx, color="#e69f00", linewidth=2.5, zorder=3)  # cone x=-t

ax.text(0.06, 3.10, "you, at rest", color=BLUE, fontsize=figstyle.NOTE * SC,
        fontweight="bold", ha="left", va="center")
ax.text(1.05, 3.10, "traveler at 0.6c", color=RED, fontsize=figstyle.NOTE * SC,
        fontweight="bold", ha="center", va="center")

ax.plot([XMIN + 0.1, 2.75], [T_NOW, T_NOW], color=BLUE, linewidth=1.8,
        linestyle="--", zorder=3)
ax.text(2.95, 2.10, 'your \u201cnow\u201d', color=BLUE, fontsize=figstyle.NOTE * SC, ha="right",
        va="center")
xx2 = np.linspace(XMIN + 0.1, 2.2, 200)
ax.plot(xx2, V * (xx2 - AX) + T_NOW, color=RED, linewidth=1.8,
        linestyle="--", zorder=3)
ax.text(2.2, 2.8, 'traveler\u2019s \u201cnow\u201d', color=RED, fontsize=figstyle.NOTE * SC,
        ha="center", va="center")
ax.text(0.15, 2.55, "future light cone", color="#7f7200", fontsize=figstyle.NOTE * SC,
        ha="left", va="center")

for (x, tt, lab, dx, dy) in [(AX, T_NOW, "A", 0.09, 0.09),
                             (0.0, T_NOW, "B", 0.10, 0.09),
                             (0.0, T_C, "C", 0.11, 0.06)]:
    ax.plot([x], [tt], marker="o", color="black", markersize=8, zorder=6)
    ax.text(x + dx, tt + dy, lab, fontsize=17 * SC, fontweight="bold", ha="left",
            va="bottom")

ax.text(2.30, 1.83, "A and B: same time for you", fontsize=figstyle.NOTE * SC, ha="center",
        va="center",
        bbox=dict(facecolor="white", edgecolor="#888888", boxstyle="round,"
                  "pad=0.5"))
ax.text(0.98, 0.40, "A and C: same time\nfor the traveler", fontsize=figstyle.NOTE * SC,
        ha="center", va="center",
        bbox=dict(facecolor="white", edgecolor="#888888", boxstyle="round,"
                  "pad=0.5"))

fig.tight_layout()
fig.savefig(OUT, dpi=100)
print("saved", OUT)
