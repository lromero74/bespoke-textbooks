"""Reproduce images/figures/coin-microstates.png (name TBD by author).

Number of microstates C(100,k) with exactly k heads in 100 fair coin
flips, COMPUTED exactly with math.comb (integers, no rounding).
Markers: 1 microstate at 0 and 100 heads; C(100,50) = 100,891,344,545,
... (printed exactly) at 50 heads; total outcomes 2^100. Log y axis.
Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/coin-microstates.png when run
from the repo.
"""
from pathlib import Path
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).parent.parent / "images" / "figures" \
    / "coin-microstates.png"

N = 100
ks = np.arange(N + 1)
counts = np.array([math.comb(N, int(k)) for k in ks], dtype=float)
C50 = math.comb(N, 50)
TOT = 2 ** N
print(f"C(100,50)={C50} 2^100={TOT}")

fig, ax = plt.subplots(figsize=(14.19, 5.81), dpi=100)
ax.semilogy(ks, counts, color="#1f77b4", linewidth=2.5)
ax.set_xlim(0, 100)
ax.set_ylim(0.8, 2e30)
ax.set_xlabel("Number of heads in 100 flips", fontsize=13)
ax.set_ylabel("Microstates (log scale)", fontsize=13)
ax.set_title("Why 50/50 dominates: one way to get 0 heads, "
             "10^29 ways to get 50", fontsize=15)
ax.grid(True, which="both", color="#e5e5e5", linewidth=0.8)
ax.set_axisbelow(True)
for k in (0, 50, 100):
    v = math.comb(N, k)
    ax.plot([k], [v], marker="o", color="black", markersize=8, zorder=5)
ax.text(8, 30.0, "1 microstate\n(all tails)", fontsize=12, ha="left",
        va="center")
ax.text(92, 30.0, "1 microstate\n(all heads)", fontsize=12, ha="right",
        va="center")
ax.text(50, C50 * 0.06,
        f"C(100,50) = {C50:.3e}\n(total outcomes 2^100 = {TOT:.2e})",
        fontsize=12, ha="center", va="top")

fig.tight_layout()
fig.savefig(OUT, dpi=100)
print("saved", OUT)
