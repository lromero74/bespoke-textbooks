"""Reproduce images/figures/budget.png: the cosmic budget pie chart.

5% ordinary matter, 27% dark matter, 68% dark energy (the book's rounded
shares). Deterministic: no randomness.

Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/budget.png when run from the
repo (figures-src/ layout); locally it renders into images/figures/ for review.
"""
import os
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figstyle

OUT = Path(__file__).parent.parent / "images" / "figures" / "budget.png"

DPI = 150
fig, ax = plt.subplots(figsize=(5.5, 5.5), dpi=DPI)
W_PX = int(5.5 * DPI)
sc = figstyle.scale(W_PX)
ax.set_title("The cosmic budget", fontsize=figstyle.TITLE * sc)
ax.pie([5, 27, 68], labels=["ordinary matter 5%", "dark matter 27%",
                            "dark energy 68%"],
       colors=["#4a90d9", "#7b6fd0", "#d08040"],
       textprops={"fontsize": figstyle.NOTE * sc}, startangle=90)
fig.tight_layout()
fig.savefig(OUT)
print(f"wrote {OUT}")
