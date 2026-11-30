"""Reproduce images/figures/neutron-proton.png (name TBD by author).

Neutron-to-proton ratio vs time (log axis), COMPUTED:
  freeze-out n/p = 1/6 at t ~= 1 s (book value, flat before that);
  then free-neutron decay with the UCNtau mean life 877.75 s:
      n/p(t) = (1/6) * exp(-t/877.75 s);
  at nucleosynthesis (~180 s) the ratio is ~1/7; helium mass fraction
  Y = 2x/(1+x) with x = n/p -> 0.25, shown as a callout.
Conventions: matplotlib only, default DejaVu Sans, fixed figsize+dpi.
OUT resolves to <repo>/images/figures/neutron-proton.png when run
from the repo.
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).parent.parent / "images" / "figures" \
    / "neutron-proton.png"

TAU = 878.0  # s, neutron mean life (the book's rounded value)
T_FREEZE, T_NUC = 1.0, 180.0  # s
R0 = 1.0 / 6.0
t = np.logspace(-1, 3, 600)
r = np.where(t < T_FREEZE, R0, R0 * np.exp(-(t - T_FREEZE) / TAU))
r_nuc = R0 * np.exp(-(T_NUC - T_FREEZE) / TAU)
Y = 2.0 * r_nuc / (1.0 + r_nuc)
print(f"n/p at 3 min = 1:{1/r_nuc:.2f}; Y = {Y:.3f}")

fig, ax = plt.subplots(figsize=(14.19, 5.81), dpi=100)
ax.semilogx(t, r, color="#1f77b4", linewidth=2.5)
ax.set_xlim(0.1, 1000.0)
ax.set_ylim(0.08, 0.19)
ax.set_xlabel("Time since the beginning (seconds)", fontsize=13)
ax.set_ylabel("Neutron-to-proton ratio", fontsize=13)
ax.set_title("Free neutrons decay away: fewer neutrons, less helium",
             fontsize=15)
ax.grid(True, which="both", color="#e5e5e5", linewidth=0.8)
ax.set_axisbelow(True)
import math as _math
T_CROSS = TAU * _math.log(7.0 / 6.0)  # n/p hits 1/7 here: ~135 s, computed
R_CROSS = R0 * _math.exp(-(T_CROSS - T_FREEZE) / TAU)
Y_CROSS = 2.0 * R_CROSS / (1.0 + R_CROSS)
print(f"1/7 crossing at t={T_CROSS:.1f} s, Y={Y_CROSS:.4f}")
for tt in (T_FREEZE, T_CROSS):
    rr = R0 if tt == T_FREEZE else R_CROSS
    ax.plot([tt], [rr], marker="o", color="black", markersize=8, zorder=5)
ax.text(T_FREEZE * 1.35, R0 + 0.012, "freeze-out ~1 s\nn/p = 1/6",
        fontsize=12, ha="left", va="bottom")
ax.text(T_CROSS, 0.104, "n/p = 1/7\nhere: t \u2248 135 s", fontsize=12,
        ha="center", va="top")
ax.axvspan(120.0, 180.0, color="#1a9850", alpha=0.10, zorder=1)
ax.text(150.0, 0.085, "nuclei form\n(about 2-3 minutes)", fontsize=11,
        ha="center", va="center")
ax.text(450, 0.158, "helium mass fraction\nY = 2x/(1+x) = 0.25\n"
        "(observed 0.245-0.255)", fontsize=12, ha="center", va="center",
        bbox=dict(facecolor="white", edgecolor="#888888", boxstyle="round,"
                  "pad=0.5"))

fig.tight_layout()
fig.savefig(OUT, dpi=100)
print("saved", OUT)
